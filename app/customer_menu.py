"""
Smart Menu System - Complete Customer Interface
Handles:
  - Cuisine & Budget preferences
  - Menu display with owner ranking
  - Add to cart with real-time totals
  - Budget validation
  - Alternative suggestions if over budget
  - Order placement
"""

import streamlit as st
from database.connection import execute_query_dict, execute_query
from utils.budget_manager import (
    calculate_grand_total,
    check_budget_status,
    generate_alternative_suggestions,
    apply_alternative,
    calculate_subtotal
)
import os
from dotenv import load_dotenv

load_dotenv()

# ============================================================
# PAGE CONFIGURATION
# ============================================================
st.set_page_config(
    page_title="Smart Menu",
    page_icon="🍽️",
    layout="wide",
    initial_sidebar_state="collapsed"
)

# ============================================================
# COMPLETE CSS STYLING
# ============================================================
st.markdown("""
<style>

/* ---- General ---- */
.main { padding: 0.5rem 1rem; }

/* ---- Primary Buttons ---- */
.stButton > button {
    width: 100%;
    background-color: #CC0000;
    color: white;
    font-weight: bold;
    padding: 0.6rem;
    border-radius: 8px;
    border: none;
    font-size: 15px;
    transition: background 0.2s;
}
.stButton > button:hover {
    background-color: #AA0000;
}

/* ---- Menu Card ---- */
.menu-card {
    border: 1px solid #ddd;
    border-radius: 12px;
    padding: 1rem;
    margin-bottom: 1rem;
    background: #ffffff;
    box-shadow: 0 1px 4px rgba(0,0,0,0.08);
    transition: box-shadow 0.2s;
}
.menu-card:hover {
    box-shadow: 0 4px 12px rgba(0,0,0,0.15);
}

/* ---- Badges ---- */
.badge-bestseller {
    background-color: #FFD700;
    color: #000;
    padding: 2px 8px;
    border-radius: 4px;
    font-size: 0.7rem;
    font-weight: bold;
    margin-right: 4px;
}
.badge-featured {
    background-color: #CC0000;
    color: #fff;
    padding: 2px 8px;
    border-radius: 4px;
    font-size: 0.7rem;
    font-weight: bold;
    margin-right: 4px;
}

/* ---- Budget Status ---- */
.budget-ok {
    background-color: #d4edda;
    border: 1px solid #28a745;
    border-radius: 8px;
    padding: 0.75rem;
    margin: 0.5rem 0;
}
.budget-warn {
    background-color: #fff3cd;
    border: 1px solid #ffc107;
    border-radius: 8px;
    padding: 0.75rem;
    margin: 0.5rem 0;
}
.budget-over {
    background-color: #f8d7da;
    border: 1px solid #dc3545;
    border-radius: 8px;
    padding: 0.75rem;
    margin: 0.5rem 0;
}

/* ---- Alternative Card ---- */
.alt-card {
    border: 2px solid #28a745;
    border-radius: 10px;
    padding: 1rem;
    margin-bottom: 0.75rem;
    background: #f0fff4;
}
.alt-card-partial {
    border: 2px solid #ffc107;
    border-radius: 10px;
    padding: 1rem;
    margin-bottom: 0.75rem;
    background: #fffdf0;
}

/* ---- Cart Item ---- */
.cart-item {
    background: #f9f9f9;
    border-radius: 6px;
    padding: 0.4rem 0.6rem;
    margin-bottom: 0.3rem;
}

/* ---- Section Headers ---- */
.section-title {
    font-size: 1.3rem;
    font-weight: bold;
    color: #CC0000;
    margin-bottom: 0.5rem;
    border-bottom: 2px solid #CC0000;
    padding-bottom: 0.25rem;
}

/* ---- Price ---- */
.item-price {
    font-size: 1.1rem;
    font-weight: bold;
    color: #CC0000;
}

/* ---- Rating ---- */
.item-rating { color: #f5a623; }

/* ---- Bill Box ---- */
.bill-box {
    background: #f8f9fa;
    border-radius: 10px;
    padding: 1rem;
    border: 1px solid #dee2e6;
}

/* ---- Over budget banner ---- */
.over-budget-banner {
    background: linear-gradient(135deg, #ff6b6b, #ee5a24);
    color: white;
    border-radius: 10px;
    padding: 1rem;
    text-align: center;
    font-weight: bold;
    margin: 1rem 0;
}

/* ---- Under budget banner ---- */
.under-budget-banner {
    background: linear-gradient(135deg, #55efc4, #00b894);
    color: white;
    border-radius: 10px;
    padding: 1rem;
    text-align: center;
    font-weight: bold;
    margin: 1rem 0;
}

</style>
""", unsafe_allow_html=True)

