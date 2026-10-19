"""
Career Track Data Models for ResumeAI.
Defines strongly-typed, serializable entities for:
- Evidence categories & priority tiers
- Career profiles & skill profiles
- Skill gap analysis
- Stage-based personalized roadmaps
- User progress tracking
- Actionable notifications
- Resume improvement items
"""

from dataclasses import dataclass, field, asdict
from enum import Enum
from typing import List, Dict, Any, Optional
from datetime import datetime, timezone


class EvidenceCategory(str, Enum):
    """
    Mandatory evidence categories for skill gaps.
    Distinguishes source and certainty of every skill requirement.
    """
    FOUND_IN_RESUME = "FOUND IN RESUME"
    REQUIRED_BY_JOB_DESCRIPTION = "REQUIRED BY JOB DESCRIPTION"
    NOT_CLEARLY_MENTIONED = "NOT CLEARLY MENTIONED"
    RECOMMENDED_NEXT = "RECOMMENDED NEXT"
    OPTIONAL = "OPTIONAL"


class PriorityTier(str, Enum):
    """
    Explainable priority tiers.
    Never an unexplained score.
    """
    DO_FIRST = "DO FIRST"
    DO_NEXT = "DO NEXT"
    LATER = "LATER"


class NotificationPriority(str, Enum):
    """
    Non-fear-based notification priorities.
    """
    INFO = "INFO"
    ACTION_REQUIRED = "ACTION_REQUIRED"
    MILESTONE = "MILESTONE"
    REMINDER = "REMINDER"


@dataclass
class SkillItem:
    """A single skill with direct textual evidence grounding."""
    name: str
    category: str = "general"
    evidence: str = ""
    source_section: str = "skills"
    status: str = "Demonstrated"

    def to_dict(self) -> Dict[str, Any]:
        return asdict(self)

    @classmethod
    def from_dict(cls, data: Dict[str, Any]) -> "SkillItem":
        return cls(
            name=data.get("name", ""),
            category=data.get("category", "general"),
            evidence=data.get("evidence", ""),
            source_section=data.get("source_section", "skills"),
            status=data.get("status", "Demonstrated")
        )


@dataclass
class SkillProfile:
    """Catalog of skills detected in candidate's resume with evidence."""
    submission_id: str
    detected_skills: List[SkillItem] = field(default_factory=list)
    total_detected: int = 0
    created_at: str = field(default_factory=lambda: datetime.now(timezone.utc).strftime('%Y-%m-%d %H:%M:%S UTC'))

    def to_dict(self) -> Dict[str, Any]:
        return {
            "submission_id": self.submission_id,
            "detected_skills": [s.to_dict() for s in self.detected_skills],
            "total_detected": self.total_detected,
            "created_at": self.created_at
        }

    @classmethod
    def from_dict(cls, data: Dict[str, Any]) -> "SkillProfile":
        skills = [SkillItem.from_dict(s) if isinstance(s, dict) else s for s in data.get("detected_skills", [])]
        return cls(
            submission_id=data.get("submission_id", ""),
            detected_skills=skills,
            total_detected=data.get("total_detected", len(skills)),
            created_at=data.get("created_at", "")
        )


@dataclass
class CareerProfile:
    """
    High-level career overview grounded in resume evidence.
    Answers: 'What is already good?' and 'What is missing?'
    """
    submission_id: str
    target_role: str
    current_profile_summary: str
    experience_level: str = "Entry Level / Emerging"
    current_strengths: List[Dict[str, Any]] = field(default_factory=list)
    missing_or_weak_areas: List[Dict[str, Any]] = field(default_factory=list)
    created_at: str = field(default_factory=lambda: datetime.now(timezone.utc).strftime('%Y-%m-%d %H:%M:%S UTC'))
    updated_at: str = field(default_factory=lambda: datetime.now(timezone.utc).strftime('%Y-%m-%d %H:%M:%S UTC'))

    def to_dict(self) -> Dict[str, Any]:
        return asdict(self)

    @classmethod
    def from_dict(cls, data: Dict[str, Any]) -> "CareerProfile":
        return cls(
            submission_id=data.get("submission_id", ""),
            target_role=data.get("target_role", ""),
            current_profile_summary=data.get("current_profile_summary", ""),
            experience_level=data.get("experience_level", "Entry Level / Emerging"),
            current_strengths=data.get("current_strengths", []),
            missing_or_weak_areas=data.get("missing_or_weak_areas", []),
            created_at=data.get("created_at", ""),
            updated_at=data.get("updated_at", "")
        )


