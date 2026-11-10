"""
Budget Management Module
Handles all budget calculation, validation, and
alternative suggestion logic.

FIX: All database Decimal values are converted to
     float immediately when received to prevent
     TypeError: float vs decimal.Decimal
"""

from database.connection import execute_query_dict
import os
from dotenv import load_dotenv
from decimal import Decimal

load_dotenv()

# ============================================================
# HELPER: CONVERT DECIMAL TO FLOAT
# ============================================================

def to_float(value):
    """
    Safely convert any numeric value to float.

    Why we need this:
        PostgreSQL DECIMAL columns come back as
        Python decimal.Decimal objects.
        Python cannot mix float and Decimal in math
        operations, so we convert everything to float
        before doing any calculations.

    Args:
        value: int, float, Decimal, or str number

    Returns:
        float: converted value, or 0.0 if conversion fails
    """
    try:
        return float(value)
    except (TypeError, ValueError):
        return 0.0


def clean_menu_item(item):
    """
    Convert all numeric fields in a menu item dict to float.

    Args:
        item (dict): Raw menu item from database

    Returns:
        dict: Same item with all numbers as float
    """
    numeric_fields = [
        'price',
        'base_rating',
        'current_rating',
        'review_count',
        'positive_reviews',
        'negative_reviews',
        'owner_rank',
        'calculated_rank'
    ]

    cleaned = dict(item)
    for field in numeric_fields:
        if field in cleaned and cleaned[field] is not None:
            cleaned[field] = to_float(cleaned[field])

    return cleaned


def clean_cart(cart):
    """
    Ensure all cart values are plain float and keys are standardized as int.

    Args:
        cart (dict): Cart dictionary

    Returns:
        dict: Cart with integer item_id keys and float/int values
    """
    cleaned = {}
    for item_id, item_data in cart.items():
        try:
            key = int(item_id)
        except (ValueError, TypeError):
            key = item_id
        cleaned[key] = {
            'name':     item_data['name'],
            'price':    to_float(item_data['price']),
            'quantity': int(item_data['quantity'])
        }
    return cleaned


# ============================================================
# TAX AND SERVICE CHARGE RATES
# ============================================================

TAX_RATE     = float(os.getenv('TAX_RATE', 18))     / 100.0
SERVICE_RATE = float(os.getenv('SERVICE_CHARGE', 5)) / 100.0


# ============================================================
# CALCULATION FUNCTIONS
# ============================================================

def calculate_subtotal(cart):
    """
    Calculate subtotal of all items in cart.

    Args:
        cart (dict): {item_id: {name, price, quantity}}

    Returns:
        float: Subtotal amount

    Example:
        cart = {1: {'name': 'Biryani', 'price': 350.0, 'quantity': 2}}
        calculate_subtotal(cart)   # → 700.0
    """
    cart = clean_cart(cart)
    return sum(
        item['price'] * item['quantity']
        for item in cart.values()
    )


def calculate_tax(subtotal):
    """
    Calculate tax amount.

    Args:
        subtotal (float): Order subtotal

    Returns:
        float: Tax amount
    """
    return round(to_float(subtotal) * TAX_RATE, 2)


def calculate_service_charge(subtotal):
    """
    Calculate service charge.

    Args:
        subtotal (float): Order subtotal

    Returns:
        float: Service charge amount
    """
    return round(to_float(subtotal) * SERVICE_RATE, 2)


def calculate_grand_total(subtotal):
    """
    Calculate complete grand total including tax and service.

    Args:
        subtotal (float): Order subtotal

    Returns:
        dict: {subtotal, tax, service_charge, grand_total,
               tax_rate_pct, service_rate_pct}
    """
    subtotal    = to_float(subtotal)
    tax         = calculate_tax(subtotal)
    service     = calculate_service_charge(subtotal)
    grand_total = round(subtotal + tax + service, 2)

    return {
        'subtotal':         round(subtotal, 2),
        'tax':              tax,
        'service_charge':   service,
        'grand_total':      grand_total,
        'tax_rate_pct':     int(TAX_RATE     * 100),
        'service_rate_pct': int(SERVICE_RATE * 100)
    }


# ============================================================
# BUDGET VALIDATION
# ============================================================

