"""
Milestone B: Stage -> Topic -> exactly 4 Subtopics.

The hierarchy must be real, persistent and tested:

    Roadmap -> Stage -> Topic -> Subtopic x 4

with one stable ``subtopic_id`` that Study, Practice and Quiz all address.

Covered:
  1. Hierarchy shape: 7 stages, topics belong to one stage, 4 subtopics each,
     subtopic sequence 1-4, no orphans.
  2. Identity: stable ids, stable ordering, correct parent links.
  3. Roles: several role families produce a valid hierarchy.
  4. Isolation: one learner can never read another's hierarchy.
  5. Progress: subtopic -> topic -> stage aggregation, no fabricated state.
  6. Navigation: Study, Practice and Quiz links carry the same subtopic id.
  7. Migration: an existing roadmap gains its hierarchy without data loss.
"""
import os
import re
import unittest

from config import Config
from database.db import get_db_connection, init_db
from database.career_db import get_roadmap, save_roadmap
from database.roadmap_hierarchy_db import (
    derive_stage_topics,
    ensure_roadmap_hierarchy,
    get_roadmap_hierarchy,
    get_stage_hierarchy,
    get_subtopic_row,
    get_topic_row,
    hierarchy_stats,
)
from services.career_track.models import SkillProfile, Roadmap, RoadmapItem
from services.career_track.subtopic_catalog import (
    SUBTOPIC_CATALOG,
    SUBTOPICS_PER_TOPIC,
    get_subtopic,
    get_subtopic_catalog,
    parse_subtopic_id,
)
from services.career_track.topic_registry import (
    MASTER_TOPICS_CATALOG,
    get_learning_sequence,
    resolve_stage,
    resolve_subtopic,
    resolve_topic,
)
from services.learning_identity import resolve_learning_identity
from services.learning_progress import (
    COMPLETED,
    NOT_STARTED,
    get_subtopic_progress,
    get_subtopic_progress_for_topic,
    topic_progress_from_subtopics,
)

USER_A = 'mb-user-a'
USER_B = 'mb-user-b'


class MBTestConfig(Config):
    TESTING = True
    DATABASE_PATH = os.path.join(str(Config.BASE_DIR), 'database', 'test_milestone_b.db')
    UPLOAD_FOLDER = os.path.join(str(Config.BASE_DIR), 'uploads', 'test_mb_uploads')


