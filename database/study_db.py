"""
Study Center Database Schema and Operations for ResumeAI (Milestone 2).
Handles persistence, retrieval, and updates for:
- Universal Courses (B.Tech, Programming, Mathematics, Electronics, Aptitude, English, Skills)
- Subjects & Modules
- Topics with progressive learning content (Beginner, Intermediate, Advanced)
- Visual learning definitions
- Knowledge checks (3-5 targeted concept verification questions)
- Student progress, mastery metrics, and personal study notes
"""

import json
import sqlite3
from datetime import datetime, timezone
from typing import Optional, Dict, Any, List
from database.db import get_db_connection


def init_study_tables(conn: sqlite3.Connection):
    """Create Universal Study Center tables if they do not exist."""
    cursor = conn.cursor()

    # 1. Universal Courses / Disciplines
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS study_courses (
            id TEXT PRIMARY KEY,
            title TEXT NOT NULL,
            category TEXT NOT NULL,
            description TEXT NOT NULL,
            icon TEXT NOT NULL,
            level TEXT NOT NULL DEFAULT 'All Levels',
            badge TEXT,
            order_index INTEGER NOT NULL DEFAULT 0,
            created_at TEXT NOT NULL
        )
    ''')
    cursor.execute('CREATE INDEX IF NOT EXISTS idx_study_courses_cat ON study_courses(category)')

    # 2. Subjects within Courses
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS study_subjects (
            id TEXT PRIMARY KEY,
            course_id TEXT NOT NULL,
            title TEXT NOT NULL,
            description TEXT NOT NULL,
            icon TEXT NOT NULL,
            order_index INTEGER NOT NULL DEFAULT 0,
            created_at TEXT NOT NULL,
            FOREIGN KEY (course_id) REFERENCES study_courses(id) ON DELETE CASCADE
        )
    ''')
    cursor.execute('CREATE INDEX IF NOT EXISTS idx_study_subjects_course ON study_subjects(course_id)')

    # 3. Modules within Subjects
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS study_modules (
            id TEXT PRIMARY KEY,
            subject_id TEXT NOT NULL,
            title TEXT NOT NULL,
            description TEXT,
            order_index INTEGER NOT NULL DEFAULT 0,
            created_at TEXT NOT NULL,
            FOREIGN KEY (subject_id) REFERENCES study_subjects(id) ON DELETE CASCADE
        )
    ''')
    cursor.execute('CREATE INDEX IF NOT EXISTS idx_study_modules_subj ON study_modules(subject_id)')

    # 4. Topics within Modules
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS study_topics (
            id TEXT PRIMARY KEY,
            module_id TEXT NOT NULL,
            subject_id TEXT NOT NULL,
            course_id TEXT NOT NULL,
            title TEXT NOT NULL,
            slug TEXT NOT NULL,
            summary TEXT NOT NULL,
            est_minutes INTEGER NOT NULL DEFAULT 15,
            difficulty TEXT NOT NULL DEFAULT 'Beginner',
            content_json TEXT NOT NULL,
            visual_type TEXT DEFAULT 'none',
            visual_data TEXT,
            created_at TEXT NOT NULL,
            FOREIGN KEY (module_id) REFERENCES study_modules(id) ON DELETE CASCADE
        )
    ''')
    cursor.execute('CREATE INDEX IF NOT EXISTS idx_study_topics_mod ON study_topics(module_id)')
    cursor.execute('CREATE INDEX IF NOT EXISTS idx_study_topics_subj ON study_topics(subject_id)')
    cursor.execute('CREATE INDEX IF NOT EXISTS idx_study_topics_slug ON study_topics(slug)')

    # 5. Targeted Concept Knowledge Checks (3-5 questions per topic)
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS study_knowledge_checks (
            id TEXT PRIMARY KEY,
            topic_id TEXT NOT NULL,
            question TEXT NOT NULL,
            options_json TEXT NOT NULL,
            correct_index INTEGER NOT NULL,
            explanation TEXT NOT NULL,
            concept_tested TEXT NOT NULL,
            order_index INTEGER NOT NULL DEFAULT 0,
            FOREIGN KEY (topic_id) REFERENCES study_topics(id) ON DELETE CASCADE
        )
    ''')
    cursor.execute('CREATE INDEX IF NOT EXISTS idx_study_kc_topic ON study_knowledge_checks(topic_id)')

    # 6. Student Topic Progress & Mastery
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS study_user_progress (
            id TEXT PRIMARY KEY,
            user_id TEXT NOT NULL,
            topic_id TEXT NOT NULL,
            status TEXT NOT NULL DEFAULT 'not_started',
            current_level TEXT NOT NULL DEFAULT 'intermediate',
            read_completed INTEGER NOT NULL DEFAULT 0,
            practice_completed INTEGER NOT NULL DEFAULT 0,
            check_completed INTEGER NOT NULL DEFAULT 0,
            mastery_percentage REAL NOT NULL DEFAULT 0.0,
            understanding_score REAL NOT NULL DEFAULT 0.0,
            practice_score REAL NOT NULL DEFAULT 0.0,
            check_score REAL NOT NULL DEFAULT 0.0,
            last_studied_at TEXT,
            completed_at TEXT,
            UNIQUE(user_id, topic_id),
            FOREIGN KEY (topic_id) REFERENCES study_topics(id) ON DELETE CASCADE
        )
    ''')
    cursor.execute('CREATE INDEX IF NOT EXISTS idx_study_prog_user ON study_user_progress(user_id)')
    cursor.execute('CREATE INDEX IF NOT EXISTS idx_study_prog_topic ON study_user_progress(topic_id)')

    # 7. Student Personal Study Notes
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS study_notes (
            id TEXT PRIMARY KEY,
            user_id TEXT NOT NULL,
            topic_id TEXT NOT NULL,
            note_text TEXT NOT NULL,
            updated_at TEXT NOT NULL,
            UNIQUE(user_id, topic_id),
            FOREIGN KEY (topic_id) REFERENCES study_topics(id) ON DELETE CASCADE
        )
    ''')
    cursor.execute('CREATE INDEX IF NOT EXISTS idx_study_notes_user ON study_notes(user_id)')

    # 8. Student Learning Streaks & Session Totals
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS study_user_streaks (
            user_id TEXT PRIMARY KEY,
            streak_days INTEGER NOT NULL DEFAULT 0,
            last_study_date TEXT,
            total_study_minutes INTEGER NOT NULL DEFAULT 0,
            total_xp INTEGER NOT NULL DEFAULT 0,
            updated_at TEXT NOT NULL
        )
    ''')