# ============================================================
# DATABASE HELPER FUNCTIONS
# ============================================================

def get_table_info(table_id):
    """Get table info from database"""
    result = execute_query_dict(
        "SELECT * FROM tables WHERE table_id = %s AND is_active = TRUE",
        (table_id,)
    )
    return result[0] if result else None

def get_all_cuisines():
    """Get all cuisine categories"""
    return execute_query_dict(
        "SELECT * FROM cuisines ORDER BY cuisine_name"
    )

def get_menu_items(cuisine_id=None, max_price=None):
    """
    Get menu items with filters
    
    Args:
        cuisine_id (int): Filter by cuisine (None = all)
        max_price (float): Filter by max price (None = all)
    
    Returns:
        list: Menu items sorted by owner_rank
    """
    conditions = ["mi.is_available = TRUE"]
    params = []
    
    if cuisine_id:
        conditions.append("mi.cuisine_id = %s")
        params.append(cuisine_id)
    
    if max_price:
        conditions.append("mi.price <= %s")
        params.append(max_price)
    
    where_clause = " AND ".join(conditions)
    
    query = f"""
        SELECT 
            mi.*,
            c.cuisine_name,
            c.cuisine_id
        FROM menu_items mi
        JOIN cuisines c ON mi.cuisine_id = c.cuisine_id
        WHERE {where_clause}
        ORDER BY 
            mi.owner_rank ASC,
            mi.current_rating DESC,
            mi.item_name ASC
    """
    
    return execute_query_dict(query, tuple(params) if params else None)

def get_price_range():
    """Get min and max prices for budget slider setup"""
    result = execute_query_dict(
        "SELECT MIN(price) as min_price, MAX(price) as max_price FROM menu_items WHERE is_available = TRUE"
    )
    if result:
        return float(result[0]['min_price']), float(result[0]['max_price'])
    return 100.0, 2000.0

# ============================================================
# SESSION STATE INITIALIZATION
# ============================================================

def initialize_session_state():
    """Initialize all session state variables"""

    defaults = {
        'cart':                   {},
        'table_id':               None,
        'budget':                 0.0,
        'budget_set':             False,
        'selected_cuisine':       'All',
        'order_placed':           False,
        'last_order_id':          None,
        'show_budget_dialog':     False,
        'budget_choice':          None,
        'show_alternatives':      False,
        'alternatives':           [],
        'preference_submitted':   False,
        'proceed_error':          None       # ← NEW
    }

    for key, value in defaults.items():
        if key not in st.session_state:
            st.session_state[key] = value

# ============================================================
# CART MANAGEMENT
# ============================================================

def add_to_cart(item_id, item_name, price):
    """Add item to cart"""
    if item_id in st.session_state.cart:
        st.session_state.cart[item_id]['quantity'] += 1
    else:
        st.session_state.cart[item_id] = {
            'name': item_name,
            'price': float(price),
            'quantity': 1
        }

def remove_one_from_cart(item_id):
    """Remove one quantity of item"""
    if item_id in st.session_state.cart:
        if st.session_state.cart[item_id]['quantity'] > 1:
            st.session_state.cart[item_id]['quantity'] -= 1
        else:
            del st.session_state.cart[item_id]

def remove_item_from_cart(item_id):
    """Remove item completely from cart"""
    if item_id in st.session_state.cart:
        del st.session_state.cart[item_id]

def clear_cart():
    """Clear entire cart"""
    st.session_state.cart = {}

def get_cart_count():
    """Get total number of items in cart"""
    return sum(item['quantity'] for item in st.session_state.cart.values())

# ============================================================
# ORDER PLACEMENT
# ============================================================

