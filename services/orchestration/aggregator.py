import logging
from typing import Dict, Any, List, Optional
from dataclasses import dataclass, field

logger = logging.getLogger(__name__)


@dataclass
class AggregatedRegistry:
    """
    Stage 2 Normalized Internal Registry.
    Consolidates raw outputs from successful Stage 1 agents into an indexed,
    traceable data structure for cross-agent evaluation.
    """
    agent_results: Dict[str, Any] = field(default_factory=dict)
    successful_agents: List[str] = field(default_factory=list)
    failed_agents: List[str] = field(default_factory=list)

    # Normalized Domain Indices
    skill_index: Dict[str, Dict[str, Any]] = field(default_factory=dict)
    keyword_index: Dict[str, Dict[str, Any]] = field(default_factory=dict)
    section_index: Dict[str, Any] = field(default_factory=lambda: {"present": [], "missing": [], "source_agent": "structure"})

    # Traceable Finding & Recommendation Pools
    recommendation_pool: List[Dict[str, Any]] = field(default_factory=list)
    finding_pool: List[Dict[str, Any]] = field(default_factory=list)

    # Domain Specific Secondary Artifacts
    categorized_skills: Dict[str, List[Dict[str, Any]]] = field(default_factory=dict)
    bullet_guidance: List[Dict[str, Any]] = field(default_factory=list)
    match_observations: List[Dict[str, Any]] = field(default_factory=list)

    # Narrative Summaries
    positioning_summary: str = ""
    skills_summary: str = ""

    # Raw structured resume sections for ground truth checks
    resume_sections: Dict[str, str] = field(default_factory=dict)
    target_role: str = ""
    jd_match_analysis: Dict[str, Any] = field(default_factory=dict)


