"""
Public landing page tests (landing page UI transformation).

Covers:
  - Part 1  : the landing page has NO authenticated sidebar
  - Part 1  : authenticated pages KEEP the sidebar (regression guard)
  - Part 2  : standalone full-width website composition is used
  - Part 3  : white top navigation with ResumeAI branding, no app nav
  - Part 4-7: hero, features, split section
  - Part 10 : the 10-step platform journey is NOT on the landing page
  - Part 11 : "Everything You Need to Grow" module hub is NOT duplicated
  - Part 13/14: final CTA and simple footer
  - Part 15 : no internal/engineering wording is exposed
  - Part 17 : CTAs point at real existing routes, no fake routes
  - Part 21 : landing page exposes no personal or fabricated data
"""
import os
import re
import sys
import tempfile
import unittest

sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), "..")))

from config import Config
from app import create_app
from database.db import init_db
from database.auth_db import create_user


class LandingTestConfig(Config):
    DATABASE_PATH = os.path.join(tempfile.gettempdir(), "test_landing.db")
    UPLOAD_FOLDER = os.path.join(tempfile.gettempdir(), "test_landing_uploads")


AUTH_PAGES = ["/dashboard", "/roadmap", "/study", "/practice", "/quiz",
              "/explore", "/career/dashboard"]


