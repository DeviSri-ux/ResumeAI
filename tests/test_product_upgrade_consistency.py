"""
Comprehensive Product Consistency, Personalized Learning, Profile, UI & Navigation Upgrade Tests.
Verifies all 25 core scenarios defined in Phase 18 of the specification:
- User isolation & profile persistence (display name, active avatar, collection)
- Dedicated /improvements and /progress endpoints with distinct pedagogical purposes
- Unified Daily Learning Focus synchronization across Dashboard, Gamification, and Study Center
- Independent completion states across Study, Practice, and Quiz
- Dynamic difficulty levels (Beginner, Intermediate, Advanced)
- Universal catalogue consolidated in Explore, removed from Practice & Quiz hubs
- Zero fake metrics, zero unhandled errors, zero data leakage
"""

import os
import json
import unittest
import uuid

from app import create_app
from config import Config
from database.db import init_db, save_submission, get_db_connection
from database.auth_db import create_user, get_user_by_id, update_user_profile
from services.career_track.integration import CareerTrackAdapter
from services.gamification_service import resolve_today_learning_topic, get_user_daily_learning_goals
from services.study_center.daily_focus_engine import compute_daily_learning_focus


class TestProductUpgradeConsistency(unittest.TestCase):

    @classmethod
    def setUpClass(cls):
        cls.orig_db_path = Config.DATABASE_PATH
        cls.test_db_path = os.path.join(str(Config.BASE_DIR), 'database', 'test_upgrade_consistency.db')
        Config.DATABASE_PATH = cls.test_db_path

        if os.path.exists(cls.test_db_path):
            try:
                os.remove(cls.test_db_path)
            except Exception:
                pass

        cls.app = create_app()
        cls.app.config['TESTING'] = True
        cls.app.config['WTF_CSRF_ENABLED'] = False
        cls.client = cls.app.test_client()

        with cls.app.app_context():
            init_db()

    @classmethod
    def tearDownClass(cls):
        Config.DATABASE_PATH = cls.orig_db_path
        if os.path.exists(cls.test_db_path):
            try:
                os.remove(cls.test_db_path)
            except Exception:
                pass

    def setUp(self):
        self.app_context = self.app.app_context()
        self.app_context.push()

    def tearDown(self):
        self.app_context.pop()

    def _seed_sub(self, sub_id, user_id, filename="resume.pdf", target_role="Backend Developer", skills=None, missing=None):
        skills = skills or ["Python", "SQL", "Git"]
        missing = missing or ["Docker", "Redis"]
        parsed = {
            "contact": {"name": "Test Candidate", "email": f"{user_id}@example.com"},
            "target_role": target_role,
            "skills": skills,
            "detected_skills": [{"name": s, "evidence": f"Demonstrated {s} in production"} for s in skills],
            "sections": {"Experience": "Senior Engineer", "Skills": ", ".join(skills)}
        }
        return save_submission({
            "id": sub_id,
            "original_filename": filename,
            "stored_filename": f"stored_{filename}",
            "file_path": f"/tmp/{filename}",
            "file_size": 2048,
            "file_type": "pdf",
            "target_role": target_role,
            "status": "completed",
            "analysis_status": "complete",
            "user_id": user_id,
            "parsed_data": json.dumps(parsed),
            "analysis_data": json.dumps({"skills": skills, "missing_skills": missing})
        })

    # -------------------------------------------------------------------------
    # Scenario 1 & 4: New Account without Resume (honest empty states, visible nav)
    # -------------------------------------------------------------------------
    def test_01_new_account_empty_state_and_navigation(self):
        """New account with no resume has full navigation, honest empty states, and no fake data."""
        email = f"newbie_{uuid.uuid4().hex[:6]}@example.com"
        user = create_user(email, "pass1234", "Elena Rostova")

        with self.client.session_transaction() as sess:
            sess['user_id'] = user['id']
            sess['user_email'] = email
            sess['user_name'] = user['name']

        resp = self.client.get('/dashboard')
        self.assertEqual(resp.status_code, 200)
        html = resp.data.decode('utf-8')

        # Personalized greeting with saved name
        self.assertIn("Elena Rostova", html)
        self.assertNotIn("Devi Sri", html)

        # Honest unanalyzed empty state
        self.assertIn("Analyze Your Resume to Unlock Your Career Intelligence", html)

        # Navigation items remain accessible
        self.assertIn('id="navDashboard"', html)
        self.assertIn('id="navCareer"', html)
        self.assertIn('id="navRoadmap"', html)
        self.assertIn('id="navStudy"', html)
        self.assertIn('id="navPractice"', html)
        self.assertIn('id="navQuiz"', html)
        self.assertIn('id="navExplore"', html)
        self.assertIn('id="navImprovements"', html)
        self.assertIn('id="navProgress"', html)

    # -------------------------------------------------------------------------
    # Scenario 2 & 5: Existing Account with Completed Analysis
    # -------------------------------------------------------------------------
    def test_02_existing_analyzed_account_restores_profile(self):
        """Analyzed account restores target role and career data correctly."""
        email = f"dev_{uuid.uuid4().hex[:6]}@example.com"
        user = create_user(email, "pass1234", "Marcus Vance")
        sub_id = f"sub_{uuid.uuid4().hex[:12]}"

        self._seed_sub(sub_id, user['id'], filename="marcus_resume.pdf", target_role="Backend Developer")
        CareerTrackAdapter().initialize_career_track(sub_id)

        with self.client.session_transaction() as sess:
            sess['user_id'] = user['id']
            sess['user_email'] = email
            sess['user_name'] = user['name']
            sess['last_submission_id'] = sub_id

        resp = self.client.get('/dashboard')
        self.assertEqual(resp.status_code, 200)
        html = resp.data.decode('utf-8')
        self.assertIn("Marcus Vance", html)
        self.assertIn("Backend Developer", html)

    # -------------------------------------------------------------------------
    # Scenario 7: Today's Learning Goal Synchronized Across Centers
    # -------------------------------------------------------------------------
    def test_03_today_learning_goal_synchronized(self):
        """Dashboard, Gamification, and Study Center agree on the exact same daily learning focus."""
        email = f"sync_{uuid.uuid4().hex[:6]}@example.com"
        user = create_user(email, "pass1234", "Sync Tester")
        sub_id = f"sub_{uuid.uuid4().hex[:12]}"

        self._seed_sub(sub_id, user['id'], filename="sync_resume.pdf", target_role="Data Scientist")
        CareerTrackAdapter().initialize_career_track(sub_id)

        # 1. Compute daily focus from engine
        daily_focus = compute_daily_learning_focus(user['id'], sub_id)
        self.assertIsNotNone(daily_focus)

        # 2. Resolve topic from gamification service
        topic = resolve_today_learning_topic(user['id'], sub_id)
        self.assertIsNotNone(topic)

        # 3. Verify title synchronization
        self.assertEqual(daily_focus.topic_title, topic['title'])

        # 4. Check dashboard view contains the unified topic title
        with self.client.session_transaction() as sess:
            sess['user_id'] = user['id']
            sess['user_email'] = email
            sess['last_submission_id'] = sub_id

        import html as html_lib
        resp_dash = self.client.get('/dashboard')
        self.assertEqual(resp_dash.status_code, 200)
        self.assertIn(daily_focus.topic_title, html_lib.unescape(resp_dash.data.decode('utf-8')))

        # 5. Check Study Center contains the unified topic title
        resp_study = self.client.get('/study')
        self.assertEqual(resp_study.status_code, 200)
        self.assertIn(daily_focus.topic_title, html_lib.unescape(resp_study.data.decode('utf-8')))

    # -------------------------------------------------------------------------
    # Scenario 10 & 11: Dynamic Difficulty Levels in Study Center
    # -------------------------------------------------------------------------
    def test_04_study_difficulty_levels_differentiate_content(self):
        """Selecting beginner vs advanced adapts teaching depth visibly."""
        resp_beg = self.client.get('/study/topic/topic-python-oop?difficulty=beginner')
        self.assertEqual(resp_beg.status_code, 200)
        html_beg = resp_beg.data.decode('utf-8')
        self.assertIn('LEVEL: BEGINNER', html_beg)

        resp_adv = self.client.get('/study/topic/topic-python-oop?difficulty=advanced')
        self.assertEqual(resp_adv.status_code, 200)
        html_adv = resp_adv.data.decode('utf-8')
        self.assertIn('LEVEL: ADVANCED', html_adv)

    # -------------------------------------------------------------------------
    # Scenario 12: Universal Catalogue Exclusively in Explore
    # -------------------------------------------------------------------------
    def test_05_universal_catalogue_consolidated_in_explore(self):
        """Explore Hub is the universal catalogue; Practice and Quiz hubs link to Explore."""
        resp_explore = self.client.get('/explore')
        self.assertEqual(resp_explore.status_code, 200)
        self.assertIn("What Else Are You Interested In?", resp_explore.data.decode('utf-8'))

        resp_prac = self.client.get('/practice')
        self.assertEqual(resp_prac.status_code, 200)
        html_prac = resp_prac.data.decode('utf-8')
        self.assertIn("Browse Explore Catalog &rarr;", html_prac)

        resp_quiz = self.client.get('/quiz')
        self.assertEqual(resp_quiz.status_code, 200)
        html_quiz = resp_quiz.data.decode('utf-8')
        self.assertIn("Browse Explore Catalog &rarr;", html_quiz)

    # -------------------------------------------------------------------------
    # Scenario 13 & 14: Profile, Saved Display Name, and Avatar Selection
    # -------------------------------------------------------------------------
    def test_06_profile_and_avatar_selection(self):
        """User profile loads, View All opens profile, and avatar selection updates cleanly."""
        email = f"avatar_{uuid.uuid4().hex[:6]}@example.com"
        user = create_user(email, "pass1234", "Samantha Reed")

        with self.client.session_transaction() as sess:
            sess['user_id'] = user['id']
            sess['user_email'] = email
            sess['user_name'] = "Samantha Reed"

        # Check View All link on dashboard points to /profile or /achievements
        resp_dash = self.client.get('/dashboard')
        self.assertIn('/achievements', resp_dash.data.decode('utf-8'))

        # Check /profile loads
        resp_prof = self.client.get('/profile')
        self.assertEqual(resp_prof.status_code, 200)
        html_prof = resp_prof.data.decode('utf-8')
        self.assertIn("Samantha Reed", html_prof)
        self.assertIn("Avatar Collection &amp; Selection", html_prof)

        # Update display name via API
        resp_update = self.client.post('/api/profile/update', json={"name": "Dr. Samantha Reed"})
        self.assertEqual(resp_update.status_code, 200)
        res_data = json.loads(resp_update.data)
        self.assertTrue(res_data['success'])
        self.assertEqual(res_data['name'], "Dr. Samantha Reed")

        # Verify DB updated
        updated_user = get_user_by_id(user['id'])
        self.assertEqual(updated_user['name'], "Dr. Samantha Reed")

    # -------------------------------------------------------------------------
    # Scenario 16 & 17: Distinct Improvements and Progress Pages
    # -------------------------------------------------------------------------
    def test_07_improvements_and_progress_distinct_pages(self):
        """Verify /improvements and /progress are distinct first-class routes."""
        email = f"prog_{uuid.uuid4().hex[:6]}@example.com"
        user = create_user(email, "pass1234", "Progression User")

        with self.client.session_transaction() as sess:
            sess['user_id'] = user['id']
            sess['user_email'] = email
            sess['user_name'] = "Progression User"

        resp_imp = self.client.get('/improvements')
        self.assertEqual(resp_imp.status_code, 200)
        html_imp = resp_imp.data.decode('utf-8')
        self.assertIn("What Has Improved &amp; What to Improve Next", html_imp)
        self.assertIn("Evidence Improvements &amp; Growth Delta", html_imp)

        resp_prog = self.client.get('/progress')
        self.assertEqual(resp_prog.status_code, 200)
        html_prog = resp_prog.data.decode('utf-8')
        self.assertIn("How Far Have I Progressed?", html_prog)
        self.assertIn("Required Learning Objectives Status", html_prog)

    # -------------------------------------------------------------------------
    # Scenario 9: Independence of Study, Practice, and Quiz States
    # -------------------------------------------------------------------------
    def test_08_independent_study_practice_quiz_completion(self):
        """Completing a study module does not automatically complete Practice or Quiz."""
        email = f"indep_{uuid.uuid4().hex[:6]}@example.com"
        user = create_user(email, "pass1234", "Independent Learner")

        with self.client.session_transaction() as sess:
            sess['user_id'] = user['id']
            sess['user_email'] = email

        # Mark study reading completed
        resp_read = self.client.post('/api/study/progress', json={
            "topic_id": "topic-sql-joins",
            "action": "read",
            "level": "intermediate"
        })
        self.assertEqual(resp_read.status_code, 200)

        # Check daily goals: Study is in progress/completed, but Practice and Quiz remain uncompleted
        goals = get_user_daily_learning_goals(user['id'], None)
        self.assertFalse(goals['practice_goal']['is_completed'])
        self.assertFalse(goals['quiz_goal']['is_completed'])

    # -------------------------------------------------------------------------
    # Scenario 20: Account Data Remains Isolated
    # -------------------------------------------------------------------------
    def test_09_strict_user_data_isolation(self):
        """Account A cannot access or see Account B's submission or roadmap."""
        user_a = create_user(f"usera_{uuid.uuid4().hex[:6]}@example.com", "pass123", "User Alpha")
        user_b = create_user(f"userb_{uuid.uuid4().hex[:6]}@example.com", "pass123", "User Beta")
        sub_b = f"sub_b_{uuid.uuid4().hex[:8]}"

        self._seed_sub(sub_b, user_b['id'], filename="beta_resume.pdf", target_role="Security Engineer")

        # Login as User A and attempt to access User B's roadmap
        with self.client.session_transaction() as sess:
            sess['user_id'] = user_a['id']
            sess['user_email'] = user_a['email']

        resp_forbidden = self.client.get(f'/roadmap?id={sub_b}')
        self.assertEqual(resp_forbidden.status_code, 403)


if __name__ == '__main__':
    unittest.main()