# =============================================================================
# Catalog Query Functions
# =============================================================================

def get_all_courses(category: Optional[str] = None, search: Optional[str] = None) -> List[Dict[str, Any]]:
    """Retrieve all courses, optionally filtered by category or search keyword."""
    conn = get_db_connection()
    try:
        cursor = conn.cursor()
        query = "SELECT * FROM study_courses WHERE 1=1"
        params = []
        if category and category.lower() != 'all':
            query += " AND LOWER(category) = LOWER(?)"
            params.append(category)
        if search:
            query += " AND (LOWER(title) LIKE LOWER(?) OR LOWER(description) LIKE LOWER(?))"
            kw = f"%{search}%"
            params.extend([kw, kw])
        query += " ORDER BY order_index ASC, title ASC"
        cursor.execute(query, params)
        rows = [dict(r) for r in cursor.fetchall()]
        return rows
    finally:
        conn.close()


def get_course_details(course_id: str) -> Optional[Dict[str, Any]]:
    """Retrieve a single course with its subjects, modules, and topics count."""
    conn = get_db_connection()
    try:
        cursor = conn.cursor()
        cursor.execute("SELECT * FROM study_courses WHERE id = ?", (course_id,))
        course = cursor.fetchone()
        if not course:
            return None
        course_dict = dict(course)

        cursor.execute("SELECT * FROM study_subjects WHERE course_id = ? ORDER BY order_index ASC", (course_id,))
        subjects = [dict(s) for s in cursor.fetchall()]

        for subj in subjects:
            cursor.execute("SELECT * FROM study_modules WHERE subject_id = ? ORDER BY order_index ASC", (subj['id'],))
            modules = [dict(m) for m in cursor.fetchall()]
            for mod in modules:
                cursor.execute(
                    "SELECT id, title, slug, summary, est_minutes, difficulty FROM study_topics WHERE module_id = ? ORDER BY title ASC",
                    (mod['id'],)
                )
                mod['topics'] = [dict(t) for t in cursor.fetchall()]
            subj['modules'] = modules

        course_dict['subjects'] = subjects
        return course_dict
    finally:
        conn.close()


