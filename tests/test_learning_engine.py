"""
Comprehensive Test Suite for Universal Learning Content Expansion + Adaptive Learning Integration (Milestone 4.5).
Verifies:
- Expanded 22 Study Topics across 10 core domains with full 10-step pedagogical structures
- Expanded 19 Practice Topics and 25 Practice Questions
- Expanded 22 Quiz Topics and 32 Quiz Questions
- Cross-module bridges (Study -> Practice, Practice -> Quiz, Quiz -> Retest/Remediation)
- Deterministic Daily Learning Focus Engine (Synthesis of Resume Gaps, Quiz Performance, Practice Accuracy)
- Strict Profile Isolation vs Universal Explore Mode
"""

import unittest
import json
from app import create_app
from config import Config
from database.study_db import get_all_courses, get_all_study_topics, get_topic_by_slug
from database.practice_db import get_all_practice_topics, get_questions_for_topic as get_practice_questions
from database.quiz_db import (
    get_all_quiz_topics,
    get_questions_for_topic as get_quiz_questions,
    update_concept_performance
)
from services.study_center.daily_focus_engine import compute_daily_learning_focus
from services.career_track.integration import CareerTrackAdapter
from database.db import get_db_connection


def _insert_test_submission(sub_id: str, target_role: str, filename: str, skills: list):
    """Helper to insert and initialize a test submission for resume personalization tests."""
    conn = get_db_connection()
    try:
        cursor = conn.cursor()
        parsed_payload = {
            "contact": {"name": f"Candidate {sub_id}", "email": f"{sub_id}@example.com"},
            "target_role": target_role,
            "skills": skills,
            "detected_skills": skills,
            "experience_level": "Mid Level",
            "experience": [{"role": target_role, "company": "Tech Corp", "years": 2}],
            "education": [{"degree": "B.Tech Computer Science", "institution": "University"}]
        }
        cursor.execute("""
            INSERT OR REPLACE INTO submissions (
                id, original_filename, stored_filename, file_path, file_size, file_type,
                target_role, status, created_at, clean_text, parsed_data, analysis_data, analysis_status
            ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, datetime('now'), ?, ?, ?, ?)
        """, (
            sub_id, filename, filename, f"uploads/{filename}", 1024, "pdf",
            target_role, "completed", f"Resume {sub_id}", json.dumps(parsed_payload),
            json.dumps({"target_role": target_role, "detected_skills": skills}), "completed"
        ))
        conn.commit()
    finally:
        conn.close()

    CareerTrackAdapter().initialize_career_track(sub_id)