class TestStageTopicSubtopicHierarchy(unittest.TestCase):
    """A generated roadmap really has 7 stages -> topics -> 4 subtopics."""

    @classmethod
    def setUpClass(cls):
        Config.DATABASE_PATH = MBTestConfig.DATABASE_PATH
        Config.UPLOAD_FOLDER = MBTestConfig.UPLOAD_FOLDER
        os.makedirs(os.path.dirname(MBTestConfig.DATABASE_PATH), exist_ok=True)
        for suffix in ('', '-wal', '-shm'):
            path = MBTestConfig.DATABASE_PATH + suffix
            if os.path.exists(path):
                try:
                    os.remove(path)
                except OSError:
                    pass
        from app import create_app
        cls.app = create_app(MBTestConfig)
        with cls.app.app_context():
            init_db()
            cls._create_submission(USER_A, 'Data Scientist')
            from services.career_track.integration import CareerTrackAdapter
            CareerTrackAdapter().initialize_career_track(f'sub-{USER_A}')
            cls.sub_id = f'sub-{USER_A}'
            cls.hierarchy = get_roadmap_hierarchy(cls.sub_id)

    @staticmethod
    def _create_submission(user_id, role):
        sid = f'sub-{user_id}'
        conn = get_db_connection()
        try:
            conn.execute(
                '''INSERT INTO submissions (id, original_filename, stored_filename,
                       file_path, file_size, file_type, target_role, status,
                       created_at, user_id)
                   VALUES (?, 'r.pdf', 'r.pdf', '/tmp/r.pdf', 10, 'pdf', ?,
                           'completed', datetime('now'), ?)''',
                (sid, role, user_id))
            conn.commit()
        finally:
            conn.close()
        return sid

    # ------------------------------------------------------- 1. shape

    def test_roadmap_has_seven_stages(self):
        self.assertEqual(7, len(get_roadmap(self.sub_id).stages))
        self.assertEqual(7, len(self.hierarchy),
                         'The hierarchy must show all seven stages')

    def test_every_topic_belongs_to_exactly_one_stage(self):
        seen = {}
        for stage in self.hierarchy:
            for topic in stage['topics']:
                key = (stage['stage_number'], topic['topic_row_id'])
                self.assertNotIn(key, seen)
                seen[key] = stage['stage_number']
        self.assertTrue(seen, 'At least one topic must exist')

    def test_every_topic_has_exactly_four_subtopics(self):
        for stage in self.hierarchy:
            for topic in stage['topics']:
                self.assertEqual(
                    4, len(topic['subtopics']),
                    f"{topic['topic_id']} must have exactly 4 subtopics")

    def test_subtopic_sequence_is_one_to_four(self):
        for stage in self.hierarchy:
            for topic in stage['topics']:
                orders = [s['sequence_order'] for s in topic['subtopics']]
                self.assertEqual([1, 2, 3, 4], sorted(orders),
                                 f"{topic['topic_id']} subtopics must be ordered 1-4")

    def test_no_orphan_topics(self):
        """Every persisted topic points at a real stage row of this roadmap."""
        conn = get_db_connection()
        try:
            rows = conn.execute(
                '''SELECT t.id, t.stage_id FROM roadmap_topics t
                   LEFT JOIN roadmap_items i
                     ON i.id = t.stage_id AND i.submission_id = t.submission_id
                   WHERE t.submission_id = ? AND i.id IS NULL''',
                (self.sub_id,)).fetchall()
        finally:
            conn.close()
        self.assertEqual([], [r['id'] for r in rows],
                         'Every topic must reference a real stage')

    def test_no_orphan_subtopics(self):
        """Every persisted subtopic points at a real topic row of this roadmap."""
        conn = get_db_connection()
        try:
            rows = conn.execute(
                '''SELECT s.id FROM roadmap_subtopics s
                   LEFT JOIN roadmap_topics t
                     ON t.id = s.roadmap_topic_id AND t.submission_id = s.submission_id
                   WHERE s.submission_id = ? AND t.id IS NULL''',
                (self.sub_id,)).fetchall()
        finally:
            conn.close()
        self.assertEqual([], [r['id'] for r in rows],
                         'Every subtopic must reference a real topic')

    def test_subtopic_count_equals_four_times_topic_count(self):
        stats = hierarchy_stats(self.sub_id)
        self.assertEqual(stats['topics'] * SUBTOPICS_PER_TOPIC, stats['subtopics'])

    def test_subtopic_ids_are_unique_per_stage(self):
        """A topic required by two stages keeps one identity in each of them.

        The id itself is intentionally shared, because it is the same learning
        unit; what must be unique is the row per (stage, topic, order).
        """
        seen = set()
        for stage in self.hierarchy:
            for topic in stage['topics']:
                for sub in topic['subtopics']:
                    key = (stage['stage_number'], topic['topic_id'],
                           sub['sequence_order'])
                    self.assertNotIn(key, seen,
                                     'Subtopic rows must be unique per stage')
                    seen.add(key)
        self.assertTrue(seen)

    # ----------------------------------------------------- 2. identity

    def test_subtopic_id_is_stable_and_derived(self):
        for stage in self.hierarchy:
            for topic in stage['topics']:
                for sub in topic['subtopics']:
                    self.assertEqual(f"{topic['topic_id']}-s{sub['sequence_order']}",
                                     sub['subtopic_id'])
                    parsed = parse_subtopic_id(sub['subtopic_id'])
                    self.assertEqual(topic['topic_id'], parsed['topic_id'])
                    self.assertEqual(sub['sequence_order'], parsed['order'])

    def test_a_topic_in_two_stages_keeps_one_identity(self):
        """The same learning unit is the same id wherever it is required.

        A topic can legitimately be required by more than one stage. Its four
        subtopics must then keep one identity in both, so Study/Practice/Quiz
        progress recorded once follows the learner everywhere.
        """
        from collections import Counter
        by_topic = {}
        for stage in self.hierarchy:
            for topic in stage['topics']:
                by_topic.setdefault(topic['topic_id'], []).append(
                    (stage['stage_number'],
                     [s['subtopic_id'] for s in topic['subtopics']]))

        for topic_id, appearances in by_topic.items():
            id_sets = {tuple(ids) for _, ids in appearances}
            self.assertEqual(
                1, len(id_sets),
                f'{topic_id} must keep one subtopic identity across stages')

        # Prove it with a topic that genuinely appears in two stages.
        repeated = [t for t, a in by_topic.items() if len(a) > 1]
        if repeated:
            topic_id = repeated[0]
            stages_for_topic = [s for s, _ in by_topic[topic_id]]
            self.assertEqual(len(set(stages_for_topic)), len(stages_for_topic))

    def test_resolvers_return_the_same_identity(self):
        stage = next(s for s in self.hierarchy if s['topics'])
        topic = stage['topics'][0]
        sub = topic['subtopics'][0]

        self.assertEqual(stage['stage_number'], resolve_stage(self.sub_id, stage['stage_number'])['stage_number'])
        self.assertEqual(topic['topic_id'], resolve_topic(self.sub_id, topic['topic_id'])['topic_id'])
        resolved_sub = resolve_subtopic(self.sub_id, sub['subtopic_id'])
        self.assertEqual(sub['subtopic_id'], resolved_sub['subtopic_id'])
        self.assertEqual(topic['topic_id'], resolved_sub['topic_id'])
        self.assertEqual(stage['stage_number'], resolved_sub['stage_number'])

    def test_catalog_covers_every_registered_topic(self):
        for topic_id in MASTER_TOPICS_CATALOG:
            self.assertIn(topic_id, SUBTOPIC_CATALOG,
                          f'{topic_id} needs four subtopics')
            self.assertEqual(4, len(get_subtopic_catalog(topic_id)))

    def test_subtopics_are_named_not_placeholders(self):
        """No 'Subtopic 1..4' filler anywhere in the catalog."""
        banned = re.compile(r'^subtopic\s*\d*$', re.IGNORECASE)
        for topic_id, entries in SUBTOPIC_CATALOG.items():
            self.assertEqual(4, len(entries))
            for entry in entries:
                title = entry['title'].strip()
                self.assertFalse(banned.match(title),
                                 f'{topic_id} has a placeholder title: {title!r}')
                self.assertGreaterEqual(len(title), 8,
                                        f'{topic_id} title is too generic: {title!r}')

    def test_subtopic_titles_are_distinct_within_a_topic(self):
        for topic_id in MASTER_TOPICS_CATALOG:
            titles = [e['title'] for e in get_subtopic_catalog(topic_id)]
            self.assertEqual(4, len(set(titles)),
                             f'{topic_id} has duplicate subtopic titles')

    def test_get_subtopic_rejects_a_foreign_subtopic(self):
        """A subtopic from another topic must not resolve against this one."""
        self.assertIsNone(get_subtopic('topic-sql-joins', 'topic-trees-s1'))


