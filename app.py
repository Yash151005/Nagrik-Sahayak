"""Nagrik Sahayak — Smart Bharat AI Civic Companion.

Main Streamlit application entrypoint. Renders the home page
with feature cards, suggested-question chips, and initializes
the database with seed data. Works without MongoDB via
in-memory fallback storage.
"""

import uuid

import streamlit as st
from dotenv import load_dotenv

from lib.db import (
    get_database,
    get_mongo_client,
    is_using_fallback,
    seed_helplines,
    seed_quiz,
    seed_services,
)
from lib.i18n import get_label, language_selector

# Load environment variables from .env file
load_dotenv()

# --- Page Configuration ---
st.set_page_config(
    page_title="Nagrik Sahayak — Smart Bharat AI Civic Companion",
    page_icon="🇮🇳",
    layout="wide",
    initial_sidebar_state="expanded",
)

# --- Custom CSS for bright, friendly design ---
st.markdown(
    """
    <style>
    /* Tricolor accent bar */
    .tricolor-bar {
        display: flex;
        height: 6px;
        border-radius: 3px;
        overflow: hidden;
        margin-bottom: 1rem;
    }
    .tricolor-bar .saffron { flex: 1; background: #FF9933; }
    .tricolor-bar .white {
        flex: 1;
        background: #FFFFFF;
        border-top: 1px solid #E5E7EB;
        border-bottom: 1px solid #E5E7EB;
    }
    .tricolor-bar .green { flex: 1; background: #138808; }

    /* App header */
    .app-header {
        text-align: center;
        padding: 1rem 0 0.5rem 0;
    }
    .app-header h1 {
        font-size: 2.2rem;
        font-weight: 700;
        color: #0F172A;
        margin-bottom: 0.25rem;
    }
    .app-header p {
        font-size: 1.1rem;
        color: #475569;
        margin-top: 0;
    }

    /* Greeting */
    .greeting {
        text-align: center;
        font-size: 1.5rem;
        font-weight: 600;
        color: #1E40AF;
        padding: 1.5rem 0 1rem 0;
    }

    /* Suggestion chips */
    .chip-container {
        display: flex;
        flex-wrap: wrap;
        justify-content: center;
        gap: 0.75rem;
        padding: 0.5rem 0 2rem 0;
    }
    .chip {
        background: #EFF6FF;
        border: 1px solid #BFDBFE;
        border-radius: 24px;
        padding: 0.5rem 1.25rem;
        font-size: 0.95rem;
        color: #1E40AF;
        cursor: default;
        transition: all 0.2s ease;
    }
    .chip:hover {
        background: #DBEAFE;
        border-color: #93C5FD;
    }

    /* Feature cards */
    .feature-card {
        background: #FFFFFF;
        border: 1px solid #E2E8F0;
        border-radius: 16px;
        padding: 1.5rem;
        text-align: center;
        transition: all 0.3s ease;
        box-shadow: 0 1px 3px rgba(0, 0, 0, 0.06);
        height: 100%;
    }
    .feature-card:hover {
        box-shadow: 0 8px 25px rgba(37, 99, 235, 0.12);
        transform: translateY(-2px);
        border-color: #93C5FD;
    }
    .feature-card .icon {
        font-size: 2.2rem;
        margin-bottom: 0.5rem;
    }
    .feature-card h3 {
        font-size: 1rem;
        font-weight: 600;
        color: #0F172A;
        margin-bottom: 0.4rem;
    }
    .feature-card p {
        font-size: 0.85rem;
        color: #64748B;
        line-height: 1.4;
    }

    /* Sidebar styling */
    [data-testid="stSidebar"] {
        background-color: #F8FAFC;
    }

    /* Hide default Streamlit footer */
    footer { visibility: hidden; }

    /* General spacing */
    .block-container {
        padding-top: 1rem;
    }
    </style>
    """,
    unsafe_allow_html=True,
)

# --- Session Initialization ---
if "session_id" not in st.session_state:
    st.session_state["session_id"] = str(uuid.uuid4())

# --- Language Selector (sidebar) ---
lang = language_selector()

# --- Sidebar branding ---
with st.sidebar:
    st.markdown("---")
    st.markdown(
        f"**🇮🇳 {get_label('app_title', lang)}**\n\n"
        f"_{get_label('app_subtitle', lang)}_"
    )
    st.markdown(
        "<div style='font-size:0.8rem; color:#94A3B8; margin-top:1rem;'>"
        "Built with ❤️ for Smart Bharat</div>",
        unsafe_allow_html=True,
    )

# --- Database Initialization ---
client = get_mongo_client()
db = get_database(client)
seed_services(db)
seed_helplines(db)
seed_quiz(db)

# --- Database Status Indicator in Sidebar ---
with st.sidebar:
    st.markdown("---")
    if is_using_fallback():
        st.markdown("🟢 **System Mode**: Local Sandbox")
    else:
        st.markdown("🟢 **System Mode**: Connected Cloud DB")


# --- Tricolor Accent Bar ---
st.markdown(
    '<div class="tricolor-bar">'
    '<div class="saffron"></div>'
    '<div class="white"></div>'
    '<div class="green"></div>'
    "</div>",
    unsafe_allow_html=True,
)

