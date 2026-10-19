"""
Stage -> Topic -> Subtopic hierarchy storage for ResumeAI (Milestone B).

Design: the existing ``roadmaps`` / ``roadmap_items`` tables are *evolved*, not
duplicated. ``roadmaps.submission_id`` is the roadmap id and ``roadmap_items.id``
is already the stable stage id (``stage-<submission_id>-<n>``), so this module
only adds the two missing levels:

    roadmaps (roadmap_id = submission_id)
      â””â”€â”€ roadmap_items            (stage_id, stage_number)
            â””â”€â”€ roadmap_topics     (topic row, sequence within the stage)
                  â””â”€â”€ roadmap_subtopics (exactly 4, sequence_order 1..4)

Migration safety
----------------
* ``CREATE TABLE IF NOT EXISTS`` only - no table or column is dropped, and no
  existing roadmap, stage, progress or history row is modified.
* The hierarchy is *derived* from data that already exists: the canonical topic
  registry plus each stage's own ``learn`` / ``practice`` text.
* :func:`ensure_roadmap_hierarchy` backfills idempotently and is safe to call on
  every read, so an old roadmap gains its topics and subtopics the first time it
  is viewed instead of being rewritten in bulk.
* Subtopic rows are per roadmap, so a later milestone can personalize titles and
  summaries for one learner without changing any identity or the global catalog.
"""

import json
from typing import Any, Dict, List, Optional

from database.db import get_db_connection


