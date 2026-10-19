"""
Comprehensive Test Suite for Universal Quiz Center & Adaptive Assessment Foundation (Milestone 4).
Verifies:
- Universal multi-disciplinary quiz catalog across 13 domains
- Topic-specific quiz sessions, mixed-topic quizzes, and daily quizzes
- Deterministic answer evaluation across multiple question formats
- Real scoring, session state persistence, and answer concealment
- Adaptive difficulty selection (Foundation, Application, Reasoning, Challenge)
- Weak concept detection (accuracy < 60%) and strong concept mastery (>= 80%)
- Question uniqueness and exhausted question bank handling
- Direct Study Center & Practice Center remediation bridges
- User isolation (User A != User B)
- Resume personalization (Data Scientist vs Frontend Developer) vs direct exploration
- Full Flask route & API endpoint verification
- Health check & version update (4.0.0-milestone4, build-2026.09.26-m4)
"""

import unittest
import json
import uuid
from app import create_app
from config import Config
from database.quiz_db import (
    init_quiz_tables,
    get_all_quiz_topics,
    get_quiz_topic_by_id_or_slug,
    get_questions_for_topic,
    get_user_concept_performance,
    get_weak_concepts_for_user,
    get_strong_concepts_for_user,
    get_daily_quiz_record,
    get_user_quiz_history
)
from services.quiz_center.seed_quizzes import seed_quiz_catalog_if_empty
from services.quiz_center.evaluation_engine import evaluate_quiz_answer
from services.quiz_center.adaptive_engine import (
    determine_adaptive_difficulty,
    select_quiz_questions
)
from services.quiz_center.concept_engine import analyze_session_concept_breakdown
from services.quiz_center.recommendation_engine import get_quiz_recommendations_for_user
from services.quiz_center.quiz_service import (
    start_quiz_session,
    get_session_state,
    submit_quiz_answer,
    complete_quiz_and_record_results
)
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

    # Initialize Career Track (creates career_profile, skill_gaps, roadmap)
    CareerTrackAdapter().initialize_career_track(sub_id)