def place_order(table_id, budget, budget_exceeded, customer_accepted_overbudget):
    """
    Save order to database
    
    Args:
        table_id (int): Table ID
        budget (float): Customer's budget
        budget_exceeded (bool): Was budget exceeded?
        customer_accepted_overbudget (bool): Did customer accept?
    
    Returns:
        bool: Success or failure
    """
    if not st.session_state.cart:
        return False
    
    try:
        subtotal = calculate_subtotal(st.session_state.cart)
        totals = calculate_grand_total(subtotal)
        
        # Insert order
        order_result = execute_query(
            """
            INSERT INTO orders 
            (table_id, order_status, customer_budget, budget_exceeded,
             customer_accepted_overbudget, total_amount, tax_amount,
             service_charge, grand_total)
            VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s)
            RETURNING order_id
            """,
            (
                table_id,
                'pending',
                budget if budget > 0 else None,
                budget_exceeded,
                customer_accepted_overbudget,
                totals['subtotal'],
                totals['tax'],
                totals['service_charge'],
                totals['grand_total']
            ),
            fetch=True
        )
        
        if not order_result:
            return False
        
        order_id = order_result[0][0]
        
        # Insert order items
        for item_id, item_data in st.session_state.cart.items():
            execute_query(
                """
                INSERT INTO order_items 
                (order_id, item_id, quantity, item_price, subtotal)
                VALUES (%s, %s, %s, %s, %s)
                """,
                (
                    order_id,
                    item_id,
                    item_data['quantity'],
                    item_data['price'],
                    item_data['price'] * item_data['quantity']
                )
            )
        
        st.session_state.last_order_id = order_id
        clear_cart()
        
        # Reset budget dialog state
        st.session_state.show_budget_dialog = False
        st.session_state.budget_choice = None
        st.session_state.show_alternatives = False
        st.session_state.order_placed = True
        
        return True
        
    except Exception as error:
        print(f"Order error: {error}")
        import traceback
        traceback.print_exc()
        return False

# ============================================================
# UI COMPONENTS
# ============================================================

def render_preference_form():
    """
    Render cuisine and budget preference form.
    This is shown BEFORE the menu loads.
    Customer sets preferences here.
    """
    
    st.markdown("---")
    
    st.markdown("""
    <div style='text-align:center; padding: 1rem;'>
        <h2>🍽️ Welcome!</h2>
        <p style='color: #666;'>Set your preferences to get started</p>
    </div>
    """, unsafe_allow_html=True)
    
    st.markdown("---")
    
    # Get price range for slider
    min_price, max_price = get_price_range()
    
    col1, col2 = st.columns(2)
    
    with col1:
        st.markdown("### 🍴 Cuisine Preference")
        
        cuisines = get_all_cuisines()
        cuisine_options = ['All Cuisines'] + [c['cuisine_name'] for c in cuisines]
        
        selected_cuisine = st.selectbox(
            "What are you in the mood for?",
            cuisine_options,
            help="Select a cuisine category or browse all"
        )
    
    with col2:
        st.markdown("### 💰 Budget Preference")
        
        budget_option = st.radio(
            "Do you want to set a budget?",
            ["Yes, I have a budget", "No budget limit"],
            help="Setting a budget helps us suggest suitable options"
        )
        
        budget = 0.0
        
        if budget_option == "Yes, I have a budget":
            budget = st.number_input(
                "Enter your budget (PKR)",
                min_value=100.0,
                max_value=10000.0,
                value=1000.0,
                step=50.0,
                format="%.0f",
                help="Enter total budget including tax and service charge"
            )
            
            st.caption(
                f"💡 Tax: {int(float(os.getenv('TAX_RATE',16)))}% | "
                f"Service: {int(float(os.getenv('SERVICE_CHARGE',5)))}% included"
            )
    
    st.markdown("---")
    
    # Budget info preview
    if budget_option == "Yes, I have a budget" and budget > 0:
        
        tax_rate = float(os.getenv('TAX_RATE', 16)) / 100
        service_rate = float(os.getenv('SERVICE_CHARGE', 5)) / 100
        
        # How much food can they actually order?
        actual_food_budget = round(
            budget / (1 + tax_rate + service_rate), 2
        )
        
        st.info(
            f"💡 With a budget of **Rs. {budget:.0f}**, you can order "
            f"items worth **Rs. {actual_food_budget:.0f}** before tax and service charges."
        )
    
    col1, col2, col3 = st.columns([1, 2, 1])
    
    with col2:
        if st.button("🚀 Show Menu", use_container_width=True):
            st.session_state.selected_cuisine = selected_cuisine
            st.session_state.budget = budget if budget_option == "Yes, I have a budget" else 0.0
            st.session_state.budget_set = True
            st.session_state.preference_submitted = True
            st.rerun()

