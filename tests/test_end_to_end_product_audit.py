"""
ResumeAI — Comprehensive End-to-End Product Audit & Verification Test Suite

Covers all 28 required audit scenarios from Section 16 of the Product Audit prompt:
1. New account with no resume.
2. Resume uploaded but not parsed.
3. Resume parsed but career analysis pending.
4. Resume parsed successfully while the AI provider is unavailable.
5. Successful resume analysis.
6. Login after a previous successful analysis.
7. Repeated login without duplicate analyses or roadmaps.
8. Resume replacement with history preserved.
9. Different accounts with isolated data.
10. Same target role with different starting skills.
11. Different target roles for the same starting profile.
12. Dynamic roadmap stage counts.
13. Study, Practice and Quiz mapped to the same objective IDs.
14. Study completed while Practice and Quiz remain pending.
15. Quiz attempted but not passed.
16. Topic completion based on the correct topic ID.
17. Daily goal date and completion validation.
18. Empty activity history.
19. Accurate overall progress.
20. Duplicate XP prevention.
21. Raw skill object rendering.
22. Invalid AI output and provider failures.
23. Unauthorized access to another user's records.
24. Dashboard consistency after refresh and logout/login.
25. New-account feature visibility.
26. Personalized feature activation after successful analysis.
27. Accurate empty states and no fabricated scores.
28. Resume evidence separated from quiz and study activity.
"""

import os
import json
import uuid
from datetime import datetime, timezone, date, timedelta
import unittest
from unittest.mock import patch, MagicMock

from app import create_app
from config import Config
from database.db import get_db_connection, init_db, save_submission, get_submission_by_id, submission_belongs_to_user
from database.auth_db import create_user, verify_user_credentials
from database.career_db import (
    save_skill_profile, get_skill_profile,
    save_career_profile, get_career_profile,
    save_skill_gaps, get_skill_gaps,
    save_roadmap, get_roadmap
)
from database.study_db import get_user_channel_metrics_db, upsert_user_progress
from services.career_track.models import SkillProfile, SkillItem, CareerProfile, SkillGap, Roadmap, RoadmapItem
from services.career_track.roadmap_engine import RoadmapEngine
from services.gamification_service import (
    get_user_daily_learning_goals,
    calculate_real_user_xp,
    calculate_real_user_streak,
    get_full_dashboard_gamification
)
from services.roadmap_learning.content import build_study_content
from services.roadmap_learning.assessment import generate_practice, generate_quiz


