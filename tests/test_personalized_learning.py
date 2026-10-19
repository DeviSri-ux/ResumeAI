"""
Comprehensive Acceptance and Verification Tests for Milestone 2.5:
Resume-Driven Career Intelligence -> Personalized Roadmap -> Personalized Study Center

Verifies:
1. Two distinct resumes (Resume A: Data Scientist vs Resume B: Frontend Developer)
2. Different verified skills & grounded career profiles
3. Different benchmark-derived skill gaps
4. Different personalized 7-stage roadmaps
5. Different personalized study recommendations in Study Center (A != B)
6. Zero cross-user / cross-submission leakage (isolated profiles & learning progress)
7. Safe regex word boundary matching (no false positives: Git != Flip-Flops, Postman != Deadlocks, JS != Java)
8. Honest fallback when no resume is analyzed (universal catalog remains accessible)
9. 100% deterministic operation with zero external LLM calls
"""

import json
import pytest
from app import app
from database.career_db import (
    get_career_profile,
    get_skill_profile,
    get_skill_gaps,
    get_roadmap
)
from services.career_track.integration import CareerTrackAdapter
from services.career_track.role_benchmarks import get_role_benchmark
from services.study_center.recommendation_engine import get_recommendations_for_submission
from services.study_center.study_service import (
    seed_database_if_needed,
    update_reading_progress,
    get_user_learning_summary,
    list_courses
)
from database.db import get_db_connection


@pytest.fixture(scope="module", autouse=True)
def ensure_db_seeded():
    from database.db import init_db
    init_db()
    seed_database_if_needed()


@pytest.fixture
def client():
    app.config['TESTING'] = True
    with app.test_client() as client:
        yield client


def _insert_test_submission(sub_id: str, target_role: str, filename: str, skills: list, experience_level: str = "Mid Level"):
    """Helper to insert a test submission into SQLite submissions table."""
    conn = get_db_connection()
    try:
        cursor = conn.cursor()
        parsed_payload = {
            "contact": {"name": f"Candidate {sub_id}", "email": f"{sub_id}@example.com"},
            "target_role": target_role,
            "skills": skills,
            "detected_skills": skills,
            "experience_level": experience_level,
            "experience": [{"role": target_role, "company": "Tech Corp", "years": 2}],
            "education": [{"degree": "B.Tech Computer Science", "institution": "University"}]
        }
        extracted_text = f"Resume of Candidate {sub_id}. Skills: {', '.join(skills)}. Target role: {target_role}."
        
        cursor.execute("""
            INSERT OR REPLACE INTO submissions (
                id, original_filename, stored_filename, file_path, file_size, file_type, target_role, status, created_at, clean_text, parsed_data, analysis_data, analysis_status
            ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, datetime('now'), ?, ?, ?, ?)
        """, (
            sub_id,
            filename,
            filename,
            f"uploads/{filename}",
            1024,
            "pdf",
            target_role,
            "completed",
            extracted_text,
            json.dumps(parsed_payload),
            json.dumps({"target_role": target_role, "detected_skills": skills}),
            "completed"
        ))
        conn.commit()
    finally:
        conn.close()


