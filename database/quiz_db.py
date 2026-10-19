"""
Quiz Center Database Schema & Operations for ResumeAI (Milestone 4).
Handles persistence, retrieval, and updates for:
- Quiz Topics (bridged with Study & Practice catalogs, search-ready metadata)
- Quiz Questions Bank (concept-tagged, multi-format, conceptual difficulty tiers)
- Quiz Sessions & Individual Question Attempts
- Quiz Concept Performance Tracking (weak vs. strong concept analysis)
- Daily Quiz Tracking & History
- User & Resume Isolation: All records partitioned by user_id/submission_id.
"""

import json
import sqlite3
import uuid
from datetime import datetime, timezone, date
from typing import Optional, Dict, Any, List
from database.db import get_db_connection


def init_quiz_tables(conn: sqlite3.Connection):
    """Create Universal Quiz Center tables if they do not exist."""
    cursor = conn.cursor()

    # 1. Quiz Topics
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS quiz_topics (
            id TEXT PRIMARY KEY,
            study_topic_id TEXT,
            practice_topic_id TEXT,
            domain TEXT NOT NULL,
            title TEXT NOT NULL,
            slug TEXT NOT NULL,
            description TEXT NOT NULL,
            icon TEXT NOT NULL,
            course_id TEXT,
            subject_id TEXT,
            keywords_json TEXT NOT NULL,
            order_index INTEGER NOT NULL DEFAULT 0,
            created_at TEXT NOT NULL
        )
    ''')
    cursor.execute('CREATE INDEX IF NOT EXISTS idx_quiz_topics_domain ON quiz_topics(domain)')
    cursor.execute('CREATE INDEX IF NOT EXISTS idx_quiz_topics_slug ON quiz_topics(slug)')
    cursor.execute('CREATE INDEX IF NOT EXISTS idx_quiz_topics_study ON quiz_topics(study_topic_id)')
    cursor.execute('CREATE INDEX IF NOT EXISTS idx_quiz_topics_practice ON quiz_topics(practice_topic_id)')

    # 2. Quiz Questions Bank
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS quiz_questions (
            id TEXT PRIMARY KEY,
            topic_id TEXT NOT NULL,
            concept_id TEXT NOT NULL,
            concept_name TEXT NOT NULL,
            question_type TEXT NOT NULL,
            difficulty TEXT NOT NULL DEFAULT 'Application',
            question_text TEXT NOT NULL,
            code_snippet TEXT,
            options_json TEXT,
            correct_answer_json TEXT NOT NULL,
            explanation TEXT NOT NULL,
            learning_objective TEXT,
            metadata_json TEXT,
            created_at TEXT NOT NULL,
            FOREIGN KEY (topic_id) REFERENCES quiz_topics(id) ON DELETE CASCADE
        )
    ''')
    cursor.execute('CREATE INDEX IF NOT EXISTS idx_quiz_q_topic ON quiz_questions(topic_id)')
    cursor.execute('CREATE INDEX IF NOT EXISTS idx_quiz_q_concept ON quiz_questions(concept_id)')
    cursor.execute('CREATE INDEX IF NOT EXISTS idx_quiz_q_diff ON quiz_questions(difficulty)')
    cursor.execute('CREATE INDEX IF NOT EXISTS idx_quiz_q_type ON quiz_questions(question_type)')

    # 3. Quiz Sessions
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS quiz_sessions (
            id TEXT PRIMARY KEY,
            user_id TEXT NOT NULL,
            topic_id TEXT,
            quiz_type TEXT NOT NULL DEFAULT 'topic',
            difficulty TEXT NOT NULL DEFAULT 'Application',
            total_questions INTEGER NOT NULL DEFAULT 5,
            current_question_index INTEGER NOT NULL DEFAULT 0,
            score INTEGER NOT NULL DEFAULT 0,
            accuracy REAL NOT NULL DEFAULT 0.0,
            status TEXT NOT NULL DEFAULT 'in_progress',
            started_at TEXT NOT NULL,
            completed_at TEXT,
            time_spent_seconds INTEGER NOT NULL DEFAULT 0,
            xp_earned INTEGER NOT NULL DEFAULT 0,
            question_ids_json TEXT NOT NULL,
            result_summary_json TEXT
        )
    ''')
    cursor.execute('CREATE INDEX IF NOT EXISTS idx_quiz_sess_user ON quiz_sessions(user_id)')
    cursor.execute('CREATE INDEX IF NOT EXISTS idx_quiz_sess_topic ON quiz_sessions(topic_id)')
    cursor.execute('CREATE INDEX IF NOT EXISTS idx_quiz_sess_status ON quiz_sessions(status)')

    # 4. Individual Question Attempts
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS quiz_attempts (
            id TEXT PRIMARY KEY,
            session_id TEXT NOT NULL,
            user_id TEXT NOT NULL,
            question_id TEXT NOT NULL,
            topic_id TEXT NOT NULL,
            concept_id TEXT NOT NULL,
            concept_name TEXT NOT NULL,
            user_answer_json TEXT,
            is_correct INTEGER NOT NULL,
            time_spent_seconds INTEGER NOT NULL DEFAULT 0,
            feedback_text TEXT,
            created_at TEXT NOT NULL,
            FOREIGN KEY (session_id) REFERENCES quiz_sessions(id) ON DELETE CASCADE,
            FOREIGN KEY (question_id) REFERENCES quiz_questions(id) ON DELETE CASCADE
        )
    ''')
    cursor.execute('CREATE INDEX IF NOT EXISTS idx_quiz_att_sess ON quiz_attempts(session_id)')
    cursor.execute('CREATE INDEX IF NOT EXISTS idx_quiz_att_user ON quiz_attempts(user_id)')
    cursor.execute('CREATE INDEX IF NOT EXISTS idx_quiz_att_concept ON quiz_attempts(concept_id)')

    # 5. Concept Performance Tracking (Weak & Strong Concepts)
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS quiz_concept_performance (
            id TEXT PRIMARY KEY,
            user_id TEXT NOT NULL,
            topic_id TEXT NOT NULL,
            concept_id TEXT NOT NULL,
            concept_name TEXT NOT NULL,
            total_attempts INTEGER NOT NULL DEFAULT 0,
            correct_attempts INTEGER NOT NULL DEFAULT 0,
            accuracy REAL NOT NULL DEFAULT 0.0,
            last_tested_at TEXT NOT NULL,
            UNIQUE(user_id, topic_id, concept_id)
        )
    ''')
    cursor.execute('CREATE INDEX IF NOT EXISTS idx_quiz_cp_user ON quiz_concept_performance(user_id)')
    cursor.execute('CREATE INDEX IF NOT EXISTS idx_quiz_cp_concept ON quiz_concept_performance(concept_id)')
    cursor.execute('CREATE INDEX IF NOT EXISTS idx_quiz_cp_acc ON quiz_concept_performance(accuracy)')

    # 6. Daily Quiz Tracking
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS quiz_daily_tracking (
            id TEXT PRIMARY KEY,
            user_id TEXT NOT NULL,
            activity_date TEXT NOT NULL,
            session_id TEXT NOT NULL,
            score INTEGER NOT NULL DEFAULT 0,
            total_questions INTEGER NOT NULL DEFAULT 0,
            completed INTEGER NOT NULL DEFAULT 1,
            created_at TEXT NOT NULL,
            UNIQUE(user_id, activity_date),
            FOREIGN KEY (session_id) REFERENCES quiz_sessions(id) ON DELETE CASCADE
        )
    ''')
    cursor.execute('CREATE INDEX IF NOT EXISTS idx_quiz_daily_user ON quiz_daily_tracking(user_id)')
    cursor.execute('CREATE INDEX IF NOT EXISTS idx_quiz_daily_date ON quiz_daily_tracking(activity_date)')


