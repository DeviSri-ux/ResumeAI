"""
Demo Account Seeding & Authentication Service for ResumeAI.
Guarantees that any fresh deployment (local or Vercel serverless cold start)
has a realistic, non-privileged demo account with authentic resume intelligence,
career roadmap, and sample learning progress ready for one-click review.
"""

import json
import logging
import uuid
from datetime import datetime, timezone

from config import Config
from database.auth_db import ensure_demo_user, verify_user_credentials
from database.db import get_db_connection, get_submission_by_id, save_submission

logger = logging.getLogger(__name__)

DEMO_SUBMISSION_ID = "sub_demo_resumeai_001"

_DEMO_RESUME_TEXT = (
    "Alex Morgan\n"
    "Full Stack Software Developer\n"
    "alex.morgan.dev@example.com | GitHub: github.com/alexmorgan-dev\n\n"
    "SUMMARY\n"
    "Full Stack Developer with 2+ years of hands-on experience building Python, Flask, "
    "JavaScript, and React web applications backed by SQL databases and REST APIs.\n\n"
    "SKILLS\n"
    "Languages & Frameworks: Python, JavaScript, TypeScript, HTML, CSS, React, Flask, Node.js\n"
    "Databases & Tools: SQL, PostgreSQL, Git, REST APIs\n\n"
    "EXPERIENCE\n"
    "Junior Full Stack Engineer — CloudScale Labs (2024 - Present)\n"
    "- Built and maintained customer analytics APIs in Python and Flask serving 15k monthly requests.\n"
    "- Created reusable React dashboard components and optimized PostgreSQL reporting queries by 32%.\n\n"
    "PROJECTS\n"
    "TaskFlow API & Dashboard: Built a RESTful task management service with Flask, SQL, and React.\n\n"
    "EDUCATION\n"
    "B.Tech in Computer Science & Engineering"
)

_DEMO_PARSED_DATA = {
    "success": True,
    "clean_text": _DEMO_RESUME_TEXT,
    "contact": {
        "name": "Alex Morgan",
        "email": "demo@resumeai.app",
    },
    "detected_skills": ["Python", "JavaScript", "React", "Flask", "SQL", "PostgreSQL", "Git", "REST APIs", "HTML", "CSS"],
    "sections": {
        "contact": "Alex Morgan | Full Stack Software Developer",
        "summary": "Full Stack Developer with 2+ years of hands-on experience building Python, Flask, JavaScript, and React web applications.",
        "skills": "Python, JavaScript, TypeScript, HTML, CSS, React, Flask, Node.js, SQL, PostgreSQL, Git, REST APIs",
        "experience": "Junior Full Stack Engineer — CloudScale Labs (2024 - Present): Built Flask APIs and React dashboards; optimized SQL queries by 32%.",
        "projects": "TaskFlow API & Dashboard: RESTful task management service with Flask, SQL, and React.",
        "education": "B.Tech in Computer Science & Engineering",
    },
    "metadata": {
        "word_count": 124,
        "page_count": 1,
        "sections_detected": ["contact", "summary", "skills", "experience", "projects", "education"],
        "is_scanned_or_empty": False,
    },
}

_DEMO_ANALYSIS_DATA = {
    "status": "complete",
    "resume_overview": {
        "executive_summary": "Strong foundational Full Stack Developer profile with verified hands-on delivery across Python/Flask backends, SQL databases, and React frontends.",
        "experience_level": "Early-Career / Mid-Junior (2+ Years)",
        "career_positioning": "Well-positioned for Full Stack Developer roles; adding containerization (Docker) and automated CI/CD or System Design evidence will unlock senior-track readiness.",
    },
    "recruiter_review": {
        "strengths": [
            "Clear measurable impact in experience ('optimized PostgreSQL reporting queries by 32%' and '15k monthly requests').",
            "End-to-end stack coverage combining Flask REST APIs with React frontend components.",
        ],
        "concerns": [
            "Production deployment tooling such as Docker, CI/CD pipelines, and automated testing coverage are not yet explicitly evidenced.",
        ],
    },
    "keyword_analysis": {
        "matched_keywords": ["Python", "Flask", "JavaScript", "React", "SQL", "PostgreSQL", "REST APIs", "Git"],
        "missing_keywords": ["Docker", "CI/CD", "System Design", "Testing"],
    },
    "categorized_skills": {
        "technical": ["Python", "JavaScript", "TypeScript", "React", "Flask", "Node.js", "SQL", "PostgreSQL", "REST APIs", "Git", "HTML", "CSS"],
        "soft": ["Cross-functional Delivery", "API Design"],
    },
    "structure_review": {
        "clarity_score_label": "Well Structured",
        "present_sections": ["contact", "summary", "skills", "experience", "projects", "education"],
        "missing_sections": ["certifications"],
    },
    "improvement_suggestions": [
        {
            "section": "Experience",
            "suggestion": "Add concrete test coverage or CI/CD deployment metrics for your Flask and React deliverables.",
            "example_rewrite": "Implemented automated pytest integration suite and Dockerized Flask services, reducing deployment regressions.",
        },
        {
            "section": "Projects",
            "suggestion": "Highlight API authentication, caching, or containerization details in TaskFlow API & Dashboard.",
            "example_rewrite": "Containerized TaskFlow API with Docker and added parameterized SQL indexing for sub-40ms query latency.",
        },
    ],
    "agent_metadata": {
        "status": "complete",
        "total_agents": 5,
        "successful_count": 5,
        "failed_count": 0,
    },
}