class TestHierarchyAcrossRoles(unittest.TestCase):
    """Every supported role family must produce a valid hierarchy."""

    ROLES = ['Data Scientist', 'Frontend Developer', 'Full Stack Developer',
             'Software Engineer', 'DevOps Engineer', 'Cybersecurity Analyst',
             'Machine Learning Engineer', 'Data Engineer']

    def test_each_role_family_produces_a_valid_hierarchy(self):
        from services.career_track.models import SkillProfile
        from services.career_track.roadmap_engine import RoadmapEngine

        checked = 0
        for role in self.ROLES:
            roadmap = RoadmapEngine.generate_roadmap(
                submission_id=f'mb-role-{checked}',
                target_role=role,
                skill_profile=SkillProfile(
                    submission_id=f'mb-role-{checked}',
                    detected_skills=[],
                    total_detected=0,
                    created_at='2026-01-01 00:00:00 UTC'),
                skill_gaps=[])
            self.assertEqual(7, roadmap.total_stages, f'{role} must have 7 stages')
            self.assertEqual(7, len(roadmap.stages), f'{role} must have 7 stages')

            topic_ids = []
            for stage in roadmap.stages:
                for topic in derive_stage_topics(stage):
                    tid = topic['topic_id']
                    topic_ids.append(tid)
                    self.assertEqual(
                        4, len(get_subtopic_catalog(tid)),
                        f'{role} -> {tid} must have 4 subtopics')

            # Every exercised role must contribute at least one real catalog
            # topic; otherwise the centers cannot address the roadmap.
            self.assertTrue(topic_ids,
                            f'{role} resolves to no catalog-backed topic at all')
            checked += 1
        self.assertGreaterEqual(checked, 4,
                                'Several role families must be exercised')


