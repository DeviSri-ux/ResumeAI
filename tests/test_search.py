"""
Comprehensive Test Suite for Universal Global Search (Milestone 4.5).
Verifies:
- Deterministic relevance scoring (Exact title 100 > Prefix 80 > Substring 60 > Skill 50 > Concept 40 > Description 20)
- Multi-module search across Courses, Study Topics, Practice Topics, Quiz Topics, and Career Roles
- Type-specific filtering (all, topic, practice, quiz, course, skill)
- Query sanitization, SQL injection resistance, and HTML entity handling
- Parameterized REST API (/api/search)
- Full-page search view (/search)
- Integration with base template navigation and keyboard shortcuts
"""

import unittest
import json
from app import create_app
from config import Config
from services.search.search_service import search_universe
from services.search.models import SearchResult, SearchResponse


class TestUniversalSearchService(unittest.TestCase):
    """Unit tests for deterministic search service and relevance scoring."""

    @classmethod
    def setUpClass(cls):
        cls.app = create_app()
        cls.client = cls.app.test_client()
        with cls.app.app_context():
            from services.study_center.study_service import seed_database_if_needed
            from services.practice_center.practice_service import init_practice_center
            from services.quiz_center.quiz_service import init_quiz_center
            seed_database_if_needed()
            init_practice_center()
            init_quiz_center()

    def test_empty_query_returns_empty_response(self):
        """Empty or whitespace-only queries must return zero results immediately."""
        res_empty = search_universe("")
        self.assertEqual(len(res_empty.results), 0)
        self.assertEqual(res_empty.total, 0)

        res_spaces = search_universe("   ")
        self.assertEqual(len(res_spaces.results), 0)
        self.assertEqual(res_spaces.total, 0)

    def test_exact_title_match_has_highest_score(self):
        """Exact title match should score 100 and appear at the top."""
        res = search_universe("Binary Trees & Traversals")
        self.assertGreater(len(res.results), 0)
        top = res.results[0]
        self.assertEqual(top.relevance, 100)
        self.assertEqual(top.title, "Binary Trees & Traversals")

    def test_prefix_title_match_scores_higher_than_contains(self):
        """Prefix match (score 80) scores higher than middle substring match (score 60)."""
        res = search_universe("Binary")
        self.assertGreater(len(res.results), 0)
        top = res.results[0]
        self.assertGreaterEqual(top.relevance, 80)

    def test_relevance_descending_order(self):
        """Search results must strictly be ordered by score descending."""
        res = search_universe("Data")
        self.assertGreater(len(res.results), 1)
        for i in range(len(res.results) - 1):
            self.assertGreaterEqual(
                res.results[i].relevance,
                res.results[i + 1].relevance,
                f"Item at {i} has lower score than {i+1}"
            )

    def test_type_filtering(self):
        """Results must be strictly constrained to the specified result type."""
        # Quiz only
        res_quiz = search_universe("Python", filter_type="quiz")
        for item in res_quiz.results:
            self.assertEqual(item.type, "quiz")

        # Practice only
        res_practice = search_universe("Python", filter_type="practice")
        for item in res_practice.results:
            self.assertEqual(item.type, "practice")

        # Study Topic only
        res_topic = search_universe("Python", filter_type="topic")
        for item in res_topic.results:
            self.assertEqual(item.type, "topic")

    def test_limit_enforcement(self):
        """Result count must not exceed the specified limit."""
        res_limited = search_universe("Python", limit=2)
        self.assertLessEqual(len(res_limited.results), 2)

    def test_sql_injection_safety(self):
        """Malicious SQL queries must not cause SQL errors or leak unauthorized data."""
        malicious_queries = [
            "' OR 1=1 --",
            "'; DROP TABLE study_topics; --",
            "UNION SELECT * FROM sqlite_master --",
            "' UNION ALL SELECT 1, 2, 3 --",
            "\" OR \"a\"=\"a",
        ]
        for query in malicious_queries:
            res = search_universe(query)
            self.assertIsInstance(res.results, list)

    def test_html_tag_safety(self):
        """HTML script tags must be safely handled."""
        res = search_universe("<script>alert('xss')</script>")
        self.assertIsInstance(res.results, list)

    def test_expanded_topics_searchable(self):
        """Milestone 4.5 expanded topics (e.g. OSI, ACID, Git, Node, STAR) must be searchable."""
        test_queries = [
            ("OSI", "osi"),
            ("ACID", "acid"),
            ("Git", "git"),
            ("Node", "node"),
            ("Pandas", "pandas"),
            ("STAR", "star"),
        ]
        for query, expected_slug_fragment in test_queries:
            res = search_universe(query)
            found = any(expected_slug_fragment in r.route.lower() or expected_slug_fragment in r.id.lower() for r in res.results)
            self.assertTrue(found, f"Query '{query}' did not find item containing '{expected_slug_fragment}'")

    def test_career_role_benchmarks_searchable(self):
        """Career track roles from ROLE_BENCHMARKS must be indexed in search."""
        res = search_universe("Data Scientist")
        found = any(
            (r.type in ("skill", "career")) and ("Data Scientist" in (r.parent_title or "") or "Data Scientist" in (r.title or ""))
            for r in res.results
        )
        self.assertTrue(found, "Career track benchmark 'Data Scientist' was not returned in search")


