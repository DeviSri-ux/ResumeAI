"""
ResumeAI - Production Logging and Secret Redaction Utility
==========================================================
Provides secure, structured logging with automatic redaction of sensitive credentials,
API keys, Bearer tokens, and unneeded personal identifiers.
"""

import os
import re
import logging
from typing import Optional

# Regex pattern matching common API key / secret patterns
SECRET_PATTERNS = [
    # Explicit key-value pairs (e.g. api_key=..., "key": "...")
    re.compile(r'(?i)(api[_-]?key|secret[_-]?key|authorization|bearer|token|password|auth_token)\s*[:=]\s*["\']?([A-Za-z0-9_\-\.]{8,})["\']?'),
    # Standard Google AI API key pattern: AIzaSy...
    re.compile(r'AIzaSy[A-Za-z0-9_\-]{20,45}'),
    # Standard OpenAI API key pattern: sk-proj-... or sk-...
    re.compile(r'sk-[A-Za-z0-9_\-]{20,}'),
    # Standard Hugging Face token pattern: hf_...
    re.compile(r'hf_[A-Za-z0-9]{20,}'),
]


def scrub_secrets(text: str, custom_secret: Optional[str] = None) -> str:
    """
    Scrub sensitive API keys, tokens, and credentials from log messages or error strings.
    """
    if not text or not isinstance(text, str):
        return "" if text is None else str(text)

    scrubbed = text

    # Redact explicit custom secret if provided
    if custom_secret and len(custom_secret.strip()) >= 6:
        scrubbed = scrubbed.replace(custom_secret.strip(), "[REDACTED_SECRET]")

    # Redact Google API key pattern
    for pattern in SECRET_PATTERNS:
        if pattern.groups == 2:
            scrubbed = pattern.sub(r'\1=[REDACTED_SECRET]', scrubbed)
        else:
            scrubbed = pattern.sub('[REDACTED_SECRET]', scrubbed)

    return scrubbed


class RedactingFormatter(logging.Formatter):
    """Logging formatter that automatically scrubs sensitive credentials from output."""

    def __init__(self, fmt=None, datefmt=None, style='%'):
        super().__init__(fmt=fmt, datefmt=datefmt, style=style)

    def format(self, record: logging.LogRecord) -> str:
        original = super().format(record)
        return scrub_secrets(original)


def setup_application_logging(level=logging.INFO):
    """
    Initialize secure root/application logging with standardized format
    and secret redaction filter.
    """
    root_logger = logging.getLogger()
    if root_logger.handlers:
        for handler in root_logger.handlers:
            handler.setFormatter(RedactingFormatter(
                fmt="%(asctime)s [%(levelname)s] [%(name)s] %(message)s",
                datefmt="%Y-%m-%d %H:%M:%S"
            ))
    else:
        handler = logging.StreamHandler()
        handler.setFormatter(RedactingFormatter(
            fmt="%(asctime)s [%(levelname)s] [%(name)s] %(message)s",
            datefmt="%Y-%m-%d %H:%M:%S"
        ))
        root_logger.addHandler(handler)
        root_logger.setLevel(level)


# Structured Event Logging Helpers (Workstream 10)
logger = logging.getLogger("resumeai.events")


def log_upload_event(submission_id: str, original_filename: str, file_size: int, file_type: str):
    """Log structured file upload intake event without exposing resume content."""
    # Sanitize original filename to base name to avoid path leakage
    safe_name = os.path.basename(original_filename) if original_filename else "unknown"
    logger.info(
        f"[Event:UploadReceived] ID={submission_id} File='{safe_name}' "
        f"Type={file_type.upper()} Size={file_size}B"
    )


def log_parsing_event(submission_id: str, success: bool, page_count: int = 0, word_count: int = 0, error: Optional[str] = None):
    """Log structured document parsing event."""
    if success:
        logger.info(
            f"[Event:ParsingCompleted] ID={submission_id} Success=True "
            f"Pages={page_count} Words={word_count}"
        )
    else:
        clean_err = scrub_secrets(error or "Unknown extraction failure")
        logger.warning(
            f"[Event:ParsingFailed] ID={submission_id} Success=False Error='{clean_err}'"
        )


def log_orchestration_event(target_role: str, status: str, successful_count: int, failed_count: int):
    """Log structured multi-agent orchestration execution."""
    logger.info(
        f"[Event:AnalysisOrchestration] Role='{target_role}' Status={status} "
        f"AgentsSuccessful={successful_count} AgentsFailed={failed_count}"
    )


def log_jd_matching_event(target_role: str, total_reqs: int, explicit_count: int, potential_count: int, gap_count: int):
    """Log structured JD matching execution."""
    logger.info(
        f"[Event:JDMatchingCompleted] Role='{target_role}' TotalReqs={total_reqs} "
        f"Explicit={explicit_count} Potential={potential_count} HighPriorityGaps={gap_count}"
    )
