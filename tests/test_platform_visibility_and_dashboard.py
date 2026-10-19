"""
Integration Tests for Platform Visibility and Information Architecture.
Verifies:
1. Public front page (Hero, Taglines, CTAs, 7-Step Journey, Platform Modules).
2. Personal dashboard (/dashboard) with active submission and personalized Today's Goal.
3. Personal dashboard empty states when no resume has been analyzed.
4. Career Intelligence accessibility and visibility.
5. AI failure/standby resilience without live network or external API calls.
6. Complete global navigation structure.
"""

import os
import json
import unittest
from unittest.mock import patch
from app import create_app
from config import Config
from database.db import init_db, save_submission
from services.career_track.integration import CareerTrackAdapter


class PlatformVisTestConfig(Config):
    TESTING = True
    DATABASE_PATH = os.path.join(str(Config.BASE_DIR), 'database', 'test_platform_vis.db')
    UPLOAD_FOLDER = os.path.join(str(Config.BASE_DIR), 'uploads', 'test_platform_vis_uploads')


class TestPlatformVisibilityAndDashboard(unittest.TestCase):
    """Test suite for ResumeAI platform visibility and IA enhancements."""

    @classmethod
    def setUpClass(cls):
        Config.DATABASE_PATH = PlatformVisTestConfig.DATABASE_PATH
        Config.UPLOAD_FOLDER = PlatformVisTestConfig.UPLOAD_FOLDER
        os.makedirs(os.path.dirname(PlatformVisTestConfig.DATABASE_PATH), exist_ok=True)
        os.makedirs(PlatformVisTestConfig.UPLOAD_FOLDER, exist_ok=True)

    def setUp(self):
        Config.DATABASE_PATH = PlatformVisTestConfig.DATABASE_PATH
        Config.UPLOAD_FOLDER = PlatformVisTestConfig.UPLOAD_FOLDER

        if os.path.exists(PlatformVisTestConfig.DATABASE_PATH):
            try:
                os.remove(PlatformVisTestConfig.DATABASE_PATH)
            except Exception:
                pass

        self.app = create_app(PlatformVisTestConfig)
        self.client = self.app.test_client()
        with self.app.app_context():
            init_db()

        # Seed standard verified submission record
        self.sample_sub_id = "platform-vis-sub-001"
        self.sample_submission = {
            "id": self.sample_sub_id,
            "original_filename": "john_doe_resume.pdf",
            "stored_filename": "john_doe_resume.pdf",
            "file_path": "/tmp/john_doe_resume.pdf",
            "file_size": 2048,
            "file_type": "PDF",
            "target_role": "Full Stack Developer",
            "job_description": "We are seeking a developer with Python, JavaScript, SQL, and Docker experience.",
            "status": "completed",
            "clean_text": "Experienced Python and SQL engineer with Git workflow and Flask microservices.",
            "parsed_data": json.dumps({
                "sections": {
                    "skills": "Python, SQL, Git, Flask, Linux",
                    "experience": "Engineered scalable REST APIs using Python and PostgreSQL."
                }
            }),
            "analysis_data": json.dumps({
                "recruiter_review": {"candidate_summary": "Solid backend engineer seeking full stack growth."},
                "categorized_skills": {
                    "technical": ["Python", "SQL", "Git", "Flask"],
                    "soft": ["Problem Solving"]
                },
                "job_description_analysis": {
                    "matched_skills": ["Python", "SQL"],
                    "missing_skills": ["JavaScript", "Docker"]
                }
            }),
            "analysis_status": "complete"
        }
        save_submission(self.sample_submission)

    def tearDown(self):
        if os.path.exists(PlatformVisTestConfig.DATABASE_PATH):
            try:
                os.remove(PlatformVisTestConfig.DATABASE_PATH)
            except Exception:
                pass

    # =========================================================================
    # 1. PUBLIC FRONT PAGE (PART 1, 2, 3)
    # =========================================================================

    def test_public_front_page_hero_and_ctas(self):
        """Public landing page must feature official branding, taglines, and CTAs."""
        resp = self.client.get('/')
        self.assertEqual(resp.status_code, 200)
        content = resp.data.decode('utf-8')

        # Tagline and Core Message
        self.assertIn("From Resume to", content)
        self.assertIn("Career Growth", content)
        self.assertIn("Analyze your resume, discover the skills you need, build your learning roadmap, practice, and track your career growth — all in one place.", content)
        
        # Test backward-compatibility assertions
        self.assertIn("Turn Your Resume Into a Stronger Career Profile", content)
        self.assertIn("Upload your resume and get structured AI-powered feedback", content)

        # Primary and Secondary CTAs
        self.assertIn("Analyze My Resume", content)
        self.assertIn("id=\"heroPrimaryCta\"", content)
        self.assertIn("Explore Career Growth", content)
        self.assertIn("id=\"heroSecondaryCta\"", content)

        # Auth triggers
        self.assertIn("Log In", content)
        self.assertIn("Create Account", content)

    def test_public_front_page_complete_journey(self):
        """Landing page must explain the product without duplicating the app.

        The 10-step platform journey and the module hub were intentionally removed
        from the public page: the authenticated application already carries that
        navigation, and the landing page is a standalone product website.
        """
        resp = self.client.get('/')
        self.assertEqual(resp.status_code, 200)
        content = resp.data.decode('utf-8')

        # The compact public learning loop is present
        for step in ("Roadmap", "Study", "Practice", "Quiz", "Mastery"):
            self.assertIn(step, content)
        # ...and the giant duplicated journey/module cards are not
        self.assertNotIn("The Complete Career Journey", content)
        self.assertNotIn("10-Step Platform Journey", content)

    def test_public_front_page_hero_and_ctas(self):
        """Public landing page must feature official branding, taglines, and CTAs."""
        resp = self.client.get('/')
        self.assertEqual(resp.status_code, 200)
        content = resp.data.decode('utf-8')

        self.assertIn("Resume", content)
        self.assertIn("Turn Your Resume Into a", content)
        self.assertIn("Career Growth Plan", content)
        self.assertIn("target role requires", content)

        # Primary and Secondary CTAs
        self.assertIn("Analyze My Resume", content)
        self.assertIn('id="lpHeroPrimaryCta"', content)
        self.assertIn("See How It Works", content)
        self.assertIn('id="lpHeroSecondaryCta"', content)

    def test_public_front_page_platform_modules(self):
        """The public page must not reproduce the application's module hub."""
        resp = self.client.get('/')
        self.assertEqual(resp.status_code, 200)
        content = resp.data.decode('utf-8')

        self.assertNotIn("Everything You Need to Grow", content)
        for removed in ("1. Resume Analyzer", "2. Career Roadmap",
                        "3. Study Center", "4. Practice Center",
                        "5. Resume Improvements", "6. Progress",
                        "7. Notifications"):
            self.assertNotIn(removed, content)

        # Study/Practice remain live features: no stale "Coming next" gating
        self.assertNotIn("Coming next", content)
        self.assertNotIn("Preparing your learning experience", content)

        # The concepts are still explained, in the new compact product form
        for concept in ("Resume Analysis", "Career Gap Analysis",
                        "Personalized Roadmap"):
            self.assertIn(concept, content)

    # =========================================================================
    # 2. PERSONAL DASHBOARD (PART 4 & PART 5)
    # =========================================================================

    def test_personal_dashboard_with_active_submission(self):
        """Personal dashboard (/dashboard) renders user welcome, Today's Goal, and Career Intelligence."""
        # Initialize career track
        CareerTrackAdapter().initialize_career_track(self.sample_sub_id)

        resp = self.client.get(f'/dashboard?id={self.sample_sub_id}')
        self.assertEqual(resp.status_code, 200)
        content = resp.data.decode('utf-8')

        # Welcome
        self.assertIn("Welcome back,", content)
        self.assertIn("Candidate", content)

        # Today's Goal spotlight
        self.assertIn("TODAY'S GOAL", content)
        self.assertIn("Start Today's Task", content)
        self.assertIn("id=\"startTodayTaskBtn\"", content)

        # Career Intelligence section
        self.assertIn("Career Intelligence", content)
        self.assertIn("Full Stack Developer", content)
        self.assertIn("Current Skills", content)
        self.assertIn("Top Skill Gaps", content)
        self.assertIn("Current Roadmap Stage", content)
        self.assertIn("Next Action", content)

        # Platform modules are reached via the sidebar, not a duplicated hub card
        self.assertNotIn("Everything You Need to Grow", content)
        self.assertIn('id="navStudy"', content)
        self.assertIn('id="navRoadmap"', content)
        self.assertIn('id="navQuiz"', content)

    def test_personal_dashboard_empty_state_without_submission(self):
        """When user visits /dashboard with no submission, render structured empty states (Part 7)."""
        with self.client.session_transaction() as sess:
            sess.clear()

        resp = self.client.get('/dashboard')
        self.assertEqual(resp.status_code, 200)
        content = resp.data.decode('utf-8')

        # Welcome for new user
        self.assertIn("Welcome to", content)
        self.assertIn("ResumeAI", content)

        # Today's Goal empty guidance
        self.assertIn("Analyze your resume to create your career roadmap.", content)
        self.assertIn("Analyze Resume", content)

        # Career Profile empty guidance
        self.assertIn("No career profile yet.", content)
        self.assertIn("Upload your resume to discover your current skills and create your personalized career roadmap.", content)
        self.assertIn("Analyze My Resume", content)

        # Study, Practice, Progress empty guidance
        self.assertIn("Your learning path will appear after your career roadmap is created.", content)
        self.assertIn("Practice sessions will unlock as your learning path develops.", content)
        self.assertIn("Your progress will appear as you learn and practice.", content)

    def test_existing_career_track_dashboard_remains_accessible(self):
        """Verify existing /career/dashboard remains fully accessible with and without submission."""
        # 1. Without submission: renders empty state safely with 200
        with self.client.session_transaction() as sess:
            sess.clear()
        resp_empty = self.client.get('/career/dashboard')
        self.assertEqual(resp_empty.status_code, 200)
        content_empty = resp_empty.data.decode('utf-8')
        self.assertIn("Unlock Your Personalized Career Intelligence", content_empty)
        self.assertIn("Upload your resume to generate a grounded career profile", content_empty)

        # 2. With active submission: renders career profile, skill gaps, roadmap, progress, notifications
        CareerTrackAdapter().initialize_career_track(self.sample_sub_id)
        resp_active = self.client.get(f'/career/dashboard?id={self.sample_sub_id}')
        self.assertEqual(resp_active.status_code, 200)
        content_active = resp_active.data.decode('utf-8')
        self.assertIn("Career Intelligence", content_active)
        self.assertIn("Full Stack Developer", content_active)
        self.assertIn("Skill Gaps", content_active)
        self.assertIn("Roadmap", content_active)
        self.assertIn("Progress", content_active)
        self.assertIn("Notifications", content_active)

    def test_dashboard_and_career_dashboard_are_distinct_routes(self):
        """Verify /dashboard and /career/dashboard are distinct endpoints (no duplicate or unwanted redirect)."""
        resp_dash = self.client.get('/dashboard')
        self.assertEqual(resp_dash.status_code, 200)
        resp_career = self.client.get('/career/dashboard')
        self.assertEqual(resp_career.status_code, 200)
        # Endpoints serve distinct content structures
        self.assertNotEqual(resp_dash.data, resp_career.data)

    # =========================================================================
    # 3. GLOBAL NAVIGATION (PART 6)
    # =========================================================================

    def test_global_navigation_links_present(self):
        """All requested navigation items and action buttons must be present in layout.

        These live in the authenticated application layout. The public landing page
        is a standalone website composition and intentionally renders none of them.
        """
        resp = self.client.get('/dashboard')
        self.assertEqual(resp.status_code, 200)
        content = resp.data.decode('utf-8')

        self.assertIn("id=\"navDashboard\"", content)
        # Resume Analyzer is intentionally absent from the authenticated sidebar:
        # it is a separate public-facing stage reached from the landing page.
        self.assertNotIn("id=\"navAnalysis\"", content)
        self.assertIn("id=\"navCareer\"", content)
        self.assertIn("id=\"navRoadmap\"", content)
        self.assertIn("id=\"navStudy\"", content)
        self.assertIn("id=\"navPractice\"", content)
        self.assertIn("id=\"navImprovements\"", content)
        self.assertIn("id=\"navProgress\"", content)
        self.assertIn("id=\"navNotifications\"", content)
        self.assertIn("id=\"navProfile\"", content)
        self.assertIn("id=\"headerAnalyzeBtn\"", content)

    # =========================================================================
    # 4. AI FAILURE / STANDBY RESILIENCE (PART 9)
    # =========================================================================

    def test_personal_dashboard_resilience_when_ai_failed(self):
        """When AI analysis failed, Personal Dashboard still loads using verified deterministic resume data."""
        failed_sub_id = "platform-vis-failed-002"
        failed_submission = {
            "id": failed_sub_id,
            "original_filename": "failed_resume.docx",
            "stored_filename": "failed_resume.docx",
            "file_path": "/tmp/failed_resume.docx",
            "file_size": 1800,
            "file_type": "DOCX",
            "target_role": "Backend Developer",
            "job_description": "",
            "status": "document_processed_analysis_failed",
            "clean_text": "Python SQL Git developer with microservice architecture experience.",
            "parsed_data": json.dumps({
                "sections": {
                    "skills": "Python, SQL, Git",
                    "experience": "Developed backend systems."
                }
            }),
            "analysis_data": json.dumps({"error": "LLM API HTTP 429 error: Rate limit or quota exhausted."}),
            "analysis_status": "failed"
        }
        save_submission(failed_submission)
        CareerTrackAdapter().initialize_career_track(failed_sub_id)

        resp = self.client.get(f'/dashboard?id={failed_sub_id}')
        self.assertEqual(resp.status_code, 200)
        content = resp.data.decode('utf-8')

        # Must display deterministic AI standby notice without breaking
        self.assertIn("Deterministic Career Mode Active", content)
        self.assertIn("AI analysis is currently unavailable. Your career information is still available using verified resume data.", content)
        self.assertIn("Backend Developer", content)
        self.assertIn("Python", content)

    # =========================================================================
    # 5. INVARIANT: ZERO EXTERNAL API CALLS
    # =========================================================================

    def test_zero_external_api_calls_invariant(self):
        """Rendering landing page and dashboard must make zero live external/LLM calls."""
        with patch("urllib.request.urlopen") as mock_urlopen, \
             patch("http.client.HTTPConnection.request") as mock_http, \
             patch("http.client.HTTPSConnection.request") as mock_https:

            resp_home = self.client.get('/')
            self.assertEqual(resp_home.status_code, 200)

            resp_dash = self.client.get(f'/dashboard?id={self.sample_sub_id}')
            self.assertEqual(resp_dash.status_code, 200)

            resp_career = self.client.get(f'/career/dashboard?id={self.sample_sub_id}')
            self.assertEqual(resp_career.status_code, 200)

            mock_urlopen.assert_not_called()
            mock_http.assert_not_called()
            mock_https.assert_not_called()

    # =========================================================================
    # 6. RESUME ANALYZER AS PRIMARY PROCESS & USER JOURNEY
    # =========================================================================

    def test_dashboard_resume_analyzer_is_first_and_primary_process(self):
        """Dashboard must prominently present Resume Analyzer as the FIRST and PRIMARY process."""
        resp = self.client.get('/dashboard')
        self.assertEqual(resp.status_code, 200)
        content = resp.data.decode('utf-8')

        # The analyzer is a separate page reached from It's Me, not a duplicated
        # first-class process embedded in the personal hub (Part 5).
        self.assertIn("RESUME ANALYZER", content)
        self.assertIn("Separate page", content)
        self.assertIn("Resume Analyzer", content)
        self.assertIn("Upload your resume and unlock your personalized career journey.", content)
        self.assertIn("id=\"dashHeroAnalyzeBtn\"", content)
        self.assertIn("Analyze My Resume", content)

        # Supporting points
        self.assertIn("PDF / DOCX support", content)
        self.assertIn("AI-powered analysis", content)
        self.assertIn("Skills detection", content)
        self.assertIn("ATS / keyword analysis", content)
        self.assertIn("Resume structure analysis", content)
        self.assertIn("Evidence-grounded recommendations", content)
        self.assertIn("Career roadmap generation", content)

    def test_dashboard_does_not_duplicate_navigation(self):
        """Part 27 / Role 1: the personal hub must NOT restate the navigation.

        The 10-step journey card and the 'Everything You Need to Grow' module
        hub enumerate exactly what the sidebar already provides. They belong on
        the public landing page, not on the user's personal dashboard.
        """
        resp = self.client.get('/dashboard')
        self.assertEqual(resp.status_code, 200)
        content = resp.data.decode('utf-8')

        # No duplicated journey / module enumerations on the personal hub
        self.assertNotIn('id="productFlowSection"', content)
        self.assertNotIn('dashFlowStepStudy', content)
        self.assertNotIn("10-Step Platform Journey", content)
        self.assertNotIn("Everything You Need to Grow", content)
        self.assertNotIn("10. Notifications", content)

        # Navigation itself still provides those destinations
        self.assertIn('id="navStudy"', content)
        self.assertIn('id="navQuiz"', content)
        self.assertIn('id="navRoadmap"', content)
        self.assertIn('id="navExplore"', content)

    def test_dashboard_is_labelled_its_me(self):
        """Part 4 / Role 6: the personal home is presented as 'It's Me'."""
        resp = self.client.get('/dashboard')
        self.assertEqual(resp.status_code, 200)
        content = resp.data.decode('utf-8')
        self.assertIn("It's Me", content)
        self.assertIn('id="navDashboard"', content)

    def test_dashboard_gamification_streak_and_xp(self):
        """Dashboard must display truthful Streak / XP gamification state."""
        resp = self.client.get('/dashboard')
        self.assertEqual(resp.status_code, 200)
        content = resp.data.decode('utf-8')

        self.assertIn("0 Day Streak", content)
        self.assertIn("0 XP", content)
        self.assertIn("Complete your first learning activity today to start your streak!", content)

    def test_dashboard_quote_banner(self):
        """Dashboard top bar must display deterministic quote with quote container."""
        resp = self.client.get('/dashboard')
        self.assertEqual(resp.status_code, 200)
        content = resp.data.decode('utf-8')

        self.assertIn("id=\"dashQuoteContainer\"", content)
        self.assertIn("DAILY MOTIVATION", content)
        self.assertIn("💬", content)

    def test_dashboard_footer_is_below_content_not_beside_it(self):
        """The footer must sit in the normal vertical workspace flow, after the
        dashboard content, and never as a right-hand column of the layout shell."""
        from bs4 import BeautifulSoup

        resp = self.client.get('/dashboard')
        self.assertEqual(resp.status_code, 200)
        content = resp.data.decode('utf-8')
        soup = BeautifulSoup(content, 'html.parser')

        footer = soup.select_one('footer.ref-app-footer')
        self.assertIsNotNone(footer, "Authenticated pages must render the footer")

        # Must live inside the workspace wrapper, NOT directly in the row-flex
        # shell (that placement rendered it as a third column on the right).
        self.assertIn('ref-workspace-wrapper',
                      (footer.parent.get('class') or []),
                      "Footer must be a child of .ref-workspace-wrapper")

        shell = soup.select_one('.ref-layout-shell')
        self.assertNotIn(footer, shell.find_all(recursive=False),
                         "Footer must not be a direct child of the layout shell")

        # Ordering: footer follows the main workspace content.
        wrapper = soup.select_one('.ref-workspace-wrapper')
        children = wrapper.find_all(recursive=False)
        ids = [(c.get('id') or '') for c in children]
        main_idx = next(i for i, c in enumerate(children)
                        if c.get('id') == 'mainContent')
        foot_idx = children.index(footer)
        self.assertGreater(foot_idx, main_idx,
                           "Footer must render after the main content")

        # Must never be trapped inside a dashboard card grid.
        for grid in ('dash-top-row', 'dash-two-col',
                     'dash-lower-cards-grid', 'dash-master-container'):
            self.assertIsNone(footer.find_parent(class_=grid),
                              f"Footer must not sit inside .{grid}")

        # Must not intrude on the sidebar.
        self.assertIsNone(footer.find_parent(class_='ref-sidebar'))

        # Normal flow only: no fixed/sticky footer covering content.
        style = (footer.get('style') or '').lower()
        self.assertNotIn('position: fixed', style)
        self.assertNotIn('position:fixed', style)
        self.assertNotIn('position: sticky', style)

        # Footer content is unchanged.
        text = footer.get_text(' ', strip=True)
        for expected in ('ResumeAI', 'Analyze', 'Learn', 'Grow',
                         'Build Your Future', '2026 ResumeAI',
                         'Privacy', 'Terms', 'Help'):
            self.assertIn(expected, text)

        # Sidebar navigation is untouched.
        sidebar = soup.select_one('aside.ref-sidebar')
        for label in ("It's Me", 'Career Intelligence', 'Roadmap',
                      'Study Center', 'Practice', 'Quiz', 'Explore',
                      'Improvements', 'Progress', 'Notifications', 'Settings'):
            self.assertIn(label, sidebar.get_text(' ', strip=True))

    def test_dashboard_width_correction_preserved(self):
        """The approved It's Me workspace-width correction must remain intact."""
        resp = self.client.get('/dashboard')
        self.assertEqual(resp.status_code, 200)
        content = resp.data.decode('utf-8')

        self.assertIn('.ref-workspace-main:has(> #dashMasterContainer)',
                      content)
        self.assertIn('max-width: none', content)

    def test_dashboard_template_div_tags_are_balanced(self):
        """A stray closing </div> in the dashboard would close the workspace
        wrapper early and eject the footer into the shell as a side column."""
        import re
        import os

        path = os.path.join(str(Config.BASE_DIR), 'templates',
                            'personal_dashboard.html')
        with open(path, 'r', encoding='utf-8') as fh:
            src = fh.read()

        start = src.find('{% block content %}')
        self.assertGreater(start, -1, "Dashboard must define a content block")
        end = src.rfind('{% endblock %}')
        body = src[start:end if end > start else len(src)]

        depth = sum(len(re.findall(r'<div\b', line))
                    - len(re.findall(r'</div>', line))
                    for line in body.split('\n'))
        self.assertEqual(depth, 0,
                         "Dashboard content block must have balanced div tags")

    def test_analyzer_page_renders_with_modern_ui(self):
        """GET /analyzer must render the modern Resume Analyzer intake page."""
        resp = self.client.get('/analyzer')
        self.assertEqual(resp.status_code, 200)
        content = resp.data.decode('utf-8')

        self.assertIn("Resume Analyzer", content)
        self.assertIn("Turn your resume into a personalized career plan.", content)
        self.assertIn("Upload Your Resume", content)
        self.assertIn("Drop your PDF or DOCX here", content)
        self.assertIn("Choose Resume", content)
        self.assertIn("PDF", content)
        self.assertIn("DOCX", content)
        self.assertIn("Target Job Role", content)
        self.assertIn("Analyze My Resume", content)
        self.assertIn("Return to Dashboard", content)

    def test_analysis_report_return_to_dashboard(self):
        """GET /analyze must provide 'Return to Dashboard' linking to /dashboard."""
        resp = self.client.get(f'/analyze?id={self.sample_sub_id}')
        self.assertEqual(resp.status_code, 200)
        content = resp.data.decode('utf-8')

        self.assertIn("Return to Dashboard", content)
        self.assertIn("href=\"/dashboard\"", content)
        self.assertIn("Upload Another Resume", content)
        self.assertIn("href=\"/analyzer\"", content)
        self.assertIn("Resume Health", content)


if __name__ == '__main__':
    unittest.main()
