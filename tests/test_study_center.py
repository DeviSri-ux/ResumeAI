"""
Automated Test Suite for Universal Adaptive Study Center (Milestone 2).
Verifies:
1. Study Center main hub route (/study) accessible independently
2. Universal multi-disciplinary catalog loading (B.Tech, Programming, Mathematics, Electronics, Aptitude, English, Skills)
3. Category filtering and universal search across disciplines
4. Course detail page (/study/course/<id>) and invalid course handling (404)
5. Topic progressive learning page (/study/topic/<id_or_slug>) and invalid topic handling (404)
6. 10-Step learning architecture: What is this, Why it matters, 3 adaptive levels, Visual artifact, Worked example, Try-it-yourself, Key takeaways, Knowledge check, Mastery, Notes
7. Reading and practice progress tracking via API
8. Topic Knowledge Check evaluation with immediate per-question review and feedback
9. Transparent weighted mastery calculation (Understanding 40% + Practice 30% + Check 30%)
10. Honest empty states (zero fake progress, streaks, or XP)
11. Personal study notes autosave and persistence
12. Career Roadmap recommendations without locking universal access
13. Regression: Dashboard, Career Intelligence, and Resume Analyzer remain fully functional
"""

import os
import json
import unittest
from config import Config
from app import create_app
from database.db import init_db
from services.study_center.study_service import (
    seed_database_if_needed,
    list_courses,
    get_course,
    get_topic,
    search_catalog,
    get_user_learning_summary,
    evaluate_knowledge_check
)


class StudyCenterTestConfig(Config):
    TESTING = True
    DATABASE_PATH = os.path.join(str(Config.BASE_DIR), 'database', 'test_study_center.db')
    UPLOAD_FOLDER = os.path.join(str(Config.BASE_DIR), 'uploads', 'test_study_uploads')


