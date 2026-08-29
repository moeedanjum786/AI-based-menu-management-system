"""
Smart Menu System - Customer Interface
With owner-controlled ranking and sentiment-ready design
"""

import streamlit as st
from database.connection import execute_query_dict, execute_query
import os
from dotenv import load_dotenv
import textwrap

load_dotenv()

# ============================================================
# PAGE CONFIG
# ============================================================
st.set_page_config(
    page_title="Smart Menu System",
    page_icon="🍽️",
    layout="wide",
    initial_sidebar_state="collapsed"
)

# ============================================================
# CUSTOM CSS
# ============================================================
st.markdown("""
    <style>
    .main { padding: 1rem; }
    .stButton>button {
        width: 100%;
        background-color: #FF4B4B;
        color: white;
        font-weight: bold;
        padding: 0.75rem;
        border-radius: 10px;
        font-size: 16px;
    }
    .stButton>button:hover { background-color: #FF3333; }
    .menu-item-card {
        border: 2px solid #e0e0e0;
        padding: 1.5rem;
        border-radius: 12px;
        margin-bottom: 1rem;
        background: linear-gradient(135deg, #f5f7fa 0%, #ffffff 100%);
        box-shadow: 0 2px 4px rgba(0,0,0,0.1);
    }
    h1 { color: #FF4B4B; }
    h3 { color: #FF4B4B; margin-bottom: 0.5rem; }
    .price-tag { color: #FF4B4B; font-weight: bold; font-size: 1.2rem; }
    .rating { color: #FFD700; font-size: 1.1rem; }
    .badge {
        display: inline-block;
        padding: 0.25rem 0.5rem;
        border-radius: 5px;
        font-size: 0.75rem;
        font-weight: bold;
        margin-right: 0.25rem;
    }
    .badge-bestseller { background-color: #FFD700; color: #000; }
    .badge-featured { background-color: #FF4B4B; color: #fff; }
    </style>
""", unsafe_allow_html=True)

# ============================================================
# DATABASE FUNCTIONS
# ============================================================

def get_table_info(table_id):
    """Get table information"""
    query = "SELECT * FROM tables WHERE table_id = %s AND is_active = TRUE"
    result = execute_query_dict(query, (table_id,))
    return result[0] if result else None

def get_all_cuisines():
    """Get all cuisines"""
    query = "SELECT * FROM cuisines ORDER BY cuisine_name"
    return execute_query_dict(query)

def get_menu_items_by_cuisine(cuisine_id=None, ranking_mode='owner'):
    """
    Get menu items with ranking
    
    ranking_mode:
    - 'owner': Use owner_rank
    - 'rating': Use current_rating (for future sentiment-based ranking)
    """
    
    if ranking_mode == 'owner':
        order_by = "mi.owner_rank ASC"
    else:
        order_by = "mi.current_rating DESC, mi.review_count DESC"
    
    if cuisine_id:
        query = f"""
            SELECT mi.*, c.cuisine_name 
            FROM menu_items mi
            JOIN cuisines c ON mi.cuisine_id = c.cuisine_id
            WHERE mi.cuisine_id = %s AND mi.is_available = TRUE
            ORDER BY {order_by}, mi.item_name
        """
        return execute_query_dict(query, (cuisine_id,))
    else:
        query = f"""
            SELECT mi.*, c.cuisine_name 
            FROM menu_items mi
            JOIN cuisines c ON mi.cuisine_id = c.cuisine_id
            WHERE mi.is_available = TRUE
            ORDER BY c.cuisine_name, {order_by}, mi.item_name
        """
        return execute_query_dict(query)

# ============================================================
# SESSION STATE
# ============================================================

def initialize_session_state():
    """Initialize session state"""
    if 'cart' not in st.session_state:
        st.session_state.cart = {}
    if 'table_id' not in st.session_state:
        st.session_state.table_id = None
    if 'order_placed' not in st.session_state:
        st.session_state.order_placed = False

# ============================================================
# CART FUNCTIONS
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

def remove_from_cart(item_id):
    """Remove/decrease item from cart"""
    if item_id in st.session_state.cart:
        if st.session_state.cart[item_id]['quantity'] > 1:
            st.session_state.cart[item_id]['quantity'] -= 1
        else:
            del st.session_state.cart[item_id]

def clear_cart():
    """Clear cart"""
    st.session_state.cart = {}

