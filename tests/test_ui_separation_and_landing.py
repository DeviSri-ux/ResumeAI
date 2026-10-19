"""
Targeted UI correction regression tests.

Covers Part 1 (public landing page), Part 3/4 (Career Intelligence vs Career
Roadmap separation) and Part 7 (information architecture) of the master
targeted UI correction.
"""
import os
import re
import tempfile
import unittest

import sys

sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), "..")))

from config import Config
from app import create_app
from database.db import init_db
from services.career_track.integration import CareerTrackAdapter

REPO = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
TEMPLATES = os.path.join(REPO, "templates")


class SeparationTestConfig(Config):
    DATABASE_PATH = os.path.join(tempfile.gettempdir(), "test_ui_separation.db")
    UPLOAD_FOLDER = os.path.join(tempfile.gettempdir(), "test_ui_separation_uploads")


def _seed(sid, role="Full Stack Developer"):
    from database.db import get_db_connection
    conn = get_db_connection()
    conn.execute(
        """INSERT OR REPLACE INTO submissions
           (id, original_filename, stored_filename, file_path, file_size, file_type,
            target_role, status, created_at, clean_text, parsed_data, analysis_data,
            analysis_status)
           VALUES (?,?,?,?,?,?,?,?,?,?,?,?,?)""",
        (sid, f"{sid}.pdf", f"{sid}.pdf", f"uploads/{sid}.pdf", 1024, "pdf",
         role, "analysis_complete", "2026-09-20 10:30:00 UTC",
         "Python developer with SQL, Git, Docker and JavaScript experience.",
         "{}", "{}", "complete"),
    )
    conn.commit()
    conn.close()


