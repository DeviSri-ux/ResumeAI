import os
import io
import unittest
from app import create_app
from config import Config

class TestConfig(Config):
    TESTING = True
    DATABASE_PATH = os.path.join(str(Config.BASE_DIR), 'database', 'test_resumes.db')
    UPLOAD_FOLDER = os.path.join(str(Config.BASE_DIR), 'uploads', 'test_uploads')

SAMPLE_PDF_BYTES = (
    b"%PDF-1.4\n"
    b"1 0 obj\n<< /Type /Catalog /Pages 2 0 R >>\nendobj\n"
    b"2 0 obj\n<< /Type /Pages /Kids [3 0 R] /Count 1 >>\nendobj\n"
    b"3 0 obj\n<< /Type /Page /Parent 2 0 R /MediaBox [0 0 612 792] /Contents 4 0 R >>\nendobj\n"
    b"4 0 obj\n<< /Length 120 >>\nstream\nBT\n/F1 12 Tf\n100 700 Td\n(John Doe - Python Developer - Skills: Python, Flask, SQL) Tj\nET\nendstream\nendobj\n"
    b"xref\n0 5\n0000000000 65535 f \n0000000010 00000 n \n0000000060 00000 n \n00000000117 00000 n \n00000000212 00000 n \n"
    b"trailer\n<< /Size 5 /Root 1 0 R >>\nstartxref\n382\n%%EOF"
)

