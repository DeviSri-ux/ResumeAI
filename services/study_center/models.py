"""
Data models and type definitions for Universal Study Center.
Adheres strictly to the universal taxonomy:
Course -> Subject -> Module -> Topic -> Concept -> Activity -> Knowledge Check -> Mastery
"""

from dataclasses import dataclass, field
from typing import List, Dict, Any, Optional


@dataclass
class KnowledgeCheckQuestion:
    id: str
    topic_id: str
    question: str
    options: List[str]
    correct_index: int
    explanation: str
    concept_tested: str
    order_index: int = 0

    def to_dict(self, include_answer: bool = False) -> Dict[str, Any]:
        data = {
            "id": self.id,
            "topic_id": self.topic_id,
            "question": self.question,
            "options": self.options,
            "concept_tested": self.concept_tested,
            "order_index": self.order_index
        }
        if include_answer:
            data["correct_index"] = self.correct_index
            data["explanation"] = self.explanation
        return data


@dataclass
class ProgressiveExplanation:
    level: str  # beginner, intermediate, advanced
    summary: str
    explanation: str
    analogy: Optional[str] = None
    example_code_or_text: Optional[str] = None
    edge_cases: Optional[List[str]] = None


@dataclass
class TopicContent:
    what_is_it: str
    why_it_matters: str
    explanations: Dict[str, Dict[str, Any]]  # beginner, intermediate, advanced
    worked_example: Dict[str, Any]
    visual_component: Dict[str, Any]
    try_it_yourself: Dict[str, Any]
    key_takeaways: List[str]

    def get_level(self, level: str) -> Dict[str, Any]:
        lvl = level.lower()
        if lvl in self.explanations:
            return self.explanations[lvl]
        return self.explanations.get('intermediate', {})


@dataclass
class StudyTopic:
    id: str
    module_id: str
    subject_id: str
    course_id: str
    title: str
    slug: str
    summary: str
    est_minutes: int
    difficulty: str
    content: Dict[str, Any]
    visual_type: str = "none"
    visual_data: Optional[str] = None
    knowledge_checks: List[KnowledgeCheckQuestion] = field(default_factory=list)


@dataclass
class StudyModule:
    id: str
    subject_id: str
    title: str
    description: str
    order_index: int = 0
    topics: List[StudyTopic] = field(default_factory=list)


@dataclass
class StudySubject:
    id: str
    course_id: str
    title: str
    description: str
    icon: str
    order_index: int = 0
    modules: List[StudyModule] = field(default_factory=list)


@dataclass
class StudyCourse:
    id: str
    title: str
    category: str
    description: str
    icon: str
    level: str = "All Levels"
    badge: Optional[str] = None
    order_index: int = 0
    subjects: List[StudySubject] = field(default_factory=list)


@dataclass
class UserProgress:
    id: str
    user_id: str
    topic_id: str
    status: str
    current_level: str
    read_completed: int
    practice_completed: int
    check_completed: int
    mastery_percentage: float
    understanding_score: float
    practice_score: float
    check_score: float
    last_studied_at: Optional[str] = None
    completed_at: Optional[str] = None
