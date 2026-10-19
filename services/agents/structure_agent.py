import logging
from typing import Dict, Any, Tuple, Optional
from .base_agent import BaseAgent

logger = logging.getLogger(__name__)


class StructureAgent(BaseAgent):
    """
    Specialized Structure Agent analyzing document information architecture,
    heading consistency, logical grouping, and section completeness.
    """

    def __init__(self):
        super().__init__(name="structure", prompt_filename="structure.txt")

    def validate_output(self, raw_data: Dict[str, Any]) -> Tuple[bool, Optional[Dict[str, Any]], Optional[str]]:
        """Validate Structure Agent output schema."""
        if not isinstance(raw_data, dict):
            return False, None, "Expected JSON object."

        raw_data["agent"] = "structure"

        # Validate sections_present & sections_missing
        sec_pres = raw_data.get("sections_present", [])
        if not isinstance(sec_pres, list):
            sec_pres = []
        raw_data["sections_present"] = [str(s).lower().strip() for s in sec_pres if s]

        sec_miss = raw_data.get("sections_missing", [])
        if not isinstance(sec_miss, list):
            sec_miss = []
        raw_data["sections_missing"] = [str(s).lower().strip() for s in sec_miss if s]

        # Validate structural_findings
        findings = raw_data.get("structural_findings", [])
        if not isinstance(findings, list):
            return False, None, "Field 'structural_findings' must be a list."

        cleaned_findings = []
        for idx, item in enumerate(findings):
            if not isinstance(item, dict):
                return False, None, f"Structural finding at index {idx} must be an object."
            if "finding" not in item:
                return False, None, f"Structural finding at index {idx} must contain 'finding'."
            cleaned_findings.append({
                "finding": str(item["finding"]).strip(),
                "evidence": str(item.get("evidence", "")).strip(),
                "source_section": str(item.get("source_section", "overall_structure"))
            })
        raw_data["structural_findings"] = cleaned_findings

        # Validate areas_for_improvement
        improvements = raw_data.get("areas_for_improvement", [])
        if not isinstance(improvements, list):
            return False, None, "Field 'areas_for_improvement' must be a list."

        cleaned_improvements = []
        for idx, item in enumerate(improvements):
            if not isinstance(item, dict):
                return False, None, f"Area for improvement at index {idx} must be an object."
            if "finding" not in item:
                return False, None, f"Area for improvement at index {idx} must contain 'finding'."
            cleaned_improvements.append({
                "finding": str(item["finding"]).strip(),
                "evidence": str(item.get("evidence", "")).strip(),
                "source_section": str(item.get("source_section", "overall_structure"))
            })
        raw_data["areas_for_improvement"] = cleaned_improvements

        return True, raw_data, None