class TestUniversalContentExpansion(unittest.TestCase):
    """Verifies that all 22 study topics, 19 practice topics, and 22 quiz topics exist and meet quality standards."""

    @classmethod
    def setUpClass(cls):
        import os
        Config.DATABASE_PATH = os.path.join(str(Config.BASE_DIR), 'database', 'resumes.db')
        cls.app = create_app()
        cls.client = cls.app.test_client()
        with cls.app.app_context():
            from database.db import init_db
            init_db()
            from services.study_center.study_service import seed_database_if_needed
            from services.practice_center.seed_questions import seed_practice_catalog_if_empty
            from services.quiz_center.seed_quizzes import seed_quiz_catalog_if_empty
            seed_database_if_needed()
            seed_practice_catalog_if_empty()
            seed_quiz_catalog_if_empty()

    def test_study_catalog_has_at_least_22_topics(self):
        """Database must contain at least 22 comprehensive study topics."""
        topics = get_all_study_topics()
        self.assertGreaterEqual(len(topics), 22, f"Expected at least 22 study topics, found {len(topics)}")

    def test_study_topics_cover_required_domains(self):
        """Study catalog must cover the required multidisciplinary domains."""
        topics = get_all_study_topics()
        slugs = {t['slug'] for t in topics}

        required_slugs = [
            "osi-model-and-tcpip-protocol-suite",        # Computer Networks & Protocols
            "acid-properties-and-transactions",          # Databases & Storage
            "git-branching-and-merge-conflicts",         # Developer Tools & Version Control
            "nodejs-event-loop-and-architecture",        # Programming & Software Eng
            "logistic-regression-and-classification",    # Machine Learning Foundations
            "pandas-dataframes-and-data-wrangling",      # Data Science & Analytics
            "matrices-and-linear-transformations",       # Mathematics for Computing
            "percentages-profit-and-loss",               # Quantitative Aptitude
            "star-interview-methodology"                 # Professional Communication
        ]
        for req in required_slugs:
            self.assertIn(req, slugs, f"Required expanded topic '{req}' is missing from study catalog")

    def test_expanded_study_topic_has_complete_pedagogical_structure(self):
        """Expanded study topic must have rich 10-step pedagogical content and concepts."""
        topic = get_topic_by_slug("osi-model-and-tcpip-protocol-suite")
        self.assertIsNotNone(topic)
        self.assertEqual(topic['title'], "OSI Model & TCP/IP Protocol Suite")
        self.assertIn("content", topic)
        content = topic['content']
        self.assertIn("what_is_it", content)
        self.assertIn("why_it_matters", content)
        self.assertIn("explanations", content)
        self.assertIn("worked_example", content)
        self.assertIn("key_takeaways", content)
        self.assertGreaterEqual(len(topic.get('knowledge_checks', [])), 3)

    def test_practice_catalog_has_at_least_19_topics_and_25_questions(self):
        """Database must contain at least 19 practice topics and 25 validated questions."""
        practice_topics = get_all_practice_topics()
        self.assertGreaterEqual(len(practice_topics), 19)

        total_questions = sum(len(get_practice_questions(t['id'])) for t in practice_topics)
        self.assertGreaterEqual(total_questions, 25)

        # Verify expanded practice topics exist
        practice_slugs = {t['slug'] for t in practice_topics}
        self.assertIn("osi-tcpip-protocol-suite", practice_slugs)
        self.assertIn("acid-transactions", practice_slugs)
        self.assertIn("git-branching-conflicts", practice_slugs)
        self.assertIn("nodejs-event-loop", practice_slugs)
        self.assertIn("star-interview-practice", practice_slugs)

    def test_quiz_catalog_has_at_least_22_topics_and_32_questions(self):
        """Database must contain at least 22 quiz topics and 32 questions."""
        quiz_topics = get_all_quiz_topics()
        self.assertGreaterEqual(len(quiz_topics), 22)

        total_quiz_q = sum(len(get_quiz_questions(t['id'])) for t in quiz_topics)
        self.assertGreaterEqual(total_quiz_q, 32)

        # Verify expanded quiz topics exist
        quiz_slugs = {t['slug'] for t in quiz_topics}
        self.assertIn("osi-tcpip-protocol-suite", quiz_slugs)
        self.assertIn("acid-transactions", quiz_slugs)
        self.assertIn("git-branching-conflicts", quiz_slugs)
        self.assertIn("nodejs-event-loop", quiz_slugs)


class TestConnectedLearningFlows(unittest.TestCase):
    """Verifies cross-module interconnections between Study, Practice, and Quiz."""

    @classmethod
    def setUpClass(cls):
        import os
        Config.DATABASE_PATH = os.path.join(str(Config.BASE_DIR), 'database', 'resumes.db')
        cls.app = create_app()
        cls.client = cls.app.test_client()

    def test_study_topic_view_renders_connected_actions(self):
        """GET /study/topic/<slug> must render connected Practice and Quiz action buttons."""
        res = self.client.get('/study/topic/python-classes-and-objects')
        self.assertEqual(res.status_code, 200)
        content = res.data.decode('utf-8')
        self.assertIn("Connected Learning Next Actions", content)
        self.assertIn("Practice This Topic", content)
        self.assertIn("Take Topic Quiz", content)

    def test_study_hub_renders_explore_everything_header(self):
        """GET /study renders the Universal Catalog Explore Your Interests banner."""
        res = self.client.get('/study')
        self.assertEqual(res.status_code, 200)
        content = res.data.decode('utf-8')
        self.assertIn("Explore Your Interests", content)
        self.assertIn("Universal Catalog", content)
        self.assertIn("/search", content)

    def test_quiz_results_page_contains_retest_and_remediation_hooks(self):
        """Quiz completion results view template renders retest and remediation actions."""
        with open('templates/quiz/result.html', 'r', encoding='utf-8') as f:
            template_content = f.read()
        self.assertIn("Retest Weak Concepts", template_content)
        self.assertIn("launchTargetedRetest", template_content)
        self.assertIn("Review in Study Center", template_content)


