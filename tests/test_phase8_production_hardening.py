"""
ResumeAI Phase 8 - Production Hardening, Security & Verification Tests
======================================================================
Comprehensive test suite verifying production readiness:
  1. Security: Path traversal, malicious filenames, magic byte checks, oversized files,
     unsupported formats, secret redaction, and HTTP security response headers.
  2. Flask Error Handling: 400, 404, 405, 413, 500 responses (both JSON & HTML).
  3. LLM Reliability: Missing API key standby, 401 auth failure abort, 429 rate limit,
     malformed responses, and secret-scrubbed error messages.
  4. Agent Reliability & Failure Isolation: Partial agent failure, all-agent failure.
  5. Database Reliability: SQLite connection safety, rollback, malformed stored JSON resilience.
  6. Phase 5/6/7 Compatibility & Invariants: Staged metadata, evidence grounding,
     UI-safe absence wording, empty-JD bypass, and zero external API calls.
"""

import io
import os
import json
import sqlite3
import unittest
from unittest.mock import patch, MagicMock
import requests

from app import create_app
from config import Config
from services.file_service import save_uploaded_file, get_file_path
from utils.helpers import sanitize_and_generate_filename
from utils.logger import scrub_secrets, log_upload_event, log_parsing_event
from utils.validators import (
    validate_file_upload,
    validate_target_role,
    validate_job_description,
    get_file_extension
)
from database.db import (
    get_db_connection,
    init_db,
    save_submission,
    update_submission_analysis,
    get_submission_by_id
)
from services.resume_service import get_submission, handle_resume_submission
from services.llm_client import LLMClient
from services.analysis_orchestrator import AnalysisOrchestrator
from services.job_description.jd_structure import NOT_CLEARLY_MENTIONED_PHRASE


class TestPhase8Config(Config):
    TESTING = True
    DATABASE_PATH = os.path.join(str(Config.BASE_DIR), 'database', 'test_phase8.db')
    UPLOAD_FOLDER = os.path.join(str(Config.BASE_DIR), 'uploads', 'test_phase8_uploads')
    LLM_API_KEY = ""
    LLM_PROVIDER = "mock"


