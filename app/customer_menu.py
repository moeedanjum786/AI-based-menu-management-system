"""
Smart Menu System - Customer Interface (Modern UI)
Fixed:
  - Duplicate button key errors across tabs
  - Cart now renders INLINE on main page (not sidebar)
    so it's always visible, especially on mobile phones
"""

import sys
import os
import re
import base64
from pathlib import Path
sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), '..')))

import streamlit as st
from database.connection import execute_query_dict
from utils.budget_manager import (
    calculate_grand_total,
    check_budget_status,
    generate_alternative_suggestions,
    apply_alternative,
    calculate_subtotal,
    to_float
)
from utils.styles import icon, load_custom_css
import os
from dotenv import load_dotenv

load_dotenv()

PROJECT_ROOT = Path(__file__).resolve().parent.parent
LOGO_PATH = PROJECT_ROOT / "static" / "branding" / "smart-dine-logo.jpeg"


def get_item_image_source(item):
    """Return a supplied image URL/path or the conventional local product image."""
    image_url = item.get('image_url')
    if image_url and image_url.startswith(('https://', 'http://')):
        return image_url

    candidates = []
    if image_url:
        image_path = Path(image_url)
        candidates.append(image_path if image_path.is_absolute() else PROJECT_ROOT / image_path)

    slug = re.sub(r'[^a-z0-9]+', '-', item['item_name'].lower()).strip('-')
    candidates.extend(
        PROJECT_ROOT / 'static' / 'menu_items' / f'{slug}.{extension}'
        for extension in ('webp', 'jpg', 'jpeg', 'png')
    )
    return next((str(path) for path in candidates if path.is_file()), None)


def get_logo_data_uri():
    if not LOGO_PATH.is_file():
        return ""
    encoded_logo = base64.b64encode(LOGO_PATH.read_bytes()).decode('ascii')
    return f"data:image/jpeg;base64,{encoded_logo}"

# ============================================================
# PAGE CONFIGURATION
# ============================================================
st.set_page_config(
    page_title="Smart Dine | Dine Digital",
    layout="wide",
    initial_sidebar_state="collapsed"   # we no longer use sidebar for cart
)

load_custom_css()

# Inject critical meta tags — including color-scheme which tells Android Chrome
# and iOS Safari to treat this page as light-only BEFORE any CSS loads.
st.markdown("""
<meta http-equiv="ngrok-skip-browser-warning" content="true">
<meta name="viewport" content="width=device-width, initial-scale=1.0, maximum-scale=1.0">
<meta name="color-scheme" content="light">
<meta name="supported-color-schemes" content="light">
""", unsafe_allow_html=True)

# ============================================================
# DATABASE HELPERS
# ============================================================

def get_table_info(table_id):
    result = execute_query_dict(
        "SELECT * FROM tables WHERE table_id = %s AND is_active = TRUE",
        (table_id,)
    )
    return result[0] if result else None


def get_all_cuisines():
    return execute_query_dict("SELECT * FROM cuisines ORDER BY cuisine_name")


def get_menu_items(cuisine_id=None):
    conditions = ["mi.is_available = TRUE"]
    params = []

    if cuisine_id:
        conditions.append("mi.cuisine_id = %s")
        params.append(cuisine_id)

    where_clause = " AND ".join(conditions)

    query = f"""
        SELECT mi.*, c.cuisine_name, c.cuisine_id
        FROM menu_items mi
        JOIN cuisines c ON mi.cuisine_id = c.cuisine_id
        WHERE {where_clause}
        ORDER BY mi.owner_rank ASC, mi.current_rating DESC, mi.item_name ASC
    """
    return execute_query_dict(query, tuple(params) if params else None)


def get_price_range():
    result = execute_query_dict(
        "SELECT MIN(price) as min_price, MAX(price) as max_price "
        "FROM menu_items WHERE is_available = TRUE"
    )
    if result:
        return to_float(result[0]['min_price']), to_float(result[0]['max_price'])
    return 100.0, 2000.0


# ============================================================
# SESSION STATE
# ============================================================

def initialize_session_state():
    defaults = {
        'cart': {},
        'table_id': None,
        'budget': 0.0,
        'budget_set': False,
        'selected_cuisine': 'All Cuisines',
        'order_placed': False,
        'last_order_id': None,
        'show_budget_dialog': False,
        'show_alternatives': False,
        'alternatives': [],
        'preference_submitted': False,
        'proceed_error': None,
        'show_cart_drawer': False,          # Track cart drawer visibility
        'budget_confirmed': False,          # True when Confirm Budget passed
        'budget_confirmed_cart_hash': None, # Hash of cart at confirmation time
        'customer_accepted_overbudget': False,  # True when Go Over Budget chosen
    }
    for key, value in defaults.items():
        if key not in st.session_state:
            st.session_state[key] = value


def _cart_hash():
    """Return a lightweight fingerprint of the current cart.

    Used to detect cart changes after budget confirmation so we can
    invalidate the previous confirmation automatically.
    """
    cart = st.session_state.get('cart', {})
    # Sort by item_id for a stable representation
    parts = [
        f"{iid}:{data['quantity']}:{data['price']:.4f}"
        for iid, data in sorted(cart.items())
    ]
    return "|".join(parts)


def _invalidate_budget_confirmation():
    """Clear any prior budget confirmation / over-budget acceptance."""
    st.session_state.budget_confirmed = False
    st.session_state.budget_confirmed_cart_hash = None
    st.session_state.customer_accepted_overbudget = False
    st.session_state.show_budget_dialog = False
    st.session_state.show_alternatives = False


# ============================================================
# CART FUNCTIONS
# ============================================================

def add_to_cart(item_id, item_name, price):
    if item_id in st.session_state.cart:
        st.session_state.cart[item_id]['quantity'] += 1
    else:
        st.session_state.cart[item_id] = {
            'name': item_name,
            'price': to_float(price),
            'quantity': 1,
            'image_url': None
        }
    _invalidate_budget_confirmation()


def remove_one_from_cart(item_id):
    if item_id in st.session_state.cart:
        if st.session_state.cart[item_id]['quantity'] > 1:
            st.session_state.cart[item_id]['quantity'] -= 1
        else:
            del st.session_state.cart[item_id]
    _invalidate_budget_confirmation()


def remove_item_completely(item_id):
    """Remove an item from cart regardless of quantity"""
    if item_id in st.session_state.cart:
        del st.session_state.cart[item_id]
    _invalidate_budget_confirmation()


def clear_cart():
    st.session_state.cart = {}
    _invalidate_budget_confirmation()


def get_cart_count():
    return sum(item['quantity'] for item in st.session_state.cart.values())


# ============================================================
# ORDER PLACEMENT
# ============================================================

