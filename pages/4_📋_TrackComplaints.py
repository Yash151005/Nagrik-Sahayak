"""Track Complaints page for Nagrik Sahayak.

Allows citizens to look up complaint status by ID, view their
session complaints, and simulate status progression for demo purposes.
"""

import uuid

import streamlit as st
from dotenv import load_dotenv

from lib.db import (
    get_database,
    get_mongo_client,
    get_complaint_by_id,
    get_complaints_by_session,
    update_complaint_status,
)
from lib.i18n import get_label, language_selector
from lib.utils import sanitize_text, next_status

load_dotenv()

st.set_page_config(
    page_title="Track Complaints — Nagrik Sahayak",
    page_icon="📋",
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
    f"<h1 style='color:#0F172A;'>{get_label('track_title', lang)}</h1>",
    unsafe_allow_html=True,
)

st.markdown("---")

# --- Search by Complaint ID ---
st.markdown(f"### 🔍 {get_label('track_search_label', lang)}")

col_search, col_btn = st.columns([3, 1])

with col_search:
    search_id = st.text_input(
        label=get_label("track_search_label", lang),
        placeholder="NS-XXXXXXXX",
        max_chars=20,
        key="track_search_input",
        label_visibility="collapsed",
    )

with col_btn:
    search_clicked = st.button(
        get_label("track_search_button", lang),
        key="track_search_btn",
        use_container_width=True,
        type="primary",
    )


def _render_complaint_card(complaint: dict, lang: str, db, show_simulate: bool = True) -> None:
    """Render a single complaint as a styled card with status timeline.

    Args:
        complaint: The complaint dictionary from the database.
        lang: Current language key.
        db: The database instance (for status updates).
        show_simulate: Whether to show the simulate progress button.
    """
    cid = complaint.get("complaint_id", "N/A")
    status = complaint.get("status", "Unknown")

    with st.container(border=True):
        # Header
        col_id, col_status = st.columns([2, 1])
        with col_id:
            st.markdown(f"### 📋 {cid}")
        with col_status:
            status_labels = {
                "Submitted": get_label("track_status_submitted", lang),
                "In Review": get_label("track_status_in_review", lang),
                "In Progress": get_label("track_status_in_progress", lang),
                "Resolved": get_label("track_status_resolved", lang),
            }
            display_status = status_labels.get(status, status)
            st.markdown(
                f"<div style='text-align:right; font-size:1.1rem; "
                f"font-weight:600; padding-top:0.5rem;'>{display_status}</div>",
                unsafe_allow_html=True,
            )

        # Status Timeline
        statuses = ["Submitted", "In Review", "In Progress", "Resolved"]
        try:
            current_idx = statuses.index(status)
        except ValueError:
            current_idx = 0

        timeline_cols = st.columns(4)
        for idx, (col, s_name) in enumerate(zip(timeline_cols, statuses)):
            with col:
                if idx <= current_idx:
                    color = "#22C55E"
                    icon = "✅" if idx < current_idx else "🔵"
                else:
                    color = "#CBD5E1"
                    icon = "⚪"

                s_label = status_labels.get(s_name, s_name)
                st.markdown(
                    f"<div style='text-align:center;'>"
                    f"<div style='font-size:1.5rem;'>{icon}</div>"
                    f"<div style='font-size:0.75rem; color:{color}; "
                    f"font-weight:600; margin-top:0.25rem;'>{s_label}</div>"
                    f"</div>",
                    unsafe_allow_html=True,
                )

        # Progress bar
        progress = (current_idx + 1) / len(statuses)
        st.progress(progress)

        # Details
        st.markdown("---")
        col_d1, col_d2 = st.columns(2)
        with col_d1:
            st.markdown(
                f"**{get_label('track_category', lang)}:** "
                f"{complaint.get('category', 'N/A')}"
            )
            st.markdown(
                f"**{get_label('track_location', lang)}:** "
                f"{complaint.get('location', 'N/A')}"
            )
        with col_d2:
            created = complaint.get("created_at", "N/A")
            if isinstance(created, str) and "T" in created:
                created = created.split("T")[0]
            st.markdown(
                f"**{get_label('track_created', lang)}:** {created}"
            )
            if complaint.get("severity"):
                severity_icons = {
                    "Low": "🟢",
                    "Medium": "🟡",
                    "High": "🟠",
                    "Critical": "🔴",
                }
                sev = complaint["severity"]
                st.markdown(
                    f"**Severity:** {severity_icons.get(sev, '⚪')} {sev}"
                )

        # AI Summary
        ai_summary = complaint.get("ai_summary")
        if ai_summary:
            st.markdown(
                f"**{get_label('track_ai_summary', lang)}:** {ai_summary}"
            )

        # Simulate progress button
        if show_simulate and status != "Resolved" and db is not None:
            new_status = next_status(status)
            if new_status and st.button(
                f"⏩ {get_label('track_simulate', lang)}",
                key=f"simulate_{cid}",
            ):
                success = update_complaint_status(db, cid, new_status)
                if success:
                    st.success(
                        f"Status updated to: {status_labels.get(new_status, new_status)}"
                    )
                    st.rerun()
                else:
                    st.error(get_label("error_generic", lang))


# --- Search Result ---
if search_clicked and search_id:
    clean_id = sanitize_text(search_id, max_length=20).strip()
    if db is not None:
        complaint = get_complaint_by_id(db, clean_id)
        if complaint:
            _render_complaint_card(complaint, lang, db)
        else:
            st.warning(
                f"🔍 No complaint found with ID: `{clean_id}`. "
                f"Please check the ID and try again."
            )
    else:
        st.error("⚠️ Database connection unavailable.")

# --- Session Complaints ---
st.markdown("---")
st.markdown(f"### 📂 {get_label('track_session_title', lang)}")

if db is not None:
    session_complaints = get_complaints_by_session(
        db, st.session_state["session_id"]
    )
    if session_complaints:
        for complaint in session_complaints:
            _render_complaint_card(complaint, lang, db)
    else:
        st.info(get_label("track_no_complaints", lang))
else:
    st.warning("⚠️ Database connection unavailable.")