def get_topic_by_id_or_slug(identifier: str) -> Optional[Dict[str, Any]]:
    """Retrieve complete topic data including content_json and associated knowledge check."""
    conn = get_db_connection()
    try:
        cursor = conn.cursor()
        cursor.execute(
            "SELECT * FROM study_topics WHERE id = ? OR slug = ?",
            (identifier, identifier)
        )
        row = cursor.fetchone()
        if not row:
            return None
        topic = dict(row)
        if isinstance(topic.get('content_json'), str):
            try:
                topic['content'] = json.loads(topic['content_json'])
            except Exception:
                topic['content'] = {}
        else:
            topic['content'] = topic.get('content_json') or {}

        # Fetch knowledge check questions
        cursor.execute(
            "SELECT * FROM study_knowledge_checks WHERE topic_id = ? ORDER BY order_index ASC",
            (topic['id'],)
        )
        kc_rows = [dict(r) for r in cursor.fetchall()]
        for kc in kc_rows:
            if isinstance(kc.get('options_json'), str):
                try:
                    kc['options'] = json.loads(kc['options_json'])
                except Exception:
                    kc['options'] = []
            else:
                kc['options'] = kc.get('options_json') or []
        topic['knowledge_checks'] = kc_rows

        # Fetch parent names
        cursor.execute("SELECT title, category FROM study_courses WHERE id = ?", (topic['course_id'],))
        c_row = cursor.fetchone()
        if c_row:
            topic['course_title'] = c_row['title']
            topic['course_category'] = c_row['category']

        cursor.execute("SELECT title FROM study_subjects WHERE id = ?", (topic['subject_id'],))
        s_row = cursor.fetchone()
        if s_row:
            topic['subject_title'] = s_row['title']

        cursor.execute("SELECT title FROM study_modules WHERE id = ?", (topic['module_id'],))
        m_row = cursor.fetchone()
        if m_row:
            topic['module_title'] = m_row['title']

        return topic
    finally:
        conn.close()


def get_all_study_topics() -> List[Dict[str, Any]]:
    """Retrieve all study topics across all courses and modules."""
    conn = get_db_connection()
    try:
        cursor = conn.cursor()
        cursor.execute("SELECT * FROM study_topics ORDER BY title ASC")
        return [dict(r) for r in cursor.fetchall()]
    finally:
        conn.close()


get_topic_by_slug = get_topic_by_id_or_slug


def search_study_topics(query: str, limit: int = 15) -> List[Dict[str, Any]]:
    """Universal search across all topics, concepts, subjects, and courses."""
    if not query or not query.strip():
        return []
    conn = get_db_connection()
    try:
        cursor = conn.cursor()
        kw = f"%{query.strip().lower()}%"
        cursor.execute('''
            SELECT t.id, t.title, t.slug, t.summary, t.est_minutes, t.difficulty,
                   s.title as subject_title, c.title as course_title, c.category as course_category
            FROM study_topics t
            JOIN study_subjects s ON t.subject_id = s.id
            JOIN study_courses c ON t.course_id = c.id
            WHERE LOWER(t.title) LIKE ?
               OR LOWER(t.summary) LIKE ?
               OR LOWER(s.title) LIKE ?
               OR LOWER(c.title) LIKE ?
               OR LOWER(t.content_json) LIKE ?
            LIMIT ?
        ''', (kw, kw, kw, kw, kw, limit))
        return [dict(r) for r in cursor.fetchall()]
    finally:
        conn.close()