# =============================================================================
# Topic Queries
# =============================================================================
# Domain & Topic Taxonomy Catalogs
# =============================================================================

QUIZ_DOMAINS: List[str] = [
    "Programming",
    "Databases",
    "Computer Science",
    "Data Science",
    "Machine Learning",
    "Mathematics",
    "Networks",
    "Frontend",
    "Aptitude",
    "Communication",
    "Tools",
    "Electronics",
    "System Design"
]

CATEGORY_ALIASES: Dict[str, str] = {
    "programming": "Programming",
    "coding": "Programming",
    "software engineering": "Programming",
    "databases": "Databases",
    "database": "Databases",
    "dbms": "Databases",
    "computer science": "Computer Science",
    "cs": "Computer Science",
    "data science": "Data Science",
    "ds": "Data Science",
    "analytics": "Data Science",
    "machine learning": "Machine Learning",
    "ml": "Machine Learning",
    "ai": "Machine Learning",
    "mathematics": "Mathematics",
    "math": "Mathematics",
    "maths": "Mathematics",
    "networks": "Networks",
    "networking": "Networks",
    "computer networks": "Networks",
    "frontend": "Frontend",
    "front-end": "Frontend",
    "web development": "Frontend",
    "aptitude": "Aptitude",
    "quantitative aptitude": "Aptitude",
    "quant": "Aptitude",
    "communication": "Communication",
    "professional communication": "Communication",
    "tools": "Tools",
    "dev tools": "Tools",
    "version control": "Tools",
    "electronics": "Electronics",
    "system design": "System Design",
    "sys design": "System Design"
}

