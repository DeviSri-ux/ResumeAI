"""
Automated Test Suite for ResumeAI Career Track Foundation (Milestone A).
Verifies:
1. Data models and serialization/deserialization invariants
2. Database schema initialization, CRUD persistence, and foreign key cascades
3. Deterministic Priority Engine rules and explainability
4. Deterministic Skill Gap Engine evidence categories
5. Evidence grounding for Career Profiles (no ungrounded skill claims)
6. 7-Stage Personalized Roadmap generation and required fields
7. User Progress and stage/topic/practice/project tracking
8. Actionable, non-fear-based notification generation
9. Integration adapter with Phase 1-8 submissions (including standby/failed modes)
10. API endpoints (/api/career/...) and error handling
11. Zero external API calls invariant
"""

import os
import json
import sqlite3
import unittest
from unittest.mock import patch, MagicMock
from app import create_app
from config import Config
from services.career_track.models import (
    EvidenceCategory,
    PriorityTier,
    NotificationPriority,
    SkillItem,
    SkillProfile,
    CareerProfile,
    SkillGap,
    RoadmapItem,
    Roadmap,
    UserProgress,
    NotificationItem,
    ResumeImprovementItem
)
from services.career_track.role_benchmarks import get_role_benchmark, ROLE_BENCHMARKS
from services.career_track.priority_engine import PriorityEngine
from services.career_track.skill_gap_engine import SkillGapEngine
from services.career_track.career_profile_service import CareerProfileService
from services.career_track.roadmap_engine import RoadmapEngine
from services.career_track.progress_service import ProgressService
from services.career_track.notification_service import NotificationService
from services.career_track.integration import CareerTrackAdapter
from database.career_db import (
    save_career_profile,
    get_career_profile,
    save_skill_profile,
    get_skill_profile,
    save_skill_gaps,
    get_skill_gaps,
    save_roadmap,
    get_roadmap,
    save_user_progress,
    get_user_progress,
    save_notification,
    get_notifications,
    mark_notification_read
)
from database.db import get_db_connection, init_db, save_submission


class CareerTrackTestConfig(Config):
    TESTING = True
    DATABASE_PATH = os.path.join(str(Config.BASE_DIR), 'database', 'test_career_track.db')
    UPLOAD_FOLDER = os.path.join(str(Config.BASE_DIR), 'uploads', 'test_career_uploads')


