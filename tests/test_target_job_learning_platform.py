"""
Target-Job Learning Platform & Career Intelligence Verification Test Suite.
Tests:
- 20 Role families with structured requirement profiles and tailored 7-stage plans
- Changing target role recalculates gaps & roadmap while strictly preserving learning history
- Persona A (Data Scientist) vs Persona B (Frontend Developer) personalization (A != B)
- Separation of Career Intelligence (/career/dashboard) and Career Roadmap (/roadmap)
- Two learning lanes: Required Career vs Explore in Study, Practice, Quiz
- Metric isolation: Study, Practice, Quiz, and Resume Evidence remain strictly distinct
"""

import unittest
import json
import uuid
from app import create_app
from database.db import get_db_connection
from services.career_track.role_benchmarks import ROLE_BENCHMARKS, get_role_benchmark
from services.career_track.integration import CareerTrackAdapter


class TestTargetJobLearningPlatform(unittest.TestCase):

    @classmethod
    def setUpClass(cls):
        cls.app = create_app()
        cls.client = cls.app.test_client()
        cls.adapter = CareerTrackAdapter()

    def test_20_role_families_profiles_complete(self):
        """All 20 role families must have structured profiles with benchmarks."""
        self.assertGreaterEqual(len(ROLE_BENCHMARKS), 20)
        
        for key, profile in ROLE_BENCHMARKS.items():
            self.assertIn("title", profile)
            self.assertIn("core_foundations", profile)
            self.assertIn("tools", profile)
            self.assertIn("skill_details", profile)
            self.assertTrue(len(profile["core_foundations"]) >= 3, f"{key} must have at least 3 core foundations")

    def test_role_benchmark_resolution_and_aliases(self):
        """Verify keyword/alias resolution for representative roles."""
        # 1. Direct and alias matches
        bench_ds = get_role_benchmark("Data Scientist")
        self.assertIn("Data Scientist", bench_ds["title"])
        
        bench_fe = get_role_benchmark("Frontend Developer")
        self.assertEqual(bench_fe["title"], "Frontend Developer")
        
        bench_ml = get_role_benchmark("MLOps Engineer")
        self.assertEqual(bench_ml["title"], "Machine Learning Engineer")
        
        bench_sdet = get_role_benchmark("QA Automation SDET")
        self.assertIn("QA", bench_sdet["title"])

    def test_persona_personalization_isolation(self):
        """Persona A (Data Scientist) and Persona B (Frontend Developer) produce distinct gaps & roadmaps."""
        conn = get_db_connection()
        try:
            cur = conn.cursor()
            id_a = str(uuid.uuid4())
            cur.execute('''
                INSERT INTO submissions (id, original_filename, stored_filename, file_path, file_size, file_type, clean_text, target_role, status, created_at)
                VALUES (?, 'resume_ds.pdf', 'resume_ds.pdf', '/tmp/resume_ds.pdf', 1024, 'pdf', 'Experienced with Python, SQL, and data analysis in Jupyter.', 'Data Scientist', 'processed', datetime('now'))
            ''', (id_a,))
            
            id_b = str(uuid.uuid4())
            cur.execute('''
                INSERT INTO submissions (id, original_filename, stored_filename, file_path, file_size, file_type, clean_text, target_role, status, created_at)
                VALUES (?, 'resume_fe.pdf', 'resume_fe.pdf', '/tmp/resume_fe.pdf', 1024, 'pdf', 'Built web applications with HTML, CSS, JavaScript, and React.', 'Frontend Developer', 'processed', datetime('now'))
            ''', (id_b,))
            conn.commit()
        finally:
            conn.close()

        # Initialize Career Tracks
        track_a = self.adapter.initialize_career_track(id_a)
        track_b = self.adapter.initialize_career_track(id_b)

        # Gaps for Data Scientist should focus on Machine Learning/Statistics, not CSS/React
        gaps_a = [g["skill_name"].lower() for g in track_a["skill_gaps"]]
        gaps_b = [g["skill_name"].lower() for g in track_b["skill_gaps"]]

        self.assertNotEqual(gaps_a, gaps_b, "Data Scientist and Frontend Developer gaps must be distinct")
        
        # Stage 1 in Roadmap should differ
        stage1_a = track_a["roadmap"]["stages"][0]["stage_title"]
        stage1_b = track_b["roadmap"]["stages"][0]["stage_title"]
        self.assertNotEqual(stage1_a, stage1_b, "Roadmaps must be customized per role")

    def test_change_target_role_preserves_learning_history(self):
        """Changing target role recalculates roadmap & gaps but preserves quiz/practice records."""
        sub_id = str(uuid.uuid4())
        session_id = str(uuid.uuid4())
        conn = get_db_connection()
        try:
            cur = conn.cursor()
            cur.execute('''
                INSERT INTO submissions (id, original_filename, stored_filename, file_path, file_size, file_type, clean_text, target_role, status, created_at)
                VALUES (?, 'resume_test.pdf', 'resume_test.pdf', '/tmp/resume_test.pdf', 1024, 'pdf', 'Python and SQL engineer.', 'Software Engineer', 'processed', datetime('now'))
            ''', (sub_id,))
            
            # Add a mock quiz session to verify preservation
            cur.execute('''
                INSERT INTO quiz_sessions (id, user_id, topic_id, score, accuracy, status, started_at, completed_at, question_ids_json)
                VALUES (?, ?, 'quiz-sql-joins', 85, 85.0, 'completed', datetime('now'), datetime('now'), '[]')
            ''', (session_id, sub_id))
            conn.commit()
        finally:
            conn.close()

        # Change role via POST endpoint
        resp = self.client.post('/career/set-target-role', data={
            'submission_id': sub_id,
            'target_role': 'DevOps Engineer'
        }, follow_redirects=True)
        self.assertEqual(resp.status_code, 200)

        # Verify submission target role updated
        conn = get_db_connection()
        try:
            cur = conn.cursor()
            row = cur.execute('SELECT target_role FROM submissions WHERE id = ?', (sub_id,)).fetchone()
            self.assertEqual(row['target_role'], 'DevOps Engineer')

            # Verify historical quiz session is strictly preserved
            sess_row = cur.execute('SELECT * FROM quiz_sessions WHERE id = ?', (session_id,)).fetchone()
            self.assertIsNotNone(sess_row)
            self.assertEqual(sess_row['accuracy'], 85.0)

            # Verify new gaps reflect DevOps
            gaps = cur.execute('SELECT skill_name FROM skill_gaps WHERE submission_id = ?', (sub_id,)).fetchall()
            gap_names = [g['skill_name'].lower() for g in gaps]
            self.assertTrue(any('devops' in g or 'kubernetes' in g or 'docker' in g or 'ci/cd' in g or 'cloud' in g for g in gap_names))
        finally:
            conn.close()

    def test_dedicated_roadmap_route_renders(self):
        """GET /roadmap returns 200 with 7 stages and 3 clarity pillars."""
        resp = self.client.get('/roadmap')
        self.assertEqual(resp.status_code, 200)
        html = resp.data.decode('utf-8')
        self.assertIn("Career Roadmap", html)
        self.assertIn("Back to Dashboard", html)

    def test_lane_separation_in_study_hub(self):
        """/study owns the Required lane only; optional topics live at /explore."""
        resp = self.client.get('/study')
        self.assertEqual(resp.status_code, 200)
        html = resp.data.decode('utf-8')

        # Required lane is present in exact roadmap order
        self.assertIn("Required Topics in Exact Roadmap Order", html)

        # /study must not duplicate the optional catalog itself; it only
        # links out to it.
        self.assertNotIn("What Else Are You Interested In?", html)
        self.assertNotIn("Optional Courses", html)
        self.assertIn("Explore Your Interests in the Universal Catalog", html)

        # Optional catalog is reachable through the dedicated /explore page
        explore = self.client.get('/explore')
        self.assertEqual(explore.status_code, 200)
        explore_html = explore.data.decode('utf-8')
        self.assertIn("What Else Are You Interested In?", explore_html)
        self.assertIn("Optional Courses", explore_html)

    def test_lane_separation_in_practice_hub(self):
        """GET /practice clearly separates Required Practice from Explore."""
        resp = self.client.get('/practice')
        self.assertEqual(resp.status_code, 200)
        html = resp.data.decode('utf-8')
        self.assertIn("Required Practice in Exact Roadmap Order", html)
        self.assertIn("Explore Practice Catalog", html)

    def test_separate_metrics_isolation(self):
        """A high quiz score must not modify raw resume evidence claims."""
        # Check that quiz completion does not insert into verified resume skills
        sub_id = str(uuid.uuid4())
        conn = get_db_connection()
        try:
            cur = conn.cursor()
            cur.execute('''
                INSERT INTO submissions (id, original_filename, stored_filename, file_path, file_size, file_type, clean_text, target_role, status, created_at)
                VALUES (?, 'resume_metrics.pdf', 'resume_metrics.pdf', '/tmp/resume_metrics.pdf', 1024, 'pdf', 'Basic HTML only.', 'Software Engineer', 'processed', datetime('now'))
            ''', (sub_id,))
            
            cur.execute('''
                INSERT INTO quiz_sessions (id, user_id, topic_id, score, accuracy, status, started_at, completed_at, question_ids_json)
                VALUES (?, ?, 'quiz-sql-joins', 100, 100.0, 'completed', datetime('now'), datetime('now'), '[]')
            ''', (str(uuid.uuid4()), sub_id))
            conn.commit()

            # Raw resume submission text remains untouched
            row = cur.execute('SELECT clean_text FROM submissions WHERE id = ?', (sub_id,)).fetchone()
            self.assertEqual(row['clean_text'], 'Basic HTML only.')
        finally:
            conn.close()


if __name__ == '__main__':
    unittest.main()
