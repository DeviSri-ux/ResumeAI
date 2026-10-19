"""
Progress for canonical roadmap learning units.

A learning unit is one required concept of one stage of one learner's
personalized roadmap. Its ``unit_id`` is the identity Study, Practice, Quiz and
adaptive learning all share, so progress recorded in any center is visible in
all of them.

Three measures stay separate, exactly as in Milestone A:

    study_mastery_percentage   understanding evidence
    practice_best_accuracy     practice performance
    quiz_best_accuracy         assessment result

There is deliberately **no combined score**, and a quiz pass never implies a
resume skill. Completion is evidence-based: a unit completes only when Study,
Practice and Quiz evidence all satisfy the existing thresholds, so opening a
page can never mark anything complete.
"""

from typing import Any, Dict, List, Optional

from database.db import get_db_connection
from services.learning_progress.states import (
    COMPLETED,
    NOT_STARTED,
    PRACTICE_COMPLETION_ACCURACY,
    PRACTICE_COMPLETION_MIN_ATTEMPTS,
    QUIZ_COMPLETION_ACCURACY,
    QUIZ_COMPLETION_MIN_QUESTIONS,
    RETEST_REQUIRED,
    STUDY_COMPLETION_MASTERY,
)

# Progressive practice levels, matching the roadmap-driven practice ladder.
PRACTICE_LEVELS = [
    {'level': 1, 'name': 'Foundation', 'slug': 'foundation'},
    {'level': 2, 'name': 'Guided Application', 'slug': 'guided-application'},
    {'level': 3, 'name': 'Standard Problems', 'slug': 'standard-problems'},
    {'level': 4, 'name': 'Mixed Problems', 'slug': 'mixed-problems'},
    {'level': 5, 'name': 'Interview / Placement', 'slug': 'interview-placement'},
    {'level': 6, 'name': 'Challenging / Real-world', 'slug': 'challenging'},
]

# Quiz difficulty ladder.
QUIZ_LEVELS = ['Easy', 'Intermediate', 'Hard', 'Advanced', 'Expert']

# Rank per level so "highest level reached" is a difficulty comparison rather
# than an alphabetical one.
_QUIZ_LEVEL_RANK = {name: index for index, name in enumerate(QUIZ_LEVELS, 1)}


def _utc_now() -> str:
    from datetime import datetime, timezone
    return datetime.now(timezone.utc).strftime('%Y-%m-%d %H:%M:%S UTC')


def get_unit_progress(user_id: str, unit_id: str,
                      roadmap_id: Optional[str] = None) -> Dict[str, Any]:
    """Evidence-based progress for one roadmap learning unit.

    With no stored evidence this honestly reports ``not_started``; it never
    borrows another unit's or another concept's state.
    """
    base = {
        'user_id': user_id,
        'unit_id': unit_id,
        'roadmap_id': roadmap_id,
        'state': NOT_STARTED,
        'status': 'not_started',
        'study_mastery_percentage': 0.0,
        'study_questions_answered': 0,
        'study_questions_correct': 0,
        'practice_attempts': 0,
        'practice_accuracy': 0.0,
        'practice_highest_level': 0,
        'quiz_attempts': 0,
        'quiz_accuracy': 0.0,
        'quiz_best_level': None,
        'has_evidence': False,
    }
    if not user_id or not unit_id:
        return base

    conn = get_db_connection()
    try:
        cursor = conn.cursor()
        cursor.execute(
            '''SELECT study_status, study_mastery_percentage, study_read_completed,
                      study_check_completed, study_questions_answered,
                      study_questions_correct, practice_attempts, practice_correct,
                      practice_best_accuracy, practice_highest_level,
                      quiz_attempts, quiz_best_accuracy, quiz_best_level,
                      last_activity_at
               FROM learning_unit_progress
               WHERE user_id = ? AND unit_id = ?''',
            (user_id, unit_id))
        row = cursor.fetchone()
    finally:
        conn.close()

    if row is None:
        return base
    study_status = row['study_status'] or NOT_STARTED
    study_mastery = float(row['study_mastery_percentage'] or 0.0)
    study_answered = int(row['study_questions_answered'] or 0)
    study_correct = int(row['study_questions_correct'] or 0)

    practice_attempts = int(row['practice_attempts'] or 0)
    practice_correct = int(row['practice_correct'] or 0)
    practice_accuracy = float(row['practice_best_accuracy'] or 0.0)

    quiz_attempts = int(row['quiz_attempts'] or 0)
    quiz_accuracy = float(row['quiz_best_accuracy'] or 0.0)

    # A row can exist without any real activity, so evidence is derived from the
    # counts rather than from the row being present.
    has_evidence = bool(
        study_answered or study_mastery or practice_attempts or quiz_attempts)

    study_done = (study_status == COMPLETED
                  and study_mastery >= STUDY_COMPLETION_MASTERY)
    practice_done = (practice_attempts >= PRACTICE_COMPLETION_MIN_ATTEMPTS
                     and practice_accuracy >= PRACTICE_COMPLETION_ACCURACY)
    quiz_failed = (quiz_attempts > 0
                   and quiz_accuracy < QUIZ_COMPLETION_ACCURACY)
    quiz_done = (quiz_attempts > 0
                 and quiz_accuracy >= QUIZ_COMPLETION_ACCURACY)

    if study_done and practice_done and quiz_done:
        state = COMPLETED
        status = 'completed'
    elif quiz_failed:
        state = RETEST_REQUIRED
        status = 'in_progress'
    elif study_done and practice_done:
        state = 'quiz_pending'
        status = 'in_progress'
    elif study_done:
        state = 'practice_in_progress'
        status = 'in_progress'
    elif has_evidence:
        state = 'study_in_progress'
        status = 'in_progress'
    else:
        state = NOT_STARTED
        status = 'not_started'

    return {
        'user_id': user_id,
        'unit_id': unit_id,
        'roadmap_id': roadmap_id,
        'state': state,
        'status': status,
        'study_mastery_percentage': study_mastery,
        'study_read_completed': bool(row['study_read_completed']),
        'study_check_completed': bool(row['study_check_completed']),
        'study_questions_answered': study_answered,
        'study_questions_correct': study_correct,
        'practice_attempts': practice_attempts,
        'practice_correct': practice_correct,
        'practice_accuracy': practice_accuracy,
        'practice_highest_level': int(row['practice_highest_level'] or 0),
        'quiz_attempts': quiz_attempts,
        'quiz_accuracy': quiz_accuracy,
        'quiz_best_level': row['quiz_best_level'],
        'has_evidence': has_evidence,
        'last_activity_at': row['last_activity_at'],
    }


