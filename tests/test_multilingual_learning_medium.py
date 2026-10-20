"""
Test Suite: English-Only System & Removal of Multilingual Controls
Validates comprehensive English-only conversion:
1. Language registry is English-only (en).
2. Code normalization always resolves to English.
3. Default learning medium is English.
4. Language-switching endpoints are deactivated / return 410 Gone.
5. Old session/cookie preferences ('de', 'ja') cannot switch UI into German or foreign languages.
6. Landing page DOM contains no language selector, popover, or switch JS.
7. Base layout and dashboard DOM contain no language modal or trigger button.
8. Profile view contains no 'Preferred Learning Medium' block.
9. Study topic detail page contains no 'Change Medium' button.
10. GET /health features list does NOT include 'multilingual_learning_medium'.
11. Translation dictionary contains only English strings and resolves exclusively in English.
12. GET /api/translations returns English translation dictionary.
13. AI teaching endpoints (explain, practice, hint, tutor) produce English output.
14. Curriculum localizer returns English topics without German translation.
15. Rendered HTML tags declare lang="en" and dir="ltr".
"""

import os
import json
import unittest
from unittest.mock import patch, MagicMock

from app import create_app
from config import Config
from database.db import init_db
from database.auth_db import create_user, get_user_by_id
from services.multilingual.language_registry import (
    SUPPORTED_LANGUAGES,
    is_supported_language,
    get_language_info,
    normalize_language_code,
    get_supported_languages
)
from services.multilingual.teaching_engine import MultilingualTeachingEngine
from services.multilingual.translations import t, get_all_translations_for_lang
from services.multilingual.curriculum_localizer import localize_topic_curriculum


