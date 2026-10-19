import copy
import time
import logging
from concurrent.futures import ThreadPoolExecutor, as_completed
from typing import Dict, Any, Optional, List, Tuple

from config import Config
from utils.logger import scrub_secrets
from services.llm_client import LLMClient, default_llm_client
from services.agents import (
    RecruiterAgent,
    ATSAgent,
    SkillsAgent,
    StructureAgent,
    ImprovementAgent
)
from services.orchestration import (
    ResultAggregator,
    AggregatedRegistry,
    ConsistencyChecker,
    ConsistencyReport,
    ConflictResolver,
    ResolutionResult,
    QualityValidator,
    ValidationResult
)
from services.quality import DocumentEvidenceQualityGate, QualityGateReport
from services.job_description import JDParser, JDMatcher

logger = logging.getLogger(__name__)


class AnalysisOrchestrator:
    """
    Phase 5 Staged Multi-Agent Analysis Orchestrator with Phase 7 JD Intelligence.
    Coordinates execution through a deterministic multi-stage pipeline:
      Stage 1: Independent Agent Analysis (5 specialized domain agents)
      Stage 2: Result Aggregation & Entity Indexing
      Stage 3: Cross-Agent Consistency & Contradiction Detection
      Stage 4: Deterministic Conflict Resolution (Evidence Hierarchy)
      Stage 5: Final Unified Analysis Synthesis
      Stage 6: Quality Validation & Invariant Checking
    """

    def __init__(self):
        # Stage 1 Domain Agents
        self.recruiter_agent = RecruiterAgent()
        self.ats_agent = ATSAgent()
        self.skills_agent = SkillsAgent()
        self.structure_agent = StructureAgent()
        self.improvement_agent = ImprovementAgent()

        self.agents = {
            "recruiter": self.recruiter_agent,
            "ats_keyword": self.ats_agent,
            "skills": self.skills_agent,
            "structure": self.structure_agent,
            "improvement": self.improvement_agent
        }

        # Stage 2-5 Orchestration Engines
        self.aggregator = ResultAggregator()
        self.consistency_checker = ConsistencyChecker()
        self.conflict_resolver = ConflictResolver()
        self.quality_validator = QualityValidator()
        self.quality_gate = DocumentEvidenceQualityGate()

        # Phase 7 Job Description Engines
        self.jd_parser = JDParser()
        self.jd_matcher = JDMatcher()

    def run_orchestrated_analysis(
        self,
        structured_resume: Dict[str, Any],
        target_role: str,
        job_description: str = "",
        client: Optional[LLMClient] = None,
        mock_responses: Optional[Dict[str, str]] = None,
        parallel: bool = True,
        agent_stagger: Optional[float] = None
    ) -> Dict[str, Any]:
        """
        Execute the staged multi-agent analysis pipeline against structured resume data.
        Returns unified, schema-validated combined analysis with complete orchestration metadata.
        """
        active_client = client or default_llm_client
        mock_dict = mock_responses or {}

        # 1. Verify structured input document
        if not structured_resume or not structured_resume.get("success"):
            return {
                "success": False,
                "status": "error",
                "analysis": None,
                "error": "Cannot analyze resume: Document extraction was unsuccessful or empty.",
                "provider": active_client.provider,
                "model": active_client.model
            }

        # 2. Check client configuration
        if not active_client.is_configured() and not mock_dict:
            logger.info("[Orchestrator] LLM is not configured; placing multi-agent engine in standby.")
            return {
                "success": False,
                "status": "standby",
                "analysis": None,
                "error": "LLM_API_KEY is not configured in the environment. AI analysis engine is on standby.",
                "provider": active_client.provider,
                "model": active_client.model
            }

        logger.info(f"[Orchestrator Stage 1] Launching 5 specialized agents for role '{target_role}'")

        # ---------------------------------------------------------------------
        # STAGE 1: INDEPENDENT AGENT EXECUTION
        # ---------------------------------------------------------------------
        agent_results = self._execute_stage1_agents(
            structured_resume=structured_resume,
            target_role=target_role,
            job_description=job_description,
            active_client=active_client,
            mock_dict=mock_dict,
            parallel=parallel,
            agent_stagger=agent_stagger
        )

        successful_agents = [k for k, v in agent_results.items() if v.get("success")]
        failed_agents = [k for k, v in agent_results.items() if not v.get("success")]

        if not successful_agents:
            error_details = []
            sanitized_agent_results = {}
            sanitized_agent_errors = {}
            for k, v in agent_results.items():
                disp = "ATS" if k == "ats_keyword" else k.capitalize()
                raw_e = v.get("error") or "Unknown error"
                clean_e = scrub_secrets(raw_e, active_client.api_key)
                sanitized_v = copy.deepcopy(v)
                sanitized_v["error"] = clean_e
                if "data" in sanitized_v and sanitized_v["data"]:
                    sanitized_v["data"] = None
                sanitized_agent_results[k] = sanitized_v
                sanitized_agent_errors[k] = clean_e
                error_details.append(f"{disp} ({clean_e})")

            joined = "; ".join(error_details)
            summary_err = f"All specialized agents failed to return valid analysis. Details: {joined}"
            logger.warning(f"[Orchestrator Stage 1] {summary_err}")

            agent_meta = {
                "total_agents": len(self.agents),
                "successful_count": 0,
                "failed_count": len(failed_agents),
                "failed_agents": list(failed_agents),
                "status": "failed"
            }

            return {
                "success": False,
                "status": "failed",
                "analysis": None,
                "error": summary_err,
                "provider": active_client.provider,
                "model": active_client.model,
                "total_agents": len(self.agents),
                "successful_count": 0,
                "failed_count": len(failed_agents),
                "failed_agents": list(failed_agents),
                "agent_metadata": agent_meta,
                "agent_errors": sanitized_agent_errors,
                "agent_results": sanitized_agent_results
            }

        overall_status = "complete" if len(successful_agents) == len(self.agents) else "partial"

        # ---------------------------------------------------------------------
        # PHASE 6: DOCUMENT EVIDENCE & SAFETY QUALITY GATE
        # ---------------------------------------------------------------------
        logger.info("[Orchestrator Phase 6] Applying Document Evidence & Safety Quality Gate.")
        grounded_agent_results, quality_gate_report = self.quality_gate.gate_agent_results(
            agent_results=agent_results,
            structured_resume=structured_resume,
            target_role=target_role
        )

        # ---------------------------------------------------------------------
        # PHASE 7: JOB DESCRIPTION INTELLIGENCE & DETERMINISTIC MATCHER
        # ---------------------------------------------------------------------
        if job_description and str(job_description).strip():
            logger.info("[Orchestrator Phase 7] Running deterministic Job Description Matcher.")
            parsed_jd = self.jd_parser.parse(job_description, target_role=target_role)
            jd_match_analysis = self.jd_matcher.match(
                parsed_jd=parsed_jd,
                structured_resume=structured_resume,
                grounded_agent_results=grounded_agent_results,
                target_role=target_role
            )
        else:
            logger.info("[Orchestrator Phase 7] No Job Description provided; bypassing JD intelligence.")
            jd_match_analysis = {
                "enabled": False,
                "job_metadata": {"role_title": target_role.strip()},
                "match_summary": {
                    "total_requirements": 0,
                    "explicit_matches": 0,
                    "potential_matches": 0,
                    "not_clearly_mentioned": 0,
                    "match_percentage": 0.0
                },
                "requirements_matrix": [],
                "high_priority_gaps": [],
                "audit_metadata": {"status": "bypassed_no_jd_provided"}
            }

        # ---------------------------------------------------------------------
        # STAGE 2: RESULT AGGREGATION & ENTITY INDEXING
        # ---------------------------------------------------------------------
        logger.info("[Orchestrator Stage 2] Aggregating grounded multi-agent results into normalized registry.")
        registry = self.aggregator.aggregate(
            agent_results=grounded_agent_results,
            structured_resume=structured_resume,
            target_role=target_role
        )

        # ---------------------------------------------------------------------
        # STAGE 3: CROSS-AGENT CONSISTENCY CHECK
        # ---------------------------------------------------------------------
        logger.info("[Orchestrator Stage 3] Evaluating cross-agent consistency and contradictions.")
        consistency_report = self.consistency_checker.check_consistency(registry)

        # ---------------------------------------------------------------------
        # STAGE 4: DETERMINISTIC CONFLICT RESOLUTION
        # ---------------------------------------------------------------------
        logger.info("[Orchestrator Stage 4] Resolving detected contradictions and deduplicating advice.")
        resolution_result = self.conflict_resolver.resolve_conflicts(registry, consistency_report)

        # ---------------------------------------------------------------------
        # STAGE 5: FINAL UNIFIED ANALYSIS SYNTHESIS
        # ---------------------------------------------------------------------
        logger.info("[Orchestrator Stage 5] Synthesizing unified analysis object.")
        combined_analysis = self._synthesize_combined_analysis(
            registry=registry,
            resolution_result=resolution_result,
            consistency_report=consistency_report,
            overall_status=overall_status,
            quality_gate_report=quality_gate_report,
            jd_match_analysis=jd_match_analysis
        )

        # ---------------------------------------------------------------------
        # STAGE 6: QUALITY VALIDATION & INVARIANT CHECKING
        # ---------------------------------------------------------------------
        logger.info("[Orchestrator Stage 6] Performing quality validation on unified output.")
        val_result = self.quality_validator.validate_unified_analysis(combined_analysis, overall_status)
        combined_analysis["orchestration_metadata"]["quality_status"] = val_result.quality_status
        if val_result.warnings:
            for w in val_result.warnings:
                if w not in combined_analysis["orchestration_metadata"]["warnings"]:
                    combined_analysis["orchestration_metadata"]["warnings"].append(w)

        return {
            "success": True,
            "status": "complete",
            "analysis": combined_analysis,
            "error": None if not failed_agents else f"Partial analysis: {len(failed_agents)} agent(s) unavailable.",
            "provider": active_client.provider,
            "model": active_client.model
        }

    def _execute_stage1_agents(
        self,
        structured_resume: Dict[str, Any],
        target_role: str,
        job_description: str,
        active_client: LLMClient,
        mock_dict: Dict[str, str],
        parallel: bool,
        agent_stagger: Optional[float] = None
    ) -> Dict[str, Any]:
        """Execute Stage 1 independent agent analysis with per-agent failure isolation."""
        agent_results = {}

        def _execute_single_agent(agent_key: str):
            agent = self.agents[agent_key]
            mock_payload = mock_dict.get(agent_key) or mock_dict.get(agent.name)
            display_name = "ATS" if agent_key == "ats_keyword" else agent_key.capitalize()
            try:
                res = agent.analyze(
                    structured_resume=structured_resume,
                    target_role=target_role,
                    job_description=job_description,
                    client=active_client,
                    mock_response=mock_payload
                )
                if not res.get("success"):
                    base_err = res.get("error", "Execution failed.")
                    clean_err = scrub_secrets(base_err, active_client.api_key)
                    if "unavailable" not in clean_err.lower():
                        res["error"] = f"{display_name} analysis temporarily unavailable: {clean_err}"
                    else:
                        res["error"] = clean_err
                return agent_key, res
            except Exception as e:
                safe_err = scrub_secrets(str(e), active_client.api_key)
                logger.error(f"[Orchestrator Stage 1] Unhandled exception in {agent_key} Agent: {safe_err}")
                return agent_key, {
                    "agent": agent.name,
                    "success": False,
                    "status": "failed",
                    "data": None,
                    "error": f"{display_name} analysis temporarily unavailable: {safe_err}",
                    "model": active_client.model
                }

        is_huggingface = active_client.provider in ("huggingface", "hf", "hugging_face")

        # Determine stagger delay
        if agent_stagger is not None:
            actual_stagger = agent_stagger
        elif mock_dict or getattr(Config, 'TESTING', False):
            actual_stagger = 0.0
        else:
            actual_stagger = getattr(Config, 'LLM_AGENT_STAGGER_SECONDS', 2.0)

        # Provider-aware execution strategy:
        # Hugging Face Router free endpoints cannot handle 5 concurrent 32B model requests;
        # execute controlled sequential analysis with configurable pacing.
        if is_huggingface or not parallel:
            for idx, key in enumerate(self.agents):
                if idx > 0 and actual_stagger > 0:
                    logger.info(f"[Orchestrator Stage 1] Pacing next agent ({key}) by {actual_stagger}s for Hugging Face reliability.")
                    time.sleep(actual_stagger)
                _, res = _execute_single_agent(key)
                agent_results[key] = res
        elif parallel and not mock_dict:
            # Preserve existing ThreadPoolExecutor behavior for other providers (e.g., Gemini or custom endpoints)
            with ThreadPoolExecutor(max_workers=2) as executor:
                future_map = {}
                for key in self.agents:
                    future_map[executor.submit(_execute_single_agent, key)] = key
                    time.sleep(0.3)
                for future in as_completed(future_map):
                    key, res = future.result()
                    agent_results[key] = res
        else:
            for key in self.agents:
                _, res = _execute_single_agent(key)
                agent_results[key] = res

        return agent_results

    def _synthesize_combined_analysis(
        self,
        registry: AggregatedRegistry,
        resolution_result: ResolutionResult,
        consistency_report: ConsistencyReport,
        overall_status: str,
        quality_gate_report: Optional[QualityGateReport] = None,
        jd_match_analysis: Optional[Dict[str, Any]] = None
    ) -> Dict[str, Any]:
        """
        Synthesize Stage 4 resolved data, Stage 2 aggregated records, and Phase 7 JD Match Analysis
        into a coherent, backwards-compatible, UI-ready analysis object.
        """
        # 1. Resume Overview
        recruiter_succeeded = "recruiter" in registry.successful_agents
        positioning_summary = registry.positioning_summary if recruiter_succeeded else "Recruiter analysis unavailable."
        if not positioning_summary:
            positioning_summary = f"Multi-agent career evaluation conducted for {registry.target_role}."

        sections_present = resolution_result.resolved_sections.get("present", [])
        sections_missing = resolution_result.resolved_sections.get("missing", [])

        resume_overview = {
            "summary": positioning_summary,
            "sections_present": sections_present,
            "sections_missing": sections_missing
        }

        # 2. Strengths
        strengths = [
            {
                "finding": f["finding"],
                "evidence": f["evidence"],
                "source_section": f["source_section"]
            }
            for f in resolution_result.resolved_findings
            if f.get("type") == "strength"
        ]

        # 3. Areas for Improvement (Combined structural improvements + recruiter concerns)
        areas_for_improvement = [
            {
                "finding": f["finding"],
                "evidence": f["evidence"],
                "source_section": f["source_section"]
            }
            for f in resolution_result.resolved_findings
            if f.get("type") in ["area_for_improvement", "concern"]
        ]

        # Recruiter concerns domain key
        recruiter_concerns = [
            {
                "finding": f["finding"],
                "evidence": f["evidence"],
                "source_section": f["source_section"]
            }
            for f in resolution_result.resolved_findings
            if f.get("type") == "concern"
        ]

        # 4. Keyword Observations
        keyword_observations = resolution_result.resolved_keywords

        # 5. Recommendations (Arbitrated and deduplicated)
        recommendations = [
            {
                "recommendation": r["recommendation"],
                "reason": r.get("reason", ""),
                "source_section": r.get("source_section", "general"),
                "target_section": r.get("target_section", "general")
            }
            for r in resolution_result.resolved_recommendations
        ]

        # 6. Specialized Domain Keys
        categorized_skills = resolution_result.resolved_skills
        skills_succeeded = "skills" in registry.successful_agents
        skills_summary = registry.skills_summary if skills_succeeded else "Skills analysis unavailable."

        structural_findings = [
            {
                "finding": f["finding"],
                "evidence": f["evidence"],
                "source_section": f["source_section"]
            }
            for f in resolution_result.resolved_findings
            if f.get("type") == "structural_finding"
        ]

        bullet_guidance = registry.bullet_guidance
        match_observations = registry.match_observations

        # 7. Orchestration Metadata
        resolved_count = len([
            r for r in resolution_result.resolutions_log
            if r.get("action") in ["transformed", "reconciled", "deduplicated"]
        ])

        gate_dict = quality_gate_report.to_dict() if quality_gate_report else {}
        gate_warnings = quality_gate_report.warnings if quality_gate_report else []
        combined_warnings = list(dict.fromkeys(resolution_result.warnings + gate_warnings))

        active_jd = jd_match_analysis or {
            "enabled": False,
            "job_metadata": {"role_title": registry.target_role.strip()},
            "match_summary": {
                "total_requirements": 0,
                "explicit_matches": 0,
                "potential_matches": 0,
                "not_clearly_mentioned": 0,
                "match_percentage": 0.0
            },
            "requirements_matrix": [],
            "high_priority_gaps": [],
            "audit_metadata": {"status": "bypassed_no_jd_provided"}
        }

        orchestration_metadata = {
            "stages_completed": [
                "stage_1_independent_analysis",
                "stage_2_result_aggregation",
                "stage_3_consistency_check",
                "stage_4_conflict_resolution",
                "stage_5_final_synthesis",
                "stage_6_quality_validation"
            ],
            "overall_status": overall_status,
            "successful_agents": registry.successful_agents,
            "failed_agents": registry.failed_agents,
            "contradictions_detected": len(consistency_report.contradictions),
            "contradictions_resolved": resolved_count,
            "duplicates_removed": len(consistency_report.duplicates),
            "warnings": combined_warnings,
            "quality_status": "pending",
            "resolutions_log": resolution_result.resolutions_log,
            "phase6_quality_gate": gate_dict,
            "phase7_jd_intelligence": {
                "enabled": active_jd.get("enabled", False),
                "total_requirements": active_jd.get("match_summary", {}).get("total_requirements", 0),
                "explicit_matches": active_jd.get("match_summary", {}).get("explicit_matches", 0)
            }
        }

        # 8. Individual Agent Payloads for View Modals / Inspector
        agent_results = registry.agent_results
        recruiter_res = agent_results.get("recruiter", {})
        ats_res = agent_results.get("ats_keyword", {})
        skills_res = agent_results.get("skills", {})
        structure_res = agent_results.get("structure", {})
        improvement_res = agent_results.get("improvement", {})

        combined_analysis = {
            # Unified Backwards-Compatible Keys
            "resume_overview": resume_overview,
            "strengths": strengths,
            "areas_for_improvement": areas_for_improvement,
            "keyword_observations": keyword_observations,
            "recommendations": recommendations,

            # Specialized Domain Keys
            "recruiter_concerns": recruiter_concerns,
            "categorized_skills": categorized_skills,
            "skills_summary": skills_summary,
            "structural_findings": structural_findings,
            "high_leverage_bullet_guidance": bullet_guidance,
            "match_observations": match_observations,

            # Phase 7 Job Description Intelligence
            "jd_match_analysis": active_jd,

            # Agent Execution Metadata & Individual Results
            "agents": {
                "recruiter": recruiter_res,
                "ats": ats_res,
                "ats_keyword": ats_res,
                "skills": skills_res,
                "structure": structure_res,
                "improvement": improvement_res
            },
            "agent_metadata": {
                "total_agents": len(self.agents),
                "successful_count": len(registry.successful_agents),
                "failed_count": len(registry.failed_agents),
                "failed_agents": registry.failed_agents,
                "status": overall_status
            },

            # Phase 5 Orchestration Metadata
            "orchestration_metadata": orchestration_metadata
        }

        return combined_analysis


# Default module-level orchestrator singleton
default_orchestrator = AnalysisOrchestrator()


def analyze_with_orchestrator(
    structured_resume: Dict[str, Any],
    target_role: str,
    job_description: str = "",
    client: Optional[LLMClient] = None,
    mock_responses: Optional[Dict[str, str]] = None
) -> Dict[str, Any]:
    """Convenience functional interface invoking the default AnalysisOrchestrator."""
    return default_orchestrator.run_orchestrated_analysis(
        structured_resume=structured_resume,
        target_role=target_role,
        job_description=job_description,
        client=client,
        mock_responses=mock_responses
    )
