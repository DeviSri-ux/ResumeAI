import os
import io
import unittest
from app import create_app
from config import Config

class E2EIntegrationConfig(Config):
    TESTING = True
    DATABASE_PATH = os.path.join(str(Config.BASE_DIR), 'database', 'e2e_test_resumes.db')
    UPLOAD_FOLDER = os.path.join(str(Config.BASE_DIR), 'uploads', 'e2e_test_uploads')

SAMPLE_PDF_BYTES = (
    b"%PDF-1.4\n"
    b"1 0 obj\n<< /Type /Catalog /Pages 2 0 R >>\nendobj\n"
    b"2 0 obj\n<< /Type /Pages /Kids [3 0 R] /Count 1 >>\nendobj\n"
    b"3 0 obj\n<< /Type /Page /Parent 2 0 R /MediaBox [0 0 612 792] /Contents 4 0 R >>\nendobj\n"
    b"4 0 obj\n<< /Length 120 >>\nstream\nBT\n/F1 12 Tf\n100 700 Td\n(Alex Developer - Python Developer - Skills: Python, FastAPI, Flask, Docker) Tj\nET\nendstream\nendobj\n"
    b"xref\n0 5\n0000000000 65535 f \n0000000010 00000 n \n0000000060 00000 n \n00000000117 00000 n \n00000000212 00000 n \n"
    b"trailer\n<< /Size 5 /Root 1 0 R >>\nstartxref\n382\n%%EOF"
)

