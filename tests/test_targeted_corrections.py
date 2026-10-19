"""
Targeted Correction Regression Tests.

Covers the two targeted corrections only:

CORRECTION 1 - The front page / dashboard must show the AUTHENTICATED ACCOUNT's
                own analyzed resume (real stored data, no hard-coded/fake data),
                must never show another account's resume, and must show an honest
                empty state when the account has no resume.

CORRECTION 2 - Practice Center text visibility. Only TEXT colours may change.
                All approved white/light backgrounds must remain untouched.
"""

import os
import re
import json
import unittest

from app import create_app
from config import Config
from database.db import init_db, save_submission, get_user_latest_submission_id
from database.auth_db import create_user
from services.career_track.integration import CareerTrackAdapter


class CorrectionTestConfig(Config):
    TESTING = True
    DATABASE_PATH = os.path.join(str(Config.BASE_DIR), 'database', 'test_targeted_corrections.db')
    UPLOAD_FOLDER = os.path.join(str(Config.BASE_DIR), 'uploads', 'test_targeted_corrections_uploads')


PRACTICE_CSS = os.path.join(str(Config.BASE_DIR), 'static', 'css', 'practice.css')


def _seed_submission(sub_id, user_id, filename, target_role, skills, sections, analysis_status='complete'):
    """Insert a real submission row owned by `user_id`, with realistic stored data."""
    parsed_payload = {
        "contact": {"name": f"Owner {user_id}", "email": f"{user_id}@example.com"},
        "target_role": target_role,
        "skills": skills,
        "detected_skills": skills,
        "experience_level": "Mid Level",
        "sections": {s: "verified content" for s in sections},
        "metadata": {
            "word_count": 420,
            "char_count": 2600,
            "sections_detected": sections,
            "page_count": 1,
            "is_scanned_or_empty": False,
        },
    }
    save_submission({
        "id": sub_id,
        "original_filename": filename,
        "stored_filename": filename,
        "file_path": os.path.join(str(Config.BASE_DIR), 'uploads', filename),
        "file_size": 4096,
        "file_type": "PDF",
        "target_role": target_role,
        "job_description": "Seeking strong engineering fundamentals.",
        "status": "analysis_complete" if analysis_status == 'complete' else "document_processed_analysis_failed",
        "created_at": "2026-09-20 10:30:00 UTC",
        "clean_text": f"Experienced candidate. Skills: {', '.join(skills)}.",
        "parsed_data": json.dumps(parsed_payload),
        "analysis_data": json.dumps({"target_role": target_role, "detected_skills": skills}),
        "analysis_status": analysis_status,
        "user_id": user_id,
    })


# =============================================================================
# CORRECTION 1 - Authenticated user's own analyzed resume on the dashboard
# =============================================================================

