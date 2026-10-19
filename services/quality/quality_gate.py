import copy
import logging
from typing import Dict, Any, List, Optional, Tuple
from dataclasses import dataclass, field

from .evidence_grounder import (
    EvidenceGrounder,
    STATUS_SUPPORTED,
    STATUS_UNGROUNDED,
    STATUS_SECTION_MISMATCH,
    STATUS_MISSING_EVIDENCE
)
from .skill_verifier import SkillVerifier, STATUS_SUPPORTED as SKILL_SUPPORTED
from .metric_guard import MetricGuard, STATUS_UNGROUNDED_METRIC
from .safety_guard import (
    SafetyGuard,
    SafetyFieldStatus,
    LIMIT_FINDING,
    LIMIT_EVIDENCE,
    LIMIT_RECOMMENDATION,
    LIMIT_SUMMARY,
    LIMIT_SUGGESTION,
    LIMIT_REASON
)
from .prompt_sanitizer import PromptSanitizer
from .improvement_rewrite_validator import ImprovementRewriteValidator

logger = logging.getLogger(__name__)


@dataclass
class QualityGateReport:
    """
    Detailed audit trail produced by the Phase 6 Document Evidence & Safety Quality Gate.
    Documents all verified, quarantined, and adjusted claims.
    """
    status: str = "PASSED"  # "PASSED" | "PASSED_WITH_WARNINGS"
    verified_claims_count: int = 0
    quarantined_claims_count: int = 0
    verified_skills_count: int = 0
    quarantined_skills_count: int = 0
    metric_violations_count: int = 0
    section_mismatches_count: int = 0
    length_violations_count: int = 0
    quarantined_claims: List[Dict[str, Any]] = field(default_factory=list)
    warnings: List[str] = field(default_factory=list)

    def to_dict(self) -> Dict[str, Any]:
        return {
            "status": self.status,
            "verified_claims_count": self.verified_claims_count,
            "quarantined_claims_count": self.quarantined_claims_count,
            "verified_skills_count": self.verified_skills_count,
            "quarantined_skills_count": self.quarantined_skills_count,
            "metric_violations_count": self.metric_violations_count,
            "section_mismatches_count": self.section_mismatches_count,
            "length_violations_count": self.length_violations_count,
            "quarantined_claims": self.quarantined_claims,
            "warnings": self.warnings
        }