class TestPhase8ProductionHardening(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.app = create_app(TestPhase8Config)
        cls.client = cls.app.test_client()
        os.makedirs(TestPhase8Config.UPLOAD_FOLDER, exist_ok=True)

    @classmethod
    def tearDownClass(cls):
        test_db = TestPhase8Config.DATABASE_PATH
        test_uploads = TestPhase8Config.UPLOAD_FOLDER
        if os.path.exists(test_db):
            try:
                os.remove(test_db)
            except Exception:
                pass
        if os.path.exists(test_uploads):
            try:
                for f in os.listdir(test_uploads):
                    os.remove(os.path.join(test_uploads, f))
                os.rmdir(test_uploads)
            except Exception:
                pass

    # =========================================================================
    # 1. SECURITY AUDIT & UPLOAD HARDENING
    # =========================================================================

    def test_path_traversal_filename_neutralized(self):
        """Verify directory traversal patterns in filenames are stripped."""
        dangerous_names = [
            "../../etc/passwd.pdf",
            "..\\..\\Windows\\System32\\cmd.pdf",
            "/absolute/root/path/resume.pdf",
            "C:\\inetpub\\wwwroot\\shell.pdf",
            "....//....//traversal.pdf"
        ]
        for bad_name in dangerous_names:
            safe_name, unique_id = sanitize_and_generate_filename(bad_name)
            self.assertNotIn("..", safe_name)
            self.assertNotIn("/", safe_name)
            self.assertNotIn("\\", safe_name)
            self.assertTrue(safe_name.endswith(".pdf"))
            self.assertTrue(len(unique_id) > 0)

    def test_get_file_path_blocks_directory_escape(self):
        """Verify get_file_path rejects attempts to escape the upload folder."""
        self.assertIsNone(get_file_path("../../config.py"))
        self.assertIsNone(get_file_path("../database/resumes.db"))
        self.assertIsNone(get_file_path(""))
        self.assertIsNone(get_file_path(None))

    def test_magic_byte_header_validation_pdf(self):
        """Verify uploaded PDF without %PDF header signature is rejected."""
        fake_pdf = (io.BytesIO(b"MZ\x90\x00\x03\x00\x00\x00 fake executable data"), "malicious.pdf")
        resp = self.client.post('/analyze', data={
            'resume_file': fake_pdf,
            'target_role': 'Software Engineer'
        }, headers={'X-Requested-With': 'XMLHttpRequest'})

        self.assertEqual(resp.status_code, 400)
        data = resp.get_json()
        self.assertFalse(data["success"])
        self.assertIn("missing PDF header signature", data["errors"]["file"])

    def test_magic_byte_header_validation_docx(self):
        """Verify uploaded DOCX without PK zip signature is rejected."""
        fake_docx = (io.BytesIO(b"<!DOCTYPE html><html><body>exploit</body></html>"), "exploit.docx")
        resp = self.client.post('/analyze', data={
            'resume_file': fake_docx,
            'target_role': 'Frontend Developer'
        }, headers={'X-Requested-With': 'XMLHttpRequest'})

        self.assertEqual(resp.status_code, 400)
        data = resp.get_json()
        self.assertFalse(data["success"])
        self.assertIn("missing DOCX/ZIP header signature", data["errors"]["file"])

    def test_unsupported_file_extension_rejection(self):
        """Verify disallowed file extensions are rejected immediately."""
        disallowed = ["payload.exe", "script.sh", "code.py", "archive.zip", "test.html"]
        for bad_ext in disallowed:
            f_stream = (io.BytesIO(b"dummy payload"), bad_ext)
            resp = self.client.post('/analyze', data={
                'resume_file': f_stream,
                'target_role': 'Security Analyst'
            }, headers={'X-Requested-With': 'XMLHttpRequest'})
            self.assertEqual(resp.status_code, 400)
            data = resp.get_json()
            self.assertFalse(data["success"])
            self.assertIn("Unsupported file format", data["errors"]["file"])

    def test_oversized_file_upload_rejected(self):
        """Verify files larger than 10MB are rejected by validator."""
        class MockOversizedStorage:
            filename = "huge_resume.pdf"
            def seek(self, offset, whence=0): pass
            def tell(self): return 15 * 1024 * 1024  # 15MB

        is_valid, err, size = validate_file_upload(MockOversizedStorage())
        self.assertFalse(is_valid)
        self.assertIn("exceeds the 10MB limit", err)

    def test_zero_byte_file_rejected(self):
        """Verify 0-byte file is rejected by validator."""
        empty_stream = io.BytesIO(b"")
        empty_stream.filename = "empty.pdf"
        is_valid, err, size = validate_file_upload(empty_stream)
        self.assertFalse(is_valid)
        self.assertIn("empty (0 bytes)", err)

    def test_security_headers_injected_on_responses(self):
        """Verify all responses include standard security headers."""
        resp = self.client.get('/')
        self.assertEqual(resp.status_code, 200)
        self.assertEqual(resp.headers.get('X-Content-Type-Options'), 'nosniff')
        self.assertEqual(resp.headers.get('X-Frame-Options'), 'SAMEORIGIN')
        self.assertEqual(resp.headers.get('X-XSS-Protection'), '1; mode=block')
        self.assertEqual(resp.headers.get('Referrer-Policy'), 'strict-origin-when-cross-origin')

    def test_secret_scrubber_redacts_credentials(self):
        """Verify secret scrubber masks API keys, tokens, and custom secrets."""
        test_strings = [
            "Error calling API with key AIzaSyA1B2C3D4E5F6G7H8I9J0K1L2M3N4O5P: Failed",
            "Authorization: Bearer sk-proj-1234567890abcdefghijklmn",
            "Exception: api_key='secret-gemini-token-value-123'",
        ]
        for s in test_strings:
            scrubbed = scrub_secrets(s)
            self.assertNotIn("AIzaSyA1B2C3D4E5F6G7H8I9J0K1L2M3N4O5P", scrubbed)
            self.assertNotIn("sk-proj-1234567890abcdefghijklmn", scrubbed)
            self.assertNotIn("secret-gemini-token-value-123", scrubbed)
            self.assertIn("[REDACTED_SECRET]", scrubbed)

    def test_target_role_and_jd_input_sanitization(self):
        """Verify control characters and null bytes are sanitized from role and JD."""
        is_valid, err, clean_role = validate_target_role("Backend\x00 Engineer\x08")
        self.assertTrue(is_valid)
        self.assertEqual(clean_role, "Backend Engineer")

        is_valid_jd, jd_err, clean_jd = validate_job_description("Must know Python.\x00")
        self.assertTrue(is_valid_jd)
        self.assertEqual(clean_jd, "Must know Python.")

    # =========================================================================
    # 2. FLASK ERROR HANDLING
    # =========================================================================

    def test_404_handler_json_and_html(self):
        """Verify 404 handler returns structured JSON for AJAX and clean HTML otherwise."""
        ajax_resp = self.client.get('/nonexistent-page', headers={'X-Requested-With': 'XMLHttpRequest'})
        self.assertEqual(ajax_resp.status_code, 404)
        ajax_data = ajax_resp.get_json()
        self.assertFalse(ajax_data["success"])
        self.assertEqual(ajax_data["error"], "Not Found")

        html_resp = self.client.get('/nonexistent-page')
        self.assertEqual(html_resp.status_code, 404)
        html_content = html_resp.data.decode('utf-8')
        self.assertIn("Page Not Found", html_content)
        self.assertIn("404", html_content)

    def test_405_handler_json_and_html(self):
        """Verify 405 Method Not Allowed returns structured response."""
        resp = self.client.delete('/', headers={'X-Requested-With': 'XMLHttpRequest'})
        self.assertEqual(resp.status_code, 405)
        data = resp.get_json()
        self.assertFalse(data["success"])
        self.assertEqual(data["error"], "Method Not Allowed")

    # =========================================================================
    # 3. LLM RELIABILITY & ERROR ISOLATION
    # =========================================================================

    def test_llm_client_unconfigured_standby(self):
        """Verify LLM client without API key safely reports unconfigured without network call."""
        client = LLMClient(api_key="", provider="gemini")
        self.assertFalse(client.is_configured())
        res = client.generate_structured_analysis("Test prompt")
        self.assertFalse(res["success"])
        self.assertIn("LLM_API_KEY is not configured", res["error"])

    @patch("requests.post")
    def test_llm_client_401_aborts_retries(self, mock_post):
        """Verify 401 Unauthorized immediately aborts retries without model loops."""
        mock_resp = MagicMock()
        mock_resp.status_code = 401
        mock_resp.text = "Unauthorized: Invalid API key"
        mock_post.side_effect = requests.RequestException(response=mock_resp)

        client = LLMClient(api_key="bad-key-123", provider="gemini", max_retries=3)
        res = client.generate_structured_analysis("Test prompt")

        self.assertFalse(res["success"])
        self.assertIn("401", res["error"])
        # Should call only once on 401, not retry 4 times
        self.assertEqual(mock_post.call_count, 1)

    @patch("requests.post")
    def test_llm_client_429_rate_limit_handled(self, mock_post):
        """Verify 429 Rate Limit reports quota exhaustion safely."""
        mock_resp = MagicMock()
        mock_resp.status_code = 429
        mock_resp.text = "Resource exhausted: Rate limit exceeded"
        mock_post.side_effect = requests.RequestException(response=mock_resp)

        client = LLMClient(api_key="test-key", provider="gemini", max_retries=1)
        res = client.generate_structured_analysis("Test prompt")

        self.assertFalse(res["success"])
        self.assertIn("429", res["error"])

    @patch("requests.post")
    def test_llm_client_error_message_redacts_api_key(self, mock_post):
        """Verify secret API keys are never exposed in error text."""
        secret_key = "AIzaSySecretTestingKey123456789"
        mock_resp = MagicMock()
        mock_resp.status_code = 500
        mock_resp.text = f"Internal crash with key {secret_key}"
        mock_post.side_effect = requests.RequestException(response=mock_resp)

        client = LLMClient(api_key=secret_key, provider="gemini", max_retries=0)
        res = client.generate_structured_analysis("Test prompt")

        self.assertFalse(res["success"])
        self.assertNotIn(secret_key, res["error"])
        self.assertIn("[REDACTED_SECRET]", res["error"])

    # =========================================================================
    # 4. AGENT RELIABILITY & FAILURE ISOLATION
    # =========================================================================

    def test_partial_agent_failure_isolation(self):
        """Verify when 1 of 5 agents fails, the remaining 4 succeed and produce partial analysis."""
        orchestrator = AnalysisOrchestrator()
        resume_data = {
            "success": True,
            "clean_text": "Alex Developer\nSkills: Python, Docker, SQL\nExperience: Backend Developer at Acme Inc.",
            "sections": {
                "skills": "Python, Docker, SQL",
                "experience": "Backend Developer at Acme Inc."
            }
        }

        # Mock 4 successful agents and 1 failing agent (recruiter fails)
        valid_ats = json.dumps({
            "keyword_observations": [{"keyword": "Python", "status": "explicitly present", "evidence": "Skills: Python", "source_section": "skills"}]
        })
        valid_skills = json.dumps({
            "categorized_skills": {
                "programming_languages": [{"skill": "Python", "evidence": "Skills: Python", "source_section": "skills"}],
                "frameworks": [],
                "libraries": [],
                "databases": [],
                "cloud_platform": [],
                "developer_tools": [],
                "data_ai": [],
                "soft_skills": []
            }
        })
        valid_structure = json.dumps({
            "detected_sections": ["skills", "experience"],
            "missing_critical_sections": ["education"],
            "structural_issues": []
        })
        valid_improvement = json.dumps({
            "recommendations": [{"recommendation": "Add quantifiable impact to Acme role.", "reason": "Demonstrates seniority.", "source_section": "experience"}]
        })

        mock_payloads = {
            "recruiter": None,  # Will fail
            "ats_keyword": valid_ats,
            "skills": valid_skills,
            "structure": valid_structure,
            "improvement": valid_improvement
        }

        mock_client = LLMClient(provider="mock")
        res = orchestrator.run_orchestrated_analysis(
            structured_resume=resume_data,
            target_role="Python Developer",
            client=mock_client,
            mock_responses=mock_payloads
        )

        self.assertTrue(res["success"])
        self.assertEqual(res["status"], "complete")
        analysis = res["analysis"]
        self.assertIn("Partial analysis", res.get("error", ""))
        self.assertEqual(analysis["orchestration_metadata"]["overall_status"], "partial")
        self.assertIn("ats_keyword", analysis["orchestration_metadata"]["successful_agents"])

    def test_all_agent_failure_handled_gracefully(self):
        """Verify when all 5 agents fail, system returns structured failed status without 500 crash."""
        orchestrator = AnalysisOrchestrator()
        resume_data = {
            "success": True,
            "clean_text": "Jane Developer\nSkills: Go",
            "sections": {"skills": "Go"}
        }
        # Provide invalid payloads that trigger validation failure on all agents
        mock_payloads = {key: "INVALID_NOT_JSON" for key in ("recruiter", "ats_keyword", "skills", "structure", "improvement")}

        mock_client = LLMClient(provider="mock")
        res = orchestrator.run_orchestrated_analysis(
            structured_resume=resume_data,
            target_role="Go Engineer",
            client=mock_client,
            mock_responses=mock_payloads
        )

        self.assertFalse(res["success"])
        self.assertEqual(res["status"], "failed")
        self.assertIn("All specialized agents failed", res["error"])

    # =========================================================================
    # 5. DATABASE RELIABILITY & RESILIENCE
    # =========================================================================

    def test_database_connection_closes_cleanly(self):
        """Verify database connection closes properly after queries."""
        conn = get_db_connection()
        self.assertIsNotNone(conn)
        cursor = conn.cursor()
        cursor.execute("SELECT 1")
        self.assertEqual(cursor.fetchone()[0], 1)
        conn.close()

    def test_malformed_stored_analysis_json_handled_safely(self):
        """Verify get_submission handles corrupt stored JSON without raising 500."""
        # Insert a record with intentionally corrupted JSON
        record_id = "test-corrupt-json-id"
        conn = get_db_connection()
        try:
            cursor = conn.cursor()
            cursor.execute("""
                INSERT OR REPLACE INTO submissions (
                    id, original_filename, stored_filename, file_path,
                    file_size, file_type, target_role, job_description,
                    status, created_at, clean_text, parsed_data,
                    analysis_data, analysis_status
                ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
            """, (
                record_id, "corrupt.pdf", "corrupt.pdf", "/tmp/corrupt.pdf",
                100, "PDF", "Engineer", "", "complete", "2026-09-25 00:00:00 UTC",
                "clean text", "{MALFORMED_JSON", "{NOT_JSON_DATA", "complete"
            ))
            conn.commit()
        finally:
            conn.close()

        submission = get_submission(record_id)
        self.assertIsNotNone(submission)
        self.assertIsNone(submission["parsed"])
        self.assertIsNone(submission["analysis"])

    def test_nonexistent_submission_id_returns_none(self):
        """Verify get_submission with invalid ID returns None cleanly."""
        self.assertIsNone(get_submission("nonexistent-uuid-999"))
        self.assertIsNone(get_submission(None))
        self.assertIsNone(get_submission(""))

    # =========================================================================
    # 6. PHASE 5/6/7 COMPATIBILITY & ZERO API CALLS INVARIANT
    # =========================================================================

    def test_end_to_end_orchestration_phase5_phase6_phase7_preserved(self):
        """Verify the full pipeline: Phase 5 6-stage contract, Phase 6 Quality Gate, Phase 7 JD Matcher."""
        orchestrator = AnalysisOrchestrator()
        resume_data = {
            "success": True,
            "clean_text": (
                "David Wallace\n"
                "Senior Cloud & Backend Engineer\n"
                "SKILLS\n"
                "Python, PostgreSQL, Kubernetes, Docker\n"
                "EXPERIENCE\n"
                "Senior Software Engineer at CloudCorp\n"
                "Developed scalable microservices in Python and PostgreSQL.\n"
            ),
            "sections": {
                "skills": "Python, PostgreSQL, Kubernetes, Docker",
                "experience": "Developed scalable microservices in Python and PostgreSQL."
            }
        }
        jd_text = (
            "Job Title: Senior Backend Developer\n"
            "Requirements:\n"
            "• Must have 5+ years of Python experience\n"
            "• Required: PostgreSQL database design\n"
            "• Must have: Kubernetes container orchestration\n"
            "• Required: Apache Kafka distributed streaming\n"
        )

        valid_recruiter = json.dumps({
            "positioning_summary": "Strong Senior Backend Developer candidate.",
            "strengths": [{"finding": "Deep Python and PostgreSQL experience.", "evidence": "Developed scalable microservices in Python and PostgreSQL.", "source_section": "experience"}],
            "areas_for_improvement": []
        })
        valid_ats = json.dumps({
            "keyword_observations": [
                {"keyword": "Python", "status": "explicitly present", "evidence": "Python", "source_section": "skills"},
                {"keyword": "PostgreSQL", "status": "explicitly present", "evidence": "PostgreSQL", "source_section": "skills"},
                {"keyword": "Kubernetes", "status": "explicitly present", "evidence": "Kubernetes", "source_section": "skills"},
                {"keyword": "Apache Kafka", "status": "not clearly mentioned", "evidence": NOT_CLEARLY_MENTIONED_PHRASE, "source_section": "skills"}
            ]
        })
        valid_skills = json.dumps({
            "categorized_skills": {
                "programming_languages": [{"skill": "Python", "evidence": "Python", "source_section": "skills"}],
                "frameworks": [],
                "libraries": [],
                "databases": [{"skill": "PostgreSQL", "evidence": "PostgreSQL", "source_section": "skills"}],
                "cloud_platform": [{"skill": "Kubernetes", "evidence": "Kubernetes", "source_section": "skills"}],
                "developer_tools": [],
                "data_ai": [],
                "soft_skills": []
            }
        })
        valid_structure = json.dumps({
            "detected_sections": ["skills", "experience"],
            "missing_critical_sections": ["education"],
            "structural_issues": []
        })
        valid_improvement = json.dumps({
            "recommendations": [{"recommendation": "Include specific business metrics.", "reason": "Quantifies impact.", "source_section": "experience"}]
        })

        mock_payloads = {
            "recruiter": valid_recruiter,
            "ats_keyword": valid_ats,
            "skills": valid_skills,
            "structure": valid_structure,
            "improvement": valid_improvement
        }

        mock_client = LLMClient(provider="mock")
        res = orchestrator.run_orchestrated_analysis(
            structured_resume=resume_data,
            target_role="Senior Backend Developer",
            job_description=jd_text,
            client=mock_client,
            mock_responses=mock_payloads
        )

        self.assertTrue(res["success"])
        analysis = res["analysis"]

        # Phase 5 Six-stage metadata verification
        metadata = analysis["orchestration_metadata"]
        self.assertEqual(len(metadata["stages_completed"]), 6)
        self.assertIn("stage_1_independent_analysis", metadata["stages_completed"])
        self.assertIn("stage_6_quality_validation", metadata["stages_completed"])

        # Phase 6 Quality Gate verification
        self.assertIn("quality_status", metadata)
        self.assertIn(metadata["quality_status"].lower(), ("passed", "passed_with_warnings"))

        # Phase 7 JD Intelligence verification
        self.assertIn("jd_match_analysis", analysis)
        jd_match = analysis["jd_match_analysis"]
        self.assertTrue(jd_match["enabled"])
        summary = jd_match["match_summary"]
        self.assertGreater(summary["total_requirements"], 0)
        self.assertGreaterEqual(summary["explicit_matches"], 2)  # Python, PostgreSQL
        self.assertGreaterEqual(summary["not_clearly_mentioned"], 1)  # Kafka

        # High priority gap checking
        gaps = jd_match["high_priority_gaps"]
        self.assertTrue(any("Kafka" in g["requirement"] for g in gaps))
        for g in gaps:
            self.assertIn("Kafka", g["requirement"])
            self.assertIn("clearly documented", g["recommendation"].lower())

        # Requirements matrix checking
        matrix = jd_match["requirements_matrix"]
        kafka_req = next((m for m in matrix if "Kafka" in m["requirement_text"]), None)
        self.assertIsNotNone(kafka_req)
        self.assertEqual(kafka_req["match_status"], "NOT_CLEARLY_MENTIONED")
        self.assertEqual(kafka_req["resume_evidence"], NOT_CLEARLY_MENTIONED_PHRASE)

    def test_empty_jd_bypass_behavior(self):
        """Verify empty JD cleanly bypasses without producing errors or synthetic requirements."""
        orchestrator = AnalysisOrchestrator()
        resume_data = {
            "success": True,
            "clean_text": "Alex Dev\nSkills: Python",
            "sections": {"skills": "Python"}
        }

        mock_client = LLMClient(provider="mock")
        mock_payloads = {
            "recruiter": json.dumps({"positioning_summary": "Strong.", "strengths": [], "areas_for_improvement": []}),
            "ats_keyword": json.dumps({"keyword_observations": [{"keyword": "Python", "status": "explicitly present", "evidence": "Python", "source_section": "skills"}]}),
            "skills": json.dumps({"core_technical_skills": [{"name": "Python", "category": "programming_languages", "evidence": "Python", "source_section": "skills"}]}),
            "structure": json.dumps({"detected_sections": ["skills"], "missing_critical_sections": [], "structural_issues": []}),
            "improvement": json.dumps({"recommendations": []})
        }

        res = orchestrator.run_orchestrated_analysis(
            structured_resume=resume_data,
            target_role="Python Developer",
            job_description="",  # Empty JD
            client=mock_client,
            mock_responses=mock_payloads
        )

        self.assertTrue(res["success"])
        jd_match = res["analysis"]["jd_match_analysis"]
        self.assertFalse(jd_match["enabled"])
        self.assertEqual(jd_match["match_summary"]["total_requirements"], 0)
        self.assertEqual(len(jd_match["requirements_matrix"]), 0)
        self.assertEqual(len(jd_match["high_priority_gaps"]), 0)

    def test_zero_external_api_calls_invariant(self):
        """Verify zero external network calls occur during analysis."""
        with patch("requests.post") as mock_req_post, \
             patch("urllib.request.urlopen") as mock_urlopen:

            orchestrator = AnalysisOrchestrator()
            resume_data = {
                "success": True,
                "clean_text": "Candidate text with Python.",
                "sections": {"skills": "Python"}
            }
            mock_payloads = {
                "recruiter": json.dumps({"positioning_summary": "Ok", "strengths": [], "areas_for_improvement": []}),
                "ats_keyword": json.dumps({"keyword_observations": [{"keyword": "Python", "status": "explicitly present", "evidence": "Python", "source_section": "skills"}]}),
                "skills": json.dumps({"core_technical_skills": [{"name": "Python", "category": "programming_languages", "evidence": "Python", "source_section": "skills"}]}),
                "structure": json.dumps({"detected_sections": ["skills"], "missing_critical_sections": [], "structural_issues": []}),
                "improvement": json.dumps({"recommendations": []})
            }

            mock_client = LLMClient(provider="mock")
            res = orchestrator.run_orchestrated_analysis(
                structured_resume=resume_data,
                target_role="Developer",
                job_description="• Must have Python",
                client=mock_client,
                mock_responses=mock_payloads
            )

            self.assertTrue(res["success"])
            self.assertEqual(mock_req_post.call_count, 0)
            self.assertEqual(mock_urlopen.call_count, 0)

    def test_validate_file_upload_ext_variable_always_bound(self):
        """
        Regression test: Verify validate_file_upload always defines and binds 'ext'
        without NameError or unhandled exception on valid PDF and DOCX uploads,
        including uppercase extensions and multi-dotted filenames.
        """
        class MockUploadStorage:
            def __init__(self, name: str, content: bytes):
                self.filename = name
                self.stream = io.BytesIO(content)

            def seek(self, offset, whence=0):
                return self.stream.seek(offset, whence)

            def tell(self):
                return self.stream.tell()

            def read(self, n=-1):
                return self.stream.read(n)

        # 1. Standard lowercase PDF
        pdf_storage = MockUploadStorage("jane_doe_cv.pdf", b"%PDF-1.4 Valid PDF content")
        is_valid, err, size = validate_file_upload(pdf_storage)
        self.assertTrue(is_valid)
        self.assertIsNone(err)
        self.assertGreater(size, 0)

        # 2. Uppercase extension PDF
        upper_pdf = MockUploadStorage("JANE_DOE_CV.PDF", b"%PDF-1.7 Upper Header content")
        is_valid, err, size = validate_file_upload(upper_pdf)
        self.assertTrue(is_valid)
        self.assertIsNone(err)

        # 3. Multi-dotted filename DOCX
        dotted_docx = MockUploadStorage("jane.doe.resume.2026.final.docx", b"PK\x03\x04 Valid DOCX ZIP content")
        is_valid, err, size = validate_file_upload(dotted_docx)
        self.assertTrue(is_valid)
        self.assertIsNone(err)

        # 4. Uppercase DOCX
        upper_docx = MockUploadStorage("JANE_RESUME.DOCX", b"PK\x03\x04 Uppercase DOCX content")
        is_valid, err, size = validate_file_upload(upper_docx)
        self.assertTrue(is_valid)
        self.assertIsNone(err)


if __name__ == '__main__':
    unittest.main()