def render_menu_item_card(item, col):
    """
    Render a single menu item card
    
    Args:
        item (dict): Menu item data
        col: Streamlit column object
    """
    with col:
        badges_html = ""
        if item.get('is_best_seller'):
            badges_html += '<span class="badge-bestseller">⭐ BEST SELLER</span>'
        if item.get('is_featured'):
            badges_html += '<span class="badge-featured">✨ FEATURED</span>'
        
        # Reviews line
        reviews_html = ""
        if item.get('review_count', 0) > 0:
            pos = item.get('positive_reviews', 0)
            neg = item.get('negative_reviews', 0)
            reviews_html = f"""
            <p style='font-size:0.8rem; color:#555; margin:2px 0;'>
                👍 {pos} &nbsp;|&nbsp; 👎 {neg}
            </p>
            """
        
        st.markdown(f"""
        <div class="menu-card">
            <div>{badges_html}</div>
            <h4 style='margin: 0.4rem 0 0.2rem 0; color:#222;'>
                {item['item_name']}
            </h4>
            <p style='color:#666; font-size:0.85rem; margin:0 0 0.4rem 0;'>
                {item['description']}
            </p>
            <p class='item-price'>Rs. {item['price']:.0f}</p>
            <p class='item-rating' style='margin:0;'>
                ⭐ {item['current_rating']:.1f}
                <span style='color:#999; font-size:0.8rem;'>
                    ({item['review_count']} reviews)
                </span>
            </p>
            {reviews_html}
        </div>
        """, unsafe_allow_html=True)
        
        # Add to Cart button
        in_cart = item['item_id'] in st.session_state.cart
        qty_in_cart = st.session_state.cart.get(
            item['item_id'], {}
        ).get('quantity', 0)
        
        btn_label = (
            f"➕ Add ({qty_in_cart} in cart)"
            if in_cart else "➕ Add to Cart"
        )
        
        if st.button(
            btn_label,
            key=f"add_{item['item_id']}",
            use_container_width=True
        ):
            add_to_cart(item['item_id'], item['item_name'], item['price'])
            st.toast(f"✅ {item['item_name']} added!", icon="🛒")
            st.rerun()

def render_menu(cuisine_filter, budget):
    """
    Render the full menu with filters
    
    Args:
        cuisine_filter (str): Selected cuisine name
        budget (float): Customer budget (0 = no limit)
    """
    
    st.markdown("---")
    
    cuisines = get_all_cuisines()
    
    # Build filter header
    filter_parts = []
    if cuisine_filter != 'All Cuisines':
        filter_parts.append(f"🍴 {cuisine_filter}")
    if budget > 0:
        filter_parts.append(f"💰 Budget: Rs. {budget:.0f}")
    
    if filter_parts:
        st.markdown(
            f"**Active Filters:** {' | '.join(filter_parts)}"
        )
    
    # Get cuisine_id if filtered
    cuisine_id = None
    if cuisine_filter != 'All Cuisines':
        match = next(
            (c for c in cuisines if c['cuisine_name'] == cuisine_filter),
            None
        )
        if match:
            cuisine_id = match['cuisine_id']
    
    # Calculate max price customer can afford per item
    # This is just for filtering - not a hard limit
    max_item_price = None
    if budget > 0:
        tax_rate = float(os.getenv('TAX_RATE', 16)) / 100
        service_rate = float(os.getenv('SERVICE_CHARGE', 5)) / 100
        # Max single item price based on budget
        # (so customer can at least afford one item)
        max_item_price = budget / (1 + tax_rate + service_rate)
    
    # Fetch menu items
    all_items = get_menu_items(cuisine_id=cuisine_id)
    
    if not all_items:
        st.warning("No menu items found for selected filters.")
        return
    
    # Group items by cuisine for display
    if cuisine_filter == 'All Cuisines':
        # Show all cuisines grouped
        for cuisine in cuisines:
            cuisine_items = [
                item for item in all_items
                if item['cuisine_id'] == cuisine['cuisine_id']
            ]
            if cuisine_items:
                st.markdown(
                    f"<div class='section-title'>{cuisine['cuisine_name']}</div>",
                    unsafe_allow_html=True
                )
                st.caption(cuisine['description'])
                render_items_grid(cuisine_items, budget)
                st.markdown("")
    else:
        # Show single cuisine
        render_items_grid(all_items, budget)