def check_budget_status(cart, budget):
    """
    Check if cart grand total exceeds customer budget.

    We check against GRAND TOTAL (with tax + service)
    because that is the actual amount the customer pays.

    Args:
        cart   (dict):  Current cart items
        budget (float): Customer's budget in PKR

    Returns:
        dict: {is_over_budget, budget, subtotal, tax,
               service_charge, grand_total, over_by, under_by,
               tax_rate_pct, service_rate_pct}
    """
    budget = to_float(budget)

    if not cart or budget <= 0:
        return {
            'is_over_budget': False,
            'budget':         budget,
            'subtotal':       0.0,
            'tax':            0.0,
            'service_charge': 0.0,
            'grand_total':    0.0,
            'over_by':        0.0,
            'under_by':       budget,
            'tax_rate_pct':   int(TAX_RATE     * 100),
            'service_rate_pct': int(SERVICE_RATE * 100)
        }

    subtotal    = calculate_subtotal(cart)
    totals      = calculate_grand_total(subtotal)
    grand_total = totals['grand_total']

    is_over  = grand_total > budget
    over_by  = round(grand_total - budget, 2) if is_over      else 0.0
    under_by = round(budget - grand_total,  2) if not is_over else 0.0

    return {
        'is_over_budget':   is_over,
        'budget':           budget,
        'subtotal':         totals['subtotal'],
        'tax':              totals['tax'],
        'service_charge':   totals['service_charge'],
        'grand_total':      grand_total,
        'over_by':          over_by,
        'under_by':         under_by,
        'tax_rate_pct':     totals['tax_rate_pct'],
        'service_rate_pct': totals['service_rate_pct']
    }


# ============================================================
# ALTERNATIVE SUGGESTION ENGINE
# ============================================================

def get_expensive_items_in_cart(cart):
    """
    Return cart items sorted by unit price (most expensive first).

    Args:
        cart (dict): Current cart

    Returns:
        list: Cart items sorted descending by price
    """
    cart = clean_cart(cart)

    items_list = [
        {
            'item_id':  item_id,
            'name':     data['name'],
            'price':    data['price'],           # already float
            'quantity': data['quantity'],
            'subtotal': data['price'] * data['quantity']
        }
        for item_id, data in cart.items()
    ]

    items_list.sort(key=lambda x: x['price'], reverse=True)
    return items_list


def find_alternatives_for_item(item_id, item_price,
                                cuisine_id, budget_available,
                                excluded_item_ids=None):
    """
    Find cheaper alternatives for a specific item.

    Search strategy:
        1. Exclusively from the same cuisine/category (e.g., BBQ for BBQ, Chinese for Chinese)
        2. Must cost LESS than current item
        3. Must cost <= budget_available (to keep cart within budget)
        4. Excludes the original dish and any already selected dishes in cart
        5. Ranked by existing dish ratings/reviews (highest rating first, then review count)

    Args:
        item_id            (int):   Item to replace
        item_price         (float): Price of current item
        cuisine_id         (int):   Cuisine to search within
        budget_available   (float): Maximum price for alternative
        excluded_item_ids  (set/list/tuple): Dish IDs to exclude (already selected in cart)

    Returns:
        list: Alternative items (dicts with float prices)
    """
    # Convert inputs to safe types
    item_id          = int(item_id)
    item_price       = to_float(item_price)
    cuisine_id       = int(cuisine_id)
    budget_available = to_float(budget_available)

    if excluded_item_ids is None:
        excluded_set = {item_id}
    else:
        excluded_set = set(int(x) for x in excluded_item_ids)
        excluded_set.add(item_id)

    excluded_tuple = tuple(excluded_set)

    # Strictly same cuisine, eligible budget, excluding original and already selected items
    query_same = """
        SELECT
            mi.item_id,
            mi.item_name,
            mi.description,
            mi.price,
            mi.current_rating,
            mi.review_count,
            mi.is_best_seller,
            mi.is_featured,
            c.cuisine_name
        FROM menu_items mi
        JOIN cuisines c ON mi.cuisine_id = c.cuisine_id
        WHERE
            mi.item_id NOT IN %s
            AND mi.cuisine_id = %s
            AND mi.price      < %s
            AND mi.price      <= %s
            AND mi.is_available = TRUE
        ORDER BY mi.current_rating DESC, mi.review_count DESC, mi.item_id ASC
        LIMIT 5
    """

    raw = execute_query_dict(
        query_same,
        (excluded_tuple, cuisine_id, item_price, budget_available)
    )

    # ── Convert every numeric field to float right here ──
    return [clean_menu_item(row) for row in raw]


