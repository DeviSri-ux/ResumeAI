"""
Subtopic Progress Service for ResumeAI (Milestone B).
Provides evidence-grounded tracking across subtopics:
Study, Practice, and Quiz three-channel completion.
"""

from datetime import datetime, timezone
from typing import Dict, Any, List, Optional
import uuid

from database.db import get_db_connection
from services.career_track.subtopic_catalog import get_subtopic_catalog
from services.learning_progress.states import (
    COMPLETED,
    NOT_STARTED,
    STUDY_IN_PROGRESS,
    PRACTICE_IN_PROGRESS,
    QUIZ_PENDING,
)


def _derive_subtopic_state(row: Optional[Dict[str, Any]]) -> str:
    """
    Computes evidence-grounded subtopic state based on stored 3-channel activity.
    A subtopic is COMPLETED only when Study, Practice, and Quiz evidence is present.
    """
    if not row:
        return NOT_STARTED

    study_done = (row.get('study_status') == 'completed') or (row.get('study_mastery_percentage', 0.0) >= 75.0 and row.get('study_read_completed', 0) >= 1)
    practice_done = (row.get('practice_attempts', 0) >= 1) and (row.get('practice_best_accuracy', 0.0) >= 60.0)
    quiz_done = (row.get('quiz_sessions_completed', 0) >= 1) and (row.get('quiz_best_accuracy', 0.0) >= 70.0)

    if study_done and practice_done and quiz_done:
        return COMPLETED
    elif study_done and practice_done:
        return QUIZ_PENDING
    elif study_done:
        return PRACTICE_IN_PROGRESS
    elif (row.get('study_read_completed', 0) > 0 or row.get('practice_attempts', 0) > 0 or row.get('quiz_sessions_completed', 0) > 0):
        return STUDY_IN_PROGRESS

    return NOT_STARTED


def get_subtopic_progress(user_id: str, subtopic_id: str) -> Dict[str, Any]:
    """Retrieve evidence-grounded progress for a specific subtopic."""
    conn = get_db_connection()
    try:
        row = conn.execute(
            '''SELECT * FROM learning_subtopic_progress
               WHERE user_id = ? AND subtopic_id = ?''',
            (user_id, subtopic_id)
        ).fetchone()

        row_dict = dict(row) if row else {}
    finally:
        conn.close()

    # Determine parent topic_id if not present in row
    topic_id = row_dict.get('topic_id')
    if not topic_id:
        # Infer from subtopic_id pattern e.g. "topic-sql-joins-s1" -> "topic-sql-joins"
        if '-s' in subtopic_id:
            topic_id = subtopic_id.rsplit('-s', 1)[0]
        else:
            topic_id = subtopic_id

    state = _derive_subtopic_state(row_dict)
    return {
        'state': state,
        'user_id': user_id,
        'subtopic_id': subtopic_id,
        'topic_id': topic_id,
        'study_status': row_dict.get('study_status', 'not_started'),
        'study_mastery_percentage': row_dict.get('study_mastery_percentage', 0.0),
        'practice_attempts': row_dict.get('practice_attempts', 0),
        'practice_best_accuracy': row_dict.get('practice_best_accuracy', 0.0),
        'quiz_sessions_completed': row_dict.get('quiz_sessions_completed', 0),
        'quiz_best_accuracy': row_dict.get('quiz_best_accuracy', 0.0),
    }


def save_subtopic_progress(
    user_id: str,
    subtopic_id: str,
    topic_id: str,
    stage_number: Optional[int] = None,
    study_status: str = 'not_started',
    study_mastery_percentage: float = 0.0,
    study_read_completed: int = 0,
    study_check_completed: int = 0,
    practice_mastery_percentage: float = 0.0,
    practice_attempts: int = 0,
    practice_best_accuracy: float = 0.0,
    quiz_sessions_completed: int = 0,
    quiz_best_accuracy: float = 0.0,
    quiz_largest_session: int = 0
) -> bool:
    """Save or update learning subtopic progress."""
    now_iso = datetime.now(timezone.utc).isoformat()
    record_id = f"subprog-{user_id}-{subtopic_id}"

    conn = get_db_connection()
    try:
        conn.execute(
            '''INSERT INTO learning_subtopic_progress (
                   id, user_id, subtopic_id, topic_id, stage_number,
                   study_status, study_mastery_percentage, study_read_completed,
                   study_check_completed, practice_mastery_percentage,
                   practice_attempts, practice_best_accuracy, quiz_sessions_completed,
                   quiz_best_accuracy, quiz_largest_session, last_activity_at, created_at
               ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
               ON CONFLICT(user_id, subtopic_id) DO UPDATE SET
                   topic_id = excluded.topic_id,
                   stage_number = COALESCE(excluded.stage_number, learning_subtopic_progress.stage_number),
                   study_status = CASE WHEN excluded.study_status != 'not_started' THEN excluded.study_status ELSE learning_subtopic_progress.study_status END,
                   study_mastery_percentage = MAX(learning_subtopic_progress.study_mastery_percentage, excluded.study_mastery_percentage),
                   study_read_completed = MAX(learning_subtopic_progress.study_read_completed, excluded.study_read_completed),
                   study_check_completed = MAX(learning_subtopic_progress.study_check_completed, excluded.study_check_completed),
                   practice_mastery_percentage = MAX(learning_subtopic_progress.practice_mastery_percentage, excluded.practice_mastery_percentage),
                   practice_attempts = MAX(learning_subtopic_progress.practice_attempts, excluded.practice_attempts),
                   practice_best_accuracy = MAX(learning_subtopic_progress.practice_best_accuracy, excluded.practice_best_accuracy),
                   quiz_sessions_completed = MAX(learning_subtopic_progress.quiz_sessions_completed, excluded.quiz_sessions_completed),
                   quiz_best_accuracy = MAX(learning_subtopic_progress.quiz_best_accuracy, excluded.quiz_best_accuracy),
                   quiz_largest_session = MAX(learning_subtopic_progress.quiz_largest_session, excluded.quiz_largest_session),
                   last_activity_at = excluded.last_activity_at''',
            (
                record_id, user_id, subtopic_id, topic_id, stage_number,
                study_status, study_mastery_percentage, study_read_completed,
                study_check_completed, practice_mastery_percentage,
                practice_attempts, practice_best_accuracy, quiz_sessions_completed,
                quiz_best_accuracy, quiz_largest_session, now_iso, now_iso
            )
        )
        conn.commit()
        return True
    finally:
        conn.close()


def get_subtopic_progress_for_topic(user_id: str, topic_id: str) -> List[Dict[str, Any]]:
    """Retrieve progress for all subtopics of a topic in sequence order."""
    catalog = get_subtopic_catalog(topic_id)
    results = []
    for entry in catalog:
        sub_id = entry['subtopic_id']
        prog = get_subtopic_progress(user_id, sub_id)
        prog['title'] = entry.get('title', '')
        prog['sequence_order'] = entry.get('sequence_order', 1)
        results.append(prog)
    return results


def topic_progress_from_subtopics(user_id: str, topic_id: str) -> Dict[str, Any]:
    """Compute aggregate topic completion based on its subtopics."""
    sub_progresses = get_subtopic_progress_for_topic(user_id, topic_id)
    required = len(sub_progresses)
    completed = sum(1 for p in sub_progresses if p.get('state') == COMPLETED)

    return {
        'completed_subtopics': completed,
        'required_subtopics': required,
        'all_subtopics_complete': (required > 0 and completed == required)
    }
