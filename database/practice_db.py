"""
Universal Adaptive Practice Center Database Schema & Operations (Milestone 3).
Handles persistence, retrieval, and updates for:
- Practice Topics (bridged with Study Topics across universal domains)
- Practice Question Banks (topic-specific, extensible types, difficulty levels)
- Practice Sessions & Question Attempts
- User Topic Progress & Evidence-Based Mastery
- Real Daily Summaries, Streaks & Activity Calendars
- User Achievements & Gamification (XP)

Strict User & Resume Isolation: All user records partitioned by user_id/submission_id.
"""

import json
import sqlite3
from datetime import datetime, timezone, date
from typing import Optional, Dict, Any, List
from database.db import get_db_connection


def init_practice_tables(conn: sqlite3.Connection):
    """Create Universal Adaptive Practice Center tables if they do not exist."""
    cursor = conn.cursor()

    # 1. Practice Topics (bridging universal domains & study catalog)
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS practice_topics (
            id TEXT PRIMARY KEY,
            study_topic_id TEXT,
            domain TEXT NOT NULL,
            title TEXT NOT NULL,
            slug TEXT NOT NULL,
            description TEXT NOT NULL,
            icon TEXT NOT NULL,
            supported_types_json TEXT NOT NULL,
            revision_summary_json TEXT NOT NULL,
            order_index INTEGER NOT NULL DEFAULT 0,
            created_at TEXT NOT NULL
        )
    ''')
    cursor.execute('CREATE INDEX IF NOT EXISTS idx_prac_topics_domain ON practice_topics(domain)')
    cursor.execute('CREATE INDEX IF NOT EXISTS idx_prac_topics_slug ON practice_topics(slug)')
    cursor.execute('CREATE INDEX IF NOT EXISTS idx_prac_topics_study ON practice_topics(study_topic_id)')

    # 2. Practice Questions Bank
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS practice_questions (
            id TEXT PRIMARY KEY,
            topic_id TEXT NOT NULL,
            concept_id TEXT NOT NULL,
            concept_name TEXT NOT NULL,
            practice_type TEXT NOT NULL,
            difficulty TEXT NOT NULL DEFAULT 'Beginner',
            question_text TEXT NOT NULL,
            code_snippet TEXT,
            options_json TEXT,
            correct_answer_json TEXT NOT NULL,
            explanation TEXT NOT NULL,
            hints_json TEXT NOT NULL,
            metadata_json TEXT,
            created_at TEXT NOT NULL,
            FOREIGN KEY (topic_id) REFERENCES practice_topics(id) ON DELETE CASCADE
        )
    ''')
    cursor.execute('CREATE INDEX IF NOT EXISTS idx_prac_q_topic ON practice_questions(topic_id)')
    cursor.execute('CREATE INDEX IF NOT EXISTS idx_prac_q_diff ON practice_questions(difficulty)')
    cursor.execute('CREATE INDEX IF NOT EXISTS idx_prac_q_type ON practice_questions(practice_type)')

    # 3. Practice Sessions
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS practice_sessions (
            id TEXT PRIMARY KEY,
            user_id TEXT NOT NULL,
            topic_id TEXT NOT NULL,
            practice_type TEXT NOT NULL DEFAULT 'all',
            difficulty TEXT NOT NULL DEFAULT 'Beginner',
            total_questions INTEGER NOT NULL DEFAULT 5,
            current_question_index INTEGER NOT NULL DEFAULT 0,
            correct_count INTEGER NOT NULL DEFAULT 0,
            incorrect_count INTEGER NOT NULL DEFAULT 0,
            skipped_count INTEGER NOT NULL DEFAULT 0,
            hints_used INTEGER NOT NULL DEFAULT 0,
            status TEXT NOT NULL DEFAULT 'in_progress',
            started_at TEXT NOT NULL,
            completed_at TEXT,
            time_spent_seconds INTEGER NOT NULL DEFAULT 0,
            xp_earned INTEGER NOT NULL DEFAULT 0,
            FOREIGN KEY (topic_id) REFERENCES practice_topics(id) ON DELETE CASCADE
        )
    ''')
    cursor.execute('CREATE INDEX IF NOT EXISTS idx_prac_sess_user ON practice_sessions(user_id)')
    cursor.execute('CREATE INDEX IF NOT EXISTS idx_prac_sess_topic ON practice_sessions(topic_id)')

    # 4. Individual Question Attempts within a Session
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS practice_attempts (
            id TEXT PRIMARY KEY,
            session_id TEXT NOT NULL,
            user_id TEXT NOT NULL,
            question_id TEXT NOT NULL,
            user_answer_json TEXT,
            is_correct INTEGER NOT NULL,
            hints_revealed INTEGER NOT NULL DEFAULT 0,
            time_spent_seconds INTEGER NOT NULL DEFAULT 0,
            feedback_text TEXT,
            created_at TEXT NOT NULL,
            FOREIGN KEY (session_id) REFERENCES practice_sessions(id) ON DELETE CASCADE,
            FOREIGN KEY (question_id) REFERENCES practice_questions(id) ON DELETE CASCADE
        )
    ''')
    cursor.execute('CREATE INDEX IF NOT EXISTS idx_prac_att_sess ON practice_attempts(session_id)')
    cursor.execute('CREATE INDEX IF NOT EXISTS idx_prac_att_user ON practice_attempts(user_id)')

    # 5. User Topic Progress & Mastery
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS practice_user_topic_progress (
            id TEXT PRIMARY KEY,
            user_id TEXT NOT NULL,
            topic_id TEXT NOT NULL,
            mastery_percentage REAL NOT NULL DEFAULT 0.0,
            total_exercises_attempted INTEGER NOT NULL DEFAULT 0,
            total_exercises_correct INTEGER NOT NULL DEFAULT 0,
            best_accuracy REAL NOT NULL DEFAULT 0.0,
            recent_accuracy REAL NOT NULL DEFAULT 0.0,
            previous_accuracy REAL NOT NULL DEFAULT 0.0,
            total_time_seconds INTEGER NOT NULL DEFAULT 0,
            last_practiced_at TEXT NOT NULL,
            UNIQUE(user_id, topic_id),
            FOREIGN KEY (topic_id) REFERENCES practice_topics(id) ON DELETE CASCADE
        )
    ''')
    cursor.execute('CREATE INDEX IF NOT EXISTS idx_prac_utp_user ON practice_user_topic_progress(user_id)')
    cursor.execute('CREATE INDEX IF NOT EXISTS idx_prac_utp_topic ON practice_user_topic_progress(topic_id)')

    # 6. Real Daily Practice Summary
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS practice_user_daily_summary (
            id TEXT PRIMARY KEY,
            user_id TEXT NOT NULL,
            activity_date TEXT NOT NULL,
            exercises_attempted INTEGER NOT NULL DEFAULT 0,
            exercises_correct INTEGER NOT NULL DEFAULT 0,
            practice_minutes INTEGER NOT NULL DEFAULT 0,
            daily_goal_target_exercises INTEGER NOT NULL DEFAULT 10,
            daily_goal_target_minutes INTEGER NOT NULL DEFAULT 15,
            daily_goal_completed INTEGER NOT NULL DEFAULT 0,
            xp_earned INTEGER NOT NULL DEFAULT 0,
            UNIQUE(user_id, activity_date)
        )
    ''')
    cursor.execute('CREATE INDEX IF NOT EXISTS idx_prac_uds_user ON practice_user_daily_summary(user_id)')
    cursor.execute('CREATE INDEX IF NOT EXISTS idx_prac_uds_date ON practice_user_daily_summary(activity_date)')

    # 7. User Practice Streaks & Total XP
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS practice_user_streaks (
            user_id TEXT PRIMARY KEY,
            current_streak INTEGER NOT NULL DEFAULT 0,
            longest_streak INTEGER NOT NULL DEFAULT 0,
            last_activity_date TEXT,
            total_xp INTEGER NOT NULL DEFAULT 0,
            updated_at TEXT NOT NULL
        )
    ''')

    # 8. User Practice Achievements
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS practice_user_achievements (
            id TEXT PRIMARY KEY,
            user_id TEXT NOT NULL,
            achievement_key TEXT NOT NULL,
            title TEXT NOT NULL,
            description TEXT NOT NULL,
            icon TEXT NOT NULL,
            xp_reward INTEGER NOT NULL DEFAULT 25,
            unlocked_at TEXT NOT NULL,
            UNIQUE(user_id, achievement_key)
        )
    ''')
    cursor.execute('CREATE INDEX IF NOT EXISTS idx_prac_ach_user ON practice_user_achievements(user_id)')