def place_order(table_id, budget, budget_exceeded, customer_accepted_overbudget):
    if not st.session_state.cart:
        return False

    try:
        from database.connection import execute_query

        subtotal = calculate_subtotal(st.session_state.cart)
        totals = calculate_grand_total(subtotal)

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
                table_id, 'pending',
                budget if budget > 0 else None,
                budget_exceeded, customer_accepted_overbudget,
                totals['subtotal'], totals['tax'],
                totals['service_charge'], totals['grand_total']
            ),
            fetch=True
        )

        if not order_result:
            return False

        order_id = order_result[0][0]

        for item_id, item_data in st.session_state.cart.items():
            execute_query(
                """
                INSERT INTO order_items
                (order_id, item_id, quantity, item_price, subtotal)
                VALUES (%s, %s, %s, %s, %s)
                """,
                (
                    order_id, item_id, item_data['quantity'],
                    item_data['price'],
                    item_data['price'] * item_data['quantity']
                )
            )

        st.session_state.last_order_id = order_id
        clear_cart()
        st.session_state.show_budget_dialog = False
        st.session_state.show_alternatives = False
        st.session_state.order_placed = True
        return True

    except Exception as error:
        print(f"Order error: {error}")
        return False


def handle_confirm_budget():
    """Validate cart total against budget when 'Confirm Budget' is clicked.

    - No budget set  → nothing to confirm (shouldn't be reachable).
    - Within budget  → mark budget_confirmed; hide any old dialogs.
    - Over budget    → show the budget dialog (alternatives / go over).

    This function does NOT place the order.
    """
    if not st.session_state.cart:
        st.session_state.proceed_error = "Your cart is empty. Add items first."
        return

    budget = to_float(st.session_state.get('budget', 0) or 0)
    if budget <= 0:
        # Shouldn't happen (button hidden when no budget), but guard anyway
        return

    budget_status = check_budget_status(st.session_state.cart, budget)

    # Reset any previous decision before storing the new one
    st.session_state.customer_accepted_overbudget = False

    if budget_status['is_over_budget']:
        # Show over-budget dialog — user must choose See Alternatives / Go Over
        st.session_state.show_budget_dialog = True
        st.session_state.show_alternatives = False
        st.session_state.budget_confirmed = False
        st.session_state.budget_confirmed_cart_hash = None
    else:
        # Within budget — mark confirmed so Place Order can proceed
        st.session_state.budget_confirmed = True
        st.session_state.budget_confirmed_cart_hash = _cart_hash()
        st.session_state.show_budget_dialog = False
        st.session_state.show_alternatives = False


def handle_proceed_to_order():
    """Handle Place Order button.

    Order of checks:
      1. Cart must not be empty.
      2. If no budget is set → place directly.
      3. If budget is set:
         a. Verify the budget confirmation is still valid for the current cart.
         b. If over budget, the customer must have explicitly accepted it.
         c. Place the order with the correct budget/overbudget flags.
    """
    if not st.session_state.cart:
        st.session_state.proceed_error = "Your cart is empty. Add items first."
        return

    budget = to_float(st.session_state.get('budget', 0) or 0)

    # ── No budget limit selected ─────────────────────────────────────────────
    if budget <= 0:
        success = place_order(st.session_state.table_id, 0.0, False, False)
        if not success:
            st.session_state.proceed_error = "Failed to place order. Try again."
        return

    # ── Budget is set — require confirmation ─────────────────────────────────
    confirmed = st.session_state.get('budget_confirmed', False)
    confirmed_hash = st.session_state.get('budget_confirmed_cart_hash')
    current_hash = _cart_hash()

    # Invalidate stale confirmation (cart changed since last Confirm Budget)
    if confirmed and confirmed_hash != current_hash:
        confirmed = False
        _invalidate_budget_confirmation()

    if not confirmed:
        # Customer hasn't confirmed the budget (or cart changed) — prompt them
        st.session_state.proceed_error = (
            "Please click \"Confirm Budget\" before placing your order."
        )
        return

    # ── Budget confirmed — determine over/under flags ─────────────────────────
    accepted_over = st.session_state.get('customer_accepted_overbudget', False)
    budget_status = check_budget_status(st.session_state.cart, budget)

    if budget_status['is_over_budget'] and not accepted_over:
        # Budget is over and customer hasn't accepted it — re-show dialog
        st.session_state.show_budget_dialog = True
        st.session_state.show_alternatives = False
        st.session_state.budget_confirmed = False
        return

    success = place_order(
        st.session_state.table_id,
        budget,
        budget_status['is_over_budget'],
        accepted_over
    )
    if not success:
        st.session_state.proceed_error = "Failed to place order. Try again."


# ============================================================
# UI: HEADER
# ============================================================

def render_app_header(table_info):
    logo_uri = get_logo_data_uri()
    st.markdown(f"""
    <div class="app-header">
        <div class="app-header-brand">
            <img class="brand-logo" src="{logo_uri}" alt="SmartDine" />
        </div>
        <div class="app-header-tagline">
            <span class="tagline-line1">Dine Smarter.</span>
            <span class="tagline-line2">Serve Better.</span>
        </div>
        <div class="app-header-right">
            <span class="app-header-badge"><span class="icon-label">{icon('users', 14)} {table_info['seating_capacity']}</span></span>
            <span class="table-pill"><span class="icon-label">{icon('pin', 14)} {table_info['table_number']}</span></span>
        </div>
    </div>
    <style>
    .app-header-tagline {{
        flex: 1;
        display: flex;
        flex-direction: column;
        justify-content: center;
        padding: 0 0.6rem;
        min-width: 0;
    }}
    .tagline-line1 {{
        display: block;
        font-family: 'Outfit', sans-serif;
        font-size: clamp(0.9rem, 3.5vw, 1.25rem);
        font-weight: 700;
        color: #ffffff;
        line-height: 1.25;
        white-space: nowrap;
    }}
    .tagline-line2 {{
        display: inline-block;
        font-family: 'Outfit', sans-serif;
        font-size: clamp(0.9rem, 3.5vw, 1.25rem);
        font-weight: 800;
        color: #E8A020;
        line-height: 1.25;
        white-space: nowrap;
        border-bottom: 2.5px solid #E8A020;
        padding-bottom: 1px;
    }}
    </style>
    """, unsafe_allow_html=True)


# ============================================================
# UI: PREFERENCE SCREEN
# ============================================================

