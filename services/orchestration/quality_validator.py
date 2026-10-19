import logging
from typing import Dict, Any, List, Optional, Tuple
from dataclasses import dataclass, field

logger = logging.getLogger(__name__)

EXPECTED_TOP_LEVEL_KEYS = [
    "resume_overview",
    "strengths",
    "areas_for_improvement",
    "keyword_observations",
    "recommendations",
    "categorized_skills",
    "agents",
    "agent_metadata",
    "orchestration_metadata"
]


@dataclass
class ValidationResult:
    """
    Quality Validation assessment result.
    """
    is_valid: bool
    quality_status: str  # "passed" | "passed_with_warnings" | "failed"
    errors: List[str] = field(default_factory=list)
    warnings: List[str] = field(default_factory=list)


class QualityValidator:
    """
    Stage 5 Quality Validator.
    Verifies that the unified orchestrated analysis satisfies all schema invariants,
    maintains complete UI compatibility, and accurately records orchestration metadata.
    """

    def validate_unified_analysis(
        self,
        analysis_dict: Optional[Dict[str, Any]],
        overall_status: str
    ) -> ValidationResult:
        """
        Validate schema invariants on the synthesized analysis payload.
        """
        if not analysis_dict or not isinstance(analysis_dict, dict):
            return ValidationResult(
                is_valid=False,
                quality_status="failed",
                errors=["Analysis payload is empty or not a dictionary."]
            )

        errors = []
        warnings = []

        # 1. Verify Top-Level Schema Keys
        for key in EXPECTED_TOP_LEVEL_KEYS:
            if key not in analysis_dict:
                errors.append(f"Missing required top-level key: '{key}'.")

        if errors:
            return ValidationResult(is_valid=False, quality_status="failed", errors=errors)

        # 2. Invariants on resume_overview
        overview = analysis_dict.get("resume_overview")
        if not isinstance(overview, dict):
            errors.append("'resume_overview' must be a dictionary.")
        else:
            if not isinstance(overview.get("summary"), str):
                errors.append("'resume_overview.summary' must be a string.")
            if not isinstance(overview.get("sections_present"), list):
                errors.append("'resume_overview.sections_present' must be a list.")
            if not isinstance(overview.get("sections_missing"), list):
                errors.append("'resume_overview.sections_missing' must be a list.")

        # 3. Invariants on list structures
        for list_key in ["strengths", "areas_for_improvement", "keyword_observations", "recommendations"]:
            val = analysis_dict.get(list_key)
            if not isinstance(val, list):
                errors.append(f"'{list_key}' must be a list.")
            else:
                for idx, item in enumerate(val):
                    if not isinstance(item, dict):
                        errors.append(f"'{list_key}[{idx}]' must be a dictionary.")

        # 4. Invariants on categorized_skills
        skills = analysis_dict.get("categorized_skills")
        if not isinstance(skills, dict):
            errors.append("'categorized_skills' must be a dictionary.")

        # 5. Invariants on agents and agent_metadata
        agents = analysis_dict.get("agents")
        if not isinstance(agents, dict):
            errors.append("'agents' must be a dictionary.")

        agent_meta = analysis_dict.get("agent_metadata")
        if not isinstance(agent_meta, dict):
            errors.append("'agent_metadata' must be a dictionary.")

        # 6. Invariants on orchestration_metadata
        orch_meta = analysis_dict.get("orchestration_metadata")
        if not isinstance(orch_meta, dict):
            errors.append("'orchestration_metadata' must be a dictionary.")
        else:
            required_orch_keys = [
                "stages_completed",
                "successful_agents",
                "failed_agents",
                "contradictions_detected",
                "contradictions_resolved",
                "duplicates_removed",
                "quality_status"
            ]
            for rk in required_orch_keys:
                if rk not in orch_meta:
                    errors.append(f"Missing '{rk}' in orchestration_metadata.")

        # 7. Invariants on jd_match_analysis (Phase 7 Job Description Intelligence)
        jd_analysis = analysis_dict.get("jd_match_analysis")
        if jd_analysis is not None:
            if not isinstance(jd_analysis, dict):
                errors.append("'jd_match_analysis' must be a dictionary.")
            elif jd_analysis.get("enabled"):
                # Validate match_summary
                summary = jd_analysis.get("match_summary")
                if not isinstance(summary, dict):
                    errors.append("'jd_match_analysis.match_summary' must be a dictionary.")
                else:
                    for sk in ["total_requirements", "explicit_matches", "potential_matches", "not_clearly_mentioned"]:
                        if sk not in summary:
                            errors.append(f"Missing '{sk}' in jd_match_analysis.match_summary.")
                    total_reqs = summary.get("total_requirements", 0)
                    exp = summary.get("explicit_matches", 0)
                    pot = summary.get("potential_matches", 0)
                    not_men = summary.get("not_clearly_mentioned", 0)
                    if total_reqs != (exp + pot + not_men):
                        warnings.append(
                            f"JD match summary count mismatch: total ({total_reqs}) != explicit ({exp}) + potential ({pot}) + not_mentioned ({not_men})"
                        )

                # Validate requirements_matrix
                matrix = jd_analysis.get("requirements_matrix")
                if not isinstance(matrix, list):
                    errors.append("'jd_match_analysis.requirements_matrix' must be a list.")
                else:
                    valid_statuses = {"EXPLICIT_MATCH", "POTENTIAL_MATCH", "NOT_CLEARLY_MENTIONED"}
                    for idx, item in enumerate(matrix):
                        if not isinstance(item, dict):
                            errors.append(f"requirements_matrix[{idx}] must be a dictionary.")
                            continue
                        if not item.get("requirement_id"):
                            errors.append(f"requirements_matrix[{idx}] missing 'requirement_id'.")
                        st = item.get("match_status")
                        if st not in valid_statuses:
                            errors.append(f"requirements_matrix[{idx}] has invalid match_status '{st}'.")
                        ev = str(item.get("resume_evidence", "")).strip()
                        if st == "NOT_CLEARLY_MENTIONED" and "not clearly mentioned" not in ev.lower():
                            errors.append(f"requirements_matrix[{idx}] must use standard absence wording for NOT_CLEARLY_MENTIONED.")
                        elif st == "EXPLICIT_MATCH" and len(ev) < 3:
                            errors.append(f"requirements_matrix[{idx}] missing substantive evidence for EXPLICIT_MATCH.")

                # Validate high_priority_gaps
                gaps = jd_analysis.get("high_priority_gaps")
                if not isinstance(gaps, list):
                    errors.append("'jd_match_analysis.high_priority_gaps' must be a list.")
                else:
                    for g_idx, gap in enumerate(gaps):
                        if not isinstance(gap, dict):
                            errors.append(f"high_priority_gaps[{g_idx}] must be a dictionary.")
                        elif not gap.get("recommendation"):
                            errors.append(f"high_priority_gaps[{g_idx}] missing 'recommendation'.")

        # Assess Quality Status
        if errors:
            quality_status = "failed"
            is_valid = False
        elif overall_status == "partial" or (orch_meta and orch_meta.get("warnings")):
            quality_status = "passed_with_warnings"
            is_valid = True
            if orch_meta and orch_meta.get("warnings"):
                warnings.extend(orch_meta["warnings"])
        else:
            quality_status = "passed"
            is_valid = True

        return ValidationResult(
            is_valid=is_valid,
            quality_status=quality_status,
            errors=errors,
            warnings=warnings
        )