# =============================================================================
# Topic & Catalog Operations
# =============================================================================

def get_all_practice_topics(domain: Optional[str] = None, search: Optional[str] = None) -> List[Dict[str, Any]]:
    """Retrieve practice topics filtered by domain or search keyword."""
    conn = get_db_connection()
    try:
        cursor = conn.cursor()
        query = "SELECT * FROM practice_topics WHERE 1=1"
        params = []
        if domain and domain.lower() != 'all':
            query += " AND LOWER(domain) = LOWER(?)"
            params.append(domain)
        if search:
            query += " AND (LOWER(title) LIKE LOWER(?) OR LOWER(description) LIKE LOWER(?))"
            pattern = f"%{search}%"
            params.extend([pattern, pattern])
        query += " ORDER BY order_index ASC, title ASC"
        cursor.execute(query, params)
        rows = cursor.fetchall()
        result = []
        for r in rows:
            d = dict(r)
            d['supported_types'] = json.loads(d.get('supported_types_json') or '[]')
            d['revision_summary'] = json.loads(d.get('revision_summary_json') or '{}')
            result.append(d)
        return result
    finally:
        conn.close()


def get_practice_topic_by_id(topic_id_or_slug: str) -> Optional[Dict[str, Any]]:
    """Fetch a single practice topic by ID or slug."""
    conn = get_db_connection()
    try:
        cursor = conn.cursor()
        cursor.execute(
            "SELECT * FROM practice_topics WHERE id = ? OR slug = ? LIMIT 1",
            (topic_id_or_slug, topic_id_or_slug)
        )
        row = cursor.fetchone()
        if not row:
            return None
        d = dict(row)
        d['supported_types'] = json.loads(d.get('supported_types_json') or '[]')
        d['revision_summary'] = json.loads(d.get('revision_summary_json') or '{}')
        return d
    finally:
        conn.close()


