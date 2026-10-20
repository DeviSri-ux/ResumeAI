import sqlite3
import os
from datetime import datetime, timezone
from config import Config

def get_db_connection():
    """Create and return a database connection with dict-like row access and safe busy timeout."""
    db_path = Config.DATABASE_PATH
    os.makedirs(os.path.dirname(db_path), exist_ok=True)
    conn = sqlite3.connect(db_path, timeout=30.0)
    conn.execute("PRAGMA busy_timeout = 30000")
    try:
        conn.execute("PRAGMA journal_mode = WAL")
    except Exception:
        pass
    conn.row_factory = sqlite3.Row
    return conn

def init_db():
    """Initialize the SQLite database schema if not already created."""
    conn = get_db_connection()
    try:
        cursor = conn.cursor()
        
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS submissions (
                id TEXT PRIMARY KEY,
                original_filename TEXT NOT NULL,
                stored_filename TEXT NOT NULL,
                file_path TEXT NOT NULL,
                file_size INTEGER NOT NULL,
                file_type TEXT NOT NULL,
                target_role TEXT NOT NULL,
                job_description TEXT,
                status TEXT NOT NULL DEFAULT 'uploaded_pending_analysis',
                created_at TEXT NOT NULL,
                clean_text TEXT,
                parsed_data TEXT,
                analysis_data TEXT,
                analysis_status TEXT DEFAULT 'standby',
                user_id TEXT
            )
        ''')
        
        # Safe migration for existing databases
        cursor.execute("PRAGMA table_info(submissions)")
        existing_cols = [row["name"] for row in cursor.fetchall()]
        if "clean_text" not in existing_cols:
            cursor.execute("ALTER TABLE submissions ADD COLUMN clean_text TEXT")
        if "parsed_data" not in existing_cols:
            cursor.execute("ALTER TABLE submissions ADD COLUMN parsed_data TEXT")
        if "analysis_data" not in existing_cols:
            cursor.execute("ALTER TABLE submissions ADD COLUMN analysis_data TEXT")
        if "analysis_status" not in existing_cols:
            cursor.execute("ALTER TABLE submissions ADD COLUMN analysis_status TEXT DEFAULT 'standby'")
        # Account ownership: links each stored resume to the authenticated account that uploaded it.
        # Added non-destructively so existing user data and submissions are preserved.
        if "user_id" not in existing_cols:
            cursor.execute("ALTER TABLE submissions ADD COLUMN user_id TEXT")
        cursor.execute("CREATE INDEX IF NOT EXISTS idx_submissions_user_id ON submissions(user_id)")
        # Initialize Career Track tables
        from database.career_db import init_career_tables
        init_career_tables(conn)

        # Initialize Study Center tables
        from database.study_db import init_study_tables
        init_study_tables(conn)

        # Initialize Practice Center tables
        from database.practice_db import init_practice_tables
        init_practice_tables(conn)

        # Initialize Quiz Center tables (Milestone 4)
        from database.quiz_db import init_quiz_tables
        init_quiz_tables(conn)

        # Initialize Adaptive Learning tables (Milestone 5)
        from database.adaptive_db import init_adaptive_tables
        init_adaptive_tables(conn)

        # Initialize User Authentication & Accounts
        from database.auth_db import init_auth_tables
        init_auth_tables(conn)

        # Initialize Gamification & Avatar tables
        from services.gamification_service import init_gamification_tables
        init_gamification_tables()

        # Initialize Roadmap Hierarchy tables (Milestone B)
        from database.roadmap_hierarchy_db import init_roadmap_hierarchy_tables
        init_roadmap_hierarchy_tables(conn)
        
        conn.commit()
    except Exception:
        conn.rollback()
        raise
    finally:
        conn.close()

def save_submission(data):
    """
    Save a new resume submission record into SQLite.
    Returns the inserted record dictionary.
    """
    conn = get_db_connection()
    try:
        cursor = conn.cursor()
        
        now_iso = datetime.now(timezone.utc).strftime('%Y-%m-%d %H:%M:%S UTC')
        
        cursor.execute('''
            INSERT INTO submissions (
                id, original_filename, stored_filename, file_path,
                file_size, file_type, target_role, job_description,
                status, created_at, clean_text, parsed_data,
                analysis_data, analysis_status, user_id
            ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
        ''', (
            data['id'],
            data['original_filename'],
            data['stored_filename'],
            data['file_path'],
            data['file_size'],
            data['file_type'],
            data['target_role'],
            data.get('job_description', ''),
            data.get('status', 'uploaded_pending_analysis'),
            data.get('created_at', now_iso),
            data.get('clean_text', ''),
            data.get('parsed_data', ''),
            data.get('analysis_data', ''),
            data.get('analysis_status', 'standby'),
            data.get('user_id')
        ))
        
        conn.commit()
        return data
    except Exception:
        conn.rollback()
        raise
    finally:
        conn.close()

def update_submission_analysis(submission_id, analysis_data_json, analysis_status='complete'):
    """Update analysis results and status for an existing submission."""
    conn = get_db_connection()
    try:
        cursor = conn.cursor()
        
        cursor.execute('''
            UPDATE submissions
            SET analysis_data = ?, analysis_status = ?
            WHERE id = ?
        ''', (analysis_data_json, analysis_status, submission_id))
        
        conn.commit()
    except Exception:
        conn.rollback()
        raise
    finally:
        conn.close()

def get_submission_by_id(submission_id):
    """Fetch a single submission record by its unique ID."""
    if not submission_id:
        return None
    conn = get_db_connection()
    try:
        cursor = conn.cursor()
        cursor.execute('SELECT * FROM submissions WHERE id = ?', (submission_id,))
        row = cursor.fetchone()
        if row:
            return dict(row)
        return None
    finally:
        conn.close()

def get_recent_submissions(limit=5):
    """Fetch recent submissions for dashboard statistics or history."""
    conn = get_db_connection()
    try:
        cursor = conn.cursor()
        cursor.execute('SELECT * FROM submissions ORDER BY created_at DESC LIMIT ?', (limit,))
        rows = cursor.fetchall()
        return [dict(r) for r in rows]
    finally:
        conn.close()


def get_user_latest_submission_id(user_id):
    """
    Return the ID of the most recent resume submission owned by the given
    authenticated account, or None when the account has no stored resume.

    This is the single source of truth for account -> resume resolution and is
    what keeps one account's dashboard from ever rendering another account's resume.
    """
    if not user_id:
        return None
    conn = get_db_connection()
    try:
        cursor = conn.cursor()
        cursor.execute(
            'SELECT id FROM submissions WHERE user_id = ? ORDER BY created_at DESC, rowid DESC LIMIT 1',
            (user_id,)
        )
        row = cursor.fetchone()
        return row['id'] if row else None
    finally:
        conn.close()


def submission_belongs_to_user(submission_id, user_id):
    """
    Verify that a specific submission record belongs to the given account.
    Returns False for unknown submissions, anonymous records, or ownership mismatches.
    """
    if not submission_id or not user_id:
        return False
    conn = get_db_connection()
    try:
        cursor = conn.cursor()
        cursor.execute('SELECT user_id FROM submissions WHERE id = ?', (submission_id,))
        row = cursor.fetchone()
        if not row:
            return False
        return row['user_id'] == user_id
    except (sqlite3.OperationalError, sqlite3.DatabaseError):
        return False
    finally:
        conn.close()