TOPIC_ALIASES: Dict[str, str] = {
    "python": "quiz-python-oop",
    "python oop": "quiz-python-oop",
    "python programming": "quiz-python-oop",
    "sql": "quiz-sql-joins",
    "sql joins": "quiz-sql-joins",
    "relational queries": "quiz-sql-joins",
    "javascript": "quiz-javascript-async",
    "js": "quiz-javascript-async",
    "async js": "quiz-javascript-async",
    "async javascript": "quiz-javascript-async",
    "java": "quiz-java-collections",
    "java collections": "quiz-java-collections",
    "react": "quiz-react-components",
    "react components": "quiz-react-components",
    "react.js": "quiz-react-components",
    "node": "quiz-nodejs-event-loop",
    "nodejs": "quiz-nodejs-event-loop",
    "node.js": "quiz-nodejs-event-loop",
    "git": "quiz-git-branching",
    "git branching": "quiz-git-branching",
    "osi": "quiz-osi-tcpip",
    "osi model": "quiz-osi-tcpip",
    "tcpip": "quiz-osi-tcpip",
    "tcp/ip": "quiz-osi-tcpip",
    "acid": "quiz-acid-transactions",
    "acid properties": "quiz-acid-transactions",
    "transactions": "quiz-acid-transactions",
    "pandas": "quiz-pandas-dataframes",
    "pandas dataframes": "quiz-pandas-dataframes",
    "star": "quiz-star-method",
    "star method": "quiz-star-method",
    "star interview": "quiz-star-method",
    "operating systems": "quiz-deadlocks",
    "os": "quiz-deadlocks",
    "deadlocks": "quiz-deadlocks",
    "trees": "quiz-trees",
    "binary trees": "quiz-trees",
    "flip-flops": "quiz-flip-flops",
    "flip flops": "quiz-flip-flops",
    "linear regression": "quiz-linear-regression",
    "logistic regression": "quiz-logistic-regression",
    "bayes": "quiz-bayes-theorem",
    "bayes theorem": "quiz-bayes-theorem",
    "matrices": "quiz-matrices",
    "linear algebra": "quiz-matrices",
    "percentages": "quiz-percentages",
    "profit and loss": "quiz-percentages",
    "time and work": "quiz-time-and-work",
    "active voice": "quiz-active-voice",
    "rest": "quiz-rest-apis",
    "rest api": "quiz-rest-apis",
    "restful apis": "quiz-rest-apis"
}


def get_all_quiz_topics(domain: Optional[str] = None, search: Optional[str] = None) -> List[Dict[str, Any]]:
    """Fetch all active quiz topics, optionally filtered by domain or keyword."""
    conn = get_db_connection()
    try:
        cursor = conn.cursor()
        query = "SELECT * FROM quiz_topics WHERE 1=1"
        params = []
        if domain and domain.strip().lower() != 'all':
            clean_dom = domain.strip()
            canonical_dom = CATEGORY_ALIASES.get(clean_dom.lower(), clean_dom)
            query += " AND LOWER(TRIM(domain)) = LOWER(?)"
            params.append(canonical_dom)
        if search and search.strip():
            clean_search = search.strip()
            query += " AND (LOWER(title) LIKE ? OR LOWER(description) LIKE ? OR LOWER(keywords_json) LIKE ? OR LOWER(domain) LIKE ?)"
            s_param = f"%{clean_search.lower()}%"
            params.extend([s_param, s_param, s_param, s_param])
        query += " ORDER BY order_index ASC, title ASC"

        cursor.execute(query, params)
        rows = cursor.fetchall()
        results = []
        for r in rows:
            d = dict(r)
            d['keywords'] = json.loads(d.get('keywords_json') or '[]')
            results.append(d)
        return results
    finally:
        conn.close()