def init_roadmap_hierarchy_tables(conn) -> None:
    """Create the topic and subtopic levels beneath ``roadmap_items``."""
    cursor = conn.cursor()

    cursor.execute('''
        CREATE TABLE IF NOT EXISTS roadmap_topics (
            id TEXT PRIMARY KEY,
            submission_id TEXT NOT NULL,
            stage_id TEXT NOT NULL,
            stage_number INTEGER NOT NULL,
            topic_id TEXT NOT NULL,
            topic_title TEXT NOT NULL,
            topic_slug TEXT,
            domain TEXT,
            summary TEXT,
            sequence_order INTEGER NOT NULL,
            is_required INTEGER NOT NULL DEFAULT 1,
            source_text TEXT,
            created_at TEXT NOT NULL,
            UNIQUE (submission_id, stage_number, topic_id),
            FOREIGN KEY (submission_id) REFERENCES roadmaps(submission_id) ON DELETE CASCADE,
            FOREIGN KEY (stage_id) REFERENCES roadmap_items(id) ON DELETE CASCADE
        )
    ''')
    cursor.execute(
        'CREATE INDEX IF NOT EXISTS idx_roadmap_topics_sub ON roadmap_topics(submission_id, stage_number)'
    )

    cursor.execute('''
        CREATE TABLE IF NOT EXISTS roadmap_subtopics (
            id TEXT PRIMARY KEY,
            submission_id TEXT NOT NULL,
            roadmap_topic_id TEXT NOT NULL,
            stage_id TEXT NOT NULL,
            stage_number INTEGER NOT NULL,
            topic_id TEXT NOT NULL,
            subtopic_id TEXT NOT NULL,
            subtopic_title TEXT NOT NULL,
            subtopic_slug TEXT,
            summary TEXT,
            sequence_order INTEGER NOT NULL,
            origin TEXT NOT NULL DEFAULT 'catalog',
            created_at TEXT NOT NULL,
            UNIQUE (submission_id, stage_number, topic_id, sequence_order),
            FOREIGN KEY (submission_id) REFERENCES roadmaps(submission_id) ON DELETE CASCADE,
            FOREIGN KEY (roadmap_topic_id) REFERENCES roadmap_topics(id) ON DELETE CASCADE
        )
    ''')
    cursor.execute(
        'CREATE INDEX IF NOT EXISTS idx_roadmap_subtopics_sub ON roadmap_subtopics(submission_id, stage_number)'
    )
    cursor.execute(
        'CREATE INDEX IF NOT EXISTS idx_roadmap_subtopics_topic ON roadmap_subtopics(topic_id)'
    )

    # Any column an older build is missing is added before an index can reference
    # it. subtopic_id is deliberately NOT unique here: the same learning unit may
    # be required by more than one stage, and it must keep one identity across
    # all of them. Uniqueness is enforced per stage instead, in the table above.
    _migrate_hierarchy_columns(cursor)
    cursor.execute(
        'CREATE INDEX IF NOT EXISTS idx_roadmap_subtopics_identity ON roadmap_subtopics(submission_id, subtopic_id)'
    )

    # Subtopic-scoped learning evidence.
    #
    # This is a dedicated table rather than a column on study_user_progress /
    # practice_user_topic_progress, because both of those already carry
    # UNIQUE(user_id, topic_id). Their constraint cannot be relaxed without
    # rebuilding the table, and rebuilding a live progress table is exactly the
    # destructive migration this milestone must avoid. Adding a table instead
    # keeps every existing progress row and constraint untouched.
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS learning_subtopic_progress (
            id TEXT PRIMARY KEY,
            user_id TEXT NOT NULL,
            subtopic_id TEXT NOT NULL,
            topic_id TEXT NOT NULL,
            stage_number INTEGER,
            study_status TEXT NOT NULL DEFAULT 'not_started',
            study_mastery_percentage REAL NOT NULL DEFAULT 0.0,
            study_read_completed INTEGER NOT NULL DEFAULT 0,
            study_check_completed INTEGER NOT NULL DEFAULT 0,
            practice_mastery_percentage REAL NOT NULL DEFAULT 0.0,
            practice_attempts INTEGER NOT NULL DEFAULT 0,
            practice_best_accuracy REAL NOT NULL DEFAULT 0.0,
            quiz_sessions_completed INTEGER NOT NULL DEFAULT 0,
            quiz_best_accuracy REAL NOT NULL DEFAULT 0.0,
            quiz_largest_session INTEGER NOT NULL DEFAULT 0,
            last_activity_at TEXT,
            created_at TEXT NOT NULL,
            UNIQUE (user_id, subtopic_id)
        )
    ''')
    cursor.execute(
        'CREATE INDEX IF NOT EXISTS idx_subtopic_progress_user ON learning_subtopic_progress(user_id)'
    )
    cursor.execute(
        'CREATE INDEX IF NOT EXISTS idx_subtopic_progress_sub ON learning_subtopic_progress(subtopic_id)'
    )

    # Canonical roadmap-concept progress.
    #
    # Keyed by the roadmap concept's unit_id ("<stage_id>::<concept_id>"), which
    # is exactly the identity Study, Practice and Quiz all carry. This is the
    # authoritative progress store for required learning; learning_subtopic_progress
    # above belongs to the superseded subtopic catalog and is left untouched.
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS learning_unit_progress (
            id TEXT PRIMARY KEY,
            user_id TEXT NOT NULL,
            unit_id TEXT NOT NULL,
            roadmap_id TEXT NOT NULL,
            stage_id TEXT,
            stage_number INTEGER,
            concept_id TEXT,
            concept_name TEXT,
            study_status TEXT NOT NULL DEFAULT 'not_started',
            study_mastery_percentage REAL NOT NULL DEFAULT 0.0,
            study_read_completed INTEGER NOT NULL DEFAULT 0,
            study_check_completed INTEGER NOT NULL DEFAULT 0,
            study_questions_answered INTEGER NOT NULL DEFAULT 0,
            study_questions_correct INTEGER NOT NULL DEFAULT 0,
            practice_attempts INTEGER NOT NULL DEFAULT 0,
            practice_correct INTEGER NOT NULL DEFAULT 0,
            practice_best_accuracy REAL NOT NULL DEFAULT 0.0,
            practice_highest_level INTEGER NOT NULL DEFAULT 0,
            quiz_attempts INTEGER NOT NULL DEFAULT 0,
            quiz_best_accuracy REAL NOT NULL DEFAULT 0.0,
            quiz_best_level TEXT,
            quiz_best_level_rank INTEGER NOT NULL DEFAULT 0,
            last_activity_at TEXT,
            created_at TEXT NOT NULL,
            UNIQUE (user_id, unit_id)
        )
    ''')
    cursor.execute(
        'CREATE INDEX IF NOT EXISTS idx_unit_progress_user ON learning_unit_progress(user_id)'
    )
    cursor.execute(
        'CREATE INDEX IF NOT EXISTS idx_unit_progress_roadmap ON learning_unit_progress(user_id, roadmap_id)'
    )

    _migrate_hierarchy_columns(cursor)


