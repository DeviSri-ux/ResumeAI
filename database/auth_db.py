"""
Database access layer for User Accounts and Authentication in ResumeAI.
Provides:
- User registration with safe password hashing
- User authentication and credential verification
- Session persistence and retrieval
"""

import sqlite3
import uuid
from datetime import datetime, timezone
from werkzeug.security import generate_password_hash, check_password_hash
from database.db import get_db_connection


def init_auth_tables(conn: sqlite3.Connection):
    """Ensure users table exists with avatar and profile support."""
    cursor = conn.cursor()
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS users (
            id TEXT PRIMARY KEY,
            email TEXT UNIQUE NOT NULL,
            password_hash TEXT NOT NULL,
            name TEXT NOT NULL,
            created_at TEXT NOT NULL,
            last_login TEXT,
            avatar_id TEXT DEFAULT 'starter_scholar'
        )
    """)
    cursor.execute("PRAGMA table_info(users)")
    cols = [r["name"] for r in cursor.fetchall()]
    if "avatar_id" not in cols:
        cursor.execute("ALTER TABLE users ADD COLUMN avatar_id TEXT DEFAULT 'starter_scholar'")
    if "learning_language" not in cols:
        cursor.execute("ALTER TABLE users ADD COLUMN learning_language TEXT DEFAULT 'en'")
    conn.commit()


def create_user(email: str, password: str, name: str = None, avatar_id: str = "starter_scholar", learning_language: str = "en") -> dict:
    """Create a new user account with secure hashed password."""
    email = email.strip().lower()
    if not name:
        name = email.split('@')[0].replace('.', ' ').title()
    
    user_id = f"usr_{uuid.uuid4().hex[:12]}"
    pw_hash = generate_password_hash(password)
    now_iso = datetime.now(timezone.utc).isoformat()
    norm_lang = (learning_language or "en").strip()

    conn = get_db_connection()
    try:
        init_auth_tables(conn)
        cursor = conn.cursor()
        cursor.execute("""
            INSERT INTO users (id, email, password_hash, name, created_at, last_login, avatar_id, learning_language)
            VALUES (?, ?, ?, ?, ?, ?, ?, ?)
        """, (user_id, email, pw_hash, name, now_iso, now_iso, avatar_id or "starter_scholar", norm_lang))
        conn.commit()
        return {
            "id": user_id,
            "email": email,
            "name": name,
            "avatar_id": avatar_id or "starter_scholar",
            "learning_language": norm_lang,
            "created_at": now_iso
        }
    finally:
        conn.close()


def get_user_by_email(email: str) -> dict:
    """Retrieve user record by email."""
    conn = get_db_connection()
    try:
        init_auth_tables(conn)
        cursor = conn.cursor()
        cursor.execute("SELECT id, email, password_hash, name, created_at, avatar_id, learning_language FROM users WHERE email = ?", (email.strip().lower(),))
        row = cursor.fetchone()
        if row:
            d = dict(row)
            if not d.get("avatar_id"):
                d["avatar_id"] = "starter_scholar"
            if not d.get("learning_language"):
                d["learning_language"] = "en"
            return d
        return None
    finally:
        conn.close()


def get_user_by_id(user_id: str) -> dict:
    """Retrieve user record by ID."""
    conn = get_db_connection()
    try:
        init_auth_tables(conn)
        cursor = conn.cursor()
        cursor.execute("SELECT id, email, password_hash, name, created_at, avatar_id, learning_language FROM users WHERE id = ?", (user_id,))
        row = cursor.fetchone()
        if row:
            d = dict(row)
            if not d.get("avatar_id"):
                d["avatar_id"] = "starter_scholar"
            if not d.get("learning_language"):
                d["learning_language"] = "en"
            return d
        return None
    finally:
        conn.close()


def update_user_profile(user_id: str, name: str = None, avatar_id: str = None) -> bool:
    """Update display name and/or avatar for the user."""
    conn = get_db_connection()
    try:
        init_auth_tables(conn)
        cursor = conn.cursor()
        updates = []
        params = []
        if name and name.strip():
            updates.append("name = ?")
            params.append(name.strip())
        if avatar_id and avatar_id.strip():
            updates.append("avatar_id = ?")
            params.append(avatar_id.strip())
        if not updates:
            return True
        params.append(user_id)
        sql = f"UPDATE users SET {', '.join(updates)} WHERE id = ?"
        cursor.execute(sql, tuple(params))
        conn.commit()
        return cursor.rowcount > 0
    finally:
        conn.close()


def update_user_learning_language(user_id: str, language_code: str) -> bool:
    """Update learning medium language code for the user."""
    from services.multilingual.language_registry import normalize_language_code
    norm_lang = normalize_language_code(language_code)
    conn = get_db_connection()
    try:
        init_auth_tables(conn)
        cursor = conn.cursor()
        cursor.execute("UPDATE users SET learning_language = ? WHERE id = ?", (norm_lang, user_id))
        conn.commit()
        return cursor.rowcount > 0
    finally:
        conn.close()


def verify_user_credentials(email: str, password: str) -> dict:
    """Verify email & password, returning user data on success, or None on failure."""
    user = get_user_by_email(email)
    if not user:
        return None
    if check_password_hash(user['password_hash'], password):
        # Update last login
        conn = get_db_connection()
        try:
            conn.execute("UPDATE users SET last_login = ? WHERE id = ?", (
                datetime.now(timezone.utc).isoformat(),
                user['id']
            ))
            conn.commit()
        finally:
            conn.close()
        return {
            "id": user['id'],
            "email": user['email'],
            "name": user['name'],
            "avatar_id": user.get('avatar_id') or "starter_scholar",
            "learning_language": user.get('learning_language') or "en"
        }
    return None
