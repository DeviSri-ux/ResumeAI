"""
Deterministic Priority Engine for ResumeAI Career Track.
Assigns explainable priorities:
- DO FIRST: High-impact missing skills or critical resume gaps
- DO NEXT: Important secondary competencies
- LATER: Useful extensions and advanced concepts
Never presents unexplained scores.
"""

from typing import Tuple
from services.career_track.models import PriorityTier, EvidenceCategory


class PriorityEngine:
    """
    Deterministic rule-based priority engine.
    Ensures users are never overwhelmed with 20 recommendations at once.
    """

    @staticmethod
    def assign_priority(
        skill_name: str,
        is_in_resume: bool,
        is_required_by_jd: bool,
        is_core_foundation: bool,
        is_frontend_core: bool = False,
        is_backend_core: bool = False,
        is_database_core: bool = False,
        target_role: str = ""
    ) -> Tuple[str, str]:
        """
        Determines the priority tier and transparent explanation for a skill.
        Returns: (priority_tier: str, reason: str)
        """
        clean_skill = skill_name.strip()
        role_label = target_role or "your target role"

        # If already demonstrated in resume
        if is_in_resume:
            return (
                PriorityTier.LATER.value,
                f"You have already demonstrated {clean_skill} in your resume. Focus on deepening real-world application."
            )

        # 1. DO FIRST conditions
        if is_required_by_jd:
            return (
                PriorityTier.DO_FIRST.value,
                f"Required directly by the target job description for {role_label}. Mastering this closes your most immediate qualification gap."
            )

        if is_database_core:
            return (
                PriorityTier.DO_FIRST.value,
                f"Learn {clean_skill} first because database knowledge is directly required for {role_label} and not demonstrated in your resume."
            )

        if is_core_foundation:
            return (
                PriorityTier.DO_FIRST.value,
                f"Foundational requirement for {role_label}. Building blocks must be solid before advancing to frameworks."
            )

        # 2. DO NEXT conditions
        if is_frontend_core or is_backend_core:
            return (
                PriorityTier.DO_NEXT.value,
                f"Important core technology for {role_label}. Learn after foundational language and data principles are set."
            )

        # 3. LATER conditions
        return (
            PriorityTier.LATER.value,
            f"Valuable extension for {role_label} once core technologies and projects are completed."
        )
