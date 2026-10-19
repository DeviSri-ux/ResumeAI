"""
Comprehensive End-to-End Test Suite for ResumeAI Personalized Learning Engine.

Validates all Master Acceptance Criteria:
- Test A: Different target roles (Full Stack, Data Scientist, Cybersecurity Analyst)
- Test B: Same role, different starting skills (Learner A with HTML/CSS vs Learner B with React/JS)
- Test C: Shared canonical learning objectives across Study, Practice, and Quiz
- Test D: Learner-side evaluation simulation & pedagogical quality rubric
- Test E: Separation of progress, quiz scores, and verified resume evidence
- Test F: Target role change & progress preservation across dynamic recalculation
"""

import os
import sys
import unittest

sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), '..')))

from config import Config
from database.db import get_db_connection, init_db
from services.career_track.models import (
    SkillProfile,
    SkillItem,
    SkillGap,
    PriorityTier,
    EvidenceCategory
)
from services.career_track.roadmap_engine import RoadmapEngine
from services.career_track.skill_gap_engine import SkillGapEngine
from services.roadmap_learning.content import build_study_content
from services.roadmap_learning.assessment import generate_practice, generate_quiz
from services.roadmap_learning.learner_evaluator import LearnerSimulator, LearnerEvaluationReport
from database.career_db import save_roadmap, get_roadmap