# =============================================================================
# Progress & Mastery Database Operations
# =============================================================================

def get_user_progress_for_topic(user_id: str, topic_id: str) -> Optional[Dict[str, Any]]:
    """Retrieve progress record for a user on a given topic."""
    conn = get_db_connection()
    try:
        cursor = conn.cursor()
        cursor.execute(
            "SELECT * FROM study_user_progress WHERE user_id = ? AND topic_id = ?",
            (user_id, topic_id)
        )
        row = cursor.fetchone()
        return dict(row) if row else None
    finally:
        conn.close()


def upsert_user_progress(
    user_id: str,
    topic_id: str,
    status: str = 'in_progress',
    current_level: str = 'intermediate',
    read_completed: Optional[int] = None,
    practice_completed: Optional[int] = None,
    check_completed: Optional[int] = None,
    understanding_score: Optional[float] = None,
    practice_score: Optional[float] = None,
    check_score: Optional[float] = None
) -> Dict[str, Any]:
    """Upsert user progress and calculate transparent weighted mastery."""
    conn = get_db_connection()
    try:
        cursor = conn.cursor()
        now_iso = datetime.now(timezone.utc).isoformat()
        cursor.execute(
            "SELECT * FROM study_user_progress WHERE user_id = ? AND topic_id = ?",
            (user_id, topic_id)
        )
        existing = cursor.fetchone()

        if existing:
            rec = dict(existing)
            r_comp = read_completed if read_completed is not None else rec['read_completed']
            p_comp = practice_completed if practice_completed is not None else rec['practice_completed']
            c_comp = check_completed if check_completed is not None else rec['check_completed']
            u_score = understanding_score if understanding_score is not None else rec['understanding_score']
            p_score = practice_score if practice_score is not None else rec['practice_score']
            ck_score = check_score if check_score is not None else rec['check_score']

            # Mastery Formula:
            # Understanding (40%) + Practice (30%) + Knowledge Check (30%)
            mastery = round((u_score * 0.4) + (p_score * 0.3) + (ck_score * 0.3), 1)
            new_status = 'completed' if (r_comp and (c_comp or ck_score >= 70.0) and mastery >= 75.0) else status

            cursor.execute('''
                UPDATE study_user_progress
                SET status = ?, current_level = ?, read_completed = ?, practice_completed = ?,
                    check_completed = ?, mastery_percentage = ?, understanding_score = ?,
                    practice_score = ?, check_score = ?, last_studied_at = ?,
                    completed_at = CASE WHEN ? = 'completed' AND completed_at IS NULL THEN ? ELSE completed_at END
                WHERE user_id = ? AND topic_id = ?
            ''', (
                new_status, current_level, r_comp, p_comp, c_comp, mastery,
                u_score, p_score, ck_score, now_iso, new_status, now_iso,
                user_id, topic_id
            ))
            pid = rec['id']
        else:
            import uuid
            pid = str(uuid.uuid4())
            r_comp = read_completed if read_completed is not None else 1
            p_comp = practice_completed if practice_completed is not None else 0
            c_comp = check_completed if check_completed is not None else 0
            u_score = understanding_score if understanding_score is not None else 50.0
            p_score = practice_score if practice_score is not None else 0.0
            ck_score = check_score if check_score is not None else 0.0
            mastery = round((u_score * 0.4) + (p_score * 0.3) + (ck_score * 0.3), 1)
            new_status = 'completed' if mastery >= 75.0 else status

            cursor.execute('''
                INSERT INTO study_user_progress (
                    id, user_id, topic_id, status, current_level, read_completed,
                    practice_completed, check_completed, mastery_percentage,
                    understanding_score, practice_score, check_score,
                    last_studied_at, completed_at
                ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
            ''', (
                pid, user_id, topic_id, new_status, current_level, r_comp,
                p_comp, c_comp, mastery, u_score, p_score, ck_score,
                now_iso, now_iso if new_status == 'completed' else None
            ))

        conn.commit()
        return {
            "id": pid,
            "user_id": user_id,
            "topic_id": topic_id,
            "status": new_status,
            "mastery_percentage": mastery,
            "understanding_score": u_score,
            "practice_score": p_score,
            "check_score": ck_score
        }
    finally:
        conn.close()