def record_unit_activity(
    user_id: str,
    unit_id: str,
    roadmap_id: str,
    study_answered: int = 0,
    study_correct: int = 0,
    practice_attempts: int = 0,
    practice_correct: int = 0,
    practice_level: Optional[int] = None,
    quiz_attempted: bool = False,
    quiz_accuracy: Optional[float] = None,
    quiz_level: Optional[str] = None,
    stage_number: Optional[int] = None,
    concept_name: Optional[str] = None,
) -> Dict[str, Any]:
    """Record real evidence for a learning unit and return its new progress.

    Counts are cumulative and accuracies keep the best result. A caller that
    reports nothing leaves the stored state untouched, so a missed update can
    never invent progress.
    """
    if not user_id or not unit_id or not roadmap_id:
        raise ValueError('user_id, unit_id and roadmap_id are all required')

    conn = get_db_connection()
    try:
        cursor = conn.cursor()
        cursor.execute(
            '''INSERT OR IGNORE INTO learning_unit_progress
                   (id, user_id, unit_id, roadmap_id, stage_number, concept_name,
                    created_at)
               VALUES (?, ?, ?, ?, ?, ?, ?)''',
            (f'lup-{user_id}-{unit_id}', user_id, unit_id, roadmap_id,
             stage_number, concept_name, _utc_now()))

        if study_answered or study_correct:
            # Cumulative: (all correct so far) / (all answered so far). Read the
            # stored counts first so the new mastery and status are computed from
            # real values instead of an in-SQL division that can divide by zero.
            current = get_unit_progress(user_id, unit_id, roadmap_id)
            total_answered = current['study_questions_answered'] + study_answered
            total_correct = current['study_questions_correct'] + study_correct
            mastery = (round(100.0 * total_correct / total_answered, 1)
                       if total_answered else 0.0)
            study_status = (COMPLETED if mastery >= STUDY_COMPLETION_MASTERY
                            else 'in_progress')

            cursor.execute(
                '''UPDATE learning_unit_progress
                   SET study_questions_answered = ?,
                       study_questions_correct = ?,
                       study_read_completed = 1,
                       study_status = ?,
                       study_mastery_percentage = MAX(study_mastery_percentage, ?)
                   WHERE user_id = ? AND unit_id = ?''',
                (total_answered, total_correct, study_status, mastery,
                 user_id, unit_id))

        if practice_attempts:
            cursor.execute(
                '''UPDATE learning_unit_progress
                   SET practice_attempts = practice_attempts + ?,
                       practice_correct = practice_correct + ?,
                       practice_best_accuracy = MAX(
                           practice_best_accuracy,
                           ROUND(100.0 * (practice_correct + ?) /
                                 (practice_attempts + ?), 1)),
                       practice_highest_level = MAX(practice_highest_level, ?)
                   WHERE user_id = ? AND unit_id = ?''',
                (practice_attempts, practice_correct, practice_correct,
                 practice_attempts, int(practice_level or 0), user_id, unit_id))

        if quiz_attempted and quiz_accuracy is not None:
            # Difficulty is ranked, not alphabetical: "Advanced" must beat "Easy"
            # even though it sorts before it as a string.
            rank = _QUIZ_LEVEL_RANK.get(quiz_level, 0)
            cursor.execute(
                '''UPDATE learning_unit_progress
                   SET quiz_attempts = quiz_attempts + 1,
                       quiz_best_accuracy = MAX(quiz_best_accuracy, ?),
                       quiz_best_level = CASE
                           WHEN COALESCE(quiz_best_level_rank, 0) < ?
                           THEN ? ELSE quiz_best_level END,
                       quiz_best_level_rank = MAX(COALESCE(quiz_best_level_rank, 0), ?)
                   WHERE user_id = ? AND unit_id = ?''',
                (float(quiz_accuracy), rank, quiz_level, rank,
                 user_id, unit_id))

        cursor.execute(
            '''UPDATE learning_unit_progress
               SET last_activity_at = ?, stage_number = COALESCE(?, stage_number),
                   concept_name = COALESCE(?, concept_name)
               WHERE user_id = ? AND unit_id = ?''',
            (_utc_now(), stage_number, concept_name, user_id, unit_id))
        conn.commit()
    finally:
        conn.close()

    return get_unit_progress(user_id, unit_id, roadmap_id)


