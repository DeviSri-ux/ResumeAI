"""
Test Suite: Multilingual Learning Medium System
Verifies all 12 core requirements:
1. Default learning-medium selection (en).
2. Selecting and persisting language in guest session.
3. Selecting and persisting language for authenticated users in SQLite users table.
4. Restoring selected language on subsequent sessions.
5. Switching languages without altering resume text, extracted skills, or ATS scores.
6. Passing selected language to the teaching engine.
7. Direct educational generation in target language (Japanese, German, Tamil, Arabic).
8. Preservation of programming keywords, valid syntax, and executable code.
9. Consecutive multi-language requests without session pollution.
10. Handling unsupported languages with friendly 400 responses.
11. Graceful fallback handling when LLM provider is unavailable or fails.
12. Multilingual scripts and RTL direction metadata for Arabic.
"""

import os
import json
import unittest
from unittest.mock import patch, MagicMock

from app import create_app
from config import Config
from database.db import init_db, save_submission, get_db_connection
from database.auth_db import create_user, get_user_by_id, update_user_learning_language
from services.multilingual.language_registry import (
    SUPPORTED_LANGUAGES,
    is_supported_language,
    get_language_info,
    normalize_language_code,
    get_supported_languages
)
from services.multilingual.teaching_engine import MultilingualTeachingEngine
import routes.multilingual_routes as m_routes