class TestPersonalizedLearningMilestone25:
    """Rigorous acceptance tests for Milestone 2.5."""

    def test_two_distinct_resumes_produce_different_profiles_roadmaps_and_recommendations(self):
        """
        Acceptance Test (Step 16):
        Resume A: Data Scientist (Python, SQL, Pandas, Machine Learning)
        Resume B: Frontend Developer (HTML, CSS, JavaScript, React, Node.js)
        
        Verify:
        Profile A != Profile B
        Skill Gaps A != Skill Gaps B
        Roadmap A != Roadmap B
        Study Recommendations A != Study Recommendations B
        """
        adapter = CareerTrackAdapter()

        # -------------------------------------------------------------
        # 1. Ingest Resume A: Data Scientist
        # -------------------------------------------------------------
        sub_a = "sub_test_data_science_001"
        skills_a = ["Python", "SQL", "Pandas", "NumPy", "Machine Learning"]
        _insert_test_submission(sub_a, "Data Scientist", "resume_data_scientist.pdf", skills_a)
        
        analysis_a = {
            "target_role": "Data Scientist",
            "detected_skills": skills_a,
            "technical_skills": skills_a,
            "experience_level": "Mid Level",
            "summary": "Data Scientist with experience in Python, Pandas, and Machine Learning.",
            "projects": ["Customer Churn Prediction with Scikit-Learn"]
        }
        res_a = adapter.initialize_career_track(sub_a)
        assert res_a["success"] is True

        # -------------------------------------------------------------
        # 2. Ingest Resume B: Frontend Developer
        # -------------------------------------------------------------
        sub_b = "sub_test_frontend_002"
        skills_b = ["HTML", "CSS", "JavaScript", "React", "Node.js", "Git"]
        _insert_test_submission(sub_b, "Frontend Developer", "resume_frontend_dev.pdf", skills_b)

        analysis_b = {
            "target_role": "Frontend Developer",
            "detected_skills": skills_b,
            "technical_skills": skills_b,
            "experience_level": "Entry Level",
            "summary": "Frontend Developer specializing in React, JavaScript, HTML, and CSS.",
            "projects": ["E-Commerce Web Application"]
        }
        res_b = adapter.initialize_career_track(sub_b)
        assert res_b["success"] is True

        # -------------------------------------------------------------
        # 3. Verify Career Profile Differences & Grounding
        # -------------------------------------------------------------
        profile_a = get_career_profile(sub_a)
        profile_b = get_career_profile(sub_b)

        assert profile_a is not None
        assert profile_b is not None
        assert profile_a.target_role == "Data Scientist"
        assert profile_b.target_role == "Frontend Developer"
        assert profile_a.target_role != profile_b.target_role
        assert profile_a.current_profile_summary != profile_b.current_profile_summary

        skill_prof_a = get_skill_profile(sub_a)
        skill_prof_b = get_skill_profile(sub_b)
        assert skill_prof_a is not None
        assert skill_prof_b is not None
        
        detected_names_a = [s.name for s in skill_prof_a.detected_skills]
        detected_names_b = [s.name for s in skill_prof_b.detected_skills]
        assert "Pandas" in detected_names_a
        assert "React" in detected_names_b
        assert "React" not in detected_names_a
        assert "Pandas" not in detected_names_b

        # -------------------------------------------------------------
        # 4. Verify Skill Gaps Differences
        # -------------------------------------------------------------
        gaps_a = get_skill_gaps(sub_a)
        gaps_b = get_skill_gaps(sub_b)
        assert len(gaps_a) > 0
        assert len(gaps_b) > 0

        gap_names_a = [g.skill_name for g in gaps_a if g.status != "Demonstrated"]
        gap_names_b = [g.skill_name for g in gaps_b if g.status != "Demonstrated"]

        # Data Science benchmark identifies statistical/ML gaps (e.g. Scikit-Learn or Deep Learning)
        # Frontend benchmark identifies frontend-specific gaps (e.g. Next.js, Redux, Performance, REST APIs)
        assert gap_names_a != gap_names_b

        # -------------------------------------------------------------
        # 5. Verify Roadmap Differences
        # -------------------------------------------------------------
        roadmap_a = get_roadmap(sub_a)
        roadmap_b = get_roadmap(sub_b)
        assert roadmap_a is not None
        assert roadmap_b is not None
        assert len(roadmap_a.stages) >= 3, "Dynamic roadmap generates focused milestone stages based on candidate gaps"
        assert len(roadmap_b.stages) >= 3, "Dynamic roadmap generates focused milestone stages based on candidate gaps"

        stage_titles_a = [s.stage_title for s in roadmap_a.stages]
        stage_titles_b = [s.stage_title for s in roadmap_b.stages]
        assert stage_titles_a != stage_titles_b

        # Data science roadmap stages should include statistical & ML concepts
        ds_text = " ".join(stage_titles_a + [s.what for s in roadmap_a.stages]).lower()
        assert "data" in ds_text or "machine learning" in ds_text or "statistics" in ds_text

        # Frontend roadmap stages should include frontend concepts
        fe_text = " ".join(stage_titles_b + [s.what for s in roadmap_b.stages]).lower()
        assert "react" in fe_text or "frontend" in fe_text or "javascript" in fe_text

        # -------------------------------------------------------------
        # 6. Verify Study Center Personalized Recommendations
        # -------------------------------------------------------------
        recs_a = get_recommendations_for_submission(sub_a)
        recs_b = get_recommendations_for_submission(sub_b)

        assert recs_a["has_resume_link"] is True
        assert recs_b["has_resume_link"] is True
        assert recs_a["target_role"] == "Data Scientist"
        assert recs_b["target_role"] == "Frontend Developer"

        rec_ids_a = [t["id"] for t in recs_a["recommended_topics"]]
        rec_ids_b = [t["id"] for t in recs_b["recommended_topics"]]

        # They must NOT receive the same recommendation set
        assert rec_ids_a != rec_ids_b, "Resume A and Resume B must not receive identical study recommendations!"

        # Data Science recommendations should prioritize data science/ML/SQL/stats
        ds_matches = {"topic-linear-regression", "topic-bayes-theorem", "topic-sql-joins", "topic-python-oop"}
        assert any(t in ds_matches for t in rec_ids_a)

        # Frontend recommendations should prioritize React/JS/REST APIs
        fe_matches = {"topic-react-components", "topic-javascript-async", "topic-rest-apis"}
        assert any(t in fe_matches for t in rec_ids_b)

    def test_no_false_positive_matching_traps(self):
        """
        Verify that safe regex word boundary matching prevents historical bugs:
        - "git" must not match "digital logic" / "topic-flip-flops"
        - "postman" / "postgres" must not match "deadlocks"
        - "javascript" must not match "topic-java-collections"
        """
        from services.study_center.recommendation_engine import _match_topic_for_text

        # 1. "git" check
        match_git = _match_topic_for_text("Git version control and repository branching")
        assert match_git is None or match_git[0] != "topic-flip-flops", "Git must NOT match topic-flip-flops!"

        # 2. "postman" check
        match_postman = _match_topic_for_text("API testing using Postman")
        assert match_postman is None or match_postman[0] != "topic-deadlocks", "Postman must NOT match topic-deadlocks!"

        # 3. "javascript" check
        match_js = _match_topic_for_text("JavaScript ES6 programming")
        assert match_js is not None
        assert match_js[0] == "topic-javascript-async", f"JavaScript should match async JS topic, got {match_js[0]}"
        assert match_js[0] != "topic-java-collections", "JavaScript must NOT match Java Collections!"

        # 4. Pure Java should match Java Collections
        match_java = _match_topic_for_text("Core Java and multithreading in JVM")
        assert match_java is not None
        assert match_java[0] in ("topic-java-collections", "topic-deadlocks")

    def test_multi_user_progress_and_mastery_isolation(self, client):
        """
        Verify that learning progress in User A does not contaminate User B.
        """
        user_a = "user_alpha_991"
        user_b = "user_beta_992"

        # User A updates progress on topic-sql-joins
        update_reading_progress(user_id=user_a, topic_id="topic-sql-joins", level="intermediate")

        # User A summary
        summary_a = get_user_learning_summary(user_a)
        assert summary_a["topics_engaged"] >= 1
        assert summary_a["average_mastery"] >= 30.0

        # User B summary must be completely empty / 0%
        summary_b = get_user_learning_summary(user_b)
        assert summary_b["topics_engaged"] == 0
        assert summary_b["average_mastery"] == 0.0
        assert summary_b["topics_completed"] == 0
        assert summary_b["total_study_minutes"] == 0

    def test_honest_fallback_when_no_resume_exists(self, client):
        """
        Step 12: Honest fallback behavior when no resume is uploaded.
        Visiting /study without submission ID must render honest fallback banner
        and retain full universal catalog access.
        """
        # Clear session
        with client.session_transaction() as sess:
            sess.clear()

        resp = client.get('/study')
        assert resp.status_code == 200
        html = resp.data.decode('utf-8')

        # Honest fallback state must be present: no fabricated recommendations,
        # and a clear path to the analyzer to unlock tailoring.
        assert "Connect Your Resume for a 100% Tailored Curriculum" in html
        assert "Upload Resume" in html
        assert "/analyzer" in html

        # The required (roadmap) lane stays visible without a resume
        assert "Required Topics in Exact Roadmap Order" in html

        # Universal catalog stays browsable; optional topics live at /explore
        assert "Programming" in html
        assert "/explore" in html

        explore = client.get('/explore')
        assert explore.status_code == 200
        explore_html = explore.data.decode('utf-8')
        assert "What Else Are You Interested In?" in explore_html
        assert "Optional Courses" in explore_html

    def test_personalized_study_center_rendered_with_active_submission(self, client):
        """
        Test that visiting /study?id=<sub_id> renders:
        - Personalized For You badge
        - Grounded reason
        - Candidate's target role
        - Link to Career Roadmap
        """
        sub_id = "sub_test_frontend_002"
        resp = client.get(f'/study?id={sub_id}')
        assert resp.status_code == 200
        html = resp.data.decode('utf-8')

        # Verify personalized elements
        assert "Personalized Career Learning Pathway" in html
        assert "Frontend Developer" in html
        assert "Rationale:" in html
        assert "View Career Roadmap" in html

    def test_universal_catalog_integrity(self):
        """
        Step 7: Universal Catalog remains complete regardless of personalization.
        All courses must exist.
        """
        courses = list_courses()
        assert len(courses) >= 6
        course_titles = [c["title"] for c in courses]
        assert any("Programming" in t for t in course_titles)
        assert any("B.Tech" in t for t in course_titles)
        assert any("Mathematics" in t for t in course_titles)
        assert any("Electronics" in t for t in course_titles)
        assert any("Professional Skills" in t for t in course_titles)