def calculate_totals():
    """Calculate order totals"""
    subtotal = sum(
        item['price'] * item['quantity'] 
        for item in st.session_state.cart.values()
    )
    
    tax_rate = float(os.getenv('TAX_RATE', 16)) / 100
    service_rate = float(os.getenv('SERVICE_CHARGE', 5)) / 100
    
    tax_amount = subtotal * tax_rate
    service_charge = subtotal * service_rate
    grand_total = subtotal + tax_amount + service_charge
    
    return {
        'subtotal': subtotal,
        'tax': tax_amount,
        'service_charge': service_charge,
        'grand_total': grand_total
    }

# ============================================================
# ORDER PLACEMENT
# ============================================================

def place_order(table_id):
    """Place order in database"""
    if not st.session_state.cart:
        return False
    
    try:
        totals = calculate_totals()
        
        order_query = """
            INSERT INTO orders 
            (table_id, order_status, total_amount, tax_amount, service_charge, grand_total)
            VALUES (%s, %s, %s, %s, %s, %s)
            RETURNING order_id
        """
        
        result = execute_query(
            order_query,
            (table_id, 'pending', totals['subtotal'], totals['tax'], 
             totals['service_charge'], totals['grand_total']),
            fetch=True
        )
        
        if not result:
            return False
        
        order_id = result[0][0]
        
        # Insert order items
        for item_id, item_data in st.session_state.cart.items():
            item_query = """
                INSERT INTO order_items 
                (order_id, item_id, quantity, item_price, subtotal)
                VALUES (%s, %s, %s, %s, %s)
            """
            subtotal = item_data['price'] * item_data['quantity']
            execute_query(
                item_query,
                (order_id, item_id, item_data['quantity'], item_data['price'], subtotal)
            )
        
        clear_cart()
        st.session_state.order_placed = True
        st.session_state.last_order_id = order_id
        
        return True
        
    except Exception as error:
        print(f"Error: {error}")
        return False

# ============================================================
# UI FUNCTIONS
# ============================================================

def display_menu_items(items):
    """Display menu items in grid"""
    if not items:
        st.info("📭 No items available")
        return
    
    cols_per_row = 2
    
    for i in range(0, len(items), cols_per_row):
        cols = st.columns(cols_per_row)
        
        for j, col in enumerate(cols):
            idx = i + j
            if idx < len(items):
                item = items[idx]
                
                with col:
                    # Badges
                    badges = ""
                    if item.get('is_best_seller'):
                        badges += '<span class="badge badge-bestseller">⭐ BEST SELLER</span>'
                    if item.get('is_featured'):
                        badges += '<span class="badge badge-featured">✨ FEATURED</span>'
                    
                    # Reviews info
                    reviews_text = ""
                    if item.get('review_count', 0) > 0:
                        pos = item.get('positive_reviews', 0)
                        neg = item.get('negative_reviews', 0)
                        reviews_text = f"<p style='font-size: 0.85rem; color: #666;'>👍 {pos} positive | 👎 {neg} negative</p>"
                    
                    # Build as ONE continuous line — no newlines/indentation.
                    # This avoids Streamlit's markdown parser treating a
                    # whitespace-only line (when badges/reviews_text is "")
                    # as a blank line, which closes the HTML block early and
                    # dumps the rest as a literal indented code block.
                    card_html = (
                        '<div class="menu-item-card">'
                        f'{badges}'
                        f'<h3>{item["item_name"]}</h3>'
                        f'<p style="color: #666; font-size: 14px;">{item["description"]}</p>'
                        f'<p class="price-tag">Rs. {item["price"]:.0f}</p>'
                        f'<p class="rating">⭐ {item["current_rating"]:.1f}/5.0 '
                        f'({item["review_count"]} reviews)</p>'
                        f'{reviews_text}'
                        '</div>'
                    )
                    st.markdown(card_html, unsafe_allow_html=True)
                    
                    if st.button("➕ Add to Cart", key=f"add_{item['item_id']}", 
                               use_container_width=True):
                        add_to_cart(item['item_id'], item['item_name'], item['price'])
                        st.success(f"✅ Added {item['item_name']}")
                        st.rerun()