def render_preference_form():
    st.markdown("""
    <div class="pref-hero">
        <h1>What would you like today?</h1>
        <p>Enter your preferences and we'll create the perfect menu for you</p>
    </div>
    """, unsafe_allow_html=True)

    col1, col2, col3 = st.columns([1, 2, 1])

    with col2:
        with st.container(border=True):
            st.markdown(f"### {icon('utensils')} Cuisine Preference", unsafe_allow_html=True)
            cuisines = get_all_cuisines()
            cuisine_options = ['All Cuisines'] + [c['cuisine_name'] for c in cuisines]
            selected_cuisine = st.selectbox(
                "What are you craving?",
                cuisine_options,
                label_visibility="collapsed"
            )
            st.caption("Choose a category or explore everything we offer")

        st.write("")
        if st.button("Browse Menu", type="primary", use_container_width=True, icon=":material/arrow_forward:"):
            st.session_state.selected_cuisine = selected_cuisine
            st.session_state.preference_submitted = True
            st.rerun()


# ============================================================
# UI: STAT STRIP
# ============================================================

def render_stat_strip():
    cart_count = get_cart_count()
    subtotal = calculate_subtotal(st.session_state.cart)
    totals = calculate_grand_total(subtotal)
    budget = to_float(st.session_state.get('budget', 0) or 0)

    budget_display = f"Rs. {budget:.0f}" if budget > 0 else "No Limit"

    # Pure inline-styled scrollable strip — works in any theme/dark mode
    st.markdown(f"""
    <div class="stat-strip" style="
        display: flex;
        gap: 0.8rem;
        margin-bottom: 1.5rem;
        overflow-x: auto;
        -webkit-overflow-scrolling: touch;
        scrollbar-width: none;
        padding-bottom: 4px;
    ">
        <div class="stat-card" style="
            flex: 0 0 auto;
            background: #FFFFFF;
            border-radius: 18px;
            padding: 1rem 1.2rem;
            box-shadow: 0 4px 16px rgba(0,0,0,0.07);
            border: 1px solid #E2E8F0;
        ">
            <div class="stat-icon">{icon('bag', 22)}</div>
            <div style="font-size: 1.5rem; font-weight: 800; color: var(--text-main); font-family: 'Outfit', sans-serif; margin: 0.2rem 0;">{cart_count}</div>
            <div style="font-size: 0.72rem; color: #64748B; text-transform: uppercase; letter-spacing: 0.5px; font-weight: 600;">Items in Cart</div>
        </div>
        <div class="stat-card" style="
            flex: 0 0 auto;
            background: #FFFFFF;
            border-radius: 18px;
            padding: 1rem 1.2rem;
            box-shadow: 0 4px 16px rgba(0,0,0,0.07);
            border: 1px solid #E2E8F0;
        ">
            <div class="stat-icon">{icon('wallet', 22)}</div>
            <div style="font-size: 1.3rem; font-weight: 800; color: var(--text-main); font-family: 'Outfit', sans-serif; margin: 0.2rem 0; white-space: nowrap;">Rs. {totals['grand_total']:.0f}</div>
            <div style="font-size: 0.72rem; color: #64748B; text-transform: uppercase; letter-spacing: 0.5px; font-weight: 600;">Current Total</div>
        </div>
        <div class="stat-card" style="
            flex: 0 0 auto;
            background: #FFFFFF;
            border-radius: 18px;
            padding: 1rem 1.2rem;
            box-shadow: 0 4px 16px rgba(0,0,0,0.07);
            border: 1px solid #E2E8F0;
        ">
            <div class="stat-icon">{icon('target', 22)}</div>
            <div style="font-size: 1.2rem; font-weight: 800; color: var(--accent); font-family: 'Outfit', sans-serif; margin: 0.2rem 0; white-space: nowrap;">{budget_display}</div>
            <div style="font-size: 0.72rem; color: #64748B; text-transform: uppercase; letter-spacing: 0.5px; font-weight: 600;">Your Budget</div>
        </div>
        <div class="stat-card" style="
            flex: 0 0 auto;
            background: #FFFFFF;
            border-radius: 18px;
            padding: 1rem 1.2rem;
            box-shadow: 0 4px 16px rgba(0,0,0,0.07);
            border: 1px solid #E2E8F0;
        ">
            <div class="stat-icon">{icon('utensils', 22)}</div>
            <div style="font-size: 0.9rem; font-weight: 800; color: var(--text-main); font-family: 'Outfit', sans-serif; margin: 0.2rem 0;">{st.session_state.selected_cuisine}</div>
            <div style="font-size: 0.72rem; color: #64748B; text-transform: uppercase; letter-spacing: 0.5px; font-weight: 600;">Category</div>
        </div>
    </div>
    """, unsafe_allow_html=True)


# ============================================================
# UI: INLINE CART PANEL (Now rendered inside Drawer)
# ============================================================