def get_quiz_topic_by_id_or_slug(identifier: str) -> Optional[Dict[str, Any]]:
    """Fetch a single quiz topic by its ID, slug, or canonical technology alias."""
    if not identifier or not isinstance(identifier, str):
        return None
    clean_id = identifier.strip()
    if not clean_id:
        return None

    # Check if identifier is a parent category/domain rather than a concrete topic
    if clean_id.lower() in CATEGORY_ALIASES or any(d.lower() == clean_id.lower() for d in QUIZ_DOMAINS):
        return None

    conn = get_db_connection()
    try:
        cursor = conn.cursor()
        # 1. Exact ID or slug match (case-insensitive)
        cursor.execute(
            "SELECT * FROM quiz_topics WHERE LOWER(id) = LOWER(?) OR LOWER(slug) = LOWER(?) LIMIT 1",
            (clean_id, clean_id)
        )
        row = cursor.fetchone()
        if row:
            d = dict(row)
            d['keywords'] = json.loads(d.get('keywords_json') or '[]')
            return d

        # 2. Check canonical technology alias (e.g. "python" -> "quiz-python-oop")
        target_id = TOPIC_ALIASES.get(clean_id.lower())
        if target_id:
            cursor.execute(
                "SELECT * FROM quiz_topics WHERE id = ? OR slug = ? LIMIT 1",
                (target_id, target_id)
            )
            row = cursor.fetchone()
            if row:
                d = dict(row)
                d['keywords'] = json.loads(d.get('keywords_json') or '[]')
                return d

        return None
    finally:
        conn.close()


def get_quiz_topic_by_study_id(study_topic_id: str) -> Optional[Dict[str, Any]]:
    """Find the quiz topic bridging to a given study topic ID."""
    conn = get_db_connection()
    try:
        cursor = conn.cursor()
        cursor.execute("SELECT * FROM quiz_topics WHERE study_topic_id = ? LIMIT 1", (study_topic_id,))
        row = cursor.fetchone()
        if not row:
            return None
        d = dict(row)
        d['keywords'] = json.loads(d.get('keywords_json') or '[]')
        return d
    finally:
        conn.close()


def get_quiz_topic_by_practice_id(practice_topic_id: str) -> Optional[Dict[str, Any]]:
    """Find the quiz topic bridging to a given practice topic ID."""
    conn = get_db_connection()
    try:
        cursor = conn.cursor()
        cursor.execute("SELECT * FROM quiz_topics WHERE practice_topic_id = ? LIMIT 1", (practice_topic_id,))
        row = cursor.fetchone()
        if not row:
            return None
        d = dict(row)
        d['keywords'] = json.loads(d.get('keywords_json') or '[]')
        return d
    finally:
        conn.close()


# =============================================================================
# Question Bank Queries
# =============================================================================

def get_questions_for_topic(
    topic_id: str,
    difficulty: Optional[str] = None,
    limit: Optional[int] = None
) -> List[Dict[str, Any]]:
    """Retrieve question bank items for a specific quiz topic."""
    conn = get_db_connection()
    try:
        cursor = conn.cursor()
        query = "SELECT * FROM quiz_questions WHERE topic_id = ?"
        params: List[Any] = [topic_id]

        if difficulty and difficulty.lower() != 'all':
            diff_lower = difficulty.lower().strip()
            level_map = {
                'easy': ['Easy', 'Foundation'],
                'foundation': ['Easy', 'Foundation'],
                'level 1': ['Easy', 'Foundation'],
                'intermediate': ['Intermediate', 'Application'],
                'application': ['Intermediate', 'Application'],
                'level 2': ['Intermediate', 'Application'],
                'hard': ['Hard'],
                'level 3': ['Hard'],
                'advanced': ['Advanced', 'Reasoning'],
                'reasoning': ['Advanced', 'Reasoning'],
                'level 4': ['Advanced', 'Reasoning'],
                'expert': ['Expert', 'Challenge'],
                'challenge': ['Expert', 'Challenge'],
                'level 5': ['Expert', 'Challenge']
            }
            if diff_lower in level_map:
                diffs = level_map[diff_lower]
                placeholders = ','.join(['?'] * len(diffs))
                query += f" AND difficulty IN ({placeholders})"
                params.extend(diffs)
            else:
                query += " AND LOWER(difficulty) = LOWER(?)"
                params.append(difficulty)

        query += " ORDER BY id ASC"
        if limit:
            query += " LIMIT ?"
            params.append(limit)

        cursor.execute(query, params)
        rows = cursor.fetchall()
        results = []
        for r in rows:
            d = dict(r)
            d['options'] = json.loads(d.get('options_json') or '[]')
            d['correct_answer'] = json.loads(d['correct_answer_json'])
            d['metadata'] = json.loads(d.get('metadata_json') or '{}')
            results.append(d)
        return results
    finally:
        conn.close()


