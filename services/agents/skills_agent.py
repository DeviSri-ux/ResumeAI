import logging
from typing import Dict, Any, Tuple, Optional
from .base_agent import BaseAgent

logger = logging.getLogger(__name__)

SKILL_CATEGORIES = [
    "programming_languages",
    "frameworks",
    "libraries",
    "databases",
    "cloud_platform",
    "developer_tools",
    "data_ai",
    "soft_skills"
]


class SkillsAgent(BaseAgent):
    """
    Specialized Skills Agent extracting, organizing, and verifying explicit technical
    and domain competencies categorized into standard taxonomies.
    """

    def __init__(self):
        super().__init__(name="skills", prompt_filename="skills.txt")

    def validate_output(self, raw_data: Dict[str, Any]) -> Tuple[bool, Optional[Dict[str, Any]], Optional[str]]:
        """Validate Skills Agent output schema and skill categories."""
        if not isinstance(raw_data, dict):
            return False, None, "Expected JSON object."

        raw_data["agent"] = "skills"

        cat_skills = raw_data.get("categorized_skills")
        if not isinstance(cat_skills, dict):
            return False, None, "Field 'categorized_skills' must be an object."

        validated_categories = {}
        for cat in SKILL_CATEGORIES:
            raw_list = cat_skills.get(cat, [])
            if not isinstance(raw_list, list):
                raw_list = []

            cleaned_items = []
            for item in raw_list:
                if isinstance(item, dict) and "skill" in item:
                    cleaned_items.append({
                        "skill": str(item["skill"]).strip(),
                        "evidence": str(item.get("evidence", "")).strip(),
                        "source_section": str(item.get("source_section", "skills"))
                    })
                elif isinstance(item, str) and item.strip():
                    cleaned_items.append({
                        "skill": item.strip(),
                        "evidence": "",
                        "source_section": "skills"
                    })
            validated_categories[cat] = cleaned_items

        raw_data["categorized_skills"] = validated_categories
        raw_data["skills_summary"] = str(raw_data.get("skills_summary", ""))

        return True, raw_data, None