def render_cart_panel(in_drawer=False, show_actions=True):
    """
    Renders the cart. Now typically used inside the drawer.
    """
    cart_count = get_cart_count()

    if cart_count == 0:
        st.info("Your cart is currently empty. Add some delicious items from the menu!")
        return

    subtotal = calculate_subtotal(st.session_state.cart)
    totals = calculate_grand_total(subtotal)
    budget = to_float(st.session_state.get('budget', 0) or 0)

    if not in_drawer:
        st.markdown("")
        st.markdown(f"### {icon('bag')} Your Cart ({cart_count} items)", unsafe_allow_html=True)

    # Avoid adding additional border if we are inside the drawer
    container_border = False if in_drawer else True
    
    with st.container(border=container_border):
        # ---- Cart items ----
        for item_id, item in list(st.session_state.cart.items()):
            # Use 2-col layout: item info | action buttons stacked
            col_image, col_info, col_actions = st.columns([1, 3, 2])

            with col_image:
                image_source = item.get('image_url') or get_item_image_source({'item_name': item['name']})
                if image_source:
                    st.image(image_source, width=64)
                else:
                    st.markdown(f'<div class="cart-image-placeholder" aria-label="Food image">{icon("utensils", 24)}</div>', unsafe_allow_html=True)

            with col_info:
                st.markdown(
                    f"<div style='font-weight:700; font-size:1rem; color:var(--text-main);'>{item['name']}</div>"
                    f"<div style='font-size:0.85rem; color:#64748B; margin-top:2px;'>"
                    f"Rs. {item['price']:.0f} &times; {item['quantity']} "
                    f"= <strong>Rs. {item['price'] * item['quantity']:.0f}</strong></div>",
                    unsafe_allow_html=True
                )

            with col_actions:
                a1, a2, a3 = st.columns(3)
                with a1:
                    if st.button("", key=f"cart_inc_{item_id}", use_container_width=True, icon=":material/add:", help="Increase quantity"):
                        add_to_cart(item_id, item['name'], item['price'])
                        st.rerun()
                with a2:
                    if st.button("", key=f"cart_dec_{item_id}", use_container_width=True, icon=":material/remove:", help="Decrease quantity"):
                        remove_one_from_cart(item_id)
                        st.rerun()
                with a3:
                    if st.button("", key=f"cart_del_{item_id}", use_container_width=True, icon=":material/delete:", help="Remove item"):
                        remove_item_completely(item_id)
                        st.rerun()

            st.markdown("<hr style='margin:0.4rem 0; border:none; border-top:1px dashed #E2E8F0;'>", unsafe_allow_html=True)

        # ---- Bill breakdown ----
        st.markdown(f"""
        <div class="bill-card" style="margin-top: 1rem;">
            <div class="bill-row"><span>Subtotal</span><span>Rs. {totals['subtotal']:.2f}</span></div>
            <div class="bill-row"><span>Tax ({totals['tax_rate_pct']}%)</span><span>Rs. {totals['tax']:.2f}</span></div>
            <div class="bill-row"><span>Service ({totals['service_rate_pct']}%)</span><span>Rs. {totals['service_charge']:.2f}</span></div>
            <div class="bill-total-row"><span>Total</span><span>Rs. {totals['grand_total']:.2f}</span></div>
        </div>
        """, unsafe_allow_html=True)

        # ---- Budget Preference Section (Relocated into Cart) ----
        st.markdown("<div style='margin-top: 1rem;'></div>", unsafe_allow_html=True)
        with st.container(border=True):
            st.markdown(f"<h4 style='margin:0 0 0.5rem 0;'>{icon('wallet')} Budget Preference</h4>", unsafe_allow_html=True)
            current_budget = to_float(st.session_state.get('budget', 0) or 0)
            default_index = 0 if current_budget > 0 else 1

            budget_option = st.radio(
                "Budget",
                ["Set a budget", "No budget limit"],
                index=default_index,
                key="cart_budget_option_radio",
                label_visibility="collapsed",
                horizontal=True
            )

            if budget_option == "Set a budget":
                saved_slider_val = current_budget if current_budget >= 200.0 else 1000.0
                selected_budget = st.slider(
                    "Your budget (PKR)",
                    min_value=200.0,
                    max_value=5000.0,
                    value=float(saved_slider_val),
                    step=50.0,
                    format="Rs. %.0f",
                    key="cart_budget_slider"
                )
                tax_rate = float(os.getenv('TAX_RATE', 18)) / 100
                service_rate = float(os.getenv('SERVICE_CHARGE', 5)) / 100
                food_budget = round(selected_budget / (1 + tax_rate + service_rate), 2)
                st.caption(
                    f"Tax {int(tax_rate*100)}% + service {int(service_rate*100)}% included"
                )
                if st.session_state.get('budget') != selected_budget:
                    st.session_state.budget = selected_budget
                    st.session_state.budget_set = True
                    st.rerun()
            else:
                if st.session_state.get('budget', 0) != 0.0:
                    st.session_state.budget = 0.0
                    st.session_state.budget_set = False
                    st.rerun()

        # ---- Budget progress bar (if a budget limit is set) ----
        active_budget = to_float(st.session_state.get('budget', 0) or 0)
        if active_budget > 0:
            budget_status = check_budget_status(st.session_state.cart, active_budget)
            st.write("")
            render_budget_progress_bar(budget_status, active_budget)

            # ── Confirm Budget button ─────────────────────────────────────
            # Only shown when the customer has chosen "Set a budget".
            # It validates the cart total and either marks the budget as
            # confirmed (within budget) or opens the over-budget dialog.
            confirmed = st.session_state.get('budget_confirmed', False)
            confirmed_hash = st.session_state.get('budget_confirmed_cart_hash')
            current_hash = _cart_hash()
            # Auto-invalidate if cart changed since last confirmation
            if confirmed and confirmed_hash != current_hash:
                confirmed = False
                _invalidate_budget_confirmation()

            accepted_over = st.session_state.get('customer_accepted_overbudget', False)

            # Show green success banner when budget is confirmed and within limit
            if confirmed and not budget_status['is_over_budget']:
                st.markdown("""
                <div style="
                    background: #F0FDF4;
                    border: 1.5px solid #86EFAC;
                    border-radius: 14px;
                    padding: 0.75rem 1rem;
                    margin-top: 0.6rem;
                    font-weight: 700;
                    font-size: 0.92rem;
                    color: #166534;
                    display: flex;
                    align-items: center;
                    gap: 0.5rem;
                ">
                    ✓ Budget confirmed — click <em>Place Order</em> to continue
                </div>
                """, unsafe_allow_html=True)
            elif accepted_over:
                st.markdown("""
                <div style="
                    background: #FFFBEB;
                    border: 1.5px solid #FCD34D;
                    border-radius: 14px;
                    padding: 0.75rem 1rem;
                    margin-top: 0.6rem;
                    font-weight: 700;
                    font-size: 0.92rem;
                    color: #92400E;
                    display: flex;
                    align-items: center;
                    gap: 0.5rem;
                ">
                    ⚠ Going over budget — click <em>Place Order</em> to continue
                </div>
                """, unsafe_allow_html=True)

            st.write("")
            if st.button(
                "Confirm Budget",
                key="confirm_budget_btn",
                type="secondary",
                use_container_width=True,
                icon=":material/task_alt:",
                help="Validate your budget against the current cart total"
            ):
                handle_confirm_budget()
                st.rerun()

        if st.session_state.get('proceed_error'):
            st.error(st.session_state.proceed_error)
            st.session_state.proceed_error = None

    if show_actions:
        with st.container():
            st.markdown('<span id="sticky-footer"></span>', unsafe_allow_html=True)
            col1, col2 = st.columns(2)
            with col1:
                if st.button("Clear Cart", key="clear_cart_btn", use_container_width=True, icon=":material/delete_outline:"):
                    clear_cart()
                    st.rerun()
            with col2:
                if st.button("Place Order", key="checkout_btn", type="primary", use_container_width=True, icon=":material/check_circle:"):
                    handle_proceed_to_order()
                    st.rerun()


# ============================================================
# UI: DRAWER COMPONENT
# ============================================================

