"""
ResumeAI Multilingual Learning Medium System Package
Provides language registry, preference management, and language-aware educational teaching engine.
"""

from services.multilingual.language_registry import (
    SUPPORTED_LANGUAGES,
    DEFAULT_LANGUAGE_CODE,
    get_supported_languages,
    get_language_info,
    is_supported_language,
    normalize_language_code,
)
from services.multilingual.translations import t, get_all_translations_for_lang
from services.multilingual.teaching_engine import MultilingualTeachingEngine

__all__ = [
    "SUPPORTED_LANGUAGES",
    "DEFAULT_LANGUAGE_CODE",
    "get_supported_languages",
    "get_language_info",
    "is_supported_language",
    "normalize_language_code",
    "t",
    "get_all_translations_for_lang",
    "MultilingualTeachingEngine",
]
