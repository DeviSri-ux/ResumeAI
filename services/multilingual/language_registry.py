"""
Language Registry for ResumeAI.
ResumeAI operates exclusively in English.
Provides standardized locale metadata and normalizers.
"""

from typing import Dict, Any, List, Optional

DEFAULT_LANGUAGE_CODE = "en"

SUPPORTED_LANGUAGES: Dict[str, Dict[str, Any]] = {
    "en": {
        "code": "en",
        "name": "English",
        "native_name": "English",
        "direction": "ltr",
        "script": "Latin",
        "flag": "🇬🇧",
        "description": "ResumeAI operates exclusively in English",
        "sample_greeting": "Hello! Let's level up your technical skills together.",
        "font_family": "'Plus Jakarta Sans', system-ui, sans-serif",
    }
}

LANGUAGE_ALIASES: Dict[str, str] = {
    "en-us": "en",
    "en_us": "en",
    "en-gb": "en",
    "en_gb": "en",
}


def normalize_language_code(code: Optional[str]) -> str:
    """Always normalizes to DEFAULT_LANGUAGE_CODE ('en')."""
    return DEFAULT_LANGUAGE_CODE


def is_supported_language(code: Optional[str]) -> bool:
    """Returns True if the language is English, False otherwise."""
    if not code or not isinstance(code, str):
        return False
    cleaned = code.strip().lower()
    return cleaned in ("en", "en-us", "en_us", "en-gb", "en_gb")


def get_language_info(code: Optional[str] = None) -> Dict[str, Any]:
    """Retrieve full language metadata dict for English."""
    return dict(SUPPORTED_LANGUAGES[DEFAULT_LANGUAGE_CODE])


def get_supported_languages() -> List[Dict[str, Any]]:
    """Return supported languages list (English only)."""
    return [dict(lang) for lang in SUPPORTED_LANGUAGES.values()]