class TestHierarchyUserIsolation(unittest.TestCase):
    """One learner must never read another learner's hierarchy."""

    def setUp(self):
        Config.DATABASE_PATH = MBTestConfig.DATABASE_PATH
        Config.UPLOAD_FOLDER = MBTestConfig.UPLOAD_FOLDER
        os.makedirs(os.path.dirname(MBTestConfig.DATABASE_PATH), exist_ok=True)
        for suffix in ('', '-wal', '-shm'):
            path = MBTestConfig.DATABASE_PATH + suffix
            if os.path.exists(path):
                try:
                    os.remove(path)
                except OSError:
                    pass
        from app import create_app
        self.app = create_app(MBTestConfig)
        with self.app.app_context():
            init_db()
            from services.career_track.integration import CareerTrackAdapter
            for user, role in ((USER_A, 'Data Scientist'), (USER_B, 'Frontend Developer')):
                sid = f'sub-{user}'
                conn = get_db_connection()
                try:
                    conn.execute(
                        '''INSERT INTO submissions (id, original_filename, stored_filename,
                               file_path, file_size, file_type, target_role, status,
                               created_at, user_id)
                           VALUES (?, 'r.pdf', 'r.pdf', '/tmp/r.pdf', 10, 'pdf', ?,
                                   'completed', datetime('now'), ?)''',
                        (sid, role, user))
                    conn.commit()
                finally:
                    conn.close()
                CareerTrackAdapter().initialize_career_track(sid)
        self.client = self.app.test_client()

    def test_two_learners_get_separate_hierarchies(self):
        h_a = get_roadmap_hierarchy(f'sub-{USER_A}')
        h_b = get_roadmap_hierarchy(f'sub-{USER_B}')
        self.assertTrue(h_a)
        self.assertTrue(h_b)
        self.assertNotEqual([s['stage_id'] for s in h_a],
                            [s['stage_id'] for s in h_b],
                            'Stage ids are roadmap-scoped and must differ')

    def test_subtopic_row_is_scoped_to_its_roadmap(self):
        h_a = get_roadmap_hierarchy(f'sub-{USER_A}')
        topic = next(t for s in h_a for t in s['topics'])
        subtopic_id = topic['subtopics'][0]['subtopic_id']

        row_a = get_subtopic_row(f'sub-{USER_A}', subtopic_id)
        self.assertIsNotNone(row_a)

        # User B resolving the same subtopic id must not borrow User A's row.
        row_b = get_subtopic_row(f'sub-{USER_B}', subtopic_id)
        self.assertIsNone(row_b,
                          'A subtopic must not resolve outside its own roadmap')

    def test_every_learner_row_is_owned(self):
        for user in (USER_A, USER_B):
            conn = get_db_connection()
            try:
                rows = conn.execute(
                    'SELECT DISTINCT submission_id FROM roadmap_subtopics').fetchall()
            finally:
                conn.close()
            owners = {r['submission_id'] for r in rows}
            self.assertIn(f'sub-{user}', owners)

    def test_cross_user_subtopic_link_returns_not_found(self):
        h_a = get_roadmap_hierarchy(f'sub-{USER_A}')
        topic = next(t for s in h_a for t in s['topics'])
        subtopic_id = topic['subtopics'][0]['subtopic_id']

        # A forged submission id must resolve no hierarchy at all.
        self.assertEqual([], get_roadmap_hierarchy('sub-does-not-exist'))
        self.assertIsNone(resolve_subtopic('sub-does-not-exist', subtopic_id))


