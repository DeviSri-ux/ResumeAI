"""
Deterministic Skill Gap Engine for ResumeAI Career Track.
Analyzes candidate's demonstrated skills against target role benchmarks
and optional job description requirements.
Enforces strict evidence categories:
- FOUND IN RESUME
- REQUIRED BY JOB DESCRIPTION
- NOT CLEARLY MENTIONED
- RECOMMENDED NEXT
- OPTIONAL
"""

import uuid
from typing import List, Dict, Any, Optional, Set
from services.career_track.models import (
    SkillGap,
    SkillProfile,
    SkillItem,
    EvidenceCategory,
    PriorityTier
)
from services.career_track.role_benchmarks import get_role_benchmark
from services.career_track.priority_engine import PriorityEngine


class SkillGapEngine:
    """
    Deterministic engine that maps candidate skills to role benchmarks
    and JD requirements, producing structured, actionable gaps.
    """

    def __init__(self):
        self.priority_engine = PriorityEngine()

    def analyze_gaps(
        self,
        submission_id: str,
        skill_profile: SkillProfile,
        target_role: str,
        jd_required_skills: Optional[List[str]] = None,
        jd_preferred_skills: Optional[List[str]] = None
    ) -> List[SkillGap]:
        """
        Compare demonstrated candidate skills against target role and JD expectations.
        Returns a list of structured SkillGap items.
        """
        benchmark = get_role_benchmark(target_role)
        jd_required = set(s.strip().lower() for s in (jd_required_skills or []))
        jd_preferred = set(s.strip().lower() for s in (jd_preferred_skills or []))

        # Index demonstrated skills from resume
        demonstrated_skill_map: Dict[str, SkillItem] = {}
        for skill_item in skill_profile.detected_skills:
            demonstrated_skill_map[skill_item.name.strip().lower()] = skill_item

        gaps: List[SkillGap] = []
        processed_skill_names: Set[str] = set()

        # Combine all role target competencies
        core_foundations = benchmark.get("core_foundations", [])
        data_tech = benchmark.get("data_technologies", [])
        frontend_tech = benchmark.get("frontend_technologies", [])
        backend_tech = benchmark.get("backend_technologies", [])
        db_tech = benchmark.get("database_technologies", [])
        tools = benchmark.get("tools", [])
        skill_details_map = benchmark.get("skill_details", {})

        all_target_skills: List[str] = []
        # Add JD required skills first
        for s in (jd_required_skills or []):
            if s and s.strip() not in all_target_skills:
                all_target_skills.append(s.strip())

        # Then add benchmark skills
        for cat in [core_foundations, data_tech, db_tech, backend_tech, frontend_tech, tools]:
            for s in cat:
                if s not in all_target_skills:
                    all_target_skills.append(s)

        for skill_name in all_target_skills:
            norm_name = skill_name.strip().lower()
            if norm_name in processed_skill_names:
                continue
            processed_skill_names.add(norm_name)

            # Check if demonstrated in resume
            is_demonstrated = False
            resume_item: Optional[SkillItem] = None
            for demonstrated_key, item in demonstrated_skill_map.items():
                if demonstrated_key == norm_name or norm_name in demonstrated_key or demonstrated_key in norm_name:
                    is_demonstrated = True
                    resume_item = item
                    break

            is_jd_req = (norm_name in jd_required)
            is_jd_pref = (norm_name in jd_preferred)
            is_core = any(norm_name == c.lower() for c in core_foundations)
            is_data = any(norm_name == dt.lower() for dt in data_tech)
            is_frontend = any(norm_name == f.lower() for f in frontend_tech)
            is_backend = any(norm_name == b.lower() for b in backend_tech)
            is_db = any(norm_name == d.lower() for d in db_tech)
            is_tool = any(norm_name == t.lower() for t in tools)

            # 1. Determine Evidence Category
            if is_demonstrated:
                cat_label = EvidenceCategory.FOUND_IN_RESUME.value
                status_str = "Demonstrated"
            elif is_jd_req:
                cat_label = EvidenceCategory.REQUIRED_BY_JOB_DESCRIPTION.value
                status_str = "Not clearly demonstrated"
            elif is_core or is_data or is_db or is_backend:
                cat_label = EvidenceCategory.RECOMMENDED_NEXT.value
                status_str = "Not clearly demonstrated"
            elif is_tool or is_jd_pref:
                cat_label = EvidenceCategory.OPTIONAL.value
                status_str = "Not clearly demonstrated"
            else:

                cat_label = EvidenceCategory.NOT_CLEARLY_MENTIONED.value
                status_str = "Not clearly demonstrated"

            # 2. Determine Priority Tier and Reason
            priority_tier, priority_reason = self.priority_engine.assign_priority(
                skill_name=skill_name,
                is_in_resume=is_demonstrated,
                is_required_by_jd=is_jd_req,
                is_core_foundation=is_core,
                is_frontend_core=is_frontend,
                is_backend_core=is_backend,
                is_database_core=is_db,
                target_role=target_role
            )

            # Determine Competency Category
            if is_core:
                req_category = "Essential Technical Foundation"
            elif is_data or is_db or is_backend or is_frontend:
                req_category = "Core Target-Role Competency"
            elif is_tool:
                req_category = "Tooling & Deployment Capability"
            elif is_jd_req:
                req_category = "Job Description Mandatory Skill"
            else:
                req_category = "Supporting Technical Skill"

            # Distinguish claimed vs practical evidence
            refined_resume_evidence = None
            if resume_item:
                sec = (resume_item.source_section or "").lower()
                if sec in ("experience", "projects", "work_experience"):
                    refined_resume_evidence = f"[Practical Exposure in {sec.title()}] {resume_item.evidence}"
                else:
                    refined_resume_evidence = f"[Declared in Skills List] {resume_item.evidence}"

            # 3. Retrieve or synthesize learning details
            details = skill_details_map.get(skill_name, {})
            why_text = details.get(
                "why",
                f"Required {req_category.lower()} for {target_role} roles."
            )
            learn_text = details.get(
                "learn",
                f"Core syntax, lifecycle, standard APIs, and practical architectural patterns of {skill_name}."
            )
            practice_text = details.get(
                "practice",
                f"Build a focused mini-exercise or component applying {skill_name} in an end-to-end workflow."
            )
            resume_rule = details.get(
                "resume_rule",
                f"Add {skill_name} to your resume only after genuinely building, testing, and being able to explain a working implementation."
            )

            gap_item = SkillGap(
                id=f"gap-{uuid.uuid4().hex[:10]}",
                submission_id=submission_id,
                skill_name=skill_name,
                status=status_str,
                evidence_category=cat_label,
                why_it_matters=f"{req_category}: {why_text}",
                what_to_learn=learn_text,
                what_to_practice=practice_text,
                what_to_add_to_resume=resume_rule,
                priority_tier=priority_tier,
                priority_reason=priority_reason,
                resume_evidence=refined_resume_evidence,
                jd_evidence=f"Required in target job description: '{skill_name}'" if is_jd_req else None
            )
            gaps.append(gap_item)

        # Sort gaps: DO FIRST first, then DO NEXT, then LATER
        order = {PriorityTier.DO_FIRST.value: 1, PriorityTier.DO_NEXT.value: 2, PriorityTier.LATER.value: 3}
        gaps.sort(key=lambda g: order.get(g.priority_tier, 99))
        return gaps
