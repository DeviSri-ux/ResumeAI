"""
Comprehensive tests for Secure Authentication, Demo Account Seeding & Isolation,
New Auth/Legal Routes, Contrast/Mobile Shell Fixes, and Vercel Serverless Readiness.
"""

import json
import os
import sys
import tempfile
import unittest
import uuid

sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), "..")))

from config import Config
from app import create_app
from database.db import init_db, save_submission, get_db_connection
from database.auth_db import create_user, get_user_by_email
from services.demo_service import ensure_demo_account_seeded, DEMO_SUBMISSION_ID


class DemoAuthTestConfig(Config):
    TESTING = True
    DATABASE_PATH = os.path.join(tempfile.gettempdir(), "test_demo_auth_vercel.db")
    UPLOAD_FOLDER = os.path.join(tempfile.gettempdir(), "test_demo_auth_uploads")


class TestDemoAuthAndVercel(unittest.TestCase):

    @classmethod
    def setUpClass(cls):
        cls._orig_db = Config.DATABASE_PATH
        cls._orig_up = Config.UPLOAD_FOLDER
        Config.DATABASE_PATH = DemoAuthTestConfig.DATABASE_PATH
        Config.UPLOAD_FOLDER = DemoAuthTestConfig.UPLOAD_FOLDER
        os.makedirs(DemoAuthTestConfig.UPLOAD_FOLDER, exist_ok=True)

    @classmethod
    def tearDownClass(cls):
        Config.DATABASE_PATH = cls._orig_db
        Config.UPLOAD_FOLDER = cls._orig_up
        if os.path.exists(DemoAuthTestConfig.DATABASE_PATH):
            try:
                os.remove(DemoAuthTestConfig.DATABASE_PATH)
            except OSError:
                pass

    def setUp(self):
        if os.path.exists(DemoAuthTestConfig.DATABASE_PATH):
            try:
                os.remove(DemoAuthTestConfig.DATABASE_PATH)
            except OSError:
                pass
        self.app = create_app(DemoAuthTestConfig)
        self.client = self.app.test_client()
        with self.app.app_context():
            init_db()

    # ------------------------------------------------------------------
    # 1. Authentication Security & Validation
    # ------------------------------------------------------------------

    def test_login_rejects_wrong_password_and_unknown_email(self):
        with self.app.app_context():
            create_user("alice.sec@example.com", "CorrectPass!1", "Alice Security")

        # Wrong password -> 401
        r_bad_pw = self.client.post(
            "/auth/login",
            json={"email": "alice.sec@example.com", "password": "WrongPassword"},
            headers={"X-Requested-With": "XMLHttpRequest"},
        )
        self.assertEqual(r_bad_pw.status_code, 401)
        self.assertFalse(r_bad_pw.get_json()["success"])

        # Unknown email -> 401 (never auto-create on login)
        r_unknown = self.client.post(
            "/auth/login",
            json={"email": "nobody@example.com", "password": "SomePassword1"},
            headers={"X-Requested-With": "XMLHttpRequest"},
        )
        self.assertEqual(r_unknown.status_code, 401)
        with self.app.app_context():
            self.assertIsNone(get_user_by_email("nobody@example.com"))

    def test_signup_validation_and_duplicate_rejection(self):
        # Short password -> 400
        r_short = self.client.post(
            "/auth/signup",
            json={"name": "Short", "email": "short@example.com", "password": "123"},
            headers={"X-Requested-With": "XMLHttpRequest"},
        )
        self.assertEqual(r_short.status_code, 400)

        # Valid signup -> 200
        r_ok = self.client.post(
            "/auth/signup",
            json={"name": "Valid User", "email": "valid.user@example.com", "password": "StrongPass123"},
            headers={"X-Requested-With": "XMLHttpRequest"},
        )
        self.assertEqual(r_ok.status_code, 200)
        self.assertTrue(r_ok.get_json()["success"])

        # Duplicate email -> 409 Conflict
        r_dup = self.client.post(
            "/auth/signup",
            json={"name": "Imposter", "email": "valid.user@example.com", "password": "OtherPassword1"},
            headers={"X-Requested-With": "XMLHttpRequest"},
        )
        self.assertEqual(r_dup.status_code, 409)
        self.assertFalse(r_dup.get_json()["success"])

    # ------------------------------------------------------------------
    # 2. Demo Login, Idempotency & Data Isolation
    # ------------------------------------------------------------------

    def test_demo_login_ajax_and_dashboard_rendering(self):
        resp = self.client.post(
            "/auth/demo",
            headers={"X-Requested-With": "XMLHttpRequest", "Accept": "application/json"},
        )
        self.assertEqual(resp.status_code, 200)
        payload = resp.get_json()
        self.assertTrue(payload["success"])
        self.assertEqual(payload["user"]["role"], "demo")
        self.assertTrue(payload["user"]["is_demo"])
        self.assertEqual(payload["redirect_url"], "/dashboard")

        # Verify demo user lands on populated dashboard with real seeded data
        dash = self.client.get("/dashboard")
        self.assertEqual(dash.status_code, 200)
        html = dash.data.decode("utf-8")
        self.assertIn("Alex Morgan", html)
        self.assertIn("Full Stack Developer", html)
        self.assertIn("alex_morgan_fullstack_resume.pdf", html)
        self.assertIn("Demo Workspace", html)
        # Never expose demo password in HTML
        self.assertNotIn(Config.DEMO_USER_PASSWORD, html)

        # Verify core inner routes work for demo user
        for path in ("/career/dashboard", "/roadmap", "/study", "/practice", "/quiz", "/explore", "/profile", "/improvements", "/progress"):
            with self.subTest(path=path):
                r = self.client.get(path)
                self.assertEqual(r.status_code, 200)

    def test_demo_seeding_is_idempotent(self):
        with self.app.app_context():
            u1 = ensure_demo_account_seeded()
            u2 = ensure_demo_account_seeded()
            self.assertEqual(u1["id"], u2["id"])
            conn = get_db_connection()
            try:
                user_cnt = conn.execute("SELECT count(*) AS c FROM users WHERE email = ?", (Config.DEMO_USER_EMAIL,)).fetchone()["c"]
                sub_cnt = conn.execute("SELECT count(*) AS c FROM submissions WHERE id = ?", (DEMO_SUBMISSION_ID,)).fetchone()["c"]
                self.assertEqual(user_cnt, 1)
                self.assertEqual(sub_cnt, 1)
            finally:
                conn.close()

    def test_demo_user_isolated_from_private_users(self):
        with self.app.app_context():
            private_user = create_user("private.user@example.com", "PrivPass!99", "Private User")
            priv_sub_id = f"sub_priv_{uuid.uuid4().hex[:8]}"
            save_submission({
                "id": priv_sub_id,
                "original_filename": "private_secret_cv.pdf",
                "stored_filename": "private_secret_cv.pdf",
                "file_path": "dummy/private.pdf",
                "file_size": 1024,
                "file_type": "PDF",
                "target_role": "Security Architect",
                "job_description": "",
                "status": "analysis_complete",
                "analysis_status": "complete",
                "user_id": private_user["id"],
            })

        # Sign in as demo user
        r_demo = self.client.post("/auth/demo", headers={"X-Requested-With": "XMLHttpRequest"})
        self.assertEqual(r_demo.status_code, 200)

        # Demo user cannot view private user's records
        self.assertEqual(self.client.get(f"/analyze?id={priv_sub_id}").status_code, 403)
        self.assertEqual(self.client.get(f"/career/dashboard?id={priv_sub_id}").status_code, 403)
        self.assertEqual(self.client.get(f"/api/analysis/status/{priv_sub_id}").status_code, 403)
        r_role = self.client.post(
            "/career/set-target-role",
            json={"submission_id": priv_sub_id, "target_role": "Hacked Role"},
        )
        self.assertEqual(r_role.status_code, 403)

    # ------------------------------------------------------------------
    # 3. Dedicated Auth & Legal Pages + Secret Safety
    # ------------------------------------------------------------------

    def test_auth_and_legal_pages_render_without_exposing_secrets(self):
        for path in ("/", "/login", "/signup", "/privacy", "/terms", "/help"):
            with self.subTest(path=path):
                r = self.client.get(path)
                self.assertEqual(r.status_code, 200)
                html = r.data.decode("utf-8")
                self.assertNotIn(Config.DEMO_USER_PASSWORD, html)
                self.assertNotIn(Config.SECRET_KEY, html)

        login_html = self.client.get("/login").data.decode("utf-8")
        self.assertIn("Try Demo Account", login_html)
        self.assertIn('action="/auth/demo"', login_html)

    # ------------------------------------------------------------------
    # 4. Vercel Config & Serverless Path Compatibility
    # ------------------------------------------------------------------

    def test_vercel_config_and_wsgi_entrypoint(self):
        vercel_json_path = os.path.join(str(Config.BASE_DIR), "vercel.json")
        self.assertTrue(os.path.exists(vercel_json_path))
        with open(vercel_json_path, "r", encoding="utf-8") as f:
            vcfg = json.load(f)
        self.assertEqual(vcfg.get("framework"), "flask")
        self.assertIn("app.py", vcfg.get("functions", {}))

        # Verify public/static mirrors static/ for Vercel Edge CDN serving
        for rel_asset in ("css/design-system.css", "css/style.css", "css/search.css", "js/app.js"):
            pub_path = os.path.join(str(Config.BASE_DIR), "public", "static", rel_asset)
            self.assertTrue(os.path.exists(pub_path), f"Missing CDN asset: {pub_path}")

        # Verify path normalization middleware rescues /api/index.py and /app.py
        from app import _normalize_vercel_path, app as root_app
        self.assertIsNotNone(root_app)
        captured = {}
        def dummy_wsgi(environ, start_response):
            captured["path"] = environ.get("PATH_INFO")
            return [b"ok"]
        wrapped = _normalize_vercel_path(dummy_wsgi)
        wrapped({"PATH_INFO": "/api/index.py"}, lambda *a: None)
        self.assertEqual(captured["path"], "/")
        wrapped({"PATH_INFO": "/api/index", "HTTP_X_VERCEL_ORIGINAL_PATH": "/dashboard"}, lambda *a: None)
        self.assertEqual(captured["path"], "/dashboard")

        vclient = root_app.test_client()
        self.assertEqual(vclient.get("/static/css/style.css").status_code, 200)
        self.assertEqual(vclient.get("/favicon.ico").status_code, 204)

        # Verify _default_db_path & _default_upload_folder switch to /tmp under VERCEL=1
        import config as cfg_mod
        old_vercel = os.environ.get("VERCEL")
        old_db = os.environ.pop("DATABASE_PATH", None)
        old_up = os.environ.pop("UPLOAD_FOLDER", None)
        try:
            os.environ["VERCEL"] = "1"
            # Reload helper evaluation
            import importlib
            importlib.reload(cfg_mod)
            self.assertTrue(cfg_mod.IS_VERCEL)
            self.assertEqual(cfg_mod._default_db_path(), "/tmp/resumeai.db")
            self.assertEqual(cfg_mod._default_upload_folder(), "/tmp/resumeai_uploads")
        finally:
            if old_vercel is None:
                os.environ.pop("VERCEL", None)
            else:
                os.environ["VERCEL"] = old_vercel
            if old_db is not None:
                os.environ["DATABASE_PATH"] = old_db
            if old_up is not None:
                os.environ["UPLOAD_FOLDER"] = old_up
            importlib.reload(cfg_mod)


if __name__ == "__main__":
    unittest.main()