class TestSubtopicProgressAggregation(unittest.TestCase):
    """Subtopic -> Topic -> Stage aggregation, with no fabricated progress."""

    def setUp(self):
        Config.DATABASE_PATH = MBTestConfig.DATABASE_PATH
        Config.UPLOAD_FOLDER = MBTestConfig.UPLOAD_FOLDER
        os.makedirs(os.path.dirname(MBTestConfig.DATABASE_PATH), exist_ok=True)
        for suffix in ('', '-wal', '-shm'):
            path = MBTestConfig.DATABASE_PATH + suffix
            if os.path.exists(path):
                try:
                    os.remove(path)
                except OSError:
                    pass
        from app import create_app
        self.app = create_app(MBTestConfig)
        with self.app.app_context():
            init_db()
        self.user = 'mb-progress-user'
        self.topic = 'topic-sql-joins'
        self.subtopics = [e['subtopic_id']
                          for e in get_subtopic_catalog(self.topic)]

    def _seed_subtopic_evidence(self, subtopic_id):
        from services.learning_progress import save_subtopic_progress
        save_subtopic_progress(
            self.user, subtopic_id, self.topic,
            study_status='completed', study_mastery_percentage=90.0,
            study_read_completed=1, study_check_completed=1,
            practice_attempts=5, practice_best_accuracy=95.0,
            quiz_sessions_completed=1, quiz_best_accuracy=90.0,
            quiz_largest_session=10)

    def test_a_fresh_subtopic_is_not_started(self):
        progress = get_subtopic_progress(self.user, self.subtopics[0])
        self.assertEqual(NOT_STARTED, progress['state'],
                         'No evidence must never mean completed')

    def test_subtopic_completes_only_on_three_channel_evidence(self):
        self._seed_subtopic_evidence(self.subtopics[0])
        progress = get_subtopic_progress(self.user, self.subtopics[0])
        self.assertEqual(COMPLETED, progress['state'])

    def test_study_alone_does_not_complete_a_subtopic(self):
        from services.learning_progress import save_subtopic_progress
        save_subtopic_progress(self.user, self.subtopics[0], self.topic,
                               study_status='completed', study_mastery_percentage=95.0,
                               study_read_completed=1, study_check_completed=1)
        self.assertNotEqual(COMPLETED,
                            get_subtopic_progress(self.user, self.subtopics[0])['state'])

    def test_topic_completes_only_when_all_four_subtopics_complete(self):
        for sub in self.subtopics[:3]:
            self._seed_subtopic_evidence(sub)

        partial = topic_progress_from_subtopics(self.user, self.topic)
        self.assertEqual(3, partial['completed_subtopics'])
        self.assertEqual(4, partial['required_subtopics'])
        self.assertFalse(partial['all_subtopics_complete'],
                         'A topic is not complete with one subtopic outstanding')

        self._seed_subtopic_evidence(self.subtopics[3])
        full = topic_progress_from_subtopics(self.user, self.topic)
        self.assertTrue(full['all_subtopics_complete'])

    def test_subtopic_progress_is_reported_per_subtopic_in_order(self):
        self._seed_subtopic_evidence(self.subtopics[1])
        rows = get_subtopic_progress_for_topic(self.user, self.topic)
        self.assertEqual(4, len(rows))
        states = [r['state'] for r in rows]
        self.assertEqual(COMPLETED, states[1])
        self.assertEqual(NOT_STARTED, states[0])

    def test_subtopic_progress_carries_its_parent_topic_id(self):
        progress = get_subtopic_progress(self.user, self.subtopics[0])
        self.assertEqual(self.topic, progress['topic_id'])


