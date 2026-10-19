import os
import json
import unittest

from services.llm_client import LLMClient
from services.orchestration import (
    ResultAggregator,
    AggregatedRegistry,
    ConsistencyChecker,
    ConsistencyReport,
    ConflictResolver,
    ResolutionResult,
    QualityValidator,
    ValidationResult
)
from services.analysis_orchestrator import AnalysisOrchestrator


MOCK_RECRUITER = {
    "agent": "recruiter",
    "positioning_summary": "Strong senior backend engineer with deep distributed systems experience.",
    "strengths": [
        {
            "finding": "Demonstrated high-throughput architectural leadership.",
            "evidence": "Engineered event-driven streaming pipeline handling 50k events/sec.",
            "source_section": "experience"
        }
    ],
    "concerns": [
        {
            "finding": "Limited visibility into cross-functional product leadership.",
            "evidence": "Descriptions focus solely on individual backend services.",
            "source_section": "experience"
        }
    ],
    "recommendations": [
        {
            "recommendation": "Elevate technical mentoring achievements.",
            "reason": "Reinforces staff-level qualification.",
            "source_section": "experience"
        }
    ]
}

MOCK_ATS = {
    "agent": "ats_keyword",
    "keyword_observations": [
        {
            "keyword": "Python",
            "status": "explicitly present",
            "evidence": "Python listed under Skills.",
            "source_section": "skills"
        },
        {
            "keyword": "Kubernetes",
            "status": "explicitly present",
            "evidence": "Deployed containerized microservices to Kubernetes clusters.",
            "source_section": "experience"
        },
        {
            "keyword": "Snowflake",
            "status": "not clearly mentioned",
            "evidence": "Not clearly mentioned in the submitted resume.",
            "source_section": "skills"
        }
    ],
    "match_observations": [
        {"observation": "Strong alignment with cloud-native backend roles.", "evidence": "Python, Docker, Kubernetes present."}
    ]
}

MOCK_SKILLS = {
    "agent": "skills",
    "skills_summary": "Extensive backend competencies in Python, Go, and distributed cloud architectures.",
    "categorized_skills": {
        "programming_languages": [
            {"skill": "Python", "evidence": "Python listed under Skills.", "source_section": "skills"},
            {"skill": "Go", "evidence": "Go mentioned in microservices bullet.", "source_section": "experience"}
        ],
        "frameworks": [
            {"skill": "FastAPI", "evidence": "FastAPI listed under Skills.", "source_section": "skills"}
        ],
        "cloud_platform": [
            {"skill": "Docker", "evidence": "Containerized apps with Docker.", "source_section": "experience"},
            {"skill": "Kubernetes", "evidence": "Deployed on Kubernetes.", "source_section": "experience"}
        ],
        "libraries": [],
        "databases": [],
        "developer_tools": [],
        "data_ai": [],
        "soft_skills": []
    }
}

MOCK_STRUCTURE = {
    "agent": "structure",
    "sections_present": ["contact", "summary", "skills", "experience", "education"],
    "sections_missing": ["certifications"],
    "structural_findings": [
        {
            "finding": "Clean reverse-chronological layout.",
            "evidence": "Roles ordered from 2024 to 2020.",
            "source_section": "experience"
        }
    ],
    "areas_for_improvement": [
        {
            "finding": "Dense narrative blocks in older positions.",
            "evidence": "Paragraph text used instead of scannable bullet points.",
            "source_section": "experience"
        }
    ]
}

MOCK_IMPROVEMENT = {
    "agent": "improvement",
    "recommendations": [
        {
            "recommendation": "Rewrite older roles with quantified business impact metrics.",
            "reason": "Enhances scannability and demonstrates ROI.",
            "target_section": "experience"
        }
    ],
    "high_leverage_bullet_guidance": [
        {
            "current_bullet_evidence": "Engineered event-driven streaming pipeline handling 50k events/sec.",
            "suggestion": "Engineered an event-driven streaming pipeline handling 50k events/sec using Python and Go.",
            "framework": "Google XYZ"
        }
    ]
}

MOCK_STRUCTURED_RESUME = {
    "success": True,
    "clean_text": "Alex Morgan\nSenior Python Engineer\nSkills: Python, Go, FastAPI, Docker, Kubernetes\nExperience at CloudScale.",
    "sections": {
        "contact": "alex.morgan@example.com",
        "summary": "Senior Software Engineer with 7+ years building distributed backends.",
        "skills": "Python, Go, FastAPI, Docker, Kubernetes",
        "experience": "Lead Engineer at CloudScale (2022-Present): Engineered event-driven streaming pipeline handling 50k events/sec.",
        "education": "B.S. in Computer Science"
    },
    "metadata": {
        "word_count": 50,
        "page_count": 1,
        "sections_detected": ["contact", "summary", "skills", "experience", "education"]
    }
}


