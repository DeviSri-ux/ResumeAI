"""
Data Models and State Representations for Universal Adaptive Learning Intelligence (Milestone 5).
"""

from dataclasses import dataclass, field
from typing import List, Dict, Any, Optional
from datetime import datetime, timezone


class MasteryState:
    """Standardized empirical learning mastery states."""
    NOT_STARTED = "NOT_STARTED"
    LEARNING = "LEARNING"
    DEVELOPING = "DEVELOPING"
    PRACTICING = "PRACTICING"
    WEAK = "WEAK"
    REVIEW_REQUIRED = "REVIEW_REQUIRED"
    STRONG = "STRONG"
    MASTERED = "MASTERED"

    ALL_STATES = [
        NOT_STARTED, LEARNING, DEVELOPING, PRACTICING,
        WEAK, REVIEW_REQUIRED, STRONG, MASTERED
    ]


class ActionType:
    """Actionable recommendations derived by the Next Action Engine."""
    STUDY = "STUDY"
    PRACTICE = "PRACTICE"
    QUIZ = "QUIZ"
    REVIEW = "REVIEW"
    RETEST = "RETEST"
    ROADMAP_ADVANCE = "ROADMAP_ADVANCE"
    CONTINUE = "CONTINUE"

    ALL_ACTIONS = [
        STUDY, PRACTICE, QUIZ, REVIEW, RETEST, ROADMAP_ADVANCE, CONTINUE
    ]


@dataclass
class LearnerEvidence:
    """Grounded empirical learning signals aggregated across the student's entire journey."""
    user_id: str
    submission_id: Optional[str] = None
    target_role: str = "Engineering Candidate"
    experience_level: str = "Mid-Level"
    has_resume: bool = False
    verified_skills: List[str] = field(default_factory=list)
    skill_gaps: List[Dict[str, Any]] = field(default_factory=list)
    roadmap_info: Dict[str, Any] = field(default_factory=dict)
    
    # Empirical activity data by canonical topic identifier
    study_progress: Dict[str, Dict[str, Any]] = field(default_factory=dict)
    practice_progress: Dict[str, Dict[str, Any]] = field(default_factory=dict)
    quiz_performance: Dict[str, Dict[str, Any]] = field(default_factory=dict)
    
    # Sub-concept accuracy mapping (<60% weak, >=80% strong)
    weak_concepts: List[Dict[str, Any]] = field(default_factory=list)
    strong_concepts: List[Dict[str, Any]] = field(default_factory=list)
    
    # Chronological recent actions
    recent_activity: List[Dict[str, Any]] = field(default_factory=list)

    def to_dict(self) -> Dict[str, Any]:
        return {
            "user_id": self.user_id,
            "submission_id": self.submission_id,
            "target_role": self.target_role,
            "experience_level": self.experience_level,
            "has_resume": self.has_resume,
            "verified_skills_count": len(self.verified_skills),
            "skill_gaps_count": len(self.skill_gaps),
            "weak_concepts_count": len(self.weak_concepts),
            "strong_concepts_count": len(self.strong_concepts)
        }