def ensure_demo_account_seeded() -> dict:
    """
    Idempotently seed the demo user, sample resume submission, career track roadmap,
    and modest sample learning activity so the demo experience is rich and authentic
    immediately after any local setup or Vercel deployment.
    """
    demo_user = ensure_demo_user(
        email=Config.DEMO_USER_EMAIL,
        password=Config.DEMO_USER_PASSWORD,
        name=Config.DEMO_USER_NAME,
    )
    demo_uid = demo_user["id"]

    # 1. Seed sample resume submission if missing
    existing_sub = get_submission_by_id(DEMO_SUBMISSION_ID)
    if not existing_sub:
        now_str = datetime.now(timezone.utc).strftime("%Y-%m-%d %H:%M:%S UTC")
        save_submission({
            "id": DEMO_SUBMISSION_ID,
            "original_filename": "alex_morgan_fullstack_resume.pdf",
            "stored_filename": "demo_alex_morgan_resume.pdf",
            "file_path": "demo/alex_morgan_fullstack_resume.pdf",
            "file_size": 48120,
            "file_type": "PDF",
            "target_role": "Full Stack Developer",
            "job_description": (
                "Seeking a Full Stack Developer proficient in Python, Flask, React, SQL/PostgreSQL, "
                "REST APIs, Docker containerization, automated testing, and scalable system design."
            ),
            "status": "analysis_complete",
            "created_at": now_str,
            "clean_text": _DEMO_RESUME_TEXT,
            "parsed_data": json.dumps(_DEMO_PARSED_DATA),
            "analysis_data": json.dumps(_DEMO_ANALYSIS_DATA),
            "analysis_status": "complete",
            "user_id": demo_uid,
        })

    # 2. Ensure Career Track (profile, skills, gaps, roadmap, notifications) is initialized
    try:
        from services.career_track.integration import CareerTrackAdapter
        CareerTrackAdapter().initialize_career_track(DEMO_SUBMISSION_ID)
    except Exception as exc:
        logger.warning("Demo Career Track seed notice: %s", exc)

    # 3. Seed universal catalogs and modest initial learning progress (once)
    try:
        from services.study_center.study_service import seed_database_if_needed, update_reading_progress
        from services.practice_center.practice_service import init_practice_center
        from services.quiz_center.quiz_service import init_quiz_center
        from database.study_db import upsert_user_progress, record_study_streak_activity
        from database.quiz_db import create_quiz_session, complete_quiz_session_record

        seed_database_if_needed()
        init_practice_center()
        init_quiz_center()

        conn = get_db_connection()
        try:
            cur = conn.cursor()
            cur.execute("SELECT count(*) AS cnt FROM study_user_progress WHERE user_id = ?", (demo_uid,))
            has_study = (cur.fetchone()["cnt"] or 0) > 0

            cur.execute("SELECT count(*) AS cnt FROM quiz_sessions WHERE user_id = ?", (demo_uid,))
            has_quiz = (cur.fetchone()["cnt"] or 0) > 0

            cur.execute("SELECT id, slug, title FROM study_topics LIMIT 2")
            sample_topics = [dict(r) for r in cur.fetchall()]

            cur.execute("SELECT id, title, slug FROM quiz_topics LIMIT 1")
            quiz_topic_row = cur.fetchone()
            quiz_q_rows = []
            if quiz_topic_row:
                cur.execute("SELECT id FROM quiz_questions WHERE topic_id = ? LIMIT 5", (quiz_topic_row["id"],))
                quiz_q_rows = [r["id"] for r in cur.fetchall()]
        finally:
            conn.close()

        if not has_study and sample_topics:
            t1 = sample_topics[0]
            upsert_user_progress(
                user_id=demo_uid,
                topic_id=t1["id"],
                status="completed",
                current_level="intermediate",
                read_completed=1,
                practice_completed=1,
                check_completed=1,
                understanding_score=100.0,
                practice_score=85.0,
                check_score=80.0,
            )
            record_study_streak_activity(user_id=demo_uid, minutes=14, xp=35)
            if len(sample_topics) > 1:
                update_reading_progress(demo_uid, sample_topics[1]["id"], level="beginner")

        if not has_quiz and quiz_topic_row and quiz_q_rows:
            q_sess_id = f"demo_q_{uuid.uuid4().hex[:8]}"
            create_quiz_session(
                session_id=q_sess_id,
                user_id=demo_uid,
                topic_id=quiz_topic_row["id"],
                quiz_type="topic",
                difficulty="Intermediate",
                question_ids=quiz_q_rows,
            )
            complete_quiz_session_record(
                session_id=q_sess_id,
                user_id=demo_uid,
                score=4,
                total_questions=len(quiz_q_rows),
                accuracy=80.0,
                time_spent_seconds=95,
                xp_earned=50,
                result_summary={
                    "xp_earned": 50,
                    "time_spent_seconds": 95,
                    "strong_concepts": [{"concept_name": quiz_topic_row["title"], "accuracy": 80.0}],
                    "weak_concepts": [],
                },
            )
    except Exception as exc:
        logger.warning("Demo learning progress seed notice: %s", exc)

    return demo_user


def authenticate_demo_user() -> dict:
    """
    Seed (if needed) and authenticate the demo user via the standard credential verifier.
    Returns the sanitized user dict on success.
    """
    ensure_demo_account_seeded()
    verified = verify_user_credentials(Config.DEMO_USER_EMAIL, Config.DEMO_USER_PASSWORD)
    if not verified:
        raise RuntimeError("Demo user verification failed unexpectedly.")
    return verified
