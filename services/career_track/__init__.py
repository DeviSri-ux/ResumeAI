"""
Career Track Package for ResumeAI.
Evolves ResumeAI into a Resume Intelligence + Career Improvement + Learning + Practice Platform.
"""

from services.career_track.models import (
    EvidenceCategory,
    PriorityTier,
    NotificationPriority,
    SkillItem,
    SkillProfile,
    CareerProfile,
    SkillGap,
    RoadmapItem,
    Roadmap,
    UserProgress,
    NotificationItem,
    ResumeImprovementItem
)
from services.career_track.role_benchmarks import get_role_benchmark, ROLE_BENCHMARKS
from services.career_track.priority_engine import PriorityEngine
from services.career_track.skill_gap_engine import SkillGapEngine
from services.career_track.career_profile_service import CareerProfileService
from services.career_track.roadmap_engine import RoadmapEngine

def __getattr__(name: str):
    if name == "ProgressService":
        from services.career_track.progress_service import ProgressService
        return ProgressService
    if name == "NotificationService":
        from services.career_track.notification_service import NotificationService
        return NotificationService
    if name == "CareerTrackAdapter":
        from services.career_track.integration import CareerTrackAdapter
        return CareerTrackAdapter
    raise AttributeError(f"module {__name__!r} has no attribute {name!r}")

__all__ = [
    "EvidenceCategory",
    "PriorityTier",
    "NotificationPriority",
    "SkillItem",
    "SkillProfile",
    "CareerProfile",
    "SkillGap",
    "RoadmapItem",
    "Roadmap",
    "UserProgress",
    "NotificationItem",
    "ResumeImprovementItem",
    "get_role_benchmark",
    "ROLE_BENCHMARKS",
    "PriorityEngine",
    "SkillGapEngine",
    "CareerProfileService",
    "RoadmapEngine",
    "ProgressService",
    "NotificationService",
    "CareerTrackAdapter"
]