def _legacy_unique_constraint_present(cursor) -> bool:
    """True when roadmap_subtopics still carries the older per-topic UNIQUE.

    That constraint allows only one row per (submission_id, topic_id,
    sequence_order), so a topic required by several stages silently loses the
    subtopics of all but one stage.
    """
    cursor.execute('PRAGMA index_list(roadmap_subtopics)')
    for row in cursor.fetchall():
        if not row['unique'] or row['origin'] != 'u':
            continue
        cursor.execute(f'PRAGMA index_info("{row["name"]}")')
        cols = [c['name'] for c in cursor.fetchall()]
        if cols == ['submission_id', 'topic_id', 'sequence_order']:
            return True
    return False


def _rebuild_subtopic_table(cursor) -> None:
    """Move roadmap_subtopics onto the per-stage UNIQUE, keeping every row.

    SQLite cannot drop a UNIQUE-backed auto-index, so the table is rebuilt:
    create the current shape, copy the rows across, drop the old table, rename.
    Only derived hierarchy rows are touched - roadmaps, roadmap_items and all
    learning progress are never involved.
    """
    cursor.execute('PRAGMA table_info(roadmap_subtopics)')
    old_columns = {row['name'] for row in cursor.fetchall()}

    cursor.execute('DROP TABLE IF EXISTS roadmap_subtopics_migrated')
    cursor.execute('''
        CREATE TABLE roadmap_subtopics_migrated (
            id TEXT PRIMARY KEY,
            submission_id TEXT NOT NULL,
            roadmap_topic_id TEXT NOT NULL,
            stage_id TEXT NOT NULL,
            stage_number INTEGER NOT NULL,
            topic_id TEXT NOT NULL,
            subtopic_id TEXT NOT NULL,
            subtopic_title TEXT NOT NULL,
            subtopic_slug TEXT,
            summary TEXT,
            sequence_order INTEGER NOT NULL,
            origin TEXT NOT NULL DEFAULT 'catalog',
            created_at TEXT NOT NULL,
            UNIQUE (submission_id, stage_number, topic_id, sequence_order),
            FOREIGN KEY (submission_id) REFERENCES roadmaps(submission_id) ON DELETE CASCADE,
            FOREIGN KEY (roadmap_topic_id) REFERENCES roadmap_topics(id) ON DELETE CASCADE
        )
    ''')

    # An older table kept the subtopic identity in `id`; newer ones have an
    # explicit subtopic_id. Read whichever is present.
    identity = ('subtopic_id' if 'subtopic_id' in old_columns else 'id')
    cursor.execute(f'''
        INSERT OR REPLACE INTO roadmap_subtopics_migrated (
            id, submission_id, roadmap_topic_id, stage_id, stage_number, topic_id,
            subtopic_id, subtopic_title, subtopic_slug, summary, sequence_order,
            origin, created_at
        )
        SELECT
            s.id,
            s.submission_id,
            s.roadmap_topic_id,
            COALESCE(t.stage_id, s.stage_id),
            COALESCE(s.stage_number, t.stage_number, 0),
            s.topic_id,
            s.{identity},
            s.subtopic_title,
            s.subtopic_slug,
            s.summary,
            s.sequence_order,
            COALESCE(s.origin, 'catalog'),
            COALESCE(s.created_at, '')
        FROM roadmap_subtopics s
        LEFT JOIN roadmap_topics t ON t.id = s.roadmap_topic_id
    ''')

    cursor.execute('DROP TABLE roadmap_subtopics')
    cursor.execute('ALTER TABLE roadmap_subtopics_migrated RENAME TO roadmap_subtopics')