class ResultAggregator:
    """
    Stage 2 Result Aggregation Engine.
    Builds a normalized, queryable registry from independent Stage 1 agent results.
    Preserves exact evidence and traceability without generating synthetic claims.
    """

    def aggregate(
        self,
        agent_results: Dict[str, Any],
        structured_resume: Dict[str, Any],
        target_role: str
    ) -> AggregatedRegistry:
        """
        Aggregate and index outputs from all available Stage 1 agent executions.
        """
        registry = AggregatedRegistry()
        registry.agent_results = agent_results
        registry.target_role = target_role

        # Store resume ground truth sections (lowercased keys)
        raw_sections = (structured_resume or {}).get("sections", {})
        registry.resume_sections = {k.lower().strip(): v for k, v in raw_sections.items() if v}

        # Identify successful and failed agents
        for agent_name, res in agent_results.items():
            if res.get("success"):
                registry.successful_agents.append(agent_name)
            else:
                registry.failed_agents.append(agent_name)

        logger.info(
            f"[Stage 2 Aggregation] Aggregating results. "
            f"Successful: {registry.successful_agents}, Failed: {registry.failed_agents}"
        )

        # 1. Aggregate ATS / Keyword Agent
        ats_res = agent_results.get("ats_keyword", {})
        if ats_res.get("success") and ats_res.get("data"):
            self._aggregate_ats_agent(ats_res["data"], registry)

        # 2. Aggregate Skills Agent
        skills_res = agent_results.get("skills", {})
        if skills_res.get("success") and skills_res.get("data"):
            self._aggregate_skills_agent(skills_res["data"], registry)

        # 3. Aggregate Structure Agent
        structure_res = agent_results.get("structure", {})
        if structure_res.get("success") and structure_res.get("data"):
            self._aggregate_structure_agent(structure_res["data"], registry)

        # 4. Aggregate Recruiter Agent
        recruiter_res = agent_results.get("recruiter", {})
        if recruiter_res.get("success") and recruiter_res.get("data"):
            self._aggregate_recruiter_agent(recruiter_res["data"], registry)

        # 5. Aggregate Improvement Agent
        improvement_res = agent_results.get("improvement", {})
        if improvement_res.get("success") and improvement_res.get("data"):
            self._aggregate_improvement_agent(improvement_res["data"], registry)

        return registry

    def _aggregate_ats_agent(self, data: Dict[str, Any], registry: AggregatedRegistry) -> None:
        """Index keywords and match observations from ATS Agent."""
        keywords = data.get("keyword_observations", [])
        for kw_item in keywords:
            if not isinstance(kw_item, dict):
                continue
            kw_name = str(kw_item.get("keyword", "")).strip()
            if not kw_name:
                continue

            status = str(kw_item.get("status", "")).strip().lower()
            norm_status = "explicitly present" if "present" in status or "explicit" in status else "not clearly mentioned"
            evidence = str(kw_item.get("evidence", "")).strip()
            source_section = str(kw_item.get("source_section", "skills")).strip().lower()

            key = kw_name.lower()
            registry.keyword_index[key] = {
                "keyword": kw_name,
                "status": norm_status,
                "evidence": evidence,
                "source_section": source_section,
                "source_agent": "ats_keyword"
            }

            # If explicitly present with evidence, index into skill_index as well
            if norm_status == "explicitly present":
                if key not in registry.skill_index:
                    registry.skill_index[key] = {
                        "skill": kw_name,
                        "evidence": evidence,
                        "source_section": source_section,
                        "source_agent": "ats_keyword",
                        "category": "technical_keywords",
                        "status": "explicitly present"
                    }

        matches = data.get("match_observations", [])
        if isinstance(matches, list):
            registry.match_observations = [m for m in matches if isinstance(m, dict)]

    def _aggregate_skills_agent(self, data: Dict[str, Any], registry: AggregatedRegistry) -> None:
        """Index verified skills and taxonomies from Skills Agent."""
        cat_skills = data.get("categorized_skills", {})
        if isinstance(cat_skills, dict):
            registry.categorized_skills = cat_skills
            for cat_name, skill_list in cat_skills.items():
                if not isinstance(skill_list, list):
                    continue
                for item in skill_list:
                    if not isinstance(item, dict):
                        continue
                    skill_name = str(item.get("skill", "")).strip()
                    if not skill_name:
                        continue
                    key = skill_name.lower()
                    evidence = str(item.get("evidence", "")).strip()
                    source_section = str(item.get("source_section", "skills")).strip().lower()

                    registry.skill_index[key] = {
                        "skill": skill_name,
                        "evidence": evidence,
                        "source_section": source_section,
                        "source_agent": "skills",
                        "category": cat_name,
                        "status": "explicitly present"
                    }

        registry.skills_summary = str(data.get("skills_summary", "")).strip()

    def _aggregate_structure_agent(self, data: Dict[str, Any], registry: AggregatedRegistry) -> None:
        """Index section structure and structural findings from Structure Agent."""
        sec_pres = [str(s).lower().strip() for s in data.get("sections_present", []) if str(s).strip()]
        sec_miss = [str(s).lower().strip() for s in data.get("sections_missing", []) if str(s).strip()]

        registry.section_index = {
            "present": sec_pres,
            "missing": sec_miss,
            "source_agent": "structure"
        }

        # Index structural findings
        for f in data.get("structural_findings", []):
            if isinstance(f, dict) and f.get("finding"):
                registry.finding_pool.append({
                    "id": f"finding_structure_{len(registry.finding_pool)}",
                    "finding": str(f["finding"]).strip(),
                    "evidence": str(f.get("evidence", "")).strip(),
                    "source_section": str(f.get("source_section", "overall_structure")).strip(),
                    "source_agent": "structure",
                    "type": "structural_finding"
                })

        # Index areas for improvement from structure
        for f in data.get("areas_for_improvement", []):
            if isinstance(f, dict) and f.get("finding"):
                registry.finding_pool.append({
                    "id": f"finding_improvement_{len(registry.finding_pool)}",
                    "finding": str(f["finding"]).strip(),
                    "evidence": str(f.get("evidence", "")).strip(),
                    "source_section": str(f.get("source_section", "overall_structure")).strip(),
                    "source_agent": "structure",
                    "type": "area_for_improvement"
                })

    def _aggregate_recruiter_agent(self, data: Dict[str, Any], registry: AggregatedRegistry) -> None:
        """Index strengths, concerns, and positioning from Recruiter Agent."""
        registry.positioning_summary = str(data.get("positioning_summary", "")).strip()

        # Strengths
        for s in data.get("strengths", []):
            if isinstance(s, dict) and s.get("finding"):
                registry.finding_pool.append({
                    "id": f"finding_strength_{len(registry.finding_pool)}",
                    "finding": str(s["finding"]).strip(),
                    "evidence": str(s.get("evidence", "")).strip(),
                    "source_section": str(s.get("source_section", "experience")).strip(),
                    "source_agent": "recruiter",
                    "type": "strength"
                })

        # Concerns
        for c in data.get("concerns", []):
            if isinstance(c, dict) and c.get("finding"):
                registry.finding_pool.append({
                    "id": f"finding_concern_{len(registry.finding_pool)}",
                    "finding": str(c["finding"]).strip(),
                    "evidence": str(c.get("evidence", "")).strip(),
                    "source_section": str(c.get("source_section", "general")).strip(),
                    "source_agent": "recruiter",
                    "type": "concern"
                })

        # Recruiter Recommendations
        for r in data.get("recommendations", []):
            if isinstance(r, dict) and r.get("recommendation"):
                registry.recommendation_pool.append({
                    "id": f"rec_recruiter_{len(registry.recommendation_pool)}",
                    "recommendation": str(r["recommendation"]).strip(),
                    "reason": str(r.get("reason", "")).strip(),
                    "source_section": str(r.get("source_section", "general")).strip(),
                    "target_section": str(r.get("source_section", "general")).strip(),
                    "source_agent": "recruiter",
                    "raw_item": r
                })

    def _aggregate_improvement_agent(self, data: Dict[str, Any], registry: AggregatedRegistry) -> None:
        """Index actionable recommendations and bullet guidance from Improvement Agent."""
        for r in data.get("recommendations", []):
            if isinstance(r, dict) and r.get("recommendation"):
                registry.recommendation_pool.append({
                    "id": f"rec_improvement_{len(registry.recommendation_pool)}",
                    "recommendation": str(r["recommendation"]).strip(),
                    "reason": str(r.get("reason", "")).strip(),
                    "source_section": str(r.get("target_section", "experience")).strip(),
                    "target_section": str(r.get("target_section", "experience")).strip(),
                    "source_agent": "improvement",
                    "raw_item": r
                })

        bullets = data.get("high_leverage_bullet_guidance", [])
        if isinstance(bullets, list):
            registry.bullet_guidance = [b for b in bullets if isinstance(b, dict)]
