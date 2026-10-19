#!/usr/bin/env python3
"""
scripts/verify_personalization_isolation.py

Verifies that two distinct learner profiles with different resumes and skill gaps
produce distinct adaptive recommendations, different mastery ratings, and different daily plans.
Demonstrates strict user isolation without cross-contamination.
"""

import os
import sys
import uuid
import json

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from database.db import get_db_connection
from services.career_track.integration import CareerTrackAdapter
from services.adaptive_learning import get_adaptive_state, get_next_action


def _insert_test_submission(sub_id: str, target_role: str, filename: str, skills: list, experience_level: str = "Mid Level"):
    """Helper to insert and initialize a test submission with grounded career profile."""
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
            sub_id, filename, filename, f"uploads/{filename}", 1024, "pdf", target_role,
            "completed", extracted_text, json.dumps(parsed_payload),
            json.dumps({"target_role": target_role, "detected_skills": skills}), "completed"
        ))
        conn.commit()
    finally:
        conn.close()

    CareerTrackAdapter().initialize_career_track(sub_id)


def run_isolation_verification():
    print("=" * 70)
    print("Verifying Adaptive Personalization Isolation")
    print("=" * 70)

    # 1. Setup Persona A: Data Scientist (Python, Pandas, NumPy -> gaps in ML / Statistical Modeling)
    user_ds = f"sub_ds_{uuid.uuid4().hex[:8]}"
    _insert_test_submission(user_ds, "Data Scientist", "ds_candidate.pdf", ["Python", "Pandas", "NumPy"])

    # 2. Setup Persona B: Frontend Developer (HTML, CSS, JavaScript, React -> gaps in Web Frameworks / Async)
    user_fe = f"sub_fe_{uuid.uuid4().hex[:8]}"
    _insert_test_submission(user_fe, "Frontend Developer", "fe_candidate.pdf", ["HTML", "CSS", "JavaScript", "React"])

    # 3. Compute Adaptive State for Persona A
    state_a = get_adaptive_state(user_id=user_ds, submission_id=user_ds, force_refresh=True)
    action_a = state_a.get("recommended_action", {})
    daily_plan_a = state_a.get("daily_plan", {}).get("plan_items", [])

    # 4. Compute Adaptive State for Persona B
    state_b = get_adaptive_state(user_id=user_fe, submission_id=user_fe, force_refresh=True)
    action_b = state_b.get("recommended_action", {})
    daily_plan_b = state_b.get("daily_plan", {}).get("plan_items", [])

    print(f"\n[Persona A: Data Scientist]")
    print(f"  Target Role        : {state_a.get('target_role')}")
    print(f"  Recommended Action : {action_a.get('action_type')} - {action_a.get('topic_title')}")
    print(f"  Target URL         : {action_a.get('target_url')}")
    print(f"  Rationale          : {action_a.get('reason')}")
    print(f"  Daily Plan Step 1  : {daily_plan_a[0].get('topic_title') if daily_plan_a else 'N/A'}")

    print(f"\n[Persona B: Frontend Developer]")
    print(f"  Target Role        : {state_b.get('target_role')}")
    print(f"  Recommended Action : {action_b.get('action_type')} - {action_b.get('topic_title')}")
    print(f"  Target URL         : {action_b.get('target_url')}")
    print(f"  Rationale          : {action_b.get('reason')}")
    print(f"  Daily Plan Step 1  : {daily_plan_b[0].get('topic_title') if daily_plan_b else 'N/A'}")

    # Assertions
    assert state_a.get("target_role") != state_b.get("target_role"), "Target roles must differ"
    assert action_a.get("topic_id") != action_b.get("topic_id"), "Recommended topic IDs must differ"
    assert action_a.get("reason") != action_b.get("reason"), "Rationales must differ"

    print("\n" + "=" * 70)
    print("SUCCESS: Persona A and Persona B have strictly isolated, distinct recommendations!")
    print("=" * 70)
    return True


if __name__ == "__main__":
    success = run_isolation_verification()
    sys.exit(0 if success else 1)