class TestAuthenticatedResumeOnDashboard(unittest.TestCase):

    @classmethod
    def setUpClass(cls):
        # Remember the real production paths so the global Config mutation below
        # cannot leak into any other test module in the same session.
        cls._orig_db = Config.DATABASE_PATH
        cls._orig_uploads = Config.UPLOAD_FOLDER
        Config.DATABASE_PATH = CorrectionTestConfig.DATABASE_PATH
        Config.UPLOAD_FOLDER = CorrectionTestConfig.UPLOAD_FOLDER
        os.makedirs(os.path.dirname(CorrectionTestConfig.DATABASE_PATH), exist_ok=True)
        os.makedirs(CorrectionTestConfig.UPLOAD_FOLDER, exist_ok=True)

    @classmethod
    def tearDownClass(cls):
        Config.DATABASE_PATH = cls._orig_db
        Config.UPLOAD_FOLDER = cls._orig_uploads

    def setUp(self):
        Config.DATABASE_PATH = CorrectionTestConfig.DATABASE_PATH
        Config.UPLOAD_FOLDER = CorrectionTestConfig.UPLOAD_FOLDER
        if os.path.exists(CorrectionTestConfig.DATABASE_PATH):
            try:
                os.remove(CorrectionTestConfig.DATABASE_PATH)
            except Exception:
                pass

        self.app = create_app(CorrectionTestConfig)
        self.client = self.app.test_client()
        with self.app.app_context():
            init_db()

        # Two distinct accounts, each with their own resume.
        self.user_a = create_user('alice@example.com', 'password123', 'Alice Anderson')
        self.user_b = create_user('bob@example.com', 'password123', 'Bob Brown')

        self.sub_a = 'corr-sub-alice-001'
        self.sub_b = 'corr-sub-bob-002'
        _seed_submission(
            self.sub_a, self.user_a['id'], 'alice_resume.pdf', 'Data Scientist',
            ['Python', 'Pandas', 'NumPy'], ['skills', 'experience', 'education']
        )
        _seed_submission(
            self.sub_b, self.user_b['id'], 'bob_resume.pdf', 'Frontend Developer',
            ['HTML', 'CSS', 'React'], ['skills', 'projects']
        )
        CareerTrackAdapter().initialize_career_track(self.sub_a)
        CareerTrackAdapter().initialize_career_track(self.sub_b)

    def tearDown(self):
        if os.path.exists(CorrectionTestConfig.DATABASE_PATH):
            try:
                os.remove(CorrectionTestConfig.DATABASE_PATH)
            except Exception:
                pass

    # -- helpers ---------------------------------------------------------

    def _login(self, email, password='password123'):
        resp = self.client.post('/auth/login', json={'email': email, 'password': password},
                                headers={'X-Requested-With': 'XMLHttpRequest'})
        self.assertEqual(resp.status_code, 200)
        self.assertTrue(resp.get_json()['success'])

    def _logout(self):
        self.client.get('/auth/logout')

    def _resume_summary_html(self, html):
        """Extract only the 'Your Analyzed Resume' block so assertions are scoped
        to the resume summary and not to unrelated page chrome."""
        start = html.find('id="dashResumeSummary"')
        self.assertNotEqual(start, -1, "Resume summary block not rendered")
        end = html.find('id="dashResumeSummaryEnd"', start)
        self.assertNotEqual(end, -1, "Resume summary end marker not found")
        return html[start:end]

    # -- tests -----------------------------------------------------------

    def test_dashboard_shows_authenticated_users_own_resume(self):
        """A logged-in user sees their own real analyzed resume on the dashboard."""
        self._login('alice@example.com')
        resp = self.client.get('/dashboard')
        self.assertEqual(resp.status_code, 200)
        html = resp.data.decode('utf-8')

        # The account's own resume is recognised and summarised
        self.assertIn('id="dashResumeSummary"', html)
        self.assertIn('Your Analyzed Resume', html)

        summary = self._resume_summary_html(html)
        self.assertIn('alice_resume.pdf', summary)      # real filename
        self.assertIn('Data Scientist', summary)         # real target role
        self.assertIn('Pandas', summary)                 # real verified skill
        self.assertIn('2026-09-20 10:30:00 UTC', summary)  # real upload date
        # No raw database records leaked into the UI
        self.assertNotIn("&#39;", summary)
        self.assertNotIn("{'", summary)

    def test_dashboard_does_not_mislabel_upload_date_as_last_analyzed(self):
        """`created_at` is an upload timestamp; there is no analyzed_at column,
        so the dashboard must not claim the resume was analysed on that date."""
        self._login('alice@example.com')
        html = self.client.get('/dashboard').data.decode('utf-8')
        summary = self._resume_summary_html(html)
        self.assertIn('id="dashResumeUploadedAt"', summary)
        self.assertIn('2026-09-20 10:30:00 UTC', summary)
        self.assertNotIn('Last Analyzed', summary)
        self.assertNotIn('dashResumeLastAnalyzed', summary)

    def test_dashboard_resume_data_is_not_hardcoded(self):
        """The summary is built from stored data - Alice's resume has no 'React'."""
        self._login('alice@example.com')
        html = self.client.get('/dashboard').data.decode('utf-8')
        summary = self._resume_summary_html(html)
        # 'React' belongs to Bob's resume only, so it must not appear in Alice's summary
        self.assertNotIn('React', summary)
        self.assertNotIn('bob_resume.pdf', summary)
        self.assertNotIn('Frontend Developer', summary)

    def test_dashboard_resume_summary_isolated_between_users(self):
        """User A -> Resume A, User B -> Resume B, with no cross-contamination."""
        # --- Alice ---
        self._login('alice@example.com')
        html_a = self.client.get('/dashboard').data.decode('utf-8')
        self.assertIn('alice_resume.pdf', html_a)
        self.assertIn('Data Scientist', html_a)
        self.assertNotIn('bob_resume.pdf', html_a)
        self.assertNotIn('Frontend Developer', html_a)
        self.assertNotIn('React', self._resume_summary_html(html_a))
        self._logout()

        # --- Bob ---
        self._login('bob@example.com')
        html_b = self.client.get('/dashboard').data.decode('utf-8')
        self.assertIn('bob_resume.pdf', html_b)
        self.assertIn('Frontend Developer', html_b)
        self.assertNotIn('alice_resume.pdf', html_b)
        self.assertNotIn('Data Scientist', html_b)
        self.assertNotIn('Pandas', self._resume_summary_html(html_b))

    def test_user_cannot_view_another_users_resume_by_id(self):
        """Alice cannot read Bob's resume even by passing his submission id."""
        self._login('alice@example.com')
        resp = self.client.get(f'/dashboard?id={self.sub_b}')
        self.assertEqual(resp.status_code, 200)
        html = resp.data.decode('utf-8')
        # Bob's resume content must not leak
        self.assertNotIn('bob_resume.pdf', html)
        self.assertNotIn('Frontend Developer', html)
        self.assertNotIn('React', self._resume_summary_html(html))
        # Alice still sees her own resume instead
        self.assertIn('alice_resume.pdf', html)
        self.assertIn('Data Scientist', html)

    def test_login_restores_account_own_resume(self):
        """Logging in restores the account's own latest resume into the session."""
        self._login('bob@example.com')
        with self.client.session_transaction() as sess:
            self.assertEqual(sess.get('last_submission_id'), self.sub_b)
        self.assertEqual(get_user_latest_submission_id(self.user_b['id']), self.sub_b)
        self.assertEqual(get_user_latest_submission_id(self.user_a['id']), self.sub_a)

    def test_user_without_resume_gets_honest_empty_state(self):
        """An account with no resume shows an empty state, never fake resume data."""
        create_user('carol@example.com', 'password123', 'Carol Clark')
        self._login('carol@example.com')
        resp = self.client.get('/dashboard')
        self.assertEqual(resp.status_code, 200)
        html = resp.data.decode('utf-8')

        # Honest empty state, not a fabricated resume
        self.assertIn('id="dashResumeEmptyState"', html)
        self.assertIn('Analyze Your Resume to Unlock Your Career Intelligence', html)
        self.assertIn('Unlock Personalized Features', html)
        self.assertNotIn('id="dashResumeSummary"', html)
        # No invented resume skills
        self.assertNotIn('>Python<', html)
        self.assertNotIn('>SQL<', html)
        self.assertNotIn('>Git<', html)

    def test_existing_dashboard_functionality_still_works(self):
        """Pre-existing dashboard sections remain intact for an authenticated user."""
        self._login('alice@example.com')
        html = self.client.get('/dashboard').data.decode('utf-8')
        for marker in ["RESUME ANALYZER", "Resume Analyzer", "Career Intelligence",
                       "Today's Learning Focus", "DAILY MOTIVATION", "Start Today's Task"]:
            self.assertIn(marker, html, f"Dashboard section missing: {marker}")

        # The navigation-duplicating blocks are intentionally gone (Part 27)
        self.assertNotIn("10-Step Platform Journey", html)
        self.assertNotIn("Everything You Need to Grow", html)

    def test_dashboard_does_not_restate_the_navigation(self):
        """Part 27 / Role 1: personal hub must not re-enumerate what the nav provides."""
        self._login('alice@example.com')
        html = self.client.get('/dashboard').data.decode('utf-8')
        self.assertNotIn('id="productFlowSection"', html)
        self.assertNotIn('id="dashFlowStepStudy"', html)
        self.assertNotIn("10. Notifications", html)
        # Navigation still covers the destinations
        self.assertIn('id="navExplore"', html)

    def test_anonymous_explicit_id_still_works(self):
        """Backward compatible: an explicit submission id still renders when not logged in."""
        with self.client.session_transaction() as sess:
            sess.clear()
        resp = self.client.get(f'/dashboard?id={self.sub_a}')
        self.assertEqual(resp.status_code, 200)
        html = resp.data.decode('utf-8')
        self.assertIn('alice_resume.pdf', html)
        self.assertIn('Data Scientist', html)


