"""
Shared Learning Progress (Milestone A & B).

Single read/compute surface for learning progress so Study, Practice, Quiz and
Roadmap can never contradict each other.
"""

from services.learning_progress.states import (  # noqa: F401
    ALL_STATES,
    COMPLETED,
    NOT_STARTED,
    PRACTICE_COMPLETION_ACCURACY,
    PRACTICE_COMPLETION_MIN_ATTEMPTS,
    PRACTICE_IN_PROGRESS,
    QUIZ_COMPLETION_ACCURACY,
    QUIZ_COMPLETION_MIN_QUESTIONS,
    QUIZ_PENDING,
    RETEST_REQUIRED,
    REVIEW_REQUIRED,
    STAGE_COMPLETED,
    STAGE_IN_PROGRESS,
    STAGE_NOT_STARTED,
    STUDY_COMPLETION_MASTERY,
    STUDY_IN_PROGRESS,
)
from services.learning_progress.service import (  # noqa: F401
    get_current_stage,
    get_current_stage_from,
    get_roadmap_progress,
    get_topic_progress,
    get_topic_progress_map,
    record_stage_completed,
    required_topics_for_stage,
    sync_roadmap_stage_status,
)
from services.learning_progress.subtopic_service import (  # noqa: F401
    get_subtopic_progress,
    get_subtopic_progress_for_topic,
    topic_progress_from_subtopics,
    save_subtopic_progress,
)

__all__ = [
    'ALL_STATES', 'COMPLETED', 'NOT_STARTED', 'PRACTICE_IN_PROGRESS',
    'QUIZ_PENDING', 'RETEST_REQUIRED', 'REVIEW_REQUIRED',
    'STAGE_COMPLETED', 'STAGE_IN_PROGRESS', 'STAGE_NOT_STARTED',
    'STUDY_IN_PROGRESS',
    'STUDY_COMPLETION_MASTERY', 'PRACTICE_COMPLETION_ACCURACY',
    'PRACTICE_COMPLETION_MIN_ATTEMPTS', 'QUIZ_COMPLETION_ACCURACY',
    'QUIZ_COMPLETION_MIN_QUESTIONS',
    'get_current_stage', 'get_current_stage_from', 'get_roadmap_progress',
    'get_topic_progress', 'get_topic_progress_map', 'record_stage_completed',
    'required_topics_for_stage', 'sync_roadmap_stage_status',
    'get_subtopic_progress', 'get_subtopic_progress_for_topic',
    'topic_progress_from_subtopics', 'save_subtopic_progress',
]
