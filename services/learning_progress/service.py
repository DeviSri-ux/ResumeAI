"""
Shared Learning Progress Layer (Milestone A).

This is the single read/compute surface for learning progress. Study, Practice,
Quiz, Roadmap and Adaptive Learning all describe "where is this learner" through
this module, so the three centers cannot contradict each other.

Design rules honoured here:
  - Identity: progress is keyed by ``user_id`` (the session/account identity the
    learning centers already write with). ``submission_id`` is used only to
    locate a roadmap, and ownership is verified before any roadmap is read.
  - No invented scores: each channel keeps its own measure (study mastery,
    practice accuracy, quiz accuracy). This layer never blends them into one
    synthetic "mastery" number.
  - No fake completion: a unit is completed only from stored evidence, and a
    stage is completed only when every one of its required topics is completed.
  - No duplicated systems: the existing per-channel tables remain the source of
    data. This module reads them; it does not shadow them.
"""

from datetime import datetime, timezone
from typing import Any, Dict, Iterable, List, Optional

from database.db import get_db_connection, submission_belongs_to_user
from database.study_db import get_user_progress_for_topic
from database.practice_db import get_user_topic_progress
from database.career_db import get_roadmap, get_user_progress, save_user_progress
from services.career_track.models import UserProgress
from services.career_track.progress_service import ProgressService
from services.career_track.topic_registry import resolve_topic_by_keyword
from services.learning_progress.states import (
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


def _utc_now() -> str:
    return datetime.now(timezone.utc).strftime('%Y-%m-%d %H:%M:%S UTC')


def _row_to_dict(row) -> Dict[str, Any]:
    return dict(row) if row is not None else {}


# ---------------------------------------------------------------------------
# Quiz evidence (no topic-mastery table exists, so aggregate sessions)
# ---------------------------------------------------------------------------

def _quiz_evidence(user_id: str, topic_id: str) -> Dict[str, Any]:
    """Summarise real quiz sessions for one topic.

    ``topic_id`` accepts either the study topic id or the quiz topic id so the
    caller does not have to know the two naming conventions.
    """
    conn = get_db_connection()
    try:
        cursor = conn.cursor()
        cursor.execute(
            '''SELECT COUNT(*) AS sessions, MAX(accuracy) AS best_accuracy,
                      AVG(accuracy) AS avg_accuracy, MAX(total_questions) AS biggest
               FROM quiz_sessions
               WHERE user_id = ? AND topic_id = ? AND status = 'completed' ''',
            (user_id, topic_id)
        )
        summary = _row_to_dict(cursor.fetchone())

        # Quiz topics are keyed separately from study topics; fall back to the
        # quiz-topic id derived from the same learning unit.
        quiz_topic_id = _quiz_topic_id_for(topic_id)
        if quiz_topic_id and quiz_topic_id != topic_id:
            cursor.execute(
                '''SELECT COUNT(*) AS sessions, MAX(accuracy) AS best_accuracy,
                          AVG(accuracy) AS avg_accuracy, MAX(total_questions) AS biggest
                   FROM quiz_sessions
                   WHERE user_id = ? AND topic_id = ? AND status = 'completed' ''',
                (user_id, quiz_topic_id)
            )
            extra = _row_to_dict(cursor.fetchone())
            if extra.get('sessions'):
                summary = {
                    'sessions': (summary.get('sessions') or 0) + extra['sessions'],
                    'best_accuracy': max(summary.get('best_accuracy') or 0.0,
                                         extra.get('best_accuracy') or 0.0),
                    'avg_accuracy': extra.get('avg_accuracy'),
                    'biggest': max(summary.get('biggest') or 0,
                                   extra.get('biggest') or 0),
                }
    finally:
        conn.close()

    sessions = int(summary.get('sessions') or 0)
    best = summary.get('best_accuracy')
    return {
        'sessions_completed': sessions,
        'best_accuracy': float(best) if best is not None else None,
        'largest_session_size': int(summary.get('biggest') or 0),
    }


def _quiz_topic_id_for(topic_id: str) -> Optional[str]:
    """Map a study topic id to its quiz topic id via the shared registry."""
    try:
        resolved = resolve_topic_by_keyword(topic_id)
    except Exception:
        return None
    if not resolved:
        return None
    return resolved.get('quiz_id')


def _practice_topic_id_for(topic_id: str) -> Optional[str]:
    try:
        resolved = resolve_topic_by_keyword(topic_id)
    except Exception:
        return None
    if not resolved:
        return None
    return resolved.get('practice_id')


# ---------------------------------------------------------------------------
# Per-topic shared state
# ---------------------------------------------------------------------------

def get_topic_progress(user_id: str, topic_id: str) -> Dict[str, Any]:
    """Return the shared, evidence-based progress record for one learning unit.

    The returned mapping keeps every channel's own measure separate and adds a
    single canonical ``state`` derived from that evidence.
    """
    if not user_id or not topic_id:
        return {
            'user_id': user_id, 'topic_id': topic_id, 'state': NOT_STARTED,
            'study': {}, 'practice': {}, 'quiz': {},
        }

    study = get_user_progress_for_topic(user_id, topic_id) or {}

    practice = get_user_topic_progress(user_id, topic_id) or {}
    if not practice:
        alt_practice_id = _practice_topic_id_for(topic_id)
        if alt_practice_id and alt_practice_id != topic_id:
            practice = get_user_topic_progress(user_id, alt_practice_id) or {}

    quiz = _quiz_evidence(user_id, topic_id)

    study_done = str(study.get('status') or '') == COMPLETED
    study_mastery = study.get('mastery_percentage') or 0.0

    practice_attempts = int(practice.get('total_exercises_attempted') or 0)
    practice_accuracy = practice.get('best_accuracy')
    practice_weak = (
        practice_attempts >= PRACTICE_COMPLETION_MIN_ATTEMPTS
        and practice_accuracy is not None
        and float(practice_accuracy) < PRACTICE_COMPLETION_ACCURACY
    )
    practice_done = practice_attempts >= PRACTICE_COMPLETION_MIN_ATTEMPTS and not practice_weak

    quiz_sessions = int(quiz.get('sessions_completed') or 0)
    quiz_accuracy = quiz.get('best_accuracy')
    quiz_failed = (
        quiz_sessions > 0
        and quiz.get('largest_session_size', 0) >= QUIZ_COMPLETION_MIN_QUESTIONS
        and quiz_accuracy is not None
        and float(quiz_accuracy) < QUIZ_COMPLETION_ACCURACY
    )
    quiz_done = (
        quiz_sessions > 0
        and quiz.get('largest_session_size', 0) >= QUIZ_COMPLETION_MIN_QUESTIONS
        and quiz_accuracy is not None
        and float(quiz_accuracy) >= QUIZ_COMPLETION_ACCURACY
    )

    has_study = bool(study)
    state = _derive_state(
        has_study=has_study, study_done=study_done,
        practice_done=practice_done, quiz_done=quiz_done,
        practice_weak=practice_weak, quiz_failed=quiz_failed,
    )

    return {
        'user_id': user_id,
        'topic_id': topic_id,
        'state': state,
        'study': {
            'status': study.get('status') or NOT_STARTED,
            'mastery_percentage': study_mastery,
            'read_completed': study.get('read_completed'),
            'check_completed': study.get('check_completed'),
        },
        'practice': {
            'mastery_percentage': practice.get('mastery_percentage'),
            'total_exercises_attempted': practice_attempts,
            'best_accuracy': practice_accuracy,
        },
        'quiz': quiz,
        'updated_at': study.get('last_studied_at')
                      or practice.get('last_practiced_at')
                      or _utc_now(),
    }


def _derive_state(has_study: bool, study_done: bool, practice_done: bool,
                  quiz_done: bool, practice_weak: bool,
                  quiz_failed: bool) -> str:
    """Ordered, evidence-based state derivation (no page-visit completion)."""
    if quiz_failed:
        return RETEST_REQUIRED
    if study_done and practice_done and quiz_done:
        return COMPLETED
    if has_study and not study_done:
        return STUDY_IN_PROGRESS
    if practice_weak:
        return REVIEW_REQUIRED
    if study_done and not practice_done:
        return PRACTICE_IN_PROGRESS
    if study_done and practice_done and not quiz_done:
        return QUIZ_PENDING
    if not has_study and not practice_done and not quiz_done:
        return NOT_STARTED
    return STUDY_IN_PROGRESS


def get_topic_progress_map(user_id: str,
                           topic_ids: Iterable[str]) -> Dict[str, Dict[str, Any]]:
    """Batch form of :func:`get_topic_progress` keyed by topic id."""
    result: Dict[str, Dict[str, Any]] = {}
    for tid in topic_ids or []:
        result[tid] = get_topic_progress(user_id, tid)
    return result




# ---------------------------------------------------------------------------
# Stage progress
# ---------------------------------------------------------------------------

def required_topics_for_stage(stage: Any) -> List[str]:
    """The roadmap stage's own required learning units.

    First resolves canonical catalog topics from the stage's learn/practice text
    using derive_stage_topics (so Study, Practice, Quiz and Roadmap agree).
    Falls back to concept-level identifiers if no catalog topics match.
    """
    try:
        from database.roadmap_hierarchy_db import derive_stage_topics
        topics = derive_stage_topics(stage)
        if topics:
            return [t['topic_id'] for t in topics]
    except Exception:
        pass

    def field(name):
        if isinstance(stage, dict):
            return stage.get(name) or []
        return getattr(stage, name, None) or []

    stage_id = stage.get('id') if isinstance(stage, dict) else getattr(stage, 'id', None)
    if not stage_id:
        return [text for text in field('learn') if text]

    return [f'{stage_id}::concept-{index:02d}'
            for index, _ in enumerate(field('learn'), 1)]


def _stage_unit_states(user_id: str, stage: Any) -> List[str]:
    """Learning state of every required unit in one stage."""
    from services.roadmap_learning.progress import get_unit_progress

    states = []
    for unit_id in required_topics_for_stage(stage):
        if unit_id.startswith('topic-'):
            states.append(get_topic_progress(user_id, unit_id)['state'])
        else:
            progress = get_unit_progress(user_id, unit_id)
            states.append(progress['state'])
    return states


def get_roadmap_progress(user_id: str,
                         submission_id: Optional[str] = None) -> Dict[str, Any]:
    """Shared roadmap/stage progress for one learner.

    Returns the shape consumed by the Roadmap page and the stage API: the
    current stage, the total, and a per-stage status list.
    """
    if not user_id:
        return {'current_stage': None, 'total_stages': 0, 'stages': []}

    if submission_id and not submission_belongs_to_user(submission_id, user_id):
        # Never expose another account's roadmap.
        return {'current_stage': None, 'total_stages': 0, 'stages': []}

    roadmap = get_roadmap(submission_id) if submission_id else None
    if roadmap is None:
        return {'current_stage': None, 'total_stages': 0, 'stages': []}

    stages = []
    for item in roadmap.stages:
        required = required_topics_for_stage(item)
        topic_states = _stage_unit_states(user_id, item)

        if required and all(s == COMPLETED for s in topic_states):
            status = STAGE_COMPLETED
        elif any(s != NOT_STARTED for s in topic_states):
            status = STAGE_IN_PROGRESS
        else:
            status = STAGE_NOT_STARTED

        stages.append({
            'stage': item.stage_number,
            'title': item.stage_title,
            'status': status,
            'required_topics': required,
            'completed_topics': sum(1 for s in topic_states if s == COMPLETED),
        })

    current_stage = get_current_stage_from(stages)
    return {
        'user_id': user_id,
        'submission_id': submission_id,
        'current_stage': current_stage,
        'total_stages': roadmap.total_stages or len(stages),
        'stages': stages,
    }


def get_current_stage_from(stages: List[Dict[str, Any]]) -> Optional[int]:
    """First stage that is not complete; the last stage once all are done."""
    if not stages:
        return None
    for stage in stages:
        if stage.get('status') != STAGE_COMPLETED:
            return stage.get('stage')
    return stages[-1].get('stage')


def get_current_stage(user_id: str,
                      submission_id: Optional[str] = None) -> Optional[int]:
    """Reliable current stage derived from stored evidence (never hardcoded)."""
    return get_roadmap_progress(user_id, submission_id).get('current_stage')


# ---------------------------------------------------------------------------
# Persisting stage completion
# ---------------------------------------------------------------------------

def sync_roadmap_stage_status(user_id: str,
                              submission_id: str) -> Dict[str, Any]:
    """Persist evidence-based stage status into the roadmap tables.

    This is the single writer for stage status. It is safe to call repeatedly.
    """
    progress = get_roadmap_progress(user_id, submission_id)
    if not progress['stages']:
        return progress

    completed = [s['stage'] for s in progress['stages']
                 if s['status'] == STAGE_COMPLETED]
    current = progress['current_stage'] or 1
    total = progress['total_stages'] or 7
    rate = round((len(completed) / float(total)) * 100.0, 1) if total else 0.0

    conn = get_db_connection()
    try:
        cursor = conn.cursor()
        now = _utc_now()
        for stage in progress['stages']:
            completed_at = now if stage['status'] == STAGE_COMPLETED else None
            cursor.execute(
                '''UPDATE roadmap_items
                   SET status = ?, completed_at = COALESCE(completed_at, ?)
                   WHERE submission_id = ? AND stage_number = ?''',
                (stage['status'], completed_at, submission_id, stage['stage'])
            )
        cursor.execute(
            '''UPDATE roadmaps
               SET current_stage = ?, completion_percentage = ?, updated_at = ?
               WHERE submission_id = ?''',
            (current, rate, now, submission_id)
        )
        conn.commit()
    finally:
        conn.close()

    # Mirror into the existing user_progress table (the same storage
    # ProgressService uses) so no consumer is left reading a stale copy.
    # get_or_create_progress creates the row on first sync, which is what wires
    # the previously unreachable progress path into the real completion flow.
    existing: UserProgress = ProgressService.get_or_create_progress(submission_id)
    existing.completed_stages = sorted(set(completed))
    existing.current_stage = current
    existing.overall_completion_rate = rate
    existing.last_active_at = _utc_now()
    save_user_progress(existing)

    return progress


def record_stage_completed(submission_id: str, stage_number: int) -> UserProgress:
    """Bridge to the existing :class:`ProgressService` storage.

    ``ProgressService.record_stage_completed`` was previously unreachable from
    any route. Evidence-based completion is the supported path
    (:func:`sync_roadmap_stage_status`); this wrapper keeps the historical
    helper available for callers that already hold a submission id.
    """
    return ProgressService.record_stage_completed(submission_id, stage_number)