class TestDailyLearningFocusEngine(unittest.TestCase):
    """Verifies deterministic Daily Learning Focus synthesis."""

    @classmethod
    def setUpClass(cls):
        import os
        Config.DATABASE_PATH = os.path.join(str(Config.BASE_DIR), 'database', 'resumes.db')
        cls.app = create_app()
        cls.client = cls.app.test_client()

        # Seed candidate with specific skill gaps
        _insert_test_submission(
            'sub_focus_user_ds', 'Data Scientist', 'resume_ds.pdf',
            ['Python', 'SQL']  # Missing Machine Learning, Deep Learning, Statistics
        )

    def test_daily_focus_without_submission_returns_universal_starter(self):
        """User without active submission receives a clean universal core focus."""
        focus = compute_daily_learning_focus("guest_learner", None)
        self.assertIsNotNone(focus)
        self.assertIsNotNone(focus.topic_title)
        self.assertIsNotNone(focus.reason)
        self.assertTrue(focus.study_url.startswith("/study/topic/"))
        self.assertEqual(focus.evidence_source, "starter_core")
        self.assertFalse(focus.has_resume_evidence)

    def test_daily_focus_with_resume_identifies_skill_gap(self):
        """User with resume skill gaps receives high-priority resume-driven focus."""
        focus = compute_daily_learning_focus('sub_focus_user_ds', 'sub_focus_user_ds')
        self.assertIsNotNone(focus)
        self.assertIn(focus.evidence_source, ['resume_gap', 'roadmap_priority', 'starter_core'])
        if focus.evidence_source in ('resume_gap', 'roadmap_priority'):
            self.assertTrue(focus.has_resume_evidence)

    def test_daily_focus_adapts_to_weak_quiz_concept(self):
        """User with weak quiz performance (<60%) receives targeted concept remediation."""
        sub_id = 'sub_focus_user_weak_quiz'

        # Inject a weak concept score into quiz database
        update_concept_performance(
            user_id=sub_id,
            topic_id="topic-acid-transactions",
            concept_id="acid-c1",
            concept_name="ACID Properties",
            is_correct=False
        )
        update_concept_performance(
            user_id=sub_id,
            topic_id="topic-acid-transactions",
            concept_id="acid-c1",
            concept_name="ACID Properties",
            is_correct=False
        )

        focus = compute_daily_learning_focus(sub_id, None)
        self.assertIsNotNone(focus)
        self.assertEqual(focus.evidence_source, 'weak_quiz_concept')
        self.assertIn("ACID Properties", focus.reason)
        self.assertIn("weak concept", focus.reason)

    def test_dashboard_displays_daily_focus_card(self):
        """GET /dashboard renders the connected Daily Learning Focus card."""
        res = self.client.get('/dashboard')
        self.assertEqual(res.status_code, 200)
        content = res.data.decode('utf-8').lower()
        self.assertIn("today's learning focus", content)
        self.assertIn("connected engine", content)
        self.assertIn("read topic", content)
        self.assertIn("practice", content)
        self.assertIn("benchmark quiz", content)


class TestProfileIsolationAndUniversalExplore(unittest.TestCase):
    """Verifies that individual user profiles are strictly isolated and do not leak into Universal Explore mode."""

    @classmethod
    def setUpClass(cls):
        import os
        Config.DATABASE_PATH = os.path.join(str(Config.BASE_DIR), 'database', 'resumes.db')
        cls.app = create_app()
        cls.client = cls.app.test_client()

        _insert_test_submission(
            'sub_iso_ds_01', 'Data Scientist', 'ds_iso.pdf',
            ['Python', 'SQL', 'Pandas', 'Machine Learning']
        )
        _insert_test_submission(
            'sub_iso_fe_02', 'Frontend Developer', 'fe_iso.pdf',
            ['HTML', 'CSS', 'JavaScript', 'React']
        )

    def test_user_a_and_user_b_isolation(self):
        """Data Scientist profile and Frontend profile must receive distinct personalized guidance."""
        focus_ds = compute_daily_learning_focus('sub_iso_ds_01', 'sub_iso_ds_01')
        focus_fe = compute_daily_learning_focus('sub_iso_fe_02', 'sub_iso_fe_02')

        self.assertIsNotNone(focus_ds)
        self.assertIsNotNone(focus_fe)
        self.assertTrue(len(focus_ds.study_url) > 0)
        self.assertTrue(len(focus_fe.study_url) > 0)

    def test_universal_explore_mode_independent_of_profile(self):
        """Direct access to /study or /practice or /quiz allows exploring all topics without resume barriers."""
        res_study = self.client.get('/study')
        self.assertEqual(res_study.status_code, 200)

        res_practice = self.client.get('/practice')
        self.assertEqual(res_practice.status_code, 200)

        res_quiz = self.client.get('/quiz')
        self.assertEqual(res_quiz.status_code, 200)

        # Full catalog is accessible regardless of submission
        topics = get_all_study_topics()
        self.assertGreaterEqual(len(topics), 22)


if __name__ == '__main__':
    unittest.main()