def get_quiz_question_by_id(question_id: str) -> Optional[Dict[str, Any]]:
    """Retrieve single question with full evaluation metadata."""
    conn = get_db_connection()
    try:
        cursor = conn.cursor()
        cursor.execute("SELECT * FROM quiz_questions WHERE id = ? LIMIT 1", (question_id,))
        row = cursor.fetchone()
        if not row:
            return None
        d = dict(row)
        d['options'] = json.loads(d.get('options_json') or '[]')
        d['correct_answer'] = json.loads(d['correct_answer_json'])
        d['metadata'] = json.loads(d.get('metadata_json') or '{}')
        return d
    finally:
        conn.close()


def get_all_quiz_questions() -> List[Dict[str, Any]]:
    """Retrieve all quiz questions across topics."""
    conn = get_db_connection()
    try:
        cursor = conn.cursor()
        cursor.execute("SELECT * FROM quiz_questions ORDER BY topic_id ASC, id ASC")
        rows = cursor.fetchall()
        results = []
        for r in rows:
            d = dict(r)
            d['options'] = json.loads(d.get('options_json') or '[]')
            d['correct_answer'] = json.loads(d['correct_answer_json'])
            d['metadata'] = json.loads(d.get('metadata_json') or '{}')
            results.append(d)
        return results
    finally:
        conn.close()


def get_user_attempted_question_ids(user_id: str, topic_id: Optional[str] = None) -> List[str]:
    """Retrieve IDs of questions previously attempted by the user."""
    conn = get_db_connection()
    try:
        cursor = conn.cursor()
        query = "SELECT DISTINCT question_id FROM quiz_attempts WHERE user_id = ?"
        params = [user_id]
        if topic_id:
            query += " AND topic_id = ?"
            params.append(topic_id)
        cursor.execute(query, params)
        rows = cursor.fetchall()
        return [r['question_id'] for r in rows]
    finally:
        conn.close()


# =============================================================================
# Session & Attempt Operations
# =============================================================================

def create_quiz_session(
    session_id: str,
    user_id: str,
    topic_id: Optional[str],
    quiz_type: str,
    difficulty: str,
    question_ids: List[str]
) -> Dict[str, Any]:
    """Initialize a new server-persisted quiz session."""
    conn = get_db_connection()
    try:
        cursor = conn.cursor()
        now_iso = datetime.now(timezone.utc).isoformat()
        cursor.execute('''
            INSERT INTO quiz_sessions (
                id, user_id, topic_id, quiz_type, difficulty, total_questions,
                current_question_index, score, accuracy, status, started_at,
                question_ids_json
            ) VALUES (?, ?, ?, ?, ?, ?, 0, 0, 0.0, 'in_progress', ?, ?)
        ''', (
            session_id, user_id, topic_id, quiz_type, difficulty,
            len(question_ids), now_iso, json.dumps(question_ids)
        ))
        conn.commit()
        return {
            'id': session_id,
            'user_id': user_id,
            'topic_id': topic_id,
            'quiz_type': quiz_type,
            'difficulty': difficulty,
            'total_questions': len(question_ids),
            'current_question_index': 0,
            'score': 0,
            'accuracy': 0.0,
            'status': 'in_progress',
            'started_at': now_iso,
            'question_ids': question_ids
        }
    finally:
        conn.close()


def get_quiz_session(session_id: str, user_id: Optional[str] = None) -> Optional[Dict[str, Any]]:
    """Retrieve a quiz session state, optionally enforcing user isolation."""
    conn = get_db_connection()
    try:
        cursor = conn.cursor()
        query = "SELECT * FROM quiz_sessions WHERE id = ?"
        params = [session_id]
        if user_id:
            query += " AND user_id = ?"
            params.append(user_id)
        cursor.execute(query, params)
        row = cursor.fetchone()
        if not row:
            return None
        d = dict(row)
        d['question_ids'] = json.loads(d.get('question_ids_json') or '[]')
        d['result_summary'] = json.loads(d.get('result_summary_json') or '{}')
        return d
    finally:
        conn.close()


