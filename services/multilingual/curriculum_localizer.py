"""
Curriculum Localization Layer for ResumeAI Study Center.
Multilingual support has been removed; ResumeAI operates exclusively in English.
Returns standard English curriculum content without translation.
"""

from typing import Dict, Any, Optional


def localize_topic_curriculum(topic_data: Optional[Dict[str, Any]], language_code: str = "en") -> Optional[Dict[str, Any]]:
    """
    Returns standard English curriculum data without modification.
    Retained for interface compatibility across Study Center routes.
    """
    return topic_data
