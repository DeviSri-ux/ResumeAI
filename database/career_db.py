"""
Career Track Database Operations for ResumeAI.
Handles persistence, retrieval, and updates for:
- Career profiles
- Skill profiles
- Skill gaps
- Roadmaps & roadmap items
- User progress
- Notifications
- Resume improvement history
Uses safe parameterized queries and transactional commits.
"""

import json
import sqlite3
from typing import Optional, Dict, Any, List
from database.db import get_db_connection
from services.career_track.models import (
    CareerProfile,
    SkillProfile,
    SkillItem,
    SkillGap,
    Roadmap,
    RoadmapItem,
    UserProgress,
    NotificationItem,
    ResumeImprovementItem
)


def init_career_tables(conn: sqlite3.Connection):
    """Create Career Track tables if they do not exist."""
    cursor = conn.cursor()

    cursor.execute('''
        CREATE TABLE IF NOT EXISTS career_profiles (
            submission_id TEXT PRIMARY KEY,
            target_role TEXT NOT NULL,
            summary TEXT NOT NULL,
            experience_level TEXT,
            strengths TEXT,
            missing_areas TEXT,
            created_at TEXT NOT NULL,
            updated_at TEXT NOT NULL,
            FOREIGN KEY (submission_id) REFERENCES submissions(id) ON DELETE CASCADE
        )
    ''')

    cursor.execute('''
        CREATE TABLE IF NOT EXISTS skill_profiles (
            submission_id TEXT PRIMARY KEY,
            detected_skills TEXT NOT NULL,
            total_detected INTEGER NOT NULL DEFAULT 0,
            created_at TEXT NOT NULL,
            FOREIGN KEY (submission_id) REFERENCES submissions(id) ON DELETE CASCADE
        )
    ''')

    cursor.execute('''
        CREATE TABLE IF NOT EXISTS skill_gaps (
            id TEXT PRIMARY KEY,
            submission_id TEXT NOT NULL,
            skill_name TEXT NOT NULL,
            status TEXT NOT NULL,
            evidence_category TEXT NOT NULL,
            why_it_matters TEXT NOT NULL,
            what_to_learn TEXT NOT NULL,
            what_to_practice TEXT NOT NULL,
            what_to_add_to_resume TEXT NOT NULL,
            priority_tier TEXT NOT NULL,
            priority_reason TEXT,
            resume_evidence TEXT,
            jd_evidence TEXT,
            created_at TEXT NOT NULL,
            FOREIGN KEY (submission_id) REFERENCES submissions(id) ON DELETE CASCADE
        )
    ''')
    cursor.execute('CREATE INDEX IF NOT EXISTS idx_skill_gaps_sub ON skill_gaps(submission_id)')

    cursor.execute('''
        CREATE TABLE IF NOT EXISTS roadmaps (
            submission_id TEXT PRIMARY KEY,
            target_role TEXT NOT NULL,
            current_stage INTEGER NOT NULL DEFAULT 1,
            total_stages INTEGER NOT NULL DEFAULT 7,
            completion_percentage REAL NOT NULL DEFAULT 0.0,
            created_at TEXT NOT NULL,
            updated_at TEXT NOT NULL,
            FOREIGN KEY (submission_id) REFERENCES submissions(id) ON DELETE CASCADE
        )
    ''')

    cursor.execute('''
        CREATE TABLE IF NOT EXISTS roadmap_items (
            id TEXT PRIMARY KEY,
            submission_id TEXT NOT NULL,
            stage_number INTEGER NOT NULL,
            stage_title TEXT NOT NULL,
            what_text TEXT NOT NULL,
            why_text TEXT NOT NULL,
            learn_items TEXT NOT NULL,
            practice_items TEXT NOT NULL,
            build_text TEXT NOT NULL,
            resume_action TEXT NOT NULL,
            completion_condition TEXT NOT NULL,
            status TEXT NOT NULL DEFAULT 'not_started',
            completed_at TEXT,
            FOREIGN KEY (submission_id) REFERENCES submissions(id) ON DELETE CASCADE
        )
    ''')
    cursor.execute('CREATE INDEX IF NOT EXISTS idx_roadmap_items_sub ON roadmap_items(submission_id)')

    # Progress for the roadmap's own required concepts. This is the only derived
    # structure the roadmap keeps: the Stage -> Topic -> Subtopic tree that used
    # to live here duplicated the roadmap and discarded concepts, so it is gone.
    from database.learning_unit_progress_db import init_learning_unit_progress_table
    init_learning_unit_progress_table(cursor)

    cursor.execute('''
        CREATE TABLE IF NOT EXISTS user_progress (
            submission_id TEXT PRIMARY KEY,
            current_stage INTEGER NOT NULL DEFAULT 1,
            completed_stages TEXT NOT NULL DEFAULT '[]',
            completed_topics TEXT NOT NULL DEFAULT '[]',
            completed_practices TEXT NOT NULL DEFAULT '[]',
            completed_projects TEXT NOT NULL DEFAULT '[]',
            overall_completion_rate REAL NOT NULL DEFAULT 0.0,
            last_active_at TEXT NOT NULL,
            FOREIGN KEY (submission_id) REFERENCES submissions(id) ON DELETE CASCADE
        )
    ''')

    cursor.execute('''
        CREATE TABLE IF NOT EXISTS notifications (
            id TEXT PRIMARY KEY,
            submission_id TEXT NOT NULL,
            title TEXT NOT NULL,
            message TEXT NOT NULL,
            reason TEXT NOT NULL,
            priority TEXT NOT NULL DEFAULT 'INFO',
            action_url TEXT,
            is_read INTEGER NOT NULL DEFAULT 0,
            created_at TEXT NOT NULL,
            related_entity TEXT,
            FOREIGN KEY (submission_id) REFERENCES submissions(id) ON DELETE CASCADE
        )
    ''')
    cursor.execute('CREATE INDEX IF NOT EXISTS idx_notifications_sub ON notifications(submission_id)')

    cursor.execute('''
        CREATE TABLE IF NOT EXISTS resume_improvement_history (
            id TEXT PRIMARY KEY,
            submission_id TEXT NOT NULL,
            problem TEXT NOT NULL,
            why_it_matters TEXT NOT NULL,
            evidence TEXT NOT NULL,
            recommended_action TEXT NOT NULL,
            example TEXT,
            target_section TEXT,
            status TEXT NOT NULL DEFAULT 'pending',
            created_at TEXT NOT NULL,
            resolved_at TEXT,
            FOREIGN KEY (submission_id) REFERENCES submissions(id) ON DELETE CASCADE
        )
    ''')
    cursor.execute('CREATE INDEX IF NOT EXISTS idx_improvements_sub ON resume_improvement_history(submission_id)')