# --- App Header ---
st.markdown(
    f'<div class="app-header">'
    f"<h1>🇮🇳 {get_label('app_title', lang)}</h1>"
    f"<p>{get_label('app_subtitle', lang)}</p>"
    f"</div>",
    unsafe_allow_html=True,
)

# --- Greeting ---
st.markdown(
    f'<div class="greeting">{get_label("greeting", lang)}</div>',
    unsafe_allow_html=True,
)

# --- Suggested Question Chips ---
chip_1 = get_label("chip_birth_cert", lang)
chip_2 = get_label("chip_streetlight", lang)
chip_3 = get_label("chip_complaint", lang)

st.markdown(
    f'<div class="chip-container">'
    f'<span class="chip">💡 {chip_1}</span>'
    f'<span class="chip">💡 {chip_2}</span>'
    f'<span class="chip">💡 {chip_3}</span>'
    f"</div>",
    unsafe_allow_html=True,
)

# --- Feature Cards (4x3 grid) ---
st.markdown("---")
st.markdown("### 🚀 What can I help you with?")
st.markdown("")

# Row 1: Core Features
col1, col2, col3, col4 = st.columns(4, gap="medium")

cards_row1 = [
    (col1, "💬", get_label("card_assistant", lang), get_label("card_assistant_desc", lang)),
    (col2, "🏛️", get_label("card_services", lang), get_label("card_services_desc", lang)),
    (col3, "📢", get_label("card_report", lang), get_label("card_report_desc", lang)),
    (col4, "📋", get_label("card_track", lang), get_label("card_track_desc", lang)),
]

for col, icon, title, desc in cards_row1:
    with col:
        with st.container(border=True):
            st.markdown(
                f'<div class="feature-card">'
                f'<div class="icon">{icon}</div>'
                f"<h3>{title}</h3>"
                f"<p>{desc}</p>"
                f"</div>",
                unsafe_allow_html=True,
            )

# Row 2: Smart Features
col5, col6, col7, col8 = st.columns(4, gap="medium")

cards_row2 = [
    (col5, "🎯", get_label("card_schemes", lang), get_label("card_schemes_desc", lang)),
    (col6, "📊", "Analytics Dashboard", "Real-time insights and charts on civic data."),
    (col7, "✅", "Document Checklist", "Track required documents for any service."),
    (col8, "📝", "RTI Assistant", "Draft RTI applications with AI help."),
]

for col, icon, title, desc in cards_row2:
    with col:
        with st.container(border=True):
            st.markdown(
                f'<div class="feature-card">'
                f'<div class="icon">{icon}</div>'
                f"<h3>{title}</h3>"
                f"<p>{desc}</p>"
                f"</div>",
                unsafe_allow_html=True,
            )

# Row 3: Utility Features
col9, col10, col11, col12 = st.columns(4, gap="medium")

cards_row3 = [
    (col9, "🆘", "Emergency Helplines", "Quick access to 20+ emergency numbers."),
    (col10, "🔄", "Compare Schemes", "Side-by-side scheme comparison tool."),
    (col11, "🧠", "Civic Quiz", "Test your civic knowledge with fun quizzes."),
    (col12, "⭐", "Feedback", "Rate your experience and help us improve."),
]

for col, icon, title, desc in cards_row3:
    with col:
        with st.container(border=True):
            st.markdown(
                f'<div class="feature-card">'
                f'<div class="icon">{icon}</div>'
                f"<h3>{title}</h3>"
                f"<p>{desc}</p>"
                f"</div>",
                unsafe_allow_html=True,
            )

# --- Stats Bar ---
st.markdown("---")
st.markdown(
    "<div style='text-align:center; padding:1.5rem 0;'>"
    "<div style='display:flex; justify-content:center; gap:3rem; flex-wrap:wrap;'>"
    "<div>"
    "<div style='font-size:2rem; font-weight:700; color:#2563EB;'>12</div>"
    "<div style='color:#64748B; font-size:0.9rem;'>Features</div>"
    "</div>"
    "<div>"
    "<div style='font-size:2rem; font-weight:700; color:#059669;'>16</div>"
    "<div style='color:#64748B; font-size:0.9rem;'>Services & Schemes</div>"
    "</div>"
    "<div>"
    "<div style='font-size:2rem; font-weight:700; color:#D97706;'>5</div>"
    "<div style='color:#64748B; font-size:0.9rem;'>Languages</div>"
    "</div>"
    "<div>"
    "<div style='font-size:2rem; font-weight:700; color:#DC2626;'>20</div>"
    "<div style='color:#64748B; font-size:0.9rem;'>Helpline Numbers</div>"
    "</div>"
    "</div></div>",
    unsafe_allow_html=True,
)

# --- Footer ---
st.markdown("---")
st.markdown(
    "<div style='text-align:center; color:#94A3B8; font-size:0.85rem; padding:1rem 0;'>"
    "Navigate to specific features using the sidebar menu → | "
    "Powered by Groq AI + Streamlit"
    "</div>",
    unsafe_allow_html=True,
)
