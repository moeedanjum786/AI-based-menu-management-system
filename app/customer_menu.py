"""
Smart Menu System - Customer Interface (Modern UI)
Fixed:
  - Duplicate button key errors across tabs
  - Cart now renders INLINE on main page (not sidebar)
    so it's always visible, especially on mobile phones
"""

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
from utils.styles import load_custom_css, cuisine_emoji
import os
from dotenv import load_dotenv

load_dotenv()

# ============================================================
# PAGE CONFIGURATION
# ============================================================
st.set_page_config(
    page_title="Smart Dine | Dine Digital",
    page_icon="🍽️",
    layout="wide",
    initial_sidebar_state="collapsed"   # we no longer use sidebar for cart
)

load_custom_css()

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
        'proceed_error': None
    }
    for key, value in defaults.items():
        if key not in st.session_state:
            st.session_state[key] = value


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
            'quantity': 1
        }


def remove_one_from_cart(item_id):
    if item_id in st.session_state.cart:
        if st.session_state.cart[item_id]['quantity'] > 1:
            st.session_state.cart[item_id]['quantity'] -= 1
        else:
            del st.session_state.cart[item_id]


def remove_item_completely(item_id):
    """Remove an item from cart regardless of quantity"""
    if item_id in st.session_state.cart:
        del st.session_state.cart[item_id]


def clear_cart():
    st.session_state.cart = {}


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


def handle_proceed_to_order():
    """Handle checkout button - places order or shows budget dialog"""
    if not st.session_state.cart:
        st.session_state.proceed_error = "Your cart is empty. Add items first."
        return

    budget = to_float(st.session_state.get('budget', 0) or 0)

    if budget <= 0:
        success = place_order(st.session_state.table_id, 0.0, False, False)
        if not success:
            st.session_state.proceed_error = "Failed to place order. Try again."
        return

    budget_status = check_budget_status(st.session_state.cart, budget)

    if budget_status['is_over_budget']:
        st.session_state.show_budget_dialog = True
        st.session_state.show_alternatives = False
    else:
        success = place_order(st.session_state.table_id, budget, False, False)
        if not success:
            st.session_state.proceed_error = "Failed to place order. Try again."


# ============================================================
# UI: HEADER
# ============================================================

def render_app_header(table_info):
    st.markdown(f"""
    <div class="app-header">
        <div class="app-header-brand">
            <span style="font-size:1.8rem;">🍽️</span>
            <h1>Smart<span style="color:#FF5A5F;">Menu</span></h1>
        </div>
        <div style="display:flex; gap:0.6rem; align-items:center;">
            <span class="app-header-badge">👥 {table_info['seating_capacity']} Seats</span>
            <span class="table-pill">📍 Table {table_info['table_number']}</span>
        </div>
    </div>
    """, unsafe_allow_html=True)


# ============================================================
# UI: PREFERENCE SCREEN
# ============================================================

def render_preference_form():
    st.markdown("""
    <div class="pref-hero">
        <h1>What would you like today? 👋</h1>
        <p>Enter your preferences and we'll create the perfect menu for you</p>
    </div>
    """, unsafe_allow_html=True)

    col1, col2 = st.columns(2, gap="large")

    with col1:
        st.markdown('<div class="pref-card">', unsafe_allow_html=True)
        st.markdown("### 🍴 Cuisine Preference")
        cuisines = get_all_cuisines()
        cuisine_options = ['All Cuisines'] + [c['cuisine_name'] for c in cuisines]
        selected_cuisine = st.selectbox(
            "What are you craving?",
            cuisine_options,
            label_visibility="collapsed"
        )
        st.caption("Choose a category or explore everything we offer")
        st.markdown('</div>', unsafe_allow_html=True)

    with col2:
        st.markdown('<div class="pref-card">', unsafe_allow_html=True)
        st.markdown("### 💰 Budget Preference")
        budget_option = st.radio(
            "Budget",
            ["Set a budget", "No budget limit"],
            label_visibility="collapsed",
            horizontal=True
        )

        budget = 0.0
        if budget_option == "Set a budget":
            budget = st.slider(
                "Your budget (PKR)",
                min_value=200.0,
                max_value=5000.0,
                value=1000.0,
                step=50.0,
                format="Rs. %.0f"
            )
            tax_rate = float(os.getenv('TAX_RATE', 16)) / 100
            service_rate = float(os.getenv('SERVICE_CHARGE', 5)) / 100
            food_budget = round(budget / (1 + tax_rate + service_rate), 2)
            st.caption(
                
                f"💡 ({int(tax_rate*100)}% tax + {int(service_rate*100)}% service charges included)"
            )
        st.markdown('</div>', unsafe_allow_html=True)

    st.write("")
    col1, col2, col3 = st.columns([1.2, 1, 1.2])
    with col2:
        if st.button("🚀 Browse Menu", type="primary", use_container_width=True):
            st.session_state.selected_cuisine = selected_cuisine
            st.session_state.budget = budget if budget_option == "Set a budget" else 0.0
            st.session_state.budget_set = True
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

    st.markdown(f"""
    <div class="stat-strip">
        <div class="stat-card">
            <div class="stat-icon">🛒</div>
            <div class="stat-value">{cart_count}</div>
            <div class="stat-label">Items in Cart</div>
        </div>
        <div class="stat-card">
            <div class="stat-icon">💵</div>
            <div class="stat-value">Rs. {totals['grand_total']:.0f}</div>
            <div class="stat-label">Current Total</div>
        </div>
        <div class="stat-card">
            <div class="stat-icon">🎯</div>
            <div class="stat-value">{budget_display}</div>
            <div class="stat-label">Your Budget</div>
        </div>
        <div class="stat-card">
            <div class="stat-icon">🍴</div>
            <div class="stat-value" style="font-size:1rem;">{st.session_state.selected_cuisine}</div>
            <div class="stat-label">Category</div>
        </div>
    </div>
    """, unsafe_allow_html=True)


