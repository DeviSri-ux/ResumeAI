"""
Study Center Service Layer for ResumeAI (Milestone 2).
Provides business logic for:
- Seeding and querying the Universal Curriculum Catalog
- Progressive learning retrieval (Beginner, Intermediate, Advanced)
- Educational knowledge checks and instant feedback
- Transparent mastery scoring (Understanding 40% + Practice 30% + Knowledge Check 30%)
- Real learning metrics and note-taking
"""

import json
import logging
from datetime import datetime, timezone
from typing import Dict, Any, List, Optional

from database.db import get_db_connection
from database.study_db import (
    get_all_courses,
    get_course_details,
    get_topic_by_id_or_slug,
    search_study_topics,
    get_user_progress_for_topic,
    upsert_user_progress,
    get_user_learning_summary_db,
    save_user_study_note,
    get_user_study_note,
    record_study_streak_activity
)
from services.study_center.seed_catalog import SEED_COURSES

logger = logging.getLogger(__name__)


def seed_database_if_needed(force: bool = False):
    """Seed the database with the universal multi-disciplinary catalog, adding any missing courses or topics."""
    conn = get_db_connection()
    try:
        cursor = conn.cursor()
        if not force:
            cursor.execute("SELECT count(*) as cnt FROM study_courses")
            c_row = cursor.fetchone()
            if c_row and c_row['cnt'] > 0:
                return

        now_iso = datetime.now(timezone.utc).isoformat()

        for course in SEED_COURSES:
            cursor.execute('''
                INSERT OR IGNORE INTO study_courses (id, title, category, description, icon, level, badge, order_index, created_at)
                VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)
            ''', (
                course['id'], course['title'], course['category'], course['description'],
                course['icon'], course.get('level', 'All Levels'), course.get('badge'),
                course.get('order_index', 0), now_iso
            ))

            for subj in course.get('subjects', []):
                cursor.execute('''
                    INSERT OR IGNORE INTO study_subjects (id, course_id, title, description, icon, order_index, created_at)
                    VALUES (?, ?, ?, ?, ?, ?, ?)
                ''', (
                    subj['id'], course['id'], subj['title'], subj['description'],
                    subj['icon'], subj.get('order_index', 0), now_iso
                ))

                for mod in subj.get('modules', []):
                    cursor.execute('''
                        INSERT OR IGNORE INTO study_modules (id, subject_id, title, description, order_index, created_at)
                        VALUES (?, ?, ?, ?, ?, ?)
                    ''', (
                        mod['id'], subj['id'], mod['title'], mod.get('description', ''),
                        mod.get('order_index', 0), now_iso
                    ))

                    for topic in mod.get('topics', []):
                        cursor.execute('''
                            INSERT OR IGNORE INTO study_topics (
                                id, module_id, subject_id, course_id, title, slug, summary,
                                est_minutes, difficulty, content_json, visual_type, visual_data, created_at
                            ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
                        ''', (
                            topic['id'], mod['id'], subj['id'], course['id'],
                            topic['title'], topic['slug'], topic['summary'],
                            topic.get('est_minutes', 15), topic.get('difficulty', 'Beginner'),
                            json.dumps(topic['content']), topic.get('visual_type', 'none'),
                            topic.get('visual_data', ''), now_iso
                        ))

                        for kc in topic.get('knowledge_checks', []):
                            cursor.execute('''
                                INSERT OR IGNORE INTO study_knowledge_checks (
                                    id, topic_id, question, options_json, correct_index,
                                    explanation, concept_tested, order_index
                                ) VALUES (?, ?, ?, ?, ?, ?, ?, ?)
                            ''', (
                                kc['id'], topic['id'], kc['question'],
                                json.dumps(kc['options']), kc['correct_index'],
                                kc['explanation'], kc['concept_tested'],
                                kc.get('order_index', 0)
                            ))

        conn.commit()

        logger.info("Universal catalog seeded successfully.")
    except Exception as e:
        conn.rollback()
        logger.exception(f"Failed to seed study catalog: {e}")
    finally:
        conn.close()


def get_all_categories() -> List[str]:
    """Return distinct course categories available in the curriculum."""
    conn = get_db_connection()
    try:
        cursor = conn.cursor()
        cursor.execute("SELECT DISTINCT category FROM study_courses ORDER BY category ASC")
        return [r['category'] for r in cursor.fetchall()]
    finally:
        conn.close()


def list_courses(category: Optional[str] = None, search: Optional[str] = None) -> List[Dict[str, Any]]:
    """Retrieve courses with counts of subjects and topics."""
    seed_database_if_needed()
    courses = get_all_courses(category=category, search=search)
    conn = get_db_connection()
    try:
        cursor = conn.cursor()
        for c in courses:
            cursor.execute("SELECT COUNT(*) as cnt FROM study_subjects WHERE course_id = ?", (c['id'],))
            s_row = cursor.fetchone()
            c['subject_count'] = s_row['cnt'] if s_row else 0

            cursor.execute("SELECT COUNT(*) as cnt FROM study_topics WHERE course_id = ?", (c['id'],))
            t_row = cursor.fetchone()
            c['topic_count'] = t_row['cnt'] if t_row else 0
        return courses
    finally:
        conn.close()


