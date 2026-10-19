"""
Regression tests for the master engineering pass:

- Spec 45/46/47: learning pages must not ship unreadable text. A contrast audit
  composites translucent tints over the real card surface and fails on any
  text/background pair below WCAG AA (4.5:1).
- Spec 13: Study, Practice and Quiz must agree on progress. The roadmap
  learning sequence is rendered by all three centers, so it must read progress
  under the same user id those centers write with - not under the submission id.

These tests are read-only with respect to application behaviour.
"""
import os
import re
import sys
import unittest

from config import Config
from database.db import init_db, get_db_connection

SCRATCH = os.path.join(str(Config.BASE_DIR), 'scratch')
if SCRATCH not in sys.path:
    sys.path.insert(0, SCRATCH)

from services.career_track.topic_registry import get_roadmap_learning_sequence  # noqa: E402


class TestLearningPageContrast(unittest.TestCase):
    """Spec 45-47: white cards with clearly visible text."""

    @classmethod
    def setUpClass(cls):
        import learning_contrast_audit as audit
        cls.audit = audit

    def test_no_inline_style_contrast_failures(self):
        """No learning template may pair a colour with its own background below AA."""
        failures = self.audit.inline_findings()
        self.assertEqual(
            [], failures,
            "Inline style contrast failures (file, line, bg, text, ratio): "
            + repr(failures))

    def test_no_css_rule_contrast_failures(self):
        """No study/practice/quiz CSS rule may pair a colour with its background below AA."""
        failures = self.audit.css_findings()
        self.assertEqual(
            [], failures,
            "CSS contrast failures (file, line, bg, text, ratio, selector): "
            + repr(failures))

    def test_learning_cards_use_white_surfaces(self):
        """Learning cards keep the approved white surface (no light-on-light cards)."""
        roots = ['templates/study', 'templates/practice', 'templates/quiz']
        offenders = []
        for root in roots:
            base = os.path.join(str(Config.BASE_DIR), root)
            for name in os.listdir(base):
                if not name.endswith('.html'):
                    continue
                path = os.path.join(base, name)
                with open(path, encoding='utf-8') as fh:
                    src = fh.read()
                # A near-white text colour declared directly on a near-white card.
                for match in re.finditer(r'style="([^"]*)"', src):
                    decl = dict(
                        (k.strip().lower(), v.strip())
                        for k, _, v in (p.partition(':') for p in match.group(1).split(';') if ':' in p)
                    )
                    colour = decl.get('color', '').lower()
                    bg = (decl.get('background') or decl.get('background-color', '')).lower()
                    if colour in ('#fff', '#ffffff', 'white') and bg in ('#fff', '#ffffff', 'white'):
                        offenders.append(f'{root}/{name}')
        self.assertEqual([], offenders, "White text on a white card: " + repr(offenders))


