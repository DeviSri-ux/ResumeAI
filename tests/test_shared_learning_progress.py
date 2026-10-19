"""
Milestone A: shared learning progress + real 7-stage completion.

Covers the ten required regression scenarios:
  1. Study progress is visible to Roadmap
  2. Practice progress is visible to Roadmap
  3. Quiz progress is visible to Roadmap
  4. User identity is consistent
  5. Stage completion works
  6. Incomplete stages remain incomplete
  7. Completed stages remain completed
  8. Progress is not lost during roadmap persistence
  9. User A cannot see User B's progress
 10. Current stage is calculated correctly

Progress is keyed by user_id; roadmaps are keyed by submission_id and guarded
by ownership. These tests write real rows into an isolated test database and
read them back through the shared layer only.
"""
import json
import os
import unittest

from config import Config
from database.db import get_db_connection, init_db
from database.career_db import save_roadmap, get_roadmap
from services.career_track.models import Roadmap, RoadmapItem
from services.learning_progress import (
    COMPLETED,
    NOT_STARTED,
    QUIZ_PENDING,
    REVIEW_REQUIRED,
    RETEST_REQUIRED,
    STUDY_IN_PROGRESS,
    STAGE_COMPLETED,
    STAGE_IN_PROGRESS,
    STAGE_NOT_STARTED,
    get_current_stage,
    get_roadmap_progress,
    get_topic_progress,
    required_topics_for_stage,
    sync_roadmap_stage_status,
)


class MilestoneATestConfig(Config):
    TESTING = True
    DATABASE_PATH = os.path.join(str(Config.BASE_DIR), 'database', 'test_milestone_a.db')
    UPLOAD_FOLDER = os.path.join(str(Config.BASE_DIR), 'uploads', 'test_milestone_a_uploads')


USER_A = 'milestone-a-user'
USER_B = 'milestone-b-user'

# Deterministic one-topic-per-stage roadmap. Each stage demands a DIFFERENT
# learning unit, so completing stage 1 can only complete stage 1.
STAGE_LEARN_BY_NUMBER = {
    1: 'SQL JOINs: Combining Relational Data',
    2: 'Binary Trees & Traversals',
    3: 'Git Branching, Merges & Conflict Resolution',
    4: 'RESTful APIs: HTTP Methods & Status Codes',
    5: 'Python OOP: Classes, Objects & Encapsulation',
    6: 'React Components, Props & Hooks',
    7: 'Pandas DataFrames, Indexing & Aggregations',
}
STAGE_TOPIC = 'topic-sql-joins'


