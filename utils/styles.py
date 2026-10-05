"""
Centralized styling module for Smart Menu System
Contains all custom CSS for a modern, professional look matching the DineOpen aesthetic.
Includes: forced light mode, dark mode overrides, full mobile responsiveness.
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
    @import url('https://fonts.googleapis.com/css2?family=Outfit:wght@400;500;600;700;800&family=Inter:wght@400;500;600&display=swap');

    /* ============================================================
       FORCE LIGHT MODE — prevent OS dark mode from overriding
    ============================================================ */
    :root {
        color-scheme: light only !important;
    }

    html {
        color-scheme: light !important;
    }

    /* ============================================================
       COLOR VARIABLES
    ============================================================ */
    :root {
        --primary: #E53935;
        --primary-dark: #D32F2F;
        --secondary: #1E293B;
        --success: #10B981;
        --warning: #F59E0B;
        --danger: #EF4444;
        --bg-app: #FFF9F0;
        --card-bg: #FFFFFF;
        --text-main: #1E293B;
        --text-muted: #64748B;
        --border-light: #E2E8F0;
    }

    /* ============================================================
       GLOBAL FONT + FORCE LIGHT BACKGROUND EVERYWHERE
    ============================================================ */
    html, body,
    [class*="css"],
    [data-testid="stAppViewContainer"],
    [data-testid="stMain"],
    .stApp {
        font-family: 'Inter', sans-serif !important;
        background-color: var(--bg-app) !important;
        background: linear-gradient(180deg, #FFF9F0 0%, #FFF3E0 100%) !important;
        color: var(--text-main) !important;
    }

    /* Headings — but NOT inside .app-header which has dark bg */
    h1:not(.app-header h1), h2, h3, h4, h5, .brand-font {
        font-family: 'Outfit', sans-serif !important;
        color: var(--text-main) !important;
    }

    /* Header brand title — always white, no overrides */
    .app-header h1,
    .app-header .brand-title {
        color: #FFFFFF !important;
        font-family: 'Outfit', sans-serif !important;
    }

    p, span, label {
        color: var(--text-main);
    }

    /* ============================================================
       OVERRIDE STREAMLIT'S OWN DARK-MODE TOKENS
    ============================================================ */
    [data-testid="stAppViewContainer"],
    [data-testid="stMain"],
    [data-testid="stHeader"],
    [data-testid="stSidebar"],
    .stApp {
        --background-color: #FFF9F0 !important;
        --secondary-background-color: #FFFFFF !important;
        --text-color: #1E293B !important;
        --font: 'Inter', sans-serif !important;
        background-color: #FFF9F0 !important;
    }

    /* Force all containers to use light bg */
    [data-testid="stVerticalBlock"],
    [data-testid="stHorizontalBlock"],
    .stContainer > div,
    section[data-testid="stSidebar"] {
        background-color: transparent !important;
    }

    /* Force input/select elements to white */
    input, select, textarea,
    [data-baseweb="select"] div,
    [data-baseweb="input"] div {
        background-color: #FFFFFF !important;
        color: var(--text-main) !important;
    }

    /* Force tab backgrounds */
    div[data-baseweb="tab-panel"] {
        background-color: transparent !important;
    }

    /* ============================================================
       HIDE STREAMLIT DEFAULT CHROME
    ============================================================ */
    #MainMenu {visibility: hidden;}
    footer {visibility: hidden;}
    header {visibility: hidden;}
    [data-testid="stDecoration"] {display: none;}

    .block-container {
        padding-top: 2rem !important;
        padding-bottom: 3rem !important;
        padding-left: 1.5rem !important;
        padding-right: 1.5rem !important;
        max-width: 1200px;
    }

    /* ============================================================
       TOP APP BAR / BRAND HEADER
    ============================================================ */
    .app-header {
        display: flex;
        justify-content: space-between;
        align-items: center;
        background: #1E293B !important;
        padding: 1rem 1.5rem;
        border-radius: 20px;
        margin-bottom: 2rem;
        box-shadow: 0 8px 24px rgba(30,41,59,0.2);
        gap: 0.8rem;
    }

    .app-header-brand {
        display: flex;
        align-items: center;
        gap: 0.6rem;
        min-width: 0;
        flex: 1;
    }

    .app-header-brand h1 {
        color: #FFFFFF !important;
        font-size: clamp(1.1rem, 4vw, 1.7rem) !important;
        margin: 0 !important;
        font-weight: 800 !important;
        white-space: nowrap;
        overflow: hidden;
        text-overflow: ellipsis;
    }

    .app-header-right {
        display: flex;
        gap: 0.5rem;
        align-items: center;
        flex-shrink: 0;
    }

    .app-header-badge {
        background: rgba(255,255,255,0.15) !important;
        color: #FFFFFF !important;
        padding: 0.4rem 0.7rem;
        border-radius: 20px;
        font-size: clamp(0.7rem, 2vw, 0.85rem);
        font-weight: 600;
        white-space: nowrap;
    }

    .table-pill {
        background: var(--primary) !important;
        color: #FFFFFF !important;
        padding: 0.5rem 0.9rem;
        border-radius: 20px;
        font-weight: 700;
        font-size: clamp(0.75rem, 2.5vw, 0.95rem);
        box-shadow: 0 4px 12px rgba(229, 57, 53, 0.4);
        white-space: nowrap;
    }

    /* ============================================================
       STAT STRIP — horizontal scroll on mobile
    ============================================================ */
    .stat-strip {
        display: flex;
        gap: 1rem;
        margin-bottom: 2rem;
        overflow-x: auto;
        -webkit-overflow-scrolling: touch;
        scrollbar-width: none;
        padding-bottom: 4px;
    }

    .stat-strip::-webkit-scrollbar {
        display: none;
    }

    .stat-card {
        flex: 0 0 auto;
        min-width: 120px;
        background: #FFFFFF !important;
        border-radius: 20px;
        padding: 1rem 1.2rem;
        box-shadow: 0 4px 16px rgba(0,0,0,0.06);
        border: 1px solid var(--border-light);
        text-align: left;
    }

    .stat-card .stat-icon {
        font-size: 1.4rem;
        margin-bottom: 0.3rem;
    }

    .stat-card .stat-value {
        font-size: clamp(1rem, 3vw, 1.4rem);
        font-weight: 800;
        color: var(--text-main) !important;
        margin: 0;
        font-family: 'Outfit', sans-serif;
        white-space: nowrap;
    }

    .stat-card .stat-label {
        font-size: 0.72rem;
        color: var(--text-muted) !important;
        text-transform: uppercase;
        letter-spacing: 0.5px;
        font-weight: 600;
        margin-top: 0.2rem;
    }

    /* ============================================================
       PREFERENCE HERO
    ============================================================ */
    .pref-hero {
        text-align: center;
        padding: 2rem 1rem 1.5rem;
    }

    .pref-hero h1 {
        font-size: clamp(1.6rem, 5vw, 2.6rem) !important;
        font-weight: 800 !important;
        color: var(--text-main) !important;
        margin-bottom: 0.5rem;
        letter-spacing: -0.5px;
    }

    .pref-hero p {
        color: var(--text-muted) !important;
        font-size: clamp(0.9rem, 2.5vw, 1.1rem);
    }

    /* ============================================================
       NATIVE STREAMLIT CONTAINERS (border=True) — light override
    ============================================================ */
    [data-testid="stVerticalBlock"] > [data-testid="stVerticalBlockBorderWrapper"] > div {
        background-color: #FFFFFF !important;
        border: 1px solid var(--border-light) !important;
        border-radius: 20px !important;
        box-shadow: 0 4px 16px rgba(0,0,0,0.05) !important;
    }

    /* ============================================================
       CUISINE TABS
    ============================================================ */
    div[data-baseweb="tab-list"] {
        gap: 8px;
        background: transparent !important;
        overflow-x: auto;
        -webkit-overflow-scrolling: touch;
        scrollbar-width: none;
        padding-bottom: 4px;
        flex-wrap: nowrap;
    }

    div[data-baseweb="tab-list"]::-webkit-scrollbar {
        display: none;
    }

    button[data-baseweb="tab"] {
        background: #FFFFFF !important;
        border: 2px solid transparent !important;
        border-radius: 24px !important;
        padding: 0.6rem 1.2rem !important;
        font-weight: 600 !important;
        color: var(--text-main) !important;
        box-shadow: 0 3px 10px rgba(0,0,0,0.06);
        transition: all 0.2s ease;
        white-space: nowrap;
        flex-shrink: 0;
    }

    button[data-baseweb="tab"]:hover {
        border-color: var(--border-light) !important;
        transform: translateY(-2px);
    }

    button[data-baseweb="tab"][aria-selected="true"] {
        background: #FFFFFF !important;
        border: 2px solid var(--primary) !important;
        color: var(--primary) !important;
        box-shadow: 0 6px 16px rgba(229,57,53,0.15) !important;
    }

    /* ============================================================
       BUTTONS — white text on all primary/colored buttons
    ============================================================ */
    .stButton > button {
        border-radius: 28px !important;
        font-weight: 700 !important;
        padding: 0.7rem 1.4rem !important;
        border: 1.5px solid #E2E8F0 !important;
        background: #FFFFFF !important;
        color: #1E293B !important;
        transition: all 0.2s ease !important;
        box-shadow: 0 3px 10px rgba(0,0,0,0.04) !important;
        font-family: 'Inter', sans-serif !important;
    }

    .stButton > button:hover {
        border-color: #94A3B8 !important;
        transform: translateY(-2px);
        color: #1E293B !important;
    }

    /* Primary buttons — red background, ALWAYS white text — every known Streamlit selector */
    .stButton > button[kind="primary"],
    .stButton > button[data-testid="baseButton-primary"],
    [data-testid="stBaseButton-primary"],
    button[data-testid="stBaseButton-primary"] {
        background: #E53935 !important;
        background-image: none !important;
        border: none !important;
        color: #FFFFFF !important;
        box-shadow: 0 6px 20px rgba(229, 57, 53, 0.35) !important;
    }

    /* Target every possible child element inside primary buttons */
    .stButton > button[kind="primary"] *,
    .stButton > button[kind="primary"] p,
    .stButton > button[kind="primary"] span,
    .stButton > button[kind="primary"] div,
    .stButton > button[data-testid="baseButton-primary"] *,
    .stButton > button[data-testid="baseButton-primary"] p,
    .stButton > button[data-testid="baseButton-primary"] div,
    [data-testid="stBaseButton-primary"] *,
    [data-testid="stBaseButton-primary"] p,
    [data-testid="stBaseButton-primary"] span,
    [data-testid="stBaseButton-primary"] div {
        color: #FFFFFF !important;
    }

    .stButton > button[kind="primary"]:hover,
    .stButton > button[data-testid="baseButton-primary"]:hover,
    [data-testid="stBaseButton-primary"]:hover {
        background: #D32F2F !important;
        color: #FFFFFF !important;
        transform: translateY(-3px);
        box-shadow: 0 8px 25px rgba(229, 57, 53, 0.5) !important;
    }

    .stButton > button[kind="primary"]:hover *,
    [data-testid="stBaseButton-primary"]:hover * {
        color: #FFFFFF !important;
    }

    /* ============================================================
       BILL SUMMARY CARD
    ============================================================ */
    .bill-card {
        background: #1E293B !important;
        border-radius: 20px;
        padding: 1.4rem 1.6rem;
        color: #FFFFFF !important;
        margin-top: 1.2rem;
    }

    .bill-row {
        display: flex;
        justify-content: space-between;
        font-size: 0.9rem;
        padding: 0.4rem 0;
        color: rgba(255,255,255,0.75) !important;
        font-weight: 500;
    }

    .bill-total-row {
        display: flex;
        justify-content: space-between;
        font-size: clamp(1.1rem, 4vw, 1.5rem);
        font-weight: 800;
        padding-top: 1rem;
        margin-top: 0.8rem;
        border-top: 2px dashed rgba(255,255,255,0.2);
        color: #FFFFFF !important;
        font-family: 'Outfit', sans-serif;
    }

    /* ============================================================
       BUDGET PROGRESS BAR
    ============================================================ */
    .budget-progress-wrap {
        background: #FFFFFF !important;
        border-radius: 20px;
        padding: 1.2rem 1.5rem;
        margin-bottom: 1.2rem;
        border: 1px solid var(--border-light);
        box-shadow: 0 4px 14px rgba(0,0,0,0.04);
    }

    .budget-progress-label {
        display: flex;
        justify-content: space-between;
        font-size: 0.9rem;
        font-weight: 700;
        margin-bottom: 0.7rem;
        color: var(--text-main) !important;
    }

    .progress-track {
        width: 100%;
        height: 12px;
        background: #F1F5F9;
        border-radius: 12px;
        overflow: hidden;
    }

    .progress-fill-ok {
        height: 100%;
        background: #10B981;
        border-radius: 12px;
        transition: width 0.4s ease;
    }

    .progress-fill-warn {
        height: 100%;
        background: #F59E0B;
        border-radius: 12px;
        transition: width 0.4s ease;
    }

    .progress-fill-over {
        height: 100%;
        background: var(--primary);
        border-radius: 12px;
        transition: width 0.4s ease;
    }

    /* ============================================================
       STATUS BANNERS
    ============================================================ */
    .status-banner {
        border-radius: 16px;
        padding: 1rem 1.3rem;
        margin: 0.8rem 0;
        font-weight: 600;
        font-size: 0.95rem;
        display: flex;
        align-items: center;
        gap: 0.7rem;
    }

    .status-ok {
        background: #ECFDF5 !important;
        border: 1px solid #6EE7B7;
        color: #065F46 !important;
    }

    .status-warn {
        background: #FFFBEB !important;
        border: 1px solid #FCD34D;
        color: #92400E !important;
    }

    .status-over {
        background: #FEF2F2 !important;
        border: 1px solid #FCA5A5;
        color: #991B1B !important;
    }

    /* ============================================================
       ALTERNATIVE CARDS
    ============================================================ */
    .alt-card {
        background: #ECFDF5 !important;
        border: 2px solid #10B981;
        border-radius: 20px;
        padding: 1.3rem 1.5rem;
        margin-bottom: 1.2rem;
    }

    .alt-card-partial {
        background: #FFFBEB !important;
        border: 2px solid #F59E0B;
        border-radius: 20px;
        padding: 1.3rem 1.5rem;
        margin-bottom: 1.2rem;
    }

    .alt-replace-label {
        font-size: 0.85rem;
        color: var(--text-muted) !important;
        margin: 0 0 0.5rem 0;
        font-weight: 500;
    }

    .alt-name {
        font-size: 1.2rem;
        font-weight: 700;
        color: var(--text-main) !important;
        margin: 0.3rem 0;
        font-family: 'Outfit', sans-serif;
    }

    /* ============================================================
       EMPTY STATE
    ============================================================ */
    .empty-state {
        text-align: center;
        padding: 4rem 1.5rem;
        color: var(--text-muted) !important;
        background: #FFFFFF !important;
        border-radius: 24px;
        border: 1.5px dashed var(--border-light);
    }

    .empty-state .icon {
        font-size: 3.5rem;
        margin-bottom: 1rem;
        opacity: 0.7;
    }

    /* ============================================================
       ORDER CONFIRMATION
    ============================================================ */
    .confirm-wrap {
        text-align: center;
        padding: 3rem 1.5rem;
    }

    .confirm-icon {
        font-size: 5rem;
        margin-bottom: 1rem;
    }

    .confirm-order-id {
        display: inline-block;
        background: #F8FAFC !important;
        color: var(--text-main) !important;
        padding: 0.7rem 1.6rem;
        border-radius: 30px;
        font-weight: 700;
        margin-top: 1rem;
        border: 1.5px solid var(--border-light);
        font-size: 1.15rem;
    }

    .info-tile {
        background: #FFFFFF !important;
        border-radius: 20px;
        padding: 1.5rem 1rem;
        text-align: center;
        border: 1px solid var(--border-light);
        box-shadow: 0 4px 14px rgba(0,0,0,0.04);
    }

    .info-tile .tile-icon {
        font-size: 2.2rem;
        margin-bottom: 0.7rem;
    }

    /* ============================================================
       MOBILE RESPONSIVE FIXES
    ============================================================ */
    @media screen and (max-width: 768px) {
        .block-container {
            padding-left: 0.8rem !important;
            padding-right: 0.8rem !important;
            padding-top: 1rem !important;
        }

        .app-header {
            padding: 0.8rem 1rem;
            border-radius: 16px;
            margin-bottom: 1.2rem;
        }

        .pref-hero {
            padding: 1.5rem 0.5rem 1rem;
        }

        .stat-strip {
            gap: 0.7rem;
        }

        .stat-card {
            min-width: 100px;
            padding: 0.8rem 1rem;
        }

        .bill-card {
            padding: 1rem 1.2rem;
        }
    }

    /* ============================================================
       DARK-MODE HARD OVERRIDE — forces everything to light
    ============================================================ */
    @media (prefers-color-scheme: dark) {
        html, body,
        .stApp,
        [data-testid="stAppViewContainer"],
        [data-testid="stMain"],
        [data-testid="stHeader"] {
            background-color: #FFF9F0 !important;
            background: linear-gradient(180deg, #FFF9F0 0%, #FFF3E0 100%) !important;
            color: #1E293B !important;
        }

        [data-testid="stVerticalBlock"] > [data-testid="stVerticalBlockBorderWrapper"] > div {
            background-color: #FFFFFF !important;
        }

        [data-baseweb="select"] div,
        [data-baseweb="input"] div,
        input, select, textarea {
            background-color: #FFFFFF !important;
            color: #1E293B !important;
        }

        button[data-baseweb="tab"] {
            background: #FFFFFF !important;
            color: #1E293B !important;
        }

        button[data-baseweb="tab"][aria-selected="true"] {
            background: #FFFFFF !important;
            color: #E53935 !important;
            border-color: #E53935 !important;
        }

        /* Secondary/default buttons: white bg, dark text */
        .stButton > button {
            background: #FFFFFF !important;
            color: #1E293B !important;
            border-color: #E2E8F0 !important;
        }

        /* Primary buttons: red bg, ALWAYS white text — most specific */
        .stButton > button[kind="primary"],
        .stButton > button[data-testid="baseButton-primary"],
        [data-testid="stBaseButton-primary"],
        button[data-testid="stBaseButton-primary"] {
            background: #E53935 !important;
            background-image: none !important;
            border: none !important;
            color: #FFFFFF !important;
            box-shadow: 0 6px 20px rgba(229, 57, 53, 0.35) !important;
        }

        .stButton > button[kind="primary"] *,
        .stButton > button[kind="primary"] p,
        .stButton > button[kind="primary"] span,
        .stButton > button[kind="primary"] div,
        .stButton > button[data-testid="baseButton-primary"] *,
        .stButton > button[data-testid="baseButton-primary"] p,
        .stButton > button[data-testid="baseButton-primary"] div,
        [data-testid="stBaseButton-primary"] *,
        [data-testid="stBaseButton-primary"] p,
        [data-testid="stBaseButton-primary"] span,
        [data-testid="stBaseButton-primary"] div {
            color: #FFFFFF !important;
        }

        /* Broad heading/text override — exclude buttons */
        h1:not(.stButton h1), h2, h3, h4, h5, h6,
        [data-testid="stMarkdownContainer"] p,
        [data-testid="stMarkdownContainer"] span:not(.app-header-badge):not(.table-pill):not(.app-header-brand span),
        [data-testid="stMarkdownContainer"] div:not(.app-header-brand div) {
            color: #1E293B !important;
        }
        
        /* Ensure app-header elements remain white in dark mode */
        .app-header-brand div,
        .app-header-brand span,
        .app-header-badge,
        .table-pill {
            color: #FFFFFF !important;
        }

        .stat-card {
            background: #FFFFFF !important;
        }

        .stat-card .stat-value,
        .stat-card .stat-label {
            color: #1E293B !important;
        }

        .budget-progress-wrap {
            background: #FFFFFF !important;
        }
    }

    </style>
    """, unsafe_allow_html=True)


def cuisine_emoji(cuisine_name):
    """
    Return an emoji icon based on cuisine name.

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