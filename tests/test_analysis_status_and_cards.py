"""
Tests for Genuine Resume Analysis Lifecycle, User-Scoped Status Endpoint,
and White-Card Typography & Contrast Requirements (Milestone 5 Hardening).
"""

import io
import unittest
import json
import uuid
from app import create_app
from database.db import init_db, get_db_connection, save_submission
from services.career_track.notification_service import NotificationService


SAMPLE_PDF_BYTES = (
    b"%PDF-1.4\n"
    b"1 0 obj\n<< /Type /Catalog /Pages 2 0 R >>\nendobj\n"
    b"2 0 obj\n<< /Type /Pages /Kids [3 0 R] /Count 1 >>\nendobj\n"
    b"3 0 obj\n<< /Type /Page /Parent 2 0 R /MediaBox [0 0 612 792] /Contents 4 0 R >>\nendobj\n"
    b"4 0 obj\n<< /Length 120 >>\nstream\nBT\n/F1 12 Tf\n100 700 Td\n(Candidate Resume - Python Developer - Skills: Python, Flask, Docker) Tj\nET\nendstream\nendobj\n"
    b"xref\n0 5\n0000000000 65535 f \n0000000010 00000 n \n0000000060 00000 n \n00000000117 00000 n \n00000000212 00000 n \n"
    b"trailer\n<< /Size 5 /Root 1 0 R >>\nstartxref\n382\n%%EOF"
)