@dataclass
class SkillGap:
    """
    Deterministic Skill Gap Item.
    Provides clear answers:
    - What to learn
    - Why it matters
    - What to practice
    - What to add to resume
    - Distinguishes resume vs JD evidence
    """
    id: str = ""
    submission_id: str = ""
    skill_name: str = ""
    status: str = "Not clearly demonstrated"  # "Not clearly demonstrated" or "Demonstrated"
    evidence_category: str = "NOT CLEARLY MENTIONED"  # FOUND IN RESUME, REQUIRED BY JOB DESCRIPTION, NOT CLEARLY MENTIONED, RECOMMENDED NEXT, OPTIONAL
    why_it_matters: str = ""
    what_to_learn: str = ""
    what_to_practice: str = ""
    what_to_add_to_resume: str = ""
    priority_tier: str = "DO FIRST"  # DO FIRST, DO NEXT, LATER
    priority_reason: str = ""
    resume_evidence: Optional[str] = None
    jd_evidence: Optional[str] = None
    missing_level: str = "Intermediate"
    created_at: str = field(default_factory=lambda: datetime.now(timezone.utc).strftime('%Y-%m-%d %H:%M:%S UTC'))

    def to_dict(self) -> Dict[str, Any]:
        return asdict(self)

    @classmethod
    def from_dict(cls, data: Dict[str, Any]) -> "SkillGap":
        return cls(
            id=data.get("id", ""),
            submission_id=data.get("submission_id", ""),
            skill_name=data.get("skill_name", ""),
            status=data.get("status", "Not clearly demonstrated"),
            evidence_category=data.get("evidence_category", EvidenceCategory.NOT_CLEARLY_MENTIONED.value),
            why_it_matters=data.get("why_it_matters", ""),
            what_to_learn=data.get("what_to_learn", ""),
            what_to_practice=data.get("what_to_practice", ""),
            what_to_add_to_resume=data.get("what_to_add_to_resume", ""),
            priority_tier=data.get("priority_tier", PriorityTier.DO_FIRST.value),
            priority_reason=data.get("priority_reason", ""),
            resume_evidence=data.get("resume_evidence"),
            jd_evidence=data.get("jd_evidence"),
            created_at=data.get("created_at", "")
        )


@dataclass
class RoadmapItem:
    """
    A single roadmap milestone with practical steps.
    Must not mark complete simply on view.
    """
    id: str
    submission_id: str
    stage_number: int
    stage_title: str
    what: str
    why: str
    learn: List[str] = field(default_factory=list)
    practice: List[str] = field(default_factory=list)
    build: str = ""
    resume_action: str = ""
    completion_condition: str = ""
    status: str = "not_started"  # not_started, in_progress, completed
    completed_at: Optional[str] = None
    gaps_addressed: List[str] = field(default_factory=list)
    prerequisites: List[str] = field(default_factory=list)
    learning_outcomes: List[str] = field(default_factory=list)
    next_step: str = ""
    estimated_effort_hours: int = 15

    def to_dict(self) -> Dict[str, Any]:
        return asdict(self)

    @classmethod
    def from_dict(cls, data: Dict[str, Any]) -> "RoadmapItem":
        return cls(
            id=data.get("id", ""),
            submission_id=data.get("submission_id", ""),
            stage_number=data.get("stage_number", 1),
            stage_title=data.get("stage_title", ""),
            what=data.get("what", ""),
            why=data.get("why", ""),
            learn=data.get("learn", []),
            practice=data.get("practice", []),
            build=data.get("build", ""),
            resume_action=data.get("resume_action", ""),
            completion_condition=data.get("completion_condition", ""),
            status=data.get("status", "not_started"),
            completed_at=data.get("completed_at"),
            gaps_addressed=data.get("gaps_addressed", []),
            prerequisites=data.get("prerequisites", []),
            learning_outcomes=data.get("learning_outcomes", []),
            next_step=data.get("next_step", ""),
            estimated_effort_hours=data.get("estimated_effort_hours", 15)
        )


