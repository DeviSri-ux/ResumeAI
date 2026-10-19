"""
Adaptive Learning Intelligence Database Layer for ResumeAI (Milestone 5).
Manages persistence and retrieval of derived adaptive learning states,
daily learning plans, and mastery snapshots without duplicating raw evidence tables.
"""

import sqlite3
import json
from datetime import datetime, timezone
from typing import Optional, Dict, Any, List
from config import Config


def get_db_connection():
    """Create and return a database connection with dict-like row access."""
    db_path = Config.DATABASE_PATH
    conn = sqlite3.connect(db_path, timeout=10.0)
    conn.execute("PRAGMA busy_timeout = 5000")
    conn.row_factory = sqlite3.Row
    return conn


def init_adaptive_tables(conn: Optional[sqlite3.Connection] = None):
    """Initialize SQLite tables for adaptive learning intelligence state."""
    should_close = False
    if conn is None:
        conn = get_db_connection()
        should_close = True

    try:
        cursor = conn.cursor()
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS adaptive_learning_state (
                id TEXT PRIMARY KEY,
                user_id TEXT NOT NULL,
                submission_id TEXT,
                current_topic_id TEXT,
                current_concept TEXT,
                mastery_score REAL NOT NULL DEFAULT 0.0,
                learning_state TEXT NOT NULL DEFAULT 'NOT_STARTED',
                recommended_action TEXT NOT NULL DEFAULT 'STUDY',
                priority_score REAL NOT NULL DEFAULT 0.5,
                reason TEXT NOT NULL,
                snapshot_json TEXT,
                updated_at TEXT NOT NULL
            )
        ''')
        cursor.execute('CREATE INDEX IF NOT EXISTS idx_adapt_user ON adaptive_learning_state(user_id)')
        cursor.execute('CREATE INDEX IF NOT EXISTS idx_adapt_sub ON adaptive_learning_state(submission_id)')
        cursor.execute('CREATE INDEX IF NOT EXISTS idx_adapt_state ON adaptive_learning_state(learning_state)')
        cursor.execute('CREATE INDEX IF NOT EXISTS idx_adapt_updated ON adaptive_learning_state(updated_at)')

        # Action history log for tracking feedback loop and recommendations over time
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS adaptive_action_history (
                id TEXT PRIMARY KEY,
                user_id TEXT NOT NULL,
                submission_id TEXT,
                action_type TEXT NOT NULL,
                topic_id TEXT NOT NULL,
                concept_id TEXT,
                priority_score REAL NOT NULL DEFAULT 0.5,
                reason TEXT NOT NULL,
                outcome_status TEXT DEFAULT 'recommended',
                created_at TEXT NOT NULL
            )
        ''')
        cursor.execute('CREATE INDEX IF NOT EXISTS idx_aah_user ON adaptive_action_history(user_id)')
        cursor.execute('CREATE INDEX IF NOT EXISTS idx_aah_created ON adaptive_action_history(created_at)')

        conn.commit()
    finally:
        if should_close:
            conn.close()


def save_adaptive_state(state_data: Dict[str, Any]) -> None:
    """Save or update the latest derived adaptive state snapshot for a user/submission."""
    conn = get_db_connection()
    try:
        cursor = conn.cursor()
        now_iso = datetime.now(timezone.utc).isoformat()
        state_id = f"adapt_{state_data['user_id']}_{state_data.get('submission_id') or 'global'}"
        
        snapshot = json.dumps(state_data.get('snapshot', {}))

        cursor.execute('''
            INSERT INTO adaptive_learning_state (
                id, user_id, submission_id, current_topic_id, current_concept,
                mastery_score, learning_state, recommended_action, priority_score,
                reason, snapshot_json, updated_at
            ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
            ON CONFLICT(id) DO UPDATE SET
                current_topic_id = excluded.current_topic_id,
                current_concept = excluded.current_concept,
                mastery_score = excluded.mastery_score,
                learning_state = excluded.learning_state,
                recommended_action = excluded.recommended_action,
                priority_score = excluded.priority_score,
                reason = excluded.reason,
                snapshot_json = excluded.snapshot_json,
                updated_at = excluded.updated_at
        ''', (
            state_id,
            state_data['user_id'],
            state_data.get('submission_id'),
            state_data.get('current_topic_id'),
            state_data.get('current_concept'),
            float(state_data.get('mastery_score', 0.0)),
            state_data.get('learning_state', 'NOT_STARTED'),
            state_data.get('recommended_action', 'STUDY'),
            float(state_data.get('priority_score', 0.5)),
            state_data.get('reason', ''),
            snapshot,
            now_iso
        ))
        conn.commit()
    finally:
        conn.close()


def get_cached_adaptive_state(user_id: str, submission_id: Optional[str] = None) -> Optional[Dict[str, Any]]:
    """Retrieve the cached adaptive learning state record if exists."""
    conn = get_db_connection()
    try:
        cursor = conn.cursor()
        if submission_id:
            cursor.execute(
                "SELECT * FROM adaptive_learning_state WHERE user_id = ? AND submission_id = ? LIMIT 1",
                (user_id, submission_id)
            )
        else:
            cursor.execute(
                "SELECT * FROM adaptive_learning_state WHERE user_id = ? AND (submission_id IS NULL OR submission_id = '') LIMIT 1",
                (user_id,)
            )
        row = cursor.fetchone()
        if not row:
            # Fallback to any recent state for this user
            cursor.execute(
                "SELECT * FROM adaptive_learning_state WHERE user_id = ? ORDER BY updated_at DESC LIMIT 1",
                (user_id,)
            )
            row = cursor.fetchone()

        if not row:
            return None

        d = dict(row)
        if d.get('snapshot_json'):
            try:
                d['snapshot'] = json.loads(d['snapshot_json'])
            except Exception:
                d['snapshot'] = {}
        return d
    finally:
        conn.close()


def record_action_taken(
    user_id: str,
    action_type: str,
    topic_id: str,
    concept_id: Optional[str] = None,
    priority_score: float = 0.5,
    reason: str = "",
    outcome_status: str = "started",
    submission_id: Optional[str] = None
) -> str:
    """Record an adaptive action taken by the learner into history."""
    conn = get_db_connection()
    try:
        cursor = conn.cursor()
        action_id = f"act_{datetime.now(timezone.utc).strftime('%Y%m%d%H%M%S')}_{topic_id[:8]}"
        now_iso = datetime.now(timezone.utc).isoformat()
        cursor.execute('''
            INSERT INTO adaptive_action_history (
                id, user_id, submission_id, action_type, topic_id,
                concept_id, priority_score, reason, outcome_status, created_at
            ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
        ''', (
            action_id,
            user_id,
            submission_id,
            action_type,
            topic_id,
            concept_id,
            float(priority_score),
            reason,
            outcome_status,
            now_iso
        ))
        conn.commit()
        return action_id
    finally:
        conn.close()


def get_user_action_history(user_id: str, limit: int = 10) -> List[Dict[str, Any]]:
    """Retrieve chronological log of adaptive recommendations and actions."""
    conn = get_db_connection()
    try:
        cursor = conn.cursor()
        cursor.execute(
            "SELECT * FROM adaptive_action_history WHERE user_id = ? ORDER BY created_at DESC LIMIT ?",
            (user_id, limit)
        )
        return [dict(r) for r in cursor.fetchall()]
    finally:
        conn.close()