class TestPublicLandingPage(unittest.TestCase):

    @classmethod
    def setUpClass(cls):
        cls._db = Config.DATABASE_PATH
        cls._up = Config.UPLOAD_FOLDER
        Config.DATABASE_PATH = LandingTestConfig.DATABASE_PATH
        Config.UPLOAD_FOLDER = LandingTestConfig.UPLOAD_FOLDER
        os.makedirs(LandingTestConfig.UPLOAD_FOLDER, exist_ok=True)

    @classmethod
    def tearDownClass(cls):
        Config.DATABASE_PATH = cls._db
        Config.UPLOAD_FOLDER = cls._up
        if os.path.exists(LandingTestConfig.DATABASE_PATH):
            try:
                os.remove(LandingTestConfig.DATABASE_PATH)
            except OSError:
                pass

    def setUp(self):
        # Fresh database per test so account creation is deterministic.
        if os.path.exists(LandingTestConfig.DATABASE_PATH):
            try:
                os.remove(LandingTestConfig.DATABASE_PATH)
            except OSError:
                pass
        self.app = create_app(LandingTestConfig)
        self.client = self.app.test_client()
        with self.app.app_context():
            init_db()
            create_user("ws-nav@example.com", "Passw0rd!23", "Nav Tester")

    def _login(self):
        self.client.post(
            "/auth/login",
            json={"email": "ws-nav@example.com", "password": "Passw0rd!23"},
            headers={"X-Requested-With": "XMLHttpRequest"},
        )

    def _landing(self):
        resp = self.client.get("/")
        self.assertEqual(resp.status_code, 200)
        return resp.data.decode("utf-8")

    # ---------------- Part 1: no sidebar on landing ----------------

    def test_landing_page_returns_200(self):
        self.assertEqual(self.client.get("/").status_code, 200)

    def test_landing_page_has_no_authenticated_sidebar(self):
        html = self._landing()
        self.assertNotIn('id="globalSidebar"', html)
        self.assertNotIn('class="ref-sidebar"', html)
        self.assertIn("ref-layout-shell--standalone", html)

    def test_landing_page_has_no_authenticated_navigation(self):
        html = self._landing()
        for nav_id in ("navDashboard", "navStudy", "navPractice", "navQuiz",
                       "navExplore", "navSettings", "navCareer", "navRoadmap"):
            self.assertNotIn(f'id="{nav_id}"', html, f"{nav_id} leaked onto landing")
        # Authenticated labels must not appear as navigation
        self.assertNotIn("It's Me", html)
        self.assertNotIn("Study Center", html)

    def test_authenticated_pages_keep_their_sidebar(self):
        """Part 1: removing the sidebar from landing must not affect the app."""
        for path in AUTH_PAGES:
            with self.subTest(page=path):
                resp = self.client.get(path)
                self.assertEqual(resp.status_code, 200)
                html = resp.data.decode("utf-8")
                self.assertIn('id="globalSidebar"', html)
                self.assertIn('id="navDashboard"', html)
                self.assertNotIn("ref-layout-shell--standalone", html)

    # ---------------- Part 2/3: website composition + white nav ----------------

    def test_landing_uses_the_standalone_website_layout(self):
        html = self._landing()
        self.assertIn('class="lp-nav"', html)
        self.assertIn('class="lp-hero"', html)
        self.assertIn('class="lp-cta"', html)
        self.assertIn('class="lp-footer"', html)
        self.assertIn("landing.css", html)

    def test_white_top_navigation_with_resumeai_branding(self):
        html = self._landing()
        self.assertIn("Resume", html)
        self.assertIn("AI", html)
        self.assertIn("How It Works", html)
        self.assertIn("Career Growth", html)
        self.assertIn("Features", html)
        self.assertIn("Login", html)
        self.assertIn("Get Started", html)

    # ---------------- Part 4-6: hero ----------------

    def test_hero_has_the_required_copy_and_ctas(self):
        html = self._landing()
        self.assertIn("Turn Your Resume Into a", html)
        self.assertIn("Career Growth Plan", html)
        self.assertIn("target role requires", html)
        self.assertIn("Analyze My Resume", html)
        self.assertIn("See How It Works", html)

    def test_hero_visual_is_resume_ai_specific(self):
        """Part 5: the visual must communicate the ResumeAI concept."""
        html = self._landing()
        for marker in ("Your Resume", "Career Analysis", "What I Have",
                       "What I Am Missing", "What I Am Lagging In", "Your Roadmap"):
            self.assertIn(marker, html, f"missing hero visual stage: {marker}")

    # ---------------- Part 7: first white section ----------------

    def test_first_white_section_lists_the_three_benefits(self):
        html = self._landing()
        self.assertIn("Everything Starts With Understanding Your Resume", html)
        self.assertIn("Resume Analysis", html)
        self.assertIn("Career Gap Analysis", html)
        self.assertIn("Personalized Roadmap", html)

    # ---------------- Part 8: split section ----------------

    def test_split_section_states_have_missing_and_next(self):
        html = self._landing()
        self.assertIn("Know What You Have", html)
        self.assertIn("Know What You're Missing", html)
        self.assertIn("Know What To Do Next", html)
        for link_step in ("Target Job", "Verified Skills", "Skill Gaps", "Roadmap", "Learning"):
            self.assertIn(link_step, html)

    # ---------------- Part 9: compact learning flow ----------------

    def test_learning_flow_is_compact_and_complete(self):
        html = self._landing()
        for step in ("Roadmap", "Study", "Practice", "Quiz", "Mastery"):
            self.assertIn(step, html)

    def test_learning_flow_is_not_a_ten_step_journey_card(self):
        """Part 9: keep it simple, not a 10-step module list."""
        html = self._landing()
        self.assertNotIn("10-Step Platform Journey", html)
        for absent in ("7. Practice", "8. Improvements", "9. Progress",
                       "10. Notifications"):
            self.assertNotIn(absent, html)

    # ---------------- Part 11: no duplicated module hub ----------------

    def test_does_not_duplicate_the_module_hub(self):
        html = self._landing()
        self.assertNotIn("Everything You Need to Grow", html)
        self.assertNotIn('id="productFlowSection"', html)

    # ---------------- Part 12: personalization explanation ----------------

    def test_resume_comes_first_explains_the_sequence(self):
        html = self._landing()
        self.assertIn("Your Resume Comes First", html)
        for step in ("Upload Resume", "Choose Target Job",
                     "ResumeAI analyzes available evidence",
                     "See What You Have",                      "See What You're Missing",
                     "Get Your Roadmap"):
            self.assertIn(step, html)

    # ---------------- Part 13/14: CTA + footer ----------------

    def test_final_cta_and_simple_footer(self):
        html = self._landing()
        self.assertIn("Ready to Understand Your Career Path?", html)
        self.assertIn("Start with your resume", html)
        self.assertIn("Understand your resume. Discover your gaps.", html)
        self.assertIn("Privacy", html)
        self.assertIn("Terms", html)

    # ---------------- Part 15: no internal wording ----------------

    def test_no_internal_or_engineering_wording_is_exposed(self):
        html = self._landing()
        for forbidden in ("milestone", "Milestone", "LLM", "Phase 3", "build-2026",
                          "database", "Database", "API key", "endpoint",
                          "adaptive engine", "Connected Engine", "deterministic"):
            self.assertNotIn(forbidden, html, f"internal wording exposed: {forbidden}")

    def test_no_reference_business_content(self):
        """The reference image supplied UI language only, never content."""
        html = self._landing().lower()
        for forbidden in ("zeetoly", "plumb", "plumber", "our services",
                          "customer reviews", "repairs"):
            self.assertNotIn(forbidden, html, f"reference content leaked: {forbidden}")

    # ---------------- Part 21: no personal or fake data ----------------

    def test_landing_exposes_no_personal_data(self):
        html = self._landing()
        for forbidden in ("Day Streak", "Total XP", "Your Analyzed Resume",
                          "Verified Skills</div>", "Notifications",
                          "Resume not analyzed yet", "My Career Status",
                          "My Learning Progress"):
            self.assertNotIn(forbidden, html, f"personal data leaked: {forbidden}")

    def test_landing_shows_no_fabricated_scores(self):
        """Part 24: no hard-coded streak/XP/progress on the public page."""
        html = self._landing()
        for fake in ("400 XP", "7 Day Streak", "80% progress"):
            self.assertNotIn(fake, html)
        # No XP/streak style personal metrics at all in the landing markup
        self.assertNotRegex(html, r"\d+\s*XP")

    # ---------------- Part 17: real routes only ----------------

    def test_ctas_point_to_real_existing_routes(self):
        html = self._landing()
        # The analyzer is a real route, not a made-up link.
        self.assertIn('href="/analyzer"', html)
        # Login / Get Started reuse the real account modal, not fake routes.
        self.assertIn('id="authModal"', html)
        self.assertIn('action="/auth/login"', html)
        self.assertIn("data-open-auth", html)
        # Anchor navigation targets must exist on the page
        for anchor in ("how-it-works", "career-growth", "features"):
            self.assertIn(f'id="{anchor}"', html)
            self.assertIn(f'href="#{anchor}"', html)

    def test_analyzer_route_still_works(self):
        self.assertEqual(self.client.get("/analyzer").status_code, 200)

    def test_landing_uses_landing_stylesheet_only(self):
        html = self._landing()
        self.assertIn("css/landing.css", html)
        # The authenticated app stylesheet is still loaded by base.html
        self.assertIn("css/style.css", html)

    # ---------------- "My Workspace" removed from landing nav ----------------

    def _auth_landing(self):
        self._login()
        resp = self.client.get("/")
        self.assertEqual(resp.status_code, 200)
        return resp.data.decode("utf-8")

    def _auth_nav(self):
        """The authenticated landing navigation action region only."""
        html = self._auth_landing()
        m = re.search(r'<div class="lp-nav-actions">(.*?)</div>', html, re.S)
        self.assertIsNotNone(m, "landing nav actions region not found")
        return m.group(1)

    # Test 1: "My Workspace" does not exist in the authenticated landing nav
    def test_my_workspace_text_is_gone_from_navigation(self):
        self.assertNotIn("My Workspace", self._auth_nav())

    # Test 2: lpNavMyWorkspace does not exist
    def test_my_workspace_element_is_gone(self):
        self.assertNotIn('id="lpNavMyWorkspace"', self._auth_landing())

    # Test 3: lpNavSep does not exist
    def test_separator_element_is_gone(self):
        self.assertNotIn('id="lpNavSep"', self._auth_landing())

    # Test 4: no "/" separator between navigation items
    def test_separator_slash_is_gone_from_navigation(self):
        nav = self._auth_nav()
        self.assertNotIn("lp-nav-sep", nav)
        self.assertNotIn(">/<", nav.replace("> <", "><"))
        self.assertNotIn("/ /", nav)

    # Test 5: Sign In still exists
    def test_sign_in_still_exists(self):
        nav = self._auth_nav()
        m = re.search(r'<button[^>]*id="lpNavSignIn"[^>]*>(.*?)</button>', nav, re.S)
        self.assertIsNotNone(m, "Sign In button must remain in the landing nav")
        self.assertIn("Sign In", m.group(1))

    # Test 6: Sign In still uses the existing authentication flow
    def test_sign_in_still_uses_existing_auth_flow(self):
        html = self._auth_landing()
        nav = self._auth_nav()
        m = re.search(r'<button[^>]*id="lpNavSignIn"[^>]*>', nav)
        self.assertIn('data-open-auth="login"', m.group(0))

        # The existing login modal is unchanged and complete
        self.assertIn('id="authModal"', html)
        self.assertIn('id="authEmailInput"', html)
        self.assertIn('id="authPassInput"', html)
        self.assertIn('action="/auth/login"', html)
        # No new or duplicate authentication form was introduced
        self.assertNotIn('id="lpNavSignInForm"', html)

    # Test 7: Analyze My Resume remains and points at the real analyzer route
    def test_analyze_cta_still_present_and_correct(self):
        nav = self._auth_nav()
        m = re.search(r'<a[^>]*id="lpNavAnalyze"[^>]*>(.*?)</a>', nav, re.S)
        self.assertIsNotNone(m, "Analyze My Resume must remain in the landing nav")
        self.assertIn("Analyze My Resume", m.group(1))
        self.assertIn('href="/analyzer"', m.group(0))

    # Test 8: logged-out navigation is unchanged
    def test_logged_out_navigation_is_unchanged(self):
        html = self._landing()
        m = re.search(r'<div class="lp-nav-actions">(.*?)</div>', html, re.S)
        nav = m.group(1)
        self.assertIn('id="lpLoginBtn"', nav)
        self.assertIn('id="lpGetStartedBtn"', nav)
        self.assertIn("Login", nav)
        self.assertIn("Get Started", nav)
        # The authenticated-only controls stay out of the logged-out state
        self.assertNotIn('id="lpNavSignIn"', nav)
        self.assertNotIn('id="lpNavAnalyze"', nav)
        self.assertNotIn("My Workspace", nav)

    def test_analyzer_route_still_resolves(self):
        self._login()
        for path in ("/dashboard", "/analyzer"):
            with self.subTest(path=path):
                self.assertEqual(self.client.get(path).status_code, 200)

    def test_landing_still_has_no_sidebar_after_this_change(self):
        html = self._auth_landing()
        self.assertNotIn('id="globalSidebar"', html)
        self.assertIn("ref-layout-shell--standalone", html)

    def test_approved_landing_content_is_unchanged(self):
        """This change must not touch the rest of the approved landing page."""
        html = self._auth_landing()
        for approved in ('class="lp-hero"', 'id="lpHeroTitle"', 'class="lp-cta"',
                         'id="lpFooter"', 'class="lp-flow"', "Turn Your Resume Into a",
                         "Everything Starts With Understanding Your Resume",
                         "Ready to Understand Your Career Path?",
                         "Understand your resume. Discover your gaps. Build your future."):
            self.assertIn(approved, html, f"approved landing content missing: {approved}")
        # The 10-step journey and module hub must stay absent
        self.assertNotIn("10-Step Platform Journey", html)
        self.assertNotIn("Everything You Need to Grow", html)


if __name__ == "__main__":
    unittest.main()