def render_items_grid(items, budget):
    """
    Render items in 2-column grid
    
    Args:
        items (list): List of menu items
        budget (float): Customer budget for visual hints
    """
    
    tax_rate = float(os.getenv('TAX_RATE', 16)) / 100
    service_rate = float(os.getenv('SERVICE_CHARGE', 5)) / 100
    
    cols_per_row = 2
    
    for i in range(0, len(items), cols_per_row):
        cols = st.columns(cols_per_row)
        
        for j in range(cols_per_row):
            idx = i + j
            if idx < len(items):
                item = items[idx]
                render_menu_item_card(item, cols[j])

def render_cart_sidebar():
    """
    Render shopping cart in sidebar with
    complete bill breakdown and budget status.
    """

    with st.sidebar:
        cart_count = get_cart_count()
        st.markdown(f"## 🛒 Cart ({cart_count} items)")

        if not st.session_state.cart:
            st.info("Your cart is empty")
            st.caption("Add items from the menu")
            return

        st.markdown("---")

        # ── Cart items ──
        for item_id, item in list(st.session_state.cart.items()):
            col1, col2, col3, col4 = st.columns([4, 1, 1, 1])

            with col1:
                st.markdown(f"**{item['name']}**")
                st.caption(f"Rs. {float(item['price']):.0f} each")

            with col2:
                st.markdown(f"**×{item['quantity']}**")

            with col3:
                if st.button("➕", key=f"inc_{item_id}",
                             help="Add one more"):
                    add_to_cart(item_id, item['name'], item['price'])
                    st.rerun()

            with col4:
                if st.button("➖", key=f"dec_{item_id}",
                             help="Remove one"):
                    remove_one_from_cart(item_id)
                    st.rerun()

            item_subtotal = float(item['price']) * int(item['quantity'])
            st.caption(f"Subtotal: Rs. {item_subtotal:.0f}")
            st.markdown("---")

        # ── Bill breakdown ──
        from utils.budget_manager import (
            calculate_subtotal, calculate_grand_total,
            check_budget_status, to_float
        )

        subtotal = calculate_subtotal(st.session_state.cart)
        totals   = calculate_grand_total(subtotal)

        st.markdown("#### 📄 Bill Breakdown")

        col1, col2 = st.columns(2)
        with col1:
            st.write("Subtotal:")
            st.write(f"Tax ({totals['tax_rate_pct']}%):")
            st.write(f"Service ({totals['service_rate_pct']}%):")
        with col2:
            st.write(f"Rs. {totals['subtotal']:.2f}")
            st.write(f"Rs. {totals['tax']:.2f}")
            st.write(f"Rs. {totals['service_charge']:.2f}")

        st.markdown("---")
        st.markdown(f"### 💳 Total: Rs. {totals['grand_total']:.2f}")

        # ── Budget status ──
        budget = to_float(st.session_state.get('budget', 0) or 0)

        if budget > 0:
            budget_status = check_budget_status(
                st.session_state.cart, budget
            )

            if budget_status['is_over_budget']:
                st.markdown(f"""
                <div class="budget-over">
                    ⚠️ <strong>Over Budget!</strong><br>
                    Budget: Rs. {budget:.0f}<br>
                    Over by: Rs. {budget_status['over_by']:.2f}
                </div>
                """, unsafe_allow_html=True)
            else:
                remaining = budget_status['under_by']
                st.markdown(f"""
                <div class="budget-ok">
                    ✅ <strong>Within Budget!</strong><br>
                    Budget: Rs. {budget:.0f}<br>
                    Remaining: Rs. {remaining:.2f}
                </div>
                """, unsafe_allow_html=True)

        st.markdown("---")

        # ── Show any error message ──
        if st.session_state.get('proceed_error'):
            st.error(st.session_state.proceed_error)
            st.session_state.proceed_error = None

        # ── Action buttons ──
        col1, col2 = st.columns(2)

        with col1:
            if st.button("🗑️ Clear Cart",
                         use_container_width=True):
                clear_cart()
                st.session_state.show_budget_dialog = False
                st.session_state.show_alternatives  = False
                st.rerun()

        with col2:
            if st.button("📋 Proceed",
                         type="primary",
                         use_container_width=True):
                handle_proceed_to_order()
                st.rerun()

        # ── Edit preferences ──
        st.markdown("---")
        if st.button("✏️ Edit Preferences",
                     use_container_width=True):
            st.session_state.preference_submitted = False
            st.session_state.budget_set           = False
            clear_cart()
            st.session_state.show_budget_dialog   = False
            st.session_state.show_alternatives    = False
            st.rerun()