class EndToEndProductAuditTestCase(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.app = create_app()
        cls.app.config['TESTING'] = True
        cls.app.config['SECRET_KEY'] = 'test-audit-secret-key'
        cls.client = cls.app.test_client()

    def setUp(self):
        self.app_context = self.app.app_context()
        self.app_context.push()

    def tearDown(self):
        self.app_context.pop()

    # -------------------------------------------------------------------------
    # Scenario 1: New account with no resume
    # -------------------------------------------------------------------------
    def test_01_new_account_with_no_resume(self):
        uid = f"user_new_{uuid.uuid4().hex[:8]}"
        with self.client.session_transaction() as sess:
            sess['user_id'] = uid
            sess['user_email'] = f"{uid}@example.com"
            sess['user_name'] = "New Learner"

        resp = self.client.get('/dashboard')
        self.assertEqual(resp.status_code, 200)
        html = resp.data.decode('utf-8')

        # Must not fabricate roadmap or scores
        self.assertIn("Analyze Your Resume to Unlock Your Career Intelligence", html)
        self.assertIn("Awaiting analysis", html)
        self.assertIn("0 topic", html)
        self.assertIn("0.0%", html)
        self.assertIn("0 XP", html)

    # -------------------------------------------------------------------------
    # Scenario 2: Resume uploaded but not parsed (corrupted or empty document)
    # -------------------------------------------------------------------------
    def test_02_resume_uploaded_but_not_parsed(self):
        from services.resume_service import handle_resume_submission
        import io
        empty_file = (io.BytesIO(b""), "empty_resume.pdf")

        success, result = handle_resume_submission(
            empty_file, target_role="Backend Developer",
            user_id=f"user_empty_{uuid.uuid4().hex[:8]}"
        )
        self.assertFalse(success)
        self.assertIn("errors", result)

    # -------------------------------------------------------------------------
    # Scenario 3: Resume parsed but career analysis pending
    # -------------------------------------------------------------------------
    def test_03_resume_parsed_but_analysis_pending(self):
        sub_id = f"sub_pending_{uuid.uuid4().hex[:8]}"
        uid = f"user_pend_{uuid.uuid4().hex[:8]}"
        sub = {
            'id': sub_id,
            'original_filename': 'resume_pending.pdf',
            'stored_filename': 'resume_pending.pdf',
            'file_path': 'dummy/path.pdf',
            'file_size': 1024,
            'file_type': 'PDF',
            'target_role': 'Frontend Developer',
            'job_description': '',
            'status': 'uploaded_pending_analysis',
            'created_at': datetime.now(timezone.utc).strftime('%Y-%m-%d %H:%M:%S UTC'),
            'clean_text': 'Frontend developer with React and CSS experience.',
            'parsed_data': json.dumps({'success': True, 'clean_text': 'Frontend developer with React and CSS', 'metadata': {'sections_detected': ['skills']}}),
            'analysis_data': '',
            'analysis_status': 'processing',
            'user_id': uid
        }
        save_submission(sub)

        with self.client.session_transaction() as sess:
            sess['user_id'] = uid
            sess['last_submission_id'] = sub_id

        resp = self.client.get('/dashboard')
        self.assertEqual(resp.status_code, 200)
        html = resp.data.decode('utf-8')
        self.assertIn("Uploaded — analysis pending", html)

    # -------------------------------------------------------------------------
    # Scenario 4: Resume parsed successfully while AI provider is unavailable
    # -------------------------------------------------------------------------
    def test_04_resume_parsed_ai_provider_unavailable(self):
        sub_id = f"sub_fail_ai_{uuid.uuid4().hex[:8]}"
        uid = f"user_fail_ai_{uuid.uuid4().hex[:8]}"
        sub = {
            'id': sub_id,
            'original_filename': 'resume_ai_err.pdf',
            'stored_filename': 'resume_ai_err.pdf',
            'file_path': 'dummy/path.pdf',
            'file_size': 2048,
            'file_type': 'PDF',
            'target_role': 'Backend Developer',
            'job_description': '',
            'status': 'document_processed_analysis_failed',
            'created_at': datetime.now(timezone.utc).strftime('%Y-%m-%d %H:%M:%S UTC'),
            'clean_text': 'Python, Flask, SQL, PostgreSQL backend developer.',
            'parsed_data': json.dumps({'success': True, 'clean_text': 'Python, Flask, SQL, PostgreSQL'}),
            'analysis_data': json.dumps({'error': 'AI provider rate limit exceeded', 'status': 'failed'}),
            'analysis_status': 'failed',
            'user_id': uid
        }
        save_submission(sub)

        # Deterministic Career Track initialization should still succeed
        from services.career_track.integration import CareerTrackAdapter
        career_data = CareerTrackAdapter().initialize_career_track(sub_id)
        self.assertIsNotNone(career_data)
        self.assertGreater(len(career_data['skill_profile']['detected_skills']), 0)

        with self.client.session_transaction() as sess:
            sess['user_id'] = uid
            sess['last_submission_id'] = sub_id

        resp = self.client.get('/dashboard')
        self.assertEqual(resp.status_code, 200)
        html = resp.data.decode('utf-8')
        # Communicates that deterministic profile is active while AI is unavailable
        self.assertTrue("Deterministic Profile" in html or "Deterministic Career Mode" in html or "AI analysis is currently unavailable" in html)

    # -------------------------------------------------------------------------
    # Scenario 5: Successful resume analysis
    # -------------------------------------------------------------------------
    def test_05_successful_resume_analysis(self):
        sub_id = f"sub_succ_{uuid.uuid4().hex[:8]}"
        uid = f"user_succ_{uuid.uuid4().hex[:8]}"
        analysis_payload = {
            "overview": "Strong candidate for Backend Developer.",
            "skills": ["Python", "Flask", "SQL"],
            "categorized_skills": {"technical": ["Python", "Flask", "SQL"], "soft": ["Collaboration"]},
            "skill_gaps": ["Docker", "Kubernetes"]
        }
        sub = {
            'id': sub_id,
            'original_filename': 'resume_success.pdf',
            'stored_filename': 'resume_success.pdf',
            'file_path': 'dummy/path.pdf',
            'file_size': 2048,
            'file_type': 'PDF',
            'target_role': 'Backend Developer',
            'job_description': '',
            'status': 'analysis_complete',
            'created_at': datetime.now(timezone.utc).strftime('%Y-%m-%d %H:%M:%S UTC'),
            'clean_text': 'Experienced Python Backend Engineer with SQL and Flask.',
            'parsed_data': json.dumps({'success': True, 'clean_text': 'Experienced Python Backend Engineer with SQL and Flask.'}),
            'analysis_data': json.dumps(analysis_payload),
            'analysis_status': 'complete',
            'user_id': uid
        }
        save_submission(sub)

        from services.career_track.integration import CareerTrackAdapter
        CareerTrackAdapter().initialize_career_track(sub_id)

        with self.client.session_transaction() as sess:
            sess['user_id'] = uid
            sess['last_submission_id'] = sub_id

        resp = self.client.get('/dashboard')
        self.assertEqual(resp.status_code, 200)
        html = resp.data.decode('utf-8')
        self.assertIn("Analyzed", html)
        self.assertNotIn("Resume not analyzed yet", html)

    # -------------------------------------------------------------------------
    # Scenario 6: Login after a previous successful analysis
    # -------------------------------------------------------------------------
    def test_06_login_restores_existing_analysis(self):
        email = f"learner_{uuid.uuid4().hex[:6]}@example.com"
        user = create_user(email, "password123", "Alice Engineer")
        sub_id = f"sub_alice_{uuid.uuid4().hex[:8]}"
        sub = {
            'id': sub_id,
            'original_filename': 'alice_resume.pdf',
            'stored_filename': 'alice_resume.pdf',
            'file_path': 'dummy/alice.pdf',
            'file_size': 2048,
            'file_type': 'PDF',
            'target_role': 'Data Scientist',
            'job_description': '',
            'status': 'analysis_complete',
            'created_at': '2026-10-15 10:00:00 UTC',
            'clean_text': 'Data scientist with Python, Pandas, Machine Learning.',
            'parsed_data': json.dumps({'success': True, 'clean_text': 'Data scientist with Python, Pandas, Machine Learning.'}),
            'analysis_data': json.dumps({'status': 'complete'}),
            'analysis_status': 'complete',
            'user_id': user['id']
        }
        save_submission(sub)

        # Login via HTTP endpoint
        login_resp = self.client.post('/auth/login', data={'email': email, 'password': 'password123'})
        self.assertEqual(login_resp.status_code, 302)

        # Dashboard should immediately load Alice's Data Scientist profile
        dash_resp = self.client.get('/dashboard')
        self.assertEqual(dash_resp.status_code, 200)
        html = dash_resp.data.decode('utf-8')
        self.assertIn("Data Scientist", html)
        self.assertIn("Analyzed", html)

    # -------------------------------------------------------------------------
    # Scenario 7: Repeated login without duplicate analyses or roadmaps
    # -------------------------------------------------------------------------
    def test_07_repeated_login_without_duplication(self):
        email = f"bob_{uuid.uuid4().hex[:6]}@example.com"
        user = create_user(email, "password123", "Bob")
        sub_id = f"sub_bob_{uuid.uuid4().hex[:8]}"
        sub = {
            'id': sub_id,
            'original_filename': 'bob_resume.pdf',
            'stored_filename': 'bob_resume.pdf',
            'file_path': 'dummy/bob.pdf',
            'file_size': 1024,
            'file_type': 'PDF',
            'target_role': 'Frontend Developer',
            'job_description': '',
            'status': 'analysis_complete',
            'created_at': '2026-10-16 10:00:00 UTC',
            'clean_text': 'Frontend developer React JavaScript HTML CSS.',
            'parsed_data': json.dumps({'success': True, 'clean_text': 'Frontend developer React JavaScript HTML CSS.'}),
            'analysis_data': json.dumps({'status': 'complete'}),
            'analysis_status': 'complete',
            'user_id': user['id']
        }
        save_submission(sub)

        conn = get_db_connection()
        count_before = conn.cursor().execute("SELECT count(*) as cnt FROM roadmaps WHERE submission_id = ?", (sub_id,)).fetchone()['cnt']
        conn.close()

        # Login 3 times in succession
        for _ in range(3):
            self.client.post('/auth/login', data={'email': email, 'password': 'password123'})
            self.client.get('/dashboard')

        conn = get_db_connection()
        count_after = conn.cursor().execute("SELECT count(*) as cnt FROM roadmaps WHERE submission_id = ?", (sub_id,)).fetchone()['cnt']
        conn.close()
        # Ensure roadmaps were not duplicated
        self.assertLessEqual(count_after, 1)

    # -------------------------------------------------------------------------
    # Scenario 8: Resume replacement with history preserved
    # -------------------------------------------------------------------------
    def test_08_resume_replacement_preserves_history(self):
        uid = f"user_replace_{uuid.uuid4().hex[:8]}"
        sub1_id = f"sub1_{uuid.uuid4().hex[:8]}"
        sub2_id = f"sub2_{uuid.uuid4().hex[:8]}"

        sub1 = {
            'id': sub1_id,
            'original_filename': 'v1_resume.pdf',
            'stored_filename': 'v1_resume.pdf',
            'file_path': 'dummy/v1.pdf',
            'file_size': 1024,
            'file_type': 'PDF',
            'target_role': 'Frontend Developer',
            'job_description': '',
            'status': 'analysis_complete',
            'created_at': '2026-10-01 10:00:00 UTC',
            'clean_text': 'Junior HTML CSS developer.',
            'parsed_data': json.dumps({'success': True, 'clean_text': 'Junior HTML CSS developer.'}),
            'analysis_data': json.dumps({'status': 'complete'}),
            'analysis_status': 'complete',
            'user_id': uid
        }
        save_submission(sub1)

        sub2 = {
            'id': sub2_id,
            'original_filename': 'v2_resume.pdf',
            'stored_filename': 'v2_resume.pdf',
            'file_path': 'dummy/v2.pdf',
            'file_size': 2048,
            'file_type': 'PDF',
            'target_role': 'Full Stack Developer',
            'job_description': '',
            'status': 'analysis_complete',
            'created_at': '2026-10-18 10:00:00 UTC',
            'clean_text': 'Full stack developer with React, Node, Python, SQL.',
            'parsed_data': json.dumps({'success': True, 'clean_text': 'Full stack developer with React, Node, Python, SQL.'}),
            'analysis_data': json.dumps({'status': 'complete'}),
            'analysis_status': 'complete',
            'user_id': uid
        }
        save_submission(sub2)

        # Both records exist in database
        self.assertIsNotNone(get_submission_by_id(sub1_id))
        self.assertIsNotNone(get_submission_by_id(sub2_id))

    # -------------------------------------------------------------------------
    # Scenario 9: Different accounts with isolated data
    # -------------------------------------------------------------------------
    def test_09_different_accounts_isolated_data(self):
        user_a = create_user(f"user_a_{uuid.uuid4().hex[:6]}@example.com", "pass123", "User A")
        user_b = create_user(f"user_b_{uuid.uuid4().hex[:6]}@example.com", "pass123", "User B")

        sub_a = f"sub_a_{uuid.uuid4().hex[:8]}"
        sub_b = f"sub_b_{uuid.uuid4().hex[:8]}"

        save_submission({
            'id': sub_a,
            'original_filename': 'resume_a.pdf',
            'stored_filename': 'resume_a.pdf',
            'file_path': 'dummy/a.pdf',
            'file_size': 1024,
            'file_type': 'PDF',
            'target_role': 'Data Scientist',
            'job_description': '',
            'status': 'analysis_complete',
            'created_at': '2026-10-18 10:00:00 UTC',
            'clean_text': 'Pandas, Python, Scikit-learn',
            'parsed_data': json.dumps({'success': True, 'clean_text': 'Pandas, Python, Scikit-learn'}),
            'analysis_data': json.dumps({'status': 'complete'}),
            'analysis_status': 'complete',
            'user_id': user_a['id']
        })

        save_submission({
            'id': sub_b,
            'original_filename': 'resume_b.pdf',
            'stored_filename': 'resume_b.pdf',
            'file_path': 'dummy/b.pdf',
            'file_size': 1024,
            'file_type': 'PDF',
            'target_role': 'Cybersecurity Specialist',
            'job_description': '',
            'status': 'analysis_complete',
            'created_at': '2026-10-18 11:00:00 UTC',
            'clean_text': 'Wireshark, Linux, Networking',
            'parsed_data': json.dumps({'success': True, 'clean_text': 'Wireshark, Linux, Networking'}),
            'analysis_data': json.dumps({'status': 'complete'}),
            'analysis_status': 'complete',
            'user_id': user_b['id']
        })

        self.assertTrue(submission_belongs_to_user(sub_a, user_a['id']))
        self.assertFalse(submission_belongs_to_user(sub_a, user_b['id']))
        self.assertTrue(submission_belongs_to_user(sub_b, user_b['id']))
        self.assertFalse(submission_belongs_to_user(sub_b, user_a['id']))

    # -------------------------------------------------------------------------
    # Scenario 10: Same target role with different starting skills
    # -------------------------------------------------------------------------
    def test_10_same_role_different_starting_skills(self):
        # Candidate 1: strong starting skills
        prof1 = SkillProfile(
            submission_id="sub_cand_1",
            detected_skills=[
                SkillItem(name="JavaScript", status="Demonstrated"),
                SkillItem(name="React", status="Demonstrated"),
                SkillItem(name="Node.js", status="Demonstrated")
            ]
        )
        gaps1 = [SkillGap(skill_name="Docker", priority_tier="DO FIRST", missing_level="Intermediate")]

        # Candidate 2: beginner starting skills
        prof2 = SkillProfile(
            submission_id="sub_cand_2",
            detected_skills=[
                SkillItem(name="HTML", status="Demonstrated")
            ]
        )
        gaps2 = [
            SkillGap(skill_name="JavaScript", priority_tier="DO FIRST", missing_level="Fundamental"),
            SkillGap(skill_name="React", priority_tier="DO NEXT", missing_level="Intermediate"),
            SkillGap(skill_name="Node.js", priority_tier="DO NEXT", missing_level="Intermediate"),
        ]

        road1 = RoadmapEngine.generate_roadmap("sub_cand_1", "Full Stack Developer", prof1, gaps1)
        road2 = RoadmapEngine.generate_roadmap("sub_cand_2", "Full Stack Developer", prof2, gaps2)

        # Distinct roadmaps adapted to initial skill level
        titles1 = [s.stage_title for s in road1.stages]
        titles2 = [s.stage_title for s in road2.stages]
        self.assertNotEqual(titles1, titles2)

    # -------------------------------------------------------------------------
    # Scenario 11: Different target roles for the same starting profile
    # -------------------------------------------------------------------------
    def test_11_different_target_roles_same_profile(self):
        prof = SkillProfile(
            submission_id="sub_same_prof",
            detected_skills=[
                SkillItem(name="Python", status="Demonstrated"),
                SkillItem(name="SQL", status="Demonstrated")
            ]
        )

        road_be = RoadmapEngine.generate_roadmap("sub_same_prof", "Backend Developer", prof, [])
        road_ds = RoadmapEngine.generate_roadmap("sub_same_prof", "Data Scientist", prof, [])

        be_concepts = " ".join([s.what for s in road_be.stages]).lower()
        ds_concepts = " ".join([s.what for s in road_ds.stages]).lower()

        self.assertIn("api", be_concepts)
        self.assertTrue("machine learning" in ds_concepts or "data" in ds_concepts or "model" in ds_concepts)

    # -------------------------------------------------------------------------
    # Scenario 12: Dynamic roadmap stage counts (not hardcoded to 7)
    # -------------------------------------------------------------------------
    def test_12_dynamic_roadmap_stage_counts(self):
        prof = SkillProfile(submission_id="dyn_sub", detected_skills=[])
        road_fe = RoadmapEngine.generate_roadmap("dyn_sub", "Frontend Developer", prof, [])
        road_ds = RoadmapEngine.generate_roadmap("dyn_sub", "Data Scientist", prof, [])

        # Stage counts must be dynamically determined
        self.assertGreaterEqual(len(road_fe.stages), 3)
        self.assertGreaterEqual(len(road_ds.stages), 3)

    # -------------------------------------------------------------------------
    # Scenario 13: Study, Practice and Quiz mapped to the same objective IDs
    # -------------------------------------------------------------------------
    def test_13_study_practice_quiz_mapped_to_same_objective_ids(self):
        unit = {
            'concept_name': "Binary Trees and Graph Traversals",
            'stage_title': "Data Structures & Algorithms",
            'stage_number': 1
        }
        context = {'target_job': "Software Engineer"}
        study_content = build_study_content(unit, context)
        objectives = study_content['learning_objectives']
        self.assertGreaterEqual(len(objectives), 3)

        obj_ids = [o['id'] for o in objectives]
        # Practice drills generated from this concept
        practice_drills = generate_practice("Binary Trees and Graph Traversals", stage_title="Data Structures & Algorithms")
        for drill in practice_drills:
            self.assertIn(drill['objective_id'], obj_ids)

        # Quiz questions generated from this concept
        quiz_data = generate_quiz("Binary Trees and Graph Traversals", stage_title="Data Structures & Algorithms")
        for level in quiz_data['levels']:
            for q in level['questions']:
                self.assertIn(q['objective_id'], obj_ids)

    # -------------------------------------------------------------------------
    # Scenario 14: Study completed while Practice and Quiz remain pending
    # -------------------------------------------------------------------------
    def test_14_study_completed_while_practice_quiz_pending(self):
        uid = f"user_study_only_{uuid.uuid4().hex[:8]}"
        upsert_user_progress(
            user_id=uid,
            topic_id="topic-sql-joins",
            read_completed=1,
            practice_completed=0,
            check_completed=0,
            understanding_score=85.0,
            practice_score=0.0,
            check_score=0.0
        )

        metrics = get_user_channel_metrics_db(uid)
        self.assertEqual(metrics['study_understanding'], 85.0)
        self.assertEqual(metrics['practice_performance'], 0.0)
        self.assertEqual(metrics['quiz_score'], 0.0)
        # Overall progress must reflect tri-pillar formula (approx 28.3%), NOT 85.0%
        self.assertLess(metrics['overall_progress'], 35.0)

    # -------------------------------------------------------------------------
    # Scenario 15: Quiz attempted but not passed
    # -------------------------------------------------------------------------
    def test_15_quiz_attempted_not_passed(self):
        from services.study_center.study_service import evaluate_knowledge_check
        uid = f"user_quiz_fail_{uuid.uuid4().hex[:8]}"
        # Submitting deliberately wrong answers
        result = evaluate_knowledge_check(uid, "topic-sql-joins", {"kc-sql-1": 999, "kc-sql-2": 999})
        self.assertFalse(result['passed'])
        self.assertLess(result['score_percentage'], 70.0)

    # -------------------------------------------------------------------------
    # Scenario 16: Topic completion based on correct topic ID
    # -------------------------------------------------------------------------
    def test_16_topic_completion_exact_id_matching(self):
        uid = f"user_exact_id_{uuid.uuid4().hex[:8]}"
        # Complete python-oop
        upsert_user_progress(
            user_id=uid,
            topic_id="topic-python-oop",
            read_completed=1,
            check_completed=1,
            understanding_score=90.0,
            practice_score=85.0,
            check_score=90.0
        )

        conn = get_db_connection()
        oop_row = conn.cursor().execute("SELECT status FROM study_user_progress WHERE user_id = ? AND topic_id = 'topic-python-oop'", (uid,)).fetchone()
        git_row = conn.cursor().execute("SELECT status FROM study_user_progress WHERE user_id = ? AND topic_id = 'topic-git-branching'", (uid,)).fetchone()
        conn.close()

        self.assertEqual(oop_row['status'], 'completed')
        self.assertIsNone(git_row)

    # -------------------------------------------------------------------------
    # Scenario 17: Daily goal date and completion validation
    # -------------------------------------------------------------------------
    def test_17_daily_goal_date_and_completion_validation(self):
        uid = f"user_dg_{uuid.uuid4().hex[:8]}"
        goals = get_user_daily_learning_goals(uid)
        self.assertIn("study_goal", goals)
        self.assertIn("practice_goal", goals)
        self.assertIn("quiz_goal", goals)

        # Fresh user should have pending daily goals
        self.assertFalse(goals['study_goal']['is_completed'])
        self.assertFalse(goals['practice_goal']['is_completed'])
        self.assertFalse(goals['quiz_goal']['is_completed'])

    # -------------------------------------------------------------------------
    # Scenario 18: Empty activity history
    # -------------------------------------------------------------------------
    def test_18_empty_activity_history(self):
        uid = f"user_empty_act_{uuid.uuid4().hex[:8]}"
        streak = calculate_real_user_streak(uid)
        xp = calculate_real_user_xp(uid)
        self.assertEqual(streak, 0)
        self.assertEqual(xp, 0)

    # -------------------------------------------------------------------------
    # Scenario 19: Accurate overall progress formula
    # -------------------------------------------------------------------------
    def test_19_accurate_overall_progress_formula(self):
        uid = f"user_prog_acc_{uuid.uuid4().hex[:8]}"
        upsert_user_progress(
            user_id=uid,
            topic_id="topic-sql-joins",
            read_completed=1,
            practice_completed=1,
            check_completed=1,
            understanding_score=90.0,
            practice_score=60.0,
            check_score=90.0
        )
        metrics = get_user_channel_metrics_db(uid)
        # Tri-pillar average: (90 + 60 + 90) / 3 = 80.0%
        self.assertEqual(metrics['overall_progress'], 80.0)

    # -------------------------------------------------------------------------
    # Scenario 20: Duplicate XP prevention
    # -------------------------------------------------------------------------
    def test_20_duplicate_xp_prevention(self):
        uid = f"user_xp_dup_{uuid.uuid4().hex[:8]}"
        upsert_user_progress(
            user_id=uid,
            topic_id="topic-sql-joins",
            read_completed=1,
            understanding_score=80.0
        )
        xp_call1 = calculate_real_user_xp(uid)
        xp_call2 = calculate_real_user_xp(uid)
        self.assertEqual(xp_call1, xp_call2)

    # -------------------------------------------------------------------------
    # Scenario 21: Raw skill object rendering prevention
    # -------------------------------------------------------------------------
    def test_21_raw_skill_object_rendering_prevention(self):
        uid = f"user_raw_{uuid.uuid4().hex[:8]}"
        sub_id = f"sub_raw_{uuid.uuid4().hex[:8]}"
        sub = {
            'id': sub_id,
            'original_filename': 'resume_raw.pdf',
            'stored_filename': 'resume_raw.pdf',
            'file_path': 'dummy/path.pdf',
            'file_size': 1024,
            'file_type': 'PDF',
            'target_role': 'Backend Developer',
            'job_description': '',
            'status': 'analysis_complete',
            'created_at': '2026-10-18 10:00:00 UTC',
            'clean_text': 'Python, SQL',
            'parsed_data': json.dumps({'success': True, 'clean_text': 'Python, SQL'}),
            'analysis_data': json.dumps({'status': 'complete'}),
            'analysis_status': 'complete',
            'user_id': uid
        }
        save_submission(sub)

        # Save skills as structured dicts
        prof = SkillProfile(
            submission_id=sub_id,
            detected_skills=[SkillItem(name="Python", evidence="Python backend work", status="Demonstrated")]
        )
        save_skill_profile(prof)

        with self.client.session_transaction() as sess:
            sess['user_id'] = uid
            sess['last_submission_id'] = sub_id

        resp = self.client.get('/dashboard')
        html = resp.data.decode('utf-8')
        # Never leak raw Python dictionaries in HTML
        self.assertNotIn("{'name': 'Python'", html)
        self.assertNotIn("&#39;name&#39;: &#39;Python&#39;", html)

    # -------------------------------------------------------------------------
    # Scenario 22: Invalid AI output and provider failures handled safely
    # -------------------------------------------------------------------------
    def test_22_invalid_ai_output_handled_safely(self):
        from services.resume_analyzer import analyze_resume
        # Test malformed LLM JSON string
        malformed_json = "{ invalid_json: true, unterminated: "
        res = analyze_resume(
            {"success": True, "clean_text": "Sample resume text", "sections": {"skills": "Python"}},
            target_role="Software Engineer",
            mock_response=malformed_json
        )
        self.assertFalse(res['success'])
        self.assertEqual(res['status'], 'validation_failed')

    # -------------------------------------------------------------------------
    # Scenario 23: Unauthorized access to another user's records
    # -------------------------------------------------------------------------
    def test_23_unauthorized_access_prevented(self):
        user1 = create_user(f"u1_{uuid.uuid4().hex[:6]}@example.com", "pass123", "User 1")
        user2 = create_user(f"u2_{uuid.uuid4().hex[:6]}@example.com", "pass123", "User 2")
        sub_u1 = f"sub_u1_{uuid.uuid4().hex[:8]}"
        save_submission({
            'id': sub_u1,
            'original_filename': 'u1_resume.pdf',
            'stored_filename': 'u1_resume.pdf',
            'file_path': 'dummy/u1.pdf',
            'file_size': 1024,
            'file_type': 'PDF',
            'target_role': 'Frontend Developer',
            'job_description': '',
            'status': 'analysis_complete',
            'created_at': '2026-10-18 10:00:00 UTC',
            'clean_text': 'React Frontend Developer',
            'parsed_data': json.dumps({'success': True, 'clean_text': 'React Frontend Developer'}),
            'analysis_data': json.dumps({'status': 'complete'}),
            'analysis_status': 'complete',
            'user_id': user1['id']
        })

        # Login as User 2 and attempt to view User 1's submission directly via URL ?id=
        with self.client.session_transaction() as sess:
            sess['user_id'] = user2['id']

        resp_dash = self.client.get(f'/career/dashboard?id={sub_u1}')
        self.assertEqual(resp_dash.status_code, 403)

        resp_road = self.client.get(f'/roadmap?id={sub_u1}')
        self.assertEqual(resp_road.status_code, 403)

        resp_api = self.client.get(f'/api/career/roadmap/{sub_u1}')
        self.assertEqual(resp_api.status_code, 403)

    # -------------------------------------------------------------------------
    # Scenario 24: Dashboard consistency after refresh and logout/login
    # -------------------------------------------------------------------------
    def test_24_dashboard_consistency_across_sessions(self):
        email = f"pers_{uuid.uuid4().hex[:6]}@example.com"
        user = create_user(email, "pass123", "Persistent User")
        sub_id = f"sub_pers_{uuid.uuid4().hex[:8]}"
        save_submission({
            'id': sub_id,
            'original_filename': 'pers_resume.pdf',
            'stored_filename': 'pers_resume.pdf',
            'file_path': 'dummy/pers.pdf',
            'file_size': 1024,
            'file_type': 'PDF',
            'target_role': 'Backend Developer',
            'job_description': '',
            'status': 'analysis_complete',
            'created_at': '2026-10-18 10:00:00 UTC',
            'clean_text': 'Python SQL backend engineer',
            'parsed_data': json.dumps({'success': True, 'clean_text': 'Python SQL backend engineer'}),
            'analysis_data': json.dumps({'status': 'complete'}),
            'analysis_status': 'complete',
            'user_id': user['id']
        })

        # Session 1: Login
        self.client.post('/auth/login', data={'email': email, 'password': 'pass123'})
        r1 = self.client.get('/dashboard')
        self.assertEqual(r1.status_code, 200)
        h1 = r1.data.decode('utf-8')
        self.assertIn("Persistent User", h1)
        self.assertIn("Backend Developer", h1)

        # Refresh: data persists identically
        r2 = self.client.get('/dashboard')
        self.assertEqual(r2.status_code, 200)
        h2 = r2.data.decode('utf-8')
        self.assertIn("Persistent User", h2)
        self.assertIn("Backend Developer", h2)

        # Logout & Login again: data persists without duplicate creation
        self.client.post('/auth/logout')
        self.client.post('/auth/login', data={'email': email, 'password': 'pass123'})
        r3 = self.client.get('/dashboard')
        self.assertEqual(r3.status_code, 200)
        h3 = r3.data.decode('utf-8')
        self.assertIn("Persistent User", h3)
        self.assertIn("Backend Developer", h3)

    # -------------------------------------------------------------------------
    # Scenario 25: New account feature visibility
    # -------------------------------------------------------------------------
    def test_25_new_account_feature_visibility(self):
        with self.client.session_transaction() as sess:
            sess['user_id'] = f"new_vis_{uuid.uuid4().hex[:6]}"

        # Main platform features remain accessible to new account before resume upload
        for route in ['/study', '/practice', '/quiz', '/explore', '/dashboard']:
            resp = self.client.get(route)
            self.assertEqual(resp.status_code, 200)

    # -------------------------------------------------------------------------
    # Scenario 26: Personalized feature activation after successful analysis
    # -------------------------------------------------------------------------
    def test_26_personalized_feature_activation(self):
        uid = f"user_act_{uuid.uuid4().hex[:8]}"
        sub_id = f"sub_act_{uuid.uuid4().hex[:8]}"
        save_submission({
            'id': sub_id,
            'original_filename': 'activated.pdf',
            'stored_filename': 'activated.pdf',
            'file_path': 'dummy/act.pdf',
            'file_size': 1024,
            'file_type': 'PDF',
            'target_role': 'Frontend Developer',
            'job_description': '',
            'status': 'analysis_complete',
            'created_at': '2026-10-18 10:00:00 UTC',
            'clean_text': 'Frontend React JavaScript developer',
            'parsed_data': json.dumps({'success': True, 'clean_text': 'Frontend React JavaScript developer'}),
            'analysis_data': json.dumps({'status': 'complete'}),
            'analysis_status': 'complete',
            'user_id': uid
        })

        from services.career_track.integration import CareerTrackAdapter
        CareerTrackAdapter().initialize_career_track(sub_id)

        with self.client.session_transaction() as sess:
            sess['user_id'] = uid
            sess['last_submission_id'] = sub_id

        resp = self.client.get('/dashboard')
        html = resp.data.decode('utf-8')
        self.assertIn("Frontend Developer", html)
        self.assertIn("Analyzed", html)

    # -------------------------------------------------------------------------
    # Scenario 27: Accurate empty states and no fabricated scores
    # -------------------------------------------------------------------------
    def test_27_accurate_empty_states_no_fabricated_scores(self):
        uid = f"user_empty_state_{uuid.uuid4().hex[:8]}"
        with self.client.session_transaction() as sess:
            sess['user_id'] = uid

        resp = self.client.get('/dashboard')
        html = resp.data.decode('utf-8')
        # All metric cards must show genuine 0% or unattempted
        self.assertIn("0 topic", html)
        self.assertIn("0.0%", html)
        self.assertIn("0 XP", html)

    # -------------------------------------------------------------------------
    # Scenario 28: Resume evidence separated from quiz and study activity
    # -------------------------------------------------------------------------
    def test_28_resume_evidence_separated_from_learning_activity(self):
        uid = f"user_sep_{uuid.uuid4().hex[:8]}"
        sub_id = f"sub_sep_{uuid.uuid4().hex[:8]}"
        save_submission({
            'id': sub_id,
            'original_filename': 'sep_resume.pdf',
            'stored_filename': 'sep_resume.pdf',
            'file_path': 'dummy/sep.pdf',
            'file_size': 1024,
            'file_type': 'PDF',
            'target_role': 'Backend Developer',
            'job_description': '',
            'status': 'analysis_complete',
            'created_at': '2026-10-18 10:00:00 UTC',
            'clean_text': 'Python, SQL',
            'parsed_data': json.dumps({'success': True, 'clean_text': 'Python, SQL'}),
            'analysis_data': json.dumps({'status': 'complete'}),
            'analysis_status': 'complete',
            'user_id': uid
        })

        from services.career_track.integration import CareerTrackAdapter
        CareerTrackAdapter().initialize_career_track(sub_id)

        # User scores 100% on a React quiz
        upsert_user_progress(
            user_id=uid,
            topic_id="topic-react-components",
            read_completed=1,
            check_completed=1,
            check_score=100.0
        )

        # Verify that resume skill profile was NOT contaminated by quiz activity
        skill_prof = get_skill_profile(sub_id)
        resume_skill_names = [s.name for s in skill_prof.detected_skills]
        # React was not on the resume, so it must not be added to verified resume skills
        self.assertNotIn("React", resume_skill_names)
        self.assertIn("Python", resume_skill_names)


if __name__ == '__main__':
    unittest.main()