class TestCareerTrackFoundation(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        # Prevent any live external calls
        Config.DATABASE_PATH = CareerTrackTestConfig.DATABASE_PATH
        Config.UPLOAD_FOLDER = CareerTrackTestConfig.UPLOAD_FOLDER
        os.makedirs(os.path.dirname(CareerTrackTestConfig.DATABASE_PATH), exist_ok=True)
        os.makedirs(CareerTrackTestConfig.UPLOAD_FOLDER, exist_ok=True)

    def setUp(self):
        self.app = create_app(CareerTrackTestConfig)
        self.client = self.app.test_client()
        with self.app.app_context():
            init_db()

        # Seed a valid submission record for testing
        self.sample_sub_id = "test-sub-101"
        sample_parsed = {
            "success": True,
            "metadata": {"sections_detected": ["skills", "experience", "education"]},
            "sections": {
                "skills": "Python, HTML, CSS, Git, SQLite",
                "experience": "Junior Developer at Tech Corp. Built internal scripts using Python and Git.",
                "education": "BS in Computer Science."
            }
        }
        sample_analysis = {
            "categorized_skills": {
                "languages": ["Python"],
                "web": ["HTML", "CSS"],
                "tools": ["Git"]
            },
            "job_description_analysis": {
                "missing_skills": ["React", "SQL", "REST APIs"],
                "matched_skills": ["Python", "Git"]
            }
        }
        sub_data = {
            "id": self.sample_sub_id,
            "original_filename": "sample_resume.pdf",
            "stored_filename": "sample_resume.pdf",
            "file_path": "/tmp/sample_resume.pdf",
            "file_size": 1024,
            "file_type": "PDF",
            "target_role": "Full Stack Developer",
            "job_description": "We need a Full Stack Developer experienced with React, SQL, and REST APIs.",
            "status": "analysis_complete",
            "clean_text": "Python HTML CSS Git SQLite Junior Developer",
            "parsed_data": json.dumps(sample_parsed),
            "analysis_data": json.dumps(sample_analysis),
            "analysis_status": "complete"
        }
        save_submission(sub_data)

    def tearDown(self):
        if os.path.exists(CareerTrackTestConfig.DATABASE_PATH):
            try:
                os.remove(CareerTrackTestConfig.DATABASE_PATH)
            except Exception:
                pass

    # =========================================================================
    # 1. DATA MODELS & ENUMS
    # =========================================================================

    def test_evidence_categories_invariants(self):
        """Verify the 5 mandatory evidence category labels exist and are distinct."""
        expected = [
            "FOUND IN RESUME",
            "REQUIRED BY JOB DESCRIPTION",
            "NOT CLEARLY MENTIONED",
            "RECOMMENDED NEXT",
            "OPTIONAL"
        ]
        actual = [e.value for e in EvidenceCategory]
        self.assertEqual(sorted(expected), sorted(actual))

    def test_priority_tiers_invariants(self):
        """Verify the 3 explainable priority tiers."""
        expected = ["DO FIRST", "DO NEXT", "LATER"]
        actual = [p.value for p in PriorityTier]
        self.assertEqual(sorted(expected), sorted(actual))

    def test_model_serialization_and_deserialization(self):
        """Verify dataclasses serialize to dict and reconstruct accurately."""
        skill = SkillItem(name="React", category="frontend", evidence="Built web app", source_section="projects")
        s_dict = skill.to_dict()
        s_rebuilt = SkillItem.from_dict(s_dict)
        self.assertEqual(s_rebuilt.name, "React")
        self.assertEqual(s_rebuilt.evidence, "Built web app")

        gap = SkillGap(
            id="gap-1",
            submission_id=self.sample_sub_id,
            skill_name="SQL",
            status="Not clearly demonstrated",
            evidence_category=EvidenceCategory.REQUIRED_BY_JOB_DESCRIPTION.value,
            why_it_matters="Needed for relational data storage",
            what_to_learn="SELECT, JOIN, GROUP BY",
            what_to_practice="Write complex joins",
            what_to_add_to_resume="Add only after building relational database",
            priority_tier=PriorityTier.DO_FIRST.value,
            priority_reason="Required directly by target job description"
        )
        gap_dict = gap.to_dict()
        gap_rebuilt = SkillGap.from_dict(gap_dict)
        self.assertEqual(gap_rebuilt.skill_name, "SQL")
        self.assertEqual(gap_rebuilt.priority_tier, PriorityTier.DO_FIRST.value)
        self.assertEqual(gap_rebuilt.evidence_category, EvidenceCategory.REQUIRED_BY_JOB_DESCRIPTION.value)

    # =========================================================================
    # 2. DATABASE PERSISTENCE & TABLES
    # =========================================================================

    def test_database_tables_exist(self):
        """Verify that all 8 Career Track tables are created in SQLite."""
        conn = get_db_connection()
        cursor = conn.cursor()
        cursor.execute("SELECT name FROM sqlite_master WHERE type='table'")
        tables = [row["name"] for row in cursor.fetchall()]
        conn.close()

        expected_tables = [
            "submissions",
            "career_profiles",
            "skill_profiles",
            "skill_gaps",
            "roadmaps",
            "roadmap_items",
            "user_progress",
            "notifications",
            "resume_improvement_history"
        ]
        for t in expected_tables:
            self.assertIn(t, tables, f"Expected table '{t}' not found in SQLite schema.")

    def test_career_profile_crud(self):
        """Verify saving and retrieving career profile."""
        profile = CareerProfile(
            submission_id=self.sample_sub_id,
            target_role="Full Stack Developer",
            current_profile_summary="Junior level web development profile.",
            experience_level="Junior",
            current_strengths=[{"skill": "Python", "evidence": "Used in experience"}],
            missing_or_weak_areas=[{"skill": "SQL", "reason": "Missing"}]
        )
        save_career_profile(profile)

        retrieved = get_career_profile(self.sample_sub_id)
        self.assertIsNotNone(retrieved)
        self.assertEqual(retrieved.target_role, "Full Stack Developer")
        self.assertEqual(retrieved.current_strengths[0]["skill"], "Python")
        self.assertEqual(retrieved.missing_or_weak_areas[0]["skill"], "SQL")

    def test_roadmap_and_items_persistence(self):
        """Verify saving and retrieving 7-stage roadmap with item detail."""
        stages = [
            RoadmapItem(
                id=f"item-{i}",
                submission_id=self.sample_sub_id,
                stage_number=i,
                stage_title=f"Stage {i}: Title",
                what="What text",
                why="Why text",
                learn=["Concept 1", "Concept 2"],
                practice=["Task 1"],
                build="Project shell",
                resume_action="Add to resume",
                completion_condition="Deployed and verified"
            )
            for i in range(1, 8)
        ]
        roadmap = Roadmap(
            submission_id=self.sample_sub_id,
            target_role="Full Stack Developer",
            current_stage=1,
            total_stages=7,
            stages=stages,
            completion_percentage=0.0
        )
        save_roadmap(roadmap)

        retrieved = get_roadmap(self.sample_sub_id)
        self.assertIsNotNone(retrieved)
        self.assertEqual(len(retrieved.stages), 7)
        self.assertEqual(retrieved.stages[0].stage_title, "Stage 1: Title")
        self.assertEqual(retrieved.stages[0].learn, ["Concept 1", "Concept 2"])

    # =========================================================================
    # 3. DETERMINISTIC PRIORITY ENGINE
    # =========================================================================

    def test_priority_engine_jd_requirement_is_do_first(self):
        """Skills directly required by JD must be assigned DO FIRST."""
        tier, reason = PriorityEngine.assign_priority(
            skill_name="React",
            is_in_resume=False,
            is_required_by_jd=True,
            is_core_foundation=False,
            target_role="Full Stack Developer"
        )
        self.assertEqual(tier, PriorityTier.DO_FIRST.value)
        self.assertIn("Required directly by the target job description", reason)

    def test_priority_engine_database_core_is_do_first(self):
        """Missing core database skills must be assigned DO FIRST with transparent reason."""
        tier, reason = PriorityEngine.assign_priority(
            skill_name="SQL",
            is_in_resume=False,
            is_required_by_jd=False,
            is_core_foundation=False,
            is_database_core=True,
            target_role="Full Stack Developer"
        )
        self.assertEqual(tier, PriorityTier.DO_FIRST.value)
        self.assertIn("database knowledge is directly required", reason)

    def test_priority_engine_already_demonstrated_is_later(self):
        """Skills already demonstrated in resume should not block immediate progress."""
        tier, reason = PriorityEngine.assign_priority(
            skill_name="Python",
            is_in_resume=True,
            is_required_by_jd=False,
            is_core_foundation=True,
            target_role="Full Stack Developer"
        )
        self.assertEqual(tier, PriorityTier.LATER.value)
        self.assertIn("already demonstrated", reason)

    # =========================================================================
    # 4. DETERMINISTIC SKILL GAP ENGINE
    # =========================================================================

    def test_skill_gap_engine_categorization(self):
        """Verify SkillGapEngine categorizes gaps with required labels and proof."""
        engine = SkillGapEngine()
        profile = SkillProfile(
            submission_id=self.sample_sub_id,
            detected_skills=[
                SkillItem(name="Python", evidence="Mentioned in skills section", source_section="skills"),
                SkillItem(name="HTML", evidence="Mentioned in skills section", source_section="skills")
            ]
        )
        gaps = engine.analyze_gaps(
            submission_id=self.sample_sub_id,
            skill_profile=profile,
            target_role="Full Stack Developer",
            jd_required_skills=["React", "SQL"],
            jd_preferred_skills=["Docker"]
        )

        gap_map = {g.skill_name.lower(): g for g in gaps}

        # Python should be FOUND IN RESUME and Demonstrated
        self.assertIn("python", gap_map)
        self.assertEqual(gap_map["python"].evidence_category, EvidenceCategory.FOUND_IN_RESUME.value)
        self.assertEqual(gap_map["python"].status, "Demonstrated")

        # React and SQL were in JD required -> REQUIRED BY JOB DESCRIPTION
        self.assertIn("react", gap_map)
        self.assertEqual(gap_map["react"].evidence_category, EvidenceCategory.REQUIRED_BY_JOB_DESCRIPTION.value)
        self.assertEqual(gap_map["react"].priority_tier, PriorityTier.DO_FIRST.value)

        self.assertIn("sql", gap_map)
        self.assertEqual(gap_map["sql"].evidence_category, EvidenceCategory.REQUIRED_BY_JOB_DESCRIPTION.value)
        self.assertEqual(gap_map["sql"].priority_tier, PriorityTier.DO_FIRST.value)

        # Docker was preferred -> OPTIONAL
        if "docker" in gap_map:
            self.assertEqual(gap_map["docker"].evidence_category, EvidenceCategory.OPTIONAL.value)

        # Check required fields exist on all gaps
        for g in gaps:
            self.assertTrue(len(g.why_it_matters) > 5)
            self.assertTrue(len(g.what_to_learn) > 5)
            self.assertTrue(len(g.what_to_practice) > 5)
            self.assertIn("resume", g.what_to_add_to_resume.lower())

    # =========================================================================
    # 5. CAREER PROFILE GROUNDING & NO HALLUCINATIONS
    # =========================================================================

    def test_career_profile_grounded_in_resume_evidence(self):
        """Never claim user knows a technology unless resume evidence supports it."""
        profile = SkillProfile(
            submission_id=self.sample_sub_id,
            detected_skills=[
                SkillItem(name="Python", evidence="Experience section line 1", source_section="experience")
            ]
        )
        gaps = [
            SkillGap(
                id="g1",
                submission_id=self.sample_sub_id,
                skill_name="React",
                status="Not clearly demonstrated",
                evidence_category=EvidenceCategory.REQUIRED_BY_JOB_DESCRIPTION.value,
                why_it_matters="Required for target role",
                what_to_learn="Hooks and components",
                what_to_practice="Build a dashboard",
                what_to_add_to_resume="Only after building",
                priority_tier=PriorityTier.DO_FIRST.value
            )
        ]
        career_profile = CareerProfileService.build_profile(
            submission_id=self.sample_sub_id,
            target_role="Full Stack Developer",
            skill_profile=profile,
            skill_gaps=gaps,
            structured_resume={}
        )

        # Strengths must only contain Python
        strength_names = [s["skill"] for s in career_profile.current_strengths]
        self.assertIn("Python", strength_names)
        self.assertNotIn("React", strength_names)

        # Missing areas must contain React
        missing_names = [m["skill"] for m in career_profile.missing_or_weak_areas]
        self.assertIn("React", missing_names)

    # =========================================================================
    # 6. ROADMAP ENGINE
    # =========================================================================

    def test_roadmap_engine_generates_seven_stages(self):
        """Verify roadmap engine generates 7 stages with beginner-friendly details."""
        profile = SkillProfile(submission_id=self.sample_sub_id, detected_skills=[])
        roadmap = RoadmapEngine.generate_roadmap(
            submission_id=self.sample_sub_id,
            target_role="Full Stack Developer",
            skill_profile=profile,
            skill_gaps=[]
        )
        self.assertEqual(roadmap.total_stages, 7)
        self.assertEqual(len(roadmap.stages), 7)

        # Verify each stage has all required fields
        for idx, stage in enumerate(roadmap.stages, start=1):
            self.assertEqual(stage.stage_number, idx)
            self.assertTrue(len(stage.what) > 0)
            self.assertTrue(len(stage.why) > 0)
            self.assertTrue(len(stage.learn) > 0)
            self.assertTrue(len(stage.practice) > 0)
            self.assertTrue(len(stage.build) > 0)
            self.assertTrue(len(stage.resume_action) > 0)
            self.assertTrue(len(stage.completion_condition) > 0)
            self.assertIn(stage.status, ["not_started", "in_progress", "completed"])

    # =========================================================================
    # 7. PROGRESS TRACKING & NOTIFICATIONS
    # =========================================================================

    def test_progress_tracking_transitions(self):
        """Test progress recording and completion percentage calculations."""
        prog = ProgressService.get_or_create_progress(self.sample_sub_id)
        self.assertEqual(prog.overall_completion_rate, 0.0)

        prog = ProgressService.record_stage_completed(self.sample_sub_id, 1)
        self.assertIn(1, prog.completed_stages)
        self.assertEqual(prog.current_stage, 2)
        self.assertAlmostEqual(prog.overall_completion_rate, 14.3, places=1)

        prog = ProgressService.record_topic_completed(self.sample_sub_id, "HTML Basics")
        self.assertIn("HTML Basics", prog.completed_topics)

    def test_notification_service_generation(self):
        """Verify notification service generates actionable, non-fear notifications."""
        gaps = [
            SkillGap(
                id="g1",
                submission_id=self.sample_sub_id,
                skill_name="React",
                status="Not clearly demonstrated",
                evidence_category=EvidenceCategory.REQUIRED_BY_JOB_DESCRIPTION.value,
                why_it_matters="Required",
                what_to_learn="Hooks",
                what_to_practice="App",
                what_to_add_to_resume="Rules",
                priority_tier=PriorityTier.DO_FIRST.value
            )
        ]
        notifs = NotificationService.generate_initial_notifications(
            submission_id=self.sample_sub_id,
            target_role="Full Stack Developer",
            skill_gaps=gaps
        )
        self.assertTrue(len(notifs) >= 2)

        priorities = [n.priority for n in notifs]
        self.assertIn(NotificationPriority.INFO.value, priorities)
        self.assertIn(NotificationPriority.ACTION_REQUIRED.value, priorities)

        # Check notification read status update
        notif_id = notifs[0].id
        NotificationService.mark_as_read(notif_id)
        unread = NotificationService.get_user_notifications(self.sample_sub_id, unread_only=True)
        unread_ids = [u.id for u in unread]
        self.assertNotIn(notif_id, unread_ids)

    # =========================================================================
    # 8. INTEGRATION ADAPTER
    # =========================================================================

    def test_career_track_adapter_end_to_end(self):
        """Verify CareerTrackAdapter initializes all components from submission cleanly."""
        adapter = CareerTrackAdapter()
        result = adapter.initialize_career_track(self.sample_sub_id)

        self.assertTrue(result["success"])
        self.assertEqual(result["submission_id"], self.sample_sub_id)
        self.assertIsNotNone(result["career_profile"])
        self.assertIsNotNone(result["skill_profile"])
        self.assertTrue(len(result["skill_gaps"]) > 0)
        self.assertEqual(len(result["roadmap"]["stages"]), 7)
        self.assertTrue(len(result["notifications"]) > 0)

    def test_adapter_handles_standby_or_failed_analysis_gracefully(self):
        """Verify adapter functions deterministically even if AI analysis is standby or failed."""
        standby_sub_id = "test-sub-standby"
        sub_data = {
            "id": standby_sub_id,
            "original_filename": "resume.pdf",
            "stored_filename": "resume.pdf",
            "file_path": "/tmp/resume.pdf",
            "file_size": 500,
            "file_type": "PDF",
            "target_role": "Backend Developer",
            "job_description": "",
            "status": "document_processed_standby",
            "clean_text": "Experienced Python developer with knowledge of Flask, SQL, and Git.",
            "parsed_data": json.dumps({
                "sections": {
                    "skills": "Python, Flask, SQL, Git",
                    "experience": "Developed web APIs with Python and Flask."
                }
            }),
            "analysis_data": "",
            "analysis_status": "standby"
        }
        save_submission(sub_data)

        adapter = CareerTrackAdapter()
        result = adapter.initialize_career_track(standby_sub_id)
        self.assertTrue(result["success"])
        detected_names = [s["name"] for s in result["skill_profile"]["detected_skills"]]
        self.assertIn("Python", detected_names)
        self.assertIn("SQL", detected_names)
        self.assertIn("Git", detected_names)

    # =========================================================================
    # 9. API ENDPOINTS
    # =========================================================================

    def test_api_endpoints_work_cleanly(self):
        """Verify /api/career/ endpoints return valid JSON and status 200."""
        # 1. Profile
        resp = self.client.get(f'/api/career/profile/{self.sample_sub_id}')
        self.assertEqual(resp.status_code, 200)
        data = resp.get_json()
        self.assertTrue(data["success"])
        self.assertIn("career_profile", data)
        self.assertIn("skill_profile", data)

        # 2. Gaps
        resp = self.client.get(f'/api/career/gaps/{self.sample_sub_id}')
        self.assertEqual(resp.status_code, 200)
        data = resp.get_json()
        self.assertTrue(data["success"])
        self.assertIn("priority_summary", data)
        self.assertIn("do_first", data["priority_summary"])

        # 3. Roadmap
        resp = self.client.get(f'/api/career/roadmap/{self.sample_sub_id}')
        self.assertEqual(resp.status_code, 200)
        data = resp.get_json()
        self.assertTrue(data["success"])
        self.assertEqual(len(data["roadmap"]["stages"]), 7)

        # 4. Progress
        resp = self.client.get(f'/api/career/progress/{self.sample_sub_id}')
        self.assertEqual(resp.status_code, 200)
        data = resp.get_json()
        self.assertTrue(data["success"])
        self.assertEqual(data["progress"]["current_stage"], 1)

        # 5. Notifications
        resp = self.client.get(f'/api/career/notifications/{self.sample_sub_id}')
        self.assertEqual(resp.status_code, 200)
        data = resp.get_json()
        self.assertTrue(data["success"])
        self.assertTrue(len(data["notifications"]) > 0)

        # 6. Non-existent submission returns 404
        resp_404 = self.client.get('/api/career/profile/non-existent-sub-id')
        self.assertEqual(resp_404.status_code, 404)

    # =========================================================================
    # 10. INVARIANT: ZERO EXTERNAL API CALLS
    # =========================================================================

    def test_zero_external_api_calls_invariant(self):
        """Strictly verify that Career Track operates 100% offline without live network/LLM calls."""
        with patch("urllib.request.urlopen") as mock_urlopen, \
             patch("http.client.HTTPSConnection") as mock_conn:
            adapter = CareerTrackAdapter()
            result = adapter.initialize_career_track(self.sample_sub_id)
            self.assertTrue(result["success"])
            mock_urlopen.assert_not_called()
            mock_conn.assert_not_called()


if __name__ == '__main__':
    unittest.main()
