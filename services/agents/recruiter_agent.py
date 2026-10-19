import logging
from typing import Dict, Any, Tuple, Optional
from .base_agent import BaseAgent

logger = logging.getLogger(__name__)


class RecruiterAgent(BaseAgent):
    """
    Specialized Recruiter Agent analyzing candidate positioning,
    seniority signals, measurable achievements, and recruiter-visible strengths/concerns.
    """

    def __init__(self):
        super().__init__(name="recruiter", prompt_filename="recruiter.txt")

    def validate_output(self, raw_data: Dict[str, Any]) -> Tuple[bool, Optional[Dict[str, Any]], Optional[str]]:
        """Validate Recruiter Agent schema: strengths, concerns, recommendations."""
        if not isinstance(raw_data, dict):
            return False, None, "Expected JSON object."

        # Optional agent identifier
        raw_data["agent"] = "recruiter"

        # Validate positioning summary
        summary = raw_data.get("positioning_summary", "")
        if not isinstance(summary, str):
            raw_data["positioning_summary"] = str(summary)

        # Validate strengths
        strengths = raw_data.get("strengths")
        if not isinstance(strengths, list):
            return False, None, "Field 'strengths' must be a list."
        for idx, item in enumerate(strengths):
            if not isinstance(item, dict):
                return False, None, f"Strength at index {idx} must be an object."
            if "finding" not in item or "evidence" not in item:
                return False, None, f"Strength at index {idx} must contain 'finding' and 'evidence'."
            item["source_section"] = str(item.get("source_section", "experience"))

        # Validate concerns
        concerns = raw_data.get("concerns", [])
        if not isinstance(concerns, list):
            return False, None, "Field 'concerns' must be a list."
        for idx, item in enumerate(concerns):
            if not isinstance(item, dict):
                return False, None, f"Concern at index {idx} must be an object."
            if "finding" not in item or "evidence" not in item:
                return False, None, f"Concern at index {idx} must contain 'finding' and 'evidence'."
            item["source_section"] = str(item.get("source_section", "general"))

        # Validate recommendations
        recommendations = raw_data.get("recommendations", [])
        if not isinstance(recommendations, list):
            return False, None, "Field 'recommendations' must be a list."
        for idx, item in enumerate(recommendations):
            if not isinstance(item, dict):
                return False, None, f"Recommendation at index {idx} must be an object."
            if "recommendation" not in item or "reason" not in item:
                return False, None, f"Recommendation at index {idx} must contain 'recommendation' and 'reason'."

        return True, raw_data, None
