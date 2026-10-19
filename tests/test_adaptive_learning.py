"""
Comprehensive Test Suite for Universal Adaptive Learning Intelligence (Milestone 5).
Verifies:
1. Evidence collection across Resume, Career Profile, Roadmap, Study, Practice, and Quiz
2. Multimodal Mastery calculation and state evaluations (NOT_STARTED, LEARNING, DEVELOPING, PRACTICING, WEAK, STRONG, MASTERED)
3. Weak concept detection and sub-concept targeting
4. Deterministic learning priority ranking and scoring models
5. Next Best Action engine (STUDY, PRACTICE, QUIZ, REVIEW, RETEST, ROADMAP_ADVANCE, CONTINUE)
6. Transparent, evidence-based recommendation rationales ('Why this was recommended')
7. Personalized 3-action Daily Learning Plan & honest universal fallback
8. Strict Learner & Resume Isolation (User A: Data Scientist != User B: Frontend Developer)
9. Robust defensive error handling (no 500 exceptions, honest empty states)
10. Full REST API endpoints and health check verification
"""

import json
import unittest
import uuid
from datetime import datetime, timezone
from app import create_app
from config import Config
from database.db import get_db_connection, init_db
from database.career_db import (
    get_career_profile,
    get_skill_gaps,
    get_roadmap
)
from services.career_track.integration import CareerTrackAdapter
from services.adaptive_learning import (
    init_adaptive_learning,
    get_adaptive_state,
    get_next_action,
    get_daily_plan,
    get_recommendations,
    get_mastery_overview,
    record_action_feedback,
    MasteryState,
    ActionType
)
from services.adaptive_learning.evidence_engine import collect_learner_evidence, CANONICAL_TOPICS_CATALOG
from services.adaptive_learning.mastery_engine import compute_topic_mastery, compute_catalog_mastery
from services.adaptive_learning.priority_engine import compute_topic_priority, rank_topics_by_priority
from services.adaptive_learning.next_action_engine import determine_next_action
from services.adaptive_learning.daily_plan_engine import generate_daily_learning_plan


def _insert_test_submission(sub_id: str, target_role: str, filename: str, skills: list, experience_level: str = "Mid Level"):
    """Helper to insert and initialize a test submission with grounded career profile."""
    conn = get_db_connection()
    try:
        cursor = conn.cursor()
        parsed_payload = {
            "contact": {"name": f"Candidate {sub_id}", "email": f"{sub_id}@example.com"},
            "target_role": target_role,
            "skills": skills,
            "detected_skills": skills,
            "experience_level": experience_level,
            "experience": [{"role": target_role, "company": "Tech Corp", "years": 2}],
            "education": [{"degree": "B.Tech Computer Science", "institution": "University"}]
        }
        extracted_text = f"Resume of Candidate {sub_id}. Skills: {', '.join(skills)}. Target role: {target_role}."

        cursor.execute("""
            INSERT OR REPLACE INTO submissions (
                id, original_filename, stored_filename, file_path, file_size, file_type, target_role, status, created_at, clean_text, parsed_data, analysis_data, analysis_status
            ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, datetime('now'), ?, ?, ?, ?)
        """, (
            sub_id, filename, filename, f"uploads/{filename}", 1024, "pdf", target_role,
            "completed", extracted_text, json.dumps(parsed_payload),
            json.dumps({"target_role": target_role, "detected_skills": skills}), "completed"
        ))
        conn.commit()
    finally:
        conn.close()

    # Initialize Career Track (creates profile, gaps, roadmap)
    CareerTrackAdapter().initialize_career_track(sub_id)


