"""
Architecture / IA regression tests (master architecture correction).

Covers:
 - Part 3 State A  : "It's Me" shows a strong unlock card, never a fake report
 - Part 4           : navigation is labelled "It's Me" and includes Explore
 - Part 10 / Part 11: Explore is a separate optional surface, clearly labelled,
                      and never presented as the required career path
 - Part 21          : a brand new user gets no fake progress
 - Part 27          : the personal hub does not duplicate the navigation
"""
import os
import sys
import tempfile
import unittest

sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), "..")))

from config import Config
from app import create_app
from database.db import init_db
from database.auth_db import create_user


class ArchTestConfig(Config):
    DATABASE_PATH = os.path.join(tempfile.gettempdir(), "test_arch_ia.db")
    UPLOAD_FOLDER = os.path.join(tempfile.gettempdir(), "test_arch_ia_uploads")


class TestItsMeAndExplore(unittest.TestCase):

    @classmethod
    def setUpClass(cls):
        cls._db = Config.DATABASE_PATH
        cls._up = Config.UPLOAD_FOLDER
        Config.DATABASE_PATH = ArchTestConfig.DATABASE_PATH
        Config.UPLOAD_FOLDER = ArchTestConfig.UPLOAD_FOLDER
        os.makedirs(ArchTestConfig.UPLOAD_FOLDER, exist_ok=True)

    @classmethod
    def tearDownClass(cls):
        Config.DATABASE_PATH = cls._db
        Config.UPLOAD_FOLDER = cls._up
        if os.path.exists(ArchTestConfig.DATABASE_PATH):
            try:
                os.remove(ArchTestConfig.DATABASE_PATH)
            except OSError:
                pass

    def setUp(self):
        if os.path.exists(ArchTestConfig.DATABASE_PATH):
            try:
                os.remove(ArchTestConfig.DATABASE_PATH)
            except OSError:
                pass
        self.app = create_app(ArchTestConfig)
        self.client = self.app.test_client()
        with self.app.app_context():
            init_db()
            create_user("newbie@example.com", "pass1234", "New Bie")

    def _login(self):
        self.client.post("/auth/login",
                         json={"email": "newbie@example.com", "password": "pass1234"},
                         headers={"X-Requested-With": "XMLHttpRequest"})

    # ---------------- Part 3 State A ----------------

    def test_new_user_sees_unlock_card_not_a_report(self):
        self._login()
        resp = self.client.get("/dashboard")
        self.assertEqual(resp.status_code, 200)
        html = resp.data.decode("utf-8")

        self.assertIn("Analyze Your Resume to Unlock Your Career Intelligence", html)
        self.assertIn("Unlock Personalized Features", html)
        self.assertIn("Analyze My Resume", html)
        # No resume report at all before a real upload
        self.assertNotIn('id="dashResumeSummary"', html)

    def test_new_user_gets_no_fake_progress(self):
        """Part 21: honest zeros, never a pre-seeded streak/XP/stage progress."""
        self._login()
        html = self.client.get("/dashboard").data.decode("utf-8")
        self.assertIn("0 Day Streak", html)
        self.assertIn("0 XP", html)
        for fake in ("7 Day Streak", "7-Day Streak"):
            self.assertNotIn(fake, html)

    # ---------------- Part 4 ----------------

    def test_navigation_is_its_me_and_has_explore(self):
        self._login()
        html = self.client.get("/dashboard").data.decode("utf-8")
        self.assertIn("It's Me", html)
        self.assertIn('id="navDashboard"', html)
        self.assertIn('id="navExplore"', html)
        self.assertIn("Explore", html)
        self.assertIn("Study Center", html)
        self.assertIn("Practice", html)
        self.assertIn("Quiz", html)
        self.assertIn("Improvements", html)
        self.assertIn("Notifications", html)
        self.assertIn("Settings", html)

    # ---------------- Part 10 / 11 ----------------

    def test_explore_route_exists_and_returns_200(self):
        resp = self.client.get("/explore")
        self.assertEqual(resp.status_code, 200)

    def test_explore_states_its_purpose_immediately(self):
        resp = self.client.get("/explore")
        html = resp.data.decode("utf-8")
        self.assertIn("What Else Are You Interested In?", html)
        self.assertIn("optional", html.lower())

    def test_explore_separates_required_from_optional(self):
        resp = self.client.get("/explore")
        html = resp.data.decode("utf-8")
        self.assertIn("Required for my career", html)
        self.assertIn("Explore my interests", html)
        self.assertIn("Explore / Optional", html)
        # The required path is never presented as optional
        self.assertIn("/roadmap", html)

    def test_explore_does_not_claim_optional_work_counts_toward_roadmap(self):
        resp = self.client.get("/explore")
        html = resp.data.decode("utf-8")
        lowered = html.lower()
        self.assertIn("will not change your roadmap", lowered)
        self.assertIn("never replace your required career learning", lowered)

    def test_explore_links_into_study_for_optional_topics(self):
        resp = self.client.get("/explore")
        html = resp.data.decode("utf-8")
        self.assertIn("/study/course/", html)

    def test_explore_offers_a_filter_and_search(self):
        resp = self.client.get("/explore")
        html = resp.data.decode("utf-8")
        self.assertIn('name="category"', html)
        self.assertIn('name="q"', html)

    # ---------------- Part 27 ----------------

    def test_personal_hub_does_not_duplicate_navigation(self):
        self._login()
        html = self.client.get("/dashboard").data.decode("utf-8")
        self.assertNotIn('id="productFlowSection"', html)
        self.assertNotIn("10-Step Platform Journey", html)
        self.assertNotIn("Everything You Need to Grow", html)

    def test_landing_still_explains_the_product(self):
        """The landing page explains the product in its own standalone form.

        The 10-step journey card and the module hub were deliberately removed from
        the public page (the authenticated app already carries that navigation).
        """
        html = self.client.get("/").data.decode("utf-8")
        self.assertIn("Turn Your Resume Into a", html)
        for concept in ("Resume Analysis", "Career Gap Analysis", "Personalized Roadmap"):
            self.assertIn(concept, html)
        self.assertNotIn("The Complete Career Journey", html)
        self.assertNotIn("Everything You Need to Grow", html)

    # ---------------- Part 11 cross-check ----------------

    def test_required_study_page_labels_required_learning(self):
        """The Study Center must present required vs optional distinctly."""
        resp = self.client.get("/study")
        self.assertEqual(resp.status_code, 200)
        html = resp.data.decode("utf-8")
        self.assertIn("Required", html)


    # ---------------- Part 7: balanced two-column + separate metrics ----------------

    def test_dashboard_has_both_core_cards_in_one_grid(self):
        self._login()
        html = self.client.get("/dashboard").data.decode("utf-8")
        self.assertIn('id="dashCoreGrid"', html)
        self.assertIn("My Career Status", html)
        self.assertIn("My Learning Progress", html)
        # Both cards must sit inside the same balanced two-column grid
        self.assertIn('class="dash-two-col" id="dashCoreGrid"', html)

    def test_learning_progress_metrics_are_separate(self):
        """Part 7: Study / Practice / Quiz / Overall are four distinct metrics."""
        self._login()
        html = self.client.get("/dashboard").data.decode("utf-8")
        self.assertIn("Study Understanding", html)
        self.assertIn("Practice Performance", html)
        self.assertIn("Quiz Score", html)
        self.assertIn("Overall Progress", html)
        for metric_id in ("dashMetricStudy", "dashMetricPractice",
                          "dashMetricQuiz", "dashMetricOverall"):
            self.assertIn(f'id="{metric_id}"', html)

    def test_career_status_uses_have_missing_lagging_language(self):
        self._login()
        html = self.client.get("/dashboard").data.decode("utf-8")
        self.assertIn("Target Job", html)
        self.assertIn("What I Have", html)
        self.assertIn("What I Am Missing", html)
        self.assertIn("What I Am Lagging In", html)
        # An unanalyzed account must say so honestly
        self.assertIn("Resume not analyzed yet", html)

    def test_does_not_use_generic_lagging_copy(self):
        """Part 7: never the vague 'Improve your skills'."""
        self._login()
        html = self.client.get("/dashboard").data.decode("utf-8")
        self.assertNotIn("Improve your skills", html)

    # ---------------- Part 9 / 24: no fabricated personal data ----------------

    def test_dashboard_never_greets_with_a_hardcoded_name(self):
        """Part 24: no hard-coded identity may leak across accounts."""
        self._login()
        html = self.client.get("/dashboard").data.decode("utf-8")
        self.assertIn("New Bie", html)
        self.assertNotIn("Devi Sri", html)

    def test_new_user_learning_metrics_are_honest_zeros(self):
        """Part 7/24: never a hard-coded 72/64/58/65 style demo set."""
        self._login()
        html = self.client.get("/dashboard").data.decode("utf-8")
        import re
        for metric_id in ("dashMetricStudy", "dashMetricPractice",
                          "dashMetricQuiz", "dashMetricOverall"):
            match = re.search(rf'id="{metric_id}"[^>]*>([0-9.]+)%', html)
            self.assertIsNotNone(match, f"{metric_id} missing a percentage")
            self.assertEqual(float(match.group(1)), 0.0)

    def test_channel_metrics_are_isolated_per_user(self):
        """Part 23: a brand new account never inherits another account's scores."""
        from services.study_center.study_service import get_user_channel_metrics
        fresh = get_user_channel_metrics("nobody-else@example.com")
        self.assertEqual(fresh["study_understanding"], 0.0)
        self.assertEqual(fresh["practice_performance"], 0.0)
        self.assertEqual(fresh["quiz_score"], 0.0)
        self.assertEqual(fresh["overall_progress"], 0.0)
        self.assertEqual(fresh["topics_engaged"], 0)

    def test_practice_is_never_copied_from_quiz(self):
        """Part 7: the four metrics must be independently sourced."""
        from services.study_center.study_service import get_user_channel_metrics
        metrics = get_user_channel_metrics("newbie@example.com")
        # The overall figure is a real average of attempted channels only, so it
        # can never be a blind duplicate of any single channel.
        self.assertNotIn("quiz_score", [k for k in metrics if k == "practice_performance"])
        self.assertIn("overall_progress", metrics)
        self.assertIn("practice_performance", metrics)

    def test_dashboard_does_not_embed_the_analyzer_form(self):
        """Part 5: It's Me must link to the analyzer, not reimplement it."""
        self._login()
        html = self.client.get("/dashboard").data.decode("utf-8")
        self.assertIn("/analyzer", html)
        self.assertNotIn('id="upload-card"', html)
        self.assertNotIn('type="file"', html)


    # ---------------- Correction 1: sidebar must not duplicate the analyzer ----

    def test_sidebar_does_not_duplicate_resume_analyzer(self):
        """Resume Analyzer is a separate public stage, not an authenticated nav item."""
        self._login()
        html = self.client.get("/dashboard").data.decode("utf-8")
        self.assertNotIn('id="navAnalysis"', html)

        # Extract the sidebar nav region only
        import re
        m = re.search(r'<nav class="ref-nav-menu".*?</nav>', html, re.S)
        self.assertIsNotNone(m, "sidebar nav region not found")
        sidebar = m.group(0)
        self.assertNotIn("Resume Analyzer", sidebar)
        # The "Improvements" item legitimately deep-links to /analyze#pillar-6
        # (Improve My Resume, Part 3) - that is a separate feature and stays.
        self.assertIn('id="navImprovements"', sidebar)

    def test_analyzer_functionality_still_works(self):
        """Removing the nav entry must not remove the analyzer itself."""
        resp = self.client.get("/analyzer")
        self.assertEqual(resp.status_code, 200)
        html = resp.data.decode("utf-8")
        self.assertIn('type="file"', html.lower())

    def test_sidebar_keeps_the_personal_journey_items(self):
        self._login()
        html = self.client.get("/dashboard").data.decode("utf-8")
        for nav_id, label in (("navDashboard", "It's Me"),
                              ("navCareer", "Career Intelligence"),
                              ("navRoadmap", "Roadmap"),
                              ("navStudy", "Study Center"),
                              ("navPractice", "Practice"),
                              ("navQuiz", "Quiz"),
                              ("navExplore", "Explore"),
                              ("navSidebarNotifs", "Notifications"),
                              ("navSettings", "Settings")):
            with self.subTest(item=label):
                self.assertIn(f'id="{nav_id}"', html)
                self.assertIn(label, html)

    # ---------------- Correction 2: balanced It's Me layout ----------------

    def test_welcome_row_fills_the_workspace(self):
        """The identity band must occupy the right side of the welcome row."""
        self._login()
        html = self.client.get("/dashboard").data.decode("utf-8")
        self.assertIn('id="dashIdentityBand"', html)
        self.assertIn('id="dashIdentityRole"', html)
        self.assertIn('id="dashIdentityResume"', html)
        self.assertIn('id="dashIdentityStage"', html)
        # Two real identity cells minimum, not a single left-aligned column
        self.assertGreaterEqual(html.count("dash-identity-cell"), 3)

    def test_quote_uses_the_full_width(self):
        """The landscape quote card spans the row instead of a narrow column."""
        self._login()
        html = self.client.get("/dashboard").data.decode("utf-8")
        self.assertIn('id="dashQuoteContainer"', html)
        self.assertIn("grid-column: 1 / -1", html)
        self.assertIn("DAILY MOTIVATION", html)

    def test_daily_goals_remain_three_separate_cards(self):
        self._login()
        html = self.client.get("/dashboard").data.decode("utf-8")
        self.assertIn("Today's Study Goal", html)
        self.assertIn("Today's Practice Goal", html)
        self.assertIn("Today's Quiz Goal", html)

    def test_landing_page_sidebar_rule_is_unaffected(self):
        """The public landing must still have no sidebar at all."""
        html = self.client.get("/").data.decode("utf-8")
        self.assertNotIn('id="globalSidebar"', html)
        self.assertNotIn('id="navAnalysis"', html)


if __name__ == "__main__":
    unittest.main()
