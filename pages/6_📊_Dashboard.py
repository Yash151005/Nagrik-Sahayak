"""Analytics Dashboard page for Nagrik Sahayak.

Displays real-time statistics, charts, and insights
about complaints, services, and system usage.
"""

import uuid
from collections import Counter

import streamlit as st
from dotenv import load_dotenv

from lib.db import (
    get_all_complaints,
    get_all_feedback,
    get_all_services,
    get_database,
    get_mongo_client,
    is_using_fallback,
    seed_services,
)
from lib.i18n import get_label, language_selector

load_dotenv()

st.set_page_config(
    page_title="Analytics Dashboard — Nagrik Sahayak",
    page_icon="📊",
    layout="wide",
)

# --- Session ---
if "session_id" not in st.session_state:
    st.session_state["session_id"] = str(uuid.uuid4())

lang = language_selector()

with st.sidebar:
    st.markdown("---")
    st.markdown(f"**🇮🇳 {get_label('app_title', lang)}**")

# --- DB ---
client = get_mongo_client()
db = get_database(client)
seed_services(db)

# --- Page Header ---
st.markdown(
    "<h1 style='color:#0F172A;'>📊 Analytics Dashboard</h1>",
    unsafe_allow_html=True,
)

if is_using_fallback():
    st.info(
        "📡 Running in demo mode (in-memory storage). "
        "Data is session-scoped. Connect MongoDB for persistent analytics."
    )

st.markdown("---")

# --- Gather Data ---
complaints = get_all_complaints(db)
services = get_all_services(db)
feedback = get_all_feedback(db)

# --- KPI Cards ---
total_complaints = len(complaints)
resolved = sum(1 for c in complaints if c.get("status") == "Resolved")
in_progress = sum(1 for c in complaints if c.get("status") in ("In Review", "In Progress"))
pending = sum(1 for c in complaints if c.get("status") == "Submitted")
total_services = len(services)
total_schemes = sum(1 for s in services if s.get("category") == "scheme")

col1, col2, col3, col4, col5 = st.columns(5)

with col1:
    st.metric(
        label="📋 Total Complaints",
        value=total_complaints,
        delta=f"+{pending} pending" if pending else "All clear",
    )

with col2:
    st.metric(
        label="✅ Resolved",
        value=resolved,
        delta=f"{(resolved / total_complaints * 100):.0f}%" if total_complaints else "—",
    )

with col3:
    st.metric(
        label="🔵 In Progress",
        value=in_progress,
    )

with col4:
    st.metric(
        label="🏛️ Services Listed",
        value=total_services,
    )

with col5:
    st.metric(
        label="🎯 Schemes Available",
        value=total_schemes,
    )

st.markdown("---")

# --- Charts ---
if complaints:
    chart_col1, chart_col2 = st.columns(2)

    with chart_col1:
        st.markdown("### 📈 Complaints by Category")
        categories = [c.get("category", "Unknown") for c in complaints]
        cat_counts = Counter(categories)
        import pandas as pd

        df_cat = pd.DataFrame(
            {"Category": list(cat_counts.keys()), "Count": list(cat_counts.values())}
        )
        st.bar_chart(df_cat.set_index("Category"))

    with chart_col2:
        st.markdown("### 🎯 Complaints by Status")
        statuses = [c.get("status", "Unknown") for c in complaints]
        status_counts = Counter(statuses)
        df_status = pd.DataFrame(
            {"Status": list(status_counts.keys()), "Count": list(status_counts.values())}
        )
        st.bar_chart(df_status.set_index("Status"))

    # Severity distribution
    st.markdown("### ⚠️ Severity Distribution")
    severities = [c.get("severity", "Medium") for c in complaints]
    sev_counts = Counter(severities)

    sev_cols = st.columns(4)
    sev_icons = {"Low": "🟢", "Medium": "🟡", "High": "🟠", "Critical": "🔴"}
    for i, (sev, icon) in enumerate(sev_icons.items()):
        with sev_cols[i]:
            count = sev_counts.get(sev, 0)
            pct = (count / total_complaints * 100) if total_complaints else 0
            st.markdown(
                f"<div style='text-align:center; padding:1rem; "
                f"background:#F8FAFC; border-radius:12px;'>"
                f"<div style='font-size:2rem;'>{icon}</div>"
                f"<div style='font-size:1.5rem; font-weight:700;'>{count}</div>"
                f"<div style='color:#64748B;'>{sev} ({pct:.0f}%)</div>"
                f"</div>",
                unsafe_allow_html=True,
            )

    # Recent complaints table
    st.markdown("---")
    st.markdown("### 🕐 Recent Complaints")
    import pandas as pd

    recent = complaints[:10]
    if recent:
        table_data = []
        for c in recent:
            created = c.get("created_at", "N/A")
            if isinstance(created, str) and "T" in created:
                created = created.split("T")[0]
            table_data.append(
                {
                    "ID": c.get("complaint_id", "N/A"),
                    "Category": c.get("category", "N/A"),
                    "Location": c.get("location", "N/A"),
                    "Status": c.get("status", "N/A"),
                    "Severity": c.get("severity", "N/A"),
                    "Date": created,
                }
            )
        st.dataframe(
            pd.DataFrame(table_data),
            use_container_width=True,
            hide_index=True,
        )
else:
    st.info(
        "📊 No complaint data yet. Report some issues on the "
        "'Report Issue' page to see analytics here."
    )

# --- Service Distribution ---
if services:
    st.markdown("---")
    st.markdown("### 📦 Services vs Schemes Distribution")
    import pandas as pd

    svc_count = sum(1 for s in services if s.get("category") == "service")
    sch_count = sum(1 for s in services if s.get("category") == "scheme")
    df_dist = pd.DataFrame(
        {"Type": ["Services", "Schemes"], "Count": [svc_count, sch_count]}
    )
    st.bar_chart(df_dist.set_index("Type"))

# --- Feedback Summary ---
if feedback:
    st.markdown("---")
    st.markdown("### ⭐ User Feedback Summary")
    avg_rating = sum(f.get("rating", 0) for f in feedback) / len(feedback)
    st.markdown(
        f"<div style='text-align:center; padding:1rem;'>"
        f"<span style='font-size:3rem;'>{'⭐' * round(avg_rating)}</span>"
        f"<div style='font-size:1.2rem; color:#64748B; margin-top:0.5rem;'>"
        f"Average Rating: {avg_rating:.1f}/5 ({len(feedback)} reviews)</div>"
        f"</div>",
        unsafe_allow_html=True,
    )