class ResumeAnalyzerTestCase(unittest.TestCase):
    def setUp(self):
        self.app = create_app(TestConfig)
        self.client = self.app.test_client()
        os.makedirs(TestConfig.UPLOAD_FOLDER, exist_ok=True)

    def tearDown(self):
        # Cleanup test db and test uploads
        if os.path.exists(TestConfig.DATABASE_PATH):
            try:
                os.remove(TestConfig.DATABASE_PATH)
            except Exception:
                pass
        if os.path.exists(TestConfig.UPLOAD_FOLDER):
            try:
                for f in os.listdir(TestConfig.UPLOAD_FOLDER):
                    os.remove(os.path.join(TestConfig.UPLOAD_FOLDER, f))
                os.rmdir(TestConfig.UPLOAD_FOLDER)
            except Exception:
                pass

    def test_homepage_loads(self):
        """Test GET / returns 200 and expected public landing hero content."""
        response = self.client.get('/')
        self.assertEqual(response.status_code, 200)
        content = response.data.decode('utf-8')
        response.close()
        self.assertIn("ResumeAI", content)
        self.assertIn("Turn Your Resume Into a", content)
        self.assertIn("Career Growth Plan", content)
        self.assertIn("Analyze My Resume", content)
        self.assertIn("How It Works", content)
        # The public landing page is a standalone website, not the app shell
        self.assertNotIn('id="globalSidebar"', content)

    def test_health_endpoint(self):
        """Test GET /health returns 200, status ok, and build metadata without secrets."""
        response = self.client.get('/health')
        self.assertEqual(response.status_code, 200)
        data = response.get_json()
        self.assertEqual(data.get("status"), "ok")
        self.assertEqual(data.get("application"), "ResumeAI")
        self.assertIn("version", data)
        self.assertIn("build", data)
        self.assertIn("server_time", data)
        self.assertIn("features", data)
        self.assertNotIn("API_KEY", str(data))
        self.assertNotIn("SECRET", str(data))

    def test_css_and_js_load(self):
        """Test static CSS and JS are accessible and non-empty."""
        css_resp = self.client.get('/static/css/style.css')
        self.assertEqual(css_resp.status_code, 200)
        self.assertIn("--primary", css_resp.data.decode('utf-8'))
        css_resp.close()

        js_resp = self.client.get('/static/js/app.js')
        self.assertEqual(js_resp.status_code, 200)
        self.assertIn("DOMContentLoaded", js_resp.data.decode('utf-8'))
        js_resp.close()

    def test_analysis_shell_page_loads(self):
        """Test GET /analyze renders the 6-pillar empty/standby shell."""
        response = self.client.get('/analyze')
        self.assertEqual(response.status_code, 200)
        content = response.data.decode('utf-8')
        self.assertIn("1. Resume Overview", content)
        self.assertIn("2. Recruiter Review", content)
        self.assertIn("3. Keyword Analysis", content)
        self.assertIn("4. Skills Analysis", content)
        self.assertIn("5. Structure Review", content)
        self.assertIn("6. Improvement Suggestions", content)
        self.assertIn("Awaiting Engine", content)
        self.assertIn("Analysis Engine Standby", content)

    def test_pdf_upload_validation_success(self):
        """Test uploading a valid PDF with target role succeeds."""
        pdf_data = (io.BytesIO(SAMPLE_PDF_BYTES), "john_doe_resume.pdf")
        response = self.client.post('/analyze', data={
            'resume_file': pdf_data,
            'target_role': 'Python Developer',
            'job_description': 'Seeking an experienced Python & Flask developer.'
        }, headers={'X-Requested-With': 'XMLHttpRequest'})

        self.assertEqual(response.status_code, 200)
        json_data = response.get_json()
        self.assertTrue(json_data['success'])
        self.assertEqual(json_data['message'], "Resume uploaded successfully. AI analysis will be available after the analysis engine is connected.")
        self.assertIn('submission_id', json_data)
        self.assertEqual(json_data['data']['target_role'], 'Python Developer')
        self.assertEqual(json_data['data']['file_type'], 'PDF')

    def test_docx_upload_validation_success(self):
        """Test uploading a valid DOCX with target role succeeds."""
        docx_data = (io.BytesIO(b"PK\x03\x04 fake docx binary data"), "jane_doe_resume.docx")
        response = self.client.post('/analyze', data={
            'resume_file': docx_data,
            'target_role': 'AI/ML Engineer',
            'job_description': ''
        }, headers={'X-Requested-With': 'XMLHttpRequest'})

        self.assertEqual(response.status_code, 200)
        json_data = response.get_json()
        self.assertTrue(json_data['success'])
        self.assertEqual(json_data['data']['file_type'], 'DOCX')
        self.assertEqual(json_data['data']['target_role'], 'AI/ML Engineer')

    def test_invalid_file_extension_rejection(self):
        """Test uploading an unsupported extension (.txt, .exe, .py) is rejected."""
        txt_data = (io.BytesIO(b"simple text content"), "resume.txt")
        response = self.client.post('/analyze', data={
            'resume_file': txt_data,
            'target_role': 'Software Engineer'
        }, headers={'X-Requested-With': 'XMLHttpRequest'})

        self.assertEqual(response.status_code, 400)
        json_data = response.get_json()
        self.assertFalse(json_data['success'])
        self.assertIn('file', json_data['errors'])
        self.assertIn("Unsupported file format 'txt'", json_data['errors']['file'])

    def test_empty_file_rejection(self):
        """Test uploading a 0-byte file is rejected."""
        empty_data = (io.BytesIO(b""), "empty_resume.pdf")
        response = self.client.post('/analyze', data={
            'resume_file': empty_data,
            'target_role': 'Data Analyst'
        }, headers={'X-Requested-With': 'XMLHttpRequest'})

        self.assertEqual(response.status_code, 400)
        json_data = response.get_json()
        self.assertFalse(json_data['success'])
        self.assertIn('file', json_data['errors'])
        self.assertIn("empty", json_data['errors']['file'].lower())

    def test_missing_file_rejection(self):
        """Test submitting form without selecting a file is rejected."""
        response = self.client.post('/analyze', data={
            'target_role': 'Full Stack Developer'
        }, headers={'X-Requested-With': 'XMLHttpRequest'})

        self.assertEqual(response.status_code, 400)
        json_data = response.get_json()
        self.assertFalse(json_data['success'])
        self.assertIn('file', json_data['errors'])

    def test_missing_job_role_validation(self):
        """Test submitting without a target job role is rejected."""
        pdf_data = (io.BytesIO(b"%PDF-1.4 test"), "valid.pdf")
        response = self.client.post('/analyze', data={
            'resume_file': pdf_data,
            'target_role': '   '
        }, headers={'X-Requested-With': 'XMLHttpRequest'})

        self.assertEqual(response.status_code, 400)
        json_data = response.get_json()
        self.assertFalse(json_data['success'])
        self.assertIn('role', json_data['errors'])
        self.assertIn("required", json_data['errors']['role'].lower())

    def test_submission_view_with_valid_id(self):
        """Test that report page displays uploaded resume metadata after submission."""
        pdf_data = (io.BytesIO(b"%PDF-1.4 sample content"), "my_cv.pdf")
        post_resp = self.client.post('/analyze', data={
            'resume_file': pdf_data,
            'target_role': 'Data Scientist',
            'job_description': 'Must know PyTorch and Scikit-Learn.'
        }, headers={'X-Requested-With': 'XMLHttpRequest'})

        sub_id = post_resp.get_json()['submission_id']
        get_resp = self.client.get(f'/analyze?id={sub_id}')
        self.assertEqual(get_resp.status_code, 200)
        content = get_resp.data.decode('utf-8')
        self.assertIn("my_cv.pdf", content)
        self.assertIn("Data Scientist", content)
        self.assertIn("Ingestion Verified", content)
        self.assertIn("PyTorch and Scikit-Learn", content)

if __name__ == '__main__':
    unittest.main()