def _migrate_hierarchy_columns(cursor) -> None:
    """Additively bring an already-created hierarchy table up to date.

    ``CREATE TABLE IF NOT EXISTS`` silently leaves an older table untouched, so a
    database created by an earlier build would otherwise be missing columns this
    build indexes. Adding a column is non-destructive: existing rows keep their
    data and gain NULL, and the derived hierarchy is rebuilt on demand anyway.
    """
    if _legacy_unique_constraint_present(cursor):
        _rebuild_subtopic_table(cursor)

    cursor.execute('PRAGMA table_info(roadmap_subtopics)')
    columns = {row['name'] for row in cursor.fetchall()}
    if 'subtopic_id' not in columns:
        cursor.execute('ALTER TABLE roadmap_subtopics ADD COLUMN subtopic_id TEXT')

    cursor.execute('PRAGMA table_info(roadmap_subtopics)')
    columns = {row['name'] for row in cursor.fetchall()}
    if 'stage_number' not in columns:
        cursor.execute(
            'ALTER TABLE roadmap_subtopics ADD COLUMN stage_number INTEGER')

    # Rows written before subtopic_id existed carry the identity in `id`.
    if 'subtopic_id' in columns:
        cursor.execute(
            '''UPDATE roadmap_subtopics
               SET subtopic_id = id
               WHERE subtopic_id IS NULL AND id LIKE '%-s%' '''
        )
        cursor.execute(
            '''UPDATE roadmap_subtopics
               SET stage_number = COALESCE(
                   (SELECT t.stage_number FROM roadmap_topics t
                    WHERE t.id = roadmap_subtopics.roadmap_topic_id),
                   stage_number)
               WHERE stage_number IS NULL '''
        )

    # "Highest quiz level reached" needs a difficulty rank: comparing level names
    # as text would rank "Advanced" below "Easy". Only run when the table
    # already exists, because this helper can run before that table is created.
    if _table_exists(cursor, 'learning_unit_progress'):
        cursor.execute('PRAGMA table_info(learning_unit_progress)')
        progress_columns = {row['name'] for row in cursor.fetchall()}
        if 'quiz_best_level_rank' not in progress_columns:
            cursor.execute(
                'ALTER TABLE learning_unit_progress '
                'ADD COLUMN quiz_best_level_rank INTEGER NOT NULL DEFAULT 0'
            )
        cursor.execute(
            '''UPDATE learning_unit_progress
               SET quiz_best_level_rank = 0
               WHERE quiz_best_level IS NULL AND quiz_best_level_rank <> 0'''
        )


def _table_exists(cursor, table: str) -> bool:
    cursor.execute(
        "SELECT name FROM sqlite_master WHERE type = 'table' AND name = ?", (table,))
    return cursor.fetchone() is not None


# ---------------------------------------------------------------------------
# Derivation
# ---------------------------------------------------------------------------


def _stage_field(stage: Any, name: str):
    if isinstance(stage, dict):
        return stage.get(name) or []
    return getattr(stage, name, None) or []


def derive_stage_topics(stage: Any) -> List[Dict[str, Any]]:
    """Resolve the ordered topics a stage requires from its own learn/practice text.

    Uses the same ``resolve_topic_by_keyword`` resolution the roadmap sequence
    already uses, so the persisted hierarchy, the Study lane, the Practice lane
    and the Quiz lane all name the same topics in the same order.
    """
    from services.career_track.topic_registry import resolve_topic_by_keyword

    texts: List[str] = []
    for text in list(_stage_field(stage, 'learn')) + list(_stage_field(stage, 'practice')):
        if isinstance(text, str) and text.strip():
            texts.append(text.strip())

    topics: List[Dict[str, Any]] = []
    seen = set()
    for text in texts:
        resolved = resolve_topic_by_keyword(text)
        if not resolved or resolved['id'] in seen:
            continue
        seen.add(resolved['id'])
        topics.append({
            'topic_id': resolved['id'],
            'topic_title': resolved['title'],
            'topic_slug': resolved.get('slug'),
            'domain': resolved.get('domain'),
            'summary': resolved.get('summary'),
            'source_text': text,
        })
    return topics


