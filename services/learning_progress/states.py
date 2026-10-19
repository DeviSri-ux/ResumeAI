"""
Canonical shared learning states and completion rules (Milestone A).

Every learning center (Study, Practice, Quiz, Roadmap, Adaptive) must report
progress using exactly these states so the three centers can never disagree
about where a learner is.

States are intentionally coarse and evidence-based. A unit is never
"completed" because it was merely opened: completion requires stored evidence
from the underlying tables.
"""

# Canonical learning states, ordered from least to most advanced.
NOT_STARTED = 'not_started'
STUDY_IN_PROGRESS = 'study_in_progress'
PRACTICE_IN_PROGRESS = 'practice_in_progress'
QUIZ_PENDING = 'quiz_pending'
REVIEW_REQUIRED = 'review_required'
RETEST_REQUIRED = 'retest_required'
COMPLETED = 'completed'

ALL_STATES = (
    NOT_STARTED,
    STUDY_IN_PROGRESS,
    PRACTICE_IN_PROGRESS,
    QUIZ_PENDING,
    REVIEW_REQUIRED,
    RETEST_REQUIRED,
    COMPLETED,
)

# Roadmap rendering states (the ✓ / ● / ○ form required by the milestone).
STAGE_COMPLETED = 'completed'
STAGE_IN_PROGRESS = 'in_progress'
STAGE_NOT_STARTED = 'not_started'

# ---------------------------------------------------------------------------
# Completion rules
# ---------------------------------------------------------------------------
# These thresholds are NOT invented scores. Each one already governs the
# corresponding center today, and the shared layer reuses the same evidence:
#
#   STUDY_COMPLETION_MASTERY      study_db.upsert_user_progress marks a topic
#                                completed at mastery >= 75.0
#   PRACTICE_COMPLETION_ACCURACY  adaptive evidence_engine treats < 60% as weak
#   QUIZ_COMPLETION_ACCURACY      70% is the pass mark used by the quiz center
#   QUIZ_COMPLETION_MIN_QUESTIONS a session must actually have been sat; a
#                                single-question session is not an assessment
# ---------------------------------------------------------------------------
STUDY_COMPLETION_MASTERY = 75.0
PRACTICE_COMPLETION_ACCURACY = 60.0
PRACTICE_COMPLETION_MIN_ATTEMPTS = 3
QUIZ_COMPLETION_ACCURACY = 70.0
QUIZ_COMPLETION_MIN_QUESTIONS = 5

# A stage completes only when every required topic in it is completed.
# Stages that resolve to no required topics are never auto-completed.
