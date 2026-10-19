"""
Data Models for ResumeAI Universal Adaptive Practice Center (Milestone 3).
"""

from dataclasses import dataclass, field
from typing import Optional, List, Dict, Any


@dataclass
class PracticeTopic:
    id: str
    study_topic_id: Optional[str]
    domain: str
    title: str
    slug: str
    description: str
    icon: str
    supported_types: List[str]
    revision_summary: Dict[str, Any]
    order_index: int = 0
    created_at: str = ""


@dataclass
class PracticeQuestion:
    id: str
    topic_id: str
    concept_id: str
    concept_name: str
    practice_type: str
    difficulty: str  # 'Beginner', 'Intermediate', 'Advanced'
    question_text: str
    code_snippet: Optional[str] = None
    options: List[str] = field(default_factory=list)
    correct_answer: Any = None
    explanation: str = ""
    hints: List[str] = field(default_factory=list)
    metadata: Dict[str, Any] = field(default_factory=dict)
    created_at: str = ""


@dataclass
class PracticeSession:
    id: str
    user_id: str
    topic_id: str
    practice_type: str
    difficulty: str
    total_questions: int
    current_question_index: int = 0
    correct_count: int = 0
    incorrect_count: int = 0
    skipped_count: int = 0
    hints_used: int = 0
    status: str = "in_progress"
    started_at: str = ""
    completed_at: Optional[str] = None
    time_spent_seconds: int = 0
    xp_earned: int = 0


@dataclass
class PracticeAttempt:
    id: str
    session_id: str
    user_id: str
    question_id: str
    user_answer: Any
    is_correct: bool
    hints_revealed: int = 0
    time_spent_seconds: int = 0
    feedback_text: str = ""
    created_at: str = ""


@dataclass
class UserTopicProgress:
    id: str
    user_id: str
    topic_id: str
    mastery_percentage: float = 0.0
    total_exercises_attempted: int = 0
    total_exercises_correct: int = 0
    best_accuracy: float = 0.0
    recent_accuracy: float = 0.0
    previous_accuracy: float = 0.0
    total_time_seconds: int = 0
    last_practiced_at: str = ""


@dataclass
class DailyPracticeGoal:
    user_id: str
    activity_date: str
    exercises_attempted: int = 0
    exercises_correct: int = 0
    practice_minutes: int = 0
    target_exercises: int = 10
    target_minutes: int = 15
    is_completed: bool = False
    xp_earned: int = 0