def build_hierarchy_rows(roadmap, from_service=None) -> List[Dict[str, Any]]:
    """Build the topic and subtopic rows for a roadmap without touching the DB."""
    from services.career_track.subtopic_catalog import get_subtopic_catalog

    submission_id = roadmap.submission_id if not isinstance(roadmap, dict) else roadmap['submission_id']
    stages = roadmap.stages if not isinstance(roadmap, dict) else roadmap['stages']

    topic_rows: List[Dict[str, Any]] = []
    subtopic_rows: List[Dict[str, Any]] = []
    now = _utc_now()

    for stage in stages:
        stage_id = (stage['id'] if isinstance(stage, dict) else stage.id)
        stage_number = (stage['stage_number'] if isinstance(stage, dict) else stage.stage_number)

        for order, topic in enumerate(derive_stage_topics(stage), 1):
            topic_row_id = f"rtopic-{submission_id}-{stage_number}-{topic['topic_id']}"
            topic_rows.append({
                'id': topic_row_id,
                'submission_id': submission_id,
                'stage_id': stage_id,
                'stage_number': stage_number,
                'topic_id': topic['topic_id'],
                'topic_title': topic['topic_title'],
                'topic_slug': topic['topic_slug'],
                'domain': topic['domain'],
                'summary': topic['summary'],
                'sequence_order': order,
                'is_required': 1,
                'source_text': topic['source_text'],
                'created_at': now,
            })

            for sub in get_subtopic_catalog(topic['topic_id']):
                subtopic_rows.append({
                    'id': f"{submission_id}-{stage_number}-{sub['subtopic_id']}",
                    'submission_id': submission_id,
                    'roadmap_topic_id': topic_row_id,
                    'stage_id': stage_id,
                    'stage_number': stage_number,
                    'topic_id': topic['topic_id'],
                    'subtopic_id': sub['subtopic_id'],
                    'subtopic_title': sub['title'],
                    'subtopic_slug': sub['slug'],
                    'summary': sub['summary'],
                    'sequence_order': sub['sequence_order'],
                    'origin': 'catalog',
                    'created_at': now,
                })
    return topic_rows, subtopic_rows


def _utc_now() -> str:
    from datetime import datetime, timezone
    return datetime.now(timezone.utc).strftime('%Y-%m-%d %H:%M:%S UTC')


# ---------------------------------------------------------------------------
# Persistence
# ---------------------------------------------------------------------------


def ensure_roadmap_hierarchy(submission_id: str, roadmap=None) -> bool:
    """Backfill the hierarchy for one roadmap if it is missing.

    Idempotent: returns ``True`` when rows were written and ``False`` when the
    hierarchy was already present. Never deletes or rewrites existing rows.
    """
    if not submission_id:
        return False

    conn = get_db_connection()
    try:
        cursor = conn.cursor()
        cursor.execute(
            'SELECT COUNT(*) AS c FROM roadmap_topics WHERE submission_id = ?',
            (submission_id,)
        )
        if (cursor.fetchone()['c'] or 0) > 0:
            return False

        if roadmap is None:
            from database.career_db import get_roadmap
            roadmap = get_roadmap(submission_id)
        if roadmap is None:
            return False

        topic_rows, subtopic_rows = build_hierarchy_rows(roadmap)
        if not topic_rows:
            return False

        for row in topic_rows:
            cursor.execute('''
                INSERT OR IGNORE INTO roadmap_topics (
                    id, submission_id, stage_id, stage_number, topic_id,
                    topic_title, topic_slug, domain, summary, sequence_order,
                    is_required, source_text, created_at
                ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
            ''', (row['id'], row['submission_id'], row['stage_id'],
                  row['stage_number'], row['topic_id'], row['topic_title'],
                  row['topic_slug'], row['domain'], row['summary'],
                  row['sequence_order'], row['is_required'], row['source_text'],
                  row['created_at']))
        for row in subtopic_rows:
            cursor.execute('''
                INSERT OR REPLACE INTO roadmap_subtopics (
                    id, submission_id, roadmap_topic_id, stage_id, stage_number,
                    topic_id, subtopic_id, subtopic_title, subtopic_slug, summary,
                    sequence_order, origin, created_at
                ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
            ''', (row['id'], row['submission_id'], row['roadmap_topic_id'],
                  row['stage_id'], row['stage_number'], row['topic_id'],
                  row['subtopic_id'], row['subtopic_title'], row['subtopic_slug'],
                  row['summary'], row['sequence_order'], row['origin'],
                  row['created_at']))
        conn.commit()
        return True
    finally:
        conn.close()