def record_quiz_attempt(
    attempt_id: str,
    session_id: str,
    user_id: str,
    question_id: str,
    topic_id: str,
    concept_id: str,
    concept_name: str,
    user_answer: Any,
    is_correct: bool,
    time_spent: int,
    feedback_text: str
):
    """Persist an individual question attempt and update session scores."""
    conn = get_db_connection()
    try:
        cursor = conn.cursor()
        now_iso = datetime.now(timezone.utc).isoformat()
        cursor.execute('''
            INSERT INTO quiz_attempts (
                id, session_id, user_id, question_id, topic_id, concept_id,
                concept_name, user_answer_json, is_correct, time_spent_seconds,
                feedback_text, created_at
            ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
        ''', (
            attempt_id, session_id, user_id, question_id, topic_id, concept_id,
            concept_name, json.dumps(user_answer), 1 if is_correct else 0,
            time_spent, feedback_text, now_iso
        ))

        # Advance session stats
        cursor.execute('''
            UPDATE quiz_sessions
            SET current_question_index = current_question_index + 1,
                score = score + ?,
                time_spent_seconds = time_spent_seconds + ?
            WHERE id = ?
        ''', (1 if is_correct else 0, time_spent, session_id))

        conn.commit()
    finally:
        conn.close()


def get_attempts_for_session(session_id: str) -> List[Dict[str, Any]]:
    """Retrieve all attempts made within a session."""
    conn = get_db_connection()
    try:
        cursor = conn.cursor()
        cursor.execute("SELECT * FROM quiz_attempts WHERE session_id = ? ORDER BY created_at ASC", (session_id,))
        rows = cursor.fetchall()
        results = []
        for r in rows:
            d = dict(r)
            d['user_answer'] = json.loads(d.get('user_answer_json')) if d.get('user_answer_json') else None
            d['is_correct'] = bool(d['is_correct'])
            results.append(d)
        return results
    finally:
        conn.close()


def complete_quiz_session_record(
    session_id: str,
    user_id: str,
    score: int,
    total_questions: int,
    accuracy: float,
    time_spent_seconds: int,
    xp_earned: int,
    result_summary: Dict[str, Any]
):
    """Mark session as completed, calculate accuracy, and save rich summary."""
    conn = get_db_connection()
    try:
        cursor = conn.cursor()
        now_iso = datetime.now(timezone.utc).isoformat()
        cursor.execute('''
            UPDATE quiz_sessions
            SET status = 'completed',
                score = ?,
                total_questions = ?,
                accuracy = ?,
                time_spent_seconds = ?,
                xp_earned = ?,
                completed_at = ?,
                result_summary_json = ?
            WHERE id = ? AND user_id = ?
        ''', (
            score, total_questions, accuracy, time_spent_seconds,
            xp_earned, now_iso, json.dumps(result_summary), session_id, user_id
        ))
        conn.commit()
    finally:
        conn.close()


# =============================================================================
# Concept Performance Operations
# =============================================================================

def update_concept_performance(
    user_id: str,
    topic_id: str,
    concept_id: str,
    concept_name: str,
    is_correct: bool
):
    """Update running accuracy metrics for a specific concept."""
    conn = get_db_connection()
    try:
        cursor = conn.cursor()
        now_iso = datetime.now(timezone.utc).isoformat()
        cursor.execute('''
            SELECT total_attempts, correct_attempts FROM quiz_concept_performance
            WHERE user_id = ? AND topic_id = ? AND concept_id = ?
        ''', (user_id, topic_id, concept_id))
        row = cursor.fetchone()

        if row:
            new_total = row['total_attempts'] + 1
            new_correct = row['correct_attempts'] + (1 if is_correct else 0)
            new_acc = round((new_correct / new_total) * 100.0, 1)
            cursor.execute('''
                UPDATE quiz_concept_performance
                SET total_attempts = ?,
                    correct_attempts = ?,
                    accuracy = ?,
                    last_tested_at = ?
                WHERE user_id = ? AND topic_id = ? AND concept_id = ?
            ''', (new_total, new_correct, new_acc, now_iso, user_id, topic_id, concept_id))
        else:
            acc = 100.0 if is_correct else 0.0
            row_id = f"cp_{uuid.uuid4().hex[:12]}"
            cursor.execute('''
                INSERT INTO quiz_concept_performance (
                    id, user_id, topic_id, concept_id, concept_name,
                    total_attempts, correct_attempts, accuracy, last_tested_at
                ) VALUES (?, ?, ?, ?, ?, 1, ?, ?, ?)
            ''', (row_id, user_id, topic_id, concept_id, concept_name, 1 if is_correct else 0, acc, now_iso))

        conn.commit()
    finally:
        conn.close()


