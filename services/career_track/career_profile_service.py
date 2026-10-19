"""
Career Profile Service for ResumeAI Career Track.
Synthesizes candidate profile grounded strictly in resume evidence.
Adheres strictly to the rule:
- Never claim the user knows a technology unless the resume supports it.
- Grounded strengths with exact source section and text.
"""

from typing import Dict, Any, List, Optional
from services.career_track.models import (
    CareerProfile,
    SkillProfile,
    SkillGap,
    SkillItem,
    EvidenceCategory
)
from services.career_track.role_benchmarks import get_role_benchmark


class CareerProfileService:
    """
    Builds the CareerProfile representation grounded strictly in documented facts.
    """

    @staticmethod
    def build_profile(
        submission_id: str,
        target_role: str,
        skill_profile: SkillProfile,
        skill_gaps: List[SkillGap],
        structured_resume: Dict[str, Any],
        experience_summary: str = ""
    ) -> CareerProfile:
        """
        Construct a grounded CareerProfile.
        """
        detected_names = [s.name for s in skill_profile.detected_skills]

        # 1. Grounded Strengths: only skills with evidence from resume
        strengths: List[Dict[str, Any]] = []
        for s in skill_profile.detected_skills:
            strengths.append({
                "skill": s.name,
                "evidence": s.evidence or f"Mentioned in {s.source_section} section",
                "source_section": s.source_section,
                "status": "Demonstrated in resume"
            })

        # 2. Missing or Weakly Demonstrated Areas: from skill_gaps that are not demonstrated
        missing_areas: List[Dict[str, Any]] = []
        for gap in skill_gaps:
            if gap.status != "Demonstrated":
                missing_areas.append({
                    "skill": gap.skill_name,
                    "evidence_category": gap.evidence_category,
                    "priority": gap.priority_tier,
                    "reason": gap.why_it_matters
                })

        # 3. Formulate beginner-friendly current profile summary
        role_label = target_role or "Software Professional"
        role_lower = role_label.lower()
        if "data" in role_lower or "ml" in role_lower or "ai" in role_lower:
            next_action = "expand into statistical modeling, machine learning pipelines, and validated analytical projects."
        elif "frontend" in role_lower or "react" in role_lower or "web" in role_lower:
            next_action = "expand into component architecture, state management, and modern responsive projects."
        elif "backend" in role_lower or "server" in role_lower:
            next_action = "expand into scalable server architecture, relational schema design, and secure API services."
        else:
            next_action = f"expand into relational databases, API integrations, and practical {role_label} projects."

        if not detected_names:
            summary = (
                f"Your resume does not yet show clearly documented technical tools or projects "
                f"for the {role_label} path. Focus on establishing core programming foundations."
            )
            exp_level = "Beginner / Emerging"
        elif len(detected_names) <= 3:
            skills_str = ", ".join(detected_names[:3])
            summary = (
                f"Your resume currently shows foundational exposure to {skills_str}. "
                f"To qualify for {role_label} roles, {next_action}"
            )
            exp_level = "Foundational / Junior"
        else:
            top_skills = ", ".join(detected_names[:5])
            summary = (
                f"Your resume demonstrates documented hands-on exposure to {top_skills}. "
                f"Your next growth priority is bridging key gaps for {role_label} roles."
            )
            exp_level = "Intermediate / Demonstrating Experience"


        return CareerProfile(
            submission_id=submission_id,
            target_role=target_role,
            current_profile_summary=summary,
            experience_level=exp_level,
            current_strengths=strengths,
            missing_or_weak_areas=missing_areas
        )