class DocumentEvidenceQualityGate:
    """
    Phase 6 Document Evidence & Safety Quality Gate.
    Verifies all Stage 1 agent outputs against actual resume text before Stage 2 aggregation.
    Enforces the core principle:
    'Never allow an AI-generated factual claim to be treated as trustworthy merely because the LLM generated it.'
    """

    def __init__(self):
        self.evidence_grounder = EvidenceGrounder()
        self.skill_verifier = SkillVerifier()
        self.metric_guard = MetricGuard()
        self.safety_guard = SafetyGuard()
        self.prompt_sanitizer = PromptSanitizer()
        self.improvement_validator = ImprovementRewriteValidator()

    def gate_agent_results(
        self,
        agent_results: Dict[str, Any],
        structured_resume: Dict[str, Any],
        target_role: str = ""
    ) -> Tuple[Dict[str, Any], QualityGateReport]:
        """
        Filter, verify, and ground agent outputs against actual resume document content.
        Preserves failure isolation: ungrounded findings are quarantined without failing valid ones.
        """
        report = QualityGateReport()
        grounded_results = copy.deepcopy(agent_results)

        for agent_key, res in grounded_results.items():
            if not isinstance(res, dict):
                continue

            if "data" in res and isinstance(res["data"], dict):
                if not res.get("success"):
                    continue
                data = res["data"]
            else:
                data = res

            if agent_key == "recruiter":
                self._gate_recruiter_agent(data, structured_resume, report)
            elif agent_key == "ats_keyword":
                self._gate_ats_agent(data, structured_resume, report)
            elif agent_key == "skills":
                self._gate_skills_agent(data, structured_resume, report)
            elif agent_key == "structure":
                self._gate_structure_agent(data, structured_resume, report)
            elif agent_key == "improvement":
                self._gate_improvement_agent(data, structured_resume, report)

        # Set final gate status
        if report.quarantined_claims_count > 0 or report.warnings:
            report.status = "PASSED_WITH_WARNINGS"
        else:
            report.status = "PASSED"

        logger.info(
            f"[Phase 6 QualityGate] Gate completed. Verified claims: {report.verified_claims_count}, "
            f"Quarantined claims: {report.quarantined_claims_count}, Quarantined skills: {report.quarantined_skills_count}"
        )
        return grounded_results, report

    def _gate_recruiter_agent(
        self,
        data: Dict[str, Any],
        structured_resume: Dict[str, Any],
        report: QualityGateReport
    ) -> None:
        """Gate strengths, concerns, and positioning summary from Recruiter Agent."""
        # 1. Positioning Summary Safety Limit
        summary_res = self.safety_guard.enforce_length(data.get("positioning_summary"), LIMIT_SUMMARY, "positioning_summary")
        data["positioning_summary"] = summary_res.text
        if summary_res.truncated:
            report.length_violations_count += 1
            report.warnings.append(summary_res.warning)

        # 2. Gate Strengths (Factual Claims)
        original_strengths = data.get("strengths", [])
        grounded_strengths = []
        for s in original_strengths:
            finding = s.get("finding", "")
            evidence = s.get("evidence", "")
            section = s.get("source_section", "experience")

            # Length bounds check
            f_safe = self.safety_guard.enforce_length(finding, LIMIT_FINDING, "strength.finding")
            e_safe = self.safety_guard.enforce_length(evidence, LIMIT_EVIDENCE, "strength.evidence")

            if f_safe.status == SafetyFieldStatus.INVALID_TOO_LONG or e_safe.status == SafetyFieldStatus.INVALID_TOO_LONG:
                report.length_violations_count += 1
                report.quarantined_claims_count += 1
                violated_field = "finding" if f_safe.status == SafetyFieldStatus.INVALID_TOO_LONG else "evidence"
                orig_len = f_safe.original_length if violated_field == "finding" else e_safe.original_length
                max_allowed = LIMIT_FINDING if violated_field == "finding" else LIMIT_EVIDENCE
                quarantine_entry = {
                    "source_agent": "recruiter",
                    "claim_type": "strength",
                    "field_name": violated_field,
                    "validation_status": SafetyFieldStatus.INVALID_TOO_LONG,
                    "original_length": orig_len,
                    "allowed_limit": max_allowed,
                    "status": "quarantined_oversized",
                    "reason": f"Factual claim {violated_field} exceeds safety limit ({orig_len} > {max_allowed}). Quarantined to prevent evidence corruption.",
                    "safe_excerpt": f_safe.safe_excerpt or e_safe.safe_excerpt
                }
                report.quarantined_claims.append(quarantine_entry)
                report.warnings.append(quarantine_entry["reason"])
                logger.warning(f"[QualityGate] Quarantined oversized recruiter strength ({violated_field} length {orig_len})")
                continue

            # Evidence Grounding Check on authentic text
            ev_result = self.evidence_grounder.verify_evidence(evidence, structured_resume, section)
            metric_result = self.metric_guard.verify_metrics(finding, structured_resume)

            if ev_result.status in (STATUS_UNGROUNDED, STATUS_MISSING_EVIDENCE):
                # Quarantined: evidence does not exist in resume
                report.quarantined_claims_count += 1
                quarantine_entry = {
                    "source_agent": "recruiter",
                    "claim_type": "strength",
                    "finding": finding,
                    "evidence": evidence,
                    "status": "ungrounded",
                    "reason": f"Evidence not grounded in resume text: {ev_result.details}"
                }
                report.quarantined_claims.append(quarantine_entry)
                logger.warning(f"[QualityGate] Quarantined ungrounded recruiter strength: '{finding}'")
                continue

            if metric_result.status == STATUS_UNGROUNDED_METRIC:
                # Quarantined: fabricated numerical claim
                report.metric_violations_count += 1
                report.quarantined_claims_count += 1
                quarantine_entry = {
                    "source_agent": "recruiter",
                    "claim_type": "strength",
                    "finding": finding,
                    "evidence": evidence,
                    "status": "ungrounded_metric",
                    "reason": metric_result.details
                }
                report.quarantined_claims.append(quarantine_entry)
                logger.warning(f"[QualityGate] Quarantined fabricated metric claim: '{finding}'")
                continue

            if ev_result.status == STATUS_SECTION_MISMATCH:
                report.section_mismatches_count += 1
                s["grounding_note"] = ev_result.details

            report.verified_claims_count += 1
            s["grounding_status"] = ev_result.status
            grounded_strengths.append(s)

        data["strengths"] = grounded_strengths

        # 3. Gate Concerns (Evaluative critiques / gap observations)
        original_concerns = data.get("concerns", [])
        grounded_concerns = []
        for c in original_concerns:
            finding = c.get("finding", "")
            evidence = c.get("evidence", "")

            f_safe = self.safety_guard.enforce_length(finding, LIMIT_FINDING, "concern.finding")
            e_safe = self.safety_guard.enforce_length(evidence, LIMIT_EVIDENCE, "concern.evidence")

            if f_safe.status == SafetyFieldStatus.INVALID_TOO_LONG or e_safe.status == SafetyFieldStatus.INVALID_TOO_LONG:
                report.length_violations_count += 1
                report.quarantined_claims_count += 1
                violated_field = "finding" if f_safe.status == SafetyFieldStatus.INVALID_TOO_LONG else "evidence"
                orig_len = f_safe.original_length if violated_field == "finding" else e_safe.original_length
                max_allowed = LIMIT_FINDING if violated_field == "finding" else LIMIT_EVIDENCE
                report.quarantined_claims.append({
                    "source_agent": "recruiter",
                    "claim_type": "concern",
                    "field_name": violated_field,
                    "validation_status": SafetyFieldStatus.INVALID_TOO_LONG,
                    "original_length": orig_len,
                    "allowed_limit": max_allowed,
                    "status": "quarantined_oversized",
                    "reason": f"Concern {violated_field} exceeds safety limit ({orig_len} > {max_allowed}). Quarantined.",
                    "safe_excerpt": f_safe.safe_excerpt or e_safe.safe_excerpt
                })
                continue

            # Check if concern makes a fabricated metric claim
            m_res = self.metric_guard.verify_metrics(finding, structured_resume)
            if m_res.status == STATUS_UNGROUNDED_METRIC:
                report.metric_violations_count += 1
                c["grounding_note"] = f"Caution: Concern references ungrounded metric {m_res.unsupported_metrics}."
                report.warnings.append(f"Concern contains ungrounded metric: {m_res.unsupported_metrics}")

            if "not clearly mentioned" in evidence.lower():
                c["grounding_status"] = "ABSENCE_NOTED"
            else:
                ev_result = self.evidence_grounder.verify_evidence(evidence, structured_resume)
                if ev_result.status == STATUS_SUPPORTED:
                    c["grounding_status"] = STATUS_SUPPORTED
                else:
                    c["grounding_status"] = "EVALUATION_OBSERVATION"

            report.verified_claims_count += 1
            grounded_concerns.append(c)

        data["concerns"] = grounded_concerns

        # 4. Gate Recommendations (Advice - Enforce safety lengths and check false factual assertions)
        original_recs = data.get("recommendations", [])
        grounded_recs = []
        for r in original_recs:
            rec_text = r.get("recommendation", "")
            rec_safe = self.safety_guard.enforce_length(rec_text, LIMIT_RECOMMENDATION, "recruiter.recommendation")
            r_safe = self.safety_guard.enforce_length(r.get("reason"), LIMIT_FINDING, "recruiter.reason")
            r["recommendation"] = rec_safe.text
            r["reason"] = r_safe.text
            if rec_safe.truncated or r_safe.truncated:
                report.length_violations_count += 1

            # Check if recommendation embeds an ungrounded metric / factual claim as truth
            metric_check = self.metric_guard.verify_metrics(rec_text, structured_resume)
            if metric_check.status == STATUS_UNGROUNDED_METRIC:
                report.metric_violations_count += 1
                report.quarantined_claims_count += 1
                report.quarantined_claims.append({
                    "source_agent": "recruiter",
                    "claim_type": "recommendation",
                    "item": rec_text,
                    "status": "ungrounded_metric",
                    "reason": f"Recommendation contains ungrounded numerical claim: {metric_check.unsupported_metrics}"
                })
                logger.warning(f"[QualityGate] Quarantined recommendation containing ungrounded metric: '{rec_text}'")
                continue

            grounded_recs.append(r)
        data["recommendations"] = grounded_recs

    def _gate_ats_agent(
        self,
        data: Dict[str, Any],
        structured_resume: Dict[str, Any],
        report: QualityGateReport
    ) -> None:
        """Gate keyword observations from ATS Agent."""
        observations = data.get("keyword_observations", [])
        grounded_obs = []

        for obs in observations:
            kw = obs.get("keyword", "")
            status = obs.get("status", "")
            evidence = obs.get("evidence", "")

            # Length bounds check
            kw_safe = self.safety_guard.enforce_length(kw, 100, "ats.keyword")
            ev_safe = self.safety_guard.enforce_length(evidence, LIMIT_EVIDENCE, "ats.evidence")

            if ev_safe.status == SafetyFieldStatus.INVALID_TOO_LONG or kw_safe.status == SafetyFieldStatus.INVALID_TOO_LONG:
                report.length_violations_count += 1
                report.quarantined_claims_count += 1
                violated_field = "evidence" if ev_safe.status == SafetyFieldStatus.INVALID_TOO_LONG else "keyword"
                orig_len = ev_safe.original_length if violated_field == "evidence" else kw_safe.original_length
                limit_val = LIMIT_EVIDENCE if violated_field == "evidence" else 100
                report.quarantined_claims.append({
                    "source_agent": "ats_keyword",
                    "claim_type": "keyword_observation",
                    "keyword": kw,
                    "field_name": violated_field,
                    "validation_status": SafetyFieldStatus.INVALID_TOO_LONG,
                    "original_length": orig_len,
                    "allowed_limit": limit_val,
                    "status": "quarantined_oversized",
                    "reason": f"ATS keyword {violated_field} exceeds safety limit ({orig_len} > {limit_val}). Quarantined as ungrounded citation.",
                    "safe_excerpt": ev_safe.safe_excerpt or kw_safe.safe_excerpt
                })
                obs["status"] = "not clearly mentioned"
                obs["evidence"] = "Not clearly mentioned in the submitted resume."
                obs["grounding_status"] = "UNGROUNDED_OVERRIDDEN"
                grounded_obs.append(obs)
                continue

            if status == "explicitly present":
                # Verify skill presence in document text
                skill_ver = self.skill_verifier.verify_skill(kw, structured_resume)
                ev_ver = self.evidence_grounder.verify_evidence(evidence, structured_resume)

                # If the technology does NOT exist in the document text
                if skill_ver.status == STATUS_UNGROUNDED and ev_ver.status in (STATUS_UNGROUNDED, STATUS_MISSING_EVIDENCE):
                    report.quarantined_claims_count += 1
                    report.quarantined_claims.append({
                        "source_agent": "ats_keyword",
                        "claim_type": "keyword_observation",
                        "keyword": kw,
                        "status": "ungrounded",
                        "reason": f"Keyword '{kw}' claimed explicitly present but not found in resume text."
                    })
                    # Transform false positive into accurate negative status rather than dropping keyword observation
                    obs["status"] = "not clearly mentioned"
                    obs["evidence"] = "Not clearly mentioned in the submitted resume."
                    obs["grounding_status"] = "UNGROUNDED_OVERRIDDEN"
                    logger.warning(f"[QualityGate] Overrode false positive keyword: '{kw}' -> not clearly mentioned.")
                else:
                    report.verified_claims_count += 1
                    obs["grounding_status"] = STATUS_SUPPORTED
            else:
                report.verified_claims_count += 1
                obs["grounding_status"] = "ABSENCE_NOTED"

            grounded_obs.append(obs)

        data["keyword_observations"] = grounded_obs

    def _gate_skills_agent(
        self,
        data: Dict[str, Any],
        structured_resume: Dict[str, Any],
        report: QualityGateReport
    ) -> None:
        """Gate categorized skills from Skills Agent, removing ungrounded/hallucinated skills."""
        summary_safe = self.safety_guard.enforce_length(data.get("skills_summary"), LIMIT_SUMMARY, "skills_summary")
        data["skills_summary"] = summary_safe.text

        cat_skills = data.get("categorized_skills", {})
        grounded_cat_skills = {}

        for cat_name, skill_list in cat_skills.items():
            if not isinstance(skill_list, list):
                continue

            grounded_list = []
            for item in skill_list:
                if not isinstance(item, dict):
                    continue

                skill_name = item.get("skill", "")
                evidence = item.get("evidence", "")

                # 1. Deterministic skill presence check
                skill_ver = self.skill_verifier.verify_skill(skill_name, structured_resume)
                if skill_ver.status != SKILL_SUPPORTED:
                    report.quarantined_skills_count += 1
                    report.quarantined_claims_count += 1
                    report.quarantined_claims.append({
                        "source_agent": "skills",
                        "claim_type": "skill",
                        "skill": skill_name,
                        "category": cat_name,
                        "status": "ungrounded",
                        "reason": f"Skill '{skill_name}' does not appear in the submitted resume text."
                    })
                    logger.warning(f"[QualityGate] Quarantined hallucinated skill: '{skill_name}' in category '{cat_name}'")
                    continue

                # 2. Check evidence string (if provided)
                if evidence and evidence != "Mentioned in resume.":
                    ev_safe = self.safety_guard.enforce_length(evidence, LIMIT_EVIDENCE, "skills.evidence")
                    if ev_safe.status == SafetyFieldStatus.INVALID_TOO_LONG:
                        report.length_violations_count += 1
                        report.quarantined_skills_count += 1
                        report.quarantined_claims_count += 1
                        report.quarantined_claims.append({
                            "source_agent": "skills",
                            "claim_type": "skill",
                            "skill": skill_name,
                            "category": cat_name,
                            "field_name": "evidence",
                            "validation_status": SafetyFieldStatus.INVALID_TOO_LONG,
                            "original_length": ev_safe.original_length,
                            "allowed_limit": LIMIT_EVIDENCE,
                            "status": "quarantined_oversized",
                            "reason": f"Skill '{skill_name}' evidence citation exceeds safety limit ({ev_safe.original_length} > {LIMIT_EVIDENCE}). Quarantined.",
                            "safe_excerpt": ev_safe.safe_excerpt
                        })
                        continue

                    ev_res = self.evidence_grounder.verify_evidence(evidence, structured_resume)
                    item["grounding_status"] = ev_res.status
                    if ev_res.status == STATUS_SECTION_MISMATCH:
                        report.section_mismatches_count += 1
                else:
                    item["grounding_status"] = STATUS_SUPPORTED
                    # Clean out synthetic placeholder
                    item["evidence"] = f"Documented in resume clean text."

                report.verified_skills_count += 1
                grounded_list.append(item)

            grounded_cat_skills[cat_name] = grounded_list

        data["categorized_skills"] = grounded_cat_skills

    def _gate_structure_agent(
        self,
        data: Dict[str, Any],
        structured_resume: Dict[str, Any],
        report: QualityGateReport
    ) -> None:
        """Gate structural findings and improvement areas from Structure Agent."""
        # Findings
        findings = data.get("structural_findings", [])
        grounded_findings = []
        for f in findings:
            f_safe = self.safety_guard.enforce_length(f.get("finding"), LIMIT_FINDING, "structure.finding")
            e_safe = self.safety_guard.enforce_length(f.get("evidence"), LIMIT_EVIDENCE, "structure.evidence")
            if f_safe.status == SafetyFieldStatus.INVALID_TOO_LONG or e_safe.status == SafetyFieldStatus.INVALID_TOO_LONG:
                report.length_violations_count += 1
                report.quarantined_claims_count += 1
                violated_field = "finding" if f_safe.status == SafetyFieldStatus.INVALID_TOO_LONG else "evidence"
                orig_len = f_safe.original_length if violated_field == "finding" else e_safe.original_length
                report.quarantined_claims.append({
                    "source_agent": "structure",
                    "claim_type": "structural_finding",
                    "field_name": violated_field,
                    "validation_status": SafetyFieldStatus.INVALID_TOO_LONG,
                    "original_length": orig_len,
                    "allowed_limit": LIMIT_FINDING if violated_field == "finding" else LIMIT_EVIDENCE,
                    "status": "quarantined_oversized",
                    "reason": f"Structural finding {violated_field} exceeds safety limit ({orig_len} chars). Quarantined.",
                    "safe_excerpt": f_safe.safe_excerpt or e_safe.safe_excerpt
                })
                continue

            report.verified_claims_count += 1
            grounded_findings.append(f)
        data["structural_findings"] = grounded_findings

        # Areas for improvement
        improvements = data.get("areas_for_improvement", [])
        grounded_improvements = []
        for i in improvements:
            f_safe = self.safety_guard.enforce_length(i.get("finding"), LIMIT_FINDING, "structure.area_improvement")
            e_safe = self.safety_guard.enforce_length(i.get("evidence"), LIMIT_EVIDENCE, "structure.area_improvement_evidence")
            if f_safe.status == SafetyFieldStatus.INVALID_TOO_LONG or e_safe.status == SafetyFieldStatus.INVALID_TOO_LONG:
                report.length_violations_count += 1
                report.quarantined_claims_count += 1
                violated_field = "finding" if f_safe.status == SafetyFieldStatus.INVALID_TOO_LONG else "evidence"
                orig_len = f_safe.original_length if violated_field == "finding" else e_safe.original_length
                report.quarantined_claims.append({
                    "source_agent": "structure",
                    "claim_type": "area_for_improvement",
                    "field_name": violated_field,
                    "validation_status": SafetyFieldStatus.INVALID_TOO_LONG,
                    "original_length": orig_len,
                    "allowed_limit": LIMIT_FINDING if violated_field == "finding" else LIMIT_EVIDENCE,
                    "status": "quarantined_oversized",
                    "reason": f"Structural improvement area {violated_field} exceeds safety limit ({orig_len} chars). Quarantined.",
                    "safe_excerpt": f_safe.safe_excerpt or e_safe.safe_excerpt
                })
                continue

            report.verified_claims_count += 1
            grounded_improvements.append(i)
        data["areas_for_improvement"] = grounded_improvements

    def _gate_improvement_agent(
        self,
        data: Dict[str, Any],
        structured_resume: Dict[str, Any],
        report: QualityGateReport
    ) -> None:
        """Gate recommendations and bullet guidance from Improvement Agent."""
        # Recommendations (Preserve legitimate advice, enforce bounds, check false factual assertions)
        for r in data.get("recommendations", []):
            rec_safe = self.safety_guard.enforce_length(r.get("recommendation"), LIMIT_RECOMMENDATION, "improvement.recommendation")
            reason_safe = self.safety_guard.enforce_length(r.get("reason"), LIMIT_REASON, "improvement.reason")
            r["recommendation"] = rec_safe.text
            r["reason"] = reason_safe.text
            if rec_safe.truncated or reason_safe.truncated:
                report.length_violations_count += 1

            # Check if recommendation makes an unsupported factual assertion (e.g. asserts candidate has a specific ungrounded metric)
            m_res = self.metric_guard.verify_metrics(rec_safe.text, structured_resume)
            if m_res.status == STATUS_UNGROUNDED_METRIC:
                # Factual claim embedded in recommendation is ungrounded
                r["grounding_note"] = f"Caution: Stated metric {m_res.unsupported_metrics} was not found in original resume."
                report.warnings.append(f"Recommendation contains ungrounded metric: {m_res.unsupported_metrics}")

        # High-leverage bullet guidance
        bullets = data.get("high_leverage_bullet_guidance", [])
        grounded_bullets = []
        for b in bullets:
            sug_safe = self.safety_guard.enforce_length(b.get("suggestion"), LIMIT_SUGGESTION, "bullet_guidance.suggestion")
            b["suggestion"] = sug_safe.text
            curr_ev = b.get("current_bullet_evidence", "")
            if curr_ev:
                ev_safe = self.safety_guard.enforce_length(curr_ev, LIMIT_EVIDENCE, "bullet_guidance.evidence")
                if ev_safe.status == SafetyFieldStatus.INVALID_TOO_LONG:
                    report.length_violations_count += 1
                    report.quarantined_claims_count += 1
                    report.quarantined_claims.append({
                        "source_agent": "improvement",
                        "claim_type": "bullet_guidance",
                        "field_name": "current_bullet_evidence",
                        "validation_status": SafetyFieldStatus.INVALID_TOO_LONG,
                        "original_length": ev_safe.original_length,
                        "allowed_limit": LIMIT_EVIDENCE,
                        "status": "quarantined_oversized",
                        "reason": f"Bullet guidance evidence exceeds safety limit ({ev_safe.original_length} > {LIMIT_EVIDENCE}). Quarantined.",
                        "safe_excerpt": ev_safe.safe_excerpt
                    })
                    continue

                ev_res = self.evidence_grounder.verify_evidence(curr_ev, structured_resume)
                b["evidence_grounding"] = ev_res.status
            grounded_bullets.append(b)

        # Validate bullet rewrites for metric/technology/outcome grounding and hallucinations
        validated_bullets, quarantine_logs, new_recs = self.improvement_validator.validate_bullet_guidance(
            grounded_bullets,
            structured_resume
        )

        for q in quarantine_logs:
            report.quarantined_claims_count += 1
            report.quarantined_claims.append(q)
            report.warnings.append(
                f"Bullet rewrite contained ungrounded claims ({q.get('status')}): {q.get('reason')}"
            )

        if new_recs:
            if "recommendations" not in data or not isinstance(data["recommendations"], list):
                data["recommendations"] = []
            data["recommendations"].extend(new_recs)
            report.verified_claims_count += len(new_recs)

        data["high_leverage_bullet_guidance"] = validated_bullets