def render_drawer():
    is_open = st.session_state.get('show_cart_drawer', False)

    # Always render the outer container so Streamlit's DOM reconciler never
    # shifts subsequent elements (e.g. the floating cart button) after a
    # close event.  Visibility is controlled entirely by CSS via the two
    # sentinel span IDs: #cart-drawer-open (panel visible) and
    # #cart-drawer-closed (panel hidden / zero size).
    with st.container():
        if not is_open:
            # Invisible zero-size placeholder — keeps DOM position stable.
            st.markdown(
                '<span id="cart-drawer-closed" style="display:none;"></span>',
                unsafe_allow_html=True,
            )
            return

        # --- OPEN STATE ---
        st.markdown(
            '<span id="cart-drawer-open" style="display:none;"></span>',
            unsafe_allow_html=True,
        )

        # Drawer Header (Sticky)
        with st.container():
            st.markdown('<span id="sticky-header"></span>', unsafe_allow_html=True)
            d_col1, d_col2 = st.columns([4, 1])
            with d_col1:
                st.markdown(
                    f"<h3 style='margin:0;'>{icon('bag')} Your Cart "
                    f"<span style='color:#64748B; font-size:1.1rem;'>"
                    f"({get_cart_count()})</span></h3>",
                    unsafe_allow_html=True,
                )
            with d_col2:
                if st.button(
                    "",
                    key="close_drawer_btn",
                    use_container_width=True,
                    icon=":material/close:",
                    help="Close Cart",
                ):
                    st.session_state.show_cart_drawer = False
                    st.rerun()

        # Drawer Content: route based on state
        if st.session_state.order_placed:
            render_order_confirmation()
        elif st.session_state.show_alternatives:
            render_cart_panel(in_drawer=True, show_actions=False)
            render_alternatives()
        elif st.session_state.show_budget_dialog:
            render_cart_panel(in_drawer=True, show_actions=False)
            render_budget_dialog()
        else:
            render_cart_panel(in_drawer=True, show_actions=True)



def render_budget_progress_bar(budget_status, budget):
    if budget <= 0:
        return

    pct = min(100, (budget_status['grand_total'] / budget) * 100) if budget > 0 else 0

    if budget_status['is_over_budget']:
        fill_class = "progress-fill-over"
        status_class = "status-over"
        icon_name = "alert"
        msg = f"Over by Rs. {budget_status['over_by']:.2f}"
    elif pct >= 80:
        fill_class = "progress-fill-warn"
        status_class = "status-warn"
        icon_name = "alert"
        msg = f"Rs. {budget_status['under_by']:.2f} remaining"
    else:
        fill_class = "progress-fill-ok"
        status_class = "status-ok"
        icon_name = "check"
        msg = f"Rs. {budget_status['under_by']:.2f} remaining"

    st.markdown(f"""
    <div class="budget-progress-wrap">
        <div class="budget-progress-label">
            <span>Budget Usage</span>
            <span>{pct:.0f}%</span>
        </div>
        <div class="progress-track">
            <div class="{fill_class}" style="width:{pct}%;"></div>
        </div>
    </div>
    <div class="status-banner {status_class}">
        <span class="icon-label">{icon(icon_name)} {msg}</span>
    </div>
    """, unsafe_allow_html=True)


# ============================================================
# UI: MENU CARD  (KEY FIX IS HERE — context param added)
# ============================================================

def render_menu_item_card(item, col, context):
    """
    Render a single menu item card inside a Streamlit container for better integration.
    """
    with col:
        with st.container(border=True):
            badges_html = ""
            if item.get('is_best_seller'):
                badges_html += f'<span class="badge-bestseller">{icon("star", 13)} BEST SELLER</span>'
            if item.get('is_featured'):
                badges_html += f'<span class="badge-featured">{icon("sparkles", 13)} FEATURED</span>'

            reviews_html = ""
            if to_float(item.get('review_count', 0)) > 0:
                pos = int(to_float(item.get('positive_reviews', 0)))
                neg = int(to_float(item.get('negative_reviews', 0)))
                reviews_html = f'<div class="review-counts">{icon("thumb-up", 14)} {pos} &nbsp; {icon("thumb-down", 14)} {neg}</div>'

            image_source = get_item_image_source(item)

            if image_source:
                try:
                    st.image(image_source, use_container_width=True)
                except Exception:
                    st.markdown(f'<div class="menu-image-placeholder">{icon("utensils", 34)}</div>', unsafe_allow_html=True)
            else:
                st.markdown(f'<div class="menu-image-placeholder">{icon("utensils", 34)}</div>', unsafe_allow_html=True)

            html_content = f"""
<div style="padding: 0 0.2rem;">
    <div style="display: flex; gap: 8px; margin-bottom: 0.8rem; flex-wrap: wrap;">{badges_html}</div>
    <div style="font-size: 1.25rem; font-weight: 700; color: var(--secondary); margin-bottom: 0.4rem; font-family: 'Outfit', sans-serif;">
        {item['item_name']}
    </div>
    <div style="font-size: 0.9rem; color: var(--text-muted); margin-bottom: 1rem; min-height: 2.8rem; line-height: 1.5;">
        {item['description']}
    </div>
    <div style="display: flex; justify-content: space-between; align-items: center; margin-bottom: 1rem; padding-top: 1rem; border-top: 1px dashed var(--border-light);">
        <span style="font-size: 1.35rem; font-weight: 800; color: var(--secondary); font-family: 'Outfit', sans-serif;">Rs. {to_float(item['price']):.0f}</span>
        <span style="font-size: 0.9rem; color: #A96E00; font-weight: 700; background: #FFFBEB; padding: 6px 12px; border-radius: 14px; display:inline-flex; align-items:center; gap:4px;">{icon('star', 14)} {to_float(item['current_rating']):.1f}</span>
    </div>
    {reviews_html}
</div>
"""
            st.markdown(html_content, unsafe_allow_html=True)

            in_cart_qty = st.session_state.cart.get(item['item_id'], {}).get('quantity', 0)
            label = f"In Cart ({in_cart_qty}) — Add More" if in_cart_qty else "Add to Cart"

            unique_key = f"add_{context}_{item['item_id']}"

            if st.button(label, key=unique_key, use_container_width=True, type="primary" if in_cart_qty else "secondary", icon=":material/add_shopping_cart:"):
                add_to_cart(item['item_id'], item['item_name'], item['price'])
                st.session_state.cart[item['item_id']]['image_url'] = image_source
                st.toast(f"Added {item['item_name']}!")
                st.rerun()


def render_items_grid(items, context):
    """
    Render items in a 3-column grid.

    Args:
        items (list): Menu items to display
        context (str): Passed down to each card for unique keys
    """
    cols_per_row = 3
    for i in range(0, len(items), cols_per_row):
        cols = st.columns(cols_per_row)
        for j in range(cols_per_row):
            idx = i + j
            if idx < len(items):
                render_menu_item_card(items[idx], cols[j], context)


# ============================================================
# UI: MENU WITH TABS
# ============================================================