@dataclass
class TopicMastery:
    """Multimodal mastery diagnostic evaluation for a single canonical curriculum topic."""
    canonical_id: str
    study_topic_id: Optional[str]
    practice_topic_id: Optional[str]
    quiz_topic_id: Optional[str]
    domain: str
    title: str
    slug: str
    
    mastery_score: float = 0.0          # 0.0 to 100.0
    state: str = MasteryState.NOT_STARTED
    
    # Component signals
    study_score: float = 0.0            # 0.0 to 100.0
    practice_score: float = 0.0         # 0.0 to 100.0
    quiz_score: float = 0.0             # 0.0 to 100.0
    
    total_attempts: int = 0
    weak_concept_count: int = 0
    weak_concepts: List[Dict[str, Any]] = field(default_factory=list)
    
    is_career_gap: bool = False
    career_gap_tier: Optional[str] = None  # 'DO FIRST', 'DO NEXT', 'ROADMAP'
    is_roadmap_priority: bool = False
    last_activity_date: Optional[str] = None

    def to_dict(self) -> Dict[str, Any]:
        return {
            "canonical_id": self.canonical_id,
            "study_topic_id": self.study_topic_id,
            "practice_topic_id": self.practice_topic_id,
            "quiz_topic_id": self.quiz_topic_id,
            "domain": self.domain,
            "title": self.title,
            "slug": self.slug,
            "mastery_score": round(self.mastery_score, 1),
            "state": self.state,
            "study_score": round(self.study_score, 1),
            "practice_score": round(self.practice_score, 1),
            "quiz_score": round(self.quiz_score, 1),
            "total_attempts": self.total_attempts,
            "weak_concept_count": self.weak_concept_count,
            "is_career_gap": self.is_career_gap,
            "career_gap_tier": self.career_gap_tier,
            "is_roadmap_priority": self.is_roadmap_priority,
            "last_activity_date": self.last_activity_date
        }


@dataclass
class NextLearningAction:
    """A single high-leverage learning recommendation grounded in empirical evidence."""
    action_type: str                   # From ActionType
    topic_id: str
    topic_title: str
    topic_domain: str
    reason: str                        # Transparent 'Why this was recommended'
    priority_score: float              # 0.0 to 1.0 normalized
    target_url: str
    button_label: str
    
    concept_id: Optional[str] = None
    concept_name: Optional[str] = None
    urgency: str = "MEDIUM"            # "HIGH", "MEDIUM", "STANDARD"
    evidence_context: Dict[str, Any] = field(default_factory=dict)

    def to_dict(self) -> Dict[str, Any]:
        return {
            "action_type": self.action_type,
            "topic_id": self.topic_id,
            "topic_title": self.topic_title,
            "topic_domain": self.topic_domain,
            "concept_id": self.concept_id,
            "concept_name": self.concept_name,
            "reason": self.reason,
            "priority_score": round(self.priority_score, 2),
            "target_url": self.target_url,
            "button_label": self.button_label,
            "urgency": self.urgency,
            "evidence_context": self.evidence_context
        }


@dataclass
class DailyLearningPlan:
    """A personalized 3-action daily plan derived deterministically from evidence."""
    activity_date: str
    target_role: str
    has_resume: bool
    plan_items: List[NextLearningAction] = field(default_factory=list)
    summary: str = ""

    def to_dict(self) -> Dict[str, Any]:
        return {
            "activity_date": self.activity_date,
            "target_role": self.target_role,
            "has_resume": self.has_resume,
            "plan_items": [item.to_dict() for item in self.plan_items],
            "summary": self.summary
        }


@dataclass
class AdaptiveLearningState:
    """Full comprehensive learner state snapshot."""
    user_id: str
    submission_id: Optional[str]
    target_role: str
    current_skill: str
    current_topic: str
    mastery_score: float
    learning_state: str
    recommended_action: NextLearningAction
    daily_plan: DailyLearningPlan
    weak_concepts: List[Dict[str, Any]] = field(default_factory=list)
    top_recommendations: List[NextLearningAction] = field(default_factory=list)
    updated_at: str = field(default_factory=lambda: datetime.now(timezone.utc).isoformat())

    def to_dict(self) -> Dict[str, Any]:
        return {
            "user_id": self.user_id,
            "submission_id": self.submission_id,
            "target_role": self.target_role,
            "current_skill": self.current_skill,
            "current_topic": self.current_topic,
            "mastery_score": round(self.mastery_score, 1),
            "learning_state": self.learning_state,
            "recommended_action": self.recommended_action.to_dict() if self.recommended_action else None,
            "daily_plan": self.daily_plan.to_dict() if self.daily_plan else None,
            "weak_concepts": self.weak_concepts,
            "top_recommendations": [r.to_dict() for r in self.top_recommendations],
            "updated_at": self.updated_at
        }