def display_cart():
    """Display cart in sidebar"""
    with st.sidebar:
        st.header("🛒 Your Cart")
        
        if not st.session_state.cart:
            st.info("Cart is empty")
            return
        
        for item_id, item in st.session_state.cart.items():
            col1, col2, col3 = st.columns([3, 1, 1])
            
            with col1:
                st.write(f"**{item['name']}**")
                st.caption(f"Rs. {item['price']:.0f} each")
            
            with col2:
                st.write(f"**×{item['quantity']}**")
            
            with col3:
                if st.button("➖", key=f"remove_{item_id}"):
                    remove_from_cart(item_id)
                    st.rerun()
        
        st.markdown("---")
        
        totals = calculate_totals()
        
        st.write(f"**Subtotal:** Rs. {totals['subtotal']:.2f}")
        st.write(f"**Tax ({os.getenv('TAX_RATE')}%):** Rs. {totals['tax']:.2f}")
        st.write(f"**Service ({os.getenv('SERVICE_CHARGE')}%):** Rs. {totals['service_charge']:.2f}")
        st.markdown("---")
        st.markdown(f"### **Total:** Rs. {totals['grand_total']:.2f}")
        
        st.markdown("---")
        
        col1, col2 = st.columns(2)
        
        with col1:
            if st.button("🗑️ Clear", use_container_width=True):
                clear_cart()
                st.rerun()
        
        with col2:
            if st.button("📝 Order", type="primary", use_container_width=True):
                if place_order(st.session_state.table_id):
                    st.success("✅ Order placed!")
                    st.balloons()
                    st.rerun()
                else:
                    st.error("❌ Failed")

# ============================================================
# MAIN APP
# ============================================================

def main():
    """Main application"""
    
    initialize_session_state()
    
    query_params = st.query_params
    table_id = query_params.get('table_id', None)
    
    if st.session_state.order_placed:
        st.success("✅ Order placed successfully!")
        st.info("🧑‍🍳 Your order is being prepared. Thank you!")
        st.caption("You'll be asked to provide feedback after your meal.")
        st.session_state.order_placed = False
        
        if st.button("📋 Order More"):
            st.rerun()
    
    if table_id:
        st.session_state.table_id = int(table_id)
        table_info = get_table_info(table_id)
        
        if table_info:
            # Header
            col1, col2 = st.columns([3, 1])
            
            with col1:
                st.title("🍽️ Smart Menu")
                st.subheader(f"📍 Table: {table_info['table_number']}")
            
            with col2:
                st.write("")
                st.write("")
                st.caption(f"👥 Capacity: {table_info['seating_capacity']}")
            
            st.markdown("---")
            
            # Ranking mode info
            ranking_mode = os.getenv('DEFAULT_RANKING_MODE', 'owner_choice')
            
            if ranking_mode == 'owner_choice':
                st.info("🌟 Menu arranged by restaurant's recommended dishes")
            
            # Cuisine filter
            cuisines = get_all_cuisines()
            
            col1, col2 = st.columns([3, 1])
            
            with col1:
                cuisine_options = ['🍴 All'] + [c['cuisine_name'] for c in cuisines]
                selected = st.selectbox("Category", cuisine_options, key="cuisine_filter")
            
            with col2:
                st.write("")
                st.write("")
                if st.button("🔄", use_container_width=True):
                    st.rerun()
            
            st.markdown("---")
            
            # Display menu
            if selected == '🍴 All':
                menu_items = get_menu_items_by_cuisine(ranking_mode='owner')
                st.header("🍽️ All Items")
                
                for cuisine in cuisines:
                    cuisine_items = [
                        i for i in menu_items 
                        if i['cuisine_id'] == cuisine['cuisine_id']
                    ]
                    if cuisine_items:
                        st.subheader(cuisine['cuisine_name'])
                        st.caption(cuisine['description'])
                        display_menu_items(cuisine_items)
                        st.markdown("---")
            else:
                cuisine_id = next(
                    (c['cuisine_id'] for c in cuisines if c['cuisine_name'] == selected),
                    None
                )
                if cuisine_id:
                    menu_items = get_menu_items_by_cuisine(cuisine_id, ranking_mode='owner')
                    desc = next(
                        (c['description'] for c in cuisines if c['cuisine_id'] == cuisine_id),
                        ""
                    )
                    st.header(selected)
                    st.caption(desc)
                    display_menu_items(menu_items)
            
            # Display cart
            display_cart()
            
        else:
            st.error("❌ Invalid Table")
            st.warning("Table doesn't exist")
    
    else:
        st.title("🍽️ Smart Menu System")
        st.markdown("---")
        st.warning("⚠️ Scan QR code from your table")
        st.info("**Testing:** Add ?table_id=1 to URL")

if __name__ == "__main__":
    main()