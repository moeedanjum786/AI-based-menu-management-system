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
    Ensure all cart values are plain float.

    Args:
        cart (dict): Cart dictionary

    Returns:
        dict: Cart with all prices/quantities as float/int
    """
    cleaned = {}
    for item_id, item_data in cart.items():
        cleaned[item_id] = {
            'name':     item_data['name'],
            'price':    to_float(item_data['price']),
            'quantity': int(item_data['quantity'])
        }
    return cleaned


# ============================================================
# TAX AND SERVICE CHARGE RATES
# ============================================================

TAX_RATE     = float(os.getenv('TAX_RATE', 16))     / 100.0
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
                                cuisine_id, budget_available):
    """
    Find cheaper alternatives for a specific item.

    Search strategy:
        1. Same cuisine first (relevant food type)
        2. Must cost LESS than current item
        3. Must cost <= budget_available
        4. Sorted by rating DESC (best first)
        5. Fallback: search all cuisines if nothing found

    Args:
        item_id          (int):   Item to replace
        item_price       (float): Price of current item
        cuisine_id       (int):   Cuisine to search within
        budget_available (float): Maximum price for alternative

    Returns:
        list: Up to 3 alternative items (dicts with float prices)
    """
    # Convert inputs to safe types
    item_id          = int(item_id)
    item_price       = to_float(item_price)
    cuisine_id       = int(cuisine_id)
    budget_available = to_float(budget_available)

    # ---- Same cuisine ----
    query_same = """
        SELECT
            mi.item_id,
            mi.item_name,
            mi.description,
            mi.price,
            mi.current_rating,
            mi.is_best_seller,
            mi.is_featured,
            c.cuisine_name
        FROM menu_items mi
        JOIN cuisines c ON mi.cuisine_id = c.cuisine_id
        WHERE
            mi.item_id      != %s
            AND mi.cuisine_id = %s
            AND mi.price      < %s
            AND mi.price      <= %s
            AND mi.is_available = TRUE
        ORDER BY mi.current_rating DESC, mi.price DESC
        LIMIT 3
    """

    raw = execute_query_dict(
        query_same,
        (item_id, cuisine_id, item_price, budget_available)
    )

    # ---- Fallback: all cuisines ----
    if not raw:
        query_all = """
            SELECT
                mi.item_id,
                mi.item_name,
                mi.description,
                mi.price,
                mi.current_rating,
                mi.is_best_seller,
                mi.is_featured,
                c.cuisine_name
            FROM menu_items mi
            JOIN cuisines c ON mi.cuisine_id = c.cuisine_id
            WHERE
                mi.item_id  != %s
                AND mi.price  < %s
                AND mi.price  <= %s
                AND mi.is_available = TRUE
            ORDER BY mi.current_rating DESC, mi.price DESC
            LIMIT 3
        """
        raw = execute_query_dict(
            query_all,
            (item_id, item_price, budget_available)
        )

    # ── Convert every numeric field to float right here ──
    return [clean_menu_item(row) for row in raw]


def generate_alternative_suggestions(cart, budget):
    """
    Generate a ranked list of swap suggestions that help the
    customer stay within (or closer to) their budget.

    Algorithm:
        1. Find how much over budget the order is.
        2. Inspect the top-3 most expensive cart items.
        3. For each, search for cheaper alternatives.
        4. Calculate savings and new grand total per swap.
        5. Sort: swaps that fit budget first, then by savings.

    Args:
        cart   (dict):  Current cart
        budget (float): Customer's stated budget

    Returns:
        list: Suggestion dicts, each containing:
              replace_item_id / name / price / quantity
              alternative_id / name / desc / price / rating / cuisine
              savings_per_unit / total_savings
              new_grand_total / fits_budget
    """
    budget = to_float(budget)
    cart   = clean_cart(cart)           # ← ensure float prices

    budget_status = check_budget_status(cart, budget)

    if not budget_status['is_over_budget']:
        return []

    suggestions      = []
    expensive_items  = get_expensive_items_in_cart(cart)

    for cart_item in expensive_items[:3]:
        item_id    = cart_item['item_id']
        item_price = to_float(cart_item['price'])  # definitely float now

        # Get the cuisine for this item
        item_info = execute_query_dict(
            "SELECT cuisine_id FROM menu_items WHERE item_id = %s",
            (item_id,)
        )
        if not item_info:
            continue

        cuisine_id = int(item_info[0]['cuisine_id'])

        # Max price the alternative can be so the swap saves money
        # and keeps grand total <= budget (ideally)
        over_by          = to_float(budget_status['over_by'])
        qty              = int(cart_item['quantity'])
        max_alt_price    = item_price - (over_by / qty)

        # Find alternatives (prices already float after clean_menu_item)
        alternatives = find_alternatives_for_item(
            item_id, item_price, cuisine_id, max_alt_price
        )

        for alt in alternatives:
            alt_price = to_float(alt['price'])  # safe conversion

            # ── All arithmetic is float ─ float now ──
            savings_per_unit = round(item_price - alt_price, 2)
            total_savings    = round(savings_per_unit * qty,   2)

            # New subtotal if we swap this item
            new_subtotal = (
                to_float(budget_status['subtotal'])
                - to_float(cart_item['subtotal'])
                + (alt_price * qty)
            )
            new_totals      = calculate_grand_total(new_subtotal)
            new_grand_total = new_totals['grand_total']
            fits_budget     = new_grand_total <= budget

            suggestions.append({
                'replace_item_id':    item_id,
                'replace_item_name':  cart_item['name'],
                'replace_item_price': item_price,
                'replace_quantity':   qty,

                'alternative_id':      int(alt['item_id']),
                'alternative_name':    alt['item_name'],
                'alternative_desc':    alt.get('description', ''),
                'alternative_price':   alt_price,
                'alternative_rating':  to_float(alt['current_rating']),
                'alternative_cuisine': alt.get('cuisine_name', ''),
                'is_best_seller':      bool(alt.get('is_best_seller', False)),

                'savings_per_unit': savings_per_unit,
                'total_savings':    total_savings,
                'new_grand_total':  new_grand_total,
                'fits_budget':      fits_budget
            })

    # Swaps that fully fit budget first, then by highest savings
    suggestions.sort(
        key=lambda x: (not x['fits_budget'], -x['total_savings'])
    )

    return suggestions


def apply_alternative(cart, replace_item_id,
                       alternative_id, alternative_name,
                       alternative_price):
    """
    Swap one cart item for a cheaper alternative.

    Args:
        cart              (dict): Current cart
        replace_item_id   (int):  Item to remove
        alternative_id    (int):  Item to add
        alternative_name  (str):  Name of alternative
        alternative_price (float/Decimal): Price of alternative

    Returns:
        dict: Updated cart (all prices as float)
    """
    new_cart          = clean_cart(dict(cart))   # float prices
    alternative_price = to_float(alternative_price)

    if replace_item_id in new_cart:
        quantity = new_cart[replace_item_id]['quantity']
        del new_cart[replace_item_id]

        if alternative_id in new_cart:
            new_cart[alternative_id]['quantity'] += quantity
        else:
            new_cart[alternative_id] = {
                'name':     alternative_name,
                'price':    alternative_price,
                'quantity': quantity
            }

    return new_cart