def get_questions_for_topic(
    topic_id: str,
    difficulty: Optional[str] = None,
    practice_type: Optional[str] = None,
    limit: int = 10
) -> List[Dict[str, Any]]:
    """Retrieve testable questions for a topic matching criteria."""
    conn = get_db_connection()
    try:
        cursor = conn.cursor()
        query = "SELECT * FROM practice_questions WHERE topic_id = ?"
        params = [topic_id]

        if difficulty and difficulty.lower() != 'all':
            query += " AND LOWER(difficulty) = LOWER(?)"
            params.append(difficulty)

        if practice_type and practice_type.lower() != 'all':
            query += " AND LOWER(practice_type) = LOWER(?)"
            params.append(practice_type)

        query += " ORDER BY id ASC LIMIT ?"
        params.append(limit)

        cursor.execute(query, params)
        rows = cursor.fetchall()
        results = []
        for r in rows:
            d = dict(r)
            d['options'] = json.loads(d.get('options_json') or '[]')
            d['correct_answer'] = json.loads(d.get('correct_answer_json') or 'null')
            d['hints'] = json.loads(d.get('hints_json') or '[]')
            d['metadata'] = json.loads(d.get('metadata_json') or '{}')
            results.append(d)
        return results
    finally:
        conn.close()


def get_question_by_id(question_id: str) -> Optional[Dict[str, Any]]:
    """Retrieve a single question by its unique ID."""
    conn = get_db_connection()
    try:
        cursor = conn.cursor()
        cursor.execute("SELECT * FROM practice_questions WHERE id = ? LIMIT 1", (question_id,))
        row = cursor.fetchone()
        if not row:
            return None
        d = dict(row)
        d['options'] = json.loads(d.get('options_json') or '[]')
        d['correct_answer'] = json.loads(d.get('correct_answer_json') or 'null')
        d['hints'] = json.loads(d.get('hints_json') or '[]')
        d['metadata'] = json.loads(d.get('metadata_json') or '{}')
        return d
    finally:
        conn.close()


# =============================================================================
# Practice Session Operations
# =============================================================================