class TestSharedLearningProgress(unittest.TestCase):
    def setUp(self):
        Config.DATABASE_PATH = MilestoneATestConfig.DATABASE_PATH
        Config.UPLOAD_FOLDER = MilestoneATestConfig.UPLOAD_FOLDER
        os.makedirs(os.path.dirname(MilestoneATestConfig.DATABASE_PATH), exist_ok=True)
        self._reset_db()
        with self.app.app_context():
            init_db()
            self._create_submission(USER_A)
            self._create_submission(USER_B)
            self._save_roadmap(USER_A)
            self._save_roadmap(USER_B)

    @property
    def app(self):
        from app import create_app
        if not hasattr(self.__class__, '_app'):
            self.__class__._app = create_app(MilestoneATestConfig)
        return self.__class__._app

    # ------------------------------------------------------------------ setup

    @staticmethod
    def _reset_db():
        for suffix in ('', '-wal', '-shm'):
            path = MilestoneATestConfig.DATABASE_PATH + suffix
            if os.path.exists(path):
                try:
                    os.remove(path)
                except OSError:
                    pass

    @staticmethod
    def _create_submission(user_id):
        sid = f'sub-{user_id}'
        conn = get_db_connection()
        try:
            conn.execute(
                '''INSERT OR REPLACE INTO submissions
                   (id, original_filename, stored_filename, file_path, file_size,
                    file_type, target_role, status, created_at, user_id)
                   VALUES (?, 'r.pdf', 'r.pdf', '/tmp/r.pdf', 10, 'pdf',
                           'Data Scientist', 'completed', datetime('now'), ?)''',
                (sid, user_id)
            )
            conn.commit()
        finally:
            conn.close()
        return sid

    @staticmethod
    def _roadmap(submission_id, *, completed_stage: int = 0):
        """A 7-stage roadmap where each stage requires a distinct single topic.

        Only the requested stage number is allowed to be 'completed' so tests can
        assert that completion is evidence-driven, not visit-driven.
        """
        stages = []
        for n in range(1, 8):
            stages.append(RoadmapItem(
                id=f'{submission_id}-stage-{n}',
                submission_id=submission_id,
                stage_number=n,
                stage_title=f'Stage {n}: {STAGE_LEARN_BY_NUMBER[n]}',
                what='Apply the concept',
                why='Needed for the target role',
                learn=[STAGE_LEARN_BY_NUMBER[n]],
                practice=['Write an exercise using the concept'],
                build='n/a',
                resume_action='n/a',
                completion_condition='Study, practice and quiz evidence',
                status='completed' if n == completed_stage else 'not_started',
                completed_at='2026-01-01 00:00:00 UTC' if n == completed_stage else None,
            ))
        return Roadmap(
            submission_id=submission_id,
            target_role='Data Scientist',
            current_stage=1,
            total_stages=7,
            stages=stages,
        )

    def _save_roadmap(self, user_id, *, completed_stage: int = 0):
        sub_id = f'sub-{user_id}'
        save_roadmap(self._roadmap(sub_id, completed_stage=completed_stage))
        return sub_id

    # ----------------------------------------------------------------- seeding

    def _seed_study(self, user_id, topic_id, *, completed):
        conn = get_db_connection()
        try:
            conn.execute(
                '''INSERT OR REPLACE INTO study_user_progress
                   (id, user_id, topic_id, status, current_level, read_completed,
                    practice_completed, check_completed, mastery_percentage,
                    understanding_score, practice_score, check_score, last_studied_at)
                   VALUES (?, ?, ?, ?, 'intermediate', 1, 1, 1, 90.0, 90.0, 90.0, 90.0, datetime('now'))''',
                (f'sp-{user_id}-{topic_id}', user_id, topic_id,
                 'completed' if completed else 'in_progress')
            )
            conn.commit()
        finally:
            conn.close()

    def _seed_practice(self, user_id, topic_id, *, attempted, correct, accuracy):
        conn = get_db_connection()
        try:
            conn.execute(
                '''INSERT OR REPLACE INTO practice_user_topic_progress
                   (id, user_id, topic_id, mastery_percentage,
                    total_exercises_attempted, total_exercises_correct,
                    best_accuracy, recent_accuracy, total_time_seconds, last_practiced_at)
                   VALUES (?, ?, ?, ?, ?, ?, ?, ?, 0, datetime('now'))''',
                (f'pp-{user_id}-{topic_id}', user_id, topic_id, accuracy,
                 attempted, correct, accuracy, accuracy)
            )
            conn.commit()
        finally:
            conn.close()

    def _seed_quiz(self, user_id, topic_id, *, accuracy, total=10):
        conn = get_db_connection()
        try:
            conn.execute(
                '''INSERT OR REPLACE INTO quiz_sessions
                   (id, user_id, topic_id, quiz_type, difficulty, total_questions,
                    current_question_index, score, accuracy, status,
                    started_at, completed_at, time_spent_seconds, xp_earned,
                    question_ids_json, result_summary_json)
                   VALUES (?, ?, ?, 'topic', 'Intermediate', ?, ?, ?, ?, 'completed',
                           datetime('now'), datetime('now'), 60, 10, '[]', '{}')''',
                (f'qs-{user_id}-{topic_id}-{total}', user_id, topic_id,
                 total, total, round(total * accuracy / 100.0), accuracy)
            )
            conn.commit()
        finally:
            conn.close()

    def _complete_topic(self, user_id, topic_id=STAGE_TOPIC):
        """Store satisfying study + practice + quiz evidence for one unit."""
        from services.career_track.topic_registry import resolve_topic_by_keyword
        resolved = resolve_topic_by_keyword(topic_id) or {}
        self._seed_study(user_id, topic_id, completed=True)
        self._seed_practice(user_id, resolved.get('practice_id', topic_id),
                            attempted=5, correct=5, accuracy=95.0)
        self._seed_quiz(user_id, resolved.get('quiz_id', topic_id), accuracy=90.0)

    # ------------------------------------------- 1-3. channel visibility

    def test_study_progress_visible_to_roadmap(self):
        """Study evidence must surface through the shared layer."""
        self._seed_study(USER_A, STAGE_TOPIC, completed=False)
        record = get_topic_progress(USER_A, STAGE_TOPIC)
        self.assertEqual(STUDY_IN_PROGRESS, record['state'])
        self.assertEqual('in_progress', record['study']['status'])

    def test_practice_progress_visible_to_roadmap(self):
        """Practice evidence must surface through the shared layer."""
        self._seed_study(USER_A, STAGE_TOPIC, completed=True)
        self._seed_practice(USER_A, STAGE_TOPIC, attempted=5, correct=2, accuracy=40.0)
        record = get_topic_progress(USER_A, STAGE_TOPIC)
        self.assertEqual(REVIEW_REQUIRED, record['state'],
                         "Weak practice must request review, not completion")
        self.assertEqual(5, record['practice']['total_exercises_attempted'])

    def test_quiz_progress_visible_to_roadmap(self):
        """Quiz evidence must surface through the shared layer."""
        self._seed_study(USER_A, STAGE_TOPIC, completed=True)
        self._seed_practice(USER_A, STAGE_TOPIC, attempted=5, correct=5, accuracy=95.0)
        self._seed_quiz(USER_A, 'quiz-sql-joins', accuracy=50.0)
        record = get_topic_progress(USER_A, STAGE_TOPIC)
        self.assertEqual(RETEST_REQUIRED, record['state'],
                         "A failed quiz must request a retest, not completion")

    def test_quiz_pending_when_quiz_absent(self):
        """Study + practice complete but no quiz yet means quiz is pending."""
        self._seed_study(USER_A, STAGE_TOPIC, completed=True)
        self._seed_practice(USER_A, STAGE_TOPIC, attempted=5, correct=5, accuracy=95.0)
        self.assertEqual(QUIZ_PENDING, get_topic_progress(USER_A, STAGE_TOPIC)['state'])

    # --------------------------------------------------- 4/9. identity+isolation

    def test_user_identity_is_consistent(self):
        """Progress written by a learning center is read back for the same user."""
        self._seed_study(USER_A, STAGE_TOPIC, completed=True)
        self.assertEqual('completed', get_topic_progress(USER_A, STAGE_TOPIC)['study']['status'])
        self.assertEqual(NOT_STARTED, get_topic_progress(USER_B, STAGE_TOPIC)['study']['status'])

    def test_user_a_cannot_see_user_b_progress(self):
        """User A must never observe User B's learning progress."""
        self._complete_topic(USER_B)
        self.assertEqual(COMPLETED, get_topic_progress(USER_B, STAGE_TOPIC)['state'])
        self.assertNotEqual(COMPLETED, get_topic_progress(USER_A, STAGE_TOPIC)['state'])

    def test_user_a_cannot_read_user_b_roadmap(self):
        """A roadmap belonging to another account must not be readable."""
        result = get_roadmap_progress(USER_A, f'sub-{USER_B}')
        self.assertEqual([], result['stages'],
                         "Roadmap of another user must not be exposed")

    def test_progress_roadmap_isolation(self):
        """Completing the topic for B must not complete A's stage."""
        self._complete_topic(USER_B)
        sync_roadmap_stage_status(USER_B, f'sub-{USER_B}')
        self.assertEqual(STAGE_COMPLETED,
                         get_roadmap_progress(USER_B, f'sub-{USER_B}')['stages'][0]['status'])
        self.assertEqual(STAGE_NOT_STARTED,
                         get_roadmap_progress(USER_A, f'sub-{USER_A}')['stages'][0]['status'])

    # ----------------------------------------------------- 5/6/7. stage status

    def test_incomplete_stage_remains_incomplete(self):
        """Partial evidence must not complete a stage."""
        self._seed_study(USER_A, STAGE_TOPIC, completed=True)
        result = get_roadmap_progress(USER_A, f'sub-{USER_A}')
        self.assertEqual(STAGE_IN_PROGRESS, result['stages'][0]['status'])
        self.assertEqual(1, result['current_stage'],
                         "Current stage stays put while stage 1 is incomplete")
        self.assertEqual(0, result['stages'][0]['completed_topics'])

    def test_stage_completes_only_with_full_evidence(self):
        """All three channels satisfied completes the stage."""
        self._complete_topic(USER_A)
        result = get_roadmap_progress(USER_A, f'sub-{USER_A}')
        self.assertEqual(COMPLETED, get_topic_progress(USER_A, STAGE_TOPIC)['state'])
        self.assertEqual(STAGE_COMPLETED, result['stages'][0]['status'])
        self.assertEqual(1, result['completed_topics']
                         if 'completed_topics' in result else result['stages'][0]['completed_topics'])

    def test_completed_stage_persists_and_advances_current_stage(self):
        """Sync writes the computed status and moves the current stage on."""
        self._complete_topic(USER_A)
        synced = sync_roadmap_stage_status(USER_A, f'sub-{USER_A}')
        self.assertEqual(STAGE_COMPLETED, synced['stages'][0]['status'])
        self.assertEqual(2, synced['current_stage'],
                         "Stage 2 becomes current once stage 1 is complete")
        self.assertEqual(2, get_current_stage(USER_A, f'sub-{USER_A}'))

        roadmap = get_roadmap(f'sub-{USER_A}')
        self.assertEqual('completed', roadmap.stages[0].status)
        self.assertEqual(2, roadmap.current_stage)

    def test_current_stage_is_not_hardcoded(self):
        """With no completed stage the current stage is the first not-complete one."""
        self.assertEqual(1, get_current_stage(USER_A, f'sub-{USER_A}'))
        self._complete_topic(USER_A)
        sync_roadmap_stage_status(USER_A, f'sub-{USER_A}')
        self.assertEqual(2, get_current_stage(USER_A, f'sub-{USER_A}'))

    def test_stage_resolves_to_required_topics(self):
        """A stage maps to concrete learning units shared with Study/Quiz."""
        roadmap = get_roadmap(f'sub-{USER_A}')
        self.assertIn(STAGE_TOPIC, required_topics_for_stage(roadmap.stages[0]))

    def test_no_roadmap_returns_empty_progress(self):
        """A learner with no roadmap gets honest empty progress, not fake stages."""
        result = get_roadmap_progress(USER_A, None)
        self.assertEqual([], result['stages'])
        self.assertIsNone(result['current_stage'])

    # --------------------------------------------- 8. progress survives rebuild

    def test_progress_survives_roadmap_regeneration(self):
        """Re-saving a roadmap must not erase recorded stage completion."""
        sub_id = f'sub-{USER_A}'
        self._complete_topic(USER_A)
        sync_roadmap_stage_status(USER_A, sub_id)

        before = get_roadmap(sub_id)
        self.assertEqual('completed', before.stages[0].status)

        # Regenerate: fresh items, all not_started, exactly like a rebuild.
        save_roadmap(self._roadmap(sub_id, completed_stage=0))

        after = get_roadmap(sub_id)
        self.assertEqual('completed', after.stages[0].status,
                         "Stage completion must survive roadmap regeneration")
        self.assertEqual(STAGE_COMPLETED,
                         get_roadmap_progress(USER_A, sub_id)['stages'][0]['status'])

    def test_shared_progress_survives_user_progress_mirror(self):
        """The user_progress mirror keeps completed stages after sync."""
        from database.career_db import get_user_progress
        sub_id = f'sub-{USER_A}'
        self._complete_topic(USER_A)
        sync_roadmap_stage_status(USER_A, sub_id)
        stored = get_user_progress(sub_id)
        self.assertIn(1, stored.completed_stages)
        self.assertEqual(2, stored.current_stage)
        self.assertGreater(stored.overall_completion_rate, 0.0)


if __name__ == '__main__':
    unittest.main()
