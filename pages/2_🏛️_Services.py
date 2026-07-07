"""Government Services Explorer page for Nagrik Sahayak.

Allows citizens to browse, search, and get AI-powered summaries
of government services and schemes.
"""

import uuid

import streamlit as st
from dotenv import load_dotenv

from lib.db import get_database, get_mongo_client, get_all_services, search_services
from lib.groq_client import summarize_service
from lib.i18n import get_label, language_selector
from lib.utils import sanitize_text, check_rate_limit

load_dotenv()

st.set_page_config(
    page_title="Government Services — Nagrik Sahayak",
    page_icon="🏛️",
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
    st.error(get_label("error_generic", lang))

# --- Page Header ---
st.markdown(
    f"<h1 style='color:#0F172A;'>{get_label('services_title', lang)}</h1>",
    unsafe_allow_html=True,
)

st.markdown("---")

# --- Search & Filter ---
col_search, col_filter = st.columns([3, 1])

with col_search:
    search_query = st.text_input(
        label=get_label("search", lang),
        placeholder=get_label("search", lang),
        key="services_search",
    )

with col_filter:
    filter_options = {
        get_label("services_filter_all", lang): "all",
        get_label("services_filter_service", lang): "service",
        get_label("services_filter_scheme", lang): "scheme",
    }
    selected_filter_label = st.selectbox(
        label=get_label("report_category", lang),
        options=list(filter_options.keys()),
        key="services_category_filter",
    )
    selected_filter = filter_options[selected_filter_label]

# --- Load Services ---
services = []
if db is not None:
    clean_query = sanitize_text(search_query, max_length=200) if search_query else ""
    if clean_query or selected_filter != "all":
        services = search_services(db, clean_query, selected_filter)
    else:
        services = get_all_services(db)

if not services and db is not None:
    st.info("No services found matching your search.")
elif not services:
    st.warning("Unable to load services. Please check your database connection.")

# --- Display Services as Cards ---
for i, service in enumerate(services):
    with st.container(border=True):
        # Service header
        icon = "🏛️" if service.get("category") == "service" else "🎯"
        category_badge = (
            get_label("services_filter_service", lang)
            if service.get("category") == "service"
            else get_label("services_filter_scheme", lang)
        )

        col_title, col_badge = st.columns([4, 1])
        with col_title:
            st.markdown(
                f"### {icon} {service.get('name', 'Unknown Service')}"
            )
        with col_badge:
            badge_color = "#2563EB" if service.get("category") == "service" else "#059669"
            st.markdown(
                f"<span style='background:{badge_color}; color:white; "
                f"padding:0.25rem 0.75rem; border-radius:12px; "
                f"font-size:0.8rem;'>{category_badge}</span>",
                unsafe_allow_html=True,
            )

        st.markdown(service.get("description", ""))

        # Required documents
        docs = service.get("required_documents", [])
        if docs:
            with st.expander(get_label("services_required_docs", lang)):
                for doc in docs:
                    st.markdown(f"- {doc}")

        # Eligibility
        eligibility = service.get("eligibility", "")
        if eligibility:
            with st.expander(get_label("services_eligibility", lang)):
                st.markdown(eligibility)

        # Apply link
        link = service.get("how_to_apply_link", "")
        if link:
            st.markdown(
                f"[{get_label('services_apply_link', lang)}]({link})"
            )

        # AI Summary button
        summary_key = f"summary_{i}"
        if st.button(
            f"🤖 {get_label('learn_more', lang)}",
            key=f"btn_summary_{i}",
        ):
            allowed, wait_time = check_rate_limit(
                "services_rate_limit", cooldown_seconds=3.0
            )
            if not allowed:
                st.warning(f"Please wait {wait_time} seconds before requesting another summary.")
            else:
                with st.spinner(get_label("loading", lang)):
                    summary = summarize_service(service, language=lang)
                    st.session_state[summary_key] = summary

        # Show cached summary
        if summary_key in st.session_state:
            st.markdown(
                f"**{get_label('services_ai_summary', lang)}:**\n\n"
                f"{st.session_state[summary_key]}"
            )

    st.markdown("")  # Spacer between cards