def render_menu():
    cuisines = get_all_cuisines()
    
    # Stats and Floating Cart Button
    render_stat_strip()
    
    with st.container():
        st.markdown('<span id="floating-cart-target"></span>', unsafe_allow_html=True)
        cart_badge = f"({get_cart_count()})" if get_cart_count() > 0 else ""
        if st.button(f"Cart {cart_badge}", key="toggle_drawer_btn", type="primary", icon=":material/shopping_cart:"):
            st.session_state.show_cart_drawer = not st.session_state.get('show_cart_drawer', False)
            st.rerun()

    tab_labels = ["All"] + [c['cuisine_name'] for c in cuisines]
    selected_cuisine_pref = st.session_state.get('selected_cuisine', 'All Cuisines')
    default_tab = selected_cuisine_pref if selected_cuisine_pref in tab_labels else "All"
    tabs = st.tabs(tab_labels, default=default_tab)

    # ---- "All" tab: context = "all" ----
    with tabs[0]:
        all_items = get_menu_items()
        if not all_items:
            render_empty_state("No menu items available")
        for cuisine in cuisines:
            c_items = [i for i in all_items if i['cuisine_id'] == cuisine['cuisine_id']]
            if c_items:
                st.markdown(f"#### {icon('utensils', 16)} {cuisine['cuisine_name']}", unsafe_allow_html=True)
                render_items_grid(c_items, context="all")
                st.write("")

    # ---- Individual cuisine tabs: context = "cuisine_<id>" ----
    for idx, cuisine in enumerate(cuisines):
        with tabs[idx + 1]:
            items = get_menu_items(cuisine_id=cuisine['cuisine_id'])
            st.caption(cuisine['description'])
            if items:
                render_items_grid(items, context=f"cuisine_{cuisine['cuisine_id']}")
            else:
                render_empty_state(f"No items in {cuisine['cuisine_name']}")


def render_empty_state(message):
    st.markdown(f"""
    <div class="empty-state">
        <div class="icon">{icon('utensils', 38)}</div>
        <p>{message}</p>
    </div>
    """, unsafe_allow_html=True)


# ============================================================
# UI: BUDGET EXCEEDED DIALOG
# ============================================================

def render_budget_dialog():
    budget = to_float(st.session_state.get('budget', 0))
    budget_status = check_budget_status(st.session_state.cart, budget)

    # Alert banner
    st.markdown(f"""
    <div style="
        background: #FEF2F2;
        border: 1.5px solid #FCA5A5;
        border-radius: 16px;
        padding: 1.1rem 1.4rem;
        margin-bottom: 1.4rem;
        font-weight: 700;
        font-size: 1rem;
        color: #991B1B;
        display: flex;
        align-items: center;
        gap: 0.7rem;
    ">
            {icon('alert', 18)} You're <strong>Rs. {budget_status['over_by']:.2f}</strong> over your Rs. {budget:.0f} budget
    </div>
    """, unsafe_allow_html=True)

    # Budget tiles — horizontally scrollable, no columns, fully mobile-safe
    st.markdown(f"""
    <div style="
        display: flex;
        gap: 0.8rem;
        margin-bottom: 1.5rem;
        overflow-x: auto;
        -webkit-overflow-scrolling: touch;
        scrollbar-width: none;
        padding-bottom: 4px;
    ">
        <div style="
            flex: 1;
            min-width: 110px;
            background: #F0FDF4;
            border-radius: 20px;
            padding: 1.3rem 1rem;
            text-align: center;
            border: 1.5px solid #86EFAC;
        ">
            <div style="margin-bottom: 0.5rem;">{icon('target', 28)}</div>
            <div style="font-size: clamp(1rem, 4vw, 1.4rem); font-weight: 800; color: #166534; font-family: 'Outfit', sans-serif; white-space: nowrap;">
                Rs. {budget:.0f}
            </div>
            <div style="font-size: 0.78rem; color: #166534; font-weight: 600; text-transform: uppercase; letter-spacing: 0.4px; margin-top: 0.3rem;">
                Your Budget
            </div>
        </div>
        <div style="
            flex: 1;
            min-width: 110px;
            background: #FBF8EF;
            border-radius: 20px;
            padding: 1.3rem 1rem;
            text-align: center;
            border: 1.5px solid #FCD34D;
        ">
            <div style="margin-bottom: 0.5rem;">{icon('wallet', 28)}</div>
            <div style="font-size: clamp(1rem, 4vw, 1.4rem); font-weight: 800; color: #92400E; font-family: 'Outfit', sans-serif; white-space: nowrap;">
                Rs. {budget_status['grand_total']:.0f}
            </div>
            <div style="font-size: 0.78rem; color: #92400E; font-weight: 600; text-transform: uppercase; letter-spacing: 0.4px; margin-top: 0.3rem;">
                Order Total
            </div>
        </div>
        <div style="
            flex: 1;
            min-width: 110px;
            background: #FEF2F2;
            border-radius: 20px;
            padding: 1.3rem 1rem;
            text-align: center;
            border: 1.5px solid #FCA5A5;
        ">
            <div style="margin-bottom: 0.5rem;">{icon('alert', 28)}</div>
            <div style="font-size: clamp(1rem, 4vw, 1.4rem); font-weight: 800; color: #991B1B; font-family: 'Outfit', sans-serif; white-space: nowrap;">
                Rs. {budget_status['over_by']:.0f}
            </div>
            <div style="font-size: 0.78rem; color: #991B1B; font-weight: 600; text-transform: uppercase; letter-spacing: 0.4px; margin-top: 0.3rem;">
                Over By
            </div>
        </div>
    </div>
    """, unsafe_allow_html=True)

    st.markdown("<p style='font-weight: 700; font-size: 1.1rem; color: var(--text-main); margin-bottom: 0.8rem;'>What would you like to do?</p>", unsafe_allow_html=True)

    col1, col2 = st.columns(2)
    with col1:
        with st.container(border=True):
            st.markdown(f"""
            <div style="text-align: center; padding: 0.5rem 0;">
                <div style="margin-bottom: 0.4rem;">{icon('wallet', 26)}</div>
                <div style="font-weight: 700; font-size: 1rem; color: var(--text-main); margin-bottom: 0.3rem;">Continue Anyway</div>
            </div>
            """, unsafe_allow_html=True)
            if st.button("Go Over Budget", key="dlg_go_over", use_container_width=True, icon=":material/warning:"):
                # Record acceptance — Place Order button will do the actual submission
                st.session_state.customer_accepted_overbudget = True
                st.session_state.budget_confirmed = True
                st.session_state.budget_confirmed_cart_hash = _cart_hash()
                st.session_state.show_budget_dialog = False
                st.session_state.show_alternatives = False
                st.rerun()

    with col2:
        with st.container(border=True):
            st.markdown(f"""
            <div style="text-align: center; padding: 0.5rem 0;">
                <div style="margin-bottom: 0.4rem;">{icon('sparkles', 26)}</div>
                <div style="font-weight: 700; font-size: 1rem; color: var(--text-main); margin-bottom: 0.3rem;">Find Alternatives</div>
            </div>
            """, unsafe_allow_html=True)
            if st.button("Show Alternatives", key="dlg_find_alt", type="primary", use_container_width=True, icon=":material/search:"):
                alternatives = generate_alternative_suggestions(st.session_state.cart, budget)
                st.session_state.alternatives = alternatives
                st.session_state.show_alternatives = True
                st.rerun()

    st.write("")
    # Place Order is the final action — render it here so it's always accessible
    with st.container():
        st.markdown('<span id="sticky-footer"></span>', unsafe_allow_html=True)
        col_a, col_b = st.columns(2)
        with col_a:
            if st.button("Back to Cart", key="dlg_back_to_cart", use_container_width=True, icon=":material/arrow_back:"):
                st.session_state.show_budget_dialog = False
                st.rerun()
        with col_b:
            if st.button("Place Order", key="dlg_place_order", type="primary", use_container_width=True, icon=":material/check_circle:"):
                handle_proceed_to_order()
                st.rerun()