def get_course(course_id: str) -> Optional[Dict[str, Any]]:
    """Retrieve single course hierarchy."""
    seed_database_if_needed()
    return get_course_details(course_id)


def get_topic(identifier: str, user_id: Optional[str] = None) -> Optional[Dict[str, Any]]:
    """Retrieve complete topic with user-specific progress, notes, and level."""
    seed_database_if_needed()
    topic = get_topic_by_id_or_slug(identifier)
    if not topic:
        return None

    if user_id:
        # Load progress
        progress = get_user_progress_for_topic(user_id, topic['id'])
        topic['user_progress'] = progress
        # Load note
        note = get_user_study_note(user_id, topic['id'])
        topic['user_note'] = note or ""
    else:
        topic['user_progress'] = None
        topic['user_note'] = ""

    return topic


def search_catalog(query: str) -> List[Dict[str, Any]]:
    """Search catalog across topics, subjects, and courses."""
    seed_database_if_needed()
    return search_study_topics(query)


def get_user_learning_summary(user_id: str) -> Dict[str, Any]:
    """Retrieve real user progress metrics."""
    seed_database_if_needed()
    return get_user_learning_summary_db(user_id)


def get_user_channel_metrics(user_id: str) -> Dict[str, Any]:
    """
    Return separate, truthful Study / Practice / Quiz / Overall percentages.

    Each value is derived from this account's own recorded activity only.
    A channel with no activity reports 0 and is excluded from Overall.
    """
    seed_database_if_needed()
    from database.study_db import get_user_channel_metrics_db
    return get_user_channel_metrics_db(user_id)


def save_note(user_id: str, topic_id: str, note_text: str) -> Dict[str, Any]:
    """Save or update student personal notes."""
    seed_database_if_needed()
    save_user_study_note(user_id, topic_id, note_text)
    return {"status": "success", "message": "Note saved successfully"}


def update_reading_progress(user_id: str, topic_id: str, level: str = 'intermediate') -> Dict[str, Any]:
    """Mark reading section as studied."""
    seed_database_if_needed()
    progress = upsert_user_progress(
        user_id=user_id,
        topic_id=topic_id,
        status='in_progress',
        current_level=level,
        read_completed=1,
        understanding_score=80.0
    )
    record_study_streak_activity(user_id=user_id, minutes=10, xp=15)
    return progress


def update_practice_progress(user_id: str, topic_id: str) -> Dict[str, Any]:
    """Mark try-it-yourself practice section completed."""
    seed_database_if_needed()
    progress = upsert_user_progress(
        user_id=user_id,
        topic_id=topic_id,
        practice_completed=1,
        practice_score=85.0
    )
    record_study_streak_activity(user_id=user_id, minutes=5, xp=15)
    return progress


def evaluate_knowledge_check(
    user_id: str,
    topic_id: str,
    answers: Dict[str, Any]
) -> Dict[str, Any]:
    """
    Evaluate student's answers to the 3-5 concept verification questions.
    Returns:
    - score percentage (0 - 100)
    - list of detailed question evaluations with explanations
    - updated user progress and transparent mastery calculation
    """
    seed_database_if_needed()
    topic = get_topic_by_id_or_slug(topic_id)
    if not topic:
        return {"error": "Topic not found"}

    questions = topic.get('knowledge_checks', [])
    if not questions:
        return {"error": "No knowledge check questions found for this topic"}

    total_questions = len(questions)
    correct_count = 0
    detailed_results = []

    for q in questions:
        q_id = q['id']
        correct_idx = q['correct_index']
        user_ans = answers.get(q_id)
        is_correct = False
        if user_ans is not None:
            try:
                is_correct = int(user_ans) == int(correct_idx)
            except (ValueError, TypeError):
                is_correct = False

        if is_correct:
            correct_count += 1

        detailed_results.append({
            "question_id": q_id,
            "question": q['question'],
            "user_answer": user_ans,
            "correct_index": correct_idx,
            "is_correct": is_correct,
            "explanation": q['explanation'],
            "concept_tested": q['concept_tested']
        })

    score_pct = round((correct_count / total_questions) * 100.0, 1)

    # Upsert user progress with the knowledge check score
    new_progress = upsert_user_progress(
        user_id=user_id,
        topic_id=topic['id'],
        check_completed=1,
        check_score=score_pct
    )

    # Award XP and update streak based on real assessment completion
    xp_earned = 25 if score_pct >= 70.0 else 10
    curr_streak = record_study_streak_activity(user_id=user_id, minutes=10, xp=xp_earned)

    return {
        "score_percentage": score_pct,
        "correct_count": correct_count,
        "total_questions": total_questions,
        "passed": score_pct >= 70.0,
        "feedback": "Concept understood! Excellent work." if score_pct >= 70.0 else "Let's review this concept to strengthen your understanding.",
        "detailed_results": detailed_results,
        "progress": new_progress,
        "xp_earned": xp_earned,
        "streak_days": curr_streak
    }