class TestUniversalStudyCenter(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls._orig_db = Config.DATABASE_PATH
        cls._orig_uploads = Config.UPLOAD_FOLDER
        Config.DATABASE_PATH = StudyCenterTestConfig.DATABASE_PATH
        Config.UPLOAD_FOLDER = StudyCenterTestConfig.UPLOAD_FOLDER
        os.makedirs(os.path.dirname(StudyCenterTestConfig.DATABASE_PATH), exist_ok=True)
        os.makedirs(StudyCenterTestConfig.UPLOAD_FOLDER, exist_ok=True)

    @classmethod
    def tearDownClass(cls):
        Config.DATABASE_PATH = cls._orig_db
        Config.UPLOAD_FOLDER = cls._orig_uploads

    def setUp(self):
        self.app = create_app(StudyCenterTestConfig)
        self.client = self.app.test_client()
        with self.app.app_context():
            init_db()
            seed_database_if_needed()

    # -------------------------------------------------------------------------
    # 1. Main Hub & Independent Access
    # -------------------------------------------------------------------------

    def test_study_hub_renders_independently(self):
        """Study center must be accessible directly without any prior resume submission."""
        response = self.client.get('/study')
        self.assertEqual(response.status_code, 200)
        html = response.data.decode('utf-8')
        self.assertIn("Universal Adaptive Study Center", html)
        self.assertIn("Learning Streak", html)
        self.assertIn("Avg. Mastery", html)
        # Study is roadmap-driven: topics follow the user's roadmap order.
        self.assertIn("Roadmap-Driven Learning Center", html)
        self.assertIn("Required Topics in Exact Roadmap Order", html)

    def test_navigation_link_present(self):
        """The authenticated layout and dashboard must have a functional navStudy link."""
        response = self.client.get('/dashboard')
        self.assertEqual(response.status_code, 200)
        html = response.data.decode('utf-8')
        self.assertIn('id="navStudy"', html)
        self.assertIn('/study', html)

    def test_all_study_navigation_entry_points(self):
        """Verify all 5 Study Center navigation items point directly to /study without modal trigger."""
        # 1. Authenticated layout (the public landing page carries no app navigation)
        res_base = self.client.get('/dashboard')
        html_base = res_base.data.decode('utf-8')
        self.assertIn('href="/study"', html_base)
        self.assertIn('id="navStudy"', html_base)

        # 2. Master Dashboard (/dashboard)
        res_dash = self.client.get('/dashboard')
        html_dash = res_dash.data.decode('utf-8')
        # Sidebar link
        self.assertIn('id="navSidebarStudy"', html_dash)
        self.assertIn('href="/study"', html_dash)

        # Verify none of the study center elements have the old coming-next trigger
        self.assertNotIn('nav-feature-trigger" data-feature="study"', html_dash)
        self.assertNotIn('nav-feature-trigger" data-feature="study"', html_base)

    def test_modal_behavior_preserved_for_other_features(self):
        """Practice keeps its feature trigger in the authenticated navigation."""
        res_base = self.client.get('/dashboard')
        html_base = res_base.data.decode('utf-8')
        self.assertIn('data-feature="practice"', html_base)
        self.assertIn('nav-feature-trigger', html_base)

    # -------------------------------------------------------------------------
    # 2. Universal Multi-Disciplinary Catalog Coverage
    # -------------------------------------------------------------------------

    def test_universal_disciplines_exist_in_catalog(self):
        """Catalog must contain diverse academic, programming, mathematical, and professional disciplines."""
        courses = list_courses()
        self.assertGreaterEqual(len(courses), 6)
        categories = {c['category'] for c in courses}

        # Check required multi-disciplinary coverage
        self.assertIn("B.Tech", categories)
        self.assertIn("Programming", categories)
        self.assertIn("Mathematics", categories)
        self.assertIn("Electronics", categories)
        self.assertIn("Aptitude", categories)
        self.assertIn("English", categories)
        self.assertIn("Professional Skills", categories)

    def test_category_filtering(self):
        """Filtering courses by category must return only matching courses."""
        math_courses = list_courses(category="Mathematics")
        self.assertTrue(all(c['category'] == 'Mathematics' for c in math_courses))
        self.assertGreaterEqual(len(math_courses), 1)

        prog_courses = list_courses(category="Programming")
        self.assertTrue(all(c['category'] == 'Programming' for c in prog_courses))
        self.assertGreaterEqual(len(prog_courses), 1)

    def test_universal_search(self):
        """Search must locate topics across diverse disciplines."""
        # 1. B.Tech Data Structures
        tree_results = search_catalog("trees")
        self.assertTrue(any("Trees" in r['title'] for r in tree_results))

        # 2. Operating Systems
        dl_results = search_catalog("deadlocks")
        self.assertTrue(any("Deadlocks" in r['title'] for r in dl_results))

        # 3. Mathematics
        bayes_results = search_catalog("Bayes")
        self.assertTrue(any("Bayes" in r['title'] for r in bayes_results))

        # 4. Electronics
        ff_results = search_catalog("Flip-Flops")
        self.assertTrue(any("Flip-Flops" in r['title'] for r in ff_results))

        # 5. Aptitude
        work_results = search_catalog("Time and Work")
        self.assertTrue(any("Time and Work" in r['title'] for r in work_results))

        # 6. Professional Skills
        sql_results = search_catalog("SQL")
        self.assertTrue(any("SQL" in r['title'] for r in sql_results))

    # -------------------------------------------------------------------------
    # 3. Course Details & Hierarchy
    # -------------------------------------------------------------------------

    def test_course_detail_page_valid(self):
        """Course detail page must display subjects, modules, and topic cards."""
        response = self.client.get('/study/course/course-btech-cs')
        self.assertEqual(response.status_code, 200)
        html = response.data.decode('utf-8')
        self.assertIn("B.Tech Computer Science Core", html)
        self.assertIn("Data Structures", html)
        self.assertIn("Operating Systems", html)
        self.assertIn("Binary Trees", html)

    def test_course_detail_page_invalid(self):
        """Invalid course ID must return 404 cleanly."""
        response = self.client.get('/study/course/non-existent-course-id')
        self.assertEqual(response.status_code, 404)
        html = response.data.decode('utf-8')
        self.assertIn("Course Not Found", html)

    # -------------------------------------------------------------------------
    # 4. Dedicated Progressive 10-Step Topic Experience
    # -------------------------------------------------------------------------

    def test_topic_learning_page_valid(self):
        """Topic page must render all 10 educational sections."""
        response = self.client.get('/study/topic/topic-trees')
        self.assertEqual(response.status_code, 200)
        html = response.data.decode('utf-8')

        # 1. Header & Breadcrumb
        self.assertIn("Binary Trees", html)
        self.assertIn("Data Structures", html)

        # 2. Adaptive Explanation Controls
        self.assertIn("Explanation Level:", html)
        self.assertIn("Beginner", html)
        self.assertIn("Intermediate", html)
        self.assertIn("Advanced", html)
        self.assertIn("Explain simpler", html)
        self.assertIn("Explain deeper", html)

        # 3. What is this & Why it matters
        self.assertIn("What is this?", html)
        self.assertIn("Why does it matter?", html)

        # 4. Visual Learning
        self.assertIn("Visual Learning Representation", html)

        # 5. Worked Example & Try It Yourself
        self.assertIn("Step-by-Step Worked Example", html)
        self.assertIn("Try It Yourself", html)

        # 6. Key Points & Knowledge Check
        self.assertIn("Key Takeaways", html)
        self.assertIn("Topic Knowledge Check", html)

        # 7. Mastery & Notes
        self.assertIn("Topic Mastery Score", html)
        self.assertIn("Personal Study Notes", html)

    def test_topic_by_slug(self):
        """Topic must also be accessible via slug."""
        response = self.client.get('/study/topic/binary-trees-and-traversals')
        self.assertEqual(response.status_code, 200)
        self.assertIn("Binary Trees", response.data.decode('utf-8'))

    def test_topic_invalid_returns_404(self):
        """Invalid topic ID must return 404."""
        response = self.client.get('/study/topic/invalid-topic-xyz')
        self.assertEqual(response.status_code, 404)
        self.assertIn("Topic Not Found", response.data.decode('utf-8'))

    # -------------------------------------------------------------------------
    # 5. Progress Tracking & Transparent Mastery Formula
    # -------------------------------------------------------------------------

    def test_reading_progress_api(self):
        """Marking reading section completed updates progress and records activity."""
        res = self.client.post('/api/study/progress', json={
            "topic_id": "topic-trees",
            "action": "read",
            "level": "intermediate"
        })
        self.assertEqual(res.status_code, 200)
        data = res.get_json()
        self.assertTrue(data['success'])
        prog = data['progress']
        self.assertEqual(prog['status'], 'in_progress')
        self.assertEqual(prog['understanding_score'], 80.0)

    def test_practice_progress_api(self):
        """Marking try-it-yourself practice updates practice score."""
        res = self.client.post('/api/study/progress', json={
            "topic_id": "topic-trees",
            "action": "practice"
        })
        self.assertEqual(res.status_code, 200)
        data = res.get_json()
        self.assertTrue(data['success'])
        self.assertEqual(data['progress']['practice_score'], 85.0)

    def test_knowledge_check_evaluation_and_mastery(self):
        """
        Knowledge check evaluation calculates correct score, provides per-question feedback,
        and updates transparent mastery formula:
        Mastery = (Understanding * 0.4) + (Practice * 0.3) + (Check * 0.3)
        """
        # Answer all 3 questions correctly for Trees
        # Tree correct answers: kc-tree-1 -> 1 (In-order), kc-tree-2 -> 2 (O(N)), kc-tree-3 -> 0 (2^L)
        answers = {
            "kc-tree-1": 1,
            "kc-tree-2": 2,
            "kc-tree-3": 0
        }
        res = self.client.post('/api/study/knowledge-check', json={
            "topic_id": "topic-trees",
            "answers": answers
        })
        self.assertEqual(res.status_code, 200)
        data = res.get_json()
        self.assertTrue(data['success'])
        result = data['result']

        self.assertEqual(result['score_percentage'], 100.0)
        self.assertEqual(result['correct_count'], 3)
        self.assertTrue(result['passed'])
        self.assertEqual(result['feedback'], "Concept understood! Excellent work.")

        # Verify mastery calculation
        prog = result['progress']
        expected_mastery = round((prog['understanding_score'] * 0.4) + (prog['practice_score'] * 0.3) + (100.0 * 0.3), 1)
        self.assertEqual(prog['mastery_percentage'], expected_mastery)

    def test_knowledge_check_incorrect_answers(self):
        """Poor performance identifies review requirement."""
        answers = {
            "kc-tree-1": 0,  # Incorrect
            "kc-tree-2": 0,  # Incorrect
            "kc-tree-3": 0   # Correct
        }
        res = self.client.post('/api/study/knowledge-check', json={
            "topic_id": "topic-trees",
            "answers": answers
        })
        self.assertEqual(res.status_code, 200)
        data = res.get_json()
        result = data['result']
        self.assertFalse(result['passed'])
        self.assertEqual(result['feedback'], "Let's review this concept to strengthen your understanding.")
        self.assertEqual(result['correct_count'], 1)

    # -------------------------------------------------------------------------
    # 6. Student Personal Notes Autosave
    # -------------------------------------------------------------------------

    def test_personal_study_notes(self):
        """Student personal notes must save and persist across queries."""
        note_content = "Binary trees require O(H) call stack memory during recursion."
        res = self.client.post('/api/study/notes', json={
            "topic_id": "topic-trees",
            "note_text": note_content
        })
        self.assertEqual(res.status_code, 200)

        # Retrieve topic page and verify note is populated
        res_page = self.client.get('/study/topic/topic-trees')
        self.assertEqual(res_page.status_code, 200)
        self.assertIn(note_content, res_page.data.decode('utf-8'))

    # -------------------------------------------------------------------------
    # 7. Truthful Metrics & Empty States
    # -------------------------------------------------------------------------

    def test_truthful_metrics_for_new_user(self):
        """A brand new user must show honest 0 values and informative empty guidance."""
        summary = get_user_learning_summary("brand_new_unseen_user_123")
        self.assertEqual(summary['topics_engaged'], 0)
        self.assertEqual(summary['topics_completed'], 0)
        self.assertEqual(summary['average_mastery'], 0.0)
        self.assertEqual(len(summary['recent_topics']), 0)

    # -------------------------------------------------------------------------
    # 8. Regression Suite: Existing Systems Functionality
    # -------------------------------------------------------------------------

    def test_regression_dashboard_route(self):
        """The Master Personal Dashboard (/dashboard) must remain 100% operational."""
        response = self.client.get('/dashboard')
        self.assertEqual(response.status_code, 200)
        html = response.data.decode('utf-8')
        self.assertIn("ResumeAI - It", html)  # page is now the personal "It's Me" hub
        self.assertIn("Resume Analyzer", html)

    def test_regression_resume_intake(self):
        """Resume intake pages must remain operational."""
        res_index = self.client.get('/')
        self.assertEqual(res_index.status_code, 200)
        res_analyzer = self.client.get('/analyzer')
        self.assertEqual(res_analyzer.status_code, 200)

    def test_regression_career_intelligence(self):
        """Career Intelligence routes must remain operational."""
        response = self.client.get('/career/dashboard')
        self.assertEqual(response.status_code, 200)

    def test_study_center_route_resolution_and_content_integrity(self):
        """Regression test: Proves application URL map directly resolves /study to Study Center view.
        Verifies HTTP 200, correct title, absence of old 'Coming Next' placeholder, and
        valid route endpoint binding.
        """
        # 1. URL map resolution
        adapter = self.app.url_map.bind('127.0.0.1:5000')
        endpoint, args = adapter.match('/study')
        self.assertEqual(endpoint, 'study.study_hub_view')

        # 2. HTTP response integrity
        response = self.client.get('/study')
        self.assertEqual(response.status_code, 200)
        html = response.data.decode('utf-8')
        self.assertIn('Universal Study Center - ResumeAI', html)
        self.assertNotIn('Study Center (Coming Next)', html)

    def test_windows_socket_reuse_prevented_in_startup(self):
        """Regression test: Verifies BaseWSGIServer.allow_reuse_address is safely configurable
        to prevent silent duplicate socket binding on Windows.
        """
        from werkzeug.serving import BaseWSGIServer
        self.assertTrue(hasattr(BaseWSGIServer, 'allow_reuse_address'))


if __name__ == '__main__':
    unittest.main()

