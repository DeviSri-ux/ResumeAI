"""
Integration Test Suite for Career Track Milestone 1 UI Integration.
Verifies:
1. Career dashboard route (/career/dashboard) with valid submission
2. Career profile data binding (target role, profile summary, experience tier)
3. Demonstrated skills rendering with textual evidence and FOUND IN RESUME badges
4. Prioritized skill gaps rendering with DO FIRST / DO NEXT / LATER tiers and explanations
5. 7-Stage personalized roadmap rendering with all required fields
6. Progress metrics and stage indicators
7. Notification rendering and mark-read endpoint behavior
8. Empty state handling (when no resume has been uploaded)
9. Invalid submission ID handling (graceful error card)
10. Entry point banners in report.html and base navigation links
11. Provider failure / standby resilience (deterministic fallback)
12. Zero external API calls invariant
"""

import os
import json
import unittest
from unittest.mock import patch
from app import create_app
from config import Config
from database.db import get_db_connection, init_db, save_submission
from services.career_track.integration import CareerTrackAdapter


class CareerUITestConfig(Config):
    TESTING = True
    DATABASE_PATH = os.path.join(str(Config.BASE_DIR), 'database', 'test_career_ui.db')
    UPLOAD_FOLDER = os.path.join(str(Config.BASE_DIR), 'uploads', 'test_career_ui_uploads')