def handle_proceed_to_order():
    """
    Handle the proceed to order button click.

    Logic:
        - If cart is empty        → show warning, do nothing
        - If no budget set        → place order directly
        - If within budget        → place order directly
        - If over budget          → show budget exceeded dialog
    """
    # Guard: empty cart
    if not st.session_state.cart:
        st.session_state.proceed_error = "Cart is empty. Add items first."
        return

    budget = float(st.session_state.get('budget', 0) or 0)

    if budget <= 0:
        # ── No budget set: place order immediately ──
        success = place_order(
            table_id=st.session_state.table_id,
            budget=0.0,
            budget_exceeded=False,
            customer_accepted_overbudget=False
        )
        if not success:
            st.session_state.proceed_error = "Failed to place order. Please try again."
    else:
        budget_status = check_budget_status(
            st.session_state.cart, budget
        )

        if budget_status['is_over_budget']:
            # ── Over budget: show dialog ──
            st.session_state.show_budget_dialog = True
            st.session_state.budget_choice      = None
            st.session_state.show_alternatives  = False
        else:
            # ── Within budget: place order immediately ──
            success = place_order(
                table_id=st.session_state.table_id,
                budget=budget,
                budget_exceeded=False,
                customer_accepted_overbudget=False
            )
            if not success:
                st.session_state.proceed_error = "Failed to place order. Please try again."

def render_budget_dialog():
    """
    Render the budget exceeded dialog.
    
    Shows:
    1. How much over budget
    2. Two options: Go over | Find alternatives
    """
    
    budget = st.session_state.get('budget', 0)
    budget_status = check_budget_status(
        st.session_state.cart, budget
    )
    
    st.markdown("---")
    
    st.markdown(f"""
    <div class="over-budget-banner">
        ⚠️ You are Rs. {budget_status['over_by']:.2f} over your budget of Rs. {budget:.0f}
    </div>
    """, unsafe_allow_html=True)
    
    # Show current totals
    col1, col2, col3 = st.columns(3)
    
    with col1:
        st.metric("Your Budget", f"Rs. {budget:.0f}")
    with col2:
        st.metric("Order Total", f"Rs. {budget_status['grand_total']:.2f}")
    with col3:
        st.metric(
            "Over By",
            f"Rs. {budget_status['over_by']:.2f}",
            delta=f"-{budget_status['over_by']:.2f}",
            delta_color="inverse"
        )
    
    st.markdown("### What would you like to do?")
    
    col1, col2 = st.columns(2)
    
    with col1:
        st.markdown("""
        <div style='border: 2px solid #dc3545; border-radius:10px; 
                    padding:1rem; text-align:center; background:#fff5f5;'>
            <h4 style='color:#dc3545;'>💳 Go Over Budget</h4>
            <p style='color:#666; font-size:0.9rem;'>
                Keep current order and pay the full amount
            </p>
        </div>
        """, unsafe_allow_html=True)
        
        st.write("")
        
        if st.button(
            "✅ Yes, Go Over Budget",
            key="btn_go_over",
            use_container_width=True
        ):
            success = place_order(
                table_id=st.session_state.table_id,
                budget=budget,
                budget_exceeded=True,
                customer_accepted_overbudget=True
            )
            if success:
                st.session_state.order_placed = True
                st.rerun()
    
    with col2:
        st.markdown("""
        <div style='border: 2px solid #28a745; border-radius:10px;
                    padding:1rem; text-align:center; background:#f0fff4;'>
            <h4 style='color:#28a745;'>🔄 Find Alternatives</h4>
            <p style='color:#666; font-size:0.9rem;'>
                See cheaper options to stay within budget
            </p>
        </div>
        """, unsafe_allow_html=True)
        
        st.write("")
        
        if st.button(
            "🔍 Show Me Alternatives",
            key="btn_find_alt",
            use_container_width=True
        ):
            # Generate alternatives
            alternatives = generate_alternative_suggestions(
                st.session_state.cart, budget
            )
            st.session_state.alternatives = alternatives
            st.session_state.show_alternatives = True
            st.rerun()

