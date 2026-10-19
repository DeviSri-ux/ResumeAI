"""
Milestone A.1: shared progress integration.

Roadmap, Study, Practice, Quiz and the topic registry must all read the canonical
shared learning-progress layer, so the page and the services can never disagree.

Covered scenarios:
  1. Roadmap displays a completed stage
  2. Roadmap displays the current stage
  3. Roadmap displays upcoming stages
  4. Roadmap current stage is not hardcoded
  5. Topic registry uses shared progress
  6. Topic registry no longer uses the LIMIT 5 progress path
  7. Roadmap and Study/Practice/Quiz resolve the same state
  8. User A and User B remain isolated
"""
import os
import re
import unittest

from config import Config
from database.db import get_db_connection, init_db
from database.career_db import save_roadmap
from services.career_track.models import Roadmap, RoadmapItem
from services.career_track.topic_registry import get_roadmap_learning_sequence
from services.learning_progress import (
    COMPLETED,
    get_current_stage,
    get_roadmap_progress,
    get_topic_progress,
)

USER_A = 'a11y-user-a'
USER_B = 'a11y-user-b'
STAGE_TOPIC = 'topic-sql-joins'

STAGE_LEARN = [
    'SQL JOINs: Combining Relational Data',
    'Binary Trees & Traversals',
    'Git Branching, Merges & Conflict Resolution',
    'RESTful APIs: HTTP Methods & Status Codes',
    'Python OOP: Classes, Objects & Encapsulation',
    'React Components, Props & Hooks',
    'Pandas DataFrames, Indexing & Aggregations',
]


class A1TestConfig(Config):
    TESTING = True
    DATABASE_PATH = os.path.join(str(Config.BASE_DIR), 'database', 'test_milestone_a1.db')
    UPLOAD_FOLDER = os.path.join(str(Config.BASE_DIR), 'uploads', 'test_a1_uploads')


def _db_path():
    return A1TestConfig.DATABASE_PATH


