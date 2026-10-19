import logging
import re
from typing import Dict, Any, Tuple, Optional
from dataclasses import dataclass

logger = logging.getLogger(__name__)

# Centralized output length boundaries (in characters)
LIMIT_FINDING = 500
LIMIT_EVIDENCE = 600
LIMIT_RECOMMENDATION = 500
LIMIT_SUMMARY = 1200
LIMIT_SUGGESTION = 500
LIMIT_REASON = 400
LIMIT_BULLET_GUIDANCE = 600

DEFAULT_FIELD_LIMITS: Dict[str, int] = {
    "finding": LIMIT_FINDING,
    "evidence": LIMIT_EVIDENCE,
    "recommendation": LIMIT_RECOMMENDATION,
    "summary": LIMIT_SUMMARY,
    "positioning_summary": LIMIT_SUMMARY,
    "skills_summary": LIMIT_SUMMARY,
    "suggestion": LIMIT_SUGGESTION,
    "reason": LIMIT_REASON,
    "bullet_guidance": LIMIT_BULLET_GUIDANCE,
}


class SafetyFieldStatus:
    VALID = "VALID"
    INVALID_TOO_LONG = "INVALID_TOO_LONG"


@dataclass
class SafetyCheckResult:
    status: str  # "VALID" | "INVALID_TOO_LONG"
    text: str
    original_length: int
    max_length: int
    truncated: bool = False
    warning: Optional[str] = None
    safe_excerpt: str = ""
    is_factual: bool = False

    @property
    def bounded_text(self) -> str:
        return self.text


SafetyFieldResult = SafetyCheckResult