def get_user_learning_summary_db(user_id: str) -> Dict[str, Any]:
    """Calculate truthful real learning metrics for student without fake data."""
    conn = get_db_connection()
    try:
        cursor = conn.cursor()
        cursor.execute('''
            SELECT 
                COUNT(*) as total_engaged,
                SUM(CASE WHEN status = 'completed' THEN 1 ELSE 0 END) as completed_count,
                SUM(CASE WHEN status = 'in_progress' THEN 1 ELSE 0 END) as in_progress_count,
                AVG(mastery_percentage) as avg_mastery
            FROM study_user_progress
            WHERE user_id = ?
        ''', (user_id,))
        row = cursor.fetchone()

        engaged = row['total_engaged'] if row and row['total_engaged'] else 0
        completed = row['completed_count'] if row and row['completed_count'] else 0
        in_progress = row['in_progress_count'] if row and row['in_progress_count'] else 0
        avg_mastery = round(row['avg_mastery'], 1) if row and row['avg_mastery'] else 0.0

        # Streaks
        cursor.execute("SELECT * FROM study_user_streaks WHERE user_id = ?", (user_id,))
        streak_row = cursor.fetchone()
        streak_days = streak_row['streak_days'] if streak_row else 0
        total_xp = streak_row['total_xp'] if streak_row else 0
        study_mins = streak_row['total_study_minutes'] if streak_row else 0

        # Recent topics
        cursor.execute('''
            SELECT p.*, t.title as topic_title, t.slug as topic_slug, s.title as subject_title, c.title as course_title
            FROM study_user_progress p
            JOIN study_topics t ON p.topic_id = t.id
            JOIN study_subjects s ON t.subject_id = s.id
            JOIN study_courses c ON t.course_id = c.id
            WHERE p.user_id = ?
            ORDER BY p.last_studied_at DESC
            LIMIT 5
        ''', (user_id,))
        recent = [dict(r) for r in cursor.fetchall()]

        return {
            "topics_engaged": engaged,
            "topics_completed": completed,
            "topics_in_progress": in_progress,
            "average_mastery": avg_mastery,
            "streak_days": streak_days,
            "total_xp": total_xp,
            "total_study_minutes": study_mins,
            "recent_topics": recent
        }
    finally:
        conn.close()


def get_user_channel_metrics_db(user_id: str) -> Dict[str, Any]:
    """
    Separate, honest Study / Practice / Quiz metrics for one account.

    Each channel is averaged only over topics where that channel actually has a
    recorded score, so a channel the user has never attempted reports 0 instead
    of borrowing another channel's value. Nothing here is fabricated.
    """
    conn = get_db_connection()
    try:
        cursor = conn.cursor()
        cursor.execute('''
            SELECT
                AVG(NULLIF(understanding_score, 0)) as avg_understanding,
                AVG(NULLIF(practice_score, 0)) as avg_practice,
                AVG(NULLIF(check_score, 0)) as avg_quiz,
                COUNT(NULLIF(understanding_score, 0)) as study_count,
                COUNT(NULLIF(practice_score, 0)) as practice_count,
                COUNT(NULLIF(check_score, 0)) as quiz_count,
                COUNT(*) as engaged
            FROM study_user_progress
            WHERE user_id = ?
        ''', (user_id,))
        row = cursor.fetchone()

        def _avg(key: str) -> float:
            value = row[key] if row else None
            return round(value, 1) if value is not None else 0.0

        study_pct = _avg('avg_understanding')
        practice_pct = _avg('avg_practice')
        quiz_pct = _avg('avg_quiz')

        # Overall progress reflects balanced mastery across the three learning pillars:
        # Study Understanding, Practice Performance, and Quiz Score.
        # It never falsely mirrors study reading alone when practice and quizzes remain unattempted.
        engaged_count = (row['engaged'] if row else 0) or 0
        if engaged_count == 0:
            overall_pct = 0.0
        else:
            overall_pct = round((study_pct + practice_pct + quiz_pct) / 3.0, 1)

        return {
            "study_understanding": study_pct,
            "practice_performance": practice_pct,
            "quiz_score": quiz_pct,
            "overall_progress": overall_pct,
            "study_topics_scored": (row['study_count'] if row else 0) or 0,
            "practice_topics_scored": (row['practice_count'] if row else 0) or 0,
            "quiz_topics_scored": (row['quiz_count'] if row else 0) or 0,
            "topics_engaged": (row['engaged'] if row else 0) or 0,
        }
    finally:
        conn.close()


