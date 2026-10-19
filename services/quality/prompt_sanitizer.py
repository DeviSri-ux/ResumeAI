import re
import logging
from typing import Optional, List, Tuple

logger = logging.getLogger(__name__)

# Boundary delimiters used in ResumeAI prompts
QUARANTINE_TAGS = [
    ("</UNTRUSTED_RESUME_DATA>", "&lt;/UNTRUSTED_RESUME_DATA&gt;"),
    ("<UNTRUSTED_RESUME_DATA>", "&lt;UNTRUSTED_RESUME_DATA&gt;"),
    ("</UNTRUSTED_JOB_DESCRIPTION>", "&lt;/UNTRUSTED_JOB_DESCRIPTION&gt;"),
    ("<UNTRUSTED_JOB_DESCRIPTION>", "&lt;UNTRUSTED_JOB_DESCRIPTION&gt;"),
]


class PromptSanitizer:
    """
    Phase 6 Prompt Delimiter & Boundary Sanitizer.
    Protects XML quarantine boundaries from tag collision, escape attacks,
    and prompt-injection boundary breakout attempts.
    """

    @staticmethod
    def sanitize_untrusted_text(text: str) -> str:
        """
        Escape explicit quarantine boundary tags appearing literally in user-controlled text
        (resume content, job description) to prevent closing boundary breakout.
        """
        if not text or not isinstance(text, str):
            return ""

        sanitized = text
        for tag, replacement in QUARANTINE_TAGS:
            if tag in sanitized:
                logger.warning(f"[PromptSanitizer] Neutralized boundary collision tag '{tag}' in user input.")
                sanitized = sanitized.replace(tag, replacement)

        # Also sanitize variations with mixed casing or intra-tag whitespace
        pattern_resume_close = r'<\s*/\s*UNTRUSTED_RESUME_DATA\s*>'
        pattern_resume_open = r'<\s*UNTRUSTED_RESUME_DATA\s*>'
        pattern_jd_close = r'<\s*/\s*UNTRUSTED_JOB_DESCRIPTION\s*>'
        pattern_jd_open = r'<\s*UNTRUSTED_JOB_DESCRIPTION\s*>'

        sanitized = re.sub(pattern_resume_close, '&lt;/UNTRUSTED_RESUME_DATA&gt;', sanitized, flags=re.IGNORECASE)
        sanitized = re.sub(pattern_resume_open, '&lt;UNTRUSTED_RESUME_DATA&gt;', sanitized, flags=re.IGNORECASE)
        sanitized = re.sub(pattern_jd_close, '&lt;/UNTRUSTED_JOB_DESCRIPTION&gt;', sanitized, flags=re.IGNORECASE)
        sanitized = re.sub(pattern_jd_open, '&lt;UNTRUSTED_JOB_DESCRIPTION&gt;', sanitized, flags=re.IGNORECASE)

        return sanitized

    @classmethod
    def sanitize_resume_data(cls, text: str) -> str:
        """Alias for sanitizing candidate resume text."""
        return cls.sanitize_untrusted_text(text)

    @classmethod
    def sanitize_job_description(cls, text: str) -> str:
        """Alias for sanitizing target job description or role string."""
        return cls.sanitize_untrusted_text(text)