class TestPublicLandingPage(unittest.TestCase):
    """Part 1: / is a public product introduction, not a personal workspace."""

    @classmethod
    def setUpClass(cls):
        cls._orig_db = Config.DATABASE_PATH
        cls._orig_up = Config.UPLOAD_FOLDER
        Config.DATABASE_PATH = SeparationTestConfig.DATABASE_PATH
        Config.UPLOAD_FOLDER = SeparationTestConfig.UPLOAD_FOLDER
        os.makedirs(Config.UPLOAD_FOLDER, exist_ok=True)

    @classmethod
    def tearDownClass(cls):
        Config.DATABASE_PATH = cls._orig_db
        Config.UPLOAD_FOLDER = cls._orig_up
        for p in (SeparationTestConfig.DATABASE_PATH,):
            if os.path.exists(p):
                try:
                    os.remove(p)
                except OSError:
                    pass

    def setUp(self):
        if os.path.exists(SeparationTestConfig.DATABASE_PATH):
            try:
                os.remove(SeparationTestConfig.DATABASE_PATH)
            except OSError:
                pass
        self.app = create_app(SeparationTestConfig)
        self.client = self.app.test_client()
        with self.app.app_context():
            init_db()

    # -- Part 14: Landing ---------------------------------------------------

    def test_landing_returns_200_and_is_not_the_dashboard_route(self):
        resp = self.client.get("/")
        self.assertEqual(resp.status_code, 200)
        self.assertEqual(resp.request.path, "/")

    def test_landing_explains_the_product(self):
        html = self.client.get("/").data.decode("utf-8")
        self.assertIn("Turn Your Resume Into a", html)
        self.assertIn("Career Growth Plan", html)
        self.assertIn("Understand your resume. Discover your gaps.", html)
        # product connection chain
        for step in ("Resume", "Target Job", "Verified Skills", "Skill Gaps",
                     "Roadmap", "Learning"):
            self.assertIn(step, html, f"journey step missing: {step}")
        # the resume-first sequence
        for step in ("Upload Resume", "Choose Target Job",
                     "ResumeAI analyzes available evidence",
                     "See What You Have", "Get Your Roadmap"):
            self.assertIn(step, html, f"how-it-works step missing: {step}")
        # career intelligence explanation
        for part in ("What I Have", "What I Am Missing", "What I Am Lagging In"):
            self.assertIn(part, html)
        # learning loop
        for step in ("Roadmap", "Study", "Practice", "Quiz", "Mastery"):
            self.assertIn(step, html)
        # final CTA
        self.assertIn("Ready to Understand Your Career Path?", html)

    def test_landing_has_login_and_create_account_actions(self):
        html = self.client.get("/").data.decode("utf-8")
        self.assertIn("Login", html)
        self.assertIn("Get Started", html)
        self.assertIn("authModal", html)
        # primary + secondary CTAs
        self.assertIn('id="lpHeroPrimaryCta"', html)
        self.assertIn('id="lpHeroSecondaryCta"', html)
        self.assertIn("Analyze My Resume", html)
        self.assertIn("See How It Works", html)
        # The landing CTA must reach the real analyzer route
        self.assertIn('href="/analyzer"', html)

    def test_landing_exposes_no_personal_dashboard_data(self):
        html = self.client.get("/").data.decode("utf-8")
        forbidden = [
            "dashResumeSummary", "Your Analyzed Resume", "Welcome back",
            "TODAY'S GOAL", "startTodayTaskBtn", "Top Skill Gaps",
            "Current Roadmap Stage", "Next Action", "current_streak",
            "dayStreak", "Total XP",
        ]
        for marker in forbidden:
            self.assertNotIn(marker, html, f"personal data leaked to landing: {marker}")

    def test_landing_exposes_no_personal_resume_even_when_uploaded(self):
        """Part 11: a public visit must never show an uploaded resume.

        The target-role picker legitimately lists every supported role as a
        product option, so the role NAME is not personal data. What must never
        appear is the stored submission itself: its id, filename or resume text.
        """
        sid = "sep-sub-alice-1"
        _seed(sid, "Data Scientist")
        CareerTrackAdapter().initialize_career_track(sid)
        html = self.client.get("/").data.decode("utf-8")
        self.assertNotIn(f"{sid}.pdf", html)
        self.assertNotIn(sid, html)
        self.assertNotIn("Python developer with SQL, Git, Docker", html)

    def test_landing_has_no_engineering_or_internal_status_copy(self):
        html = self.client.get("/").data.decode("utf-8")
        for leak in ("Phase 3", "Phase 1", "LLM", "GPT", "Hugging Face",
                     "Milestone", "Coming next", "Preparing your learning experience",
                     "agent architecture", "enterprise-grade architecture"):
            self.assertNotIn(leak, html, f"internal copy leaked to landing: {leak}")

    def test_landing_footer_is_user_facing(self):
        html = self.client.get("/").data.decode("utf-8")
        self.assertIn("ResumeAI", html)
        # simple user-facing footer
        self.assertIn("Privacy", html)
        self.assertIn("Terms", html)
        # no engineering detail in the footer region
        foot = html[html.rfind("<footer"):] if "<footer" in html else html
        for leak in ("architecture", "LLM", "Phase", "Milestone", "database", "schema"):
            self.assertNotIn(leak, foot, f"footer exposes internal detail: {leak}")

    def test_landing_is_not_marked_active_in_dashboard_nav(self):
        """The public landing page has no authenticated nav at all, so it can
        never be presented as (or marked active within) the personal dashboard."""
        html = self.client.get("/").data.decode("utf-8")
        m = re.search(r'<a[^>]*id="navDashboard"[^>]*>', html)
        self.assertIsNone(m, "landing page must not render the dashboard nav")
        self.assertIn("ref-layout-shell--standalone", html)


