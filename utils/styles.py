"""
Centralized styling module for Smart Menu System
Contains all custom CSS for a modern, professional look matching the DineOpen aesthetic.
Includes: forced light mode, dark mode overrides, full mobile responsiveness.
"""

import streamlit as st


ICON_PATHS = {
    "bag": '<path d="M6 7h12l1 14H5L6 7Z"/><path d="M9 7a3 3 0 0 1 6 0"/>',
    "wallet": '<rect x="3" y="6" width="18" height="15" rx="2"/><path d="M3 10h18M16 15h2"/><path d="M6 6V4h12"/>',
    "target": '<circle cx="12" cy="12" r="9"/><circle cx="12" cy="12" r="5"/><circle cx="12" cy="12" r="1"/>',
    "utensils": '<path d="M3 2v7a3 3 0 0 0 6 0V2M6 2v20M18 2v20M18 2c-3 3-3 7 0 9"/>',
    "users": '<path d="M16 21v-2a4 4 0 0 0-4-4H8a4 4 0 0 0-4 4v2"/><circle cx="10" cy="7" r="4"/><path d="M20 21v-2a4 4 0 0 0-3-3.87M16 3.13a4 4 0 0 1 0 7.75"/>',
    "pin": '<path d="M20 10c0 5-8 12-8 12S4 15 4 10a8 8 0 1 1 16 0Z"/><circle cx="12" cy="10" r="2.5"/>',
    "plus": '<path d="M12 5v14M5 12h14"/>',
    "minus": '<path d="M5 12h14"/>',
    "trash": '<path d="M3 6h18M8 6V4h8v2m3 0-1 15H6L5 6m4 4v7m6-7v7"/>',
    "close": '<path d="m18 6-12 12M6 6l12 12"/>',
    "check": '<path d="m5 12 4 4L19 6"/>',
    "search": '<circle cx="11" cy="11" r="7"/><path d="m20 20-4-4"/>',
    "sparkles": '<path d="m12 3 1.9 5.8L20 11l-6.1 2.2L12 19l-1.9-5.8L4 11l6.1-2.2L12 3Z"/><path d="m19 14 1.2 2.8L23 18l-2.8 1.2L19 22l-1.2-2.8L15 18l2.8-1.2L19 14Z"/>',
    "alert": '<path d="m10.3 3.9-8 14A2 2 0 0 0 4 21h16a2 2 0 0 0 1.7-3.1l-8-14a2 2 0 0 0-3.4 0Z"/><path d="M12 9v4m0 4h.01"/>',
    "clock": '<circle cx="12" cy="12" r="9"/><path d="M12 7v5l3 2"/>',
    "chef": '<path d="M6 13a4 4 0 1 1 1-7.9 5 5 0 0 1 10 0A4 4 0 1 1 18 13v7H6v-7Z"/><path d="M9 20v-4m6 4v-4"/>',
    "clipboard": '<rect x="5" y="4" width="14" height="18" rx="2"/><path d="M9 4V2h6v2M9 10h6m-6 4h6m-6 4h3"/>',
    "star": '<path d="m12 3 2.8 5.7 6.2.9-4.5 4.4 1.1 6.2-5.6-3-5.6 3 1.1-6.2L3 9.6l6.2-.9L12 3Z"/>',
    "thumb-up": '<path d="M7 10v11H4a2 2 0 0 1-2-2v-7a2 2 0 0 1 2-2h3Zm0 0 5-8a3 3 0 0 1 2 3l-1 5h5a3 3 0 0 1 3 4l-2 7H7"/>',
    "thumb-down": '<path d="M7 14V3H4a2 2 0 0 0-2 2v7a2 2 0 0 0 2 2h3Zm0 0 5 8a3 3 0 0 0 2-3l-1-5h5a3 3 0 0 0 3-4l-2-7H7"/>',
    "drink": '<path d="M7 3h10l-1 18H8L7 3Z"/><path d="m10 3 5-2M9 8h6"/>',
    "table": '<rect x="3" y="7" width="18" height="7" rx="2"/><path d="M5 14v7m14-7v7M8 7V4m8 3V4"/>',
}