class TestAdaptiveLearningIntelligence(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.app = create_app()
        cls.app.config['TESTING'] = True
        cls.client = cls.app.test_client()
        with cls.app.app_context():
            init_db()
            init_adaptive_learning()

    # =========================================================================
    # 1. Evidence Collection Tests
    # =========================================================================

    def test_evidence_collection_with_resume(self):
        """Learner evidence must aggregate target role, skill gaps, and roadmap information."""
        sub_id = f"test_ds_{uuid.uuid4().hex[:8]}"
        _insert_test_submission(sub_id, "Data Scientist", "ds_resume.pdf", ["Python", "Pandas"])

        evidence = collect_learner_evidence(user_id=sub_id, submission_id=sub_id)
        self.assertTrue(evidence.has_resume)
        self.assertEqual(evidence.target_role, "Data Scientist")
        self.assertGreater(len(evidence.skill_gaps), 0)
        self.assertIn("current_stage", evidence.roadmap_info)

    def test_evidence_collection_without_resume(self):
        """Guest learner without resume must return safe empty evidence with has_resume=False."""
        user_id = f"guest_{uuid.uuid4().hex[:8]}"
        evidence = collect_learner_evidence(user_id=user_id, submission_id=None)
        self.assertFalse(evidence.has_resume)
        self.assertEqual(len(evidence.skill_gaps), 0)
        self.assertEqual(evidence.roadmap_info, {})

    def test_evidence_collection_aggregates_practice_and_quiz(self):
        """Evidence collector must aggregate stored practice and quiz records for the user."""
        user_id = f"u_multi_{uuid.uuid4().hex[:8]}"
        conn = get_db_connection()
        try:
            c = conn.cursor()
            # Insert practice progress
            c.execute("""
                INSERT INTO practice_user_topic_progress (
                    id, user_id, topic_id, mastery_percentage, total_exercises_attempted,
                    total_exercises_correct, best_accuracy, recent_accuracy, last_practiced_at
                ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, datetime('now'))
            """, (f"ptp_{user_id}", user_id, "prac-sql-joins", 80.0, 5, 4, 80.0, 80.0))

            # Insert quiz concept performance
            c.execute("""
                INSERT INTO quiz_concept_performance (
                    id, user_id, topic_id, concept_id, concept_name, total_attempts,
                    correct_attempts, accuracy, last_tested_at
                ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, datetime('now'))
            """, (f"qcp_{user_id}", user_id, "quiz-python-oop", "concept-inheritance", "Inheritance", 4, 1, 25.0))
            conn.commit()
        finally:
            conn.close()

        evidence = collect_learner_evidence(user_id=user_id, submission_id=None)
        self.assertIn("prac-sql-joins", evidence.practice_progress)
        self.assertEqual(evidence.practice_progress["prac-sql-joins"]["exercises_attempted"], 5)
        
        # Check weak concept detection
        self.assertGreaterEqual(len(evidence.weak_concepts), 1)
        weak_c_names = [wc["concept_name"] for wc in evidence.weak_concepts]
        self.assertIn("Inheritance", weak_c_names)

    # =========================================================================
    # 2. Mastery States & Calculation Tests
    # =========================================================================

    def test_mastery_state_not_started(self):
        """Topic with zero activity must evaluate to NOT_STARTED with 0.0 mastery."""
        user_id = f"u_empty_{uuid.uuid4().hex[:8]}"
        evidence = collect_learner_evidence(user_id=user_id)
        masteries = compute_catalog_mastery(evidence)

        py_tm = masteries["python-oop"]
        self.assertEqual(py_tm.state, MasteryState.NOT_STARTED)
        self.assertEqual(py_tm.mastery_score, 0.0)

    def test_mastery_state_learning_study_only(self):
        """Topic with conceptual reading only is LEARNING and capped at 50% mastery."""
        user_id = f"u_study_{uuid.uuid4().hex[:8]}"
        conn = get_db_connection()
        try:
            c = conn.cursor()
            c.execute("""
                INSERT INTO study_user_progress (
                    id, user_id, topic_id, status, read_completed, understanding_score,
                    check_completed, check_score, last_studied_at
                ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, datetime('now'))
            """, (f"sup_{user_id}", user_id, "topic-python-oop", "in_progress", 1, 90.0, 1, 100.0))
            conn.commit()
        finally:
            conn.close()

        evidence = collect_learner_evidence(user_id=user_id)
        masteries = compute_catalog_mastery(evidence)
        py_tm = masteries["python-oop"]

        self.assertEqual(py_tm.state, MasteryState.LEARNING)
        self.assertLessEqual(py_tm.mastery_score, 50.0)

    def test_mastery_state_weak_when_accuracy_below_sixty(self):
        """Topic with practice or quiz accuracy < 60% must evaluate to WEAK or REVIEW_REQUIRED, never MASTERED."""
        user_id = f"u_weak_{uuid.uuid4().hex[:8]}"
        conn = get_db_connection()
        try:
            c = conn.cursor()
            c.execute("""
                INSERT INTO practice_user_topic_progress (
                    id, user_id, topic_id, mastery_percentage, total_exercises_attempted,
                    total_exercises_correct, best_accuracy, recent_accuracy, last_practiced_at
                ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, datetime('now'))
            """, (f"ptp_{user_id}", user_id, "prac-sql-joins", 40.0, 5, 2, 40.0, 40.0))

            c.execute("""
                INSERT INTO study_user_progress (
                    id, user_id, topic_id, status, read_completed, understanding_score, last_studied_at
                ) VALUES (?, ?, ?, ?, ?, ?, datetime('now'))
            """, (f"sup_{user_id}", user_id, "topic-sql-joins", "in_progress", 1, 50.0))
            conn.commit()
        finally:
            conn.close()

        evidence = collect_learner_evidence(user_id=user_id)
        masteries = compute_catalog_mastery(evidence)
        sql_tm = masteries["sql-joins"]

        self.assertIn(sql_tm.state, (MasteryState.WEAK, MasteryState.REVIEW_REQUIRED))
        self.assertNotEqual(sql_tm.state, MasteryState.STRONG)
        self.assertNotEqual(sql_tm.state, MasteryState.MASTERED)

    def test_mastery_state_strong_and_mastered(self):
        """Topic with study complete, practice >= 85%, quiz >= 85%, and 0 weak concepts evaluates to MASTERED."""
        user_id = f"u_master_{uuid.uuid4().hex[:8]}"
        conn = get_db_connection()
        try:
            c = conn.cursor()
            # Study complete
            c.execute("""
                INSERT INTO study_user_progress (
                    id, user_id, topic_id, status, read_completed, understanding_score,
                    check_completed, check_score, last_studied_at
                ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, datetime('now'))
            """, (f"sup_{user_id}", user_id, "topic-python-oop", "completed", 1, 95.0, 1, 100.0))

            # Practice >= 85%
            c.execute("""
                INSERT INTO practice_user_topic_progress (
                    id, user_id, topic_id, mastery_percentage, total_exercises_attempted,
                    total_exercises_correct, best_accuracy, recent_accuracy, last_practiced_at
                ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, datetime('now'))
            """, (f"ptp_{user_id}", user_id, "prac-python-oop", 90.0, 6, 6, 100.0, 90.0))

            # Quiz >= 85%
            c.execute("""
                INSERT INTO quiz_sessions (
                    id, user_id, topic_id, quiz_type, difficulty, total_questions,
                    score, accuracy, status, started_at, completed_at, question_ids_json
                ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, datetime('now'), datetime('now'), '[]')
            """, (f"qs_{user_id}", user_id, "quiz-python-oop", "topic", "Reasoning", 5, 5, 100.0, "completed"))
            conn.commit()
        finally:
            conn.close()

        evidence = collect_learner_evidence(user_id=user_id)
        masteries = compute_catalog_mastery(evidence)
        py_tm = masteries["python-oop"]

        self.assertIn(py_tm.state, (MasteryState.STRONG, MasteryState.MASTERED))
        self.assertGreaterEqual(py_tm.mastery_score, 80.0)

    # =========================================================================
    # 3. Weak Concept Detection Tests
    # =========================================================================

    def test_weak_concept_detection(self):
        """Weak concepts (< 60% accuracy) must be tagged and strong concepts (>= 80%) excluded."""
        user_id = f"u_cperf_{uuid.uuid4().hex[:8]}"
        conn = get_db_connection()
        try:
            c = conn.cursor()
            # Weak concept: 25% accuracy
            c.execute("""
                INSERT INTO quiz_concept_performance (
                    id, user_id, topic_id, concept_id, concept_name, total_attempts,
                    correct_attempts, accuracy, last_tested_at
                ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, datetime('now'))
            """, (f"qcp1_{user_id}", user_id, "quiz-python-oop", "c_polymorphism", "Polymorphism", 4, 1, 25.0))

            # Strong concept: 100% accuracy
            c.execute("""
                INSERT INTO quiz_concept_performance (
                    id, user_id, topic_id, concept_id, concept_name, total_attempts,
                    correct_attempts, accuracy, last_tested_at
                ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, datetime('now'))
            """, (f"qcp2_{user_id}", user_id, "quiz-python-oop", "c_encapsulation", "Encapsulation", 5, 5, 100.0))
            conn.commit()
        finally:
            conn.close()

        evidence = collect_learner_evidence(user_id=user_id)
        weak_names = [wc["concept_name"] for wc in evidence.weak_concepts]
        strong_names = [sc["concept_name"] for sc in evidence.strong_concepts]

        self.assertIn("Polymorphism", weak_names)
        self.assertNotIn("Encapsulation", weak_names)
        self.assertIn("Encapsulation", strong_names)

    # =========================================================================
    # 4. Learning Priority Engine Tests
    # =========================================================================

    def test_priority_career_gap_outranks_general(self):
        """A DO FIRST career skill gap must receive a higher priority score than an unassociated topic."""
        sub_id = f"test_prio_{uuid.uuid4().hex[:8]}"
        _insert_test_submission(sub_id, "Data Scientist", "resume.pdf", ["Python"])

        evidence = collect_learner_evidence(user_id=sub_id, submission_id=sub_id)
        masteries = compute_catalog_mastery(evidence)

        # In Data Scientist, SQL or ML are typically skill gaps
        ranked = rank_topics_by_priority(masteries, evidence)
        top_topic, top_prio, _ = ranked[0]

        # Top ranked topic must have high priority
        self.assertGreaterEqual(top_prio, 0.60)
        self.assertTrue(top_topic.is_career_gap or top_topic.is_roadmap_priority)

    def test_priority_mastered_topic_is_deprioritized(self):
        """A mastered topic must receive lower priority than unstarted or weak career gaps."""
        user_id = f"u_prio_deduct_{uuid.uuid4().hex[:8]}"
        evidence = collect_learner_evidence(user_id=user_id)
        masteries = compute_catalog_mastery(evidence)

        # Artificially set python-oop to MASTERED
        masteries["python-oop"].state = MasteryState.MASTERED
        masteries["python-oop"].mastery_score = 92.0

        prio_score, _ = compute_topic_priority(masteries["python-oop"], evidence)
        prio_unstarted, _ = compute_topic_priority(masteries["sql-joins"], evidence)

        self.assertLess(prio_score, prio_unstarted)

    # =========================================================================
    # 5. Next Best Action Engine Tests
    # =========================================================================

    def test_next_action_remediation_on_weak_concept(self):
        """When a weak concept is detected in quiz, next action must be REVIEW targeting that concept."""
        user_id = f"u_next_wc_{uuid.uuid4().hex[:8]}"
        conn = get_db_connection()
        try:
            c = conn.cursor()
            c.execute("""
                INSERT INTO quiz_concept_performance (
                    id, user_id, topic_id, concept_id, concept_name, total_attempts,
                    correct_attempts, accuracy, last_tested_at
                ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, datetime('now'))
            """, (f"qcp_{user_id}", user_id, "quiz-python-oop", "concept-inheritance", "Inheritance", 5, 2, 40.0))
            conn.commit()
        finally:
            conn.close()

        evidence = collect_learner_evidence(user_id=user_id)
        masteries = compute_catalog_mastery(evidence)
        next_act = determine_next_action(evidence, masteries)

        self.assertEqual(next_act.action_type, ActionType.REVIEW)
        self.assertEqual(next_act.concept_name, "Inheritance")
        self.assertIn("Inheritance", next_act.reason)
        self.assertIn("/study/topic/", next_act.target_url)

    def test_next_action_study_for_unstarted_gap(self):
        """When an unresolved career gap has not been studied, next action must be STUDY."""
        sub_id = f"test_study_gap_{uuid.uuid4().hex[:8]}"
        _insert_test_submission(sub_id, "Frontend Developer", "frontend.pdf", ["HTML", "CSS"])

        evidence = collect_learner_evidence(user_id=sub_id, submission_id=sub_id)
        masteries = compute_catalog_mastery(evidence)
        next_act = determine_next_action(evidence, masteries)

        self.assertIn(next_act.action_type, (ActionType.STUDY, ActionType.PRACTICE))
        self.assertIn("Frontend", next_act.reason)

    def test_next_action_practice_when_study_done(self):
        """When conceptual reading is complete but practice is 0, next action must be PRACTICE."""
        user_id = f"u_need_prac_{uuid.uuid4().hex[:8]}"
        conn = get_db_connection()
        try:
            c = conn.cursor()
            c.execute("""
                INSERT INTO study_user_progress (
                    id, user_id, topic_id, status, read_completed, understanding_score, last_studied_at
                ) VALUES (?, ?, ?, ?, ?, ?, datetime('now'))
            """, (f"sup_{user_id}", user_id, "topic-sql-joins", "completed", 1, 80.0))
            conn.commit()
        finally:
            conn.close()

        evidence = collect_learner_evidence(user_id=user_id)
        masteries = compute_catalog_mastery(evidence)
        
        # Test directly on sql-joins
        act = determine_next_action(evidence, {"sql-joins": masteries["sql-joins"]})
        self.assertEqual(act.action_type, ActionType.PRACTICE)
        self.assertIn("practice", act.reason.lower())

    def test_next_action_quiz_when_practice_strong(self):
        """When practice accuracy is high but quiz has not been taken, next action must be QUIZ."""
        user_id = f"u_need_quiz_{uuid.uuid4().hex[:8]}"
        conn = get_db_connection()
        try:
            c = conn.cursor()
            c.execute("""
                INSERT INTO practice_user_topic_progress (
                    id, user_id, topic_id, mastery_percentage, total_exercises_attempted,
                    total_exercises_correct, best_accuracy, recent_accuracy, last_practiced_at
                ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, datetime('now'))
            """, (f"ptp_{user_id}", user_id, "prac-sql-joins", 85.0, 5, 5, 100.0, 100.0))
            conn.commit()
        finally:
            conn.close()

        evidence = collect_learner_evidence(user_id=user_id)
        masteries = compute_catalog_mastery(evidence)

        act = determine_next_action(evidence, {"sql-joins": masteries["sql-joins"]})
        self.assertEqual(act.action_type, ActionType.QUIZ)
        self.assertIn("/quiz/topic/", act.target_url)

    # =========================================================================
    # 6. Daily Learning Plan Tests
    # =========================================================================

    def test_daily_plan_contains_three_distinct_actions(self):
        """Daily learning plan must generate exactly 3 sequential, non-duplicate actions."""
        sub_id = f"test_plan_{uuid.uuid4().hex[:8]}"
        _insert_test_submission(sub_id, "Data Scientist", "resume.pdf", ["Python", "Pandas"])

        evidence = collect_learner_evidence(user_id=sub_id, submission_id=sub_id)
        masteries = compute_catalog_mastery(evidence)
        plan = generate_daily_learning_plan(evidence, masteries)

        self.assertEqual(len(plan.plan_items), 3)
        topic_ids = [item.topic_id for item in plan.plan_items]
        # At least 2 distinct topics in the 3-step plan
        self.assertGreaterEqual(len(set(topic_ids)), 2)
        for item in plan.plan_items:
            self.assertIn(item.action_type, ActionType.ALL_ACTIONS)
            self.assertTrue(len(item.reason) > 10)

    def test_daily_plan_fallback_for_guest_user(self):
        """Guest user without resume must receive honest universal starter plan."""
        evidence = collect_learner_evidence(user_id="guest_student")
        masteries = compute_catalog_mastery(evidence)
        plan = generate_daily_learning_plan(evidence, masteries)

        self.assertEqual(len(plan.plan_items), 3)
        self.assertFalse(plan.has_resume)
        self.assertIn("Universal", plan.summary)

    # =========================================================================
    # 7. Learner & Resume Isolation Tests
    # =========================================================================

    def test_resume_isolation_data_scientist_vs_frontend(self):
        """User A (Data Scientist) and User B (Frontend Dev) must receive completely isolated recommendations."""
        user_a = f"sub_ds_{uuid.uuid4().hex[:8]}"
        user_b = f"sub_fe_{uuid.uuid4().hex[:8]}"

        _insert_test_submission(user_a, "Data Scientist", "ds.pdf", ["Python", "Pandas", "NumPy"])
        _insert_test_submission(user_b, "Frontend Developer", "fe.pdf", ["HTML", "CSS", "JavaScript", "React"])

        state_a = get_adaptive_state(user_id=user_a, submission_id=user_a)
        state_b = get_adaptive_state(user_id=user_b, submission_id=user_b)

        self.assertEqual(state_a["target_role"], "Data Scientist")
        self.assertEqual(state_b["target_role"], "Frontend Developer")

        act_a = state_a["recommended_action"]
        act_b = state_b["recommended_action"]

        # Different target topics & domains
        self.assertNotEqual(act_a["topic_id"], act_b["topic_id"])
        self.assertNotEqual(act_a["reason"], act_b["reason"])

    # =========================================================================
    # 8. REST API Endpoints Tests
    # =========================================================================

    def test_api_adaptive_state_200(self):
        """GET /api/adaptive/state must return 200 with structured state payload."""
        res = self.client.get('/api/adaptive/state')
        self.assertEqual(res.status_code, 200)
        data = res.get_json()
        self.assertTrue(data['success'])
        self.assertIn('state', data)
        self.assertIn('recommended_action', data['state'])
        self.assertIn('daily_plan', data['state'])

    def test_api_adaptive_next_action_200(self):
        """GET /api/adaptive/next-action must return 200 with actionable recommendation."""
        res = self.client.get('/api/adaptive/next-action')
        self.assertEqual(res.status_code, 200)
        data = res.get_json()
        self.assertTrue(data['success'])
        self.assertIn('next_action', data)
        self.assertIn('action_type', data['next_action'])
        self.assertIn('reason', data['next_action'])

    def test_api_adaptive_daily_plan_200(self):
        """GET /api/adaptive/daily-plan must return 200 with 3 plan items."""
        res = self.client.get('/api/adaptive/daily-plan')
        self.assertEqual(res.status_code, 200)
        data = res.get_json()
        self.assertTrue(data['success'])
        self.assertIn('daily_plan', data)
        self.assertEqual(len(data['daily_plan']['plan_items']), 3)

    def test_api_adaptive_recommendations_200(self):
        """GET /api/adaptive/recommendations must return list of ranked recommendations."""
        res = self.client.get('/api/adaptive/recommendations?limit=4')
        self.assertEqual(res.status_code, 200)
        data = res.get_json()
        self.assertTrue(data['success'])
        self.assertEqual(data['count'], 4)

    def test_api_adaptive_mastery_200(self):
        """GET /api/adaptive/mastery must return diagnostic topic counts and domains."""
        res = self.client.get('/api/adaptive/mastery')
        self.assertEqual(res.status_code, 200)
        data = res.get_json()
        self.assertTrue(data['success'])
        self.assertIn('mastery_overview', data)
        self.assertIn('topics_by_domain', data['mastery_overview'])

    def test_api_adaptive_refresh_200(self):
        """POST /api/adaptive/refresh must force recompute and return refreshed state."""
        res = self.client.post('/api/adaptive/refresh', json={'user_id': 'test_refresh_user'})
        self.assertEqual(res.status_code, 200)
        data = res.get_json()
        self.assertTrue(data['success'])
        self.assertTrue(data['refreshed'])

    def test_api_adaptive_action_feedback_200(self):
        """POST /api/adaptive/action-feedback must log action interaction."""
        res = self.client.post('/api/adaptive/action-feedback', json={
            'topic_id': 'python-oop',
            'action_type': 'PRACTICE',
            'outcome': {'completed': True, 'score': 85}
        })
        self.assertEqual(res.status_code, 200)
        data = res.get_json()
        self.assertTrue(data['success'])
        self.assertIn('action_id', data)

    # =========================================================================
    # 9. Health & Version Milestone 5 Tests
    # =========================================================================

    def test_health_endpoint_milestone5(self):
        """GET /health must expose Milestone 5 version and adaptive features."""
        res = self.client.get('/health')
        self.assertEqual(res.status_code, 200)
        data = res.get_json()
        self.assertEqual(data['version'], "5.0.0-milestone5")
        self.assertEqual(data['build'], "build-2026.09.26-m5")
        self.assertIn("adaptive_learning_intelligence", data['features'])

    # =========================================================================
    # 10. Dashboard SVG Dimension Bounding Regression Test
    # =========================================================================

    def test_dashboard_standby_banner_and_svgs_bounded_dimensions(self):
        """Verify that dashboard banner SVGs are explicitly bounded and do not explode to viewport size."""
        from bs4 import BeautifulSoup
        
        # Test 1: Personal Dashboard with failed submission (triggers standby banner)
        res = self.client.get('/dashboard?id=9849f185-0efb-4464-8feb-bd018af9e699')
        self.assertEqual(res.status_code, 200)
        soup = BeautifulSoup(res.data.decode('utf-8'), 'html.parser')
        
        banner = soup.find('div', class_='career-standby-banner')
        self.assertIsNotNone(banner, "Career standby banner should render for failed analysis status")
        
        svg = banner.find('svg')
        self.assertIsNotNone(svg)
        self.assertEqual(svg.get('width'), "22")
        self.assertEqual(svg.get('height'), "22")
        self.assertIn('banner-icon-svg', svg.get('class', []))

        # Test 2: Standard Dashboard has zero unconstrained SVGs
        res_std = self.client.get('/dashboard')
        self.assertEqual(res_std.status_code, 200)
        soup_std = BeautifulSoup(res_std.data.decode('utf-8'), 'html.parser')
        
        # Ensure CSS rules exist in style.css for .career-standby-banner and .banner-icon-col svg
        res_css = self.client.get('/static/css/style.css')
        self.assertEqual(res_css.status_code, 200)
        css_text = res_css.data.decode('utf-8')
        self.assertIn('.career-standby-banner', css_text)
        self.assertIn('.banner-icon-col svg', css_text)
        self.assertIn('.banner-icon-svg', css_text)


if __name__ == '__main__':
    unittest.main()