# ============================================================
# UI: INLINE CART PANEL (replaces sidebar - always visible!)
# ============================================================

def render_cart_panel():
    """
    Renders the cart DIRECTLY on the main page content.

    WHY NOT st.sidebar?
    Streamlit's sidebar is collapsed by default on mobile
    screens (<768px width). Since customers access this app
    by scanning a QR code on their PHONE, a sidebar cart would
    often go unnoticed. Placing the cart inline guarantees
    it is always visible immediately after adding an item,
    right at the top of the page (since Streamlit reruns
    scroll back to top).
    """
    cart_count = get_cart_count()

    if cart_count == 0:
        return

    subtotal = calculate_subtotal(st.session_state.cart)
    totals = calculate_grand_total(subtotal)
    budget = to_float(st.session_state.get('budget', 0) or 0)

    st.markdown("---")

    # Sticky-feeling summary bar (always visible, collapsible details)
    with st.expander(
        f"🛒 Your Cart — {cart_count} item(s) — Rs. {totals['grand_total']:.2f}  (tap to view/edit)",
        expanded=True
    ):
        # ---- Cart items ----
        for item_id, item in list(st.session_state.cart.items()):
            col1, col2, col3, col4 = st.columns([4, 1, 1, 1])

            with col1:
                st.markdown(f"**{item['name']}**")
                st.caption(
                    f"Rs. {item['price']:.0f} × {item['quantity']} "
                    f"= Rs. {item['price'] * item['quantity']:.0f}"
                )

            with col2:
                if st.button("➕", key=f"cart_inc_{item_id}"):
                    add_to_cart(item_id, item['name'], item['price'])
                    st.rerun()

            with col3:
                if st.button("➖", key=f"cart_dec_{item_id}"):
                    remove_one_from_cart(item_id)
                    st.rerun()

            with col4:
                if st.button("🗑️", key=f"cart_del_{item_id}"):
                    remove_item_completely(item_id)
                    st.rerun()

        st.markdown("---")

        # ---- Bill breakdown ----
        st.markdown(f"""
        <div class="bill-card">
            <div class="bill-row"><span>Subtotal</span><span>Rs. {totals['subtotal']:.2f}</span></div>
            <div class="bill-row"><span>Tax ({totals['tax_rate_pct']}%)</span><span>Rs. {totals['tax']:.2f}</span></div>
            <div class="bill-row"><span>Service ({totals['service_rate_pct']}%)</span><span>Rs. {totals['service_charge']:.2f}</span></div>
            <div class="bill-total-row"><span>Total</span><span>Rs. {totals['grand_total']:.2f}</span></div>
        </div>
        """, unsafe_allow_html=True)

        # ---- Budget progress ----
        if budget > 0:
            budget_status = check_budget_status(st.session_state.cart, budget)
            st.write("")
            render_budget_progress_bar(budget_status, budget)

        if st.session_state.get('proceed_error'):
            st.error(st.session_state.proceed_error)
            st.session_state.proceed_error = None

        st.write("")
        col1, col2 = st.columns(2)
        with col1:
            if st.button("🗑️ Clear Cart", key="clear_cart_btn", use_container_width=True):
                clear_cart()
                st.session_state.show_budget_dialog = False
                st.session_state.show_alternatives = False
                st.rerun()
        with col2:
            if st.button("✅ Checkout →", key="checkout_btn", type="primary", use_container_width=True):
                handle_proceed_to_order()
                st.rerun()