def render_alternatives():
    """
    Render alternative suggestions to bring order within budget.
    """
    
    budget = st.session_state.get('budget', 0)
    alternatives = st.session_state.get('alternatives', [])
    
    st.markdown("---")
    
    st.markdown("## 🔄 Alternative Suggestions")
    st.markdown(
        "Replace expensive items with these budget-friendly options:"
    )
    
    if not alternatives:
        st.warning(
            "😔 No suitable alternatives found within your budget. "
            "You may need to remove items from cart or increase budget."
        )
        
        col1, col2 = st.columns(2)
        
        with col1:
            if st.button(
                "💳 Go Over Budget",
                use_container_width=True
            ):
                budget = st.session_state.get('budget', 0)
                place_order(
                    st.session_state.table_id,
                    budget, True, True
                )
                st.rerun()
        
        with col2:
            if st.button(
                "🛒 Edit Cart",
                use_container_width=True
            ):
                st.session_state.show_alternatives = False
                st.session_state.show_budget_dialog = False
                st.rerun()
        
        return
    
    # Display each alternative
    for idx, suggestion in enumerate(alternatives):
        
        card_class = (
            "alt-card" if suggestion['fits_budget'] 
            else "alt-card-partial"
        )
        
        fits_label = (
            "✅ Fits within budget!" 
            if suggestion['fits_budget']
            else f"⚠️ New total: Rs. {suggestion['new_grand_total']:.2f}"
        )
        
        st.markdown(f"""
        <div class="{card_class}">
            <p style='margin:0; color:#666; font-size:0.85rem;'>
                Replace <strong>{suggestion['replace_item_name']}</strong> 
                (Rs. {suggestion['replace_item_price']:.0f}) with:
            </p>
            <h4 style='margin:0.3rem 0;'>
                {suggestion['alternative_name']}
            </h4>
            <p style='margin:0; color:#555; font-size:0.85rem;'>
                {suggestion['alternative_desc']}
            </p>
            <p style='margin:0.3rem 0;'>
                <strong style='color:#CC0000;'>
                    Rs. {suggestion['alternative_price']:.0f}
                </strong>
                &nbsp;⭐ {suggestion['alternative_rating']:.1f}
                &nbsp;|&nbsp; {suggestion['alternative_cuisine']}
            </p>
            <p style='margin:0; font-size:0.85rem;'>
                💰 Save Rs. {suggestion['total_savings']:.2f} 
                &nbsp;|&nbsp; {fits_label}
            </p>
        </div>
        """, unsafe_allow_html=True)
        
        col1, col2 = st.columns(2)
        
        with col1:
            if st.button(
                f"✅ Apply This Change",
                key=f"apply_alt_{idx}",
                use_container_width=True
            ):
                # Apply the alternative
                new_cart = apply_alternative(
                    st.session_state.cart,
                    suggestion['replace_item_id'],
                    suggestion['alternative_id'],
                    suggestion['alternative_name'],
                    suggestion['alternative_price']
                )
                
                st.session_state.cart = new_cart
                st.session_state.show_alternatives = False
                st.session_state.show_budget_dialog = False
                
                st.success(
                    f"✅ Replaced with {suggestion['alternative_name']}!"
                )
                st.rerun()
        
        with col2:
            st.caption(
                f"Qty: {suggestion['replace_quantity']} × "
                f"Rs. {suggestion['alternative_price']:.0f}"
            )
        
        st.markdown("")
    
    st.markdown("---")
    
    # Bottom action buttons
    col1, col2, col3 = st.columns(3)
    
    with col1:
        if st.button(
            "💳 Go Over Budget Anyway",
            use_container_width=True
        ):
            place_order(
                st.session_state.table_id,
                budget, True, True
            )
            st.rerun()
    
    with col2:
        if st.button(
            "🛒 Edit My Cart",
            use_container_width=True
        ):
            st.session_state.show_alternatives = False
            st.session_state.show_budget_dialog = False
            st.rerun()
    
    with col3:
        # Check if cart is now within budget after any changes
        budget_now = check_budget_status(
            st.session_state.cart, budget
        )
        if not budget_now['is_over_budget']:
            if st.button(
                "📋 Confirm Order",
                type="primary",
                use_container_width=True
            ):
                place_order(
                    st.session_state.table_id,
                    budget, False, False
                )
                st.rerun()

