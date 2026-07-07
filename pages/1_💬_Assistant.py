"""AI Chat Assistant page for Nagrik Sahayak.

Provides a conversational interface for citizens to ask questions
about government services, schemes, and civic processes.
"""

import uuid

import streamlit as st
from dotenv import load_dotenv

from lib.db import get_database, get_mongo_client, save_chat_message, get_chat_history
from lib.groq_client import chat_with_assistant
from lib.i18n import get_label, language_selector
from lib.utils import check_rate_limit, sanitize_text

load_dotenv()

st.set_page_config(
    page_title="AI Assistant — Nagrik Sahayak",
    page_icon="💬",
    layout="wide",
)

# --- Session Initialization ---
if "session_id" not in st.session_state:
    st.session_state["session_id"] = str(uuid.uuid4())

if "chat_messages" not in st.session_state:
    st.session_state["chat_messages"] = []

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

# --- Load chat history from DB on first load ---
if not st.session_state["chat_messages"] and db is not None:
    try:
        history = get_chat_history(db, st.session_state["session_id"])
        if history:
            st.session_state["chat_messages"] = history
    except Exception:
        pass

# --- Page Header ---
st.markdown(
    f"<h1 style='color:#0F172A;'>{get_label('assistant_title', lang)}</h1>",
    unsafe_allow_html=True,
)
st.markdown(
    f"<p style='color:#64748B; margin-bottom:1.5rem;'>"
    f"{get_label('home_description', lang)}</p>",
    unsafe_allow_html=True,
)

st.markdown("---")

# --- Display Chat History ---
for msg in st.session_state["chat_messages"]:
    role = msg["role"]
    with st.chat_message(role):
        st.markdown(msg["content"])

# --- Chat Input ---
user_input = st.chat_input(
    placeholder=get_label("assistant_placeholder", lang),
)

if user_input:
    # Sanitize input
    clean_input = sanitize_text(user_input, max_length=1000)

    if not clean_input:
        st.warning("Please enter a valid question.")
    else:
        # Rate limit check
        allowed, wait_time = check_rate_limit("chat_rate_limit", cooldown_seconds=2.0)
        if not allowed:
            st.warning(f"Please wait {wait_time} seconds before sending another message.")
        else:
            # Add user message
            st.session_state["chat_messages"].append(
                {"role": "user", "content": clean_input}
            )
            with st.chat_message("user"):
                st.markdown(clean_input)

            # Save to DB
            if db is not None:
                save_chat_message(db, st.session_state["session_id"], "user", clean_input)

            # Get AI response
            with st.chat_message("assistant"):
                with st.spinner(get_label("assistant_thinking", lang)):
                    try:
                        response = chat_with_assistant(
                            st.session_state["chat_messages"],
                            language=lang,
                        )
                        st.markdown(response)

                        # Add assistant response to history
                        st.session_state["chat_messages"].append(
                            {"role": "assistant", "content": response}
                        )

                        # Save to DB
                        if db is not None:
                            save_chat_message(
                                db,
                                st.session_state["session_id"],
                                "assistant",
                                response,
                            )
                    except ValueError as e:
                        st.error(str(e))
                    except Exception:
                        st.error(get_label("error_generic", lang))