class TestAnalysisStatusAndCards(unittest.TestCase):
    """Verify analysis status lifecycle, user isolation, notifications, and card styling."""

    @classmethod
    def setUpClass(cls):
        cls.app = create_app()
        cls.app.config['TESTING'] = True
        cls.app.config['WTF_CSRF_ENABLED'] = False
        with cls.app.app_context():
            init_db()

    def setUp(self):
        self.client = self.app.test_client()

    def test_status_endpoint_not_found(self):
        """Querying status of nonexistent submission must return 404."""
        resp = self.client.get('/api/analysis/status/nonexistent-id-99999')
        self.assertEqual(resp.status_code, 404)
        data = resp.get_json()
        self.assertFalse(data['success'])
        self.assertIn("not found", data['error'].lower())

    def test_status_endpoint_user_isolation(self):
        """User A must NOT be able to view User B's analysis status (ROLE 9)."""
        # 1. Create a submission owned by user_b
        sub_b_id = f"test-sub-user-b-{uuid.uuid4().hex[:10]}"
        save_submission({
            'id': sub_b_id,
            'original_filename': 'resume_user_b.pdf',
            'stored_filename': 'safe_resume_user_b.pdf',
            'file_path': 'dummy/path/b.pdf',
            'file_size': 1024,
            'file_type': 'PDF',
            'target_role': 'Cloud Engineer',
            'job_description': 'AWS & Terraform',
            'status': 'analysis_complete',
            'analysis_status': 'complete',
            'user_id': 'user_b_authenticated'
        })

        # 2. User A logs in
        with self.client.session_transaction() as sess:
            sess['user_id'] = 'user_a_authenticated'
            sess['user_name'] = 'User A'

        # 3. User A attempts to view User B's analysis status
        resp = self.client.get(f'/api/analysis/status/{sub_b_id}')
        self.assertEqual(resp.status_code, 403)
        data = resp.get_json()
        self.assertFalse(data['success'])
        self.assertIn("denied", data['error'].lower())

    def test_status_endpoint_owner_access(self):
        """The authenticated owner can access their own submission status."""
        sub_owner_id = f"test-sub-owner-{uuid.uuid4().hex[:10]}"
        save_submission({
            'id': sub_owner_id,
            'original_filename': 'resume_owner.pdf',
            'stored_filename': 'safe_resume_owner.pdf',
            'file_path': 'dummy/path/owner.pdf',
            'file_size': 2048,
            'file_type': 'PDF',
            'target_role': 'Full Stack Developer',
            'job_description': 'React & Flask',
            'status': 'analysis_complete',
            'analysis_status': 'complete',
            'user_id': 'owner_user_777'
        })

        with self.client.session_transaction() as sess:
            sess['user_id'] = 'owner_user_777'

        resp = self.client.get(f'/api/analysis/status/{sub_owner_id}')
        self.assertEqual(resp.status_code, 200)
        data = resp.get_json()
        self.assertTrue(data['success'])
        self.assertEqual(data['submission_id'], sub_owner_id)
        self.assertEqual(data['status'], 'analysis_complete')
        self.assertEqual(data['analysis_status'], 'complete')
        self.assertTrue(data['is_complete'])
        self.assertFalse(data['is_failed'])

    def test_processing_status_reporting(self):
        """Status endpoint correctly identifies a submission currently in 'processing' state."""
        sub_proc_id = f"test-sub-processing-{uuid.uuid4().hex[:10]}"
        save_submission({
            'id': sub_proc_id,
            'original_filename': 'resume_processing.pdf',
            'stored_filename': 'safe_processing.pdf',
            'file_path': 'dummy/path/proc.pdf',
            'file_size': 4096,
            'file_type': 'PDF',
            'target_role': 'Data Analyst',
            'job_description': 'SQL, Python',
            'status': 'uploaded_pending_analysis',
            'analysis_status': 'processing',
            'user_id': None
        })

        with self.client.session_transaction() as sess:
            sess['last_submission_id'] = sub_proc_id

        resp = self.client.get(f'/api/analysis/status/{sub_proc_id}')
        self.assertEqual(resp.status_code, 200)
        data = resp.get_json()
        self.assertTrue(data['success'])
        self.assertEqual(data['analysis_status'], 'processing')
        self.assertTrue(data['is_processing'])
        self.assertFalse(data['is_complete'])
        self.assertFalse(data['is_failed'])

    def test_failed_status_reporting(self):
        """Status endpoint correctly identifies when analysis has failed."""
        sub_fail_id = f"test-sub-failed-{uuid.uuid4().hex[:10]}"
        save_submission({
            'id': sub_fail_id,
            'original_filename': 'resume_failed.pdf',
            'stored_filename': 'safe_failed.pdf',
            'file_path': 'dummy/path/fail.pdf',
            'file_size': 1024,
            'file_type': 'PDF',
            'target_role': 'DevOps Engineer',
            'job_description': 'Kubernetes',
            'status': 'document_processed_analysis_failed',
            'analysis_status': 'failed',
            'user_id': None
        })

        with self.client.session_transaction() as sess:
            sess['last_submission_id'] = sub_fail_id

        resp = self.client.get(f'/api/analysis/status/{sub_fail_id}')
        self.assertEqual(resp.status_code, 200)
        data = resp.get_json()
        self.assertTrue(data['success'])
        self.assertEqual(data['analysis_status'], 'failed')
        self.assertFalse(data['is_processing'])
        self.assertFalse(data['is_complete'])
        self.assertTrue(data['is_failed'])

    def test_upload_flow_preserves_notifications(self):
        """Uploading and analyzing a resume generates Career Track notifications (ROLE 8)."""
        pdf_data = (io.BytesIO(SAMPLE_PDF_BYTES), "candidate_cv.pdf")
        resp = self.client.post('/analyze', data={
            'resume_file': pdf_data,
            'target_role': 'Python Developer',
            'job_description': 'Python, Flask, Docker experience required.'
        }, headers={'X-Requested-With': 'XMLHttpRequest'})

        self.assertEqual(resp.status_code, 200)
        data = resp.get_json()
        self.assertTrue(data['success'])
        sub_id = data['submission_id']

        # Verify notifications were created
        notifs = NotificationService.get_user_notifications(sub_id)
        self.assertGreaterEqual(len(notifs), 1, "At least one initial notification must be created")
        titles = [n.title for n in notifs]
        self.assertTrue(any("Roadmap" in t or "Gaps" in t or "Step" in t for t in titles))

    def test_analyzer_template_contains_white_card_state_elements(self):
        """GET /analyzer must render the genuine Analysis Status Card elements in HTML."""
        resp = self.client.get('/analyzer')
        self.assertEqual(resp.status_code, 200)
        html = resp.data.decode('utf-8')

        # Check genuine analysis status card elements
        self.assertIn('id="analysisStatusCard"', html)
        self.assertIn('id="analysisStateProcessing"', html)
        self.assertIn("Analyzing your resume…", html)
        self.assertIn('id="analysisStateCompleted"', html)
        self.assertIn("Analysis Complete", html)
        self.assertIn('id="analysisStateFailed"', html)
        self.assertIn("Analysis couldn't be completed", html)
        self.assertIn('id="btnRetryAnalysis"', html)
        self.assertIn('id="submitBtn"', html)

    def test_css_rules_enforce_white_card_and_dark_text(self):
        """Verify CSS contains white card backgrounds and high-contrast dark text rules."""
        resp = self.client.get('/static/css/style.css')
        self.assertEqual(resp.status_code, 200)
        css = resp.data.decode('utf-8')

        # Check analysis-status-card has white background and dark text
        self.assertIn('.analysis-status-card {', css)
        self.assertIn('background: #FFFFFF', css)
        self.assertIn('color: #102A43', css)

        # Check career-notifications-wrap has white background and dark text
        self.assertIn('.career-notifications-wrap {', css)
        self.assertIn('.notif-item {', css)
        self.assertIn('.notif-section-title {', css)

        # Check engine-notice-card has white background and dark text
        self.assertIn('.engine-notice-card {', css)
        self.assertIn('.notice-title {', css)
        self.assertIn('.notice-text {', css)

    def test_analyzer_upload_card_is_white_and_no_dark_wrapper(self):
        """ROLE 5: Verify analyzer wrapper has no dark background and upload card is white."""
        resp = self.client.get('/static/css/style.css')
        self.assertEqual(resp.status_code, 200)
        css = resp.data.decode('utf-8')

        # Check analyzer-page-wrapper background is transparent (not #0a0f1d)
        self.assertIn('.analyzer-page-wrapper {', css)
        self.assertIn('background: transparent', css)

        # Check analyzer-upload-card is white with high contrast dark text tokens
        self.assertIn('.analyzer-upload-card {', css)
        self.assertIn('background: #FFFFFF', css)
        self.assertIn('border: 1px solid #D7E2EE', css)
        self.assertIn('--text-primary: #102A43', css)
        self.assertIn('--text-secondary: #294765', css)

        # Check drop-zone is light
        self.assertIn('.analyzer-drop-zone {', css)
        self.assertIn('background: #F8FAFC', css)

    def test_toast_notification_card_is_white(self):
        """ROLE 6: Verify toast notification card is white with clear visible dark text."""
        resp = self.client.get('/static/css/style.css')
        self.assertEqual(resp.status_code, 200)
        css = resp.data.decode('utf-8')

        self.assertIn('.toast {', css)
        self.assertIn('.toast-message {', css)
        self.assertIn('color: #294765', css)

    def test_report_cards_are_white(self):
        """ROLE 7: Verify career-entry-card and analysis-section cards are white with dark text."""
        resp = self.client.get('/static/css/style.css')
        self.assertEqual(resp.status_code, 200)
        css = resp.data.decode('utf-8')

        # Check career-entry-card is white
        self.assertIn('.career-entry-card {', css)
        self.assertIn('.career-entry-title {', css)
        self.assertIn('color: #102A43', css)

        # Check analysis-section cards are white
        self.assertIn('.analysis-section {', css)
        self.assertIn('color: #102A43', css)
        self.assertIn('.section-card-title {', css)

    def test_six_report_cards_compact_responsive_grid(self):
        """ROLE 2 & ROLE 19: Verify 6 report cards are arranged in single-column full-width broad layout."""
        resp = self.client.get('/static/css/style.css')
        self.assertEqual(resp.status_code, 200)
        css = resp.data.decode('utf-8')

        # Outer layout: Single-column full-width cards stacked vertically (one broad card per row)
        self.assertIn('.analysis-grid {', css)
        self.assertIn('display: flex', css)
        self.assertIn('flex-direction: column', css)
        self.assertIn('width: 100%', css)

        # Each section is full-width
        self.assertIn('.analysis-section {', css)
        self.assertIn('width: 100%', css)

        # Internal horizontal row and comparative grid layouts
        self.assertIn('.finding-card {', css)
        self.assertIn('minmax(280px, 1.1fr) minmax(0, 2.5fr)', css)
        self.assertIn('.bullet-guidance-card {', css)
        self.assertIn('200px minmax(0, 1fr) minmax(0, 1.25fr)', css)
        self.assertIn('.keyword-grid {', css)
        self.assertIn('repeat(4, minmax(0, 1fr))', css)
        self.assertIn('.categorized-skills-grid {', css)
        self.assertIn('.report-detail-row {', css)
        self.assertIn('.report-detail-grid {', css)

        # Verify HTML report template contains all 6 analysis sections
        report_resp = self.client.get('/analyze')
        self.assertEqual(report_resp.status_code, 200)
        html = report_resp.data.decode('utf-8')
        self.assertIn('id="section-overview"', html)
        self.assertIn('id="section-recruiter"', html)
        self.assertIn('id="section-keywords"', html)
        self.assertIn('id="section-skills"', html)
        self.assertIn('id="section-structure"', html)
        self.assertIn('id="section-improvements"', html)


if __name__ == '__main__':
    unittest.main()