@dataclass
class Roadmap:
    """Personalized roadmap tailored dynamically to candidate gaps and career destination."""
    submission_id: str
    target_role: str
    current_stage: int = 1
    total_stages: int = 7
    stages: List[RoadmapItem] = field(default_factory=list)
    completion_percentage: float = 0.0
    created_at: str = field(default_factory=lambda: datetime.now(timezone.utc).strftime('%Y-%m-%d %H:%M:%S UTC'))
    updated_at: str = field(default_factory=lambda: datetime.now(timezone.utc).strftime('%Y-%m-%d %H:%M:%S UTC'))

    def to_dict(self) -> Dict[str, Any]:
        return {
            "submission_id": self.submission_id,
            "target_role": self.target_role,
            "current_stage": self.current_stage,
            "total_stages": self.total_stages or len(self.stages),
            "stages": [s.to_dict() for s in self.stages],
            "completion_percentage": round(self.completion_percentage, 1),
            "created_at": self.created_at,
            "updated_at": self.updated_at
        }

    @classmethod
    def from_dict(cls, data: Dict[str, Any]) -> "Roadmap":
        stages = [RoadmapItem.from_dict(s) if isinstance(s, dict) else s for s in data.get("stages", [])]
        return cls(
            submission_id=data.get("submission_id", ""),
            target_role=data.get("target_role", ""),
            current_stage=data.get("current_stage", 1),
            total_stages=data.get("total_stages", len(stages) or 7),
            stages=stages,
            completion_percentage=data.get("completion_percentage", 0.0),
            created_at=data.get("created_at", ""),
            updated_at=data.get("updated_at", "")
        )


@dataclass
class UserProgress:
    """Overall candidate learning and practice progress state."""
    submission_id: str
    current_stage: int = 1
    completed_stages: List[int] = field(default_factory=list)
    completed_topics: List[str] = field(default_factory=list)
    completed_practices: List[str] = field(default_factory=list)
    completed_projects: List[str] = field(default_factory=list)
    overall_completion_rate: float = 0.0
    last_active_at: str = field(default_factory=lambda: datetime.now(timezone.utc).strftime('%Y-%m-%d %H:%M:%S UTC'))

    def to_dict(self) -> Dict[str, Any]:
        return asdict(self)

    @classmethod
    def from_dict(cls, data: Dict[str, Any]) -> "UserProgress":
        return cls(
            submission_id=data.get("submission_id", ""),
            current_stage=data.get("current_stage", 1),
            completed_stages=data.get("completed_stages", []),
            completed_topics=data.get("completed_topics", []),
            completed_practices=data.get("completed_practices", []),
            completed_projects=data.get("completed_projects", []),
            overall_completion_rate=data.get("overall_completion_rate", 0.0),
            last_active_at=data.get("last_active_at", "")
        )


@dataclass
class NotificationItem:
    """Actionable notification based on genuine user state."""
    id: str
    submission_id: str
    title: str
    message: str
    reason: str
    priority: str = "INFO"  # INFO, ACTION_REQUIRED, MILESTONE, REMINDER
    action_url: str = ""
    read: bool = False
    created_at: str = field(default_factory=lambda: datetime.now(timezone.utc).strftime('%Y-%m-%d %H:%M:%S UTC'))
    related_entity: str = ""

    def to_dict(self) -> Dict[str, Any]:
        return asdict(self)

    @classmethod
    def from_dict(cls, data: Dict[str, Any]) -> "NotificationItem":
        return cls(
            id=data.get("id", ""),
            submission_id=data.get("submission_id", ""),
            title=data.get("title", ""),
            message=data.get("message", ""),
            reason=data.get("reason", ""),
            priority=data.get("priority", "INFO"),
            action_url=data.get("action_url", ""),
            read=bool(data.get("read", False)),
            created_at=data.get("created_at", ""),
            related_entity=data.get("related_entity", "")
        )


@dataclass
class ResumeImprovementItem:
    """Actionable resume weakness item with proof rules."""
    id: str
    submission_id: str
    problem: str
    why_it_matters: str
    evidence: str
    recommended_action: str
    example: Optional[str] = None
    target_section: str = "experience"
    status: str = "pending"  # pending, addressed, verified
    created_at: str = field(default_factory=lambda: datetime.now(timezone.utc).strftime('%Y-%m-%d %H:%M:%S UTC'))
    resolved_at: Optional[str] = None

    def to_dict(self) -> Dict[str, Any]:
        return asdict(self)

    @classmethod
    def from_dict(cls, data: Dict[str, Any]) -> "ResumeImprovementItem":
        return cls(
            id=data.get("id", ""),
            submission_id=data.get("submission_id", ""),
            problem=data.get("problem", ""),
            why_it_matters=data.get("why_it_matters", ""),
            evidence=data.get("evidence", ""),
            recommended_action=data.get("recommended_action", ""),
            example=data.get("example"),
            target_section=data.get("target_section", "experience"),
            status=data.get("status", "pending"),
            created_at=data.get("created_at", ""),
            resolved_at=data.get("resolved_at")
        )