class Phase5OrchestrationTest(unittest.TestCase):
    """
    Comprehensive verification of Phase 5 Staged Orchestration.
    """

    def setUp(self):
        self.aggregator = ResultAggregator()
        self.consistency_checker = ConsistencyChecker()
        self.conflict_resolver = ConflictResolver()
        self.quality_validator = QualityValidator()
        self.orchestrator = AnalysisOrchestrator()

        self.valid_agent_results = {
            "recruiter": {"agent": "recruiter", "success": True, "status": "complete", "data": MOCK_RECRUITER, "error": None, "model": "mock-model"},
            "ats_keyword": {"agent": "ats_keyword", "success": True, "status": "complete", "data": MOCK_ATS, "error": None, "model": "mock-model"},
            "skills": {"agent": "skills", "success": True, "status": "complete", "data": MOCK_SKILLS, "error": None, "model": "mock-model"},
            "structure": {"agent": "structure", "success": True, "status": "complete", "data": MOCK_STRUCTURE, "error": None, "model": "mock-model"},
            "improvement": {"agent": "improvement", "success": True, "status": "complete", "data": MOCK_IMPROVEMENT, "error": None, "model": "mock-model"}
        }

    # -------------------------------------------------------------------------
    # 1. Stage 2 Result Aggregation
    # -------------------------------------------------------------------------
    def test_stage2_result_aggregation(self):
        registry = self.aggregator.aggregate(
            agent_results=self.valid_agent_results,
            structured_resume=MOCK_STRUCTURED_RESUME,
            target_role="Senior Python Engineer"
        )
        self.assertEqual(len(registry.successful_agents), 5)
        self.assertEqual(len(registry.failed_agents), 0)
        self.assertEqual(registry.target_role, "Senior Python Engineer")
        self.assertIn("contact", registry.resume_sections)
        self.assertIn("experience", registry.resume_sections)

    # -------------------------------------------------------------------------
    # 2. Skill Indexing
    # -------------------------------------------------------------------------
    def test_stage2_skill_indexing(self):
        registry = self.aggregator.aggregate(
            agent_results=self.valid_agent_results,
            structured_resume=MOCK_STRUCTURED_RESUME,
            target_role="Senior Python Engineer"
        )
        self.assertIn("python", registry.skill_index)
        self.assertIn("kubernetes", registry.skill_index)
        self.assertEqual(registry.skill_index["python"]["status"], "explicitly present")
        self.assertEqual(registry.skill_index["python"]["source_section"], "skills")

    # -------------------------------------------------------------------------
    # 3. Evidence Preservation
    # -------------------------------------------------------------------------
    def test_stage2_evidence_preservation(self):
        registry = self.aggregator.aggregate(
            agent_results=self.valid_agent_results,
            structured_resume=MOCK_STRUCTURED_RESUME,
            target_role="Senior Python Engineer"
        )
        # Check finding pool
        strengths = [f for f in registry.finding_pool if f["type"] == "strength"]
        self.assertTrue(len(strengths) > 0)
        self.assertEqual(strengths[0]["evidence"], "Engineered event-driven streaming pipeline handling 50k events/sec.")
        self.assertEqual(strengths[0]["source_agent"], "recruiter")

        # Check keyword index evidence
        self.assertEqual(registry.keyword_index["kubernetes"]["evidence"], "Deployed containerized microservices to Kubernetes clusters.")

    # -------------------------------------------------------------------------
    # 4. Clear Skill Contradiction Detection
    # -------------------------------------------------------------------------
    def test_stage3_clear_skill_contradiction_detection(self):
        # Inject contradictory recommendation: ATS says Python is present, but Improvement says to Add Python
        results_with_conflict = json.loads(json.dumps(self.valid_agent_results))
        results_with_conflict["improvement"]["data"]["recommendations"].append({
            "recommendation": "Add Python to your resume to increase keyword coverage.",
            "reason": "Python is a core language for backend engineers.",
            "target_section": "skills"
        })

        registry = self.aggregator.aggregate(results_with_conflict, MOCK_STRUCTURED_RESUME, "Senior Python Engineer")
        report = self.consistency_checker.check_consistency(registry)

        self.assertTrue(report.checked)
        self.assertEqual(len(report.contradictions), 1)
        conflict = report.contradictions[0]
        self.assertEqual(conflict["type"], "skill_presence_conflict")
        self.assertEqual(conflict["entity"].lower(), "python")
        self.assertIn("skills", conflict["source_agents"])
        self.assertIn("improvement", conflict["source_agents"])

    # -------------------------------------------------------------------------
    # 5. Clear Section Contradiction Detection
    # -------------------------------------------------------------------------
    def test_stage3_clear_section_contradiction_detection(self):
        # Ground truth resume has "certifications" section, but Structure Agent marked it missing
        resume_with_certs = json.loads(json.dumps(MOCK_STRUCTURED_RESUME))
        resume_with_certs["sections"]["certifications"] = "AWS Certified Solutions Architect (2023)"

        registry = self.aggregator.aggregate(self.valid_agent_results, resume_with_certs, "Senior Python Engineer")
        report = self.consistency_checker.check_consistency(registry)

        section_conflicts = [c for c in report.contradictions if c["type"] == "section_presence_conflict"]
        self.assertEqual(len(section_conflicts), 1)
        self.assertEqual(section_conflicts[0]["entity"], "certifications")

    # -------------------------------------------------------------------------
    # 6. Duplicate Recommendation Detection
    # -------------------------------------------------------------------------
    def test_stage3_duplicate_recommendation_detection(self):
        # Add duplicate recommendations across Recruiter and Improvement agents
        results_with_dups = json.loads(json.dumps(self.valid_agent_results))
        results_with_dups["recruiter"]["data"]["recommendations"].append({
            "recommendation": "Rewrite older roles with quantified business impact metrics.",
            "reason": "Highlights revenue and latency improvements.",
            "source_section": "experience"
        })

        registry = self.aggregator.aggregate(results_with_dups, MOCK_STRUCTURED_RESUME, "Senior Python Engineer")
        report = self.consistency_checker.check_consistency(registry)

        self.assertEqual(len(report.duplicates), 1)
        self.assertEqual(report.duplicates[0]["type"], "duplicate_recommendation")
        self.assertGreaterEqual(report.duplicates[0]["similarity_score"], 0.85)

    # -------------------------------------------------------------------------
    # 7. Safe Handling of Unrelated Recommendations
    # -------------------------------------------------------------------------
    def test_stage3_safe_handling_of_unrelated_recommendations(self):
        registry = self.aggregator.aggregate(self.valid_agent_results, MOCK_STRUCTURED_RESUME, "Senior Python Engineer")
        report = self.consistency_checker.check_consistency(registry)

        # In standard valid mock payloads, there are no duplicates and no contradictions
        self.assertEqual(len(report.contradictions), 0)
        self.assertEqual(len(report.duplicates), 0)

    # -------------------------------------------------------------------------
    # 8. Deterministic Conflict Resolution (Transformation)
    # -------------------------------------------------------------------------
    def test_stage4_deterministic_conflict_resolution(self):
        results_with_conflict = json.loads(json.dumps(self.valid_agent_results))
        results_with_conflict["improvement"]["data"]["recommendations"].append({
            "recommendation": "Add Python to your resume to increase keyword coverage.",
            "reason": "Python is a core language for backend engineers.",
            "target_section": "skills"
        })

        registry = self.aggregator.aggregate(results_with_conflict, MOCK_STRUCTURED_RESUME, "Senior Python Engineer")
        report = self.consistency_checker.check_consistency(registry)
        resolution = self.conflict_resolver.resolve_conflicts(registry, report)

        self.assertTrue(len(resolution.resolutions_log) > 0)
        transformed = [r for r in resolution.resolutions_log if r["action"] == "transformed"]
        self.assertEqual(len(transformed), 1)
        self.assertEqual(transformed[0]["entity"], "Python")

        # Verify that the recommendation was transformed constructively instead of being blindly deleted
        recs = resolution.resolved_recommendations
        python_rec = next((r for r in recs if "Python" in r["recommendation"]), None)
        self.assertIsNotNone(python_rec)
        self.assertIn("Strengthen the presentation of your existing Python experience", python_rec["recommendation"])
        self.assertIn("concrete project impact", python_rec["recommendation"])
        self.assertTrue(python_rec.get("arbitrated"))

    # -------------------------------------------------------------------------
    # 9. Unsafe / Ambiguous Conflict Preservation
    # -------------------------------------------------------------------------
    def test_stage4_ambiguous_conflict_preservation(self):
        registry = self.aggregator.aggregate(self.valid_agent_results, MOCK_STRUCTURED_RESUME, "Senior Python Engineer")
        mock_report = ConsistencyReport(
            contradictions=[{
                "type": "unrecognized_conflict_type",
                "entity": "custom_domain",
                "details": "Indeterminate conflicting claim without authoritative source."
            }],
            checked=True
        )
        resolution = self.conflict_resolver.resolve_conflicts(registry, mock_report)

        # Must record a warning and preserve without crashing
        self.assertTrue(any("Preserving ambiguous contradiction" in w for w in resolution.warnings))
        self.assertEqual(resolution.resolutions_log[0]["action"], "preserved_with_warning")

    # -------------------------------------------------------------------------
    # 10. Quality Validation Invariants
    # -------------------------------------------------------------------------
    def test_stage5_quality_validation(self):
        # A valid complete analysis
        mock_analysis = {
            "resume_overview": {"summary": "Overview", "sections_present": ["skills"], "sections_missing": []},
            "strengths": [{"finding": "F1", "evidence": "E1", "source_section": "skills"}],
            "areas_for_improvement": [{"finding": "F2", "evidence": "E2", "source_section": "skills"}],
            "keyword_observations": [{"keyword": "Python", "status": "explicitly present", "evidence": "E", "source_section": "skills"}],
            "recommendations": [{"recommendation": "R1", "reason": "Reason", "source_section": "skills"}],
            "categorized_skills": {"programming_languages": []},
            "agents": {},
            "agent_metadata": {"total_agents": 5, "successful_count": 5, "failed_count": 0, "failed_agents": [], "status": "complete"},
            "orchestration_metadata": {
                "stages_completed": ["stage_1", "stage_2", "stage_3", "stage_4", "stage_5", "stage_6"],
                "successful_agents": ["recruiter", "ats_keyword", "skills", "structure", "improvement"],
                "failed_agents": [],
                "contradictions_detected": 0,
                "contradictions_resolved": 0,
                "duplicates_removed": 0,
                "warnings": [],
                "quality_status": "passed"
            }
        }
        val = self.quality_validator.validate_unified_analysis(mock_analysis, "complete")
        self.assertTrue(val.is_valid)
        self.assertEqual(val.quality_status, "passed")

        # Missing required key should fail quality validation
        broken_analysis = {k: v for k, v in mock_analysis.items() if k != "strengths"}
        val_broken = self.quality_validator.validate_unified_analysis(broken_analysis, "complete")
        self.assertFalse(val_broken.is_valid)
        self.assertEqual(val_broken.quality_status, "failed")

    # -------------------------------------------------------------------------
    # 11. Partial Agent Failure in Orchestrator
    # -------------------------------------------------------------------------
    def test_orchestrator_partial_agent_failure(self):
        mock_client = LLMClient(provider="mock")
        mocks = {
            "recruiter": json.dumps(MOCK_RECRUITER),
            "ats_keyword": json.dumps(MOCK_ATS),
            "skills": "Invalid JSON response that fails schema",
            "structure": json.dumps(MOCK_STRUCTURE),
            "improvement": json.dumps(MOCK_IMPROVEMENT)
        }

        result = self.orchestrator.run_orchestrated_analysis(
            structured_resume=MOCK_STRUCTURED_RESUME,
            target_role="Senior Python Engineer",
            client=mock_client,
            mock_responses=mocks,
            parallel=False
        )

        self.assertTrue(result["success"])
        analysis = result["analysis"]
        self.assertIn("skills", analysis["agent_metadata"]["failed_agents"])
        self.assertEqual(analysis["agent_metadata"]["status"], "partial")

        # Orchestration metadata reflects partial execution
        orch_meta = analysis["orchestration_metadata"]
        self.assertIn("skills", orch_meta["failed_agents"])
        self.assertEqual(orch_meta["quality_status"], "passed_with_warnings")

    # -------------------------------------------------------------------------
    # 12. Total Agent Failure in Orchestrator
    # -------------------------------------------------------------------------
    def test_orchestrator_total_agent_failure(self):
        mock_client = LLMClient(provider="mock")
        mocks = {k: "broken raw text" for k in ["recruiter", "ats_keyword", "skills", "structure", "improvement"]}

        result = self.orchestrator.run_orchestrated_analysis(
            structured_resume=MOCK_STRUCTURED_RESUME,
            target_role="Senior Python Engineer",
            client=mock_client,
            mock_responses=mocks,
            parallel=False
        )

        self.assertFalse(result["success"])
        self.assertEqual(result["status"], "failed")
        self.assertIsNone(result["analysis"])

    # -------------------------------------------------------------------------
    # 13. Successful Five-Agent Pipeline
    # -------------------------------------------------------------------------
    def test_orchestrator_full_successful_pipeline(self):
        mock_client = LLMClient(provider="mock")
        mocks = {
            "recruiter": json.dumps(MOCK_RECRUITER),
            "ats_keyword": json.dumps(MOCK_ATS),
            "skills": json.dumps(MOCK_SKILLS),
            "structure": json.dumps(MOCK_STRUCTURE),
            "improvement": json.dumps(MOCK_IMPROVEMENT)
        }

        result = self.orchestrator.run_orchestrated_analysis(
            structured_resume=MOCK_STRUCTURED_RESUME,
            target_role="Senior Python Engineer",
            client=mock_client,
            mock_responses=mocks,
            parallel=False
        )

        self.assertTrue(result["success"])
        self.assertEqual(result["status"], "complete")
        analysis = result["analysis"]

        # All 5 agents completed
        self.assertEqual(analysis["agent_metadata"]["successful_count"], 5)
        self.assertEqual(analysis["agent_metadata"]["status"], "complete")

    # -------------------------------------------------------------------------
    # 14. Existing Frontend-Compatible Output Schema
    # -------------------------------------------------------------------------
    def test_orchestrator_frontend_compatible_schema(self):
        mock_client = LLMClient(provider="mock")
        mocks = {
            "recruiter": json.dumps(MOCK_RECRUITER),
            "ats_keyword": json.dumps(MOCK_ATS),
            "skills": json.dumps(MOCK_SKILLS),
            "structure": json.dumps(MOCK_STRUCTURE),
            "improvement": json.dumps(MOCK_IMPROVEMENT)
        }

        result = self.orchestrator.run_orchestrated_analysis(
            structured_resume=MOCK_STRUCTURED_RESUME,
            target_role="Senior Python Engineer",
            client=mock_client,
            mock_responses=mocks,
            parallel=False
        )

        analysis = result["analysis"]
        # Required top-level keys expected by report.html
        self.assertIn("resume_overview", analysis)
        self.assertIn("strengths", analysis)
        self.assertIn("areas_for_improvement", analysis)
        self.assertIn("keyword_observations", analysis)
        self.assertIn("recommendations", analysis)
        self.assertIn("categorized_skills", analysis)
        self.assertIn("structural_findings", analysis)
        self.assertIn("high_leverage_bullet_guidance", analysis)
        self.assertIn("match_observations", analysis)
        self.assertIn("agents", analysis)
        self.assertIn("agent_metadata", analysis)

    # -------------------------------------------------------------------------
    # 15. Orchestration Metadata Integrity
    # -------------------------------------------------------------------------
    def test_orchestrator_metadata_integrity(self):
        mock_client = LLMClient(provider="mock")
        mocks = {
            "recruiter": json.dumps(MOCK_RECRUITER),
            "ats_keyword": json.dumps(MOCK_ATS),
            "skills": json.dumps(MOCK_SKILLS),
            "structure": json.dumps(MOCK_STRUCTURE),
            "improvement": json.dumps(MOCK_IMPROVEMENT)
        }

        result = self.orchestrator.run_orchestrated_analysis(
            structured_resume=MOCK_STRUCTURED_RESUME,
            target_role="Senior Python Engineer",
            client=mock_client,
            mock_responses=mocks,
            parallel=False
        )

        orch_meta = result["analysis"]["orchestration_metadata"]
        self.assertEqual(len(orch_meta["stages_completed"]), 6)
        self.assertIn("stage_1_independent_analysis", orch_meta["stages_completed"])
        self.assertIn("stage_2_result_aggregation", orch_meta["stages_completed"])
        self.assertIn("stage_3_consistency_check", orch_meta["stages_completed"])
        self.assertIn("stage_4_conflict_resolution", orch_meta["stages_completed"])
        self.assertIn("stage_5_final_synthesis", orch_meta["stages_completed"])
        self.assertIn("stage_6_quality_validation", orch_meta["stages_completed"])
        self.assertEqual(orch_meta["quality_status"], "passed")
        self.assertEqual(orch_meta["contradictions_detected"], 0)
        self.assertEqual(orch_meta["duplicates_removed"], 0)


if __name__ == '__main__':
    unittest.main()
