import logging
from typing import Dict, Any, Tuple, Optional
from .base_agent import BaseAgent

logger = logging.getLogger(__name__)


class ImprovementAgent(BaseAgent):
    """
    Specialized Improvement Agent converting findings into practical,
    actionable, role-aware resume enhancements without fabricating metrics.
    """

    def __init__(self):
        super().__init__(name="improvement", prompt_filename="improvement.txt")

    def validate_output(self, raw_data: Dict[str, Any]) -> Tuple[bool, Optional[Dict[str, Any]], Optional[str]]:
        """Validate Improvement Agent output schema."""
        if not isinstance(raw_data, dict):
            return False, None, "Expected JSON object."

        raw_data["agent"] = "improvement"

        recs = raw_data.get("recommendations")
        if not isinstance(recs, list):
            return False, None, "Field 'recommendations' must be a list."

        cleaned_recs = []
        for idx, item in enumerate(recs):
            if not isinstance(item, dict):
                return False, None, f"Recommendation at index {idx} must be an object."
            if "recommendation" not in item or "reason" not in item:
                return False, None, f"Recommendation at index {idx} must contain 'recommendation' and 'reason'."

            cleaned_recs.append({
                "recommendation": str(item["recommendation"]).strip(),
                "reason": str(item["reason"]).strip(),
                "target_section": str(item.get("target_section", "experience")).strip(),
                "source_section": str(item.get("target_section", "experience")).strip()
            })
        raw_data["recommendations"] = cleaned_recs

        # Optional high_leverage_bullet_guidance
        bullets = raw_data.get("high_leverage_bullet_guidance", [])
        if not isinstance(bullets, list):
            raw_data["high_leverage_bullet_guidance"] = []
        else:
            cleaned_bullets = []
            for b in bullets:
                if isinstance(b, dict) and "suggestion" in b:
                    cleaned_bullets.append({
                        "current_bullet_evidence": str(b.get("current_bullet_evidence", "")),
                        "suggestion": str(b["suggestion"]).strip(),
                        "framework": str(b.get("framework", "Google XYZ / Action-Metric-Outcome"))
                    })
            raw_data["high_leverage_bullet_guidance"] = cleaned_bullets

        return True, raw_data, None