class TestSubtopicNavigationIdentity(unittest.TestCase):
    """Study, Practice and Quiz must address the same subtopic id."""

    def setUp(self):
        Config.DATABASE_PATH = MBTestConfig.DATABASE_PATH
        Config.UPLOAD_FOLDER = MBTestConfig.UPLOAD_FOLDER
        os.makedirs(os.path.dirname(MBTestConfig.DATABASE_PATH), exist_ok=True)
        for suffix in ('', '-wal', '-shm'):
            path = MBTestConfig.DATABASE_PATH + suffix
            if os.path.exists(path):
                try:
                    os.remove(path)
                except OSError:
                    pass
        from app import create_app
        self.app = create_app(MBTestConfig)
        with self.app.app_context():
            init_db()
            sid = f'sub-{USER_A}'
            conn = get_db_connection()
            try:
                conn.execute(
                    '''INSERT INTO submissions (id, original_filename, stored_filename,
                           file_path, file_size, file_type, target_role, status,
                           created_at, user_id)
                       VALUES (?, 'r.pdf', 'r.pdf', '/tmp/r.pdf', 10, 'pdf',
                               'Data Scientist', 'completed', datetime('now'), ?)''',
                    (sid, USER_A))
                conn.commit()
            finally:
                conn.close()
            from services.career_track.integration import CareerTrackAdapter
            CareerTrackAdapter().initialize_career_track(sid)
            self.sub_id = sid
        self.client = self.app.test_client()
        with self.client.session_transaction() as sess:
            sess['user_id'] = USER_A
            sess['last_submission_id'] = self.sub_id

    def test_all_three_centers_resolve_one_subtopic(self):
        subtopic_id = 'topic-sql-joins-s2'
        study = resolve_learning_identity('topic-sql-joins', subtopic_id)
        practice = resolve_learning_identity('sql-joins', subtopic_id)
        quiz = resolve_learning_identity('quiz-sql-joins', subtopic_id)

        for identity in (study, practice, quiz):
            self.assertTrue(identity['resolved'])
            self.assertEqual(subtopic_id, identity['subtopic_id'])
            self.assertEqual('topic-sql-joins', identity['topic_id'])

    def test_all_three_centers_agree_on_the_title_and_order(self):
        subtopic_id = 'topic-git-branching-s3'
        ids = [resolve_learning_identity(t, subtopic_id)
               for t in ('topic-git-branching', 'git-branching', 'quiz-git-branching')]
        titles = {i['subtopic_title'] for i in ids}
        orders = {i['sequence_order'] for i in ids}
        self.assertEqual(1, len(titles), 'Centers must not disagree on the title')
        self.assertEqual({3}, orders, 'Centers must not disagree on the order')

    def test_a_foreign_subtopic_is_rejected_by_every_center(self):
        identity = resolve_learning_identity('topic-sql-joins', 'topic-trees-s1')
        self.assertIsNone(identity['subtopic_id'],
                          'A subtopic from another topic must not bind here')

    def test_subtopic_route_reports_the_same_identity(self):
        subtopic_id = 'topic-python-oop-s1'
        for url in (
            f'/api/study/subtopics/{subtopic_id}?topic_id=topic-python-oop',
            f'/api/practice/subtopics/{subtopic_id}?topic_id=topic-python-oop',
            f'/api/quiz/subtopics/{subtopic_id}?topic_id=topic-python-oop',
        ):
            resp = self.client.get(url)
            self.assertEqual(200, resp.status_code, url)
            payload = resp.get_json()
            self.assertTrue(payload['success'], url)
            self.assertEqual(subtopic_id, payload['subtopic']['subtopic_id'], url)

    def test_subtopic_route_404s_for_a_foreign_subtopic(self):
        resp = self.client.get(
            '/api/study/subtopics/topic-trees-s1?topic_id=topic-python-oop')
        self.assertEqual(404, resp.status_code)

    def test_roadmap_links_carry_the_same_subtopic_id(self):
        resp = self.client.get(f'/roadmap?id={self.sub_id}')
        self.assertEqual(200, resp.status_code)
        html = resp.data.decode('utf-8')

        self.assertIn('roadmap-learning-hierarchy', html)
        self.assertIn('hierarchy-subtopic', html)

        ids = set(re.findall(r'data-subtopic-id="([^"]+)"', html))
        self.assertTrue(ids, 'The roadmap must expose subtopic identities')

        for subtopic_id in ids:
            study = f'/study/topic/'
            practice = f'/practice/topic/'
            quiz = f'/quiz/topic/'
            self.assertIn(f'{study}{"topic-"}', html)
            # All three centers are linked for the same subtopic id.
            for prefix in (study, practice, quiz):
                self.assertRegex(
                    html, re.escape(prefix) + r'[^"\']*' + re.escape(subtopic_id),
                    f'{prefix} link must carry {subtopic_id}')

    def test_learning_sequence_exposes_subtopics_per_topic(self):
        sequence = get_learning_sequence(self.sub_id, user_id=USER_A)
        self.assertTrue(sequence)
        for row in sequence:
            self.assertIn('subtopics', row)
            self.assertEqual(4, row['subtopic_count'])
            for sub in row['subtopics']:
                self.assertEqual(sub['subtopic_id'], sub['study_url'].rsplit('/', 1)[-1])
                self.assertEqual(sub['subtopic_id'], sub['practice_url'].rsplit('/', 1)[-1])
                self.assertEqual(sub['subtopic_id'], sub['quiz_url'].rsplit('/', 1)[-1])

    def test_learning_sequence_preserves_topic_order_from_the_roadmap(self):
        plain = __import__(
            'services.career_track.topic_registry',
            fromlist=['get_roadmap_learning_sequence']
        ).get_roadmap_learning_sequence(self.sub_id, user_id=USER_A)
        enriched = get_learning_sequence(self.sub_id, user_id=USER_A)
        self.assertEqual([r['topic_id'] for r in plain],
                         [r['topic_id'] for r in enriched],
                         'Adding subtopics must not reorder the topic sequence')

    def test_topic_sequence_progress_is_unchanged_by_the_hierarchy(self):
        plain = __import__(
            'services.career_track.topic_registry',
            fromlist=['get_roadmap_learning_sequence']
        ).get_roadmap_learning_sequence(self.sub_id, user_id=USER_A)
        enriched = get_learning_sequence(self.sub_id, user_id=USER_A)
        for before, after in zip(plain, enriched):
            self.assertEqual(before['state'], after['state'])
            self.assertEqual(before['status'], after['status'])
            self.assertEqual(before['mastery_percentage'], after['mastery_percentage'])