class EndToEndHTTPIntegrationTest(unittest.TestCase):
    """
    The 9 End-to-End HTTP Integration Checks for Phase 1:
    1. Homepage loads (200, title & hero copy)
    2. CSS loads (200, non-empty)
    3. JavaScript loads (200, non-empty)
    4. PDF upload successful (valid PDF + role + JD -> 200, required message)
    5. DOCX upload successful (valid DOCX + role -> 200)
    6. Invalid file rejected (.txt -> 400, format error)
    7. Empty file rejected (0 bytes -> 400, empty error)
    8. Missing target role rejected (empty role -> 400, required error)
    9. Report shell page verified with metadata (GET /analyze?id=<id> -> 200, 6 pillars)
    """

    @classmethod
    def setUpClass(cls):
        cls.app = create_app(E2EIntegrationConfig)
        cls.client = cls.app.test_client()
        os.makedirs(E2EIntegrationConfig.UPLOAD_FOLDER, exist_ok=True)

    @classmethod
    def tearDownClass(cls):
        if os.path.exists(E2EIntegrationConfig.DATABASE_PATH):
            try:
                os.remove(E2EIntegrationConfig.DATABASE_PATH)
            except Exception:
                pass
        if os.path.exists(E2EIntegrationConfig.UPLOAD_FOLDER):
            try:
                for f in os.listdir(E2EIntegrationConfig.UPLOAD_FOLDER):
                    os.remove(os.path.join(E2EIntegrationConfig.UPLOAD_FOLDER, f))
                os.rmdir(E2EIntegrationConfig.UPLOAD_FOLDER)
            except Exception:
                pass

    def test_01_homepage_loads(self):
        """Check 1: Homepage loads (200)."""
        resp = self.client.get('/')
        self.assertEqual(resp.status_code, 200)
        content = resp.data.decode('utf-8')
        resp.close()
        self.assertIn("ResumeAI", content)
        self.assertIn("Turn Your Resume Into a Stronger Career Profile", content)

    def test_02_css_loads(self):
        """Check 2: CSS loads (200)."""
        resp = self.client.get('/static/css/style.css')
        self.assertEqual(resp.status_code, 200)
        self.assertGreater(len(resp.data), 500)
        resp.close()

    def test_03_javascript_loads(self):
        """Check 3: JavaScript loads (200)."""
        resp = self.client.get('/static/js/app.js')
        self.assertEqual(resp.status_code, 200)
        self.assertGreater(len(resp.data), 500)
        resp.close()

    def test_04_pdf_upload_successful(self):
        """Check 4: PDF upload successful."""
        pdf_data = (io.BytesIO(SAMPLE_PDF_BYTES), "alex_resume.pdf")
        resp = self.client.post('/analyze', data={
            'resume_file': pdf_data,
            'target_role': 'Python Developer',
            'job_description': 'FastAPI, Flask, Docker experience needed.'
        }, headers={'X-Requested-With': 'XMLHttpRequest'})
        
        self.assertEqual(resp.status_code, 200)
        data = resp.get_json()
        self.assertTrue(data['success'])
        self.assertEqual(data['message'], "Resume uploaded successfully. AI analysis will be available after the analysis engine is connected.")
        self.assertIn('submission_id', data)
        self.__class__.last_submission_id = data['submission_id']

    def test_05_docx_upload_successful(self):
        """Check 5: DOCX upload successful."""
        docx_data = (io.BytesIO(b"PK\x03\x04Sarah_Engineer_Resume_Content_DOCX_Test_File"), "sarah_resume.docx")
        resp = self.client.post('/analyze', data={
            'resume_file': docx_data,
            'target_role': 'AI/ML Engineer'
        }, headers={'X-Requested-With': 'XMLHttpRequest'})

        self.assertEqual(resp.status_code, 200)
        data = resp.get_json()
        self.assertTrue(data['success'])
        self.assertEqual(data['data']['file_type'], 'DOCX')

    def test_06_invalid_file_rejected(self):
        """Check 6: Invalid file rejected (.txt)."""
        txt_data = (io.BytesIO(b"This is a text file"), "invalid.txt")
        resp = self.client.post('/analyze', data={
            'resume_file': txt_data,
            'target_role': 'Full Stack Developer'
        }, headers={'X-Requested-With': 'XMLHttpRequest'})

        self.assertEqual(resp.status_code, 400)
        data = resp.get_json()
        self.assertFalse(data['success'])
        self.assertIn('Unsupported file format', data['errors']['file'])

    def test_07_empty_file_rejected(self):
        """Check 7: Empty file rejected (0 bytes)."""
        empty_data = (io.BytesIO(b""), "empty.pdf")
        resp = self.client.post('/analyze', data={
            'resume_file': empty_data,
            'target_role': 'Software Engineer'
        }, headers={'X-Requested-With': 'XMLHttpRequest'})

        self.assertEqual(resp.status_code, 400)
        data = resp.get_json()
        self.assertFalse(data['success'])
        self.assertIn('empty', data['errors']['file'].lower())

    def test_08_missing_target_role_rejected(self):
        """Check 8: Missing target role rejected."""
        pdf_data = (io.BytesIO(b"%PDF-1.4 test"), "alex_resume.pdf")
        resp = self.client.post('/analyze', data={
            'resume_file': pdf_data,
            'target_role': '   '
        }, headers={'X-Requested-With': 'XMLHttpRequest'})

        self.assertEqual(resp.status_code, 400)
        data = resp.get_json()
        self.assertFalse(data['success'])
        self.assertIn('required', data['errors']['role'].lower())

    def test_09_report_shell_verified_with_metadata(self):
        """Check 9: Report shell page verified with metadata."""
        sub_id = getattr(self.__class__, 'last_submission_id', None)
        self.assertIsNotNone(sub_id, "Submission ID from check 4 should exist")

        resp = self.client.get(f'/analyze?id={sub_id}')
        self.assertEqual(resp.status_code, 200)
        content = resp.data.decode('utf-8')
        resp.close()
        self.assertIn("alex_resume.pdf", content)
        self.assertIn("Python Developer", content)
        self.assertIn("1. Resume Overview", content)
        self.assertIn("2. Recruiter Review", content)
        self.assertIn("3. Keyword Analysis", content)
        self.assertIn("4. Skills Analysis", content)
        self.assertIn("5. Structure Review", content)
        self.assertIn("6. Improvement Suggestions", content)
        self.assertIn("Analysis Engine Standby", content)

if __name__ == '__main__':
    unittest.main()