def create_practice_session(
    session_id: str,
    user_id: str,
    topic_id: str,
    practice_type: str,
    difficulty: str,
    total_questions: int
) -> Dict[str, Any]:
    """Persist a new practice session record."""
    conn = get_db_connection()
    try:
        cursor = conn.cursor()
        now_iso = datetime.now(timezone.utc).isoformat()
        cursor.execute('''
            INSERT INTO practice_sessions (
                id, user_id, topic_id, practice_type, difficulty,
                total_questions, current_question_index, correct_count,
                incorrect_count, skipped_count, hints_used, status,
                started_at, time_spent_seconds, xp_earned
            ) VALUES (?, ?, ?, ?, ?, ?, 0, 0, 0, 0, 0, 'in_progress', ?, 0, 0)
        ''', (session_id, user_id, topic_id, practice_type, difficulty, total_questions, now_iso))
        conn.commit()
        return get_practice_session(session_id)
    finally:
        conn.close()


def get_practice_session(session_id: str) -> Optional[Dict[str, Any]]:
    """Retrieve a practice session by ID."""
    conn = get_db_connection()
    try:
        cursor = conn.cursor()
        cursor.execute("SELECT * FROM practice_sessions WHERE id = ? LIMIT 1", (session_id,))
        row = cursor.fetchone()
        return dict(row) if row else None
    finally:
        conn.close()


def update_practice_session_progress(
    session_id: str,
    current_index: int,
    correct_count: int,
    incorrect_count: int,
    skipped_count: int,
    hints_used: int,
    time_spent: int
) -> None:
    """Update running metrics for an in-progress session."""
    conn = get_db_connection()
    try:
        cursor = conn.cursor()
        cursor.execute('''
            UPDATE practice_sessions
            SET current_question_index = ?,
                correct_count = ?,
                incorrect_count = ?,
                skipped_count = ?,
                hints_used = ?,
                time_spent_seconds = ?
            WHERE id = ?
        ''', (current_index, correct_count, incorrect_count, skipped_count, hints_used, time_spent, session_id))
        conn.commit()
    finally:
        conn.close()


def complete_practice_session(
    session_id: str,
    xp_earned: int,
    time_spent: int
) -> Optional[Dict[str, Any]]:
    """Mark a practice session as completed with final XP and duration."""
    conn = get_db_connection()
    try:
        cursor = conn.cursor()
        now_iso = datetime.now(timezone.utc).isoformat()
        cursor.execute('''
            UPDATE practice_sessions
            SET status = 'completed',
                completed_at = ?,
                xp_earned = ?,
                time_spent_seconds = ?
            WHERE id = ?
        ''', (now_iso, xp_earned, time_spent, session_id))
        conn.commit()
        return get_practice_session(session_id)
    finally:
        conn.close()


def save_practice_attempt(
    attempt_id: str,
    session_id: str,
    user_id: str,
    question_id: str,
    user_answer: Any,
    is_correct: bool,
    hints_revealed: int,
    time_spent: int,
    feedback_text: str
) -> None:
    """Save an individual answer attempt with feedback."""
    conn = get_db_connection()
    try:
        cursor = conn.cursor()
        now_iso = datetime.now(timezone.utc).isoformat()
        cursor.execute('''
            INSERT INTO practice_attempts (
                id, session_id, user_id, question_id,
                user_answer_json, is_correct, hints_revealed,
                time_spent_seconds, feedback_text, created_at
            ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
        ''', (
            attempt_id, session_id, user_id, question_id,
            json.dumps(user_answer), 1 if is_correct else 0,
            hints_revealed, time_spent, feedback_text, now_iso
        ))
        conn.commit()
    finally:
        conn.close()


def get_attempts_for_session(session_id: str) -> List[Dict[str, Any]]:
    """Fetch all question attempts for a given practice session."""
    conn = get_db_connection()
    try:
        cursor = conn.cursor()
        cursor.execute('''
            SELECT * FROM practice_attempts WHERE session_id = ? ORDER BY created_at ASC
        ''', (session_id,))
        rows = cursor.fetchall()
        result = []
        for r in rows:
            d = dict(r)
            d['user_answer'] = json.loads(d.get('user_answer_json') or 'null')
            d['is_correct'] = bool(d.get('is_correct'))
            result.append(d)
        return result
    finally:
        conn.close()


# =============================================================================
# User Mastery & Progress Operations
# =============================================================================