class TestEnglishOnlyAndRemovedMultilingual(unittest.TestCase):

    @classmethod
    def setUpClass(cls):
        cls.orig_db_path = Config.DATABASE_PATH
        cls.test_db_path = os.path.join(str(Config.BASE_DIR), 'database', 'test_english_only.db')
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
    # 1. Registry is English-Only
    # -------------------------------------------------------------------------
    def test_01_language_registry_english_only(self):
        """Supported languages list contains only English."""
        langs = get_supported_languages()
        self.assertEqual(len(langs), 1)
        self.assertEqual(langs[0]['code'], 'en')
        self.assertEqual(langs[0]['name'], 'English')

        self.assertTrue(is_supported_language('en'))
        self.assertTrue(is_supported_language('en-US'))
        self.assertFalse(is_supported_language('de'))
        self.assertFalse(is_supported_language('ja'))
        self.assertFalse(is_supported_language('fr'))
        self.assertFalse(is_supported_language('es'))

        info = get_language_info('en')
        self.assertEqual(info['code'], 'en')
        self.assertEqual(info['direction'], 'ltr')

    def test_02_language_code_normalization(self):
        """Any language code input normalizes to 'en'."""
        self.assertEqual(normalize_language_code('de'), 'en')
        self.assertEqual(normalize_language_code('ja'), 'en')
        self.assertEqual(normalize_language_code('zh'), 'en')
        self.assertEqual(normalize_language_code('unknown-xyz'), 'en')

    # -------------------------------------------------------------------------
    # 2. Preference Endpoint & Deactivated Switching
    # -------------------------------------------------------------------------
    def test_03_get_learning_language_returns_english(self):
        """GET /api/settings/learning-language returns English metadata."""
        res = self.client.get('/api/settings/learning-language')
        self.assertEqual(res.status_code, 200)
        data = res.get_json()
        self.assertTrue(data['success'])
        self.assertEqual(data['language']['code'], 'en')
        self.assertEqual(data['language']['name'], 'English')

    def test_04_reject_language_switching(self):
        """POST /api/settings/learning-language rejects switching with HTTP 410 Gone."""
        res = self.client.post('/api/settings/learning-language', json={'language_code': 'de'})
        self.assertEqual(res.status_code, 410)
        data = res.get_json()
        self.assertFalse(data['success'])
        self.assertIn('removed', data['error'].lower())

    def test_05_old_session_or_cookie_cannot_switch_interface(self):
        """Stale session or cookie with 'de' does not switch interface to German."""
        with self.client.session_transaction() as sess:
            sess['learning_language'] = 'de'

        self.client.set_cookie(key='resumeai_learning_lang', value='de')

        res = self.client.get('/')
        self.assertEqual(res.status_code, 200)
        html = res.data.decode('utf-8')

        # Must be in English, not German
        self.assertIn('Turn Your Resume Into a', html)
        self.assertNotIn('Verwandle deinen Lebenslauf', html)
        self.assertNotIn('Mein Karrierestatus', html)

    # -------------------------------------------------------------------------
    # 3. DOM & UI Removal Checks
    # -------------------------------------------------------------------------
    def test_06_no_language_picker_in_landing_html(self):
        """Landing page HTML does not render lp-lang-picker or switch scripts."""
        res = self.client.get('/')
        self.assertEqual(res.status_code, 200)
        html = res.data.decode('utf-8')
        self.assertNotIn('id="lpLangPicker"', html)
        self.assertNotIn('id="lpLangBtn"', html)
        self.assertNotIn('id="lpLangPopover"', html)
        self.assertNotIn('switchLandingLanguage', html)

    def test_07_no_language_modal_in_base_html(self):
        """Dashboard page HTML does not render modalLearningMedium or header language button."""
        res = self.client.get('/dashboard')
        self.assertEqual(res.status_code, 200)
        html = res.data.decode('utf-8')
        self.assertNotIn('id="btnOpenLearningMediumModal"', html)
        self.assertNotIn('id="modalLearningMedium"', html)
        self.assertNotIn('openLearningMediumModal', html)

    def test_08_no_language_section_in_profile(self):
        """Profile view does not render Preferred Learning Medium or Change Medium button."""
        res = self.client.get('/profile')
        self.assertEqual(res.status_code, 200)
        html = res.data.decode('utf-8')
        self.assertNotIn('Preferred Learning Medium', html)
        self.assertNotIn('Change Medium', html)

    def test_09_no_change_medium_in_topic_view(self):
        """Topic view does not render Change Medium button."""
        res = self.client.get('/study/topic/binary-trees-and-traversals')
        self.assertEqual(res.status_code, 200)
        html = res.data.decode('utf-8')
        self.assertNotIn('openLearningMediumModal', html)

    def test_10_html_lang_attribute_is_en(self):
        """Rendered pages declare lang="en" and dir="ltr"."""
        for path in ['/', '/dashboard', '/study', '/practice', '/quiz']:
            res = self.client.get(path)
            self.assertEqual(res.status_code, 200)
            html = res.data.decode('utf-8')
            self.assertIn('lang="en"', html)
            self.assertIn('dir="ltr"', html)

    # -------------------------------------------------------------------------
    # 4. Health Check
    # -------------------------------------------------------------------------
    def test_11_health_check_no_multilingual_feature(self):
        """GET /health features list does NOT contain multilingual_learning_medium."""
        res = self.client.get('/health')
        self.assertEqual(res.status_code, 200)
        data = res.get_json()
        self.assertEqual(data['status'], 'ok')
        self.assertNotIn('multilingual_learning_medium', data.get('features', []))

    # -------------------------------------------------------------------------
    # 5. Translations & Curriculum
    # -------------------------------------------------------------------------
    def test_12_translation_system_english_only(self):
        """t() helper resolves in English regardless of lang argument."""
        self.assertEqual(t("nav.brand"), "ResumeAI")
        self.assertEqual(t("nav.brand", lang="de"), "ResumeAI")
        self.assertEqual(t("nav.brand", lang="ja"), "ResumeAI")
        self.assertEqual(t("nav.analyze", lang="de"), "Analyze My Resume")

        # Unknown key returns formatted fallback
        self.assertEqual(t("custom.special_module"), "Special Module")

        # Master dictionary contains only English
        all_trans = get_all_translations_for_lang("en")
        self.assertIn("nav.brand", all_trans)
        self.assertEqual(all_trans["nav.brand"], "ResumeAI")

    def test_13_api_translations_endpoint(self):
        """GET /api/translations returns English translation dictionary."""
        res = self.client.get('/api/translations?lang=de')
        self.assertEqual(res.status_code, 200)
        data = res.get_json()
        self.assertTrue(data['success'])
        self.assertEqual(data['language'], 'en')
        self.assertEqual(data['translations']['nav.brand'], 'ResumeAI')

    def test_14_curriculum_localizer_returns_english(self):
        """localize_topic_curriculum preserves English content without translating to German."""
        sample_topic = {
            "slug": "binary-trees-and-traversals",
            "title": "Binary Trees & Tree Traversals",
            "difficulty": "Intermediate",
            "content": {
                "what_is_it": "A hierarchical data structure where each node has at most two children."
            }
        }
        res = localize_topic_curriculum(sample_topic, "de")
        self.assertEqual(res["title"], "Binary Trees & Tree Traversals")
        self.assertEqual(res["content"]["what_is_it"], "A hierarchical data structure where each node has at most two children.")

    # -------------------------------------------------------------------------
    # 6. Educational AI Teaching Engine in English
    # -------------------------------------------------------------------------
    def test_15_teaching_engine_generates_english(self):
        """Teaching engine produces structured English lessons and runnable code."""
        engine = MultilingualTeachingEngine()
        mock_resp = json.dumps({
            "explanation": "Binary trees are hierarchical structures.",
            "learning_objective": "Master the core foundations of trees.",
            "runnable_code_example": "def demonstrate_concept(): pass"
        })
        res = engine.generate_explanation("Binary Trees", mock_response=mock_resp)
        self.assertEqual(res["language_code"], "en")
        self.assertEqual(res["language_name"], "English")
        self.assertIn("demonstrate_concept", res["runnable_code_example"])

    def test_16_teaching_api_endpoints(self):
        """POST /api/teaching/explain and /practice return English educational content."""
        mock_exp = json.dumps({
            "explanation": "SQL joins combine rows from two or more tables.",
            "learning_objective": "Master inner and outer joins.",
            "runnable_code_example": "SELECT * FROM users JOIN roles ON users.role_id = roles.id;"
        })
        res_exp = self.client.post('/api/teaching/explain', json={'topic': 'SQL Joins', 'mock_response': mock_exp})
        self.assertEqual(res_exp.status_code, 200)
        data_exp = res_exp.get_json()
        self.assertTrue(data_exp['success'])
        self.assertEqual(data_exp['language']['code'], 'en')

        mock_prac = json.dumps({
            "exercise_title": "SQL Join Exercise",
            "scenario_instruction": "Write an INNER JOIN query.",
            "starter_code": "SELECT ...",
            "solution_code": "SELECT * FROM a JOIN b ON a.id = b.a_id;"
        })
        res_prac = self.client.post('/api/teaching/practice', json={'topic': 'SQL Joins', 'mock_response': mock_prac})
        self.assertEqual(res_prac.status_code, 200)
        data_prac = res_prac.get_json()
        self.assertTrue(data_prac['success'])
        self.assertEqual(data_prac['language']['code'], 'en')


if __name__ == '__main__':
    unittest.main()