def render_order_confirmation():
    """Render order placed confirmation screen"""
    
    st.markdown("---")
    
    st.markdown("""
    <div style='text-align:center; padding: 2rem;'>
        <h1>✅</h1>
        <h2>Order Placed Successfully!</h2>
        <p style='color:#666; font-size:1.1rem;'>
            Your order is being prepared in the kitchen.
        </p>
    </div>
    """, unsafe_allow_html=True)
    
    if st.session_state.last_order_id:
        st.info(
            f"📋 Order ID: **#{st.session_state.last_order_id}**"
        )
    
    col1, col2, col3 = st.columns(3)
    
    with col1:
        st.markdown("""
        <div style='text-align:center; padding:1rem; 
                    background:#f8f9fa; border-radius:8px;'>
            <h3>🧑‍🍳</h3>
            <p><strong>Preparing</strong></p>
        </div>
        """, unsafe_allow_html=True)
    
    with col2:
        st.markdown("""
        <div style='text-align:center; padding:1rem;
                    background:#f8f9fa; border-radius:8px;'>
            <h3>⏱️</h3>
            <p><strong>~20-30 min</strong></p>
        </div>
        """, unsafe_allow_html=True)
    
    with col3:
        st.markdown("""
        <div style='text-align:center; padding:1rem;
                    background:#f8f9fa; border-radius:8px;'>
            <h3>📝</h3>
            <p><strong>Feedback Later</strong></p>
        </div>
        """, unsafe_allow_html=True)
    
    st.markdown("---")
    
    col1, col2 = st.columns(2)
    
    with col1:
        if st.button(
            "🍽️ Order More Items",
            use_container_width=True
        ):
            st.session_state.order_placed = False
            st.session_state.preference_submitted = False
            st.session_state.budget_set = False
            st.rerun()
    
    with col2:
        st.button(
            "⏳ Wait for Order",
            disabled=True,
            use_container_width=True
        )

# ============================================================
# MAIN APPLICATION
# ============================================================

def main():
    """Main application entry point"""
    
    initialize_session_state()
    
    # ---- Get Table from URL ----
    query_params = st.query_params
    table_id = query_params.get('table_id', None)
    
    if not table_id:
        # No table ID - show welcome screen
        st.title("🍽️ Smart Menu System")
        st.markdown("---")
        st.warning("⚠️ Please scan the QR code from your table")
        st.info(
            "**Testing?**  \n"
            "Add `?table_id=1` to the URL  \n"
            "Example: `http://localhost:8501/?table_id=1`"
        )
        return
    
    # ---- Set Table ----
    st.session_state.table_id = int(table_id)
    table_info = get_table_info(table_id)
    
    if not table_info:
        st.error("❌ Invalid table. Please scan a valid QR code.")
        return
    
    # ---- Header (always visible) ----
    col1, col2, col3 = st.columns([3, 1, 1])
    
    with col1:
        st.title("🍽️ Smart Menu")
    
    with col2:
        st.metric(
            "Table",
            table_info['table_number']
        )
    
    with col3:
        st.metric(
            "Capacity",
            f"{table_info['seating_capacity']} max"
        )
    
    # ---- ORDER PLACED SCREEN ----
    if st.session_state.order_placed:
        render_order_confirmation()
        return
    
    # ---- ALTERNATIVES SCREEN ----
    if st.session_state.show_alternatives:
        render_cart_sidebar()
        render_alternatives()
        return
    
    # ---- BUDGET EXCEEDED DIALOG ----
    if st.session_state.show_budget_dialog:
        render_cart_sidebar()
        render_budget_dialog()
        return
    
    # ---- PREFERENCE FORM ----
    if not st.session_state.preference_submitted:
        render_preference_form()
        return
    
    # ---- MAIN MENU ----
    # Top bar with preferences summary
    st.markdown("---")
    
    col1, col2, col3 = st.columns([2, 2, 1])
    
    with col1:
        st.markdown(
            f"**🍴 Category:** {st.session_state.selected_cuisine}"
        )
    
    with col2:
        budget = st.session_state.get('budget', 0)
        if budget > 0:
            st.markdown(f"**💰 Budget:** Rs. {budget:.0f}")
        else:
            st.markdown("**💰 Budget:** No limit")
    
    with col3:
        if st.button("✏️ Change", use_container_width=True):
            st.session_state.preference_submitted = False
            st.session_state.budget_set = False
            clear_cart()
            st.rerun()
    
    # ---- MENU DISPLAY ----
    render_menu(
        st.session_state.selected_cuisine,
        st.session_state.get('budget', 0)
    )
    
    # ---- CART SIDEBAR ----
    render_cart_sidebar()


# ============================================================
# RUN APPLICATION
# ============================================================

if __name__ == "__main__":
    main()