# ============================================================
# UI: ALTERNATIVES
# ============================================================

def render_alternatives():
    budget = to_float(st.session_state.get('budget', 0))
    alternatives = st.session_state.get('alternatives', [])

    st.markdown(f"""
    <div style="margin-bottom: 0.5rem;">
        <div style="font-size: 1.6rem; font-weight: 800; color: var(--text-main); font-family: 'Outfit', sans-serif; margin-bottom: 0.2rem;">
            {icon('sparkles', 24)} Smart Alternatives
        </div>
        <div style="font-size: 0.9rem; color: #64748B;">
            Swap expensive items for similar, budget-friendly options
        </div>
    </div>
    """, unsafe_allow_html=True)

    if not alternatives:
        render_empty_state("No suitable alternatives found within your budget")
        col1, col2 = st.columns(2)
        with col1:
            if st.button("Go Over Budget", key="noalt_go_over", use_container_width=True, icon=":material/warning:"):
                # Accept over-budget; Place Order completes the submission
                st.session_state.customer_accepted_overbudget = True
                st.session_state.budget_confirmed = True
                st.session_state.budget_confirmed_cart_hash = _cart_hash()
                st.session_state.show_alternatives = False
                st.session_state.show_budget_dialog = False
                st.rerun()
        with col2:
            if st.button("Edit Cart", key="noalt_edit_cart", use_container_width=True, icon=":material/edit:"):
                st.session_state.show_alternatives = False
                st.session_state.show_budget_dialog = False
                st.rerun()
        return

    for idx, s in enumerate(alternatives):
        fits = s['fits_budget']
        border_color = "#86EFAC" if fits else "#FCD34D"
        bg_color = "#F0FDF4" if fits else "#FFFBEB"
        badge_bg = "#DCFCE7" if fits else "#FEF9C3"
        badge_color = "#166534" if fits else "#713F12"
        badge_text = "Fits your budget" if fits else f"Total: Rs. {s['new_grand_total']:.0f}"

        card_html = (
            f'<div style="background:{bg_color}; border:1.5px solid {border_color}; border-radius:20px; padding:1.3rem 1.3rem 1rem; margin-bottom:0.4rem;">'
            f'<div style="font-size:0.82rem; color:#64748B; margin-bottom:0.6rem; font-weight:500;">'
            f'Replace &nbsp;<strong style="color:var(--text-main);">{s["replace_item_name"]}</strong>&nbsp;'
            f'<span style="background:#FEE2E2; color:#991B1B; padding:2px 8px; border-radius:20px; font-size:0.78rem; font-weight:600;">Rs. {s["replace_item_price"]:.0f}</span>'
            f'</div>'
            f'<div style="font-size:1.15rem; font-weight:800; color:var(--text-main); font-family:Outfit,sans-serif; margin-bottom:0.3rem;">'
            f'{s["alternative_name"]}'
            f'</div>'
            f'<div style="font-size:0.85rem; color:#64748B; margin-bottom:0.8rem; line-height:1.5;">'
            f'{s["alternative_desc"]}'
            f'</div>'
            f'<div style="display:flex; justify-content:space-between; align-items:center; flex-wrap:wrap; gap:0.5rem;">'
            f'<div style="display:flex; align-items:center; gap:0.8rem;">'
            f'<span style="font-size:1.2rem; font-weight:800; color:var(--accent); font-family:Outfit,sans-serif;">Rs. {s["alternative_price"]:.0f}</span>'
            f'<span style="background:#FFFBEB; color:#92400E; padding:4px 10px; border-radius:12px; font-size:0.82rem; font-weight:700;">{icon("star", 13)} {s["alternative_rating"]:.1f}</span>'
            f'<span style="font-size:0.82rem; color:#64748B;">{s["alternative_cuisine"]}</span>'
            f'</div>'
            f'<div style="background:{badge_bg}; color:{badge_color}; padding:4px 12px; border-radius:20px; font-size:0.8rem; font-weight:700;">'
            f'Save Rs. {s["total_savings"]:.0f} | {badge_text}'
            f'</div>'
            f'</div>'
            f'</div>'
        )
        st.markdown(card_html, unsafe_allow_html=True)

        if st.button("Apply This Swap", key=f"apply_alt_{idx}", type="primary", use_container_width=True, icon=":material/swap_horiz:"):
            new_cart = apply_alternative(
                st.session_state.cart, s['replace_item_id'],
                s['alternative_id'], s['alternative_name'], s['alternative_price']
            )
            st.session_state.cart = new_cart
            # Applying a swap changes the cart → invalidate previous confirmation
            _invalidate_budget_confirmation()
            st.session_state.show_alternatives = False
            st.session_state.show_budget_dialog = False
            st.success(f"Replaced with {s['alternative_name']}! Please confirm budget again.")
            st.rerun()

    st.write("")

    with st.container():
        st.markdown('<span id="sticky-footer"></span>', unsafe_allow_html=True)
        # Bottom action buttons — responsive 2-col layout
        col1, col2 = st.columns(2)
        with col1:
            if st.button("Edit Cart", key="alt_edit_cart", use_container_width=True, icon=":material/edit:"):
                st.session_state.show_alternatives = False
                st.session_state.show_budget_dialog = False
                st.rerun()
        with col2:
            if st.button("Go Over Budget", key="alt_go_over", use_container_width=True, icon=":material/warning:"):
                # Accept over-budget; Place Order completes the submission
                st.session_state.customer_accepted_overbudget = True
                st.session_state.budget_confirmed = True
                st.session_state.budget_confirmed_cart_hash = _cart_hash()
                st.session_state.show_alternatives = False
                st.session_state.show_budget_dialog = False
                st.rerun()

        st.write("")
        if st.button("Place Order", key="alt_place_order", type="primary", use_container_width=True, icon=":material/check_circle:"):
            handle_proceed_to_order()
            st.rerun()