class TestMigrationSafety(unittest.TestCase):
    """Migration must add the hierarchy without destroying existing data."""

    def setUp(self):
        Config.DATABASE_PATH = MBTestConfig.DATABASE_PATH
        Config.UPLOAD_FOLDER = MBTestConfig.UPLOAD_FOLDER
        os.makedirs(os.path.dirname(MBTestConfig.DATABASE_PATH), exist_ok=True)
        for suffix in ('', '-wal', '-shm'):
            path = MBTestConfig.DATABASE_PATH + suffix
            if os.path.exists(path):
                try:
                    os.remove(path)
                except OSError:
                    pass
        from app import create_app
        self.app = create_app(MBTestConfig)
        with self.app.app_context():
            init_db()
            self.sub_id = f'sub-{USER_A}'
            conn = get_db_connection()
            try:
                conn.execute(
                    '''INSERT INTO submissions (id, original_filename, stored_filename,
                           file_path, file_size, file_type, target_role, status,
                           created_at, user_id)
                       VALUES (?, 'r.pdf', 'r.pdf', '/tmp/r.pdf', 10, 'pdf',
                               'Data Scientist', 'completed', datetime('now'), ?)''',
                    (self.sub_id, USER_A))
                conn.commit()
            finally:
                conn.close()

            # A roadmap written the way the pre-Milestone-B code wrote it:
            # stages only, and no hierarchy rows at all.
            save_roadmap(self._legacy_roadmap(self.sub_id))

    @staticmethod
    def _legacy_roadmap(submission_id):
        titles = ['Foundations', 'Core Concepts', 'Applied Skills', 'Advanced Topics',
                  'System Design', 'Professional Practice', 'Interview Readiness']
        stages = [
            RoadmapItem(
                id=f'stage-{submission_id}-{n}',
                submission_id=submission_id,
                stage_number=n,
                stage_title=f'Stage {n}: {titles[n - 1]}',
                what='w', why='y',
                learn=['SQL JOINs: Combining Relational Data'] if n == 1 else
                      ['Binary Trees & Traversals'],
                practice=['apply it'],
                build='n/a', resume_action='n/a', completion_condition='evidence')
            for n in range(1, 8)
        ]
        return Roadmap(submission_id=submission_id, target_role='Data Scientist',
                       current_stage=1, total_stages=7, stages=stages)

    def test_existing_stages_survive_migration(self):
        roadmap = get_roadmap(self.sub_id)
        self.assertEqual(7, len(roadmap.stages))
        self.assertEqual([1, 2, 3, 4, 5, 6, 7],
                         [s.stage_number for s in roadmap.stages],
                         'Stage order must remain correct')

    def test_hierarchy_is_backfilled_on_demand(self):
        # simulate a pre-Milestone-B database: drop only the derived rows
        conn = get_db_connection()
        try:
            conn.execute('DELETE FROM roadmap_subtopics WHERE submission_id = ?',
                         (self.sub_id,))
            conn.execute('DELETE FROM roadmap_topics WHERE submission_id = ?',
                         (self.sub_id,))
            conn.commit()
        finally:
            conn.close()

        self.assertTrue(ensure_roadmap_hierarchy(self.sub_id),
                        'An old roadmap must gain its hierarchy')
        stats = hierarchy_stats(self.sub_id)
        self.assertGreater(stats['topics'], 0)
        self.assertEqual(stats['topics'] * 4, stats['subtopics'])

    def test_migration_preserves_stage_order_and_topic_meaning(self):
        hierarchy = get_roadmap_hierarchy(self.sub_id)
        self.assertEqual([1, 2, 3, 4, 5, 6, 7],
                         [s['stage_number'] for s in hierarchy])
        stage_one = hierarchy[0]
        self.assertEqual(['topic-sql-joins'],
                         [t['topic_id'] for t in stage_one['topics']])
        self.assertEqual('SQL Joins: Combining Relational Data',
                         stage_one['topics'][0]['title'])

    def test_backfill_is_idempotent(self):
        first = hierarchy_stats(self.sub_id)
        self.assertFalse(ensure_roadmap_hierarchy(self.sub_id),
                         'A second call must not duplicate rows')
        self.assertEqual(first, hierarchy_stats(self.sub_id))

    def test_migration_does_not_touch_progress_or_stage_status(self):
        conn = get_db_connection()
        try:
            conn.execute(
                '''UPDATE roadmap_items SET status = 'in_progress'
                   WHERE submission_id = ? AND stage_number = 2''',
                (self.sub_id,))
            conn.commit()
            ensure_roadmap_hierarchy(self.sub_id)
            row = conn.execute(
                '''SELECT status FROM roadmap_items
                   WHERE submission_id = ? AND stage_number = 2''',
                (self.sub_id,)).fetchone()
        finally:
            conn.close()
        self.assertEqual('in_progress', row['status'],
                         'Migration must not reset recorded stage progress')

    def test_existing_progress_tables_keep_their_rows(self):
        conn = get_db_connection()
        try:
            conn.execute(
                '''INSERT OR REPLACE INTO study_user_progress
                   (id, user_id, topic_id, status, mastery_percentage, last_studied_at)
                   VALUES ('legacy-study', ?, 'topic-sql-joins', 'completed', 88.0,
                           datetime('now'))''',
                (USER_A,))
            conn.commit()
            ensure_roadmap_hierarchy(self.sub_id)
            row = conn.execute(
                '''SELECT mastery_percentage FROM study_user_progress
                   WHERE id = 'legacy-study' ''').fetchone()
        finally:
            conn.close()
        self.assertEqual(88.0, row['mastery_percentage'],
                         'Migration must not disturb existing topic progress')

    def test_subtopic_evidence_lives_in_its_own_table(self):
        """The existing UNIQUE(user_id, topic_id) tables are left intact."""
        from services.learning_progress import save_subtopic_progress
        save_subtopic_progress(USER_A, 'topic-sql-joins-s1', 'topic-sql-joins',
                               study_status='completed',
                               study_mastery_percentage=90.0)

        conn = get_db_connection()
        try:
            cols = {r['name'] for r in
                    conn.execute('PRAGMA table_info(study_user_progress)').fetchall()}
            self.assertNotIn('subtopic_id', cols,
                             'Existing progress tables must not be rebuilt')
            row = conn.execute(
                '''SELECT study_mastery_percentage FROM learning_subtopic_progress
                   WHERE user_id = ? AND subtopic_id = 'topic-sql-joins-s1' ''',
                (USER_A,)).fetchone()
        finally:
            conn.close()
        self.assertEqual(90.0, row['study_mastery_percentage'])


if __name__ == '__main__':
    unittest.main()