def get_user_concept_performance(user_id: str, topic_id: Optional[str] = None) -> List[Dict[str, Any]]:
    """Retrieve concept accuracy breakdown for a user."""
    conn = get_db_connection()
    try:
        cursor = conn.cursor()
        query = "SELECT * FROM quiz_concept_performance WHERE user_id = ?"
        params = [user_id]
        if topic_id:
            query += " AND topic_id = ?"
            params.append(topic_id)
        query += " ORDER BY accuracy ASC, total_attempts DESC"
        cursor.execute(query, params)
        rows = cursor.fetchall()
        return [dict(r) for r in rows]
    finally:
        conn.close()


def get_weak_concepts_for_user(
    user_id: str,
    threshold: float = 60.0,
    topic_id: Optional[str] = None
) -> List[Dict[str, Any]]:
    """Identify concepts where user accuracy is strictly below threshold."""
    all_perf = get_user_concept_performance(user_id, topic_id)
    return [p for p in all_perf if p['accuracy'] < threshold and p['total_attempts'] >= 1]


def get_strong_concepts_for_user(
    user_id: str,
    threshold: float = 80.0,
    topic_id: Optional[str] = None
) -> List[Dict[str, Any]]:
    """Identify concepts where user accuracy is at or above strong threshold."""
    all_perf = get_user_concept_performance(user_id, topic_id)
    return [p for p in all_perf if p['accuracy'] >= threshold]


# =============================================================================
# Daily Quiz Operations
# =============================================================================

def get_daily_quiz_record(user_id: str, activity_date: Optional[str] = None) -> Optional[Dict[str, Any]]:
    """Check if the user has completed or started today's Daily Quiz."""
    target_date = activity_date or date.today().isoformat()
    conn = get_db_connection()
    try:
        cursor = conn.cursor()
        cursor.execute('''
            SELECT * FROM quiz_daily_tracking
            WHERE user_id = ? AND activity_date = ?
            LIMIT 1
        ''', (user_id, target_date))
        row = cursor.fetchone()
        return dict(row) if row else None
    finally:
        conn.close()


def record_daily_quiz_completion(
    user_id: str,
    session_id: str,
    score: int,
    total_questions: int,
    activity_date: Optional[str] = None
):
    """Mark today's Daily Quiz as completed."""
    target_date = activity_date or date.today().isoformat()
    conn = get_db_connection()
    try:
        cursor = conn.cursor()
        now_iso = datetime.now(timezone.utc).isoformat()
        rec_id = f"dq_{uuid.uuid4().hex[:12]}"
        cursor.execute('''
            INSERT OR REPLACE INTO quiz_daily_tracking (
                id, user_id, activity_date, session_id, score, total_questions, completed, created_at
            ) VALUES (?, ?, ?, ?, ?, ?, 1, ?)
        ''', (rec_id, user_id, target_date, session_id, score, total_questions, now_iso))
        conn.commit()
    finally:
        conn.close()


# =============================================================================
# Quiz History Operations
# =============================================================================

def get_user_quiz_history(user_id: str, limit: int = 20) -> List[Dict[str, Any]]:
    """Retrieve chronological quiz session history for a candidate."""
    conn = get_db_connection()
    try:
        cursor = conn.cursor()
        cursor.execute('''
            SELECT s.*, t.title as topic_title, t.slug as topic_slug, t.domain
            FROM quiz_sessions s
            LEFT JOIN quiz_topics t ON s.topic_id = t.id
            WHERE s.user_id = ? AND s.status = 'completed'
            ORDER BY s.completed_at DESC, s.started_at DESC
            LIMIT ?
        ''', (user_id, limit))
        rows = cursor.fetchall()
        results = []
        for r in rows:
            d = dict(r)
            d['result_summary'] = json.loads(d.get('result_summary_json') or '{}')
            results.append(d)
        return results
    finally:
        conn.close()