class TestRoadmapProgressUserKey(unittest.TestCase):
    """Spec 13: the three centers must read progress under one shared identity."""

    def setUp(self):
        with self.app_context():
            init_db()

    @staticmethod
    def app_context():
        from app import create_app
        app = create_app()
        return app.app_context()

    def _seed_progress(self, user_id, topic_id, status, mastery):
        conn = get_db_connection()
        try:
            conn.execute(
                '''INSERT OR REPLACE INTO study_user_progress
                   (user_id, topic_id, status, mastery_percentage, last_studied_at)
                   VALUES (?, ?, ?, ?, datetime('now'))''',
                (user_id, topic_id, status, mastery))
            conn.commit()
        finally:
            conn.close()

    def _seed_completion_evidence(self, user_id, topic_id, mastery):
        """Store Study + Practice + Quiz evidence.

        The shared layer only reports a unit as completed when all three
        channels are satisfied, so a completion assertion needs all three.
        """
        from services.career_track.topic_registry import resolve_topic_by_keyword
        resolved = resolve_topic_by_keyword(topic_id) or {}
        conn = get_db_connection()
        try:
            conn.execute(
                '''INSERT OR REPLACE INTO study_user_progress
                   (id, user_id, topic_id, status, read_completed,
                    practice_completed, check_completed, mastery_percentage,
                    understanding_score, practice_score, check_score,
                    last_studied_at)
                   VALUES (?, ?, ?, 'completed', 1, 1, 1, ?, ?, ?, ?,
                           datetime('now'))''',
                (f'lp-sp-{user_id}-{topic_id}', user_id, topic_id,
                 mastery, mastery, mastery, mastery))
            conn.execute(
                '''INSERT OR REPLACE INTO practice_user_topic_progress
                   (id, user_id, topic_id, mastery_percentage,
                    total_exercises_attempted, total_exercises_correct,
                    best_accuracy, recent_accuracy, last_practiced_at)
                   VALUES (?, ?, ?, ?, 5, 5, ?, ?, datetime('now'))''',
                (f'lp-pp-{user_id}-{topic_id}', user_id,
                 resolved.get('practice_id', topic_id), mastery, mastery, mastery))
            conn.execute(
                '''INSERT OR REPLACE INTO quiz_sessions
                   (id, user_id, topic_id, quiz_type, difficulty,
                    total_questions, current_question_index, score, accuracy,
                    status, started_at, completed_at, time_spent_seconds,
                    xp_earned, question_ids_json, result_summary_json)
                   VALUES (?, ?, ?, 'topic', 'Intermediate', 10, 10, 9, ?,
                           'completed', datetime('now'), datetime('now'),
                           60, 10, '[]', '{}')''',
                (f'lp-qs-{user_id}-{topic_id}', user_id,
                 resolved.get('quiz_id', topic_id), mastery))
            conn.commit()
        finally:
            conn.close()

    def test_sequence_reads_progress_for_the_supplied_user_id(self):
        """Progress written by the learning centers must surface on the roadmap sequence."""
        user = 'contrast-progress-user-A'
        topic = 'topic-python-oop'
        self._seed_completion_evidence(user, topic, 92.0)

        seq = get_roadmap_learning_sequence(submission_id=None, user_id=user)
        row = next((s for s in seq if s['topic_id'] == topic), None)
        self.assertIsNotNone(row, "Sequence must include the studied topic")
        self.assertEqual('completed', row['status'])
        self.assertAlmostEqual(92.0, row['mastery_percentage'], places=1)

    def test_progress_does_not_leak_across_users(self):
        """One learner's progress must never appear on another learner's roadmap."""
        learner_a, learner_b = 'contrast-user-A', 'contrast-user-B'
        self._seed_progress(learner_a, 'topic-python-oop', 'completed', 95.0)

        seq_b = get_roadmap_learning_sequence(submission_id=None, user_id=learner_b)
        row_b = next((s for s in seq_b if s['topic_id'] == 'topic-python-oop'), None)
        self.assertIsNotNone(row_b)
        self.assertNotEqual('completed', row_b['status'],
                            "Learner B must not inherit learner A's progress")
        self.assertEqual(0.0, row_b['mastery_percentage'])

    def test_every_center_passes_user_id_to_the_shared_sequence(self):
        """Study, Practice and Quiz must all key the shared sequence by user id."""
        routes_dir = os.path.join(str(Config.BASE_DIR), 'routes')
        centers = {'study_routes.py', 'practice_routes.py', 'quiz_routes.py'}
        checked = 0
        for name in centers:
            path = os.path.join(routes_dir, name)
            with open(path, encoding='utf-8') as fh:
                src = fh.read()
            calls = re.findall(r'get_roadmap_learning_sequence\(([^)]*)\)', src)
            self.assertTrue(calls, f'{name} must call get_roadmap_learning_sequence')
            for call in calls:
                self.assertIn('user_id=user_id', call,
                              f'{name} must pass user_id=user_id -> got {call!r}')
                checked += 1
        self.assertEqual(3, checked, "All three centers must supply the shared user id")


if __name__ == '__main__':
    unittest.main()