# =============================================================================
# CORRECTION 2 - Practice Center text visibility (text colours only)
# =============================================================================

def _parse_flat_rules(css_text):
    rules = {}
    css_text = re.sub(r"/\*.*?\*/", "", css_text, flags=re.S)
    for m in re.finditer(r"([^{}]+)\{([^{}]*)\}", css_text):
        sels, body = m.group(1).strip(), m.group(2)
        if sels.startswith("@"):
            continue
        decls = {}
        for decl in body.split(";"):
            if ":" in decl:
                k, v = decl.split(":", 1)
                decls[k.strip()] = v.strip()
        for sel in [s.strip() for s in sels.split(",")]:
            rules[sel] = decls
    return rules


def _srgb_to_linear(c):
    c = c / 255.0
    return c / 12.92 if c <= 0.04045 else ((c + 0.055) / 1.055) ** 2.4


def _luminance(hex_color):
    h = hex_color.lstrip("#")
    r, g, b = (int(h[i:i + 2], 16) for i in (0, 2, 4))
    return (0.2126 * _srgb_to_linear(r) + 0.7152 * _srgb_to_linear(g) + 0.0722 * _srgb_to_linear(b))


def _contrast(fg, bg):
    l1, l2 = _luminance(fg), _luminance(bg)
    hi, lo = max(l1, l2), min(l1, l2)
    return (hi + 0.05) / (lo + 0.05)