class TestSharedProgressIntegration(unittest.TestCase):
    def setUp(self):
        Config.DATABASE_PATH = A1TestConfig.DATABASE_PATH
        Config.UPLOAD_FOLDER = A1TestConfig.UPLOAD_FOLDER
        os.makedirs(os.path.dirname(_db_path()), exist_ok=True)
        for suffix in ('', '-wal', '-shm'):
            if os.path.exists(_db_path() + suffix):
                try:
                    os.remove(_db_path() + suffix)
                except OSError:
                    pass
        self._app = self._create_app()
        with self._app.app_context():
            init_db()
            self._create_submission(USER_A)
            self._create_submission(USER_B)
            self._save_roadmap(USER_A)
            self._save_roadmap(USER_B)
        self.client = self._app.test_client()

    @staticmethod
    def _create_app():
        from app import create_app
        return create_app(A1TestConfig)

    @staticmethod
    def _create_submission(user_id):
        sid = f'sub-{user_id}'
        conn = get_db_connection()
        try:
            conn.execute(
                '''INSERT INTO submissions (id, original_filename, stored_filename,
                       file_path, file_size, file_type, target_role, status,
                       created_at, user_id)
                   VALUES (?, 'r.pdf', 'r.pdf', '/tmp/r.pdf', 10, 'pdf',
                           'Data Scientist', 'completed', datetime('now'), ?)''',
                (sid, user_id))
            conn.commit()
        finally:
            conn.close()
        return sid

    @staticmethod
    def _save_roadmap(user_id):
        sub_id = f'sub-{user_id}'
        stages = [
            RoadmapItem(
                id=f'{sub_id}-{n}', submission_id=sub_id, stage_number=n,
                stage_title=f'Stage {n}: {STAGE_LEARN[n - 1]}', what='w', why='y',
                learn=[STAGE_LEARN[n - 1]], practice=['apply it'], build='n/a',
                resume_action='n/a', completion_condition='evidence',
                status='not_started', completed_at=None)
            for n in range(1, 8)
        ]
        save_roadmap(Roadmap(submission_id=sub_id, target_role='Data Scientist',
                             current_stage=1, total_stages=7, stages=stages))

    def _stage_one_topics(self, user_id):
        """The topics the engine actually made stage 1 depend on.

        Loading /roadmap runs CareerTrackAdapter().initialize_career_track(),
        which regenerates the roadmap from the target role. Tests therefore
        discover the live stage-1 requirement instead of assuming a fixture.
        """
        self._roadmap_html(user_id)
        progress = get_roadmap_progress(user_id, f'sub-{user_id}')
        stage_one = next(s for s in progress['stages'] if s['stage'] == 1)
        self.assertTrue(stage_one['required_topics'],
                        'Stage 1 must resolve to at least one learning unit')
        return list(stage_one['required_topics'])

    def _complete_stage_one_evidence(self, user_id):
        """Store satisfying Study + Practice + Quiz evidence for EVERY unit
        that stage 1 requires (the shared layer demands all of them)."""
        from services.career_track.topic_registry import resolve_topic_by_keyword
        topics = self._stage_one_topics(user_id)
        conn = get_db_connection()
        try:
            for topic_id in topics:
                resolved = resolve_topic_by_keyword(topic_id) or {}
                conn.execute(
                    '''INSERT OR REPLACE INTO study_user_progress
                       (id, user_id, topic_id, status, current_level,
                        read_completed, practice_completed, check_completed,
                        mastery_percentage, understanding_score, practice_score,
                        check_score, last_studied_at)
                       VALUES (?, ?, ?, 'completed', 'intermediate', 1, 1, 1,
                               90.0, 90.0, 90.0, 90.0, datetime('now'))''',
                    (f'sp-{user_id}-{topic_id}', user_id, topic_id))
                conn.execute(
                    '''INSERT OR REPLACE INTO practice_user_topic_progress
                       (id, user_id, topic_id, mastery_percentage,
                        total_exercises_attempted, total_exercises_correct,
                        best_accuracy, recent_accuracy, total_time_seconds,
                        last_practiced_at)
                       VALUES (?, ?, ?, 95.0, 5, 5, 95.0, 95.0, 0, datetime('now'))''',
                    (f'pp-{user_id}-{topic_id}', user_id,
                     resolved.get('practice_id', topic_id)))
                conn.execute(
                    '''INSERT OR REPLACE INTO quiz_sessions
                       (id, user_id, topic_id, quiz_type, difficulty,
                        total_questions, current_question_index, score, accuracy,
                        status, started_at, completed_at, time_spent_seconds,
                        xp_earned, question_ids_json, result_summary_json)
                       VALUES (?, ?, ?, 'topic', 'Intermediate', 10, 10, 9, 90.0,
                               'completed', datetime('now'), datetime('now'),
                               60, 10, '[]', '{}')''',
                    (f'qs-{user_id}-{topic_id}', user_id,
                     resolved.get('quiz_id', topic_id)))
            conn.commit()
        finally:
            conn.close()
        return topics

    def _roadmap_html(self, user_id):
        with self.client.session_transaction() as sess:
            sess['user_id'] = user_id
            sess['last_submission_id'] = f'sub-{user_id}'
        resp = self.client.get(f'/roadmap?id=sub-{user_id}')
        self.assertEqual(200, resp.status_code)
        return resp.data.decode('utf-8')

    # ------------------------------------------------- 1-3. roadmap rendering

    def test_roadmap_displays_completed_stage(self):
        """A genuinely completed stage renders as Completed."""
        self._complete_stage_one_evidence(USER_A)
        html = self._roadmap_html(USER_A)
        self.assertIn('stage-journey-overview', html)
        self.assertIn('\u2713', html)
        # Stage 1's own list item must carry the Completed label.
        self.assertRegex(html, r'Stage 1</span>\s*<span[^>]*>Completed</span>')

    def test_roadmap_displays_current_stage(self):
        """After stage 1 completes, stage 2 is rendered as current."""
        self._complete_stage_one_evidence(USER_A)
        html = self._roadmap_html(USER_A)
        self.assertIn('Stage 2 of 7', html,
                      'Header must report the evidence-based current stage')
        self.assertIn('\u25cf', html)
        self.assertRegex(html, r'Stage 2</span>\s*<span[^>]*>Current</span>')

    def test_roadmap_displays_upcoming_stages(self):
        """Remaining stages are shown as upcoming, never hidden."""
        self._complete_stage_one_evidence(USER_A)
        html = self._roadmap_html(USER_A)
        for n in (3, 4, 5, 6, 7):
            self.assertRegex(html, rf'Stage {n}</span>\s*<span[^>]*>Upcoming</span>')

    def test_roadmap_shows_all_seven_stages(self):
        """Every stage is listed, in order, with a symbol and a word."""
        # A completed stage is required before a checkmark can honestly appear.
        self._complete_stage_one_evidence(USER_A)
        html = self._roadmap_html(USER_A)
        order = [int(n) for n in re.findall(r'>Stage (\d+)</span>', html)]
        self.assertEqual(list(range(1, 8)), order,
                         'All seven stages must render in roadmap order')
        for symbol in ('\u2713', '\u25cf', '\u25cb'):
            self.assertIn(symbol, html, 'Status needs a symbol, not colour alone')

    # ------------------------------------------------- 4. not hardcoded

    def test_roadmap_current_stage_is_not_hardcoded(self):
        """Current stage comes from evidence, not a constant Stage 1."""
        before = self._roadmap_html(USER_A)
        self.assertIn('Stage 1 of 7', before)

        self._complete_stage_one_evidence(USER_A)
        after = self._roadmap_html(USER_A)
        self.assertNotIn('Stage 1 of 7', after)
        self.assertIn('Stage 2 of 7', after)

    # --------------------------------- 5-6. topic registry uses shared layer

    def test_topic_registry_uses_shared_progress(self):
        """The registry sequence reports the same state as the shared layer."""
        topics = self._complete_stage_one_evidence(USER_A)
        seq = get_roadmap_learning_sequence(f'sub-{USER_A}', user_id=USER_A)
        for topic_id in topics:
            row = next((s for s in seq if s['topic_id'] == topic_id), None)
            self.assertIsNotNone(row, f'Sequence must include {topic_id}')
            self.assertEqual(COMPLETED, row['state'])
            self.assertEqual('completed', row['status'])
            self.assertEqual(get_topic_progress(USER_A, topic_id)['state'], row['state'])

    def test_topic_registry_keeps_channel_measures_separate(self):
        """No synthetic combined score is invented by the registry."""
        topics = self._complete_stage_one_evidence(USER_A)
        seq = get_roadmap_learning_sequence(f'sub-{USER_A}', user_id=USER_A)
        row = next(s for s in seq if s['topic_id'] == topics[0])
        self.assertIn('study_mastery_percentage', row)
        self.assertIn('practice_accuracy', row)
        self.assertIn('quiz_accuracy', row)
        self.assertNotIn('overall_score', row)
        self.assertNotIn('combined_mastery', row)
        # Study mastery must be the study channel's own number, not a blend.
        self.assertEqual(
            get_topic_progress(USER_A, topics[0])['study']['mastery_percentage'],
            row['study_mastery_percentage'])

    @staticmethod
    def _strip_comments(src):
        """Return executable code only, so assertions ignore explanatory notes."""
        out, in_doc = [], False
        for line in src.split('\n'):
            stripped = line.strip()
            if stripped.startswith(('"""', "'''")):
                in_doc = not in_doc
                continue
            if in_doc or stripped.startswith('#'):
                continue
            out.append(line)
        return '\n'.join(out)

    def test_topic_registry_has_no_limit5_progress_path(self):
        """The old LIMIT 5 recent_topics path must not be used for progress."""
        path = os.path.join(str(Config.BASE_DIR), 'services', 'career_track',
                            'topic_registry.py')
        with open(path, encoding='utf-8') as fh:
            src = fh.read()
        body = self._strip_comments(
            src[src.find('def get_roadmap_learning_sequence'):])

        # The old path assigned from get_user_learning_summary(...)[recent_topics].
        self.assertNotIn('get_user_learning_summary', body,
                         'Sequence must not read the LIMIT 5 summary path')
        self.assertNotRegex(body, r'recent_topics\s*=',
                            'Sequence must not rebuild a recent_topics map')
        self.assertIn('get_topic_progress', body,
                      'Sequence must delegate to the shared progress layer')

    def test_limit5_query_is_not_used_for_sequence_progress(self):
        """The capped summary helper is no longer a topic_registry dependency."""
        path = os.path.join(str(Config.BASE_DIR), 'services', 'career_track',
                            'topic_registry.py')
        with open(path, encoding='utf-8') as fh:
            src = fh.read()
        self.assertNotIn('get_user_learning_summary', self._strip_comments(src),
                         'topic_registry must not depend on the capped summary')

    def test_sequence_covers_more_than_five_topics(self):
        """Progress must not be truncated to five units."""
        seq = get_roadmap_learning_sequence(None, user_id='a11y-user-a')
        self.assertGreater(len(seq), 5,
                           'Sequence must represent the full roadmap, not 5 rows')

    # --------------------------------- 7. cross-surface state agreement

    def test_roadmap_and_centers_resolve_same_state(self):
        """Roadmap and the learning centers agree on the same learning unit."""
        topics = self._complete_stage_one_evidence(USER_A)
        for topic_id in topics:
            shared_state = get_topic_progress(USER_A, topic_id)['state']
            seq = get_roadmap_learning_sequence(f'sub-{USER_A}', user_id=USER_A)
            registry_state = next(
                s for s in seq if s['topic_id'] == topic_id)['state']
            self.assertEqual(COMPLETED, shared_state)
            self.assertEqual(shared_state, registry_state)

        roadmap_state = get_roadmap_progress(USER_A, f'sub-{USER_A}')
        stage_one = next(s for s in roadmap_state['stages'] if s['stage'] == 1)
        self.assertEqual('completed', stage_one['status'])

    def test_centers_resolve_same_unit(self):
        """Study, Practice and Quiz URLs for a unit come from one identity."""
        topics = self._complete_stage_one_evidence(USER_A)
        seq = get_roadmap_learning_sequence(f'sub-{USER_A}', user_id=USER_A)
        for topic_id in topics:
            row = next(s for s in seq if s['topic_id'] == topic_id)
            self.assertTrue(row['study_url'].startswith('/study/topic/'))
            self.assertTrue(row['practice_url'].startswith('/practice/topic/'))
            self.assertTrue(row['quiz_url'].startswith('/quiz/topic/'))
            suffix = topic_id.replace('topic-', '')
            self.assertIn(suffix, row['practice_url'])
            self.assertIn(suffix, row['quiz_url'])

    # --------------------------------------------------------- 8. isolation

    def test_user_a_and_user_b_remain_isolated(self):
        """One learner's completion never appears for another learner."""
        self._complete_stage_one_evidence(USER_A)

        seq_b = get_roadmap_learning_sequence(f'sub-{USER_B}', user_id=USER_B)
        row_b = next((s for s in seq_b if s['topic_id'] == STAGE_TOPIC), None)
        if row_b is not None:
            self.assertNotEqual(COMPLETED, row_b['state'])

        prog_b = get_roadmap_progress(USER_B, f'sub-{USER_B}')
        self.assertEqual('not_started', prog_b['stages'][0]['status'])
        self.assertEqual(1, get_current_stage(USER_B, f'sub-{USER_B}'))

    def test_roadmap_page_isolated_between_users(self):
        """User B's roadmap page must not show User A's completion."""
        self._complete_stage_one_evidence(USER_A)
        html_a = self._roadmap_html(USER_A)
        self.assertIn('Stage 2 of 7', html_a)

        html_b = self._roadmap_html(USER_B)
        self.assertIn('Stage 1 of 7', html_b)
        self.assertNotIn('Stage 2 of 7', html_b)

    def test_cross_user_roadmap_id_is_refused(self):
        """Requesting another account's roadmap id yields no shared progress."""
        with self.client.session_transaction() as sess:
            sess['user_id'] = USER_A
            sess['last_submission_id'] = f'sub-{USER_A}'
        resp = self.client.get('/roadmap?id=sub-11111111-2222-3333-4444-555555555555')
        self.assertEqual(200, resp.status_code)
        self.assertNotIn('Completed', resp.data.decode('utf-8'))


if __name__ == '__main__':
    unittest.main()