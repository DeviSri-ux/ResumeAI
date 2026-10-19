"""
Comprehensive Test Suite for Universal Adaptive Practice Center (Milestone 3).
Verifies:
- Universal multi-disciplinary domain coverage
- Topic-specific extensible practice formats
- Deterministic evaluation engine & safe feedback
- Progressive 3-tier hint system
- Evidence-based mastery calculation & real improvement detection
- Real daily tracking, streaks, XP, and achievements (zero fake data)
- Strict User & Resume isolation (User A Data Scientist != User B Frontend Developer)
- Honest no-resume fallback
- Full Flask route & API endpoint verification
- Regression verification for existing systems & /health
"""

import unittest
import json
import uuid
from app import create_app
from config import Config
from database.practice_db import (
    init_practice_tables,
    get_all_practice_topics,
    get_practice_topic_by_id,
    get_questions_for_topic,
    get_user_topic_progress,
    update_user_topic_mastery,
    get_or_create_daily_summary,
    get_user_streak_info
)
from services.practice_center.seed_questions import seed_practice_catalog_if_empty
from services.practice_center.evaluation_engine import evaluate_answer
from services.practice_center.mastery_engine import (
    calculate_evidence_based_mastery,
    detect_real_improvement
)
from services.practice_center.recommendation_engine import get_practice_recommendations_for_user
from services.practice_center.encouragement_engine import get_session_encouragement


from services.career_track.integration import CareerTrackAdapter
from database.db import get_db_connection


def _insert_test_submission(sub_id: str, target_role: str, filename: str, skills: list):
    """Helper to insert and initialize a test submission."""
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

    # Initialize Career Track (creates career_profile, skill_gaps, roadmap)
    CareerTrackAdapter().initialize_career_track(sub_id)