def icon(name, size=18, class_name="ui-icon"):
    """Return a small inline SVG line icon for customer-facing UI."""
    path_markup = ICON_PATHS.get(name, ICON_PATHS["sparkles"])
    return (
        f'<svg class="{class_name}" width="{size}" height="{size}" '
        f'viewBox="0 0 24 24" fill="none" stroke="currentColor" '
        f'stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round" '
        f'aria-hidden="true" focusable="false">{path_markup}</svg>'
    )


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
    @import url('https://fonts.googleapis.com/css2?family=Outfit:wght@400;500;600;700;800&family=Inter:wght@400;500;600&family=Material+Symbols+Rounded:opsz,wght,FILL,GRAD@20..48,400,0,0&display=swap');

    /* ============================================================
       FORCE LIGHT MODE — tell browser/renderer this page is
       light-only so Android Chrome & iOS Safari never apply
       their automatic dark-mode colour transformation.
    ============================================================ */
    :root {
        color-scheme: light only !important;
        forced-color-adjust: none !important;
    }

    html {
        color-scheme: light only !important;
        forced-color-adjust: none !important;
        -webkit-text-size-adjust: 100%;
    }

    /* Chrome on Android can apply a forced dark-mode filter on <body>.
       This -webkit-filter: none + forced-color-adjust block prevents it. */
    body {
        -webkit-filter: none !important;
        filter: none !important;
        color-scheme: light only !important;
        forced-color-adjust: none !important;
        background-color: #FBF8EF !important;
    }

    /* ============================================================
       COLOR VARIABLES
    ============================================================ */
    :root {
        --primary: #0B4A3B;
        --primary-dark: #07372D;
        --secondary: #0B3F35;
        --accent: #D99A1B;
        --success: #10B981;
        --warning: #F59E0B;
        --danger: #EF4444;
        --bg-app: #FBF8EF;
        --card-bg: #FFFFFF;
        --text-main: #173A32;
        --text-muted: #66766D;
        --border-light: #E7E0CF;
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
        background: linear-gradient(180deg, #FBF8EF 0%, #F4EFDF 100%) !important;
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
        --background-color: #FBF8EF !important;
        --secondary-background-color: #FFFFFF !important;
        --text-color: #173A32 !important;
        --font: 'Inter', sans-serif !important;
        background-color: #FBF8EF !important;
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
    [data-baseweb="input"] div,
    [data-baseweb="base-input"],
    [data-baseweb="input"],
    [data-baseweb="textarea"] {
        background-color: #FFFFFF !important;
        color: var(--text-main) !important;
    }

    /* Force tab backgrounds */
    div[data-baseweb="tab-panel"] {
        background-color: transparent !important;
    }

    /* Force radio, checkbox, slider track */
    [data-testid="stRadio"] label,
    [data-testid="stCheckbox"] label {
        color: var(--text-main) !important;
    }

    /* Force caption / small text */
    [data-testid="stCaptionContainer"] p,
    small, .stCaption {
        color: var(--text-muted) !important;
    }

    /* Force slider track and thumb */
    /* Thumb (circle handle) */
    [data-testid="stSlider"] [data-baseweb="slider"] [role="slider"] {
        background-color: var(--danger) !important;
        border-color: var(--danger) !important;
    }
    /* Inactive rail (the full-width light-red background track) */
    [data-testid="stSlider"] [data-baseweb="slider"] [data-testid="stSliderTrack"] {
        background-color: #FEE2E2 !important;
    }
    /* Active fill (the dark-red coloured portion left of the thumb) */
    [data-testid="stSlider"] [data-baseweb="slider"] [data-testid="stSliderTrackFill"] {
        background-color: var(--danger) !important;
    }

    /* Alerts / info / warning / success / error banners */
    [data-testid="stAlert"],
    [data-testid="stInfo"],
    [data-testid="stWarning"],
    [data-testid="stSuccess"],
    [data-testid="stError"],
    .stAlert {
        background-color: #FFFFFF !important;
        color: var(--text-main) !important;
    }

    /* Toast notifications */
    [data-testid="stToast"] {
        background-color: #FFFFFF !important;
        color: var(--text-main) !important;
    }

    /* Expanders */
    [data-testid="stExpander"],
    [data-testid="stExpanderDetails"] {
        background-color: #FFFFFF !important;
        color: var(--text-main) !important;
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
        background: #0B3F35 !important;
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
        flex-shrink: 0;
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

    .brand-logo {
        display: block;
        width: 88px;
        height: 80px;
        object-fit: contain;
        border-radius: 6px;
        background: #FBF8EF;
    }

    .welcome-logo {
        display: block;
        width: min(240px, 70vw);
        aspect-ratio: 1;
        object-fit: contain;
        margin: 0 auto 1rem;
        border-radius: 8px;
    }

    .menu-image-placeholder {
        display: grid;
        place-items: center;
        width: 100%;
        aspect-ratio: 4 / 3;
        margin-bottom: 1rem;
        border-radius: 8px;
        background: #F0EBDD;
        color: var(--secondary);
        font-size: 3rem;
    }

    .cart-image-placeholder {
        display: grid;
        place-items: center;
        width: 64px;
        aspect-ratio: 1;
        border-radius: 8px;
        background: #F0EBDD;
        color: var(--secondary);
        font-size: 1.7rem;
    }

    div[data-testid="stImage"] {
        overflow: hidden;
        border-radius: 8px;
    }

    div[data-testid="stImage"] img {
        display: block;
        width: 100%;
        aspect-ratio: 4 / 3;
        object-fit: cover;
        border-radius: 8px;
    }

    .app-header-right {
        display: flex;
        gap: 0.65rem;
        align-items: center;
        flex-shrink: 0;
    }

    .app-header-badge {
        background: #FBF8EF !important;
        color: #0B3F35 !important;
        border: 1px solid #D99A1B;
        padding: 0.55rem 0.85rem;
        border-radius: 999px;
        font-size: 0.9rem;
        font-weight: 700;
        white-space: nowrap;
        min-height: 40px;
        display: inline-flex;
        align-items: center;
        box-shadow: 0 3px 10px rgba(0,0,0,0.16);
    }

    .table-pill {
        background: #D99A1B !important;
        color: #0B3F35 !important;
        border: 1px solid #E9B64E;
        padding: 0.55rem 0.9rem;
        border-radius: 999px;
        font-weight: 700;
        font-size: 0.9rem;
        min-height: 40px;
        display: inline-flex;
        align-items: center;
        box-shadow: 0 3px 12px rgba(217, 154, 27, 0.32);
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

    @media (min-width: 1200px) {
        .stat-card {
            min-width: 156px;
            padding: 1.1rem 1.3rem;
        }
    }

    @media (min-width: 1600px) {
        .stat-card {
            min-width: 172px;
            padding: 1.2rem 1.4rem;
        }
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
        border-bottom-color: var(--primary) !important;
        color: var(--primary) !important;
        box-shadow: 0 3px 10px rgba(11,63,53,0.08) !important;
    }

    div[data-baseweb="tab-highlight"] {
        display: none !important;
        opacity: 0 !important;
    }

    /* ============================================================
       BUTTONS — white text on all primary/colored buttons
    ============================================================ */
    .stButton > button {
        border-radius: 28px !important;
        font-weight: 700 !important;
        padding: 0.7rem 1.4rem !important;
        border: 1.5px solid var(--border-light) !important;
        background: #FFFFFF !important;
        color: var(--text-main) !important;
        transition: all 0.2s ease !important;
        box-shadow: 0 3px 10px rgba(0,0,0,0.04) !important;
        font-family: 'Inter', sans-serif !important;
        min-height: 44px !important;
        display: inline-flex !important;
        align-items: center !important;
        justify-content: center !important;
        white-space: normal !important;
        line-height: 1.25 !important;
    }

    .stButton > button:hover {
        border-color: #94A3B8 !important;
        transform: translateY(-2px);
        color: var(--text-main) !important;
    }

    /* Primary buttons use the brand evergreen with white text. */
    .stButton > button[kind="primary"],
    .stButton > button[data-testid="baseButton-primary"],
    [data-testid="stBaseButton-primary"],
    button[data-testid="stBaseButton-primary"] {
        background: var(--primary) !important;
        background-image: none !important;
        border: none !important;
        color: #FFFFFF !important;
        box-shadow: 0 6px 20px rgba(11, 74, 59, 0.25) !important;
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
        background: var(--primary-dark) !important;
        color: #FFFFFF !important;
        transform: translateY(-3px);
        box-shadow: 0 8px 25px rgba(11, 74, 59, 0.32) !important;
    }

    .stButton > button[kind="primary"]:hover *,
    [data-testid="stBaseButton-primary"]:hover * {
        color: #FFFFFF !important;
    }

    /* ============================================================
       BILL SUMMARY CARD
    ============================================================ */
    .bill-card {
        background: #FFFFFF !important;
        border: 1px solid var(--border-light);
        border-radius: 12px;
        padding: 1rem 1.2rem;
        color: var(--text-main) !important;
        margin-top: 1rem;
    }

    .bill-row {
        display: flex;
        justify-content: space-between;
        font-size: 0.9rem;
        padding: 0.4rem 0;
        color: var(--text-muted) !important;
        font-weight: 500;
    }

    .bill-total-row {
        display: flex;
        justify-content: space-between;
        font-size: clamp(1.1rem, 4vw, 1.5rem);
        font-weight: 800;
        padding-top: 1rem;
        margin-top: 0.8rem;
        border-top: 1px solid var(--border-light);
        color: var(--secondary) !important;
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

        .brand-logo {
            width: 68px;
            height: 64px;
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

    @media screen and (max-width: 480px) {
        .app-header {
            flex-wrap: nowrap;
            padding: 0.7rem 0.75rem;
            gap: 0.5rem;
        }

        .app-header-brand {
            flex-shrink: 0;
        }

        .brand-logo {
            width: 54px;
            height: 50px;
        }

        .app-header-tagline {
            flex: 1;
            min-width: 0;
            padding: 0 0.3rem;
        }

        .tagline-line1,
        .tagline-line2 {
            font-size: clamp(0.72rem, 3.8vw, 0.95rem) !important;
            white-space: nowrap;
        }

        .app-header-right {
            flex-shrink: 0;
            gap: 0.4rem;
        }

        .stButton > button {
            padding: 0.6rem 0.7rem !important;
            border-radius: 10px !important;
        }
    }


    /* ============================================================
       FLOATING CART BUTTON
    ============================================================ */
    div[data-testid="stVerticalBlock"]:has(> div.element-container span#floating-cart-target) {
        position: fixed !important;
        right: 1.5rem !important;
        bottom: 2.5rem !important;
        z-index: 999990 !important;
        width: auto !important;
        padding: 0 !important;
        background: transparent !important;
        box-shadow: none !important;
        border: none !important;
    }
    
    div[data-testid="stVerticalBlock"]:has(> div.element-container span#floating-cart-target) .stButton > button {
        border-radius: 999px !important;
        padding: 0.9rem 1.6rem !important;
        box-shadow: 0 8px 32px rgba(11, 74, 59, 0.5) !important;
        background: var(--primary) !important;
        color: #FFFFFF !important;
        font-weight: 700 !important;
        font-size: 1.1rem !important;
        border: 2px solid #FFFFFF !important;
        display: flex !important;
        align-items: center !important;
        justify-content: center !important;
        gap: 0.5rem !important;
        transition: all 0.3s ease !important;
    }
    
    div[data-testid="stVerticalBlock"]:has(> div.element-container span#floating-cart-target) .stButton > button:hover {
        transform: scale(1.05) translateY(-3px) !important;
        box-shadow: 0 12px 40px rgba(11, 74, 59, 0.6) !important;
    }
    
    /* Small mobile tweaks for floating cart */
    @media screen and (max-width: 480px) {
        div[data-testid="stVerticalBlock"]:has(> div.element-container span#floating-cart-target) {
            right: 1rem !important;
            bottom: 2rem !important;
        }
        div[data-testid="stVerticalBlock"]:has(> div.element-container span#floating-cart-target) .stButton > button {
            padding: 0.8rem 1.2rem !important;
            font-size: 1rem !important;
        }
    }


    /* ============================================================
       DARK-MODE HARD OVERRIDE — forces ENTIRE UI to light,
       covering Android Chrome Force-Dark and all baseweb widgets.
    ============================================================ */
    @media (prefers-color-scheme: dark) {

        /* ---- Root / body ---- */
        html, body {
            color-scheme: light only !important;
            background-color: #FBF8EF !important;
            background: linear-gradient(180deg, #FBF8EF 0%, #F4EFDF 100%) !important;
            color: #173A32 !important;
            -webkit-filter: none !important;
            filter: none !important;
        }

        /* ---- Streamlit app shell ---- */
        .stApp,
        [data-testid="stAppViewContainer"],
        [data-testid="stMain"],
        [data-testid="stHeader"],
        [data-testid="stSidebar"],
        [data-testid="stBottomBlockContainer"],
        [data-testid="stDecoration"],
        .block-container {
            background-color: #FBF8EF !important;
            background: linear-gradient(180deg, #FBF8EF 0%, #F4EFDF 100%) !important;
            color: #173A32 !important;
        }

        /* ---- Streamlit containers / blocks ---- */
        [data-testid="stVerticalBlock"],
        [data-testid="stHorizontalBlock"] {
            background-color: transparent !important;
        }

        [data-testid="stVerticalBlock"] > [data-testid="stVerticalBlockBorderWrapper"] > div,
        [data-testid="stVerticalBlockBorderWrapper"] {
            background-color: #FFFFFF !important;
            border-color: #E7E0CF !important;
        }

        /* ---- All inputs / selects ---- */
        [data-baseweb="select"],
        [data-baseweb="select"] div,
        [data-baseweb="select"] li,
        [data-baseweb="select"] ul,
        [data-baseweb="input"],
        [data-baseweb="input"] div,
        [data-baseweb="base-input"],
        [data-baseweb="textarea"],
        input, select, textarea,
        [role="listbox"],
        [role="option"] {
            background-color: #FFFFFF !important;
            color: #173A32 !important;
            border-color: #E7E0CF !important;
        }

        /* ---- Dropdowns / popovers ---- */
        [data-baseweb="popover"],
        [data-baseweb="menu"],
        ul[data-baseweb="menu"],
        [data-baseweb="menu"] li {
            background-color: #FFFFFF !important;
            color: #173A32 !important;
        }

        /* ---- Tabs ---- */
        button[data-baseweb="tab"] {
            background: #FFFFFF !important;
            color: #173A32 !important;
        }

        button[data-baseweb="tab"][aria-selected="true"] {
            background: #FFFFFF !important;
            color: #0B4A3B !important;
            border-color: #0B4A3B !important;
        }

        div[data-baseweb="tab-list"],
        div[data-baseweb="tab-panel"] {
            background-color: transparent !important;
        }

        /* ---- Radio buttons ---- */
        [data-testid="stRadio"] label,
        [data-testid="stRadio"] div,
        [data-testid="stRadio"] span,
        [data-testid="stRadio"] p {
            color: #173A32 !important;
        }
        
        /* Removed overly aggressive transparent background for radio buttons */

        /* ---- Checkboxes ---- */
        [data-testid="stCheckbox"] label,
        [data-testid="stCheckbox"] span,
        [data-testid="stCheckbox"] p {
            color: #173A32 !important;
        }

        /* ---- Slider ---- */
        [data-testid="stSlider"],
        [data-testid="stSlider"] [data-baseweb="slider"] p {
            color: #173A32 !important;
            background-color: transparent !important;
        }
        /* Inactive rail */
        [data-testid="stSlider"] [data-baseweb="slider"] [data-testid="stSliderTrack"] {
            background-color: #FEE2E2 !important;
        }
        /* Active fill */
        [data-testid="stSlider"] [data-baseweb="slider"] [data-testid="stSliderTrackFill"] {
            background-color: var(--danger) !important;
        }
        /* Thumb */
        [data-testid="stSlider"] [data-baseweb="slider"] [role="slider"] {
            background-color: var(--danger) !important;
            border-color: var(--danger) !important;
        }

        /* ---- Caption / small text / labels ---- */
        [data-testid="stCaptionContainer"] p,
        [data-testid="stCaptionContainer"] span,
        .stCaption, small {
            color: #66766D !important;
        }

        /* ---- Selectbox label ---- */
        [data-testid="stSelectbox"] label,
        [data-testid="stSelectbox"] p {
            color: #173A32 !important;
        }

        /* ---- Number input ---- */
        [data-testid="stNumberInput"] label,
        [data-testid="stNumberInput"] p,
        [data-testid="stNumberInputField"] {
            color: #173A32 !important;
            background-color: #FFFFFF !important;
        }

        /* ---- Text input / Text area ---- */
        [data-testid="stTextInput"] label,
        [data-testid="stTextArea"] label {
            color: #173A32 !important;
        }
        [data-testid="stTextInput"] input,
        [data-testid="stTextArea"] textarea {
            background-color: #FFFFFF !important;
            color: #173A32 !important;
        }

        /* ---- Alerts / info / error / warning / success ---- */
        [data-testid="stAlert"],
        [data-testid="stInfo"],
        [data-testid="stWarning"],
        [data-testid="stSuccess"],
        [data-testid="stError"],
        .stAlert,
        [role="alert"] {
            background-color: #FFFFFF !important;
            color: #173A32 !important;
        }

        /* ---- Toast ---- */
        [data-testid="stToast"],
        [data-testid="stToastContainer"] {
            background-color: #FFFFFF !important;
            color: #173A32 !important;
        }

        /* ---- Expander ---- */
        [data-testid="stExpander"],
        [data-testid="stExpanderDetails"],
        [data-testid="stExpanderToggleIcon"] {
            background-color: #FFFFFF !important;
            color: #173A32 !important;
        }

        /* ---- Form ---- */
        [data-testid="stForm"],
        [data-testid="stFormSubmitButton"] {
            background-color: #FFFFFF !important;
            color: #173A32 !important;
        }

        /* ---- Buttons — secondary (default) ---- */
        .stButton > button {
            background: #FFFFFF !important;
            color: #173A32 !important;
            border-color: #E7E0CF !important;
        }

        .stButton > button:hover {
            color: #173A32 !important;
        }

        /* ---- Buttons — primary (brand) ---- */
        .stButton > button[kind="primary"],
        .stButton > button[data-testid="baseButton-primary"],
        [data-testid="stBaseButton-primary"],
        button[data-testid="stBaseButton-primary"] {
            background: #0B4A3B !important;
            background-image: none !important;
            border: none !important;
            color: #FFFFFF !important;
            box-shadow: 0 6px 20px rgba(11, 74, 59, 0.25) !important;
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

        /* ---- Broad heading / text — exclude app-header brand elements ---- */
        h1, h2, h3, h4, h5, h6,
        [data-testid="stMarkdownContainer"] p,
        [data-testid="stMarkdownContainer"] span:not(.app-header-badge):not(.table-pill):not(.tagline-line1):not(.tagline-line2),
        [data-testid="stMarkdownContainer"] div:not(.app-header-tagline),
        [data-testid="stMarkdownContainer"] strong,
        [data-testid="stMarkdownContainer"] li,
        [data-testid="stWidgetLabel"] p,
        [data-testid="stWidgetLabel"] label {
            color: #173A32 !important;
        }

        /* ---- App header — keep white text on dark green banner ---- */
        .app-header-brand div,
        .app-header-brand span,
        .app-header-brand h1,
        .app-header .app-header-badge,
        .app-header .app-header-badge .icon-label,
        .app-header .app-header-badge .icon-label * {
            color: #0B3F35 !important;
        }
        .app-header .table-pill,
        .app-header .table-pill .icon-label,
        .app-header .table-pill .icon-label * {
            color: #0B3F35 !important;
        }
        /* ---- Tagline colours — must override broad span rule above ---- */
        .app-header .tagline-line1,
        .app-header-tagline .tagline-line1 {
            color: #ffffff !important;
        }
        .app-header .tagline-line2,
        .app-header-tagline .tagline-line2 {
            color: #E8A020 !important;
            border-bottom-color: #E8A020 !important;
        }

        /* ---- Stat strip cards ---- */
        .stat-card {
            background: #FFFFFF !important;
            border-color: #E2E8F0 !important;
        }

        .stat-card .stat-value,
        .stat-card .stat-label,
        .stat-card div {
            color: #173A32 !important;
        }

        /* ---- Budget progress ---- */
        .budget-progress-wrap {
            background: #FFFFFF !important;
        }

        /* ---- Scrollbars (Chrome) ---- */
        ::-webkit-scrollbar {
            background: #FBF8EF !important;
        }
        ::-webkit-scrollbar-thumb {
            background: #C4B99A !important;
        }
    }


    /* ============================================================
       TAGLINE COLOURS — global, covers both light and dark themes
    ============================================================ */
    .app-header .tagline-line1,
    .app-header-tagline .tagline-line1,
    [data-testid="stMarkdownContainer"] .tagline-line1 {
        color: #ffffff !important;
    }
    .app-header .tagline-line2,
    .app-header-tagline .tagline-line2,
    [data-testid="stMarkdownContainer"] .tagline-line2 {
        color: #E8A020 !important;
        border-bottom-color: #E8A020 !important;
    }

    [data-testid="stMarkdownContainer"] .bill-card {

        background: #FFFFFF !important;
        border: 1px solid var(--border-light);
        color: var(--text-main) !important;
    }

    [data-testid="stMarkdownContainer"] .bill-card .bill-row,
    [data-testid="stMarkdownContainer"] .bill-card .bill-row span {
        color: var(--text-muted) !important;
    }

    [data-testid="stMarkdownContainer"] .bill-card .bill-total-row,
    [data-testid="stMarkdownContainer"] .bill-card .bill-total-row span {
        color: var(--secondary) !important;
        border-color: var(--border-light) !important;
    }

    .app-header .app-header-badge,
    .app-header .app-header-badge .icon-label,
    .app-header .app-header-badge .icon-label * {
        color: #0B3F35 !important;
    }

    .app-header .table-pill,
    .app-header .table-pill .icon-label,
    .app-header .table-pill .icon-label * {
        color: #0B3F35 !important;
    }

    .app-header .app-header-badge svg,
    .app-header .table-pill svg {
        color: #0B3F35 !important;
        stroke: currentColor !important;
    }

    div[data-testid="stHorizontalBlock"]:has([class*="st-key-cart_inc_"]):not(:has(> [data-testid="stColumn"] > [data-testid="stVerticalBlock"] > [data-testid="stElementContainer"][class*="st-key-cart_inc_"])) {
        flex-wrap: nowrap !important;
        align-items: center !important;
        gap: 0.5rem !important;
        width: 100% !important;
    }

    div[data-testid="stHorizontalBlock"]:has([class*="st-key-cart_inc_"]):not(:has(> [data-testid="stColumn"] > [data-testid="stVerticalBlock"] > [data-testid="stElementContainer"][class*="st-key-cart_inc_"])) > [data-testid="stColumn"]:nth-child(1) {
        flex: 0 0 64px !important;
        width: 64px !important;
        min-width: 64px !important;
        max-width: 64px !important;
    }

    div[data-testid="stHorizontalBlock"]:has([class*="st-key-cart_inc_"]):not(:has(> [data-testid="stColumn"] > [data-testid="stVerticalBlock"] > [data-testid="stElementContainer"][class*="st-key-cart_inc_"])) > [data-testid="stColumn"]:nth-child(2) {
        flex: 1 1 auto !important;
        width: auto !important;
        min-width: 0 !important;
    }

    div[data-testid="stHorizontalBlock"]:has([class*="st-key-cart_inc_"]):not(:has(> [data-testid="stColumn"] > [data-testid="stVerticalBlock"] > [data-testid="stElementContainer"][class*="st-key-cart_inc_"])) > [data-testid="stColumn"]:nth-child(3) {
        flex: 0 0 138px !important;
        width: 138px !important;
        min-width: 138px !important;
        max-width: 138px !important;
    }

    div[data-testid="stHorizontalBlock"]:has(> [data-testid="stColumn"] > [data-testid="stVerticalBlock"] > [data-testid="stElementContainer"][class*="st-key-cart_inc_"]) {
        flex-wrap: nowrap !important;
        justify-content: flex-end !important;
        align-items: center !important;
        gap: 0.4rem !important;
        width: 100% !important;
    }

    div[data-testid="stHorizontalBlock"]:has(> [data-testid="stColumn"] > [data-testid="stVerticalBlock"] > [data-testid="stElementContainer"][class*="st-key-cart_inc_"]) > [data-testid="stColumn"] {
        flex: 0 0 42px !important;
        width: 42px !important;
        min-width: 42px !important;
        max-width: 42px !important;
        padding: 0 !important;
    }

    div[data-testid="stHorizontalBlock"]:has(> [data-testid="stColumn"] > [data-testid="stVerticalBlock"] > [data-testid="stElementContainer"][class*="st-key-cart_inc_"]) .stButton > button {
        box-sizing: border-box !important;
        width: 42px !important;
        min-width: 42px !important;
        height: 44px !important;
        min-height: 44px !important;
        padding: 0 !important;
        border-radius: 50% !important;
    }

    .st-key-close_drawer_btn .stButton > button {
        width: 44px !important;
        min-width: 44px !important;
        margin-left: auto !important;
        padding: 0 !important;
    }

    div[data-testid="stHorizontalBlock"]:has([class*="st-key-close_drawer_btn"]) {
        flex-wrap: nowrap !important;
        align-items: center !important;
        justify-content: space-between !important;
    }

    div[data-testid="stHorizontalBlock"]:has([class*="st-key-close_drawer_btn"]) > [data-testid="stColumn"]:first-child {
        flex: 1 1 auto !important;
        width: auto !important;
        min-width: 0 !important;
    }

    div[data-testid="stHorizontalBlock"]:has([class*="st-key-close_drawer_btn"]) > [data-testid="stColumn"]:last-child {
        flex: 0 0 44px !important;
        width: 44px !important;
        min-width: 44px !important;
        max-width: 44px !important;
    }

    .st-key-close_drawer_btn [data-testid="stBaseButton-secondary"] {
        width: 44px !important;
        min-width: 44px !important;
        max-width: 44px !important;
    }

    .st-key-clear_cart_btn,
    .st-key-checkout_btn {
        width: 100% !important;
    }

    .st-key-clear_cart_btn .stButton > button,
    .st-key-checkout_btn .stButton > button {
        width: 100% !important;
    }

    @media (max-width: 640px) {
        div[data-testid="stHorizontalBlock"]:has(.st-key-clear_cart_btn):has(.st-key-checkout_btn) {
            flex-wrap: wrap !important;
            flex: 0 0 calc(100% + 48px) !important;
            width: calc(100% + 48px) !important;
            max-width: none !important;
            margin-right: -48px !important;
        }

        div[data-testid="stHorizontalBlock"]:has(.st-key-clear_cart_btn):has(.st-key-checkout_btn) > [data-testid="stColumn"] {
            flex: 0 0 100% !important;
            width: 100% !important;
            min-width: 0 !important;
            max-width: 100% !important;
        }

        div[data-testid="stVerticalBlock"]:has(> [data-testid="stElementContainer"] span#sticky-footer) > [data-testid="stHorizontalBlock"] {
            width: 100% !important;
            align-items: stretch !important;
        }

        div[data-testid="stVerticalBlock"]:has(> [data-testid="stElementContainer"] span#sticky-footer) > [data-testid="stHorizontalBlock"] > [data-testid="stColumn"] {
            flex: 1 1 100% !important;
            width: 100% !important;
            min-width: 0 !important;
            max-width: 100% !important;
        }

    }

    .ui-icon {
        display: inline-block;
        vertical-align: middle;
        flex: 0 0 auto;
    }

    .icon-label {
        display: inline-flex;
        align-items: center;
        gap: 0.45rem;
    }

    [data-testid="stIconMaterial"] {
        font-family: "Material Symbols Rounded" !important;
        font-weight: normal !important;
        font-style: normal !important;
        font-size: 20px !important;
        line-height: 1 !important;
        letter-spacing: normal !important;
        text-transform: none !important;
        white-space: nowrap !important;
        word-wrap: normal !important;
        direction: ltr !important;
        font-feature-settings: "liga" 1 !important;
        font-variant-ligatures: common-ligatures !important;
        -webkit-font-feature-settings: "liga" 1 !important;
        -webkit-font-smoothing: antialiased !important;
    }

    /* ============================================================
       RADIO BUTTON CUSTOMIZATION
    ============================================================ */
    
    /* Undo any global transparent background that hides the radio buttons */
    [data-testid="stRadio"] [data-baseweb="radio"] div {
        /* Let Streamlit's native layout engine handle positioning */
    }

    /* Ensure label text is properly colored without breaking layout */
    [data-testid="stRadio"] [data-baseweb="radio"] p,
    [data-testid="stRadio"] [data-baseweb="radio"] label {
        color: #173A32 !important;
    }

    /* Space between options for horizontal layout */
    [data-testid="stRadio"] [role="radiogroup"] {
        gap: 2rem !important;
    }

    /* ============================================================
       CART DRAWER — permanent CSS (always loaded so <style> tags
       never disappear from <head> between rerenders, which would
       cause DOM-shift bugs with Streamlit's element reconciliation).

       Visibility is driven purely by whether the container has
       a child span#cart-drawer-open (visible) or
       span#cart-drawer-closed (hidden / zero-size placeholder).
    ============================================================ */

    /* 1. Dark semi-transparent backdrop behind the cart drawer —
       Applied to body::before when the drawer is open.
       z-index is 999990, placing it above page content (and behind the drawer at 999999).
       pointer-events: none ensures it never blocks clicks or touches. */
    body:has(span#cart-drawer-open)::before {
        content: "";
        position: fixed;
        top: 0;
        left: 0;
        width: 100vw;
        height: 100vh;
        background: rgba(0, 0, 0, 0.45);
        z-index: 999990;
        pointer-events: none;
        transition: opacity 0.3s ease;
    }

    /* 2. OPEN state — fixed sliding panel */
    div[data-testid="stVerticalBlock"]:has(> div.element-container span#cart-drawer-open) {
        position: fixed !important;
        top: 0 !important;
        right: 0 !important;
        width: 35vw !important;
        min-width: 380px !important;
        max-width: 100vw !important;
        height: 100vh !important;
        background: white !important;
        z-index: 999999 !important;
        padding: 0 1.5rem !important;
        margin: 0 !important;
        box-shadow: -5px 0 25px rgba(0,0,0,0.2) !important;
        display: flex !important;
        flex-direction: column !important;
        overflow-y: auto !important;
        overflow-x: hidden !important;
        animation: cartSlideIn 0.3s ease-out forwards !important;
    }

    /* 3. CLOSED state — completely hidden, zero size, no interaction */
    div[data-testid="stVerticalBlock"]:has(> div.element-container span#cart-drawer-closed) {
        display: none !important;
        visibility: hidden !important;
        width: 0 !important;
        height: 0 !important;
        overflow: hidden !important;
        pointer-events: none !important;
        position: absolute !important;
        top: -9999px !important;
        left: -9999px !important;
    }

    @keyframes cartSlideIn {
        from { transform: translateX(100%); }
        to   { transform: translateX(0); }
    }

    /* 4. Responsive widths for open drawer */
    @media (max-width: 992px) {
        div[data-testid="stVerticalBlock"]:has(> div.element-container span#cart-drawer-open) {
            width: 50vw !important;
        }
    }
    @media (max-width: 768px) {
        div[data-testid="stVerticalBlock"]:has(> div.element-container span#cart-drawer-open) {
            width: 75vw !important;
        }
    }
    @media (max-width: 480px) {
        div[data-testid="stVerticalBlock"]:has(> div.element-container span#cart-drawer-open) {
            width: 100vw !important;
            min-width: 100vw !important;
        }
    }

    /* 5. Sticky Header inside drawer */
    div[data-testid="stVerticalBlock"]:has(> div.element-container span#sticky-header) {
        position: sticky !important;
        top: 0 !important;
        background: white !important;
        z-index: 100 !important;
        margin-left: -1.5rem !important;
        margin-right: -1.5rem !important;
        padding: 1.5rem 1.5rem 0.5rem 1.5rem !important;
        border-bottom: 1px solid #E2E8F0 !important;
        margin-bottom: 1rem !important;
    }

    /* 6. Sticky Footer inside drawer */
    div[data-testid="stVerticalBlock"]:has(> div.element-container span#sticky-footer) {
        position: sticky !important;
        bottom: 0 !important;
        background: white !important;
        z-index: 100 !important;
        margin-left: -1.5rem !important;
        margin-right: -1.5rem !important;
        padding: 1rem 1.5rem 1.5rem 1.5rem !important;
        border-top: 1px solid #E2E8F0 !important;
        margin-top: auto !important;
    }

    </style>
    """, unsafe_allow_html=True)