def get_user_topic_progress(user_id: str, topic_id: str) -> Optional[Dict[str, Any]]:
    """Retrieve a user's mastery progress for a specific topic."""
    conn = get_db_connection()
    try:
        cursor = conn.cursor()
        cursor.execute('''
            SELECT * FROM practice_user_topic_progress
            WHERE user_id = ? AND topic_id = ? LIMIT 1
        ''', (user_id, topic_id))
        row = cursor.fetchone()
        return dict(row) if row else None
    finally:
        conn.close()


def get_all_user_topic_progress(user_id: str) -> List[Dict[str, Any]]:
    """Retrieve all topic progress records for a user."""
    conn = get_db_connection()
    try:
        cursor = conn.cursor()
        cursor.execute('''
            SELECT p.*, t.title as topic_title, t.domain, t.icon as topic_icon
            FROM practice_user_topic_progress p
            JOIN practice_topics t ON p.topic_id = t.id
            WHERE p.user_id = ?
            ORDER BY p.last_practiced_at DESC
        ''', (user_id,))
        return [dict(r) for r in cursor.fetchall()]
    finally:
        conn.close()


def update_user_topic_mastery(
    user_id: str,
    topic_id: str,
    session_exercises: int,
    session_correct: int,
    session_time_seconds: int
) -> Dict[str, Any]:
    """
    Evidence-based mastery calculation based on real session performance.
    Tracks previous_accuracy vs recent_accuracy to detect genuine improvement.
    """
    conn = get_db_connection()
    try:
        cursor = conn.cursor()
        now_iso = datetime.now(timezone.utc).isoformat()
        session_accuracy = round((session_correct / max(session_exercises, 1)) * 100.0, 1)

        cursor.execute('''
            SELECT * FROM practice_user_topic_progress
            WHERE user_id = ? AND topic_id = ? LIMIT 1
        ''', (user_id, topic_id))
        existing = cursor.fetchone()

        if existing:
            tot_att = existing['total_exercises_attempted'] + session_exercises
            tot_cor = existing['total_exercises_correct'] + session_correct
            tot_time = existing['total_time_seconds'] + session_time_seconds
            prev_acc = existing['recent_accuracy']
            recent_acc = session_accuracy
            best_acc = max(existing['best_accuracy'], session_accuracy)

            # Evidence-based mastery: weighted formula combining lifetime accuracy,
            # exercise volume confidence (up to 20 exercises = 1.0), and recent form
            lifetime_acc = (tot_cor / max(tot_att, 1)) * 100.0
            volume_factor = min(tot_att / 20.0, 1.0)
            mastery = round((lifetime_acc * 0.6 + recent_acc * 0.4) * volume_factor, 1)

            cursor.execute('''
                UPDATE practice_user_topic_progress
                SET mastery_percentage = ?,
                    total_exercises_attempted = ?,
                    total_exercises_correct = ?,
                    best_accuracy = ?,
                    recent_accuracy = ?,
                    previous_accuracy = ?,
                    total_time_seconds = ?,
                    last_practiced_at = ?
                WHERE user_id = ? AND topic_id = ?
            ''', (mastery, tot_att, tot_cor, best_acc, recent_acc, prev_acc, tot_time, now_iso, user_id, topic_id))
        else:
            rec_id = f"utp_{user_id}_{topic_id}"
            volume_factor = min(session_exercises / 20.0, 1.0)
            mastery = round(session_accuracy * volume_factor, 1)
            cursor.execute('''
                INSERT INTO practice_user_topic_progress (
                    id, user_id, topic_id, mastery_percentage,
                    total_exercises_attempted, total_exercises_correct,
                    best_accuracy, recent_accuracy, previous_accuracy,
                    total_time_seconds, last_practiced_at
                ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, 0.0, ?, ?)
            ''', (
                rec_id, user_id, topic_id, mastery,
                session_exercises, session_correct,
                session_accuracy, session_accuracy,
                session_time_seconds, now_iso
            ))

        conn.commit()
        return get_user_topic_progress(user_id, topic_id)
    finally:
        conn.close()


# =============================================================================
# Daily Practice Summary, Streak & XP Operations
# =============================================================================

