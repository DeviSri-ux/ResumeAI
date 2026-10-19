import os
import json
import uuid
import sqlite3
import unittest
from unittest.mock import patch, MagicMock
from io import BytesIO

from config import Config
from services.llm_client import LLMClient
from services.analysis_orchestrator import AnalysisOrchestrator
from services.resume_service import handle_resume_submission, get_submission
from database.db import get_db_connection, init_db

DUMMY_STRUCTURED_RESUME = {
    "success": True,
    "file_type": "docx",
    "metadata": {
        "word_count": 200,
        "page_count": 1,
        "sections_detected": ["contact", "summary", "skills", "experience", "education"]
    },
    "sections": {
        "contact": "Jane Doe | Software Engineer | jane@example.com",
        "summary": "Experienced full stack software engineer with 5 years building web applications.",
        "skills": "Python, TypeScript, React, PostgreSQL, Docker",
        "experience": "Senior Engineer at Tech Corp (2021-Present). Built microservices with Python and React.",
        "education": "B.S. in Computer Science, University of Technology"
    }
}


class AgentFailurePreservationTest(unittest.TestCase):
    """
    Test suite verifying safe preservation of structured agent failure details
    when upstream provider returns 429 rate limit or connection errors.
    """

    def setUp(self):
        self.orchestrator = AnalysisOrchestrator()
        self.secret_key = "hf_testsecretkey1234567890abcdef"
        init_db()

    def test_five_agents_all_fail_mocked_429(self):
        """
        Requirement A: Five agents all fail with mocked 429 rate-limit errors.
        Expected:
          - success == False
          - status == 'failed'
          - successful_count == 0
          - failed_count == 5
          - total_agents == 5
          - failed_agents lists all 5 agents
          - per-agent errors preserved and sanitized
          - no secrets exposed
        """
        mock_client = LLMClient(provider="mock", api_key=self.secret_key)
        rate_limit_error = f"LLM API HTTP 429 error: Rate limit or quota exhausted. Token={self.secret_key}"

        mock_failed_result = {
            "success": False,
            "raw_response": "",
            "error": rate_limit_error,
            "provider": "huggingface",
            "model": "Qwen/Qwen2.5-Coder-32B-Instruct"
        }

        with patch.object(mock_client, 'generate_structured_analysis', return_value=mock_failed_result):
            res = self.orchestrator.run_orchestrated_analysis(
                structured_resume=DUMMY_STRUCTURED_RESUME,
                target_role="Full Stack Developer",
                client=mock_client,
                parallel=False
            )

        self.assertFalse(res["success"])
        self.assertEqual(res["status"], "failed")
        self.assertIsNone(res["analysis"])  # Phase 5 contract compatibility
        self.assertEqual(res["successful_count"], 0)
        self.assertEqual(res["failed_count"], 5)
        self.assertEqual(res["total_agents"], 5)
        self.assertEqual(len(res["failed_agents"]), 5)

        # Verify all 5 expected agents are marked as failed
        expected_agents = {"recruiter", "ats_keyword", "skills", "structure", "improvement"}
        self.assertEqual(set(res["failed_agents"]), expected_agents)

        # Verify per-agent error details and secret scrubbing
        for agent_key in expected_agents:
            self.assertIn(agent_key, res["agent_errors"])
            err_msg = res["agent_errors"][agent_key]
            self.assertIn("429", err_msg)
            # Secret token must be scrubbed
            self.assertNotIn(self.secret_key, err_msg)

        # High-level error summary must be present
        self.assertIn("All specialized agents failed", res["error"])
        self.assertNotIn(self.secret_key, res["error"])

    def test_resume_service_persists_structured_failure(self):
        """
        Requirement B: handle_resume_submission persists safe structured failure payload
        into SQLite analysis_data column when all agents fail.
        """
        from werkzeug.datastructures import FileStorage
        file_content = b"PK\x03\x04" + b"\x00" * 20 + b"Candidate Resume Text\nSkills: Python, React\nExperience: 5 years"
        storage = FileStorage(stream=BytesIO(file_content), filename="test_resume.docx", content_type="application/vnd.openxmlformats-officedocument.wordprocessingml.document")

        mock_parsed = dict(DUMMY_STRUCTURED_RESUME)

        mock_analysis_res = {
            "success": False,
            "status": "failed",
            "analysis": None,
            "error": "All specialized agents failed to return valid analysis. Details: Recruiter (HTTP 429); ATS (HTTP 429)",
            "provider": "huggingface",
            "model": "Qwen/Qwen2.5-Coder-32B-Instruct",
            "total_agents": 5,
            "successful_count": 0,
            "failed_count": 5,
            "failed_agents": ["recruiter", "ats_keyword", "skills", "structure", "improvement"],
            "agent_metadata": {
                "total_agents": 5,
                "successful_count": 0,
                "failed_count": 5,
                "failed_agents": ["recruiter", "ats_keyword", "skills", "structure", "improvement"],
                "status": "failed"
            },
            "agent_results": {
                "recruiter": {"agent": "recruiter", "success": False, "status": "failed", "error": "LLM API HTTP 429 error: Rate limit", "model": "Qwen/Qwen2.5-Coder-32B-Instruct"},
                "ats_keyword": {"agent": "ats_keyword", "success": False, "status": "failed", "error": "LLM API HTTP 429 error: Rate limit", "model": "Qwen/Qwen2.5-Coder-32B-Instruct"},
                "skills": {"agent": "skills", "success": False, "status": "failed", "error": "LLM API HTTP 429 error: Rate limit", "model": "Qwen/Qwen2.5-Coder-32B-Instruct"},
                "structure": {"agent": "structure", "success": False, "status": "failed", "error": "LLM API HTTP 429 error: Rate limit", "model": "Qwen/Qwen2.5-Coder-32B-Instruct"},
                "improvement": {"agent": "improvement", "success": False, "status": "failed", "error": "LLM API HTTP 429 error: Rate limit", "model": "Qwen/Qwen2.5-Coder-32B-Instruct"}
            }
        }

        unique_sub_id = str(uuid.uuid4())
        with patch('services.resume_service.parse_resume_file', return_value=mock_parsed), \
             patch('services.resume_service.analyze_resume', return_value=mock_analysis_res), \
             patch('services.resume_service.save_uploaded_file', return_value=(unique_sub_id, "test_safe.docx", "/tmp/test_safe.docx", len(file_content))):

            success, result = handle_resume_submission(storage, "Full Stack Developer", "")

        self.assertTrue(success)
        self.assertEqual(result["status"], "document_processed_analysis_failed")
        self.assertEqual(result["analysis_status"], "failed")
        self.assertIsNotNone(result["analysis"])
        self.assertEqual(result["analysis"]["agent_metadata"]["successful_count"], 0)
        self.assertEqual(result["analysis"]["agent_metadata"]["failed_count"], 5)

        # Inspect database record
        sub_id = result["id"]
        conn = get_db_connection()
        try:
            cursor = conn.cursor()
            cursor.execute("SELECT analysis_data, analysis_status, status FROM submissions WHERE id = ?", (sub_id,))
            row = cursor.fetchone()
            self.assertIsNotNone(row)
            stored_data = json.loads(row[0])
            self.assertIn("agent_metadata", stored_data)
            self.assertEqual(stored_data["agent_metadata"]["successful_count"], 0)
            self.assertEqual(stored_data["agent_metadata"]["failed_count"], 5)
            self.assertIn("agent_results", stored_data)
            self.assertEqual(len(stored_data["agent_results"]), 5)
            self.assertEqual(row[1], "failed")
            self.assertEqual(row[2], "document_processed_analysis_failed")
        finally:
            conn.close()

    def test_get_submission_preserves_structured_failure(self):
        """
        Requirement C: get_submission() preserves structured failure data
        so the report layer can inspect per-agent failure statuses.
        """
        sub_id = f"test-failure-record-{uuid.uuid4()}"
        failure_payload = {
            "error": "All specialized agents failed to return valid analysis.",
            "provider": "huggingface",
            "model": "Qwen/Qwen2.5-Coder-32B-Instruct",
            "agent_metadata": {
                "total_agents": 5,
                "successful_count": 0,
                "failed_count": 5,
                "failed_agents": ["recruiter", "ats_keyword", "skills", "structure", "improvement"],
                "status": "failed"
            },
            "agent_results": {
                "recruiter": {"agent": "recruiter", "success": False, "status": "failed", "error": "LLM API HTTP 429 error: Rate limit"},
                "ats_keyword": {"agent": "ats_keyword", "success": False, "status": "failed", "error": "LLM API HTTP 429 error: Rate limit"},
                "skills": {"agent": "skills", "success": False, "status": "failed", "error": "LLM API HTTP 429 error: Rate limit"},
                "structure": {"agent": "structure", "success": False, "status": "failed", "error": "LLM API HTTP 429 error: Rate limit"},
                "improvement": {"agent": "improvement", "success": False, "status": "failed", "error": "LLM API HTTP 429 error: Rate limit"}
            },
            "agents": {
                "recruiter": {"success": False, "error": "Recruiter analysis unavailable: HTTP 429"},
                "ats": {"success": False, "error": "ATS analysis unavailable: HTTP 429"},
                "skills": {"success": False, "error": "Skills analysis unavailable: HTTP 429"},
                "structure": {"success": False, "error": "Structure analysis unavailable: HTTP 429"},
                "improvement": {"success": False, "error": "Improvement analysis unavailable: HTTP 429"}
            }
        }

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
                sub_id, "resume.docx", "resume.docx", "/tmp/resume.docx",
                1000, "DOCX", "Full Stack Developer", "",
                "document_processed_analysis_failed", "2026-09-25 10:00:00 UTC",
                "clean text", json.dumps(DUMMY_STRUCTURED_RESUME),
                json.dumps(failure_payload), "failed"
            ))
            conn.commit()
        finally:
            conn.close()

        submission = get_submission(sub_id)
        self.assertIsNotNone(submission)
        self.assertEqual(submission["status"], "document_processed_analysis_failed")
        self.assertEqual(submission["analysis_status"], "failed")

        # Analysis payload must be preserved
        self.assertIsNotNone(submission["analysis"])
        self.assertEqual(submission["analysis"]["agent_metadata"]["successful_count"], 0)
        self.assertEqual(submission["analysis"]["agent_metadata"]["failed_count"], 5)
        self.assertIn("agents", submission["analysis"])
        self.assertFalse(submission["analysis"]["agents"]["recruiter"]["success"])
        self.assertFalse(submission["analysis"]["agents"]["ats"]["success"])

        # Must not fabricate analysis keys
        self.assertNotIn("resume_overview", submission["analysis"])
        self.assertNotIn("strengths", submission["analysis"])

    def test_successful_partial_agent_behavior_preserved(self):
        """
        Requirement D: Existing successful partial-agent behavior remains unchanged
        when some agents succeed and others fail.
        """
        mock_client = LLMClient(provider="mock")
        # 3 succeed, 2 fail
        mocks = {
            "recruiter": json.dumps({
                "positioning_summary": "Solid full stack developer profile.",
                "strengths": [{"finding": "Full Stack Experience", "evidence": "Experienced full stack software engineer", "source_section": "experience"}],
                "concerns": [],
                "recommendations": [{"recommendation": "Add cloud certifications", "reason": "Enhances profile"}]
            }),
            "ats_keyword": json.dumps({
                "keyword_observations": [
                    {"keyword": "Python", "status": "explicitly present", "evidence": "Python", "source_section": "skills"},
                    {"keyword": "React", "status": "explicitly present", "evidence": "React", "source_section": "skills"}
                ]
            }),
            "structure": json.dumps({
                "sections_present": ["contact", "summary", "skills", "experience", "education"],
                "sections_missing": [],
                "structural_findings": [{"finding": "Standard layout", "evidence": "All standard sections present", "source_section": "overall_structure"}],
                "areas_for_improvement": []
            }),
            "skills": "broken response (HTTP 429 simulation)",
            "improvement": "broken response (HTTP 429 simulation)"
        }

        res = self.orchestrator.run_orchestrated_analysis(
            structured_resume=DUMMY_STRUCTURED_RESUME,
            target_role="Full Stack Developer",
            client=mock_client,
            mock_responses=mocks,
            parallel=False
        )

        self.assertTrue(res["success"])
        self.assertEqual(res["status"], "complete")
        analysis = res["analysis"]
        self.assertIsNotNone(analysis)
        self.assertEqual(analysis["agent_metadata"]["status"], "partial")
        self.assertEqual(analysis["agent_metadata"]["successful_count"], 3)
        self.assertEqual(analysis["agent_metadata"]["failed_count"], 2)
        self.assertIn("skills", analysis["agent_metadata"]["failed_agents"])
        self.assertIn("improvement", analysis["agent_metadata"]["failed_agents"])
        self.assertGreater(len(analysis["strengths"]), 0)


if __name__ == '__main__':
    unittest.main()