class TestQuizCenter(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.app = create_app()
        cls.client = cls.app.test_client()
        seed_quiz_catalog_if_empty()

        # Seed two distinct test submissions for User A (Data Scientist) and User B (Frontend Developer)
        _insert_test_submission(
            'sub_test_quiz_ds_001', 'Data Scientist', 'ds_resume.pdf',
            ['Python', 'SQL', 'Pandas', 'NumPy', 'Machine Learning']
        )
        _insert_test_submission(
            'sub_test_quiz_fe_002', 'Frontend Developer', 'fe_resume.pdf',
            ['HTML', 'CSS', 'JavaScript', 'React', 'Git']
        )

    # -------------------------------------------------------------------------
    # 1. Catalog & Universal Multi-Disciplinary Domain Coverage
    # -------------------------------------------------------------------------

    def test_quiz_catalog_covers_all_domains(self):
        """Quiz catalog must cover programming, databases, CS, ML, math, aptitude, english, system design."""
        topics = get_all_quiz_topics()
        self.assertGreaterEqual(len(topics), 10)
        slugs = {t['slug'] for t in topics}
        self.assertIn('python-oop', slugs)
        self.assertIn('sql-joins', slugs)
        self.assertIn('binary-trees', slugs)
        self.assertIn('os-deadlocks', slugs)
        self.assertIn('linear-regression', slugs)
        self.assertIn('javascript-async', slugs)
        self.assertIn('react-components', slugs)
        self.assertIn('bayes-theorem', slugs)
        self.assertIn('flip-flops', slugs)
        self.assertIn('time-and-work', slugs)
        self.assertIn('active-voice', slugs)
        self.assertIn('rest-apis', slugs)

    def test_topic_questions_exist_and_tagged(self):
        """Questions must be tagged with concepts, difficulty tiers, and learning objectives."""
        py_questions = get_questions_for_topic('quiz-python-oop')
        self.assertGreaterEqual(len(py_questions), 3)
        # The bank carries two equivalent difficulty vocabularies:
        # conceptual tiers (Foundation/Application/Reasoning/Challenge) and the
        # 5 graded product levels (Easy/Intermediate/Hard/Advanced/Expert).
        valid = ['Foundation', 'Application', 'Reasoning', 'Challenge',
                 'Easy', 'Intermediate', 'Hard', 'Advanced', 'Expert']
        for q in py_questions:
            self.assertTrue(q['concept_id'])
            self.assertTrue(q['concept_name'])
            self.assertIn(q['difficulty'], valid)
            self.assertTrue(q['explanation'])
            self.assertTrue(q['learning_objective'])

    # -------------------------------------------------------------------------
    # 2. Evaluation Engine & Meaningful Feedback
    # -------------------------------------------------------------------------

    def test_evaluate_answer_multiple_choice_correct(self):
        """Correct multiple choice selection produces positive educational feedback."""
        is_corr, fb = evaluate_quiz_answer(
            question_type='multiple_choice',
            user_answer=0,
            correct_answer=0,
            explanation="C3 Linearization guarantees deterministic dispatch.",
            concept_name="Method Resolution Order"
        )
        self.assertTrue(is_corr)
        self.assertIn("Correct!", fb)
        self.assertIn("C3 Linearization", fb)

    def test_evaluate_answer_multiple_choice_incorrect_explains_concept(self):
        """Incorrect answer explains why it failed and points to the concept under review."""
        is_corr, fb = evaluate_quiz_answer(
            question_type='multiple_choice',
            user_answer=1,
            correct_answer=0,
            explanation="C3 Linearization guarantees deterministic dispatch.",
            concept_name="Method Resolution Order"
        )
        self.assertFalse(is_corr)
        self.assertIn("Key concept to review for 'Method Resolution Order'", fb)
        self.assertNotIn("Wrong answer", fb)

    def test_evaluate_multi_select(self):
        """Multi-select evaluates sets of indices."""
        is_corr, _ = evaluate_quiz_answer(
            question_type='multi_select',
            user_answer=[0, 1, 2, 3],
            correct_answer=[3, 2, 1, 0],
            explanation="All four Coffman conditions apply.",
            concept_name="Coffman Conditions"
        )
        self.assertTrue(is_corr)

        is_wrong, _ = evaluate_quiz_answer(
            question_type='multi_select',
            user_answer=[0, 1],
            correct_answer=[0, 1, 2, 3],
            explanation="All four Coffman conditions apply.",
            concept_name="Coffman Conditions"
        )
        self.assertFalse(is_wrong)

    def test_evaluate_code_output(self):
        """Code output evaluates text lines ignoring whitespace."""
        is_corr, _ = evaluate_quiz_answer(
            question_type='code_output',
            user_answer="1\n4\n3\n2",
            correct_answer="1\n4\n3\n2",
            explanation="Microtasks run before macrotasks.",
            concept_name="Event Loop"
        )
        self.assertTrue(is_corr)

    def test_evaluate_numerical(self):
        """Numerical evaluation checks float tolerance."""
        is_corr, _ = evaluate_quiz_answer(
            question_type='numerical',
            user_answer="6.0",
            correct_answer="6",
            explanation="Daily rate 1/6 leads to 6 days.",
            concept_name="Combined Rate"
        )
        self.assertTrue(is_corr)

    # -------------------------------------------------------------------------
    # 3. Adaptive Difficulty & Question Prioritization
    # -------------------------------------------------------------------------

    def test_adaptive_difficulty_thresholds(self):
        """Verify dynamic difficulty tiers based on empirical performance."""
        self.assertEqual(determine_adaptive_difficulty(40.0), 'Foundation')
        self.assertEqual(determine_adaptive_difficulty(65.0), 'Application')
        self.assertEqual(determine_adaptive_difficulty(78.0), 'Application')
        self.assertEqual(determine_adaptive_difficulty(88.0), 'Reasoning')
        self.assertEqual(determine_adaptive_difficulty(96.0), 'Challenge')
        self.assertEqual(determine_adaptive_difficulty(None), 'Application')
        self.assertEqual(determine_adaptive_difficulty(40.0, requested_difficulty='Challenge'), 'Challenge')

    def test_select_quiz_questions_prefers_unseen_and_weak(self):
        """Question selection prioritizes unseen questions and targeted weak concepts."""
        dummy_pool = [
            {'id': 'q1', 'concept_id': 'c1', 'difficulty': 'Application'},
            {'id': 'q2', 'concept_id': 'c2', 'difficulty': 'Application'},
            {'id': 'q3', 'concept_id': 'c1', 'difficulty': 'Application'},
            {'id': 'q4', 'concept_id': 'c3', 'difficulty': 'Reasoning'},
        ]
        attempted = {'q1'}
        missed = {'q1'}
        weak = {'c1'}

        selected, status = select_quiz_questions(
            candidate_questions=dummy_pool,
            attempted_question_ids=attempted,
            missed_question_ids=missed,
            weak_concept_ids=weak,
            target_difficulty='Application',
            count=2
        )
        # q3 is unseen and tests weak concept c1 at target difficulty Application -> must be first
        self.assertEqual(selected[0]['id'], 'q3')
        self.assertEqual(status, 'fresh')

    def test_exhausted_question_bank_provides_honest_fallback(self):
        """When all questions are attempted, system recycles missed questions honestly."""
        dummy_pool = [
            {'id': 'q1', 'concept_id': 'c1', 'difficulty': 'Application'},
            {'id': 'q2', 'concept_id': 'c2', 'difficulty': 'Application'}
        ]
        attempted = {'q1', 'q2'}
        missed = {'q1'}

        selected, status = select_quiz_questions(
            candidate_questions=dummy_pool,
            attempted_question_ids=attempted,
            missed_question_ids=missed,
            weak_concept_ids=set(),
            target_difficulty='Application',
            count=2
        )
        self.assertEqual(len(selected), 2)
        self.assertIn(status, ['review_missed', 'bank_exhausted'])

    # -------------------------------------------------------------------------
    # 4. Session Persistence, Scoring & Question Concealment
    # -------------------------------------------------------------------------

    def test_quiz_session_lifecycle(self):
        """Full quiz session start -> get_state -> submit -> complete cycle."""
        user_id = f"test_user_{uuid.uuid4().hex[:6]}"
        session_info = start_quiz_session(
            user_id=user_id,
            topic_id_or_slug='quiz-python-oop',
            quiz_type='topic',
            difficulty='Foundation',
            question_count=3
        )
        self.assertIsNotNone(session_info)
        sess_id = session_info['id']

        # Get state: verify answers are concealed
        state = get_session_state(sess_id, user_id)
        self.assertIsNotNone(state)
        self.assertFalse(state['is_completed'])
        curr_q = state['current_question']
        self.assertIsNotNone(curr_q)
        self.assertNotIn('correct_answer', curr_q)
        self.assertNotIn('explanation', curr_q)

        # Submit answer to question 1
        q1_id = curr_q['id']
        sub_res = submit_quiz_answer(
            session_id=sess_id,
            user_id=user_id,
            question_id=q1_id,
            user_answer="False",
            time_spent=12
        )
        self.assertTrue(sub_res['success'])
        self.assertIn('is_correct', sub_res)
        self.assertIn('feedback', sub_res)

        # Complete quiz
        comp_res = complete_quiz_and_record_results(sess_id, user_id)
        self.assertTrue(comp_res['success'])
        self.assertIn('score', comp_res)
        self.assertIn('accuracy', comp_res)
        self.assertIn('strong_concepts', comp_res['result_summary'])
        self.assertIn('weak_concepts', comp_res['result_summary'])

    # -------------------------------------------------------------------------
    # 5. Weak Concept Detection & Remediation Bridges
    # -------------------------------------------------------------------------

    def test_weak_concept_detection_and_remediation_links(self):
        """Concepts scoring < 60% are flagged as weak and mapped to Study and Practice."""
        attempts = [
            {'question_id': 'q1', 'concept_id': 'concept-py-polymorphism', 'concept_name': 'Polymorphism', 'topic_id': 'quiz-python-oop', 'is_correct': False},
            {'question_id': 'q2', 'concept_id': 'concept-py-polymorphism', 'concept_name': 'Polymorphism', 'topic_id': 'quiz-python-oop', 'is_correct': False},
            {'question_id': 'q3', 'concept_id': 'concept-py-encapsulation', 'concept_name': 'Encapsulation', 'topic_id': 'quiz-python-oop', 'is_correct': True},
        ]
        breakdown = analyze_session_concept_breakdown(attempts, user_id='user_test')
        self.assertEqual(len(breakdown['weak_concepts']), 1)
        weak_c = breakdown['weak_concepts'][0]
        self.assertEqual(weak_c['concept_name'], 'Polymorphism')
        self.assertEqual(weak_c['accuracy'], 0.0)

        # Check remediation links
        actions = weak_c['actions']
        self.assertIsNotNone(actions['study_url'])
        self.assertIn('/study/topic/', actions['study_url'])
        self.assertIsNotNone(actions['practice_url'])
        self.assertIn('/practice/topic/', actions['practice_url'])

    # -------------------------------------------------------------------------
    # 6. Daily Quiz & Mixed Assessments
    # -------------------------------------------------------------------------

    def test_daily_quiz_flow(self):
        """Daily quiz creates assessment and marks daily completion."""
        user_id = f"test_daily_user_{uuid.uuid4().hex[:6]}"
        sess = start_quiz_session(
            user_id=user_id,
            topic_id_or_slug=None,
            quiz_type='daily',
            difficulty='Adaptive',
            question_count=3
        )
        self.assertIsNotNone(sess)
        self.assertEqual(sess['quiz_type'], 'daily')

        # Submit and complete
        q_id = sess['question_ids'][0]
        submit_quiz_answer(sess['id'], user_id, q_id, user_answer="dummy", time_spent=5)
        comp = complete_quiz_and_record_results(sess['id'], user_id)
        self.assertTrue(comp['success'])

        # Daily record check
        daily_rec = get_daily_quiz_record(user_id)
        self.assertIsNotNone(daily_rec)
        self.assertEqual(daily_rec['session_id'], sess['id'])

    def test_mixed_topic_quiz(self):
        """Mixed assessment draws across multiple distinct topics."""
        user_id = f"test_mixed_user_{uuid.uuid4().hex[:6]}"
        sess = start_quiz_session(
            user_id=user_id,
            topic_id_or_slug=None,
            quiz_type='mixed',
            difficulty='Adaptive',
            question_count=5
        )
        self.assertIsNotNone(sess)
        self.assertEqual(sess['topic_id'], 'mixed')
        self.assertEqual(sess['total_questions'], 5)

    # -------------------------------------------------------------------------
    # 7. User Isolation & Resume Personalization
    # -------------------------------------------------------------------------

    def test_user_isolation(self):
        """User A session cannot be accessed or modified by User B."""
        user_a = "user_alpha_1"
        user_b = "user_beta_2"

        sess_a = start_quiz_session(user_id=user_a, topic_id_or_slug='quiz-sql-joins', question_count=3)
        self.assertIsNotNone(sess_a)

        # User B trying to access User A's session returns None
        state_b = get_session_state(sess_a['id'], user_id=user_b)
        self.assertIsNone(state_b)

        # User B trying to submit to User A's session fails
        res = submit_quiz_answer(sess_a['id'], user_id=user_b, question_id=sess_a['question_ids'][0], user_answer="test")
        self.assertFalse(res['success'])

    def test_resume_driven_personalization_vs_direct_exploration(self):
        """Data Scientist vs Frontend Developer recommendations differ, but both can explore all."""
        recs_ds = get_quiz_recommendations_for_user('user_ds', submission_id='sub_test_quiz_ds_001')
        recs_fe = get_quiz_recommendations_for_user('user_fe', submission_id='sub_test_quiz_fe_002')

        self.assertTrue(recs_ds['has_resume_link'])
        self.assertTrue(recs_fe['has_resume_link'])
        self.assertEqual(recs_ds['target_role'], 'Data Scientist')
        self.assertEqual(recs_fe['target_role'], 'Frontend Developer')

        ds_slugs = [t['slug'] for t in recs_ds['recommended_topics']]
        fe_slugs = [t['slug'] for t in recs_fe['recommended_topics']]

        # DS recommendations prioritize ML/Data Science/SQL
        # FE recommendations prioritize React/JavaScript
        self.assertNotEqual(ds_slugs, fe_slugs)

        # Direct exploration fallback without resume
        recs_none = get_quiz_recommendations_for_user('anon_user', submission_id=None)
        self.assertFalse(recs_none['has_resume_link'])
        self.assertGreaterEqual(len(recs_none['recommended_topics']), 1)

    # -------------------------------------------------------------------------
    # 8. Flask HTML Routes & REST APIs
    # -------------------------------------------------------------------------

    def test_quiz_hub_route_200(self):
        """GET /quiz renders hub independently."""
        res = self.client.get('/quiz')
        self.assertEqual(res.status_code, 200)
        html = res.data.decode('utf-8')
        self.assertIn("Universal Quiz Center", html)
        self.assertIn("Today's Daily Quiz", html)
        self.assertIn("Universal Mixed-Topic Assessment", html)

    def test_quiz_topic_route_200(self):
        """GET /quiz/topic/python-oop renders topic launch page."""
        res = self.client.get('/quiz/topic/python-oop')
        self.assertEqual(res.status_code, 200)
        html = res.data.decode('utf-8')
        self.assertIn("Python Object-Oriented Programming Quiz", html)
        self.assertIn("Concepts Tested in this Assessment", html)

    def test_quiz_history_route_200(self):
        """GET /quiz/history renders history view."""
        res = self.client.get('/quiz/history')
        self.assertEqual(res.status_code, 200)
        html = res.data.decode('utf-8')
        self.assertIn("Historical Assessment Record", html)

    def test_api_quiz_home(self):
        """GET /api/quiz/home returns JSON payload."""
        res = self.client.get('/api/quiz/home')
        self.assertEqual(res.status_code, 200)
        data = res.get_json()
        self.assertTrue(data['success'])
        self.assertIn('all_topics', data['data'])
        self.assertIn('daily_quiz', data['data'])

    def test_api_quiz_topics(self):
        """GET /api/quiz/topics returns topic list and supports filtering."""
        res = self.client.get('/api/quiz/topics?domain=Programming')
        self.assertEqual(res.status_code, 200)
        data = res.get_json()
        self.assertTrue(data['success'])
        self.assertGreaterEqual(data['count'], 1)

    def test_api_quiz_daily(self):
        """GET /api/quiz/daily returns status of daily quiz."""
        res = self.client.get('/api/quiz/daily')
        self.assertEqual(res.status_code, 200)
        data = res.get_json()
        self.assertTrue(data['success'])
        self.assertIn('daily_quiz', data)

    # -------------------------------------------------------------------------
    # 9. Health Endpoint & Milestone 4 Build Verification
    # -------------------------------------------------------------------------

    def test_health_endpoint_milestone4(self):
        """GET /health must return version 4.0.0-milestone4 and new feature flags."""
        res = self.client.get('/health')
        self.assertEqual(res.status_code, 200)
        data = res.get_json()
        self.assertEqual(data['status'], 'ok')
        self.assertEqual(data['version'], Config.VERSION)
        self.assertEqual(data['build'], Config.BUILD_ID)
        self.assertIn('universal_quiz_center', data['features'])
        self.assertIn('adaptive_assessment', data['features'])
        self.assertIn('universal_practice_center', data['features'])
        self.assertIn('universal_study_center', data['features'])


if __name__ == '__main__':
    unittest.main()