# ---------------------------------------------------------------------------
# Career Profile DB Helpers
# ---------------------------------------------------------------------------

def save_career_profile(profile: CareerProfile) -> None:
    """Insert or replace a career profile record."""
    conn = get_db_connection()
    try:
        cursor = conn.cursor()
        cursor.execute('''
            INSERT OR REPLACE INTO career_profiles (
                submission_id, target_role, summary, experience_level,
                strengths, missing_areas, created_at, updated_at
            ) VALUES (?, ?, ?, ?, ?, ?, ?, ?)
        ''', (
            profile.submission_id,
            profile.target_role,
            profile.current_profile_summary,
            profile.experience_level,
            json.dumps(profile.current_strengths),
            json.dumps(profile.missing_or_weak_areas),
            profile.created_at,
            profile.updated_at
        ))
        conn.commit()
    finally:
        conn.close()


def get_career_profile(submission_id: str) -> Optional[CareerProfile]:
    """Retrieve career profile by submission_id."""
    conn = get_db_connection()
    try:
        cursor = conn.cursor()
        cursor.execute('SELECT * FROM career_profiles WHERE submission_id = ?', (submission_id,))
        row = cursor.fetchone()
        if not row:
            return None
        return CareerProfile(
            submission_id=row['submission_id'],
            target_role=row['target_role'],
            current_profile_summary=row['summary'],
            experience_level=row['experience_level'] or "Entry Level / Emerging",
            current_strengths=json.loads(row['strengths'] or '[]'),
            missing_or_weak_areas=json.loads(row['missing_areas'] or '[]'),
            created_at=row['created_at'],
            updated_at=row['updated_at']
        )
    finally:
        conn.close()


