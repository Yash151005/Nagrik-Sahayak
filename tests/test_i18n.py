"""Tests for lib/i18n.py — internationalization and localization labels."""

from unittest.mock import MagicMock, patch
import pytest
import streamlit as st
from lib.i18n import (
    SUPPORTED_LANGUAGES,
    get_label,
    language_selector,
)


class TestI18n:
    """Tests for the internationalization (i18n) module."""

    def test_supported_languages(self) -> None:
        """Supported languages dictionary should be populated and correct."""
        assert "English" in SUPPORTED_LANGUAGES
        assert "Hindi" in SUPPORTED_LANGUAGES
        assert "Marathi" in SUPPORTED_LANGUAGES
        assert "Tamil" in SUPPORTED_LANGUAGES
        assert "Bengali" in SUPPORTED_LANGUAGES

    def test_get_label_existing_english(self) -> None:
        """Should retrieve correct labels in English."""
        app_title = get_label("app_title", "English")
        assert app_title == "Nagrik Sahayak"

        submit_label = get_label("submit", "English")
        assert submit_label == "Submit"

    def test_get_label_existing_hindi(self) -> None:
        """Should retrieve correct labels in Hindi."""
        app_title = get_label("app_title", "Hindi")
        assert app_title == "नागरिक सहायक"

        submit_label = get_label("submit", "Hindi")
        assert submit_label == "जमा करें"

    def test_get_label_existing_marathi(self) -> None:
        """Should retrieve correct labels in Marathi."""
        app_title = get_label("app_title", "Marathi")
        assert app_title == "नागरिक सहायक"

    def test_get_label_existing_tamil(self) -> None:
        """Should retrieve correct labels in Tamil."""
        app_title = get_label("app_title", "Tamil")
        assert app_title == "நாகரிக் சஹாயக்"

    def test_get_label_existing_bengali(self) -> None:
        """Should retrieve correct labels in Bengali."""
        app_title = get_label("app_title", "Bengali")
        assert app_title == "নাগরিক সহায়ক"

    def test_get_label_fallback_to_english(self) -> None:
        """Should fall back to English if a key is missing in the target language."""
        # Test a mock key that exists only in English or is requested from a non-existent language
        # We can pass an invalid language and expect it to fall back to English
        val = get_label("app_title", "Spanish")
        assert val == "Nagrik Sahayak"

    def test_get_label_key_not_found_anywhere(self) -> None:
        """Should return the key itself if it does not exist anywhere."""
        val = get_label("non_existent_key_12345", "English")
        assert val == "non_existent_key_12345"

        val_other = get_label("non_existent_key_12345", "Hindi")
        assert val_other == "non_existent_key_12345"

    def test_get_label_from_session_state(self) -> None:
        """Should read the language from st.session_state if language arg is None."""
        with patch.dict(st.session_state, {"language": "Hindi"}):
            app_title = get_label("app_title", None)
            assert app_title == "नागरिक सहायक"

        with patch.dict(st.session_state, {"language": "English"}):
            app_title = get_label("app_title", None)
            assert app_title == "Nagrik Sahayak"

        # If not set in session state, defaults to English
        with patch.dict(st.session_state, {}, clear=True):
            app_title = get_label("app_title", None)
            assert app_title == "Nagrik Sahayak"

    @patch("lib.i18n.st.sidebar")
    @patch("lib.i18n.st.selectbox")
    def test_language_selector_renders(self, mock_selectbox: MagicMock, mock_sidebar: MagicMock) -> None:
        """Should render the selectbox and set session state."""
        mock_selectbox.return_value = 1  # Index of Hindi in SUPPORTED_LANGUAGES keys (English, Hindi...)
        
        with patch.dict(st.session_state, {"language": "English"}):
            selected = language_selector()
            assert selected == "Hindi"
            assert st.session_state["language"] == "Hindi"
            
            # Selectbox should be called with correct arguments
            mock_selectbox.assert_called_once()
            call_kwargs = mock_selectbox.call_args[1]
            assert "label" in call_kwargs
            assert call_kwargs["index"] == 0  # Initial index of English is 0