class TestPracticeCenter(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.app = create_app()
        cls.client = cls.app.test_client()
        seed_practice_catalog_if_empty()

        # Seed two distinct test resumes for User A (Data Scientist) and User B (Frontend Developer)
        _insert_test_submission(
            'sub_test_prac_ds_001', 'Data Scientist', 'ds_resume.pdf',
            ['Python', 'SQL', 'Pandas', 'NumPy', 'Machine Learning']
        )
        _insert_test_submission(
            'sub_test_prac_fe_002', 'Frontend Developer', 'fe_resume.pdf',
            ['HTML', 'CSS', 'JavaScript', 'React', 'Git']
        )

    # -------------------------------------------------------------------------
    # 1. Universal Multi-Disciplinary Domain Coverage
    # -------------------------------------------------------------------------

    def test_universal_disciplines_exist_in_practice_catalog(self):
        """Practice catalog must cover all required academic & technical domains."""
        topics = get_all_practice_topics()
        self.assertGreaterEqual(len(topics), 8)

        domains = {t['domain'] for t in topics}
        expected_domains = {
            'sql', 'programming', 'data_science', 'mathematics',
            'electronics', 'aptitude', 'english', 'professional_skills'
        }
        for d in expected_domains:
            self.assertIn(d, domains, f"Missing practice domain: {d}")

    def test_topic_quick_revision_structure(self):
        """Every topic must provide a structured quick revision refresher."""
        topics = get_all_practice_topics()
        for t in topics:
            rev = t.get('revision_summary', {})
            self.assertIn('concept', rev)
            self.assertTrue(len(rev.get('key_rules', [])) > 0)
            self.assertTrue(len(rev.get('common_mistakes', [])) > 0)

    # -------------------------------------------------------------------------
    # 2. Topic-Specific Practice Types & Questions
    # -------------------------------------------------------------------------

    def test_topic_appropriate_practice_types(self):
        """Practice questions must match valid formats for the specific topic."""
        # SQL should contain query writing
        sql_questions = get_questions_for_topic('prac-sql-joins')
        sql_types = {q['practice_type'] for q in sql_questions}
        self.assertIn('query_writing', sql_types)

        # Programming should contain code output / debugging
        py_questions = get_questions_for_topic('prac-python-oop')
        py_types = {q['practice_type'] for q in py_questions}
        self.assertTrue('code_output' in py_types or 'debugging' in py_types)

        # Mathematics / Aptitude should contain numerical problems
        math_questions = get_questions_for_topic('prac-time-and-work')
        math_types = {q['practice_type'] for q in math_questions}
        self.assertIn('numerical', math_types)

    # -------------------------------------------------------------------------
    # 3. Deterministic Evaluation Engine & Safe Feedback
    # -------------------------------------------------------------------------

    def test_evaluation_multiple_choice(self):
        """Multiple choice correctly identifies valid and invalid options."""
        is_cor, fb = evaluate_answer('multiple_choice', 1, 1, "Explanation of correct choice.")
        self.assertTrue(is_cor)
        self.assertIn("That's correct", fb)

        is_cor, fb = evaluate_answer('multiple_choice', 0, 1, "Explanation of correct choice.")
        self.assertFalse(is_cor)
        self.assertIn("Not quite, but good attempt", fb)

    def test_evaluation_numerical_tolerance(self):
        """Numerical calculation allows standard floating point tolerance."""
        is_cor, _ = evaluate_answer('numerical', 6.0, 6.0, "Work calculation.")
        self.assertTrue(is_cor)

        is_cor, _ = evaluate_answer('numerical', "6.02", 6.0, "Work calculation.")
        self.assertTrue(is_cor)

        is_cor, _ = evaluate_answer('numerical', 12.0, 6.0, "Work calculation.")
        self.assertFalse(is_cor)

    def test_evaluation_code_output(self):
        """Code output evaluates line by line ignoring extraneous whitespace."""
        expected = "1\n4\n3\n2"
        user_ans = "1  \n 4\n3 \n2 "
        is_cor, _ = evaluate_answer('code_output', user_ans, expected, "Event loop ordering.")
        self.assertTrue(is_cor)

        is_cor, _ = evaluate_answer('code_output', "1\n2\n3\n4", expected, "Event loop ordering.")
        self.assertFalse(is_cor)

    def test_evaluation_query_writing(self):
        """SQL query writing normalizes spacing and case-insensitivity."""
        user_sql = "SELECT e.name, d.name FROM employees e JOIN departments d ON e.dept_id = d.id;"
        expected_candidates = [
            "select e.name, d.name from employees e join departments d on e.dept_id = d.id"
        ]
        is_cor, _ = evaluate_answer('query_writing', user_sql, expected_candidates, "Join syntax.")
        self.assertTrue(is_cor)

    # -------------------------------------------------------------------------
    # 4. Progressive 3-Tier Hint System
    # -------------------------------------------------------------------------

    def test_hint_progression(self):
        """Questions provide progressive clues without directly exposing the answer."""
        questions = get_questions_for_topic('prac-sql-joins')
        q = questions[0]
        self.assertGreaterEqual(len(q['hints']), 3)

        # Clues should be informative strings
        for h in q['hints']:
            self.assertIsInstance(h, str)
            self.assertGreater(len(h), 10)

    # -------------------------------------------------------------------------
    # 5. Evidence-Based Mastery & Improvement Detection
    # -------------------------------------------------------------------------

    def test_mastery_requires_completed_exercises(self):
        """Mastery must start at 0 and scale with evidence of completed exercises."""
        user_id = f"test_user_{uuid.uuid4().hex[:8]}"
        initial_prog = get_user_topic_progress(user_id, 'prac-sql-joins')
        self.assertIsNone(initial_prog)

        # Calculate mastery with 5 attempted, 4 correct at Beginner
        m1 = calculate_evidence_based_mastery(5, 4, 80.0, 'Beginner')
        self.assertGreater(m1, 0.0)
        self.assertLess(m1, 100.0)

    def test_real_improvement_detection(self):
        """Detects real percentage-point improvement between practice sessions."""
        has_imp, delta, desc = detect_real_improvement(80.0, 60.0)
        self.assertTrue(has_imp)
        self.assertEqual(delta, 20.0)
        self.assertIn("increased by 20.0 percentage points", desc)

        # No historical data case
        has_imp, delta, desc = detect_real_improvement(75.0, None)
        self.assertFalse(has_imp)
        self.assertIsNone(delta)

    # -------------------------------------------------------------------------
    # 6. Real Daily Tracking, Streaks, XP (No Fake Data)
    # -------------------------------------------------------------------------

    def test_daily_summary_starts_at_zero(self):
        """New users start with honest zero activity."""
        user_id = f"brand_new_user_{uuid.uuid4().hex[:8]}"
        summary = get_or_create_daily_summary(user_id)
        self.assertEqual(summary['exercises_attempted'], 0)
        self.assertEqual(summary['practice_minutes'], 0)
        self.assertEqual(summary['daily_goal_completed'], 0)

        streak = get_user_streak_info(user_id)
        self.assertEqual(streak['current_streak'], 0)
        self.assertEqual(streak['total_xp'], 0)

    # -------------------------------------------------------------------------
    # 7. User & Resume Isolation (Data Scientist vs Frontend Developer)
    # -------------------------------------------------------------------------

    def test_two_user_resume_driven_recommendation_isolation(self):
        """User A (Data Scientist) and User B (Frontend Developer) receive distinct recommendations."""
        user_a = f"ua_{uuid.uuid4().hex[:6]}"
        user_b = f"ub_{uuid.uuid4().hex[:6]}"

        recs_a = get_practice_recommendations_for_user(user_a, 'sub_test_prac_ds_001')
        recs_b = get_practice_recommendations_for_user(user_b, 'sub_test_prac_fe_002')

        self.assertTrue(recs_a['has_resume_link'])
        self.assertTrue(recs_b['has_resume_link'])

        self.assertEqual(recs_a['target_role'], 'Data Scientist')
        self.assertEqual(recs_b['target_role'], 'Frontend Developer')

        top_a = recs_a['today_practice']['topic']['id']
        top_b = recs_b['today_practice']['topic']['id']
        self.assertNotEqual(top_a, top_b, "User A and User B should have different top recommendations")

        rec_ids_a = {r['topic']['id'] for r in recs_a['recommendations']}
        rec_ids_b = {r['topic']['id'] for r in recs_b['recommendations']}

        # Data Scientist should have linear regression, bayes theorem, or sql
        self.assertTrue(
            'prac-linear-regression' in rec_ids_a or 'prac-bayes-theorem' in rec_ids_a,
            f"Expected data science topics in recs_a: {rec_ids_a}"
        )

        # Frontend Developer should have react, javascript async, or rest apis
        self.assertTrue(
            'prac-react-components' in rec_ids_b or 'prac-javascript-async' in rec_ids_b or 'prac-rest-apis' in rec_ids_b,
            f"Expected frontend topics in recs_b: {rec_ids_b}"
        )

    def test_user_progress_isolation(self):
        """User A's practice progress and XP must not leak into User B."""
        user_a = f"iso_user_a_{uuid.uuid4().hex[:6]}"
        user_b = f"iso_user_b_{uuid.uuid4().hex[:6]}"

        # Record progress for User A
        update_user_topic_mastery(user_a, 'prac-sql-joins', 5, 5, 120)

        prog_a = get_user_topic_progress(user_a, 'prac-sql-joins')
        prog_b = get_user_topic_progress(user_b, 'prac-sql-joins')

        self.assertIsNotNone(prog_a)
        self.assertIsNone(prog_b)

    def test_no_resume_fallback(self):
        """Learners without an analyzed resume receive honest universal recommendations."""
        user_id = f"fallback_user_{uuid.uuid4().hex[:6]}"
        recs = get_practice_recommendations_for_user(user_id, None)

        self.assertFalse(recs['has_resume_link'])
        self.assertIsNone(recs['target_role'])
        self.assertIsNotNone(recs['today_practice'])
        self.assertEqual(recs['today_practice']['badge'], 'Universal Core')

    # -------------------------------------------------------------------------
    # 8. Flask Live Route & API Endpoint Verification
    # -------------------------------------------------------------------------

    def test_route_practice_hub(self):
        """GET /practice returns HTTP 200 with practice hub markup."""
        res = self.client.get('/practice')
        self.assertEqual(res.status_code, 200)
        html = res.data.decode('utf-8')
        self.assertIn("Practice What Matters", html)
        self.assertIn("Universal Practice Catalog", html)

    def test_route_practice_topic_detail(self):
        """GET /practice/topic/<slug> returns HTTP 200 with quick revision."""
        res = self.client.get('/practice/topic/sql-joins')
        self.assertEqual(res.status_code, 200)
        html = res.data.decode('utf-8')
        self.assertIn("SQL Joins", html)
        self.assertIn("Quick Refresher Before You Practice", html)
        self.assertIn("Start Practice Session", html)

    def test_api_session_lifecycle(self):
        """Full interactive API session: start -> submit -> hint -> complete."""
        # 1. Start session
        res_start = self.client.post('/api/practice/session/start', json={
            'topic_id': 'prac-sql-joins',
            'difficulty': 'Beginner',
            'question_count': 3
        })
        self.assertEqual(res_start.status_code, 200)
        data_start = res_start.get_json()
        self.assertTrue(data_start['success'])
        session_id = data_start['session']['session_id']
        question = data_start['session']['question']

        # 2. Get Hint
        res_hint = self.client.post(f'/api/practice/session/{session_id}/hint', json={
            'question_id': question['id'],
            'hint_level': 1
        })
        self.assertEqual(res_hint.status_code, 200)
        data_hint = res_hint.get_json()
        self.assertTrue(data_hint['success'])
        self.assertIn('hint_text', data_hint)

        # 3. Submit Answer
        res_submit = self.client.post(f'/api/practice/session/{session_id}/submit', json={
            'question_id': question['id'],
            'user_answer': 1,
            'time_spent': 15,
            'hints_used': 1
        })
        self.assertEqual(res_submit.status_code, 200)
        data_submit = res_submit.get_json()
        self.assertTrue(data_submit['success'])
        self.assertIn('is_correct', data_submit)
        self.assertIn('feedback', data_submit)

        # 4. Complete Session
        res_comp = self.client.post(f'/api/practice/session/{session_id}/complete')
        self.assertEqual(res_comp.status_code, 200)
        data_comp = res_comp.get_json()
        self.assertTrue(data_comp['success'])
        self.assertIn('xp_earned', data_comp)
        self.assertIn('new_mastery', data_comp)

    # -------------------------------------------------------------------------
    # 9. Regression & Health Endpoint Verification
    # -------------------------------------------------------------------------

    def test_health_endpoint_milestone3(self):
        """GET /health must return version 3.0.0-milestone3 with universal_practice_center feature."""
        res = self.client.get('/health')
        self.assertEqual(res.status_code, 200)
        payload = res.get_json()
        self.assertEqual(payload['status'], 'ok')
        self.assertEqual(payload['version'], Config.VERSION)
        self.assertEqual(payload['build'], Config.BUILD_ID)
        self.assertIn('universal_practice_center', payload['features'])
        self.assertIn('universal_study_center', payload['features'])

    def test_regression_existing_routes_status_200(self):
        """All pre-existing routes must continue returning HTTP 200."""
        for path in ['/', '/dashboard', '/analyzer', '/career/dashboard', '/study']:
            res = self.client.get(path)
            self.assertEqual(res.status_code, 200, f"Route {path} failed regression check")


if __name__ == '__main__':
    unittest.main()
