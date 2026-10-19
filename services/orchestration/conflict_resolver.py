import copy
import logging
from typing import Dict, Any, List, Optional
from dataclasses import dataclass, field

from .aggregator import AggregatedRegistry
from .consistency_checker import ConsistencyReport

logger = logging.getLogger(__name__)


@dataclass
class ResolutionResult:
    """
    Structured outcome of Stage 4 Deterministic Conflict Resolution.
    Contains reconciled domain datasets and an audit log of all transformations applied.
    """
    resolved_recommendations: List[Dict[str, Any]] = field(default_factory=list)
    resolved_findings: List[Dict[str, Any]] = field(default_factory=list)
    resolved_sections: Dict[str, Any] = field(default_factory=dict)
    resolved_skills: Dict[str, Any] = field(default_factory=dict)
    resolved_keywords: List[Dict[str, Any]] = field(default_factory=list)
    resolutions_log: List[Dict[str, Any]] = field(default_factory=list)
    warnings: List[str] = field(default_factory=list)


class ConflictResolver:
    """
    Stage 4 Deterministic Conflict Resolver.
    Applies evidence hierarchy and domain authority rules to arbitrate inconsistencies.
    Prefers constructive transformation over deletion.
    """

    def resolve_conflicts(
        self,
        registry: AggregatedRegistry,
        consistency_report: ConsistencyReport
    ) -> ResolutionResult:
        """
        Execute deterministic conflict resolution.
        """
        result = ResolutionResult()
        result.warnings.extend(consistency_report.warnings)

        # Initialize working copies from registry
        working_recs = copy.deepcopy(registry.recommendation_pool)
        working_findings = copy.deepcopy(registry.finding_pool)
        working_sections = copy.deepcopy(registry.section_index)
        working_skills = copy.deepcopy(registry.categorized_skills)

        # Prepare keyword observations list
        working_keywords = []
        for kw_data in registry.keyword_index.values():
            working_keywords.append({
                "keyword": kw_data["keyword"],
                "status": kw_data["status"],
                "evidence": kw_data["evidence"],
                "source_section": kw_data["source_section"]
            })

        # Track which recommendations to replace or merge
        rec_transformations: Dict[str, Dict[str, Any]] = {}
        merged_rec_ids = set()

        # 1. Resolve Contradictions using Domain Authority and Evidence Hierarchy
        for contradiction in consistency_report.contradictions:
            c_type = contradiction.get("type")

            if c_type == "skill_presence_conflict":
                self._resolve_skill_presence_conflict(
                    contradiction=contradiction,
                    rec_transformations=rec_transformations,
                    result=result
                )

            elif c_type == "section_presence_conflict":
                self._resolve_section_presence_conflict(
                    contradiction=contradiction,
                    working_sections=working_sections,
                    working_findings=working_findings,
                    result=result
                )

            elif c_type == "direct_finding_conflict":
                self._resolve_direct_finding_conflict(
                    contradiction=contradiction,
                    result=result
                )

            else:
                # Ambiguous / unhandled conflict type -> preserve and record warning
                warn_msg = f"Preserving ambiguous contradiction without resolution: {contradiction.get('details')}"
                result.warnings.append(warn_msg)
                result.resolutions_log.append({
                    "conflict_type": c_type,
                    "action": "preserved_with_warning",
                    "description": warn_msg
                })

        # 2. Resolve Duplicate Recommendations
        for dup in consistency_report.duplicates:
            self._resolve_duplicate_recommendation(
                duplicate=dup,
                working_recs=working_recs,
                merged_rec_ids=merged_rec_ids,
                result=result
            )

        # 3. Apply Transformations to Recommendation Pool
        final_recs = []
        for rec in working_recs:
            rec_id = rec.get("id")
            if rec_id in merged_rec_ids:
                # Omit duplicate item that was merged into canonical
                continue

            if rec_id in rec_transformations:
                # Apply constructive transformation
                final_recs.append(rec_transformations[rec_id])
            else:
                final_recs.append(rec)

        result.resolved_recommendations = final_recs
        result.resolved_findings = working_findings
        result.resolved_sections = working_sections
        result.resolved_skills = working_skills
        result.resolved_keywords = working_keywords

        logger.info(
            f"[Stage 4 ConflictResolver] Completed. Resolutions: {len(result.resolutions_log)}, "
            f"Warnings: {len(result.warnings)}"
        )
        return result

    def _resolve_skill_presence_conflict(
        self,
        contradiction: Dict[str, Any],
        rec_transformations: Dict[str, Dict[str, Any]],
        result: ResolutionResult
    ) -> None:
        """
        Resolution Rule: ATS/Skills authority on skill presence overrides general recommendations.
        Transform 'Add [Skill]' into 'Strengthen the presentation of your existing [Skill] experience...'
        """
        skill_name = contradiction.get("entity", "")
        conf_items = contradiction.get("conflicting_items", {})
        rec = conf_items.get("recommendation", {})
        verified_skill = conf_items.get("verified_skill", {})
        rec_id = rec.get("id")

        if not rec_id or not skill_name:
            result.warnings.append(f"Could not resolve skill conflict: missing ID for {skill_name}")
            return

        original_rec_text = rec.get("recommendation", "")
        original_reason = rec.get("reason", "")
        evidence = verified_skill.get("evidence", "Mentioned in resume")

        # Constructive transformation
        transformed_rec_text = (
            f"Strengthen the presentation of your existing {skill_name} experience by "
            f"highlighting concrete project impact and measurable outcomes."
        )
        transformed_reason = (
            f"{original_reason} (Note: {skill_name} is already documented in your "
            f"{verified_skill.get('source_section', 'resume')}: \"{evidence}\", "
            f"so focus on elevating impact rather than introducing the skill)."
        )

        transformed_item = copy.deepcopy(rec)
        transformed_item["recommendation"] = transformed_rec_text
        transformed_item["reason"] = transformed_reason
        transformed_item["arbitrated"] = True
        transformed_item["original_recommendation"] = original_rec_text

        rec_transformations[rec_id] = transformed_item

        resolution_entry = {
            "conflict_type": "skill_presence_conflict",
            "action": "transformed",
            "entity": skill_name,
            "description": f"Transformed recommendation to add '{skill_name}' into impact-strengthening directive.",
            "original": original_rec_text,
            "resolved": transformed_rec_text
        }
        result.resolutions_log.append(resolution_entry)

    def _resolve_section_presence_conflict(
        self,
        contradiction: Dict[str, Any],
        working_sections: Dict[str, Any],
        working_findings: List[Dict[str, Any]],
        result: ResolutionResult
    ) -> None:
        """
        Resolution Rule: Direct document evidence or verified section citation overrides
        Structure Agent's missing-section classification.
        """
        sec_name = contradiction.get("entity", "").lower()
        if not sec_name:
            return

        missing_list = working_sections.get("missing", [])
        present_list = working_sections.get("present", [])

        # Move section from missing to present if verified
        if sec_name in missing_list:
            missing_list.remove(sec_name)
            if sec_name not in present_list:
                present_list.append(sec_name)

            working_sections["missing"] = missing_list
            working_sections["present"] = present_list

            # Append an explicit structural finding clarifying the section presence
            working_findings.append({
                "id": f"finding_reconciled_{len(working_findings)}",
                "finding": f"Section '{sec_name.capitalize()}' is present with extracted content in the resume.",
                "evidence": f"Reconciled from direct resume extraction and verified cross-agent evidence.",
                "source_section": sec_name,
                "source_agent": "orchestrator_reconciliation",
                "type": "structural_finding"
            })

            resolution_entry = {
                "conflict_type": "section_presence_conflict",
                "action": "reconciled",
                "entity": sec_name,
                "description": f"Moved section '{sec_name}' from missing to present based on verified resume evidence.",
                "original": f"Section '{sec_name}' listed as missing.",
                "resolved": f"Section '{sec_name}' confirmed present."
            }
            result.resolutions_log.append(resolution_entry)

    def _resolve_duplicate_recommendation(
        self,
        duplicate: Dict[str, Any],
        working_recs: List[Dict[str, Any]],
        merged_rec_ids: set,
        result: ResolutionResult
    ) -> None:
        """
        Resolution Rule: Merge strongly duplicate recommendations into a single canonical item,
        combining complementary reasons and preserving multi-agent attribution.
        """
        items = duplicate.get("items", [])
        if len(items) < 2:
            return

        canonical = items[0]
        secondary = items[1]

        c_id = canonical.get("id")
        s_id = secondary.get("id")

        if s_id in merged_rec_ids:
            return

        # Mark secondary for omission from final list
        merged_rec_ids.add(s_id)

        # Find canonical in working_recs and enrich
        for rec in working_recs:
            if rec.get("id") == c_id:
                reason1 = rec.get("reason", "").strip()
                reason2 = secondary.get("reason", "").strip()

                # Merge reasons if they provide distinct value
                if reason2 and reason2.lower() not in reason1.lower():
                    rec["reason"] = f"{reason1} (Also supported by {secondary.get('source_agent')}: {reason2})"

                # Multi-agent attribution
                rec["source_agents"] = list({rec.get("source_agent", ""), secondary.get("source_agent", "")})
                rec["is_merged_duplicate"] = True
                break

        resolution_entry = {
            "conflict_type": "duplicate_recommendation",
            "action": "deduplicated",
            "description": f"Merged duplicate recommendation from {secondary.get('source_agent')} into {canonical.get('source_agent')}.",
            "original": secondary.get("recommendation"),
            "resolved": canonical.get("recommendation")
        }
        result.resolutions_log.append(resolution_entry)

    def _resolve_direct_finding_conflict(
        self,
        contradiction: Dict[str, Any],
        result: ResolutionResult
    ) -> None:
        """
        Resolution Rule: Direct incompatible claims about the same evidence sentence.
        Preserve both findings with a contextual balancing note rather than suppressing user feedback.
        """
        details = contradiction.get("details", "")
        warn_msg = f"Ambiguous finding polarity on identical evidence: {details}. Preserving both perspectives."
        result.warnings.append(warn_msg)
        result.resolutions_log.append({
            "conflict_type": "direct_finding_conflict",
            "action": "preserved_with_warning",
            "description": warn_msg
        })