PRAC_TOKENS = {
    "--prac-text-main": "#12315B",
    "--prac-text-muted": "#405B78",
    "--prac-text-subtle": "#526B84",
    "--prac-primary": "#FF8A00",
    "--prac-accent": "#FFB000",
    "--prac-success": "#16B878",
    "--prac-primary-ink": "#9A3412",
    "--prac-success-ink": "#166534",
    "--prac-danger-ink": "#9F1239",
    "--prac-on-dark": "#DCE7FF",
    "--prac-on-dark-muted": "#BFD3F5",
}

# selector -> (containing component, effective background)
WHITE_CARD_TEXT = {
    ".today-topic-title": ("hero-today-card", "#FFFFFF"),
    ".topic-title": ("topic-card", "#FFFFFF"),
    ".stat-val": ("stat-widget", "#FFFFFF"),
    ".session-item-title": ("recent-sessions-box", "#FFFFFF"),
    ".section-title": ("page background", "#F5F8FC"),
    ".topic-domain-badge": ("topic-card", "#FFFFFF"),
    ".concept-badge": ("question-card", "#FFFFFF"),
}


def _resolve_color(value):
    if not value:
        return None
    value = value.strip()
    m = re.match(r"var\((--[\w-]+)\)", value)
    if m:
        return PRAC_TOKENS.get(m.group(1))
    if value.lower() == "white":
        return "#FFFFFF"
    if value.startswith("#"):
        if len(value) == 4:
            return "#" + "".join(c * 2 for c in value[1:])
        return value
    return None