def get_weak_units(user_id: str, roadmap_id: str,
                   limit: int = 5) -> List[Dict[str, Any]]:
    """Units that need review: evidence exists but is not yet a pass.

    Feeds the weak -> Review -> Practice -> Retest loop. It only ever returns
    units this learner actually attempted, so it cannot surface invented gaps.
    """
    from services.roadmap_learning.resolver import get_learning_units_from_roadmap

    units = get_learning_units_from_roadmap(user_id, roadmap_id)
    weak = []
    for unit in units:
        progress = get_unit_progress(user_id, unit['unit_id'], roadmap_id)
        if not progress['has_evidence']:
            continue
        if progress['state'] == COMPLETED:
            continue
        weak.append({**unit, **{
            'weak_reason': _weak_reason(progress),
            'state': progress['state'],
            'study_mastery_percentage': progress['study_mastery_percentage'],
            'practice_accuracy': progress['practice_accuracy'],
            'quiz_accuracy': progress['quiz_accuracy'],
        }})
    weak.sort(key=lambda u: (u['quiz_accuracy'] or 0, u['sequence_order']))
    return weak[:limit]


def _weak_reason(progress: Dict[str, Any]) -> str:
    """Say precisely which channel is blocking, never a vague label."""
    if progress['quiz_attempts'] and progress['quiz_accuracy'] < QUIZ_COMPLETION_ACCURACY:
        return (f"Quiz accuracy {progress['quiz_accuracy']}% is below the "
                f"{QUIZ_COMPLETION_ACCURACY}% pass mark.")
    if progress['quiz_attempts'] == 0:
        return "Not assessed by a quiz yet."
    if (progress['practice_attempts'] < PRACTICE_COMPLETION_MIN_ATTEMPTS
            or progress['practice_accuracy'] < PRACTICE_COMPLETION_ACCURACY):
        return (f"Practice accuracy {progress['practice_accuracy']}% across "
                f"{progress['practice_attempts']} attempt(s) is below the "
                f"{PRACTICE_COMPLETION_ACCURACY}% threshold.")
    if progress['study_mastery_percentage'] < STUDY_COMPLETION_MASTERY:
        return (f"Study mastery {progress['study_mastery_percentage']}% is below "
                f"the {STUDY_COMPLETION_MASTERY}% understanding threshold.")
    return "Ready for the next step."


def get_next_step(user_id: str, roadmap_id: str) -> Dict[str, Any]:
    """What the learner should do next on this roadmap.

    Strong on the current unit -> move to the next roadmap concept.
    Weak -> review, practise, then retest.
    """
    from services.roadmap_learning.resolver import get_learning_units_from_roadmap

    units = get_learning_units_from_roadmap(user_id, roadmap_id)
    if not units:
        return {'action': 'none', 'reason': 'No roadmap available yet.'}

    for unit in units:
        progress = get_unit_progress(user_id, unit['unit_id'], roadmap_id)
        if progress['state'] == COMPLETED:
            continue
        unit_id = unit['unit_id']
        if not progress['has_evidence']:
            return {
                'action': 'start_study',
                'unit': unit,
                'reason': 'This roadmap concept has not been started yet.',
            }
        if progress['quiz_attempts'] == 0:
            return {
                'action': 'study_then_practice',
                'unit': unit,
                'reason': 'Finish Study, then practise, then take the quiz.',
            }
        if progress['state'] == RETEST_REQUIRED:
            return {
                'action': 'review_then_retest',
                'unit': unit,
                'reason': _weak_reason(progress),
            }
        if (progress['practice_attempts'] < PRACTICE_COMPLETION_MIN_ATTEMPTS
                or progress['practice_accuracy'] < PRACTICE_COMPLETION_ACCURACY):
            return {
                'action': 'targeted_practice',
                'unit': unit,
                'reason': _weak_reason(progress),
            }
        return {
            'action': 'retest',
            'unit': unit,
            'reason': 'Study and practice evidence are met - retake the quiz.',
        }

    return {
        'action': 'roadmap_complete',
        'unit': units[-1],
        'reason': 'Every roadmap concept has been completed.',
    }