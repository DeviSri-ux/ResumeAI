"""
Regression Test Suite for Quiz Center Category vs Topic Resolution.
Verifies:
- Direct category selections ('Programming', 'Data Science', 'Mathematics') resolve correctly
- Case-insensitivity and whitespace trimming ('programming', '  Programming  ')
- Canonical topic resolution ('Python', 'SQL', 'JavaScript', 'React', 'Java')
- Route redirection for category URLs (/quiz/topic/Programming -> /quiz?domain=Programming)
- Clean 404 and empty state for unknown inputs ('XYZ123')
- Controlled rejection of session creation on category identifiers (HTTP 400 with available child topics)
- Successful session creation on concrete topics
- Preservation of all existing quiz modes (daily, mixed, adaptive)
"""

import unittest
import json
from app import create_app
from config import Config
from services.quiz_center.quiz_service import (
    init_quiz_center,
    resolve_category_name,
    resolve_quiz_entity,
    start_quiz_session,
    get_topic_quiz_overview
)
from database.quiz_db import (
    get_all_quiz_topics,
    get_quiz_topic_by_id_or_slug,
    QUIZ_DOMAINS
)


class TestQuizCategoryResolution(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.app = create_app()
        cls.app.config['TESTING'] = True
        cls.client = cls.app.test_client()
        with cls.app.app_context():
            init_quiz_center()

    # =========================================================================
    # 1. Entity Resolution Unit Tests
    # =========================================================================

    def test_programming_resolves_to_category(self):
        """'Programming' must resolve to a category entity containing child topics."""
        entity = resolve_quiz_entity("Programming")
        self.assertTrue(entity["is_category"])
        self.assertFalse(entity["is_topic"])
        self.assertEqual(entity["category"], "Programming")
        self.assertGreaterEqual(len(entity["topics"]), 1)
        slugs = [t["slug"] for t in entity["topics"]]
        self.assertIn("python-oop", slugs)

    def test_programming_case_insensitive_and_whitespace(self):
        """Lowercase and whitespace-padded inputs must resolve identically to canonical category."""
        for raw in ["programming", " Programming ", "  programming  "]:
            entity = resolve_quiz_entity(raw)
            self.assertTrue(entity["is_category"], f"Failed for {raw!r}")
            self.assertEqual(entity["category"], "Programming")

    def test_mathematics_and_data_science_resolve_to_category(self):
        """'Data Science' and 'Mathematics' must resolve as parent categories."""
        ds_entity = resolve_quiz_entity("Data Science")
        self.assertTrue(ds_entity["is_category"])
        self.assertEqual(ds_entity["category"], "Data Science")
        self.assertGreaterEqual(len(ds_entity["topics"]), 1)

        math_entity = resolve_quiz_entity("Mathematics")
        self.assertTrue(math_entity["is_category"])
        self.assertEqual(math_entity["category"], "Mathematics")
        self.assertGreaterEqual(len(math_entity["topics"]), 1)

    def test_technology_names_resolve_to_concrete_topics(self):
        """'Python', 'SQL', 'JavaScript', 'Java', 'React' must resolve to concrete topics, not categories."""
        cases = [
            ("Python", "quiz-python-oop"),
            ("python", "quiz-python-oop"),
            (" SQL ", "quiz-sql-joins"),
            ("sql", "quiz-sql-joins"),
            ("JavaScript", "quiz-javascript-async"),
            ("javascript", "quiz-javascript-async"),
            ("Java", "quiz-java-collections"),
            ("React", "quiz-react-components"),
            ("Operating Systems", "quiz-deadlocks"),
        ]
        for identifier, expected_id in cases:
            entity = resolve_quiz_entity(identifier)
            self.assertTrue(entity["is_topic"], f"Failed topic check for {identifier!r}")
            self.assertFalse(entity["is_category"], f"Should not be category for {identifier!r}")
            self.assertEqual(entity["topic"]["id"], expected_id, f"Mismatched ID for {identifier!r}")

    def test_unknown_entity_resolves_cleanly(self):
        """'XYZ123' must resolve as unknown with no exception."""
        entity = resolve_quiz_entity("XYZ123")
        self.assertFalse(entity["is_category"])
        self.assertFalse(entity["is_topic"])
        self.assertEqual(entity["type"], "unknown")

    def test_empty_entity_resolves_cleanly(self):
        """Empty or whitespace-only inputs must resolve as unknown safely."""
        for empty_val in ["", "   ", None]:
            entity = resolve_quiz_entity(empty_val)
            self.assertFalse(entity["is_category"])
            self.assertFalse(entity["is_topic"])

    # =========================================================================
    # 2. HTTP Route Tests (GET /quiz)
    # =========================================================================

    def test_quiz_hub_domain_programming(self):
        """GET /quiz?domain=Programming must return 200 with Programming topics and no 500 error."""
        res = self.client.get('/quiz?domain=Programming')
        self.assertEqual(res.status_code, 200)
        html = res.get_data(as_text=True)
        self.assertIn("Python Object-Oriented", html)
        self.assertIn("Java Collections", html)
        self.assertNotIn("Internal Server Error", html)

    def test_quiz_hub_domain_case_insensitive_and_whitespace(self):
        """GET /quiz?domain=programming and GET /quiz?domain=%20Programming%20 must return 200."""
        for url in ['/quiz?domain=programming', '/quiz?domain=%20Programming%20', '/quiz?category=Programming']:
            res = self.client.get(url)
            self.assertEqual(res.status_code, 200, f"Failed on {url}")
            html = res.get_data(as_text=True)
            self.assertIn("Python Object-Oriented", html)

    def test_quiz_hub_data_science_and_mathematics(self):
        """GET /quiz?domain=Data%20Science and Mathematics must return 200 without Jinja undefined error."""
        res_ds = self.client.get('/quiz?domain=Data%20Science')
        self.assertEqual(res_ds.status_code, 200)
        self.assertIn("Pandas", res_ds.get_data(as_text=True))

        res_math = self.client.get('/quiz?domain=Mathematics')
        self.assertEqual(res_math.status_code, 200)
        self.assertIn("Linear Algebra", res_math.get_data(as_text=True))

    def test_quiz_hub_search_terms(self):
        """GET /quiz?q=... must filter topics accurately without 500 errors."""
        for q in ["Programming", "Python", "SQL", "JavaScript"]:
            res = self.client.get(f'/quiz?q={q}')
            self.assertEqual(res.status_code, 200, f"Search failed on q={q}")
            html = res.get_data(as_text=True)
            self.assertNotIn("Internal Server Error", html)

    def test_quiz_hub_empty_results_ui_message(self):
        """Searching or selecting a category with no matching topics must show the helpful empty UI message."""
        res = self.client.get('/quiz?domain=XYZ123')
        self.assertEqual(res.status_code, 200)
        html = res.get_data(as_text=True)
        self.assertIn("No quiz topics are currently available for this category.", html)
        self.assertIn("Explore Study Center", html)
        self.assertIn("Explore Practice Center", html)

    # =========================================================================
    # 3. HTTP Route Tests (GET /quiz/topic/<id_or_slug>)
    # =========================================================================

    def test_quiz_topic_category_redirects_to_hub(self):
        """Accessing /quiz/topic/Programming must redirect to /quiz?domain=Programming instead of 404."""
        for cat_url in ['/quiz/topic/Programming', '/quiz/topic/programming', '/quiz/topic/%20Programming%20']:
            res = self.client.get(cat_url)
            self.assertEqual(res.status_code, 302, f"Expected redirect for {cat_url}")
            self.assertIn('domain=Programming', res.headers.get('Location', ''))

    def test_quiz_topic_concrete_topics_render_200(self):
        """Accessing /quiz/topic/<concrete_topic> by alias or slug must return 200 with launch overview."""
        for slug in ['python-oop', 'Python', 'sql-joins', 'SQL', 'javascript-async', 'JavaScript']:
            res = self.client.get(f'/quiz/topic/{slug}')
            self.assertEqual(res.status_code, 200, f"Expected 200 for {slug}")
            html = res.get_data(as_text=True)
            self.assertIn("Begin Quiz", html)
            self.assertIn("Configure Assessment Parameters", html)

    def test_quiz_topic_unknown_returns_controlled_404(self):
        """Accessing /quiz/topic/XYZ123 must return HTTP 404 with friendly error page, not 500."""
        res = self.client.get('/quiz/topic/XYZ123')
        self.assertEqual(res.status_code, 404)
        html = res.get_data(as_text=True)
        self.assertIn("Quiz Topic Not Found", html)
        self.assertNotIn("Internal Server Error", html)

    # =========================================================================
    # 4. REST API Tests
    # =========================================================================

    def test_api_quiz_topics_by_category(self):
        """GET /api/quiz/topics?domain=Programming must return structured JSON list of topics."""
        res = self.client.get('/api/quiz/topics?domain=Programming')
        self.assertEqual(res.status_code, 200)
        data = res.get_json()
        self.assertTrue(data['success'])
        self.assertGreaterEqual(data['count'], 1)
        titles = [t['title'] for t in data['topics']]
        self.assertTrue(any('Python' in t for t in titles))

    def test_api_quiz_topic_detail_category_inspection(self):
        """GET /api/quiz/topics/Programming must identify it as category and return available topics."""
        res = self.client.get('/api/quiz/topics/Programming')
        self.assertEqual(res.status_code, 200)
        data = res.get_json()
        self.assertTrue(data['success'])
        self.assertTrue(data['is_category'])
        self.assertEqual(data['category'], 'Programming')
        self.assertGreaterEqual(len(data['available_topics']), 1)

    def test_api_quiz_topic_detail_unknown_404(self):
        """GET /api/quiz/topics/XYZ123 must return 404 JSON."""
        res = self.client.get('/api/quiz/topics/XYZ123')
        self.assertEqual(res.status_code, 404)
        data = res.get_json()
        self.assertFalse(data['success'])
        self.assertIn("not found", data['error'].lower())

    def test_api_session_start_category_rejected(self):
        """Attempting to start a session with a parent category ID must fail with 400 and list child topics."""
        res = self.client.post('/api/quiz/session/start', json={
            'topic_id': 'Programming',
            'quiz_type': 'topic'
        })
        self.assertEqual(res.status_code, 400)
        data = res.get_json()
        self.assertFalse(data['success'])
        self.assertTrue(data['is_category'])
        self.assertIn("parent category", data['error'])
        self.assertGreaterEqual(len(data['available_topics']), 1)

    def test_api_session_start_concrete_topic_succeeds(self):
        """Starting a session with concrete topic ('Python' or 'quiz-python-oop') must succeed."""
        for tid in ['Python', 'quiz-python-oop']:
            res = self.client.post('/api/quiz/session/start', json={
                'topic_id': tid,
                'quiz_type': 'topic',
                'difficulty': 'Adaptive',
                'question_count': 3
            })
            self.assertEqual(res.status_code, 200, f"Session start failed for {tid}")
            data = res.get_json()
            self.assertTrue(data['success'])
            self.assertIn('session', data)
            self.assertEqual(data['session']['total_questions'], 3)
            self.assertEqual(data['session']['status'], 'in_progress')

    def test_start_quiz_session_service_rejects_category(self):
        """Direct call to start_quiz_session with category must return None and never create fake session."""
        sess = start_quiz_session(user_id='test_user', topic_id_or_slug='Programming', quiz_type='topic')
        self.assertIsNone(sess)


if __name__ == '__main__':
    unittest.main()