# ============================================================
# UI: ORDER CONFIRMATION
# ============================================================

def render_order_confirmation():
    st.markdown(f"""
    <div style="text-align: center; padding: 2rem 1rem;">
        <div style="margin-bottom: 0.8rem;">{icon('check', 44)}</div>
        <h1 style="font-size: clamp(1.5rem, 5vw, 2.2rem); color: #173A32; margin-bottom: 0.5rem;">Order Placed!</h1>
        <p style="color: #64748B; font-size: clamp(0.9rem, 3vw, 1.05rem); margin-bottom: 1.2rem;">Your meal is on its way to the kitchen.</p>
        <div style="
            display: inline-block;
            background: #FBF8EF;
            color: #173A32;
            padding: 0.7rem 1.8rem;
            border-radius: 30px;
            font-weight: 700;
            font-size: 1.1rem;
            border: 1.5px solid #E2E8F0;
            margin-bottom: 2rem;
        ">Order #{st.session_state.last_order_id}</div>
    </div>
    """, unsafe_allow_html=True)

    # Status tiles — stacked in a scrollable row for mobile
    st.markdown(f"""
    <div style="
        display: flex;
        gap: 1rem;
        overflow-x: auto;
        -webkit-overflow-scrolling: touch;
        scrollbar-width: none;
        padding-bottom: 4px;
        margin-bottom: 1.5rem;
    ">
        <div style="flex: 1; min-width: 100px; background: #ECFDF5; border-radius: 20px; padding: 1.3rem 1rem; text-align: center; border: 1.5px solid #6EE7B7;">
            <div style="margin-bottom: 0.5rem;">{icon('chef', 28)}</div>
            <div style="font-weight: 700; color: #065F46; font-size: 0.95rem;">Preparing</div>
        </div>
        <div style="flex: 1; min-width: 100px; background: #FBF8EF; border-radius: 20px; padding: 1.3rem 1rem; text-align: center; border: 1.5px solid #D99A1B;">
            <div style="margin-bottom: 0.5rem;">{icon('clock', 28)}</div>
            <div style="font-weight: 700; color: #92400E; font-size: 0.95rem;">~20-30 min</div>
        </div>
        <div style="flex: 1; min-width: 100px; background: #F0F9FF; border-radius: 20px; padding: 1.3rem 1rem; text-align: center; border: 1.5px solid #7DD3FC;">
            <div style="margin-bottom: 0.5rem;">{icon('clipboard', 28)}</div>
            <div style="font-weight: 700; color: #0C4A6E; font-size: 0.95rem;">Sit Back!</div>
        </div>
    </div>
    """, unsafe_allow_html=True)

    col1, col2 = st.columns(2)
    with col1:
        if st.button("Order More", key="confirm_order_more", use_container_width=True, icon=":material/restaurant:"):
            st.session_state.order_placed = False
            st.session_state.preference_submitted = False
            st.session_state.budget_set = False
            st.rerun()
    with col2:
        st.button("Waiting...", key="confirm_waiting", disabled=True, use_container_width=True, icon=":material/hourglass_empty:")

    col3, col4 = st.columns(2)
    with col3:
        if st.button("Call for Waiter", key="confirm_call_waiter", use_container_width=True, icon=":material/notifications:"):
            pass
    with col4:
        if st.button("Cancel Order", key="confirm_cancel_order", use_container_width=True, icon=":material/cancel:"):
            pass


# ============================================================
# MAIN APP
# ============================================================

def main():
    initialize_session_state()

    query_params = st.query_params
    table_id = query_params.get('table_id', None)

    if not table_id:
        st.markdown(f"""
        <div class="pref-hero" style="padding-top: 4rem; padding-bottom: 3rem;">
            <img class="welcome-logo" src="{get_logo_data_uri()}" alt="SmartDine" />
            <h1 style="font-size: 2rem; margin-bottom: 1rem;">Welcome to SmartDine</h1>
            <p style="font-size: 1.2rem; color: var(--text-muted); margin-bottom: 2rem;">Please select a table to begin your dining experience</p>
        </div>
        """, unsafe_allow_html=True)
        
        tables = execute_query_dict("SELECT * FROM tables WHERE is_active = TRUE ORDER BY table_number")
        
        if tables:
            st.markdown('<div style="max-width: 900px; margin: 0 auto; text-align: center; margin-bottom: 2rem;"><h3 style="color: var(--secondary); font-family: \'Outfit\', sans-serif;">Active Tables</h3></div>', unsafe_allow_html=True)
            
            # Use Streamlit columns for displaying tables
            cols_per_row = 3
            for i in range(0, len(tables), cols_per_row):
                cols = st.columns(cols_per_row, gap="large")
                for j in range(cols_per_row):
                    idx = i + j
                    if idx < len(tables):
                        table = tables[idx]
                        with cols[j]:
                            with st.container(border=True):
                                st.markdown(f"""
                                <div style="text-align: center; padding: 1.5rem 0.5rem;">
                                    <div style="margin-bottom: 1rem;">{icon('table', 34)}</div>
                                    <h2 style="margin: 0 0 0.5rem 0; color: var(--secondary); font-family: 'Outfit', sans-serif;">Table {table['table_number']}</h2>
                                    <p style="margin: 0 0 1.5rem 0; color: var(--text-muted); font-size: 0.95rem;">{table['seating_capacity']} Seats Available</p>
                                    <a href="/?table_id={table['table_id']}" target="_self" style="text-decoration: none; display: block; background: var(--primary); color: white; padding: 0.8rem; border-radius: 20px; font-weight: 600; font-family: 'Inter', sans-serif; box-shadow: 0 4px 10px rgba(11, 74, 59, 0.24);">
                                        Select Table
                                    </a>
                                </div>
                                """, unsafe_allow_html=True)
                st.write("") # spacing between rows
        else:
            st.info("No active tables found. Please check database.")
            st.info("**Testing?** Add `?table_id=1` to the URL")
        return

    st.session_state.table_id = int(table_id)
    table_info = get_table_info(table_id)

    if not table_info:
        st.error("Invalid table. Please scan a valid QR code.")
        return

    render_app_header(table_info)

    # ---- Screen routing ----
    if st.session_state.order_placed:
        render_drawer()
        render_menu()
        return

    if st.session_state.show_alternatives or st.session_state.show_budget_dialog:
        # If they are in the over-budget flow, make sure the drawer is open
        st.session_state.show_cart_drawer = True
        render_drawer()
        render_menu()
        return

    if not st.session_state.preference_submitted:
        render_preference_form()
        return

    # ---- Normal browsing mode ----
    render_drawer()
    render_menu()


if __name__ == "__main__":
    main()