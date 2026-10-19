"""
Roadmap-driven learning: the single learning hierarchy.

The personalized Career Roadmap is the source of truth. Study, Practice, Quiz
and progress all address the same canonical learning units defined here.
"""

from services.roadmap_learning.resolver import (  # noqa: F401
    attach_progress,
    get_concept_context,
    get_concept_links,
    get_current_stage,
    get_first_incomplete_unit,
    get_hub_sequence,
    get_learning_sequence,
    get_learning_unit,
    get_learning_units_from_roadmap,
    get_stage_journey,
    resolve_user_for_roadmap,
)
from services.roadmap_learning.progress import (  # noqa: F401
    PRACTICE_LEVELS,
    QUIZ_LEVELS,
    get_next_step,
    get_unit_progress,
    get_weak_units,
    record_unit_activity,
)
from services.roadmap_learning.content import (  # noqa: F401
    build_study_content,
    classify_domain,
)
from services.roadmap_learning.assessment import (  # noqa: F401
    generate_practice,
    generate_quiz,
)

from services.roadmap_learning.learner_evaluator import (  # noqa: F401
    LearnerSimulator,
    LearnerEvaluationReport,
)

__all__ = [
    'attach_progress', 'get_concept_context', 'get_concept_links',
    'get_current_stage', 'get_first_incomplete_unit', 'get_hub_sequence',
    'get_learning_sequence', 'get_learning_unit',
    'get_learning_units_from_roadmap', 'get_stage_journey',
    'resolve_user_for_roadmap',
    'PRACTICE_LEVELS', 'QUIZ_LEVELS', 'get_next_step', 'get_unit_progress',
    'get_weak_units', 'record_unit_activity',
    'build_study_content', 'classify_domain',
    'generate_practice', 'generate_quiz',
    'LearnerSimulator', 'LearnerEvaluationReport',
]