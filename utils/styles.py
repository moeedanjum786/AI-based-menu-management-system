"""
Centralized styling module for Smart Menu System
Contains all custom CSS for a modern, professional look
"""

import streamlit as st


def load_custom_css():
    """
    Inject custom CSS into the Streamlit app.
    Call this once at the top of every page.
    """
    st.markdown("""
    <style>

    /* ============================================================
       GOOGLE FONTS IMPORT
    ============================================================ */
    @import url('https://fonts.googleapis.com/css2?family=Poppins:wght@400;500;600;700;800&family=Inter:wght@400;500;600&display=swap');

    html, body, [class*="css"] {
        font-family: 'Inter', sans-serif;
    }

    h1, h2, h3, h4, h5, .brand-font {
        font-family: 'Poppins', sans-serif !important;
    }

    /* ============================================================
       COLOR VARIABLES (via CSS custom properties)
    ============================================================ */
    :root {
        --primary: #FF5A5F;
        --primary-dark: #E04347;
        --secondary: #1A1A2E;
        --success: #10B981;
        --warning: #F59E0B;
        --danger: #EF4444;
        --bg-light: #FAFAFA;
        --card-bg: #FFFFFF;
        --text-muted: #6B7280;
        --border-light: #EEEEEE;
    }

    /* ============================================================
       HIDE STREAMLIT DEFAULT CHROME
    ============================================================ */
    #MainMenu {visibility: hidden;}
    footer {visibility: hidden;}
    header {visibility: hidden;}

    .block-container {
        padding-top: 1.5rem;
        padding-bottom: 2rem;
        max-width: 1200px;
    }

    /* ============================================================
       TOP APP BAR / BRAND HEADER
    ============================================================ */
    .app-header {
        display: flex;
        justify-content: space-between;
        align-items: center;
        background: linear-gradient(135deg, #1A1A2E 0%, #16213E 100%);
        padding: 1.2rem 1.8rem;
        border-radius: 18px;
        margin-bottom: 1.5rem;
        box-shadow: 0 8px 24px rgba(26,26,46,0.15);
    }

    .app-header-brand {
        display: flex;
        align-items: center;
        gap: 0.6rem;
    }

    .app-header-brand h1 {
        color: white;
        font-size: 1.5rem;
        margin: 0;
        font-weight: 700;
    }

    .app-header-badge {
        background: rgba(255,255,255,0.12);
        color: white;
        padding: 0.4rem 0.9rem;
        border-radius: 30px;
        font-size: 0.8rem;
        font-weight: 600;
        backdrop-filter: blur(4px);
    }

    .table-pill {
        background: var(--primary);
        color: white;
        padding: 0.5rem 1.1rem;
        border-radius: 30px;
        font-weight: 700;
        font-size: 0.95rem;
        box-shadow: 0 4px 12px rgba(255,90,95,0.4);
    }

    /* ============================================================
       STAT / METRIC CARDS (dashboard style strip)
    ============================================================ */
    .stat-strip {
        display: flex;
        gap: 1rem;
        margin-bottom: 1.5rem;
    }

    .stat-card {
        flex: 1;
        background: var(--card-bg);
        border-radius: 16px;
        padding: 1.1rem 1.3rem;
        box-shadow: 0 2px 10px rgba(0,0,0,0.05);
        border: 1px solid var(--border-light);
        text-align: left;
    }

    .stat-card .stat-icon {
        font-size: 1.4rem;
    }

    .stat-card .stat-value {
        font-size: 1.4rem;
        font-weight: 800;
        color: var(--secondary);
        margin: 0.2rem 0 0 0;
        font-family: 'Poppins', sans-serif;
    }

    .stat-card .stat-label {
        font-size: 0.78rem;
        color: var(--text-muted);
        text-transform: uppercase;
        letter-spacing: 0.5px;
        font-weight: 600;
    }

    /* ============================================================
       PREFERENCE SELECTION CARDS (cuisine/budget screen)
    ============================================================ */
    .pref-hero {
        text-align: center;
        padding: 2rem 1rem 1rem 1rem;
    }

    .pref-hero h1 {
        font-size: 2.1rem;
        font-weight: 800;
        color: var(--secondary);
        margin-bottom: 0.3rem;
    }

    .pref-hero p {
        color: var(--text-muted);
        font-size: 1rem;
    }

    .pref-card {
        background: var(--card-bg);
        border-radius: 20px;
        padding: 1.5rem;
        box-shadow: 0 4px 20px rgba(0,0,0,0.06);
        border: 1px solid var(--border-light);
        height: 100%;
    }

    .pref-card h3 {
        margin-top: 0;
        font-size: 1.1rem;
        color: var(--secondary);
        display: flex;
        align-items: center;
        gap: 0.5rem;
    }

    /* ============================================================
       CUISINE TAB PILLS (replacing boring dropdown)
    ============================================================ */
    div[data-baseweb="tab-list"] {
        gap: 8px;
        background: transparent;
    }

    button[data-baseweb="tab"] {
        background: var(--card-bg) !important;
        border: 1.5px solid var(--border-light) !important;
        border-radius: 30px !important;
        padding: 0.5rem 1.3rem !important;
        font-weight: 600 !important;
        color: var(--secondary) !important;
        transition: all 0.2s ease;
    }

    button[data-baseweb="tab"][aria-selected="true"] {
        background: var(--primary) !important;
        border-color: var(--primary) !important;
        color: white !important;
        box-shadow: 0 4px 12px rgba(255,90,95,0.35);
    }

    /* ============================================================
       MENU ITEM CARDS
    ============================================================ */
    .menu-card {
        background: var(--card-bg);
        border-radius: 18px;
        padding: 0;
        margin-bottom: 1.3rem;
        box-shadow: 0 2px 12px rgba(0,0,0,0.06);
        border: 1px solid var(--border-light);
        overflow: hidden;
        transition: transform 0.2s ease, box-shadow 0.2s ease;
    }

    .menu-card:hover {
        transform: translateY(-4px);
        box-shadow: 0 10px 28px rgba(0,0,0,0.12);
    }

    .menu-card-image {
        height: 90px;
        background: linear-gradient(135deg, #FFE8E8 0%, #FFF3E0 100%);
        display: flex;
        align-items: center;
        justify-content: center;
        font-size: 2.2rem;
    }

    .menu-card-body {
        padding: 1rem 1.1rem 1.1rem 1.1rem;
    }

    .menu-card-badges {
        display: flex;
        gap: 6px;
        margin-bottom: 0.4rem;
        flex-wrap: wrap;
    }

    .badge-bestseller {
        background: linear-gradient(135deg, #FFD700, #FFA500);
        color: #4A3500;
        padding: 3px 10px;
        border-radius: 20px;
        font-size: 0.65rem;
        font-weight: 700;
        letter-spacing: 0.3px;
    }

    .badge-featured {
        background: linear-gradient(135deg, #FF5A5F, #E04347);
        color: #fff;
        padding: 3px 10px;
        border-radius: 20px;
        font-size: 0.65rem;
        font-weight: 700;
        letter-spacing: 0.3px;
    }

    .menu-card-title {
        font-size: 1.05rem;
        font-weight: 700;
        color: var(--secondary);
        margin: 0.2rem 0 0.2rem 0;
        font-family: 'Poppins', sans-serif;
    }

    .menu-card-desc {
        font-size: 0.82rem;
        color: var(--text-muted);
        margin-bottom: 0.6rem;
        min-height: 2.2rem;
    }

    .menu-card-footer {
        display: flex;
        justify-content: space-between;
        align-items: center;
        margin-bottom: 0.5rem;
    }

    .menu-card-price {
        font-size: 1.15rem;
        font-weight: 800;
        color: var(--primary);
        font-family: 'Poppins', sans-serif;
    }

    .menu-card-rating {
        font-size: 0.85rem;
        color: #F59E0B;
        font-weight: 600;
        background: #FFF8E1;
        padding: 2px 8px;
        border-radius: 10px;
    }

    .menu-card-reviews {
        font-size: 0.75rem;
        color: var(--text-muted);
        margin-bottom: 0.6rem;
    }

    /* ============================================================
       BUDGET PROGRESS BAR
    ============================================================ */
    .budget-progress-wrap {
        background: var(--card-bg);
        border-radius: 16px;
        padding: 1rem 1.2rem;
        margin-bottom: 1rem;
        border: 1px solid var(--border-light);
    }

    .budget-progress-label {
        display: flex;
        justify-content: space-between;
        font-size: 0.85rem;
        font-weight: 600;
        margin-bottom: 0.4rem;
        color: var(--secondary);
    }

    .progress-track {
        width: 100%;
        height: 10px;
        background: #EEEEEE;
        border-radius: 10px;
        overflow: hidden;
    }

    .progress-fill-ok {
        height: 100%;
        background: linear-gradient(90deg, #10B981, #34D399);
        border-radius: 10px;
        transition: width 0.3s ease;
    }

    .progress-fill-warn {
        height: 100%;
        background: linear-gradient(90deg, #F59E0B, #FBBF24);
        border-radius: 10px;
        transition: width 0.3s ease;
    }

    .progress-fill-over {
        height: 100%;
        background: linear-gradient(90deg, #EF4444, #F87171);
        border-radius: 10px;
        transition: width 0.3s ease;
    }

    /* ============================================================
       STATUS BANNERS
    ============================================================ */
    .status-banner {
        border-radius: 14px;
        padding: 0.9rem 1.1rem;
        margin: 0.6rem 0;
        font-weight: 600;
        font-size: 0.9rem;
        display: flex;
        align-items: center;
        gap: 0.5rem;
    }

    .status-ok {
        background: #ECFDF5;
        border: 1.5px solid #10B981;
        color: #065F46;
    }

    .status-warn {
        background: #FFFBEB;
        border: 1.5px solid #F59E0B;
        color: #92400E;
    }

    .status-over {
        background: #FEF2F2;
        border: 1.5px solid #EF4444;
        color: #991B1B;
    }

    /* ============================================================
       CART ITEM ROW
    ============================================================ */
    .cart-row {
        background: var(--bg-light);
        border-radius: 12px;
        padding: 0.6rem 0.8rem;
        margin-bottom: 0.5rem;
        border: 1px solid var(--border-light);
    }

    .cart-row-name {
        font-weight: 600;
        font-size: 0.9rem;
        color: var(--secondary);
    }

    .cart-row-meta {
        font-size: 0.75rem;
        color: var(--text-muted);
    }

    /* ============================================================
       BILL SUMMARY CARD
    ============================================================ */
    .bill-card {
        background: linear-gradient(135deg, #1A1A2E 0%, #16213E 100%);
        border-radius: 18px;
        padding: 1.3rem 1.4rem;
        color: white;
        margin-top: 0.8rem;
    }

    .bill-row {
        display: flex;
        justify-content: space-between;
        font-size: 0.85rem;
        padding: 0.25rem 0;
        color: rgba(255,255,255,0.75);
    }

    .bill-total-row {
        display: flex;
        justify-content: space-between;
        font-size: 1.3rem;
        font-weight: 800;
        padding-top: 0.6rem;
        margin-top: 0.4rem;
        border-top: 1px solid rgba(255,255,255,0.2);
        color: white;
        font-family: 'Poppins', sans-serif;
    }

    /* ============================================================
       BUTTONS
    ============================================================ */
    .stButton > button {
        border-radius: 12px !important;
        font-weight: 600 !important;
        padding: 0.6rem 1rem !important;
        border: none !important;
        transition: all 0.2s ease !important;
    }

    .stButton > button[kind="primary"] {
        background: linear-gradient(135deg, #FF5A5F, #E04347) !important;
        box-shadow: 0 4px 14px rgba(255,90,95,0.35) !important;
    }

    .stButton > button[kind="primary"]:hover {
        transform: translateY(-2px);
        box-shadow: 0 6px 20px rgba(255,90,95,0.45) !important;
    }

    .stButton > button:hover {
        transform: translateY(-1px);
    }

    /* ============================================================
       ALTERNATIVE SUGGESTION CARDS
    ============================================================ */
    .alt-card {
        background: linear-gradient(135deg, #ECFDF5 0%, #F0FFF8 100%);
        border: 1.5px solid #10B981;
        border-radius: 16px;
        padding: 1.1rem 1.2rem;
        margin-bottom: 0.9rem;
    }

    .alt-card-partial {
        background: linear-gradient(135deg, #FFFBEB 0%, #FFFDF0 100%);
        border: 1.5px solid #F59E0B;
        border-radius: 16px;
        padding: 1.1rem 1.2rem;
        margin-bottom: 0.9rem;
    }

    .alt-replace-label {
        font-size: 0.78rem;
        color: var(--text-muted);
        margin: 0;
    }

    .alt-name {
        font-size: 1.1rem;
        font-weight: 700;
        color: var(--secondary);
        margin: 0.2rem 0;
        font-family: 'Poppins', sans-serif;
    }

    /* ============================================================
       EMPTY STATE
    ============================================================ */
    .empty-state {
        text-align: center;
        padding: 3rem 1rem;
        color: var(--text-muted);
    }

    .empty-state .icon {
        font-size: 3rem;
        margin-bottom: 0.5rem;
    }

    /* ============================================================
       SUCCESS CONFIRMATION SCREEN
    ============================================================ */
    .confirm-wrap {
        text-align: center;
        padding: 2rem 1rem;
    }

    .confirm-icon {
        font-size: 4.5rem;
        margin-bottom: 0.5rem;
    }

    .confirm-order-id {
        display: inline-block;
        background: var(--secondary);
        color: white;
        padding: 0.5rem 1.3rem;
        border-radius: 30px;
        font-weight: 700;
        margin-top: 0.5rem;
    }

    .info-tile {
        background: var(--card-bg);
        border-radius: 16px;
        padding: 1.3rem 1rem;
        text-align: center;
        border: 1px solid var(--border-light);
        box-shadow: 0 2px 10px rgba(0,0,0,0.05);
    }

    .info-tile .tile-icon {
        font-size: 1.8rem;
        margin-bottom: 0.3rem;
    }

    </style>
    """, unsafe_allow_html=True)


def cuisine_emoji(cuisine_name):
    """
    Return an emoji icon based on cuisine name.
    Used for visual flair on menu cards and tabs.

    Args:
        cuisine_name (str): Name of the cuisine

    Returns:
        str: Emoji representing the cuisine
    """
    mapping = {
        'Desi BBQ': '🍢',
        'Fast Food': '🍔',
        'Continental': '🥩',
        'Chinese': '🥡',
        'Beverages': '🥤',
        'Desserts': '🍰',
        'Thai': '🍜'
    }
    return mapping.get(cuisine_name, '🍽️')