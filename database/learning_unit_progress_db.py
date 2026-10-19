"""
Schema for roadmap learning-unit progress.

The personalized Career Roadmap is the single source of truth for required
learning. Its per-stage ``learn_items`` list is the curriculum; this module owns
the table that records what the learner actually did with each one.

Identity is the roadmap's own concept::

    unit_id = "<roadmap_items.id>::concept-<NN>"
    roadmap_id = submission_id

Study, Practice and Quiz all key on that ``unit_id``, so evidence recorded in any
one centre is visible in the other two.

This table previously lived inside ``roadmap_hierarchy_db`` alongside the derived
Stage -> Topic -> Subtopic tree. That tree duplicated the roadmap and silently
dropped most required concepts, so it has been removed; only this authoritative
progress store is kept.
"""


def init_learning_unit_progress_table(cursor) -> None:
    """Create the roadmap learning-unit progress table and its indexes."""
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
        'CREATE INDEX IF NOT EXISTS idx_unit_progress_user '
        'ON learning_unit_progress(user_id)'
    )
    cursor.execute(
        'CREATE INDEX IF NOT EXISTS idx_unit_progress_roadmap '
        'ON learning_unit_progress(user_id, roadmap_id)'
    )

    _migrate_learning_unit_progress(cursor)


def _migrate_learning_unit_progress(cursor) -> None:
    """Additively bring an older table up to date.

    ``CREATE TABLE IF NOT EXISTS`` leaves an existing table untouched, so a
    database created by an earlier build would otherwise be missing columns.
    Adding a column is non-destructive: existing rows keep their data.
    """
    if not _table_exists(cursor, 'learning_unit_progress'):
        return

    cursor.execute('PRAGMA table_info(learning_unit_progress)')
    columns = {row['name'] for row in cursor.fetchall()}

    # "Highest quiz level reached" needs a difficulty rank; comparing level names
    # as text would rank "Advanced" below "Easy".
    if 'quiz_best_level_rank' not in columns:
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