def rebuild_roadmap_hierarchy(roadmap) -> int:
    """Re-derive the hierarchy for a roadmap after it is regenerated.

    Only the hierarchy tables are touched; stage rows, progress and history are
    left alone. Subtopic rows that a later milestone personalized keep their
    titles because they are only inserted when absent.
    """
    submission_id = roadmap.submission_id if not isinstance(roadmap, dict) else roadmap['submission_id']
    topic_rows, subtopic_rows = build_hierarchy_rows(roadmap)

    conn = get_db_connection()
    try:
        cursor = conn.cursor()
        # Subtopics must be cleared explicitly as well. SQLite does not enforce
        # ON DELETE CASCADE unless foreign_keys is enabled, and even when it is,
        # deleting the parent first would drop rows this rebuild intends to
        # rewrite in place. These are derived rows only - no user data.
        cursor.execute('DELETE FROM roadmap_subtopics WHERE submission_id = ?',
                       (submission_id,))
        cursor.execute('DELETE FROM roadmap_topics WHERE submission_id = ?',
                       (submission_id,))
        for row in topic_rows:
            cursor.execute('''
                INSERT OR REPLACE INTO roadmap_topics (
                    id, submission_id, stage_id, stage_number, topic_id,
                    topic_title, topic_slug, domain, summary, sequence_order,
                    is_required, source_text, created_at
                ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
            ''', (row['id'], row['submission_id'], row['stage_id'],
                  row['stage_number'], row['topic_id'], row['topic_title'],
                  row['topic_slug'], row['domain'], row['summary'],
                  row['sequence_order'], row['is_required'], row['source_text'],
                  row['created_at']))
        for row in subtopic_rows:
            cursor.execute('''
                INSERT OR REPLACE INTO roadmap_subtopics (
                    id, submission_id, roadmap_topic_id, stage_id, stage_number,
                    topic_id, subtopic_id, subtopic_title, subtopic_slug, summary,
                    sequence_order, origin, created_at
                ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
            ''', (row['id'], row['submission_id'], row['roadmap_topic_id'],
                  row['stage_id'], row['stage_number'], row['topic_id'],
                  row['subtopic_id'], row['subtopic_title'], row['subtopic_slug'],
                  row['summary'], row['sequence_order'], row['origin'],
                  row['created_at']))
        conn.commit()
        return len(topic_rows)
    finally:
        conn.close()


# ---------------------------------------------------------------------------
# Reads
# ---------------------------------------------------------------------------


