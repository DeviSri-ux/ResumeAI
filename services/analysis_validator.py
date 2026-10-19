import json
import re
from typing import Tuple, Optional, Dict, Any, List

REQUIRED_TOP_LEVEL_KEYS = [
    "resume_overview",
    "strengths",
    "areas_for_improvement",
    "keyword_observations",
    "recommendations"
]

def extract_json_from_text(raw_text: str) -> str:
    """
    Extract clean JSON string from raw text, removing markdown code fences
    such as ```json ... ``` if present.
    """
    if not raw_text or not isinstance(raw_text, str):
        return ""
        
    text = raw_text.strip()
    
    # Check for markdown code fences
    fence_pattern = r'```(?:json)?\s*([\s\S]*?)\s*```'
    match = re.search(fence_pattern, text, re.IGNORECASE)
    if match:
        return match.group(1).strip()
        
    # Check if text is wrapped in { ... }
    first_brace = text.find('{')
    last_brace = text.rfind('}')
    if first_brace != -1 and last_brace != -1 and last_brace > first_brace:
        return text[first_brace:last_brace + 1].strip()
        
    return text


def validate_analysis_response(raw_text: str) -> Tuple[bool, Optional[Dict[str, Any]], Optional[str]]:
    """
    Rigorous validation layer for LLM structured output.
    Ensures:
    1. Valid JSON.
    2. Exact required top-level schema keys.
    3. Correct types and non-empty items.
    4. Safe structure before passing to UI or downstream agents.
    
    Returns:
        (is_valid: bool, validated_data: Optional[dict], error_message: Optional[str])
    """
    if not raw_text or not str(raw_text).strip():
        return False, None, "LLM returned an empty response."

    clean_json_str = extract_json_from_text(raw_text)
    
    try:
        data = json.loads(clean_json_str)
    except json.JSONDecodeError as jde:
        return False, None, f"Failed to parse LLM response as JSON: {str(jde)}"

    if not isinstance(data, dict):
        return False, None, f"Expected top-level JSON object (dict), got {type(data).__name__}."

    # 1. Verify required top-level keys
    for key in REQUIRED_TOP_LEVEL_KEYS:
        if key not in data:
            return False, None, f"Missing required top-level key: '{key}'."

    # 2. Validate resume_overview
    overview = data.get("resume_overview")
    if not isinstance(overview, dict):
        return False, None, f"'resume_overview' must be a dict, got {type(overview).__name__}."
    
    if "summary" not in overview or not isinstance(overview["summary"], str):
        return False, None, "'resume_overview.summary' must be a string."
        
    if "sections_present" not in overview or not isinstance(overview["sections_present"], list):
        return False, None, "'resume_overview.sections_present' must be a list."
        
    if "sections_missing" not in overview or not isinstance(overview["sections_missing"], list):
        return False, None, "'resume_overview.sections_missing' must be a list."

    # 3. Validate strengths
    strengths = data.get("strengths")
    if not isinstance(strengths, list):
        return False, None, f"'strengths' must be a list, got {type(strengths).__name__}."
    for idx, item in enumerate(strengths):
        if not isinstance(item, dict):
            return False, None, f"'strengths[{idx}]' must be a dict."
        for field in ["finding", "evidence", "source_section"]:
            if field not in item or not isinstance(item[field], str):
                return False, None, f"'strengths[{idx}].{field}' must be a string."

    # 4. Validate areas_for_improvement
    improvements = data.get("areas_for_improvement")
    if not isinstance(improvements, list):
        return False, None, f"'areas_for_improvement' must be a list, got {type(improvements).__name__}."
    for idx, item in enumerate(improvements):
        if not isinstance(item, dict):
            return False, None, f"'areas_for_improvement[{idx}]' must be a dict."
        for field in ["finding", "evidence", "source_section"]:
            if field not in item or not isinstance(item[field], str):
                return False, None, f"'areas_for_improvement[{idx}].{field}' must be a string."

    # 5. Validate keyword_observations
    keywords = data.get("keyword_observations")
    if not isinstance(keywords, list):
        return False, None, f"'keyword_observations' must be a list, got {type(keywords).__name__}."
    for idx, item in enumerate(keywords):
        if not isinstance(item, dict):
            return False, None, f"'keyword_observations[{idx}]' must be a dict."
        for field in ["keyword", "status", "evidence", "source_section"]:
            if field not in item or not isinstance(item[field], str):
                return False, None, f"'keyword_observations[{idx}].{field}' must be a string."
        
        # Normalize status
        raw_status = item["status"].lower()
        if "explicit" in raw_status or "present" in raw_status or "found" in raw_status:
            item["status"] = "explicitly present"
        else:
            item["status"] = "not clearly mentioned"

    # 6. Validate recommendations
    recommendations = data.get("recommendations")
    if not isinstance(recommendations, list):
        return False, None, f"'recommendations' must be a list, got {type(recommendations).__name__}."
    for idx, item in enumerate(recommendations):
        if not isinstance(item, dict):
            return False, None, f"'recommendations[{idx}]' must be a dict."
        for field in ["recommendation", "reason", "source_section"]:
            if field not in item or not isinstance(item[field], str):
                return False, None, f"'recommendations[{idx}].{field}' must be a string."

    # Clean validated dictionary
    cleaned_data: Dict[str, Any] = {
        "resume_overview": {
            "summary": overview["summary"].strip(),
            "sections_present": [str(s).strip() for s in overview["sections_present"] if str(s).strip()],
            "sections_missing": [str(s).strip() for s in overview["sections_missing"] if str(s).strip()]
        },
        "strengths": [
            {
                "finding": s["finding"].strip(),
                "evidence": s["evidence"].strip(),
                "source_section": s["source_section"].strip()
            }
            for s in strengths if s.get("finding", "").strip()
        ],
        "areas_for_improvement": [
            {
                "finding": a["finding"].strip(),
                "evidence": a["evidence"].strip(),
                "source_section": a["source_section"].strip()
            }
            for a in improvements if a.get("finding", "").strip()
        ],
        "keyword_observations": [
            {
                "keyword": k["keyword"].strip(),
                "status": k["status"],
                "evidence": k["evidence"].strip(),
                "source_section": k["source_section"].strip()
            }
            for k in keywords if k.get("keyword", "").strip()
        ],
        "recommendations": [
            {
                "recommendation": r["recommendation"].strip(),
                "reason": r["reason"].strip(),
                "source_section": r["source_section"].strip()
            }
            for r in recommendations if r.get("recommendation", "").strip()
        ]
    }

    return True, cleaned_data, None
