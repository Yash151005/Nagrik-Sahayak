"""Utility functions for Nagrik Sahayak.

Provides input sanitization, form validation, rate limiting,
and complaint ID generation.
"""

import re
import time
import uuid
from typing import Optional

import streamlit as st


def sanitize_text(text: str, max_length: int = 2000) -> str:
    """Sanitize user-provided text input.

    Strips HTML tags, control characters, excessive whitespace,
    and truncates to ``max_length``.

    Args:
        text: The raw user input string.
        max_length: Maximum allowed character length (default 2000).

    Returns:
        A cleaned, safe string.
    """
    if not isinstance(text, str):
        return ""
    # Strip HTML tags
    cleaned = re.sub(r"<[^>]+>", "", text)
    # Remove control characters (keep newlines and tabs)
    cleaned = re.sub(r"[\x00-\x08\x0b\x0c\x0e-\x1f\x7f]", "", cleaned)
    # Collapse excessive whitespace
    cleaned = re.sub(r"[ \t]+", " ", cleaned)
    # Collapse excessive newlines (max 2 consecutive)
    cleaned = re.sub(r"\n{3,}", "\n\n", cleaned)
    # Strip leading/trailing whitespace
    cleaned = cleaned.strip()
    # Truncate
    if len(cleaned) > max_length:
        cleaned = cleaned[:max_length]
    return cleaned


def validate_complaint_form(
    category: str,
    location: str,
    description: str,
) -> tuple[bool, Optional[str]]:
    """Validate the complaint/issue report form inputs.

    Args:
        category: The selected issue category.
        location: The location/area text.
        description: The issue description text.

    Returns:
        A tuple of (is_valid, error_message). error_message is None when valid.
    """
    if not category or category.strip() == "":
        return False, "Please select an issue category."
    if not location or len(location.strip()) < 3:
        return False, "Please enter a valid location (at least 3 characters)."
    if len(location.strip()) > 200:
        return False, "Location is too long (maximum 200 characters)."
    if not description or len(description.strip()) < 10:
        return False, "Please provide a description (at least 10 characters)."
    if len(description.strip()) > 2000:
        return False, "Description is too long (maximum 2000 characters)."
    return True, None


def validate_scheme_form(
    age: int,
    occupation: str,
    income_bracket: str,
    state: str,
) -> tuple[bool, Optional[str]]:
    """Validate the scheme recommendation intake form.

    Args:
        age: The user's age.
        occupation: The selected occupation.
        income_bracket: The selected income bracket.
        state: The selected state.

    Returns:
        A tuple of (is_valid, error_message). error_message is None when valid.
    """
    if not isinstance(age, int) or age < 1 or age > 120:
        return False, "Please enter a valid age (1–120)."
    if not occupation or occupation.strip() == "":
        return False, "Please select an occupation."
    if not income_bracket or income_bracket.strip() == "":
        return False, "Please select an income bracket."
    if not state or state.strip() == "":
        return False, "Please select your state."
    return True, None


def check_rate_limit(
    key: str = "last_api_call",
    cooldown_seconds: float = 2.0,
) -> tuple[bool, float]:
    """Check whether the user is within the rate limit.

    Uses ``st.session_state`` to store the timestamp of the last API call.

    Args:
        key: The session state key to track (allows different limits
             for different actions).
        cooldown_seconds: Minimum seconds between allowed calls.

    Returns:
        A tuple of (allowed, wait_seconds). If allowed is False,
        wait_seconds indicates how long the user must wait.
    """
    now = time.time()
    last_call = st.session_state.get(key, 0.0)
    elapsed = now - last_call
    if elapsed < cooldown_seconds:
        return False, round(cooldown_seconds - elapsed, 1)
    st.session_state[key] = now
    return True, 0.0


def generate_complaint_id() -> str:
    """Generate a unique complaint ID in the format ``NS-XXXXXXXX``.

    Returns:
        A string like ``NS-A1B2C3D4``.
    """
    short_uuid = uuid.uuid4().hex[:8].upper()
    return f"NS-{short_uuid}"


def get_status_display(status: str) -> str:
    """Return a human-friendly status string with icon.

    Args:
        status: Raw status value (e.g. 'Submitted', 'In Review').

    Returns:
        A display string with an emoji indicator.
    """
    status_map = {
        "Submitted": "📥 Submitted",
        "In Review": "🟡 In Review",
        "In Progress": "🔵 In Progress",
        "Resolved": "✅ Resolved",
    }
    return status_map.get(status, status)


def next_status(current_status: str) -> Optional[str]:
    """Return the next status in the complaint lifecycle.

    Used for simulating complaint progress in the demo.

    Args:
        current_status: The current complaint status.

    Returns:
        The next status string, or None if already at the final status.
    """
    progression = ["Submitted", "In Review", "In Progress", "Resolved"]
    try:
        idx = progression.index(current_status)
        if idx < len(progression) - 1:
            return progression[idx + 1]
        return None
    except ValueError:
        return None