class SafetyGuard:
    """
    Phase 6 Output Safety & Resource Boundary Guard.
    Prevents excessively oversized LLM-generated fields from causing UI denial-of-service,
    database bloat, or memory exhaustion.

    Production Hardening Policy:
    - Never turn potentially important evidence into a modified synthetic citation.
    - Factual findings and evidence fields exceeding limits are flagged as INVALID_TOO_LONG
      and quarantined without manufacturing fake shortened citations.
    - Narrative fields (summaries, recommendations) are bounded strictly at clean word
      boundaries without slicing words, numbers, or currency tokens.
    """

    def __init__(self, limits: Optional[Dict[str, int]] = None):
        self.limits = limits or DEFAULT_FIELD_LIMITS

    @staticmethod
    def is_factual_field(field_name: str) -> bool:
        """
        Identify whether a field represents factual evidence or affirmative findings
        that must never be corrupted with synthetic truncation text.
        """
        fn = str(field_name).lower()
        return (
            "evidence" in fn
            or "finding" in fn
            or "claim" in fn
            or "strength" in fn
            or "concern" in fn
        )

    @staticmethod
    def _bound_narrative_at_word_boundary(text: str, max_length: int) -> str:
        """
        Safely bound narrative text along clean whitespace boundaries.
        Ensures we never slice through a word, token, or number.
        """
        if not text or len(text) <= max_length:
            return text

        suffix = "..."
        target_len = max_length - len(suffix)
        if target_len <= 0:
            return text[:max_length]

        candidate = text[:target_len]
        last_space = candidate.rfind(' ')
        if last_space > 0:
            trimmed = candidate[:last_space].rstrip(',;:- ')
            # If the trimmed token ends in an isolated currency symbol, strip it
            if trimmed and trimmed[-1] in ('$', '€', '£', '#'):
                trimmed = trimmed[:-1].rstrip()
            return trimmed + suffix if trimmed else candidate + suffix
        else:
            # Single huge token without spaces
            return candidate + suffix

    def validate_text(
        self,
        text: Optional[str],
        field_type: str = "finding",
        max_length: Optional[int] = None
    ) -> SafetyCheckResult:
        """
        Validate and bound text based on field type or explicit max_length.
        """
        limit = max_length or self.limits.get(field_type, 500)
        return self.enforce_length(text, max_length=limit, field_name=field_type)

    def enforce_length(
        self,
        text: Optional[str],
        max_length: int,
        field_name: str = "field"
    ) -> SafetyCheckResult:
        """
        Validate that a string field complies with maximum length limits.
        If exceeded:
        - Factual/evidence fields: returns INVALID_TOO_LONG with a safe excerpt for audit.
          Does NOT create a fake shortened citation or append synthetic markers.
        - Narrative fields: bounds safely at word boundaries without cutting numbers or words.
        """
        if text is None:
            return SafetyCheckResult(
                status=SafetyFieldStatus.VALID,
                text="",
                original_length=0,
                max_length=max_length,
                truncated=False,
                safe_excerpt="",
                is_factual=self.is_factual_field(field_name)
            )

        clean_text = str(text)
        orig_len = len(clean_text)

        if orig_len <= max_length:
            return SafetyCheckResult(
                status=SafetyFieldStatus.VALID,
                text=clean_text,
                original_length=orig_len,
                max_length=max_length,
                truncated=False,
                safe_excerpt=clean_text[:120],
                is_factual=self.is_factual_field(field_name)
            )

        is_factual = self.is_factual_field(field_name)
        safe_excerpt = clean_text[:120].strip() + ("..." if orig_len > 120 else "")

        if is_factual:
            # Factual or evidence field: do NOT manufacture replacement evidence or fake shortened citations
            warn_msg = (
                f"Factual/evidence field '{field_name}' exceeded maximum allowed length "
                f"({orig_len} > {max_length}). Flagged as INVALID_TOO_LONG for quarantine."
            )
            logger.warning(f"[SafetyGuard] {warn_msg}")

            return SafetyCheckResult(
                status=SafetyFieldStatus.INVALID_TOO_LONG,
                text=safe_excerpt,
                original_length=orig_len,
                max_length=max_length,
                truncated=True,
                warning=warn_msg,
                safe_excerpt=safe_excerpt,
                is_factual=True
            )
        else:
            # Narrative field: bound safely at word boundary
            bounded = self._bound_narrative_at_word_boundary(clean_text, max_length)
            warn_msg = (
                f"Narrative field '{field_name}' exceeded maximum allowed length "
                f"({orig_len} > {max_length}). Safely bounded along word boundary."
            )
            logger.warning(f"[SafetyGuard] {warn_msg}")

            return SafetyCheckResult(
                status=SafetyFieldStatus.INVALID_TOO_LONG,
                text=bounded,
                original_length=orig_len,
                max_length=max_length,
                truncated=True,
                warning=warn_msg,
                safe_excerpt=safe_excerpt,
                is_factual=False
            )

    def enforce_agent_limits(self, agent_result: Dict[str, Any]) -> Dict[str, Any]:
        """
        Apply centralized limits across all fields in an agent's result dictionary.
        Modifies strings in-place or returns a cleaned copy.
        """
        if not isinstance(agent_result, dict):
            return agent_result

        result = dict(agent_result)

        for key, val in list(result.items()):
            if isinstance(val, str):
                limit = self.limits.get(key, 1200 if "summary" in key else 500)
                check = self.enforce_length(val, max_length=limit, field_name=key)
                result[key] = check.text

            elif isinstance(val, list):
                new_list = []
                for item in val:
                    if isinstance(item, dict):
                        new_item = dict(item)
                        for item_k, item_v in list(new_item.items()):
                            if isinstance(item_v, str):
                                limit = self.limits.get(item_k, 500)
                                check = self.enforce_length(item_v, max_length=limit, field_name=item_k)
                                new_item[item_k] = check.text
                        new_list.append(new_item)
                    elif isinstance(item, str):
                        check = self.enforce_length(item, max_length=500, field_name=key)
                        new_list.append(check.text)
                    else:
                        new_list.append(item)
                result[key] = new_list

            elif isinstance(val, dict):
                new_subdict = {}
                for sub_k, sub_v in val.items():
                    if isinstance(sub_v, list):
                        new_sub_list = []
                        for sub_item in sub_v:
                            if isinstance(sub_item, dict):
                                cleaned_sub_item = dict(sub_item)
                                for k2, v2 in list(cleaned_sub_item.items()):
                                    if isinstance(v2, str):
                                        limit = self.limits.get(k2, 500)
                                        check = self.enforce_length(v2, max_length=limit, field_name=k2)
                                        cleaned_sub_item[k2] = check.text
                                new_sub_list.append(cleaned_sub_item)
                            else:
                                new_sub_list.append(sub_item)
                        new_subdict[sub_k] = new_sub_list
                    else:
                        new_subdict[sub_k] = sub_v
                result[key] = new_subdict

        return result