# ---------------------------------------------------------------------------
# Skill Profile DB Helpers
# ---------------------------------------------------------------------------

def save_skill_profile(profile: SkillProfile) -> None:
    """Insert or replace a candidate skill profile."""
    conn = get_db_connection()
    try:
        cursor = conn.cursor()
        raw_skills = [s.to_dict() for s in profile.detected_skills]
        cursor.execute('''
            INSERT OR REPLACE INTO skill_profiles (
                submission_id, detected_skills, total_detected, created_at
            ) VALUES (?, ?, ?, ?)
        ''', (
            profile.submission_id,
            json.dumps(raw_skills),
            profile.total_detected,
            profile.created_at
        ))
        conn.commit()
    finally:
        conn.close()


def get_skill_profile(submission_id: str) -> Optional[SkillProfile]:
    """Retrieve skill profile for a submission."""
    conn = get_db_connection()
    try:
        cursor = conn.cursor()
        cursor.execute('SELECT * FROM skill_profiles WHERE submission_id = ?', (submission_id,))
        row = cursor.fetchone()
        if not row:
            return None
        raw_skills = json.loads(row['detected_skills'] or '[]')
        skills = [SkillItem.from_dict(s) for s in raw_skills]
        return SkillProfile(
            submission_id=row['submission_id'],
            detected_skills=skills,
            total_detected=row['total_detected'],
            created_at=row['created_at']
        )
    finally:
        conn.close()


# ---------------------------------------------------------------------------
# Skill Gaps DB Helpers
# ---------------------------------------------------------------------------

def save_skill_gaps(gaps: List[SkillGap], submission_id: str) -> None:
    """Replace all skill gaps for a given submission."""
    conn = get_db_connection()
    try:
        cursor = conn.cursor()
        cursor.execute('DELETE FROM skill_gaps WHERE submission_id = ?', (submission_id,))
        for gap in gaps:
            cursor.execute('''
                INSERT INTO skill_gaps (
                    id, submission_id, skill_name, status, evidence_category,
                    why_it_matters, what_to_learn, what_to_practice,
                    what_to_add_to_resume, priority_tier, priority_reason,
                    resume_evidence, jd_evidence, created_at
                ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
            ''', (
                gap.id,
                gap.submission_id,
                gap.skill_name,
                gap.status,
                gap.evidence_category,
                gap.why_it_matters,
                gap.what_to_learn,
                gap.what_to_practice,
                gap.what_to_add_to_resume,
                gap.priority_tier,
                gap.priority_reason,
                gap.resume_evidence,
                gap.jd_evidence,
                gap.created_at
            ))
        conn.commit()
    finally:
        conn.close()


def get_skill_gaps(submission_id: str) -> List[SkillGap]:
    """Retrieve all skill gaps for a submission."""
    conn = get_db_connection()
    try:
        cursor = conn.cursor()
        cursor.execute('SELECT * FROM skill_gaps WHERE submission_id = ? ORDER BY priority_tier ASC', (submission_id,))
        rows = cursor.fetchall()
        return [
            SkillGap(
                id=r['id'],
                submission_id=r['submission_id'],
                skill_name=r['skill_name'],
                status=r['status'],
                evidence_category=r['evidence_category'],
                why_it_matters=r['why_it_matters'],
                what_to_learn=r['what_to_learn'],
                what_to_practice=r['what_to_practice'],
                what_to_add_to_resume=r['what_to_add_to_resume'],
                priority_tier=r['priority_tier'],
                priority_reason=r['priority_reason'] or "",
                resume_evidence=r['resume_evidence'],
                jd_evidence=r['jd_evidence'],
                created_at=r['created_at']
            )
            for r in rows
        ]
    finally:
        conn.close()


# ---------------------------------------------------------------------------
# Roadmap DB Helpers
# ---------------------------------------------------------------------------

