"""Report a Civic Issue page for Nagrik Sahayak.

Allows citizens to report civic problems like potholes, broken
street lights, water supply issues, and more.
"""

import uuid

import streamlit as st
from dotenv import load_dotenv

from lib.db import get_database, get_mongo_client, insert_complaint
from lib.groq_client import classify_issue
from lib.i18n import get_label, language_selector
from lib.utils import (
    check_rate_limit,
    generate_complaint_id,
    sanitize_text,
    validate_complaint_form,
)

load_dotenv()

st.set_page_config(
    page_title="Report Issue — Nagrik Sahayak",
    page_icon="📢",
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
    f"<h1 style='color:#0F172A;'>{get_label('report_title', lang)}</h1>",
    unsafe_allow_html=True,
)
st.markdown(
    "<p style='color:#64748B; margin-bottom:1.5rem;'>"
    "Help improve your community by reporting civic issues. "
    "Our AI will auto-classify and summarize your report.</p>",
    unsafe_allow_html=True,
)

st.markdown("---")

# --- Report Form ---
categories = get_label("report_categories", lang)

with st.form("report_issue_form", clear_on_submit=True):
    # Category
    category = st.selectbox(
        label=get_label("report_category", lang),
        options=categories,
        index=0,
        key="issue_category",
    )

    # Location
    location = st.text_input(
        label=get_label("report_location", lang),
        placeholder="e.g., MG Road, Sector 15, Near City Mall",
        max_chars=200,
        key="issue_location",
    )

    # Description
    description = st.text_area(
        label=get_label("report_description", lang),
        placeholder="Describe the issue in detail. What is the problem? "
        "How long has it been there? Is it a safety hazard?",
        max_chars=2000,
        height=150,
        key="issue_description",
    )

    # Photo upload (metadata only)
    uploaded_file = st.file_uploader(
        label=get_label("report_photo", lang),
        type=["jpg", "jpeg", "png"],
        key="issue_photo",
    )

    submitted = st.form_submit_button(
        get_label("report_submit", lang),
        use_container_width=True,
        type="primary",
    )

if submitted:
    # Sanitize inputs
    clean_location = sanitize_text(location, max_length=200)
    clean_description = sanitize_text(description, max_length=2000)

    # Validate
    is_valid, error_msg = validate_complaint_form(
        category, clean_location, clean_description
    )

    if not is_valid:
        st.error(f"⚠️ {error_msg}")
    elif db is None:
        st.error("⚠️ Database connection unavailable. Please try again later.")
    else:
        # Rate limit
        allowed, wait_time = check_rate_limit(
            "report_rate_limit", cooldown_seconds=5.0
        )
        if not allowed:
            st.warning(
                f"Please wait {wait_time} seconds before submitting another report."
            )
        else:
            with st.spinner(get_label("loading", lang)):
                # AI classification
                ai_result = classify_issue(clean_description)

                # Photo metadata
                photo_metadata = None
                if uploaded_file is not None:
                    photo_metadata = {
                        "filename": uploaded_file.name,
                        "size_bytes": uploaded_file.size,
                        "type": uploaded_file.type,
                    }

                # Generate complaint ID
                complaint_id = generate_complaint_id()

                # Build complaint record
                complaint = {
                    "complaint_id": complaint_id,
                    "session_id": st.session_state["session_id"],
                    "category": category,
                    "location": clean_location,
                    "description": clean_description,
                    "status": "Submitted",
                    "severity": ai_result.get("severity", "Medium"),
                    "ai_category": ai_result.get("category", category),
                    "ai_summary": ai_result.get("summary", clean_description[:100]),
                    "photo_metadata": photo_metadata,
                }

                # Insert into DB
                success = insert_complaint(db, complaint)

                if success:
                    # Track complaint IDs in session
                    if "complaint_ids" not in st.session_state:
                        st.session_state["complaint_ids"] = []
                    st.session_state["complaint_ids"].append(complaint_id)

                    # Success message
                    st.success(get_label("report_success", lang))

                    with st.container(border=True):
                        st.markdown(
                            f"### {get_label('report_complaint_id', lang)}: "
                            f"`{complaint_id}`"
                        )
                        st.info(get_label("report_save_id", lang))

                        col_info1, col_info2 = st.columns(2)
                        with col_info1:
                            st.markdown(
                                f"**{get_label('track_category', lang)}:** {category}"
                            )
                            st.markdown(
                                f"**{get_label('track_location', lang)}:** {clean_location}"
                            )
                        with col_info2:
                            severity = ai_result.get("severity", "Medium")
                            severity_colors = {
                                "Low": "🟢",
                                "Medium": "🟡",
                                "High": "🟠",
                                "Critical": "🔴",
                            }
                            st.markdown(
                                f"**Severity:** "
                                f"{severity_colors.get(severity, '⚪')} {severity}"
                            )
                            st.markdown(
                                f"**{get_label('track_ai_summary', lang)}:** "
                                f"{ai_result.get('summary', 'N/A')}"
                            )
                else:
                    st.error(get_label("error_generic", lang))
