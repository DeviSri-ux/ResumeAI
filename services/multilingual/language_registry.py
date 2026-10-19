"""
Language Registry for ResumeAI Multilingual Learning Medium System.
Defines supported learning languages, native names, script direction, and helper utilities.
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
        "description": "Learn and receive AI explanations in English",
        "sample_greeting": "Hello! Let's level up your technical skills together.",
        "font_family": "'Plus Jakarta Sans', system-ui, sans-serif",
    },
    "ja": {
        "code": "ja",
        "name": "Japanese",
        "native_name": "日本語",
        "direction": "ltr",
        "script": "Japanese (Kanji/Kana)",
        "flag": "🇯🇵",
        "description": "日本語で分かりやすく技術概念や練習問題を学びます",
        "sample_greeting": "こんにちは！一緒にスキルアップしましょう。",
        "font_family": "'Plus Jakarta Sans', 'Hiragino Kaku Gothic ProN', 'Noto Sans JP', Meiryo, sans-serif",
    },
    "de": {
        "code": "de",
        "name": "German",
        "native_name": "Deutsch",
        "direction": "ltr",
        "script": "Latin",
        "flag": "🇩🇪",
        "description": "Lerne technische Konzepte und Übungen auf Deutsch",
        "sample_greeting": "Hallo! Lass uns deine technischen Fähigkeiten gemeinsam verbessern.",
        "font_family": "'Plus Jakarta Sans', system-ui, sans-serif",
    },
    "fr": {
        "code": "fr",
        "name": "French",
        "native_name": "Français",
        "direction": "ltr",
        "script": "Latin",
        "flag": "🇫🇷",
        "description": "Apprenez les concepts techniques et les exercices en français",
        "sample_greeting": "Bonjour ! Développons vos compétences techniques ensemble.",
        "font_family": "'Plus Jakarta Sans', system-ui, sans-serif",
    },
    "es": {
        "code": "es",
        "name": "Spanish",
        "native_name": "Español",
        "direction": "ltr",
        "script": "Latin",
        "flag": "🇪🇸",
        "description": "Aprende conceptos técnicos y ejercicios prácticos en español",
        "sample_greeting": "¡Hola! Desarrollemos tus habilidades técnicas juntos.",
        "font_family": "'Plus Jakarta Sans', system-ui, sans-serif",
    },
    "pt": {
        "code": "pt",
        "name": "Portuguese",
        "native_name": "Português",
        "direction": "ltr",
        "script": "Latin",
        "flag": "🇧🇷",
        "description": "Aprenda conceitos técnicos e exercícios práticos em português",
        "sample_greeting": "Olá! Vamos aprimorar suas habilidades técnicas juntos.",
        "font_family": "'Plus Jakarta Sans', system-ui, sans-serif",
    },
    "zh-CN": {
        "code": "zh-CN",
        "name": "Chinese (Simplified)",
        "native_name": "简体中文",
        "direction": "ltr",
        "script": "Simplified Hanzi",
        "flag": "🇨🇳",
        "description": "使用简体中文进行技术概念解析与实战练习",
        "sample_greeting": "你好！让我们一起提升技术实力。",
        "font_family": "'Plus Jakarta Sans', 'PingFang SC', 'Microsoft YaHei', 'Noto Sans SC', sans-serif",
    },
    "ko": {
        "code": "ko",
        "name": "Korean",
        "native_name": "한국어",
        "direction": "ltr",
        "script": "Hangul",
        "flag": "🇰🇷",
        "description": "한국어로 기술 개념 학습 및 실습을 진행합니다",
        "sample_greeting": "안녕하세요! 함께 기술 역량을 강화해 보아요.",
        "font_family": "'Plus Jakarta Sans', 'Malgun Gothic', 'Noto Sans KR', sans-serif",
    },
    "hi": {
        "code": "hi",
        "name": "Hindi",
        "native_name": "हिन्दी",
        "direction": "ltr",
        "script": "Devanagari",
        "flag": "🇮🇳",
        "description": "हिन्दी में तकनीकी अवधारणाएं, अभ्यास और मार्गदर्शन सीखें",
        "sample_greeting": "नमस्ते! आइए मिलकर अपने तकनीकी कौशल को बेहतर बनाएं।",
        "font_family": "'Plus Jakarta Sans', 'Noto Sans Devanagari', 'Mangal', sans-serif",
    },
    "ta": {
        "code": "ta",
        "name": "Tamil",
        "native_name": "தமிழ்",
        "direction": "ltr",
        "script": "Tamil",
        "flag": "🇮🇳",
        "description": "தமிழில் தொழில்நுட்ப கருத்துகள் மற்றும் பயிற்சிகளை கற்றுக்கொள்ளுங்கள்",
        "sample_greeting": "வணக்கம்! உங்கள் தொழில்நுட்ப திறன்களை ஒன்றாக மேம்படுத்துவோம்.",
        "font_family": "'Plus Jakarta Sans', 'Noto Sans Tamil', 'Latha', sans-serif",
    },
    "ml": {
        "code": "ml",
        "name": "Malayalam",
        "native_name": "മലയാളം",
        "direction": "ltr",
        "script": "Malayalam",
        "flag": "🇮🇳",
        "description": "മലയാളത്തിൽ സാങ്കേതിക ആശയങ്ങളും പരിശീലനങ്ങളും പഠിക്കുക",
        "sample_greeting": "നമസ്കാരം! നമുക്ക് ഒന്നിച്ച് നിങ്ങളുടെ സാങ്കേതിക കഴിവുകൾ മെച്ചപ്പെടുത്താം.",
        "font_family": "'Plus Jakarta Sans', 'Noto Sans Malayalam', 'Kartika', sans-serif",
    },
    "te": {
        "code": "te",
        "name": "Telugu",
        "native_name": "తెలుగు",
        "direction": "ltr",
        "script": "Telugu",
        "flag": "🇮🇳",
        "description": "తెలుగులో సాంకేతిక భావనలు మరియు సాధన నేర్చుకోండి",
        "sample_greeting": "నమస్కారం! మన సాంకేతిక నైపుణ్యాలను కలిసి మెరుగుపరుచుకుందాం.",
        "font_family": "'Plus Jakarta Sans', 'Noto Sans Telugu', 'Gautami', sans-serif",
    },
    "ar": {
        "code": "ar",
        "name": "Arabic",
        "native_name": "العربية",
        "direction": "rtl",
        "script": "Arabic",
        "flag": "🇸🇦",
        "description": "تعلم المفاهيم التقنية والتمارين باللغة العربية",
        "sample_greeting": "مرحباً! دعنا نطور مهاراتك التقنية معاً خطوة بخطوة.",
        "font_family": "'Plus Jakarta Sans', 'Noto Sans Arabic', 'Segoe UI', Tahoma, sans-serif",
    },
}

# Alias mapping for flexible lookup (e.g. "zh" -> "zh-CN", "ja_JP" -> "ja")
LANGUAGE_ALIASES: Dict[str, str] = {
    "zh": "zh-CN",
    "zh-cn": "zh-CN",
    "zh_cn": "zh-CN",
    "zh-hans": "zh-CN",
    "en-us": "en",
    "en_us": "en",
    "en-gb": "en",
    "ja_jp": "ja",
    "ja-jp": "ja",
    "de_de": "de",
    "de-de": "de",
    "fr_fr": "fr",
    "fr-fr": "fr",
    "es_es": "es",
    "es-es": "es",
    "pt_br": "pt",
    "pt-br": "pt",
    "ko_kr": "ko",
    "ko-kr": "ko",
    "hi_in": "hi",
    "hi-in": "hi",
    "ta_in": "ta",
    "ta-in": "ta",
    "ml_in": "ml",
    "ml-in": "ml",
    "te_in": "te",
    "te-in": "te",
    "ar_sa": "ar",
    "ar-sa": "ar",
}


def normalize_language_code(code: Optional[str]) -> str:
    """
    Normalizes a given language code or returns DEFAULT_LANGUAGE_CODE.
    Handles casing and common locale suffixes.
    """
    if not code or not isinstance(code, str):
        return DEFAULT_LANGUAGE_CODE

    cleaned = code.strip().lower()
    if cleaned in LANGUAGE_ALIASES:
        return LANGUAGE_ALIASES[cleaned]

    # Check exact case-insensitive matches against registry codes
    for reg_code in SUPPORTED_LANGUAGES.keys():
        if reg_code.lower() == cleaned:
            return reg_code

    # Check primary subtag (e.g., 'es-MX' -> 'es')
    if "-" in cleaned:
        primary = cleaned.split("-")[0]
        if primary in SUPPORTED_LANGUAGES:
            return primary
    if "_" in cleaned:
        primary = cleaned.split("_")[0]
        if primary in SUPPORTED_LANGUAGES:
            return primary

    return DEFAULT_LANGUAGE_CODE


def is_supported_language(code: Optional[str]) -> bool:
    """Check if the provided code is a recognized supported language."""
    if not code or not isinstance(code, str):
        return False
    cleaned = code.strip().lower()
    if cleaned in LANGUAGE_ALIASES:
        return True
    for reg_code in SUPPORTED_LANGUAGES.keys():
        if reg_code.lower() == cleaned:
            return True
    if "-" in cleaned:
        primary = cleaned.split("-")[0]
        if primary in SUPPORTED_LANGUAGES:
            return True
    if "_" in cleaned:
        primary = cleaned.split("_")[0]
        if primary in SUPPORTED_LANGUAGES:
            return True
    return False


def get_language_info(code: Optional[str]) -> Dict[str, Any]:
    """Retrieve full language metadata dict, falling back to default language."""
    norm = normalize_language_code(code)
    return dict(SUPPORTED_LANGUAGES.get(norm, SUPPORTED_LANGUAGES[DEFAULT_LANGUAGE_CODE]))


def get_supported_languages() -> List[Dict[str, Any]]:
    """Return all supported languages as a sorted list for UI display."""
    return [dict(lang) for lang in SUPPORTED_LANGUAGES.values()]