class TestUniversalSearchRoutes(unittest.TestCase):
    """Integration tests for /api/search and /search routes."""

    @classmethod
    def setUpClass(cls):
        import os
        Config.DATABASE_PATH = os.path.join(str(Config.BASE_DIR), 'database', 'resumes.db')
        cls.app = create_app()
        cls.client = cls.app.test_client()

    def test_api_search_endpoint_success(self):
        """GET /api/search?q=python returns 200 with valid JSON structure."""
        res = self.client.get('/api/search?q=python')
        self.assertEqual(res.status_code, 200)
        data = res.get_json()
        self.assertTrue(data['success'])
        self.assertEqual(data['query'], 'python')
        self.assertGreater(data['total'], 0)
        self.assertIsInstance(data['results'], list)

        first = data['results'][0]
        self.assertIn('id', first)
        self.assertIn('title', first)
        self.assertIn('type', first)
        self.assertIn('route', first)
        self.assertIn('relevance', first)

    def test_api_search_empty_query(self):
        """GET /api/search without query returns 200 and empty results list."""
        res = self.client.get('/api/search')
        self.assertEqual(res.status_code, 200)
        data = res.get_json()
        self.assertTrue(data['success'])
        self.assertEqual(data['total'], 0)
        self.assertEqual(len(data['results']), 0)

    def test_api_search_with_type_filter(self):
        """GET /api/search with type parameter returns filtered results."""
        res = self.client.get('/api/search?q=python&type=quiz')
        self.assertEqual(res.status_code, 200)
        data = res.get_json()
        self.assertTrue(data['success'])
        for item in data['results']:
            self.assertEqual(item['type'], 'quiz')

    def test_api_search_with_limit(self):
        """GET /api/search respects limit parameter."""
        res = self.client.get('/api/search?q=python&limit=3')
        self.assertEqual(res.status_code, 200)
        data = res.get_json()
        self.assertTrue(data['success'])
        self.assertLessEqual(len(data['results']), 3)

    def test_search_page_loads_without_query(self):
        """GET /search without query loads clean landing state."""
        res = self.client.get('/search')
        self.assertEqual(res.status_code, 200)
        content = res.data.decode('utf-8')
        self.assertIn("Universal Global Search", content)
        self.assertIn("Explore and discover any course", content)

    def test_search_page_loads_with_query(self):
        """GET /search?q=database renders results server-side with filter pills."""
        res = self.client.get('/search?q=database')
        self.assertEqual(res.status_code, 200)
        content = res.data.decode('utf-8')
        self.assertIn("Universal Global Search", content)
        self.assertIn("database", content.lower())
        self.assertIn("All Results", content)

    def test_base_template_has_search_modal_and_shortcut(self):
        """Search modal must render everywhere; the trigger button belongs to the
        authenticated application header, not the standalone public landing page."""
        # The public landing page keeps the modal markup and the Ctrl+K handler,
        # but intentionally has no authenticated search trigger button.
        res = self.client.get('/')
        self.assertEqual(res.status_code, 200)
        landing = res.data.decode('utf-8')
        self.assertIn("globalSearchModalBackdrop", landing)
        self.assertIn("search.css", landing)
        self.assertNotIn('id="navGlobalSearchTrigger"', landing)

        # Authenticated pages keep the trigger and the visible shortcut hint.
        res_app = self.client.get('/dashboard')
        self.assertEqual(res_app.status_code, 200)
        app = res_app.data.decode('utf-8')
        self.assertIn("globalSearchModalBackdrop", app)
        self.assertIn("navGlobalSearchTrigger", app)
        self.assertIn("Ctrl K", app)


if __name__ == '__main__':
    unittest.main()