def save_roadmap(roadmap: Roadmap) -> None:
    """Save or replace a full roadmap including its stage items.

    Roadmap items are rebuilt on every save, so the existing per-stage status
    and completion timestamp are captured first and restored afterwards.
    Regenerating a roadmap (for example after a target-role change) must never
    silently erase a learner's recorded stage completion.
    """
    conn = get_db_connection()
    try:
        cursor = conn.cursor()
        cursor.execute('''
            INSERT OR REPLACE INTO roadmaps (
                submission_id, target_role, current_stage, total_stages,
                completion_percentage, created_at, updated_at
            ) VALUES (?, ?, ?, ?, ?, ?, ?)
        ''', (
            roadmap.submission_id,
            roadmap.target_role,
            roadmap.current_stage,
            roadmap.total_stages,
            roadmap.completion_percentage,
            roadmap.created_at,
            roadmap.updated_at
        ))

        # Preserve real progress across the rebuild, keyed by both stage title and stage number
        # so completion survives when stage numbers shift due to dynamic personalization.
        import re
        cursor.execute(
            'SELECT stage_number, stage_title, status, completed_at FROM roadmap_items WHERE submission_id = ?',
            (roadmap.submission_id,)
        )
        prior_by_num = {}
        prior_by_title = {}
        for row in cursor.fetchall():
            s_num = row['stage_number']
            s_title = (row['stage_title'] or '').strip()
            clean_title = re.sub(r'^\s*stage\s*\d+\s*[:\-]\s*', '', s_title, flags=re.IGNORECASE).strip().lower()
            prior_by_num[s_num] = (row['status'], row['completed_at'])
            if clean_title:
                prior_by_title[clean_title] = (row['status'], row['completed_at'])

        cursor.execute('DELETE FROM roadmap_items WHERE submission_id = ?', (roadmap.submission_id,))
        for item in roadmap.stages:
            clean_item_title = re.sub(r'^\s*stage\s*\d+\s*[:\-]\s*', '', item.stage_title, flags=re.IGNORECASE).strip().lower()
            prior_status_value, prior_completed_at = prior_by_title.get(clean_item_title, (None, None))
            if not prior_status_value:
                prior_status_value, prior_completed_at = prior_by_num.get(item.stage_number, (None, None))

            # A stage that was already completed stays completed.
            status = item.status
            completed_at = item.completed_at
            if prior_status_value == 'completed':
                status = 'completed'
                completed_at = completed_at or prior_completed_at
            elif prior_status_value and prior_status_value != 'not_started':
                status = prior_status_value
            cursor.execute('''
                INSERT OR REPLACE INTO roadmap_items (
                    id, submission_id, stage_number, stage_title, what_text,
                    why_text, learn_items, practice_items, build_text,
                    resume_action, completion_condition, status, completed_at
                ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
            ''', (
                item.id,
                item.submission_id,
                item.stage_number,
                item.stage_title,
                item.what,
                item.why,
                json.dumps(item.learn),
                json.dumps(item.practice),
                item.build,
                item.resume_action,
                item.completion_condition,
                status,
                completed_at
            ))
        conn.commit()
    finally:
        conn.close()

    try:
        from database.roadmap_hierarchy_db import ensure_roadmap_hierarchy
        ensure_roadmap_hierarchy(roadmap.submission_id)
    except Exception:
        pass


def get_roadmap(submission_id: str) -> Optional[Roadmap]:
    """Retrieve full roadmap with all stage items."""
    conn = get_db_connection()
    try:
        cursor = conn.cursor()
        cursor.execute('SELECT * FROM roadmaps WHERE submission_id = ?', (submission_id,))
        r_row = cursor.fetchone()
        if not r_row:
            return None

        cursor.execute('SELECT * FROM roadmap_items WHERE submission_id = ? ORDER BY stage_number ASC', (submission_id,))
        item_rows = cursor.fetchall()

        stages = [
            RoadmapItem(
                id=i['id'],
                submission_id=i['submission_id'],
                stage_number=i['stage_number'],
                stage_title=i['stage_title'],
                what=i['what_text'],
                why=i['why_text'],
                learn=json.loads(i['learn_items'] or '[]'),
                practice=json.loads(i['practice_items'] or '[]'),
                build=i['build_text'],
                resume_action=i['resume_action'],
                completion_condition=i['completion_condition'],
                status=i['status'],
                completed_at=i['completed_at']
            )
            for i in item_rows
        ]

        return Roadmap(
            submission_id=r_row['submission_id'],
            target_role=r_row['target_role'],
            current_stage=r_row['current_stage'],
            total_stages=r_row['total_stages'],
            stages=stages,
            completion_percentage=r_row['completion_percentage'],
            created_at=r_row['created_at'],
            updated_at=r_row['updated_at']
        )
    finally:
        conn.close()


