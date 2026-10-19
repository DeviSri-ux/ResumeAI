import logging
from typing import Dict, Any, Tuple, Optional
from .base_agent import BaseAgent

logger = logging.getLogger(__name__)


class ATSAgent(BaseAgent):
    """
    Specialized ATS and Keyword Agent analyzing technical terminology coverage,
    ATS compatibility, and role-relevant taxonomy.
    """

    def __init__(self):
        super().__init__(name="ats_keyword", prompt_filename="ats_keyword.txt")

    def validate_output(self, raw_data: Dict[str, Any]) -> Tuple[bool, Optional[Dict[str, Any]], Optional[str]]:
        """Validate ATS Agent output schema and normalize keyword statuses."""
        if not isinstance(raw_data, dict):
            return False, None, "Expected JSON object."

        raw_data["agent"] = "ats_keyword"

        # Validate keyword_observations
        observations = raw_data.get("keyword_observations")
        if not isinstance(observations, list):
            return False, None, "Field 'keyword_observations' must be a list."

        normalized_obs = []
        for idx, item in enumerate(observations):
            if not isinstance(item, dict):
                return False, None, f"Keyword observation at index {idx} must be an object."
            if "keyword" not in item:
                return False, None, f"Keyword observation at index {idx} must have 'keyword'."

            kw = str(item["keyword"]).strip()
            raw_status = str(item.get("status", "")).strip().lower()

            # Strict normalization: explicitly present vs not clearly mentioned
            if "present" in raw_status or "explicit" in raw_status or "found" in raw_status:
                status = "explicitly present"
                evidence = str(item.get("evidence", "")).strip()
            else:
                status = "not clearly mentioned"
                # Enforce anti-hallucination phrasing
                evidence = "Not clearly mentioned in the submitted resume."

            normalized_obs.append({
                "keyword": kw,
                "status": status,
                "evidence": evidence,
                "source_section": str(item.get("source_section", "skills"))
            })

        raw_data["keyword_observations"] = normalized_obs

        # Optional match_observations
        matches = raw_data.get("match_observations", [])
        if not isinstance(matches, list):
            raw_data["match_observations"] = []
        else:
            cleaned_matches = []
            for m in matches:
                if isinstance(m, dict):
                    cleaned_matches.append({
                        "observation": str(m.get("observation", "")),
                        "evidence": str(m.get("evidence", ""))
                    })
            raw_data["match_observations"] = cleaned_matches

        return True, raw_data, None