def save_user_study_note(user_id: str, topic_id: str, note_text: str) -> None:
    """Save or update student personal notes on a topic."""
    conn = get_db_connection()
    try:
        cursor = conn.cursor()
        import uuid
        now_iso = datetime.now(timezone.utc).isoformat()
        cursor.execute(
            "SELECT id FROM study_notes WHERE user_id = ? AND topic_id = ?",
            (user_id, topic_id)
        )
        row = cursor.fetchone()
        if row:
            cursor.execute(
                "UPDATE study_notes SET note_text = ?, updated_at = ? WHERE id = ?",
                (note_text, now_iso, row['id'])
            )
        else:
            cursor.execute(
                "INSERT INTO study_notes (id, user_id, topic_id, note_text, updated_at) VALUES (?, ?, ?, ?, ?)",
                (str(uuid.uuid4()), user_id, topic_id, note_text, now_iso)
            )
        conn.commit()
    finally:
        conn.close()


def get_user_study_note(user_id: str, topic_id: str) -> Optional[str]:
    """Retrieve saved study note for a topic."""
    conn = get_db_connection()
    try:
        cursor = conn.cursor()
        cursor.execute(
            "SELECT note_text FROM study_notes WHERE user_id = ? AND topic_id = ?",
            (user_id, topic_id)
        )
        row = cursor.fetchone()
        return row['note_text'] if row else None
    finally:
        conn.close()


def record_study_streak_activity(user_id: str, minutes: int = 15, xp: int = 20) -> int:
    """Safely increment streak and XP based on real study activity date."""
    conn = get_db_connection()
    try:
        cursor = conn.cursor()
        today_str = datetime.now(timezone.utc).strftime("%Y-%m-%d")
        now_iso = datetime.now(timezone.utc).isoformat()

        cursor.execute("SELECT * FROM study_user_streaks WHERE user_id = ?", (user_id,))
        row = cursor.fetchone()
        if row:
            last_date = row['last_study_date']
            curr_streak = row['streak_days']
            if last_date != today_str:
                # check if yesterday
                from datetime import timedelta
                yesterday_str = (datetime.now(timezone.utc) - timedelta(days=1)).strftime("%Y-%m-%d")
                if last_date == yesterday_str:
                    curr_streak += 1
                else:
                    curr_streak = 1

            new_mins = row['total_study_minutes'] + minutes
            new_xp = row['total_xp'] + xp
            cursor.execute('''
                UPDATE study_user_streaks
                SET streak_days = ?, last_study_date = ?, total_study_minutes = ?, total_xp = ?, updated_at = ?
                WHERE user_id = ?
            ''', (curr_streak, today_str, new_mins, new_xp, now_iso, user_id))
        else:
            curr_streak = 1
            cursor.execute('''
                INSERT INTO study_user_streaks (
                    user_id, streak_days, last_study_date, total_study_minutes, total_xp, updated_at
                ) VALUES (?, ?, ?, ?, ?, ?)
            ''', (user_id, 1, today_str, minutes, xp, now_iso))

        conn.commit()
        return curr_streak
    finally:
        conn.close()

