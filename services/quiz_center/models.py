"""
Data Models for ResumeAI Universal Quiz Center & Adaptive Assessment Foundation (Milestone 4).
"""

from dataclasses import dataclass, field
from typing import Optional, List, Dict, Any


@dataclass
class QuizTopic:
    id: str
    study_topic_id: Optional[str]
    practice_topic_id: Optional[str]
    domain: str
    title: str
    slug: str
    description: str
    icon: str
    course_id: Optional[str] = None
    subject_id: Optional[str] = None
    keywords: List[str] = field(default_factory=list)
    order_index: int = 0
    created_at: str = ""

    def to_dict(self) -> Dict[str, Any]:
        return {
            "id": self.id,
            "study_topic_id": self.study_topic_id,
            "practice_topic_id": self.practice_topic_id,
            "domain": self.domain,
            "title": self.title,
            "slug": self.slug,
            "description": self.description,
            "icon": self.icon,
            "course_id": self.course_id,
            "subject_id": self.subject_id,
            "keywords": self.keywords,
            "order_index": self.order_index
        }


@dataclass
class QuizQuestion:
    id: str
    topic_id: str
    concept_id: str
    concept_name: str
    question_type: str
    difficulty: str  # 'Foundation', 'Application', 'Reasoning', 'Challenge'
    question_text: str
    code_snippet: Optional[str] = None
    options: List[str] = field(default_factory=list)
    correct_answer: Any = None
    explanation: str = ""
    learning_objective: str = ""
    metadata: Dict[str, Any] = field(default_factory=dict)
    created_at: str = ""

    def to_dict(self, include_answer: bool = False) -> Dict[str, Any]:
        data = {
            "id": self.id,
            "topic_id": self.topic_id,
            "concept_id": self.concept_id,
            "concept_name": self.concept_name,
            "question_type": self.question_type,
            "difficulty": self.difficulty,
            "question_text": self.question_text,
            "code_snippet": self.code_snippet,
            "options": self.options,
            "learning_objective": self.learning_objective
        }
        if include_answer:
            data["correct_answer"] = self.correct_answer
            data["explanation"] = self.explanation
            data["metadata"] = self.metadata
        return data


@dataclass
class QuizSession:
    id: str
    user_id: str
    topic_id: Optional[str]
    quiz_type: str  # 'topic', 'mixed', 'daily', 'retest'
    difficulty: str  # 'Foundation', 'Application', 'Reasoning', 'Challenge', 'Adaptive'
    total_questions: int
    current_question_index: int = 0
    score: int = 0
    accuracy: float = 0.0
    status: str = "in_progress"  # 'in_progress', 'completed'
    started_at: str = ""
    completed_at: Optional[str] = None
    time_spent_seconds: int = 0
    xp_earned: int = 0
    question_ids: List[str] = field(default_factory=list)
    result_summary: Dict[str, Any] = field(default_factory=dict)


@dataclass
class QuizAttempt:
    id: str
    session_id: str
    user_id: str
    question_id: str
    topic_id: str
    concept_id: str
    concept_name: str
    user_answer: Any
    is_correct: bool
    time_spent_seconds: int = 0
    feedback_text: str = ""
    created_at: str = ""


@dataclass
class ConceptPerformance:
    id: str
    user_id: str
    topic_id: str
    concept_id: str
    concept_name: str
    total_attempts: int = 0
    correct_attempts: int = 0
    accuracy: float = 0.0
    last_tested_at: str = ""


@dataclass
class DailyQuizStatus:
    completed: bool
    activity_date: str
    score: int = 0
    total_questions: int = 0
    session_id: Optional[str] = None