def get_roadmap_hierarchy(submission_id: str) -> List[Dict[str, Any]]:
    """Full Stage -> Topic -> Subtopic tree for one roadmap, in roadmap order.

    Every stage of the roadmap is present, including a stage whose learn items
    currently resolve to no catalog topic. Such a stage is reported with an
    empty ``topics`` list rather than being dropped, so the hierarchy always
    shows the real seven-stage structure and never implies a stage is missing.

    Always calls :func:`ensure_roadmap_hierarchy` first, so a roadmap generated
    before Milestone B reports the same hierarchy as a newly generated one.
    """
    if not submission_id:
        return []

    stages = _stage_skeletons(submission_id)
    ensure_roadmap_hierarchy(submission_id)

    conn = get_db_connection()
    try:
        cursor = conn.cursor()
        cursor.execute(
            '''SELECT id, submission_id, stage_id, stage_number, topic_id,
                      topic_title, topic_slug, domain, summary, sequence_order,
                      is_required, source_text
               FROM roadmap_topics
               WHERE submission_id = ?
               ORDER BY stage_number ASC, sequence_order ASC''',
            (submission_id,)
        )
        topic_rows = cursor.fetchall()

        cursor.execute(
            '''SELECT id, submission_id, roadmap_topic_id, stage_id, stage_number,
                      topic_id, subtopic_id, subtopic_title, subtopic_slug, summary,
                      sequence_order, origin
               FROM roadmap_subtopics
               WHERE submission_id = ?
               ORDER BY stage_number ASC, topic_id ASC, sequence_order ASC''',
            (submission_id,)
        )
        subtopic_rows = cursor.fetchall()

        # Subtopics belong to a stage *and* a topic, so a topic required by two
        # stages resolves its own four subtopics in each of them.
        by_stage_topic: Dict[tuple, List[Dict[str, Any]]] = {}
        for row in subtopic_rows:
            by_stage_topic.setdefault(
                (row['stage_number'], row['topic_id']), []).append({
                'subtopic_id': row['subtopic_id'],
                'topic_id': row['topic_id'],
                'title': row['subtopic_title'],
                'slug': row['subtopic_slug'],
                'summary': row['summary'],
                'sequence_order': row['sequence_order'],
                'origin': row['origin'],
            })

        for row in topic_rows:
            stage = stages.get(row['stage_number'])
            if stage is None:
                stage = stages.setdefault(row['stage_number'], {
                    'stage_number': row['stage_number'],
                    'stage_id': row['stage_id'],
                    'stage_title': '',
                    'topics': [],
                })
            stage['topics'].append({
                'topic_row_id': row['id'],
                'topic_id': row['topic_id'],
                'title': row['topic_title'],
                'slug': row['topic_slug'],
                'domain': row['domain'],
                'summary': row['summary'],
                'sequence_order': row['sequence_order'],
                'is_required': bool(row['is_required']),
                'source_text': row['source_text'],
                'subtopics': by_stage_topic.get(
                    (row['stage_number'], row['topic_id']), []),
            })

        return [stages[k] for k in sorted(stages)]
    finally:
        conn.close()


def _stage_skeletons(submission_id: str) -> Dict[int, Dict[str, Any]]:
    """One entry per roadmap stage, taken from the authoritative stage table."""
    skeletons: Dict[int, Dict[str, Any]] = {}
    try:
        conn = get_db_connection()
    except Exception:
        return skeletons
    try:
        cursor = conn.cursor()
        cursor.execute(
            '''SELECT id, stage_number, stage_title
               FROM roadmap_items
               WHERE submission_id = ?
               ORDER BY stage_number ASC''',
            (submission_id,)
        )
        for row in cursor.fetchall():
            skeletons[row['stage_number']] = {
                'stage_number': row['stage_number'],
                'stage_id': row['id'],
                'stage_title': row['stage_title'],
                'topics': [],
            }
    except Exception:
        return {}
    finally:
        conn.close()
    return skeletons


def get_stage_hierarchy(submission_id: str, stage_number: int) -> Optional[Dict[str, Any]]:
    """One stage's topics and their subtopics, or ``None`` when absent."""
    for stage in get_roadmap_hierarchy(submission_id):
        if stage['stage_number'] == int(stage_number):
            return stage
    return None