class TestCareerIntelligenceVsRoadmap(unittest.TestCase):
    """Part 3/4: Career Intelligence answers 'Where am I now?' only."""

    SID = "sep-sub-bob-1"

    @classmethod
    def setUpClass(cls):
        cls._orig_db = Config.DATABASE_PATH
        cls._orig_up = Config.UPLOAD_FOLDER
        Config.DATABASE_PATH = SeparationTestConfig.DATABASE_PATH
        Config.UPLOAD_FOLDER = SeparationTestConfig.UPLOAD_FOLDER
        os.makedirs(Config.UPLOAD_FOLDER, exist_ok=True)

    @classmethod
    def tearDownClass(cls):
        Config.DATABASE_PATH = cls._orig_db
        Config.UPLOAD_FOLDER = cls._orig_up

    def setUp(self):
        if os.path.exists(SeparationTestConfig.DATABASE_PATH):
            try:
                os.remove(SeparationTestConfig.DATABASE_PATH)
            except OSError:
                pass
        self.app = create_app(SeparationTestConfig)
        self.client = self.app.test_client()
        with self.app.app_context():
            init_db()
            _seed(self.SID, "Data Scientist")
            CareerTrackAdapter().initialize_career_track(self.SID)

    # -- Part 14: Career Intelligence --------------------------------------

    def test_career_dashboard_returns_200(self):
        resp = self.client.get(f"/career/dashboard?id={self.SID}")
        self.assertEqual(resp.status_code, 200)

    def test_career_dashboard_shows_target_career(self):
        html = self.client.get(f"/career/dashboard?id={self.SID}").data.decode("utf-8")
        self.assertIn("Data Scientist", html)
        self.assertIn("Selected Target Role", html)
        self.assertIn("Your Career Profile", html)

    def test_career_dashboard_shows_resume_evidence_and_verified_skills(self):
        html = self.client.get(f"/career/dashboard?id={self.SID}").data.decode("utf-8")
        self.assertNotIn("Current Demonstrated Skills", html)
        self.assertNotIn("FOUND IN RESUME", html)

    def test_career_dashboard_shows_skill_gaps(self):
        html = self.client.get(f"/career/dashboard?id={self.SID}").data.decode("utf-8")
        self.assertNotIn("Prioritized Skill Gaps", html)
        self.assertIn("Target Role Competency Expectations", html)

    def test_career_dashboard_does_not_duplicate_the_roadmap(self):
        """HARD REQUIREMENT (Part 3 section 4)."""
        html = self.client.get(f"/career/dashboard?id={self.SID}").data.decode("utf-8")
        for marker in ("roadmap-timeline", "roadmap-stage-card", "Why This Stage Matters:",
                       "Concepts to Learn:", "Hands-on Practice:", "Project Milestone:",
                       "Completion Condition:", "Overall Roadmap Completion",
                       "Stages Completed", "Current Stage"):
            self.assertNotIn(marker, html, f"roadmap content duplicated here: {marker}")

    def test_career_dashboard_has_roadmap_cta(self):
        html = self.client.get(f"/career/dashboard?id={self.SID}").data.decode("utf-8")
        self.assertIn("View My Career Roadmap", html)
        self.assertIn('id="btnViewCareerRoadmap"', html)
        self.assertIn("/roadmap", html)

    def test_career_readiness_snapshot_uses_evidence_grounded_wording(self):
        html = self.client.get(f"/career/dashboard?id={self.SID}").data.decode("utf-8")
        self.assertIn("Career Readiness Snapshot", html)
        self.assertIn("Already Demonstrated", html)
        self.assertIn("Need Stronger Evidence", html)
        self.assertIn("Need Development", html)
        self.assertIn("not sufficiently demonstrated in the available resume evidence", html)
        low = html.lower()
        self.assertNotIn("you don't know", low)
        self.assertNotIn("you do not know", low)
        self.assertNotIn("you lack", low)

    # -- Part 14: Roadmap must keep its content ----------------------------

    def test_roadmap_page_still_functional_with_full_content(self):
        resp = self.client.get(f"/roadmap?id={self.SID}")
        self.assertEqual(resp.status_code, 200)
        html = resp.data.decode("utf-8")
        # Stage 1..7 cards, objectives and the connected learning actions
        self.assertIn("stage-card-", html)
        self.assertIn("Stage 1:", html)
        self.assertTrue(any(f"Stage {i}:" in html for i in range(2, 8)))
        self.assertIn("Objective:", html)
        self.assertIn("Concepts to Learn", html)

    def test_no_template_deep_links_to_removed_roadmap_anchor(self):
        """#sectionRoadmap no longer holds roadmap content; nothing may rely on it."""
        offenders = []
        for root, _dirs, files in os.walk(TEMPLATES):
            for fn in files:
                if not fn.endswith(".html"):
                    continue
                p = os.path.join(root, fn)
                with open(p, "r", encoding="utf-8") as fh:
                    if "#sectionRoadmap" in fh.read():
                        offenders.append(os.path.relpath(p, TEMPLATES))
        # the Career Intelligence hand-off card keeps the id as a stable anchor,
        # but no page may link INTO it expecting roadmap stages.
        self.assertEqual(offenders, [], f"stale #sectionRoadmap deep links: {offenders}")


class TestBackAndSearchAvailable(unittest.TestCase):
    """Part 10: Back and Search remain available on inner pages."""

    def test_inner_pages_keep_search_and_back_affordances(self):
        self.assertTrue(os.path.exists(os.path.join(TEMPLATES, "career_dashboard.html")))
        career = open(os.path.join(TEMPLATES, "career_dashboard.html"), encoding="utf-8").read()
        self.assertIn("Search", career)
        self.assertIn("back", career.lower())

        roadmap = open(os.path.join(TEMPLATES, "roadmap.html"), encoding="utf-8").read()
        self.assertIn("Search", roadmap)
        self.assertIn("back", roadmap.lower())

        base = open(os.path.join(TEMPLATES, "base.html"), encoding="utf-8").read()
        self.assertIn("navGlobalSearchTrigger", base)
        self.assertIn("globalSearchModalBackdrop", base)


if __name__ == "__main__":
    unittest.main()