def render_budget_progress_bar(budget_status, budget):
    if budget <= 0:
        return

    pct = min(100, (budget_status['grand_total'] / budget) * 100) if budget > 0 else 0

    if budget_status['is_over_budget']:
        fill_class = "progress-fill-over"
        status_class = "status-over"
        icon = "🚨"
        msg = f"Over by Rs. {budget_status['over_by']:.2f}"
    elif pct >= 80:
        fill_class = "progress-fill-warn"
        status_class = "status-warn"
        icon = "⚠️"
        msg = f"Rs. {budget_status['under_by']:.2f} remaining"
    else:
        fill_class = "progress-fill-ok"
        status_class = "status-ok"
        icon = "✅"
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
        {icon} {msg}
    </div>
    """, unsafe_allow_html=True)


# ============================================================
# UI: MENU CARD  (KEY FIX IS HERE — context param added)
# ============================================================

def render_menu_item_card(item, col, context):
    """
    Render a single menu item card.

    Args:
        item (dict): Menu item data
        col: Streamlit column to render into
        context (str): Unique string identifying WHERE this card
                       is being rendered (e.g. "all" or "cuisine_3").
                       This is required because st.tabs() renders
                       every tab's content in the same script run,
                       so the SAME item can appear in both the
                       "All" tab and its own cuisine tab at once.
                       Without a context-based key, Streamlit sees
                       two buttons with the same key and crashes.
    """
    with col:
        badges_html = ""
        if item.get('is_best_seller'):
            badges_html += '<span class="badge-bestseller">⭐ BEST SELLER</span>'
        if item.get('is_featured'):
            badges_html += '<span class="badge-featured">✨ FEATURED</span>'

        reviews_html = ""
        if to_float(item.get('review_count', 0)) > 0:
            pos = int(to_float(item.get('positive_reviews', 0)))
            neg = int(to_float(item.get('negative_reviews', 0)))
            reviews_html = f'<div class="menu-card-reviews">👍 {pos} &nbsp; 👎 {neg}</div>'

        emoji = cuisine_emoji(item.get('cuisine_name', ''))

        st.markdown(f"""
        <div class="menu-card">
            <div class="menu-card-image">{emoji}</div>
            <div class="menu-card-body">
                <div class="menu-card-badges">{badges_html}</div>
                <div class="menu-card-title">{item['item_name']}</div>
                <div class="menu-card-desc">{item['description']}</div>
                <div class="menu-card-footer">
                    <span class="menu-card-price">Rs. {to_float(item['price']):.0f}</span>
                    <span class="menu-card-rating">⭐ {to_float(item['current_rating']):.1f}</span>
                </div>
                {reviews_html}
            </div>
        </div>
        """, unsafe_allow_html=True)

        in_cart_qty = st.session_state.cart.get(item['item_id'], {}).get('quantity', 0)
        label = f"✓ In Cart ({in_cart_qty}) — Add More" if in_cart_qty else "➕ Add to Cart"

        # ── UNIQUE KEY: includes context + item_id ──
        unique_key = f"add_{context}_{item['item_id']}"

        if st.button(label, key=unique_key, use_container_width=True):
            add_to_cart(item['item_id'], item['item_name'], item['price'])
            st.toast(f"Added {item['item_name']}!", icon="🛒")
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
    render_stat_strip()

    tab_labels = ["🍽️ All"] + [
        f"{cuisine_emoji(c['cuisine_name'])} {c['cuisine_name']}" for c in cuisines
    ]
    tabs = st.tabs(tab_labels)

    # ---- "All" tab: context = "all" ----
    with tabs[0]:
        all_items = get_menu_items()
        if not all_items:
            render_empty_state("No menu items available")
        for cuisine in cuisines:
            c_items = [i for i in all_items if i['cuisine_id'] == cuisine['cuisine_id']]
            if c_items:
                st.markdown(f"#### {cuisine_emoji(cuisine['cuisine_name'])} {cuisine['cuisine_name']}")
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
        <div class="icon">🍽️</div>
        <p>{message}</p>
    </div>
    """, unsafe_allow_html=True)