def get_or_create_daily_summary(user_id: str, target_date: Optional[str] = None) -> Dict[str, Any]:
    """Retrieve or initialize today's real practice summary."""
    conn = get_db_connection()
    try:
        cursor = conn.cursor()
        today_str = target_date or date.today().isoformat()
        cursor.execute('''
            SELECT * FROM practice_user_daily_summary
            WHERE user_id = ? AND activity_date = ? LIMIT 1
        ''', (user_id, today_str))
        row = cursor.fetchone()
        if row:
            return dict(row)

        summary_id = f"uds_{user_id}_{today_str}"
        cursor.execute('''
            INSERT INTO practice_user_daily_summary (
                id, user_id, activity_date, exercises_attempted,
                exercises_correct, practice_minutes, daily_goal_target_exercises,
                daily_goal_target_minutes, daily_goal_completed, xp_earned
            ) VALUES (?, ?, ?, 0, 0, 0, 10, 15, 0, 0)
        ''', (summary_id, user_id, today_str))
        conn.commit()

        cursor.execute("SELECT * FROM practice_user_daily_summary WHERE id = ? LIMIT 1", (summary_id,))
        return dict(cursor.fetchone())
    finally:
        conn.close()


def update_daily_summary_activity(
    user_id: str,
    exercises_done: int,
    exercises_correct: int,
    minutes_spent: int,
    xp_gained: int
) -> Dict[str, Any]:
    """Update today's practice summary and determine if daily goal was reached."""
    conn = get_db_connection()
    try:
        cursor = conn.cursor()
        today_str = date.today().isoformat()
        curr = get_or_create_daily_summary(user_id, today_str)

        new_att = curr['exercises_attempted'] + exercises_done
        new_cor = curr['exercises_correct'] + exercises_correct
        new_mins = curr['practice_minutes'] + minutes_spent
        new_xp = curr['xp_earned'] + xp_gained
        goal_met = 1 if (new_att >= curr['daily_goal_target_exercises'] or new_mins >= curr['daily_goal_target_minutes']) else 0

        cursor.execute('''
            UPDATE practice_user_daily_summary
            SET exercises_attempted = ?,
                exercises_correct = ?,
                practice_minutes = ?,
                daily_goal_completed = ?,
                xp_earned = ?
            WHERE user_id = ? AND activity_date = ?
        ''', (new_att, new_cor, new_mins, goal_met, new_xp, user_id, today_str))
        conn.commit()

        # Update streak & total XP
        update_user_streak_and_xp(user_id, xp_gained)

        return get_or_create_daily_summary(user_id, today_str)
    finally:
        conn.close()


def get_user_weekly_activity(user_id: str) -> List[Dict[str, Any]]:
    """Retrieve 7-day activity history for the week."""
    conn = get_db_connection()
    try:
        cursor = conn.cursor()
        cursor.execute('''
            SELECT * FROM practice_user_daily_summary
            WHERE user_id = ?
            ORDER BY activity_date DESC LIMIT 7
        ''', (user_id,))
        return [dict(r) for r in cursor.fetchall()]
    finally:
        conn.close()


def get_user_streak_info(user_id: str) -> Dict[str, Any]:
    """Retrieve real user streak and total XP."""
    conn = get_db_connection()
    try:
        cursor = conn.cursor()
        cursor.execute("SELECT * FROM practice_user_streaks WHERE user_id = ? LIMIT 1", (user_id,))
        row = cursor.fetchone()
        if row:
            return dict(row)
        # Initialize zero streak
        now_iso = datetime.now(timezone.utc).isoformat()
        cursor.execute('''
            INSERT INTO practice_user_streaks (
                user_id, current_streak, longest_streak, last_activity_date, total_xp, updated_at
            ) VALUES (?, 0, 0, NULL, 0, ?)
        ''', (user_id, now_iso))
        conn.commit()
        return {
            'user_id': user_id,
            'current_streak': 0,
            'longest_streak': 0,
            'last_activity_date': None,
            'total_xp': 0,
            'updated_at': now_iso
        }
    finally:
        conn.close()


