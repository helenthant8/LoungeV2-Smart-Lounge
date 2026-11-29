
import streamlit as st
from pathlib import Path

from customer.customer_portal import render_customer_portal


# ==========================================
# 1. PAGE CONFIGURATION
# ==========================================

st.set_page_config(
    page_title="Marhaba Smart Lounge",
    page_icon="✈️",
    layout="wide",
    initial_sidebar_state="collapsed"
)

BASE_DIR = Path(__file__).resolve().parent
ASSETS_DIR = BASE_DIR / "assets"


# ==========================================
# 2. THEME SWITCH
# ==========================================

dark_mode = st.toggle(
    "🌙 Dark Mode",
    value=False,
    key="theme_switch"
)

if dark_mode:
    background = "#171717"
    surface = "#242424"
    text = "#FFFFFF"
    muted = "#B8B8B8"
    border = "#3A3A3A"
    accent = "#ED1164"
    logo_file = ASSETS_DIR / "marhaba_dark.jpg"

else:
    background = "#FFFFFF"
    surface = "#F8F9FC"
    text = "#202124"
    muted = "#707782"
    border = "#E5E7EB"
    accent = "#ED1164"
    logo_file = ASSETS_DIR / "marhaba_white.jpg"


# ==========================================
# 3. BRAND DESIGN SYSTEM
# ==========================================

st.markdown(
    f"""
    <style>

    @import url(
        'https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600;700&display=swap'
    );

    html, body, [class*="css"] {{
        font-family: 'Inter', Arial, sans-serif;
    }}

    .stApp {{
        background-color: {background};
        color: {text};
    }}

    [data-testid="stAppViewContainer"] {{
        background-color: {background};
    }}

    [data-testid="stHeader"] {{
        background-color: {background};
    }}

    /* Typography */

    h1, h2, h3, h4, p, label, li {{
        color: {text};
        font-family: 'Inter', Arial, sans-serif;
    }}

    .hero-title {{
        font-family: 'Inter', Arial, sans-serif;
        font-size: 64px;
        font-weight: 600;
        line-height: 1.15;
        letter-spacing: -2px;
        color: {text};
        margin-top: 20px;
        margin-bottom: 16px;
    }}

    .hero-description {{
        font-size: 18px;
        line-height: 1.7;
        font-weight: 400;
        color: {muted};
        max-width: 760px;
        margin-bottom: 28px;
    }}

    /* Brand colour */

    .brand-accent {{
        color: #ED1164;
    }}

    /* Dark Mode toggle */

    [data-testid="stToggle"] {{
        background-color: #000000 !important;
        padding: 10px 14px !important;
        border-radius: 9px !important;
        border: 1px solid #333333 !important;
    }}

    [data-testid="stToggle"] label,
    [data-testid="stToggle"] p,
    [data-testid="stToggle"] span {{
        color: #FFFFFF !important;
    }}

    /* Inputs */

    [data-testid="stTextInput"] input {{
        background-color: {surface};
        color: {text};
        border: 1px solid {border};
        border-radius: 8px;
    }}

    [data-baseweb="select"] > div {{
        background-color: {surface};
        color: {text};
        border-color: {border};
    }}

    /* Forms and tables */

    [data-testid="stForm"] {{
        background-color: {surface};
        border: 1px solid {border};
        border-radius: 12px;
        padding: 18px;
    }}

    [data-testid="stDataFrame"] {{
        border: 1px solid {border};
        border-radius: 10px;
    }}

    /* Buttons */

    .stButton button,
    .stFormSubmitButton button {{
        background-color: #ED1164;
        color: #FFFFFF;
        border: 1px solid #ED1164;
        border-radius: 8px;
        font-weight: 600;
        padding: 8px 18px;
    }}

    .stButton button:hover,
    .stFormSubmitButton button:hover {{
        background-color: #C90D54;
        color: #FFFFFF;
        border-color: #C90D54;
    }}

    /* Dividers and captions */

    hr {{
        border-color: {border};
    }}

    [data-testid="stCaptionContainer"] {{
        color: {muted};
    }}

    /* Mobile responsive typography */

    @media (max-width: 768px) {{
        .hero-title {{
            font-size: 38px;
            letter-spacing: -1px;
        }}

        .hero-description {{
            font-size: 16px;
        }}
    }}

    </style>
    """,
    unsafe_allow_html=True
)


# ==========================================
# 4. MARHABA BRAND HEADER
# ==========================================

header_left, header_right = st.columns([4, 1])

with header_left:

    if logo_file.exists():
        st.image(str(logo_file), width=160)
    else:
        st.markdown(
            "<h2 style='color:#ED1164;'>marhaba</h2>",
            unsafe_allow_html=True
        )

with header_right:
    st.markdown(
        f"<p style='text-align:right;color:{muted};'>"
        "SMART LOUNGE"
        "</p>",
        unsafe_allow_html=True
    )


st.divider()


# ==========================================
# 5. LANDING PAGE HERO
# ==========================================

st.markdown(
    """
    <div class="hero-title">
        A warmer welcome.<br>
        <span style="color:#ED1164;">
            A smarter lounge.
        </span>
    </div>

    <div class="hero-description">
        Experience a more seamless airport lounge journey
        with digital self-service, convenient table reservations,
        and connected lounge operations.
    </div>
    """,
    unsafe_allow_html=True
)


# ==========================================
# 6. CUSTOMER PORTAL
# ==========================================

qr_token = st.query_params.get("token")

render_customer_portal(qr_token)


# ==========================================
# 7. FOOTER
# ==========================================

st.divider()

st.markdown(
    f"""
    <div style="
        text-align:center;
        padding:20px;
        color:{muted};
        font-size:12px;
    ">
        <strong style="color:#ED1164;">
            MARHABA SMART LOUNGE
        </strong>
        <br>
        Independent Learning Prototype
    </div>
    """,
    unsafe_allow_html=True
)