class TestMultilingualLearningMedium(unittest.TestCase):

    @classmethod
    def setUpClass(cls):
        cls.orig_db_path = Config.DATABASE_PATH
        cls.test_db_path = os.path.join(str(Config.BASE_DIR), 'database', 'test_multilingual.db')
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
        self.client = self.app.test_client()

    def tearDown(self):
        self.app_context.pop()

    # -------------------------------------------------------------------------
    # 1. Language Registry & Metadata
    # -------------------------------------------------------------------------
    def test_01_language_registry_completeness(self):
        """Verify 13 supported languages with correct ISO codes, native names, and RTL support."""
        langs = get_supported_languages()
        self.assertEqual(len(langs), 13)

        expected_codes = ['en', 'ja', 'de', 'fr', 'es', 'pt', 'zh-CN', 'ko', 'hi', 'ta', 'ml', 'te', 'ar']
        for code in expected_codes:
            self.assertTrue(is_supported_language(code), f"Expected {code} to be supported")
            info = get_language_info(code)
            self.assertIsNotNone(info)
            self.assertTrue(len(info['native_name']) > 0)
            self.assertIn('flag', info)
            self.assertIn('direction', info)

        # Arabic must have RTL direction
        arabic_info = get_language_info('ar')
        self.assertEqual(arabic_info['direction'], 'rtl')

        # English & Japanese must have LTR direction
        self.assertEqual(get_language_info('en')['direction'], 'ltr')
        self.assertEqual(get_language_info('ja')['direction'], 'ltr')

    def test_02_language_code_normalization(self):
        """Verify alias normalization (e.g., 'zh' -> 'zh-CN', 'ja_JP' -> 'ja')."""
        self.assertEqual(normalize_language_code('zh'), 'zh-CN')
        self.assertEqual(normalize_language_code('ja_JP'), 'ja')
        self.assertEqual(normalize_language_code('EN'), 'en')
        self.assertEqual(normalize_language_code('unknown-xyz'), 'en')

    # -------------------------------------------------------------------------
    # 2. Session & Guest Learning Medium Selection
    # -------------------------------------------------------------------------
    def test_03_default_guest_learning_medium(self):
        """Default guest session must be English (en)."""
        res = self.client.get('/api/settings/learning-language')
        self.assertEqual(res.status_code, 200)
        data = res.get_json()
        self.assertTrue(data['success'])
        self.assertEqual(data['language']['code'], 'en')
        self.assertEqual(data['language']['native_name'], 'English')

    def test_04_set_and_persist_guest_learning_medium(self):
        """Guest user can set Japanese ('ja') and have it persist across requests."""
        # Set to Japanese
        res = self.client.post('/api/settings/learning-language', json={'language_code': 'ja'})
        self.assertEqual(res.status_code, 200)
        data = res.get_json()
        self.assertTrue(data['success'])
        self.assertEqual(data['language']['code'], 'ja')
        self.assertEqual(data['language']['native_name'], '日本語')

        # Retrieve again to verify session persistence
        res2 = self.client.get('/api/settings/learning-language')
        self.assertEqual(res2.status_code, 200)
        data2 = res2.get_json()
        self.assertEqual(data2['language']['code'], 'ja')
        self.assertEqual(data2['language']['native_name'], '日本語')

    def test_05_unsupported_language_rejection(self):
        """Selecting an unsupported language returns 400 Bad Request."""
        res = self.client.post('/api/settings/learning-language', json={'language_code': 'klingon'})
        self.assertEqual(res.status_code, 400)
        data = res.get_json()
        self.assertFalse(data['success'])
        self.assertIn('error', data)

    # -------------------------------------------------------------------------
    # 3. Database Persistence for Authenticated Users
    # -------------------------------------------------------------------------
    def test_06_authenticated_user_db_persistence(self):
        """Authenticated user has learning_language saved in database and restored upon login."""
        user = create_user("Polyglot Learner", "polyglot@example.com", "SecurePass123!")
        user_id = user['id']
        self.assertEqual(user.get('learning_language'), 'en')

        # Update in database directly
        ok = update_user_learning_language(user_id, 'de')
        self.assertTrue(ok)

        fetched = get_user_by_id(user_id)
        self.assertEqual(fetched.get('learning_language'), 'de')

        # Login as this user
        with self.client.session_transaction() as sess:
            sess['user_id'] = user_id
            sess['user_name'] = "Polyglot Learner"
            sess['user_email'] = "polyglot@example.com"
            sess['learning_language'] = 'de'

        res = self.client.get('/api/settings/learning-language')
        self.assertEqual(res.status_code, 200)
        data = res.get_json()
        self.assertEqual(data['language']['code'], 'de')
        self.assertEqual(data['language']['native_name'], 'Deutsch')

        # Switch to Tamil via API
        res_switch = self.client.post('/api/settings/learning-language', json={'language_code': 'ta'})
        self.assertEqual(res_switch.status_code, 200)
        self.assertEqual(res_switch.get_json()['language']['code'], 'ta')

        # Check DB to confirm persistence
        fetched_after = get_user_by_id(user_id)
        self.assertEqual(fetched_after.get('learning_language'), 'ta')

    # -------------------------------------------------------------------------
    # 4. Separation of Three Language Concepts
    # -------------------------------------------------------------------------
    def test_07_resume_data_invariance_on_language_change(self):
        """Changing learning medium must NOT alter resume submissions, text, or skills."""
        sub_id = "test_sub_lang_01"
        save_submission({
            "id": sub_id,
            "original_filename": "english_resume.pdf",
            "stored_filename": "english_resume_uuid.pdf",
            "file_path": "/fake/path/english_resume.pdf",
            "file_size": 1024,
            "file_type": "application/pdf",
            "target_role": "Backend Developer",
            "extracted_text": "Experienced Python Software Engineer specializing in backend APIs.",
            "clean_text": "Experienced Python Software Engineer specializing in backend APIs.",
            "parsed_data": json.dumps({
                "skills": ["Python", "Flask", "PostgreSQL"],
                "experience_years": 4
            }),
            "overall_score": 85
        })

        # Switch language to Arabic
        self.client.post('/api/settings/learning-language', json={'language_code': 'ar'})

        # Inspect DB directly to verify submission data is 100% unaltered
        conn = get_db_connection()
        row = conn.execute("SELECT * FROM submissions WHERE id = ?", (sub_id,)).fetchone()
        conn.close()

        self.assertIsNotNone(row)
        self.assertIn("Python Software Engineer", row['clean_text'])
        parsed = json.loads(row['parsed_data'])
        self.assertEqual(parsed['skills'], ["Python", "Flask", "PostgreSQL"])

    # -------------------------------------------------------------------------
    # 5. Teaching Engine Generation & Technical Syntax Preservation
    # -------------------------------------------------------------------------
    def test_08_teaching_engine_direct_generation_mocked(self):
        """Teaching engine directly formulates content in requested language with valid code."""
        engine = MultilingualTeachingEngine()

        mock_raw = json.dumps({
            "language_code": "ja",
            "topic": "Python Functions",
            "learning_objective": "関数の定義と呼び出し",
            "explanation": "Pythonの関数は def キーワードを使用して作成します。",
            "analogy": "料理のレシピのようなものです。材料を渡すと料理が完成します。",
            "code_snippet": "def greet(name):\n    return f'こんにちは、{name}さん！'\n\nprint(greet('ResumeAI'))",
            "practice_prompt": "引数 a と b を足し算して結果を返す add 関数を作成してください。",
            "progressive_hints": [
                "def add(a, b): と記述します。",
                "return a + b を使用します。"
            ],
            "next_step": "関数のデフォルト引数について学習しましょう。"
        })

        with patch.object(engine.llm_client, 'generate_structured_analysis', return_value={"success": True, "raw_response": mock_raw}):
            result = engine.generate_explanation(
                topic="Python Functions",
                language_code="ja",
                level="beginner"
            )

            self.assertEqual(result['language_code'], 'ja')
            self.assertIn('def キーワード', result['explanation'])
            # Programming syntax must remain standard Python
            self.assertIn('def greet(name):', result['code_snippet'])
            self.assertIn('return', result['code_snippet'])

    def test_09_teaching_engine_fallback_preserves_syntax(self):
        """When LLM is unavailable, fallback provides high-quality localized guidance and valid code."""
        engine = MultilingualTeachingEngine()

        # Force fallback by returning success=False
        with patch.object(engine.llm_client, 'generate_structured_analysis', return_value={"success": False, "raw_response": ""}):
            result_de = engine.generate_explanation(
                topic="Binary Search",
                language_code="de",
                level="intermediate"
            )

            self.assertEqual(result_de['language_code'], 'de')
            self.assertIn('Binary Search', result_de['topic'])
            # Must contain runnable Python code with def and while
            self.assertIn('def', result_de['code_snippet'])
            self.assertIn('return', result_de['code_snippet'])

            # Test Tamil fallback
            result_ta = engine.generate_practice_challenge(
                topic="SQL Joins",
                language_code="ta"
            )
            self.assertEqual(result_ta['language_code'], 'ta')
            self.assertIn('SQL', result_ta['scenario_instruction'])
            self.assertIn('def', result_ta['starter_code'])

    # -------------------------------------------------------------------------
    # 6. Teaching API Endpoints Verification
    # -------------------------------------------------------------------------
    def test_10_teaching_api_explain_endpoint(self):
        """POST /api/teaching/explain generates structured explanation in active session language."""
        # Set session to French
        self.client.post('/api/settings/learning-language', json={'language_code': 'fr'})

        mock_fr = json.dumps({
            "language_code": "fr",
            "topic": "Docker Containers",
            "learning_objective": "Comprendre les conteneurs",
            "explanation": "Docker permet d'isoler des applications avec leurs dépendances.",
            "analogy": "C'est comme un conteneur d'expédition standardisé pour des marchandises.",
            "code_snippet": "FROM python:3.11-slim\nWORKDIR /app\nCOPY . .\nCMD [\"python\", \"app.py\"]",
            "hints": ["Utilisez docker build et docker run"],
            "next_step": "Explorer Docker Compose pour orchestrer plusieurs services."
        })

        with patch.object(m_routes.teaching_engine.llm_client, 'generate_structured_analysis', return_value={"success": True, "raw_response": mock_fr}):
            res = self.client.post('/api/teaching/explain', json={
                'topic': 'Docker Containers',
                'level': 'beginner'
            })
            self.assertEqual(res.status_code, 200)
            data = res.get_json()
            self.assertTrue(data['success'])
            self.assertEqual(data['language']['code'], 'fr')
            self.assertIn('data', data)
            self.assertIn('explanation', data['data'])

    def test_11_teaching_api_hint_and_practice_endpoints(self):
        """POST /api/teaching/hint and /practice work smoothly."""
        mock_hint = json.dumps({
            "language_code": "en",
            "hint_level": 2,
            "hint_text": "Remember that a recursive function must have a base case.",
            "guiding_question": "What happens when n reaches 0 or 1?"
        })
        mock_prac = json.dumps({
            "language_code": "en",
            "topic": "Recursion",
            "exercise_title": "Calculate Factorial",
            "scenario_instruction": "Write a recursive function factorial(n).",
            "starter_code": "def factorial(n):\n    # TODO: base case\n    pass",
            "solution_code": "def factorial(n):\n    if n <= 1: return 1\n    return n * factorial(n - 1)",
            "hints": ["Handle n <= 1 first"],
            "verification_checklist": ["Check factorial(5) == 120"]
        })

        with patch.object(m_routes.teaching_engine.llm_client, 'generate_structured_analysis', side_effect=[
            {"success": True, "raw_response": mock_prac},
            {"success": True, "raw_response": mock_hint}
        ]):
            # Practice
            res_prac = self.client.post('/api/teaching/practice', json={
                'topic': 'Recursion'
            })
            self.assertEqual(res_prac.status_code, 200)
            data_prac = res_prac.get_json()
            self.assertTrue(data_prac['success'])

            # Progressive Hint
            res_hint = self.client.post('/api/teaching/hint', json={
                'topic': 'Recursion',
                'step_number': 2
            })
            self.assertEqual(res_hint.status_code, 200)
            data_hint = res_hint.get_json()
            self.assertTrue(data_hint['success'])
            self.assertEqual(data_hint['data']['step_number'], 2)

    def test_12_teaching_api_tutor_conversation(self):
        """POST /api/teaching/tutor conducts conversation in selected learning language."""
        self.client.post('/api/settings/learning-language', json={'language_code': 'es'})

        mock_tutor = json.dumps({
            "language_code": "es",
            "topic_context": "REST APIs",
            "tutor_response": "Un método idempotente es aquel que produce el mismo efecto sin importar cuántas veces se ejecute.",
            "code_example": "PUT /users/123 HTTP/1.1\nContent-Type: application/json\n\n{\"name\": \"Alice\"}",
            "guiding_question": "¿Por qué crees que GET y PUT son idempotentes pero POST no lo es?",
            "actionable_next_step": "Prueba a consultar el estándar RFC 7231 sobre métodos HTTP."
        })

        with patch.object(m_routes.teaching_engine.llm_client, 'generate_structured_analysis', return_value={"success": True, "raw_response": mock_tutor}):
            res = self.client.post('/api/teaching/tutor', json={
                'topic': 'REST APIs',
                'user_message': '¿Qué es un método idempotente?'
            })
            self.assertEqual(res.status_code, 200)
            data = res.get_json()
            self.assertTrue(data['success'])
            self.assertEqual(data['language']['code'], 'es')
            self.assertIn('tutor_response', data['data'])

    # -------------------------------------------------------------------------
    # 7. Health Check Integration
    # -------------------------------------------------------------------------
    def test_13_health_check_features_list(self):
        """GET /health must include multilingual_learning_medium in its features."""
        res = self.client.get('/health')
        self.assertEqual(res.status_code, 200)
        data = res.get_json()
        self.assertEqual(data['status'], 'ok')
        self.assertIn('multilingual_learning_medium', data.get('features', []))

    # -------------------------------------------------------------------------
    # 8. Translation & Localization System Tests
    # -------------------------------------------------------------------------
    def test_14_translation_system_and_helper(self):
        """Verify t() helper resolution, English fallback, and interpolation."""
        from services.multilingual.translations import t, get_all_translations_for_lang

        # 1. Exact match in Japanese
        self.assertEqual(t("nav.analyze", lang="ja"), "履歴書を分析する")

        # 2. Key missing in Japanese falls back cleanly to English
        self.assertEqual(t("nav.brand", lang="ja"), "ResumeAI")

        # 3. Completely unknown key generates readable fallback
        self.assertEqual(t("custom.special_feature", lang="ja"), "Special Feature")

        # 4. Dictionary export includes base English + overrides
        ja_dict = get_all_translations_for_lang("ja")
        self.assertIn("nav.analyze", ja_dict)
        self.assertEqual(ja_dict["nav.analyze"], "履歴書を分析する")
        self.assertIn("landing.features_title_resume", ja_dict)

    def test_15_api_translations_endpoint(self):
        """GET /api/translations returns localized dictionary for client-side JavaScript."""
        res = self.client.get('/api/translations?lang=ja')
        self.assertEqual(res.status_code, 200)
        data = res.get_json()
        self.assertTrue(data['success'])
        self.assertEqual(data['language'], 'ja')
        self.assertEqual(data['translations']['nav.analyze'], '履歴書を分析する')

    def test_16_cookie_persistence_and_auth_carryforward(self):
        """Cookie resumeai_learning_lang is set on language change and carried into user account."""
        # Change language to German
        res = self.client.post('/api/settings/learning-language', json={'language_code': 'de'})
        self.assertEqual(res.status_code, 200)

        # Verify Set-Cookie header contains resumeai_learning_lang
        cookie_header = res.headers.get('Set-Cookie', '')
        self.assertIn('resumeai_learning_lang=de', cookie_header)

        # Create a new user while session/cookie is active
        res_signup = self.client.post('/auth/signup', data={
            'name': 'Hans Mueller',
            'email': 'hans@example.de',
            'password': 'Password123!'
        }, follow_redirects=True)
        self.assertEqual(res_signup.status_code, 200)

        # Check that user in DB received 'de' as learning_language
        conn = get_db_connection()
        row = conn.execute("SELECT learning_language FROM users WHERE email = 'hans@example.de'").fetchone()
        conn.close()
        self.assertIsNotNone(row)
        self.assertEqual(row['learning_language'], 'de')

    def test_17_landing_page_language_picker_rendering(self):
        """Landing page renders .lp-lang-picker directly beside #lpLoginBtn."""
        res = self.client.get('/')
        self.assertEqual(res.status_code, 200)
        html = res.data.decode('utf-8')

        # Selector markup present
        self.assertIn('lp-lang-picker', html)
        self.assertIn('lp-lang-btn', html)
        self.assertIn('id="lpLoginBtn"', html)
        self.assertIn('id="lpLangPopover"', html)
        self.assertIn('switchLandingLanguage', html)

    def test_18_landing_page_dynamic_translation_rendering(self):
        """Setting learning language changes actual rendered HTML content on landing page."""
        # Switch to Japanese
        self.client.post('/api/settings/learning-language', json={'language_code': 'ja'})

        # Render landing page
        res = self.client.get('/')
        self.assertEqual(res.status_code, 200)
        html = res.data.decode('utf-8')

        # Verify Japanese translations appear in rendered page
        self.assertIn('履歴書を分析する', html)
        self.assertIn('すべてはあなたの履歴書を理解することから始まります', html)
        self.assertIn('個別ロードマップ', html)
        self.assertIn('持っているものを知る。', html)

        # Switch back to English
        self.client.post('/api/settings/learning-language', json={'language_code': 'en'})
        res_en = self.client.get('/')
        html_en = res_en.data.decode('utf-8')
        self.assertIn('Analyze My Resume', html_en)
        self.assertIn('Everything Starts With Understanding Your Resume', html_en)

    def test_19_german_ui_localization_across_learning_views(self):
        """Selecting German (de) renders authentic German UI across dashboard, study, practice, quiz, roadmap."""
        # Set language to German in session/cookie
        res = self.client.post('/api/settings/learning-language', json={'language_code': 'de'})
        self.assertEqual(res.status_code, 200)

        # 1. Dashboard
        res_dash = self.client.get('/dashboard')
        self.assertEqual(res_dash.status_code, 200)
        dash_html = res_dash.data.decode('utf-8')
        self.assertIn('Willkommen bei', dash_html)
        self.assertIn('Mein Karrierestatus', dash_html)
        self.assertIn('Mein Lernfortschritt', dash_html)

        # 2. Career Dashboard
        res_career = self.client.get('/career/dashboard')
        self.assertEqual(res_career.status_code, 200)
        career_html = res_career.data.decode('utf-8')
        self.assertTrue('Karriere-Intelligenz' in career_html or 'Dein Karriereprofil' in career_html)

        # 3. Study Hub
        res_study = self.client.get('/study')
        self.assertEqual(res_study.status_code, 200)
        study_html = res_study.data.decode('utf-8')
        self.assertIn('Roadmap-Gesteuertes Lernzentrum', study_html)
        self.assertIn('Lernserie', study_html)

        # 4. Practice Hub
        res_practice = self.client.get('/practice')
        self.assertEqual(res_practice.status_code, 200)
        practice_html = res_practice.data.decode('utf-8')
        self.assertIn('Universelles Adaptives Übungszentrum', practice_html)
        self.assertIn('Gezielt üben. Meisterschaft aufbauen.', practice_html)

        # 5. Quiz Hub
        res_quiz = self.client.get('/quiz')
        self.assertEqual(res_quiz.status_code, 200)
        quiz_html = res_quiz.data.decode('utf-8')
        self.assertIn('Wissen überprüfen. Schwachstellen erkennen.', quiz_html)

        # 6. Roadmap
        res_roadmap = self.client.get('/roadmap')
        self.assertEqual(res_roadmap.status_code, 200)
        roadmap_html = res_roadmap.data.decode('utf-8')
        self.assertTrue('Schalte deine persönliche Karriere-Roadmap frei' in roadmap_html or 'Strukturierte Karriere-Roadmap' in roadmap_html)

    def test_20_german_curriculum_localization_and_code_preservation(self):
        """Curriculum localizer translates pedagogical content into German while strictly preserving executable code."""
        from services.multilingual.curriculum_localizer import localize_topic_curriculum

        sample_topic = {
            "slug": "binary-trees-and-traversals",
            "title": "Binary Trees & Tree Traversals",
            "difficulty": "Intermediate",
            "content": {
                "what_is_it": "A hierarchical data structure where each node has at most two children.",
                "why_it_matters": "Fundamental to search algorithms and compilers.",
                "worked_example": {
                    "problem": "Given a binary search tree...",
                    "steps": ["Step 1: Traverse left"]
                },
                "try_it_yourself": {
                    "prompt": "Write a function...",
                    "hint": "Use recursion"
                }
            }
        }

        # Localize into German
        localized = localize_topic_curriculum(sample_topic, "de")

        # Pedagogical fields are in German
        self.assertEqual(localized["title"], "Binärbäume & Traversierungen")
        self.assertIn("Baum ist eine nicht-lineare", localized["content"]["what_is_it"])
        self.assertIn("balancierte binäre Suchbäume", localized["content"]["why_it_matters"])

        # Executable code in beginner explanation remains strictly intact
        example_code = localized["content"]["explanations"]["beginner"]["example_code_or_text"]
        self.assertIn("class TreeNode:", example_code)
        self.assertIn("def __init__(self, val=0):", example_code)
        self.assertIn("self.val = val", example_code)

    def test_21_german_teaching_engine_code_safety(self):
        """MultilingualTeachingEngine produces German instruction without corrupting Python code."""
        from services.multilingual.language_registry import get_language_info
        engine = MultilingualTeachingEngine()

        fallback = engine._generate_fallback_explanation(
            topic="Binary Trees",
            lang=get_language_info("de"),
            level="Beginner"
        )
        self.assertIsNotNone(fallback)
        self.assertIn("runnable_code_example", fallback)
        # Ensure Python code in the fallback is syntactically valid English keywords
        self.assertIn("def", fallback["runnable_code_example"])
        self.assertIn("return", fallback["runnable_code_example"])
        self.assertIn("Grundlegendes Verständnis", fallback["learning_objective"])


if __name__ == '__main__':
    unittest.main()