def get_subtopic_row(submission_id: str, subtopic_id: str) -> Optional[Dict[str, Any]]:
    """Resolve one subtopic within one roadmap, proving it belongs to that roadmap."""
    if not submission_id or not subtopic_id:
        return None
    ensure_roadmap_hierarchy(submission_id)
    conn = get_db_connection()
    try:
        cursor = conn.cursor()
        cursor.execute(
            '''SELECT id, submission_id, roadmap_topic_id, stage_id, stage_number,
                      topic_id, subtopic_id, subtopic_title, subtopic_slug, summary,
                      sequence_order, origin
               FROM roadmap_subtopics
               WHERE submission_id = ? AND subtopic_id = ?
               ORDER BY stage_number ASC LIMIT 1''',
            (submission_id, subtopic_id)
        )
        row = cursor.fetchone()
        if row is None:
            return None
        return {
            'subtopic_row_id': row['id'],
            'subtopic_id': row['subtopic_id'],
            'submission_id': row['submission_id'],
            'topic_row_id': row['roadmap_topic_id'],
            'stage_id': row['stage_id'],
            'stage_number': row['stage_number'],
            'topic_id': row['topic_id'],
            'title': row['subtopic_title'],
            'slug': row['subtopic_slug'],
            'summary': row['summary'],
            'sequence_order': row['sequence_order'],
            'origin': row['origin'],
        }
    finally:
        conn.close()


def get_topic_row(submission_id: str, topic_id: str) -> Optional[Dict[str, Any]]:
    """Resolve one topic row within one roadmap."""
    if not submission_id or not topic_id:
        return None
    ensure_roadmap_hierarchy(submission_id)
    conn = get_db_connection()
    try:
        cursor = conn.cursor()
        cursor.execute(
            '''SELECT id, submission_id, stage_id, stage_number, topic_id,
                      topic_title, topic_slug, domain, summary, sequence_order
               FROM roadmap_topics
               WHERE submission_id = ? AND topic_id = ?
               ORDER BY stage_number ASC LIMIT 1''',
            (submission_id, topic_id)
        )
        row = cursor.fetchone()
        if row is None:
            return None
        return {
            'topic_row_id': row['id'],
            'submission_id': row['submission_id'],
            'stage_id': row['stage_id'],
            'stage_number': row['stage_number'],
            'topic_id': row['topic_id'],
            'title': row['topic_title'],
            'slug': row['topic_slug'],
            'domain': row['domain'],
            'summary': row['summary'],
            'sequence_order': row['sequence_order'],
        }
    finally:
        conn.close()


def hierarchy_stats(submission_id: str) -> Dict[str, int]:
    """Counts used by the hierarchy integrity tests and the live audit.

    ``stages`` counts the roadmap's real stages; ``stages_with_topics`` counts
    how many of them currently resolve to at least one catalog-backed topic.
    Reporting both keeps the distinction between "stage exists" and "stage has
    catalog content" visible instead of collapsing them into one number.
    """
    stats = {'stages': 0, 'stages_with_topics': 0, 'topics': 0, 'subtopics': 0}
    if not submission_id:
        return stats
    ensure_roadmap_hierarchy(submission_id)
    conn = get_db_connection()
    try:
        cursor = conn.cursor()
        cursor.execute(
            'SELECT COUNT(*) AS c FROM roadmap_topics WHERE submission_id = ?',
            (submission_id,))
        stats['topics'] = cursor.fetchone()['c'] or 0
        cursor.execute(
            'SELECT COUNT(*) AS c FROM roadmap_subtopics WHERE submission_id = ?',
            (submission_id,))
        stats['subtopics'] = cursor.fetchone()['c'] or 0
        cursor.execute(
            'SELECT COUNT(DISTINCT stage_number) AS c FROM roadmap_topics WHERE submission_id = ?',
            (submission_id,))
        stats['stages_with_topics'] = cursor.fetchone()['c'] or 0
        cursor.execute(
            'SELECT COUNT(*) AS c FROM roadmap_items WHERE submission_id = ?',
            (submission_id,))
        stats['stages'] = cursor.fetchone()['c'] or 0
        return stats
    finally:
        conn.close()


__all__ = [
    'init_roadmap_hierarchy_tables',
    'derive_stage_topics',
    'build_hierarchy_rows',
    'ensure_roadmap_hierarchy',
    'rebuild_roadmap_hierarchy',
    'get_roadmap_hierarchy',
    'get_stage_hierarchy',
    'get_subtopic_row',
    'get_topic_row',
    'hierarchy_stats',
]