# ---------------------------------------------------------------------------
# User Progress DB Helpers
# ---------------------------------------------------------------------------

def save_user_progress(progress: UserProgress) -> None:
    """Insert or replace user progress record."""
    conn = get_db_connection()
    try:
        cursor = conn.cursor()
        cursor.execute('''
            INSERT OR REPLACE INTO user_progress (
                submission_id, current_stage, completed_stages,
                completed_topics, completed_practices, completed_projects,
                overall_completion_rate, last_active_at
            ) VALUES (?, ?, ?, ?, ?, ?, ?, ?)
        ''', (
            progress.submission_id,
            progress.current_stage,
            json.dumps(progress.completed_stages),
            json.dumps(progress.completed_topics),
            json.dumps(progress.completed_practices),
            json.dumps(progress.completed_projects),
            progress.overall_completion_rate,
            progress.last_active_at
        ))
        conn.commit()
    finally:
        conn.close()


def get_user_progress(submission_id: str) -> Optional[UserProgress]:
    """Retrieve progress state for a submission."""
    conn = get_db_connection()
    try:
        cursor = conn.cursor()
        cursor.execute('SELECT * FROM user_progress WHERE submission_id = ?', (submission_id,))
        row = cursor.fetchone()
        if not row:
            return None
        return UserProgress(
            submission_id=row['submission_id'],
            current_stage=row['current_stage'],
            completed_stages=json.loads(row['completed_stages'] or '[]'),
            completed_topics=json.loads(row['completed_topics'] or '[]'),
            completed_practices=json.loads(row['completed_practices'] or '[]'),
            completed_projects=json.loads(row['completed_projects'] or '[]'),
            overall_completion_rate=row['overall_completion_rate'],
            last_active_at=row['last_active_at']
        )
    finally:
        conn.close()


# ---------------------------------------------------------------------------
# Notifications DB Helpers
# ---------------------------------------------------------------------------

def save_notification(notif: NotificationItem) -> None:
    """Insert or replace a notification record."""
    conn = get_db_connection()
    try:
        cursor = conn.cursor()
        cursor.execute('''
            INSERT OR REPLACE INTO notifications (
                id, submission_id, title, message, reason,
                priority, action_url, is_read, created_at, related_entity
            ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
        ''', (
            notif.id,
            notif.submission_id,
            notif.title,
            notif.message,
            notif.reason,
            notif.priority,
            notif.action_url,
            1 if notif.read else 0,
            notif.created_at,
            notif.related_entity
        ))
        conn.commit()
    finally:
        conn.close()


def get_notifications(submission_id: str, unread_only: bool = False) -> List[NotificationItem]:
    """Retrieve notifications for a submission."""
    conn = get_db_connection()
    try:
        cursor = conn.cursor()
        if unread_only:
            cursor.execute('SELECT * FROM notifications WHERE submission_id = ? AND is_read = 0 ORDER BY created_at DESC', (submission_id,))
        else:
            cursor.execute('SELECT * FROM notifications WHERE submission_id = ? ORDER BY created_at DESC', (submission_id,))
        rows = cursor.fetchall()
        return [
            NotificationItem(
                id=r['id'],
                submission_id=r['submission_id'],
                title=r['title'],
                message=r['message'],
                reason=r['reason'],
                priority=r['priority'],
                action_url=r['action_url'] or "",
                read=bool(r['is_read']),
                created_at=r['created_at'],
                related_entity=r['related_entity'] or ""
            )
            for r in rows
        ]
    finally:
        conn.close()


def mark_notification_read(target_id: str) -> None:
    """Mark a specific notification (or all notifications for a submission) as read."""
    conn = get_db_connection()
    try:
        cursor = conn.cursor()
        cursor.execute('UPDATE notifications SET is_read = 1 WHERE id = ? OR submission_id = ?', (target_id, target_id))
        conn.commit()
    finally:
        conn.close()