class TestPracticeCenterTextVisibility(unittest.TestCase):

    @classmethod
    def setUpClass(cls):
        with open(PRACTICE_CSS, "r", encoding="utf-8") as fh:
            cls.css = fh.read()
        cls.rules = _parse_flat_rules(cls.css)

    def test_no_white_text_on_white_cards(self):
        """No Practice Center heading/value text may be white on a white/light card."""
        for selector, (component, bg) in WHITE_CARD_TEXT.items():
            color = _resolve_color(self.rules[selector].get("color"))
            self.assertIsNotNone(color, f"{selector} has no resolvable color")
            self.assertNotEqual(color.upper(), "#FFFFFF",
                                f"{selector} still uses white text on {component} ({bg})")
            self.assertLess(_luminance(color), 0.4,
                            f"{selector} text {color} is too light for {component} ({bg})")

    def test_white_card_text_meets_wcag_aa(self):
        """Every white-card text selector must reach at least 4.5:1 contrast."""
        for selector, (component, bg) in WHITE_CARD_TEXT.items():
            color = _resolve_color(self.rules[selector].get("color"))
            ratio = _contrast(color, bg)
            self.assertGreaterEqual(ratio, 4.5,
                                    f"{selector} contrast {ratio:.2f}:1 on {component} is below WCAG AA")

    def test_dark_surface_text_preserved(self):
        """Dark navy / dark cards must KEEP their light text (not blindly darkened)."""
        dark_kept = {
            ".practice-hero-title": ("#FFFFFF", "#0E2552"),
            ".revision-concept": ("#FFFFFF", "#131C2B"),
            ".celebration-title": ("#FFFFFF", "#0F172A"),
            ".choice-option-label": ("#FFFFFF", "#0B1B36"),
        }
        for selector, (expected, bg) in dark_kept.items():
            color = _resolve_color(self.rules[selector].get("color"))
            self.assertIsNotNone(color, f"{selector} lost its colour")
            self.assertGreaterEqual(_contrast(color, bg), 4.5,
                                    f"{selector} on dark surface dropped below WCAG AA")

    def test_backgrounds_unchanged(self):
        """The approved light backgrounds must remain exactly as they were."""
        root = self.rules[":root"]
        self.assertEqual(root.get("--prac-bg"), "#F5F8FC")
        self.assertEqual(root.get("--prac-card-bg"), "#FFFFFF")
        self.assertEqual(root.get("--prac-card-hover"), "#F8FAFC")

        # Light cards must still be light (no dark-background redesign)
        for selector in [".topic-card", ".stat-widget", ".hero-today-card",
                         ".recent-sessions-box", ".question-card", ".topic-header-card"]:
            self.assertEqual(self.rules[selector].get("background"), "var(--prac-card-bg)",
                             f"{selector} background was changed")

        self.assertEqual(self.rules[".practice-container"].get("color"), "var(--prac-text-main)")

    def test_no_white_font_left_on_light_page(self):
        """Guard: no remaining `#fff` text colour on a light-surface selector."""
        light_surface_selectors = set(WHITE_CARD_TEXT.keys()) | {
            ".stat-lbl", ".topic-desc", ".session-item-sub", ".feedback-text",
            ".session-progress-text", ".btn-skip", ".today-reason",
        }
        for selector in light_surface_selectors:
            color = (self.rules.get(selector) or {}).get("color")
            if color and color.strip().lower() in ("#fff", "#ffffff", "white"):
                self.fail(f"{selector} still declares white text ({color})")

    def test_practice_pages_render_with_readable_markup(self):
        """All Practice Center pages still render 200 with their key content."""
        app = create_app(CorrectionTestConfig)
        client = app.test_client()
        for path, marker in [("/practice", "Practice What Matters"),
                             ("/practice/topic/sql-joins", "SQL Joins")]:
            resp = client.get(path)
            self.assertEqual(resp.status_code, 200, f"{path} failed")
            self.assertIn(marker, resp.data.decode('utf-8'))

        # Session runner must render a question with readable markup
        start = client.post('/api/practice/session/start', json={
            'topic_id': 'prac-sql-joins', 'difficulty': 'Beginner', 'question_count': 2
        })
        self.assertEqual(start.status_code, 200)
        sid = start.get_json()['session']['session_id']
        resp = client.get(f'/practice/session/{sid}')
        self.assertEqual(resp.status_code, 200)
        html = resp.data.decode('utf-8')
        self.assertIn('question-prompt', html)
        self.assertIn('choice-option-label', html)


if __name__ == '__main__':
    unittest.main()