def update_user_streak_and_xp(user_id: str, xp_to_add: int) -> Dict[str, Any]:
    """Update streak on real practice activity."""
    conn = get_db_connection()
    try:
        cursor = conn.cursor()
        today_date = date.today()
        today_str = today_date.isoformat()
        now_iso = datetime.now(timezone.utc).isoformat()

        cursor.execute("SELECT * FROM practice_user_streaks WHERE user_id = ? LIMIT 1", (user_id,))
        row = cursor.fetchone()

        if not row:
            cursor.execute('''
                INSERT INTO practice_user_streaks (
                    user_id, current_streak, longest_streak, last_activity_date, total_xp, updated_at
                ) VALUES (?, 1, 1, ?, ?, ?)
            ''', (user_id, today_str, xp_to_add, now_iso))
        else:
            last_date_str = row['last_activity_date']
            curr_streak = row['current_streak']
            long_streak = row['longest_streak']
            tot_xp = row['total_xp'] + xp_to_add

            if last_date_str:
                last_date = date.fromisoformat(last_date_str)
                days_diff = (today_date - last_date).days
                if days_diff == 1:
                    curr_streak += 1
                elif days_diff > 1:
                    curr_streak = 1  # Streak reset
                # If days_diff == 0, keep same streak
            else:
                curr_streak = 1

            long_streak = max(long_streak, curr_streak)

            cursor.execute('''
                UPDATE practice_user_streaks
                SET current_streak = ?,
                    longest_streak = ?,
                    last_activity_date = ?,
                    total_xp = ?,
                    updated_at = ?
                WHERE user_id = ?
            ''', (curr_streak, long_streak, today_str, tot_xp, now_iso, user_id))

        conn.commit()
        return get_user_streak_info(user_id)
    finally:
        conn.close()


# =============================================================================
# Practice History & Achievements Operations
# =============================================================================

def get_recent_practice_sessions(user_id: str, limit: int = 5) -> List[Dict[str, Any]]:
    """Retrieve a learner's recent practice sessions."""
    conn = get_db_connection()
    try:
        cursor = conn.cursor()
        cursor.execute('''
            SELECT s.*, t.title as topic_title, t.domain, t.icon as topic_icon
            FROM practice_sessions s
            JOIN practice_topics t ON s.topic_id = t.id
            WHERE s.user_id = ?
            ORDER BY s.started_at DESC LIMIT ?
        ''', (user_id, limit))
        rows = cursor.fetchall()
        result = []
        for r in rows:
            d = dict(r)
            tot = d.get('correct_count', 0) + d.get('incorrect_count', 0)
            d['accuracy'] = round((d.get('correct_count', 0) / max(tot, 1)) * 100.0, 1)
            result.append(d)
        return result
    finally:
        conn.close()


def unlock_achievement_if_new(
    user_id: str,
    key: str,
    title: str,
    description: str,
    icon: str,
    xp_reward: int = 25
) -> Optional[Dict[str, Any]]:
    """Award an achievement if not already earned."""
    conn = get_db_connection()
    try:
        cursor = conn.cursor()
        cursor.execute('''
            SELECT * FROM practice_user_achievements
            WHERE user_id = ? AND achievement_key = ? LIMIT 1
        ''', (user_id, key))
        if cursor.fetchone():
            return None  # Already unlocked

        ach_id = f"ach_{user_id}_{key}"
        now_iso = datetime.now(timezone.utc).isoformat()
        cursor.execute('''
            INSERT INTO practice_user_achievements (
                id, user_id, achievement_key, title, description, icon, xp_reward, unlocked_at
            ) VALUES (?, ?, ?, ?, ?, ?, ?, ?)
        ''', (ach_id, user_id, key, title, description, icon, xp_reward, now_iso))
        conn.commit()

        # Award XP for achievement
        update_user_streak_and_xp(user_id, xp_reward)

        return {
            'id': ach_id,
            'user_id': user_id,
            'achievement_key': key,
            'title': title,
            'description': description,
            'icon': icon,
            'xp_reward': xp_reward,
            'unlocked_at': now_iso
        }
    finally:
        conn.close()


def get_user_achievements(user_id: str) -> List[Dict[str, Any]]:
    """Retrieve unlocked achievements for a user."""
    conn = get_db_connection()
    try:
        cursor = conn.cursor()
        cursor.execute('''
            SELECT * FROM practice_user_achievements
            WHERE user_id = ? ORDER BY unlocked_at DESC
        ''', (user_id,))
        return [dict(r) for r in cursor.fetchall()]
    finally:
        conn.close()