class TestPersonalizedLearningEngine(unittest.TestCase):
    """Test suite verifying adaptive, evidence-grounded career intelligence."""

    @classmethod
    def setUpClass(cls):
        init_db()

    # -------------------------------------------------------------------------
    # Test A: Different Target Roles Produce Distinct Competencies & Roadmaps
    # -------------------------------------------------------------------------
    def test_test_a_different_target_roles_produce_distinct_roadmaps(self):
        """Verify that Full Stack, Data Scientist, and Cybersecurity produce distinct pathways."""
        gap_engine = SkillGapEngine()

        # Common starting profile with minimal general skills
        base_skills = [
            SkillItem(name="Python", category="technical", evidence="Wrote basic scripts", source_section="skills"),
            SkillItem(name="Git", category="tools", evidence="Used Git for commits", source_section="experience")
        ]
        profile = SkillProfile(submission_id="sub-test-a", detected_skills=base_skills)

        # 1. Full Stack Developer
        fs_gaps = gap_engine.analyze_gaps("sub-test-a", profile, "Full Stack Developer")
        fs_roadmap = RoadmapEngine.generate_roadmap("sub-test-a", "Full Stack Developer", profile, fs_gaps)
        fs_milestone_titles = [s.stage_title.lower() for s in fs_roadmap.stages]

        # 2. Data Scientist
        ds_gaps = gap_engine.analyze_gaps("sub-test-a", profile, "Data Scientist")
        ds_roadmap = RoadmapEngine.generate_roadmap("sub-test-a", "Data Scientist", profile, ds_gaps)
        ds_milestone_titles = [s.stage_title.lower() for s in ds_roadmap.stages]

        # 3. Cybersecurity Analyst
        cyber_gaps = gap_engine.analyze_gaps("sub-test-a", profile, "Cybersecurity Analyst")
        cyber_roadmap = RoadmapEngine.generate_roadmap("sub-test-a", "Cybersecurity Analyst", profile, cyber_gaps)
        cyber_milestone_titles = [s.stage_title.lower() for s in cyber_roadmap.stages]

        # Assert Full Stack targets web client, database, and backend APIs
        self.assertTrue(any("html" in t or "javascript" in t or "react" in t for t in fs_milestone_titles))
        self.assertTrue(any("sql" in t or "relational" in t for t in fs_milestone_titles))

        # Assert Data Scientist targets statistics, scikit-learn, and ML models
        self.assertTrue(any("statistic" in t or "probabilistic" in t for t in ds_milestone_titles))
        self.assertTrue(any("machine learning" in t or "gradient descent" in t for t in ds_milestone_titles))

        # Assert Cybersecurity Analyst targets network protocols, OWASP, and SIEM
        self.assertTrue(any("network" in t or "protocol" in t for t in cyber_milestone_titles))
        self.assertTrue(any("owasp" in t or "hardening" in t or "siem" in t for t in cyber_milestone_titles))

        # Ensure all three produced distinct pathways
        self.assertNotEqual(fs_milestone_titles, ds_milestone_titles)
        self.assertNotEqual(fs_milestone_titles, cyber_milestone_titles)
        self.assertNotEqual(ds_milestone_titles, cyber_milestone_titles)

    # -------------------------------------------------------------------------
    # Test B: Same Role, Different Starting Skills -> Different Initial Steps
    # -------------------------------------------------------------------------
    def test_test_b_same_role_different_starting_skills(self):
        """
        Learner A knows HTML/CSS/Git -> starts with JavaScript.
        Learner B knows JS/React/HTML/CSS/Git -> starts with SQL and skips HTML/CSS/JS/React!
        """
        gap_engine = SkillGapEngine()

        # Learner A: HTML, CSS, Git demonstrated (No JS, No React, No SQL, No Backend)
        skills_a = [
            SkillItem(name="HTML", category="technical", evidence="Built semantic pages", source_section="projects"),
            SkillItem(name="CSS", category="technical", evidence="Styled responsive layouts", source_section="projects"),
            SkillItem(name="Git", category="tools", evidence="Maintains repo commits", source_section="experience")
        ]
        profile_a = SkillProfile(submission_id="sub-learner-a", detected_skills=skills_a)
        gaps_a = gap_engine.analyze_gaps("sub-learner-a", profile_a, "Full Stack Developer")
        roadmap_a = RoadmapEngine.generate_roadmap("sub-learner-a", "Full Stack Developer", profile_a, gaps_a)

        # Learner B: JavaScript, React, HTML, CSS, Git demonstrated (No SQL, No Backend, No Docker)
        skills_b = [
            SkillItem(name="HTML", category="technical", evidence="Semantic HTML5", source_section="projects"),
            SkillItem(name="CSS", category="technical", evidence="Responsive Grid", source_section="projects"),
            SkillItem(name="JavaScript", category="technical", evidence="Built interactive apps", source_section="experience"),
            SkillItem(name="React", category="technical", evidence="Developed custom hooks and components", source_section="projects"),
            SkillItem(name="Git", category="tools", evidence="Git workflow", source_section="experience")
        ]
        profile_b = SkillProfile(submission_id="sub-learner-b", detected_skills=skills_b)
        gaps_b = gap_engine.analyze_gaps("sub-learner-b", profile_b, "Full Stack Developer")
        roadmap_b = RoadmapEngine.generate_roadmap("sub-learner-b", "Full Stack Developer", profile_b, gaps_b)

        # 1. Learner A must start with JavaScript (since HTML/CSS are already demonstrated)
        stage_1_a = roadmap_a.stages[0]
        self.assertIn("javascript", stage_1_a.stage_title.lower())
        self.assertNotIn("semantic html", stage_1_a.stage_title.lower())

        # 2. Learner B must NOT repeat HTML, CSS, JavaScript, or React!
        stage_1_b = roadmap_b.stages[0]
        self.assertNotIn("html", stage_1_b.stage_title.lower())
        self.assertNotIn("javascript", stage_1_b.stage_title.lower())
        self.assertNotIn("react", stage_1_b.stage_title.lower())
        # Learner B's Stage 1 must directly address their primary missing gap: Relational Databases & SQL!
        self.assertTrue(any(k in stage_1_b.stage_title.lower() for k in ["sql", "relational", "database"]))

        # 3. Learner B's roadmap should be shorter and focused strictly on missing competencies
        self.assertLess(roadmap_b.total_stages, roadmap_a.total_stages)
        self.assertEqual(len(roadmap_b.stages), 5)

        # Verify Learner B has SQL, Backend, Docker, Capstone, Resume Alignment
        titles_b = [s.stage_title.lower() for s in roadmap_b.stages]
        self.assertTrue(any("sql" in t or "relational" in t for t in titles_b))
        self.assertTrue(any("api" in t or "backend" in t for t in titles_b))
        self.assertTrue(any("docker" in t or "ci/cd" in t for t in titles_b))
        self.assertTrue(any("capstone" in t for t in titles_b))
        self.assertTrue(any("resume" in t or "interview" in t for t in titles_b))

    # -------------------------------------------------------------------------
    # Test C: Study, Practice and Quiz Share Canonical Learning Objectives
    # -------------------------------------------------------------------------
    def test_test_c_shared_learning_objectives_across_centers(self):
        """Verify Study, Practice, and Quiz address the identical 5 canonical objectives."""
        concept_name = "Relational Database Modeling & SQL Joins"
        stage_title = "Stage 3: Data & Backend Fundamentals"

        unit = {
            "concept_name": concept_name,
            "stage_title": stage_title,
            "stage_number": 3
        }
        context = {
            "target_job": "Full Stack Developer",
            "skill_gaps": ["SQL", "Database Design"]
        }

        # 1. Study Content
        content = build_study_content(unit, context)
        objectives = content.get("learning_objectives", [])
        self.assertGreaterEqual(len(objectives), 5)
        obj_ids = {o["id"] for o in objectives}
        expected_ids = {"obj-concept", "obj-impl", "obj-trace", "obj-debug", "obj-tradeoff"}
        self.assertTrue(expected_ids.issubset(obj_ids))

        # Verify visible key takeaways
        key_points = content.get("key_points") or content.get("key_takeaways") or []
        self.assertGreaterEqual(len(key_points), 5)

        # 2. Practice Exercises
        practice = generate_practice(concept_name, stage_title)
        self.assertEqual(len(practice), 6)
        for p in practice:
            self.assertIn("objective_id", p)
            self.assertIn(p["objective_id"], expected_ids)
            self.assertTrue(len(p.get("hints", [])) > 0)
            self.assertTrue(len(p.get("solution_explanation", "")) > 0)

        # 3. Quiz Questions
        quiz = generate_quiz(concept_name, stage_title)
        all_questions = [q for lvl in quiz.get('levels', []) for q in lvl.get('questions', [])]
        self.assertEqual(len(all_questions), 100)  # 20 per level across 5 levels
        for q in all_questions:
            self.assertIn("objective_id", q)
            self.assertIn(q["objective_id"], expected_ids)
            self.assertEqual(len(q["options"]), 4)
            self.assertTrue(len(q["explanation"]) > 0)

    # -------------------------------------------------------------------------
    # Test D: Learner Evaluation Quality Rubric (Student Simulation Quality Gate)
    # -------------------------------------------------------------------------
    def test_test_d_learner_evaluation_simulation_gate(self):
        """Evaluate pedagogical quality from simulated authentic student perspective."""
        concept_name = "Component-Driven Development with React"
        stage_title = "Stage 2: Modern Frontend Frameworks"

        unit = {
            "unit_id": "stage-test-02::concept-01",
            "concept_name": concept_name,
            "stage_title": stage_title,
            "stage_number": 2,
            "target_role": "Frontend Developer"
        }
        context = {
            "target_job": "Frontend Developer",
            "skill_gaps": ["React"]
        }

        content = build_study_content(unit, context)
        practice = generate_practice(concept_name, stage_title)
        quiz = generate_quiz(concept_name, stage_title)

        report = LearnerSimulator.evaluate_learning_unit(unit, content, practice, quiz)

        self.assertIsInstance(report, LearnerEvaluationReport)
        self.assertTrue(report.passed, f"Report failed with score {report.overall_score}: {report.defects_identified}")
        self.assertGreaterEqual(report.overall_score, 80.0)
        self.assertGreaterEqual(report.understanding_score, 75.0)
        self.assertGreaterEqual(report.relevance_score, 75.0)
        self.assertGreaterEqual(report.practice_readiness_score, 75.0)
        self.assertGreaterEqual(report.assessment_alignment_score, 75.0)
        self.assertGreaterEqual(report.learning_outcome_score, 75.0)

    # -------------------------------------------------------------------------
    # Test E: Progress and Evidence Separation (No Fake Completion)
    # -------------------------------------------------------------------------
    def test_test_e_progress_evidence_separation(self):
        """Verify that study, practice, quiz, and resume evidence remain strictly separate."""
        from services.roadmap_learning.progress import record_unit_activity, get_unit_progress
        from app import create_app

        import uuid
        test_uid = uuid.uuid4().hex[:8]
        user_id = f"test-user-evidence-sep-{test_uid}"
        roadmap_id = f"sub-test-evidence-{test_uid}"
        unit_id = f"stage-test-01::concept-{test_uid}"

        # 1. Study activity records study mastery but leaves practice and quiz untouched
        study_result = record_unit_activity(
            user_id=user_id,
            unit_id=unit_id,
            roadmap_id=roadmap_id,
            study_answered=4,
            study_correct=3,
            stage_number=1,
            concept_name="Web Foundations"
        )
        self.assertEqual(study_result["study_mastery_percentage"], 75.0)
        self.assertEqual(study_result["practice_attempts"], 0)
        self.assertEqual(study_result["quiz_attempts"], 0)

        # 2. Quiz activity records quiz score but does NOT award resume evidence
        app = create_app()
        app.config['TESTING'] = True
        with app.test_client() as client:
            with client.session_transaction() as sess:
                sess['user_id'] = user_id
                sess['last_submission_id'] = roadmap_id

            resp = client.post('/api/roadmap-learning/quiz-submit', json={
                'user_id': user_id,
                'roadmap_id': roadmap_id,
                'unit_id': unit_id,
                'accuracy': 100.0,
                'level': 'Expert'
            })
            self.assertEqual(resp.status_code, 200)
            data = resp.get_json()
            self.assertFalse(data.get("resumed_evidence_written"), "Passing a quiz must never award resume evidence.")

        # 3. Channels remain separate in stored unit progress
        prog = get_unit_progress(user_id, unit_id, roadmap_id)
        self.assertNotEqual(prog["quiz_accuracy"], prog["study_mastery_percentage"])
        self.assertEqual(prog["practice_attempts"], 0, "Practice attempts must not be faked on quiz submission.")

    # -------------------------------------------------------------------------
    # Test F: Target Role Change Re-Computes Roadmap While Preserving History
    # -------------------------------------------------------------------------
    def test_test_f_target_role_change_preserves_progress(self):
        """Verify dynamic recalculation preserves past stage completion."""
        sub_id = "sub-preserve-history-test"
        skills = [
            SkillItem(name="Python", category="technical", evidence="Python experience", source_section="skills"),
            SkillItem(name="SQL", category="technical", evidence="Relational SQL", source_section="experience")
        ]
        profile = SkillProfile(submission_id=sub_id, detected_skills=skills)
        gap_engine = SkillGapEngine()

        # Step 1: Initial target role Backend Developer
        be_gaps = gap_engine.analyze_gaps(sub_id, profile, "Backend Developer")
        be_roadmap = RoadmapEngine.generate_roadmap(sub_id, "Backend Developer", profile, be_gaps)
        # Mark Stage 1 as completed
        be_roadmap.stages[0].status = "completed"
        be_roadmap.stages[0].completed_at = "2026-10-17 12:00:00 UTC"
        save_roadmap(be_roadmap)

        loaded_initial = get_roadmap(sub_id)
        self.assertIsNotNone(loaded_initial)
        self.assertEqual(loaded_initial.stages[0].status, "completed")
        completed_title = loaded_initial.stages[0].stage_title

        # Step 2: User changes destination to Full Stack Developer
        fs_gaps = gap_engine.analyze_gaps(sub_id, profile, "Full Stack Developer")
        fs_roadmap = RoadmapEngine.generate_roadmap(sub_id, "Full Stack Developer", profile, fs_gaps)
        save_roadmap(fs_roadmap)

        # Step 3: Verify the new roadmap was recalculated
        recalculated = get_roadmap(sub_id)
        self.assertIsNotNone(recalculated)
        self.assertEqual(recalculated.target_role, "Full Stack Developer")
        # Ensure that past completion was not wiped out
        has_completed_stage = any(s.status == "completed" for s in recalculated.stages)
        self.assertTrue(has_completed_stage, "Past stage completion must be preserved across target role change.")


if __name__ == "__main__":
    unittest.main()
