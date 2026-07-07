"""Schemes for You page for Nagrik Sahayak.

Provides personalized government scheme recommendations based
on the citizen's age, occupation, income, and state.
"""

import uuid

import streamlit as st
from dotenv import load_dotenv

from lib.db import get_database, get_mongo_client, get_all_services
from lib.groq_client import recommend_schemes
from lib.i18n import INDIAN_STATES, get_label, language_selector
from lib.utils import check_rate_limit, validate_scheme_form

load_dotenv()

st.set_page_config(
    page_title="Schemes for You — Nagrik Sahayak",
    page_icon="🎯",
    layout="wide",
)

# --- Session Initialization ---
if "session_id" not in st.session_state:
    st.session_state["session_id"] = str(uuid.uuid4())

# --- Language selector ---
lang = language_selector()

# --- Sidebar branding ---
with st.sidebar:
    st.markdown("---")
    st.markdown(f"**🇮🇳 {get_label('app_title', lang)}**")

# --- DB connection ---
db = None
try:
    client = get_mongo_client()
    db = get_database(client)
except Exception:
    pass

# --- Page Header ---
st.markdown(
    f"<h1 style='color:#0F172A;'>{get_label('schemes_title', lang)}</h1>",
    unsafe_allow_html=True,
)
st.markdown(
    "<p style='color:#64748B; margin-bottom:1.5rem;'>"
    "Tell us about yourself and we'll recommend government schemes "
    "that you may be eligible for.</p>",
    unsafe_allow_html=True,
)

st.markdown("---")

# --- Intake Form ---
occupations = get_label("schemes_occupations", lang)
income_brackets = get_label("schemes_income_brackets", lang)

with st.form("scheme_intake_form"):
    col1, col2 = st.columns(2)

    with col1:
        age = st.number_input(
            label=get_label("schemes_age", lang),
            min_value=1,
            max_value=120,
            value=30,
            step=1,
            key="scheme_age",
        )

        occupation = st.selectbox(
            label=get_label("schemes_occupation", lang),
            options=occupations,
            key="scheme_occupation",
        )

    with col2:
        income_bracket = st.selectbox(
            label=get_label("schemes_income", lang),
            options=income_brackets,
            key="scheme_income",
        )

        state = st.selectbox(
            label=get_label("schemes_state", lang),
            options=INDIAN_STATES,
            key="scheme_state",
        )

    submitted = st.form_submit_button(
        get_label("schemes_find", lang),
        use_container_width=True,
        type="primary",
    )

# --- Handle submission ---
if submitted:
    # Validate
    is_valid, error_msg = validate_scheme_form(
        int(age), occupation, income_bracket, state
    )

    if not is_valid:
        st.error(f"⚠️ {error_msg}")
    elif db is None:
        st.error("⚠️ Database connection unavailable. Please try again later.")
    else:
        # Rate limit
        allowed, wait_time = check_rate_limit(
            "schemes_rate_limit", cooldown_seconds=5.0
        )
        if not allowed:
            st.warning(
                f"Please wait {wait_time} seconds before requesting "
                f"another recommendation."
            )
        else:
            with st.spinner(get_label("loading", lang)):
                # Get all schemes from DB
                all_services = get_all_services(db)

                # Build user profile
                profile = {
                    "age": int(age),
                    "occupation": occupation,
                    "income_bracket": income_bracket,
                    "state": state,
                }

                # Get AI recommendations
                try:
                    recommendations = recommend_schemes(
                        profile, all_services, language=lang
                    )

                    # Display results
                    st.markdown("---")
                    st.markdown(
                        f"### 🎯 {get_label('schemes_results', lang)}"
                    )

                    with st.container(border=True):
                        st.markdown(
                            "<div style='background:#F0FDF4; padding:1rem; "
                            "border-radius:8px; border-left:4px solid #22C55E; "
                            "margin-bottom:1rem;'>"
                            "<strong>Based on your profile:</strong> "
                            f"Age {age}, {occupation}, {income_bracket}, {state}"
                            "</div>",
                            unsafe_allow_html=True,
                        )
                        st.markdown(recommendations)

                except Exception:
                    st.error(get_label("error_generic", lang))

# --- Information Note ---
st.markdown("---")
st.info(
    "ℹ️ **Note:** Recommendations are AI-generated based on general eligibility criteria. "
    "Please verify your eligibility on the official government portals before applying. "
    "Scheme availability may vary by state and individual circumstances."
)
