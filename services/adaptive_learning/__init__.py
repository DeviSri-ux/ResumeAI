"""
Universal Adaptive Learning Intelligence Package for ResumeAI (Milestone 5).
"""

from services.adaptive_learning.models import (
    MasteryState,
    ActionType,
    TopicMastery,
    NextLearningAction,
    DailyLearningPlan,
    LearnerEvidence,
    AdaptiveLearningState
)
from services.adaptive_learning.adaptive_service import (
    init_adaptive_learning,
    get_adaptive_state,
    get_next_action,
    get_daily_plan,
    get_recommendations,
    get_mastery_overview,
    record_action_feedback
)

__all__ = [
    "MasteryState",
    "ActionType",
    "TopicMastery",
    "NextLearningAction",
    "DailyLearningPlan",
    "LearnerEvidence",
    "AdaptiveLearningState",
    "init_adaptive_learning",
    "get_adaptive_state",
    "get_next_action",
    "get_daily_plan",
    "get_recommendations",
    "get_mastery_overview",
    "record_action_feedback"
]