# ============================================================
# UI: BUDGET EXCEEDED DIALOG
# ============================================================

def render_budget_dialog():
    budget = to_float(st.session_state.get('budget', 0))
    budget_status = check_budget_status(st.session_state.cart, budget)

    st.markdown(f"""
    <div class="status-banner status-over" style="font-size:1.1rem; justify-content:center; padding:1.2rem;">
        🚨 You're Rs. {budget_status['over_by']:.2f} over your Rs. {budget:.0f} budget
    </div>
    """, unsafe_allow_html=True)

    col1, col2, col3 = st.columns(3)
    with col1:
        st.markdown(f"""
        <div class="info-tile"><div class="tile-icon">🎯</div>
        <strong>Rs. {budget:.0f}</strong><div style="color:#888; font-size:0.8rem;">Your Budget</div></div>
        """, unsafe_allow_html=True)
    with col2:
        st.markdown(f"""
        <div class="info-tile"><div class="tile-icon">💳</div>
        <strong>Rs. {budget_status['grand_total']:.2f}</strong><div style="color:#888; font-size:0.8rem;">Order Total</div></div>
        """, unsafe_allow_html=True)
    with col3:
        st.markdown(f"""
        <div class="info-tile"><div class="tile-icon">⚠️</div>
        <strong style="color:#EF4444;">Rs. {budget_status['over_by']:.2f}</strong><div style="color:#888; font-size:0.8rem;">Over By</div></div>
        """, unsafe_allow_html=True)

    st.write("")
    st.markdown("### What would you like to do?")

    col1, col2 = st.columns(2)
    with col1:
        st.markdown("""
        <div class="pref-card" style="border-color:#EF4444; text-align:center;">
            <h3 style="justify-content:center;">💳 Continue Anyway</h3>
            <p style="color:#888; font-size:0.85rem;">Keep your order and pay the full amount</p>
        </div>
        """, unsafe_allow_html=True)
        st.write("")
        if st.button("✅ Yes, Go Over Budget", key="dlg_go_over", use_container_width=True):
            place_order(st.session_state.table_id, budget, True, True)
            st.rerun()

    with col2:
        st.markdown("""
        <div class="pref-card" style="border-color:#10B981; text-align:center;">
            <h3 style="justify-content:center;">🔄 Find Alternatives</h3>
            <p style="color:#888; font-size:0.85rem;">See budget-friendly swaps</p>
        </div>
        """, unsafe_allow_html=True)
        st.write("")
        if st.button("🔍 Show Alternatives", key="dlg_find_alt", type="primary", use_container_width=True):
            alternatives = generate_alternative_suggestions(st.session_state.cart, budget)
            st.session_state.alternatives = alternatives
            st.session_state.show_alternatives = True
            st.rerun()

    st.write("")
    if st.button("🛒 Back to Edit Cart", key="dlg_back_to_cart", use_container_width=True):
        st.session_state.show_budget_dialog = False
        st.rerun()


# ============================================================
# UI: ALTERNATIVES
# ============================================================