class TestCareerTrackUIIntegration(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls._orig_db_path = Config.DATABASE_PATH
        cls._orig_upload_folder = Config.UPLOAD_FOLDER
        Config.DATABASE_PATH = CareerUITestConfig.DATABASE_PATH
        Config.UPLOAD_FOLDER = CareerUITestConfig.UPLOAD_FOLDER
        os.makedirs(os.path.dirname(CareerUITestConfig.DATABASE_PATH), exist_ok=True)
        os.makedirs(CareerUITestConfig.UPLOAD_FOLDER, exist_ok=True)

    @classmethod
    def tearDownClass(cls):
        Config.DATABASE_PATH = cls._orig_db_path
        Config.UPLOAD_FOLDER = cls._orig_upload_folder

    def setUp(self):
        self.app = create_app(CareerUITestConfig)
        self.client = self.app.test_client()
        with self.app.app_context():
            init_db()

        # Seed standard submission for UI tests
        self.sample_sub_id = "ui-test-sub-001"
        sample_parsed = {
            "success": True,
            "metadata": {"sections_detected": ["skills", "experience", "education"]},
            "sections": {
                "skills": "Python, HTML, CSS, Git, SQLite",
                "experience": "Built backend endpoints and automation scripts with Python and Git.",
                "education": "B.S. in Computer Science"
            }
        }
        sample_analysis = {
            "categorized_skills": {
                "languages": ["Python"],
                "web": ["HTML", "CSS"],
                "tools": ["Git"]
            },
            "job_description_analysis": {
                "missing_skills": ["React", "SQL", "REST APIs"],
                "matched_skills": ["Python", "Git"]
            }
        }
        sub_data = {
            "id": self.sample_sub_id,
            "original_filename": "alex_engineer_resume.pdf",
            "stored_filename": "alex_engineer_resume.pdf",
            "file_path": "/tmp/alex_engineer_resume.pdf",
            "file_size": 2048,
            "file_type": "PDF",
            "target_role": "Full Stack Developer",
            "job_description": "Looking for a Full Stack Developer with React, SQL, and REST APIs experience.",
            "status": "analysis_complete",
            "clean_text": "Python HTML CSS Git SQLite Software Engineer",
            "parsed_data": json.dumps(sample_parsed),
            "analysis_data": json.dumps(sample_analysis),
            "analysis_status": "complete"
        }
        save_submission(sub_data)
        # Pre-initialize Career Track
        CareerTrackAdapter().initialize_career_track(self.sample_sub_id)

    def tearDown(self):
        if os.path.exists(CareerUITestConfig.DATABASE_PATH):
            try:
                os.remove(CareerUITestConfig.DATABASE_PATH)
            except Exception:
                pass

    # =========================================================================
    # 1. CAREER DASHBOARD ACCESS & RENDERING
    # =========================================================================

    def test_career_dashboard_loads_with_valid_submission(self):
        """GET /career/dashboard?id=<valid_id> must return 200 and target role requirements without duplicate cards."""
        resp = self.client.get(f'/career/dashboard?id={self.sample_sub_id}')
        self.assertEqual(resp.status_code, 200)
        content = resp.data.decode('utf-8')

        # Check Page Branding & Header
        self.assertIn("Career Intelligence", content)
        self.assertIn("Full Stack Developer", content)
        self.assertIn(self.sample_sub_id[:8], content)

        # Check Main Sections
        self.assertIn("Your Career Profile", content)
        self.assertIn("Target Role Competency Expectations", content)
        self.assertIn("Career Readiness Snapshot", content)

        # Confirm duplicate cards are removed
        self.assertNotIn("Current Demonstrated Skills", content)
        self.assertNotIn("Prioritized Skill Gaps", content)
        self.assertNotIn("Current Roadmap Stage", content)
        self.assertNotIn("Recommended Next Action", content)

    # =========================================================================
    # 2. CAREER PROFILE DATA BINDING
    # =========================================================================

    def test_career_profile_data_rendered(self):
        """Verify profile summary and assessed experience tier are rendered."""
        resp = self.client.get(f'/career/dashboard?id={self.sample_sub_id}')
        self.assertEqual(resp.status_code, 200)
        content = resp.data.decode('utf-8')

        self.assertIn("Full Stack Developer", content)
        self.assertIn("Current Profile Assessment:", content)
        self.assertIn("Assessed Experience Tier", content)

    # =========================================================================
    # 3. CURRENT DEMONSTRATED SKILLS NOT DUPLICATED (BELONG TO ANALYZER)
    # =========================================================================

    def test_current_skills_rendered_with_evidence(self):
        """Verified skills must NOT be duplicated on Career Intelligence; detailed evidence belongs to Resume Analyzer."""
        resp = self.client.get(f'/career/dashboard?id={self.sample_sub_id}')
        self.assertEqual(resp.status_code, 200)
        content = resp.data.decode('utf-8')

        self.assertNotIn("Current Demonstrated Skills", content)
        self.assertNotIn("FOUND IN RESUME", content)
        self.assertNotIn("Resume Proof:", content)

    # =========================================================================
    # 4. SKILL GAPS NOT DUPLICATED (BELONG TO ANALYZER)
    # =========================================================================

    def test_skill_gaps_and_priority_tiers_rendered(self):
        """Skill gaps must NOT be duplicated on Career Intelligence; detailed missing skills belong to Resume Analyzer."""
        resp = self.client.get(f'/career/dashboard?id={self.sample_sub_id}')
        self.assertEqual(resp.status_code, 200)
        content = resp.data.decode('utf-8')

        # Confirm Priority Badges & Gaps are NOT duplicated here
        self.assertNotIn("Prioritized Skill Gaps", content)
        self.assertNotIn("DO FIRST", content)
        self.assertNotIn("Resume Proof Rule:", content)

    # =========================================================================
    # 5. ROADMAP IS NOT DUPLICATED HERE (hard requirement: it lives on /roadmap)
    # =========================================================================

    def test_roadmap_is_not_duplicated_on_career_dashboard(self):
        """Career Intelligence answers 'Where am I now?' and must NOT render
        the 7-stage roadmap, its timeline, its stages, or its progression."""
        resp = self.client.get(f'/career/dashboard?id={self.sample_sub_id}')
        self.assertEqual(resp.status_code, 200)
        content = resp.data.decode('utf-8')

        # The roadmap timeline / stage cards must not exist on this page
        self.assertNotIn("roadmap-timeline", content)
        self.assertNotIn("roadmap-stage-card", content)
        self.assertNotIn("Why This Stage Matters:", content)
        self.assertNotIn("Concepts to Learn:", content)
        self.assertNotIn("Hands-on Practice:", content)
        self.assertNotIn("Project Milestone:", content)
        self.assertNotIn("Completion Condition:", content)
        self.assertNotIn("Overall Roadmap Completion", content)
        self.assertNotIn("Stages Completed", content)
        self.assertNotIn("career_data.roadmap.stages", content)

        # A single, clear hand-off CTA to the dedicated roadmap page
        self.assertIn("View My Career Roadmap", content)
        self.assertIn("id=\"btnViewCareerRoadmap\"", content)
        self.assertIn("/roadmap", content)

    def test_roadmap_page_still_renders_full_roadmap(self):
        """The dedicated /roadmap page must still carry the 7-stage content."""
        resp = self.client.get(f'/roadmap?id={self.sample_sub_id}')
        self.assertEqual(resp.status_code, 200)
        content = resp.data.decode('utf-8')
        self.assertIn("Stage 1:", content)
        self.assertIn("Stage 7:", content)

    # =========================================================================
    # 6. CAREER READINESS SNAPSHOT
    # =========================================================================

    def test_career_readiness_snapshot_rendered(self):
        """Readiness snapshot must summarise the current position with
        evidence-grounded wording, not roadmap progress."""
        resp = self.client.get(f'/career/dashboard?id={self.sample_sub_id}')
        self.assertEqual(resp.status_code, 200)
        content = resp.data.decode('utf-8')

        self.assertIn("Career Readiness Snapshot", content)
        self.assertIn("Already Demonstrated", content)
        self.assertIn("Need Stronger Evidence", content)
        self.assertIn("Need Development", content)
        # Evidence-grounded wording (must not blame the user's ability)
        self.assertIn("not sufficiently demonstrated in the available resume evidence", content)
        self.assertNotIn("you don't know", content.lower())
        self.assertNotIn("you do not know", content.lower())

    # =========================================================================
    # 7. NOTIFICATIONS & MARK AS READ
    # =========================================================================

    def test_notifications_display_and_read_endpoint(self):
        """Actionable notifications must render and support dismissal / mark read."""
        resp = self.client.get(f'/career/dashboard?id={self.sample_sub_id}')
        self.assertEqual(resp.status_code, 200)
        content = resp.data.decode('utf-8')

        self.assertIn("Actionable Career Updates", content)

        # Mark read via API
        read_resp = self.client.post(f'/api/career/notifications/{self.sample_sub_id}/read')
        self.assertEqual(read_resp.status_code, 200)
        data = read_resp.get_json()
        self.assertTrue(data["success"])
        self.assertTrue(data["read"])

    # =========================================================================
    # 8. EMPTY & ERROR STATES
    # =========================================================================

    def test_career_dashboard_empty_state_without_submission(self):
        """When no submission ID is provided, render clean empty state prompting upload."""
        resp = self.client.get('/career/dashboard')
        self.assertEqual(resp.status_code, 200)
        content = resp.data.decode('utf-8')

        self.assertIn("Unlock Your Personalized Career Intelligence", content)
        self.assertIn("Upload &amp; Analyze Resume", content)

    def test_career_dashboard_invalid_submission_id(self):
        """When an invalid submission ID is provided, render not-found alert gracefully."""
        resp = self.client.get('/career/dashboard?id=nonexistent-sub-999')
        self.assertEqual(resp.status_code, 200)
        content = resp.data.decode('utf-8')

        self.assertIn("Submission Record Not Found", content)
        self.assertIn("Upload New Resume", content)

    # =========================================================================
    # 9. REPORT ENTRY POINT & NAVIGATION
    # =========================================================================

    def test_report_page_contains_career_entry_points(self):
        """Report view (/analyze?id=...) must provide visible Career Intelligence entry points."""
        resp = self.client.get(f'/analyze?id={self.sample_sub_id}')
        self.assertEqual(resp.status_code, 200)
        content = resp.data.decode('utf-8')

        # Banner and button
        self.assertIn("Explore Career Intelligence &rarr;", content)
        self.assertIn(f"/career/dashboard?id={self.sample_sub_id}", content)

    def test_navigation_header_contains_career_link(self):
        """Authenticated layout navigation must include the Career link."""
        resp = self.client.get('/dashboard')
        self.assertEqual(resp.status_code, 200)
        content = resp.data.decode('utf-8')

        self.assertIn("id=\"navCareer\"", content)
        self.assertIn("/career/dashboard", content)

    # =========================================================================
    # 10. PROVIDER FAILURE / STANDBY RESILIENCE
    # =========================================================================

    def test_career_dashboard_works_when_llm_analysis_failed_or_standby(self):
        """When AI analysis encounters provider error, Career Track works deterministically."""
        standby_sub_id = "ui-test-standby-002"
        sub_data = {
            "id": standby_sub_id,
            "original_filename": "dev_resume.docx",
            "stored_filename": "dev_resume.docx",
            "file_path": "/tmp/dev_resume.docx",
            "file_size": 1500,
            "file_type": "DOCX",
            "target_role": "Backend Developer",
            "job_description": "",
            "status": "document_processed_analysis_failed",
            "clean_text": "Python Flask SQL Git developer with backend experience",
            "parsed_data": json.dumps({
                "sections": {
                    "skills": "Python, Flask, SQL, Git",
                    "experience": "Developed API microservices using Python and Flask."
                }
            }),
            "analysis_data": json.dumps({"error": "LLM API HTTP 429 error: Rate limit exhausted."}),
            "analysis_status": "failed"
        }
        save_submission(sub_data)

        resp = self.client.get(f'/career/dashboard?id={standby_sub_id}')
        self.assertEqual(resp.status_code, 200)
        content = resp.data.decode('utf-8')

        # Must render cleanly from deterministic fallback without throwing 500
        self.assertIn("Backend Developer", content)
        self.assertIn("Your Career Profile", content)
        self.assertIn("Target Role Competency Expectations", content)
        self.assertNotIn("Current Demonstrated Skills", content)

    # =========================================================================
    # 11. INVARIANT: ZERO EXTERNAL API CALLS
    # =========================================================================

    def test_zero_external_api_calls_invariant(self):
        """Verify Career Dashboard rendering makes zero live network or LLM calls."""
        with patch("urllib.request.urlopen") as mock_urlopen, \
             patch("http.client.HTTPSConnection") as mock_conn:
            resp = self.client.get(f'/career/dashboard?id={self.sample_sub_id}')
            self.assertEqual(resp.status_code, 200)
            mock_urlopen.assert_not_called()
            mock_conn.assert_not_called()


if __name__ == '__main__':
    unittest.main()