def generate_alternative_suggestions(cart, budget):
    """
    Generate a ranked list of swap suggestions that help the
    customer stay within their budget.

    Algorithm:
        1. Clean cart and check if over budget.
        2. Identify candidate items in cart to swap out.
        3. For each candidate item, calculate the maximum unit price an alternative can have
           such that the new cart grand total (inclusive of tax & service charge) <= budget.
        4. Query the database for eligible dishes:
           - Same food cuisine/category
           - Price keeps cart total within remaining budget
           - Highest-rated/reviewed first
           - Exclude original dish and all other already selected items in the cart
        5. Return suggestions with consistent frontend-friendly and backend-friendly field names.

    Args:
        cart   (dict):  Current cart
        budget (float): Customer's stated budget

    Returns:
        list: Suggestion dicts, each containing:
              replace_item_id / replace_name / replace_item_name / replace_price / replace_quantity
              alternative_id / alternative_name / alternative_desc / alternative_price / alternative_rating / alternative_cuisine
              potential_saving / savings_per_unit / total_savings
              new_grand_total / fits_budget
    """
    budget = to_float(budget)
    cart   = clean_cart(cart)           # ← ensure float prices and int keys

    budget_status = check_budget_status(cart, budget)

    if not budget_status['is_over_budget']:
        return []

    suggestions      = []
    expensive_items  = get_expensive_items_in_cart(cart)
    all_cart_item_ids = set(cart.keys())
    multiplier       = 1.0 + TAX_RATE + SERVICE_RATE
    max_subtotal     = budget / multiplier if multiplier > 0 else budget

    for cart_item in expensive_items:
        item_id    = int(cart_item['item_id'])
        item_price = to_float(cart_item['price'])
        qty        = int(cart_item['quantity'])

        # Get the cuisine for this item
        item_info = execute_query_dict(
            "SELECT cuisine_id FROM menu_items WHERE item_id = %s",
            (item_id,)
        )
        if not item_info:
            continue

        cuisine_id = int(item_info[0]['cuisine_id'])

        # Subtotal of all other items currently in the cart
        other_items_subtotal = sum(
            to_float(d['price']) * int(d['quantity'])
            for i, d in cart.items()
            if int(i) != item_id
        )

        # Max allowed price per unit for the alternative to keep grand total <= budget
        max_allowed_for_item = max_subtotal - other_items_subtotal
        max_alt_price = max_allowed_for_item / qty if qty > 0 else 0.0

        if max_alt_price <= 0:
            continue

        # Find alternatives within same category, excluding all items already in cart
        alternatives = find_alternatives_for_item(
            item_id, item_price, cuisine_id, max_alt_price,
            excluded_item_ids=all_cart_item_ids
        )

        for alt in alternatives:
            alt_price = to_float(alt['price'])

            savings_per_unit = round(item_price - alt_price, 2)
            total_savings    = round(savings_per_unit * qty,   2)

            # New subtotal if we swap this item
            new_subtotal = other_items_subtotal + (alt_price * qty)
            new_totals      = calculate_grand_total(new_subtotal)
            new_grand_total = new_totals['grand_total']
            fits_budget     = new_grand_total <= budget

            # Only include suggestions that fit the remaining budget
            if not fits_budget:
                continue

            suggestions.append({
                # Identifiers & names supporting both conventions
                'replace_item_id':    item_id,
                'replace_name':       cart_item['name'],
                'replace_item_name':  cart_item['name'],
                'replace_price':      item_price,
                'replace_item_price': item_price,
                'replace_quantity':   qty,

                'alternative_id':      int(alt['item_id']),
                'alternative_name':    alt['item_name'],
                'alternative_desc':    alt.get('description', ''),
                'alternative_price':   alt_price,
                'alternative_rating':  to_float(alt.get('current_rating', 0)),
                'alternative_cuisine': alt.get('cuisine_name', ''),
                'category':            alt.get('cuisine_name', ''),
                'is_best_seller':      bool(alt.get('is_best_seller', False)),

                'savings_per_unit': savings_per_unit,
                'total_savings':    total_savings,
                'potential_saving': total_savings,
                'new_grand_total':  new_grand_total,
                'fits_budget':      fits_budget
            })

    # Rank alternatives by rating DESC, review count / savings DESC
    suggestions.sort(
        key=lambda x: (-x['alternative_rating'], -x['total_savings'])
    )

    return suggestions


def apply_alternative(cart, replace_item_id,
                       alternative_id, alternative_name,
                       alternative_price):
    """
    Swap one cart item for a cheaper alternative.
    Removes the old dish and adds the new swapped dish with the same quantity.

    Args:
        cart              (dict): Current cart
        replace_item_id   (int/str):  Item to remove
        alternative_id    (int/str):  Item to add
        alternative_name  (str):  Name of alternative
        alternative_price (float/Decimal): Price of alternative

    Returns:
        dict: Updated cart (standardized int keys and float prices)
    """
    new_cart = clean_cart(dict(cart))   # ensures int keys & float prices
    try:
        replace_id = int(replace_item_id)
    except (ValueError, TypeError):
        replace_id = replace_item_id

    try:
        alt_id = int(alternative_id)
    except (ValueError, TypeError):
        alt_id = alternative_id

    alternative_price = to_float(alternative_price)

    if replace_id in new_cart:
        quantity = new_cart[replace_id]['quantity']
        del new_cart[replace_id]

        if alt_id in new_cart:
            new_cart[alt_id]['quantity'] += quantity
        else:
            new_cart[alt_id] = {
                'name':     alternative_name,
                'price':    alternative_price,
                'quantity': quantity
            }

    return new_cart

    return new_cart