def render_alternatives():
    budget = to_float(st.session_state.get('budget', 0))
    alternatives = st.session_state.get('alternatives', [])

    st.markdown("## 🔄 Smart Alternatives")
    st.caption("Swap expensive items for similar, budget-friendly options")

    if not alternatives:
        render_empty_state("No suitable alternatives found within your budget")
        col1, col2 = st.columns(2)
        with col1:
            if st.button("💳 Go Over Budget", key="noalt_go_over", use_container_width=True):
                place_order(st.session_state.table_id, budget, True, True)
                st.rerun()
        with col2:
            if st.button("🛒 Edit Cart", key="noalt_edit_cart", use_container_width=True):
                st.session_state.show_alternatives = False
                st.session_state.show_budget_dialog = False
                st.rerun()
        return

    for idx, s in enumerate(alternatives):
        card_class = "alt-card" if s['fits_budget'] else "alt-card-partial"
        fits_label = "✅ Fits your budget!" if s['fits_budget'] else f"New total: Rs. {s['new_grand_total']:.2f}"

        st.markdown(f"""
        <div class="{card_class}">
            <p class="alt-replace-label">Replace <strong>{s['replace_item_name']}</strong> (Rs. {s['replace_item_price']:.0f})</p>
            <div class="alt-name">{s['alternative_name']}</div>
            <p style="color:#666; font-size:0.85rem; margin:0;">{s['alternative_desc']}</p>
            <p style="margin:0.5rem 0;">
                <span class="menu-card-price">Rs. {s['alternative_price']:.0f}</span>
                &nbsp; ⭐ {s['alternative_rating']:.1f} &nbsp; | &nbsp; {s['alternative_cuisine']}
            </p>
            <p style="margin:0; font-weight:600; font-size:0.85rem;">
                💰 Save Rs. {s['total_savings']:.2f} &nbsp;|&nbsp; {fits_label}
            </p>
        </div>
        """, unsafe_allow_html=True)

        if st.button(f"✅ Apply This Swap", key=f"apply_alt_{idx}", use_container_width=True):
            new_cart = apply_alternative(
                st.session_state.cart, s['replace_item_id'],
                s['alternative_id'], s['alternative_name'], s['alternative_price']
            )
            st.session_state.cart = new_cart
            st.session_state.show_alternatives = False
            st.session_state.show_budget_dialog = False
            st.success(f"Replaced with {s['alternative_name']}!")
            st.rerun()

    st.write("")
    col1, col2, col3 = st.columns(3)
    with col1:
        if st.button("💳 Go Over Budget Anyway", key="alt_go_over", use_container_width=True):
            place_order(st.session_state.table_id, budget, True, True)
            st.rerun()
    with col2:
        if st.button("🛒 Edit Cart", key="alt_edit_cart", use_container_width=True):
            st.session_state.show_alternatives = False
            st.session_state.show_budget_dialog = False
            st.rerun()
    with col3:
        budget_now = check_budget_status(st.session_state.cart, budget)
        if not budget_now['is_over_budget']:
            if st.button("✅ Confirm Order", key="alt_confirm", type="primary", use_container_width=True):
                place_order(st.session_state.table_id, budget, False, False)
                st.rerun()


# ============================================================
# UI: ORDER CONFIRMATION
# ============================================================

def render_order_confirmation():
    st.markdown(f"""
    <div class="confirm-wrap">
        <div class="confirm-icon">🎉</div>
        <h1>Order Placed Successfully!</h1>
        <p style="color:#666;">Your delicious meal is on its way to the kitchen</p>
        <div class="confirm-order-id">Order #{st.session_state.last_order_id}</div>
    </div>
    """, unsafe_allow_html=True)

    col1, col2, col3 = st.columns(3)
    with col1:
        st.markdown('<div class="info-tile"><div class="tile-icon">🧑‍🍳</div><strong>Preparing</strong></div>', unsafe_allow_html=True)
    with col2:
        st.markdown('<div class="info-tile"><div class="tile-icon">⏱️</div><strong>~20-30 min</strong></div>', unsafe_allow_html=True)
    with col3:
        st.markdown('<div class="info-tile"><div class="tile-icon">📝</div><strong>Feedback Later</strong></div>', unsafe_allow_html=True)

    st.write("")
    col1, col2 = st.columns(2)
    with col1:
        if st.button("🍽️ Order More Items", key="confirm_order_more", use_container_width=True):
            st.session_state.order_placed = False
            st.session_state.preference_submitted = False
            st.session_state.budget_set = False
            st.rerun()
    with col2:
        st.button("⏳ Waiting for Order", key="confirm_waiting", disabled=True, use_container_width=True)


# ============================================================
# MAIN APP
# ============================================================

def main():
    initialize_session_state()

    query_params = st.query_params
    table_id = query_params.get('table_id', None)

    if not table_id:
        st.markdown("""
        <div class="pref-hero">
            <h1>🍽️ Smart Menu System</h1>
            <p>Please scan the QR code on your table to get started</p>
        </div>
        """, unsafe_allow_html=True)
        st.info("**Testing?** Add `?table_id=1` to the URL")
        return

    st.session_state.table_id = int(table_id)
    table_info = get_table_info(table_id)

    if not table_info:
        st.error("❌ Invalid table. Please scan a valid QR code.")
        return

    render_app_header(table_info)

    # ---- Screen routing ----
    if st.session_state.order_placed:
        render_order_confirmation()
        return

    if st.session_state.show_alternatives:
        render_cart_panel()
        render_alternatives()
        return

    if st.session_state.show_budget_dialog:
        render_cart_panel()
        render_budget_dialog()
        return

    if not st.session_state.preference_submitted:
        render_preference_form()
        return

    # ---- Normal browsing mode ----
    # Cart panel shown FIRST (right after header) so it's
    # immediately visible without scrolling, especially
    # important on mobile after adding an item (page reruns
    # and scrolls back to top).
    render_cart_panel()
    render_menu()


if __name__ == "__main__":
    main()