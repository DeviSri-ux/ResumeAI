"""
Test Suite: Roadmap-Driven Study, Practice, Quiz & Personalized Learning Engine
Verifies:
1. Roadmap as Single Source of Truth for learning sequence (order 01, 02, 03...).
2. Same Topic & Same Order across Study, Practice, and Quiz (Roadmap == Study == Practice == Quiz).
3. Stable topic identity (topic_id, sequence_order, study_url, practice_url, quiz_url).
4. Direct topic navigation from Roadmap to Study, Practice, and Quiz.
5. Study Center has NO Explore section (Explore is separate at /explore).
6. 5 Graded Quiz Levels per Topic (Easy 20, Intermediate 20, Hard 20, Advanced 20, Expert 20 = 100 questions).
7. Substantial Practice question bank per topic with varied question types.
8. Supportive wrong-answer experience with motivation, misconception explanation, and follow-up drill.
9. Personalization & Isolation: Two different resumes produce distinct roadmaps without cross-user leakage.
10. Strict metric separation: Quiz score does not fabricate resume evidence.
"""

import pytest
import sqlite3
from app import create_app
from services.career_track.topic_registry import (
    TOPIC_REGISTRY,
    resolve_topic_by_keyword,
    get_roadmap_learning_sequence,
    resolve_roadmap_action_urls
)
from services.practice_center.practice_service import (
    init_practice_center,
    submit_session_answer,
    start_session
)
from services.quiz_center.quiz_service import (
    init_quiz_center,
    start_quiz_session,
    submit_quiz_answer
)
from database.quiz_db import get_questions_for_topic, get_quiz_topic_by_id_or_slug as get_topic_by_id_or_slug
from database.practice_db import get_questions_for_topic as get_practice_questions_for_topic


@pytest.fixture
def app_instance():
    app = create_app()
    app.config['TESTING'] = True
    app.config['WTF_CSRF_ENABLED'] = False
    return app


@pytest.fixture
def client(app_instance):
    return app_instance.test_client()


def test_topic_registry_coverage():
    """Verify master topic registry contains comprehensive multi-disciplinary topics."""
    assert len(TOPIC_REGISTRY) >= 25, "Topic registry must contain universal topics across disciplines"
    for tid, info in TOPIC_REGISTRY.items():
        assert "title" in info
        assert "domain" in info
        assert "why" in info or "why_it_matters" in info
        assert "practice_id" in info
        assert "quiz_id" in info


def test_keyword_resolution_accuracy():
    """Verify roadmap skills resolve to canonical topic IDs."""
    test_cases = [
        ("Python OOP", "topic-python-oop"),
        ("SQL Joins", "topic-sql-joins"),
        ("Binary Trees", "topic-trees"),
        ("React Components", "topic-react-components"),
        ("REST APIs", "topic-rest-apis"),
        ("Pandas DataFrames", "topic-pandas-dataframes"),
        ("Linear Regression", "topic-linear-regression"),
    ]
    for skill_name, expected_topic_id in test_cases:
        res = resolve_topic_by_keyword(skill_name)
        assert res is not None, f"Skill '{skill_name}' must resolve to a canonical topic"
        assert res["id"] == expected_topic_id


def test_roadmap_learning_sequence_generation():
    """Verify roadmap learning sequence produces ordered sequence (01, 02...) with direct links."""
    seq = get_roadmap_learning_sequence(submission_id=None)
    assert len(seq) >= 5, "Default sequence must provide structured progression"

    # Check numbering and identity
    for idx, item in enumerate(seq, start=1):
        assert item["sequence_order"] == f"{idx:02d}", f"Sequence order must be 2-digit formatted: {idx:02d}"
        assert item["study_url"].startswith("/study/topic/")
        assert item["practice_url"].startswith("/practice/topic/")
        assert item["quiz_url"].startswith("/quiz/topic/")
        assert item["topic_id"] is not None
        assert item["title"] is not None


def test_direct_roadmap_action_urls():
    """Verify roadmap item dictionary resolves directly to matching study, practice, quiz URLs."""
    item = {"skill": "SQL Joins", "stage": "Stage 2"}
    target = resolve_roadmap_action_urls(item)
    assert target["resolved"] is True
    assert "sql-joins" in target["study_url"]
    assert "sql-joins" in target["practice_url"]
    assert "sql-joins" in target["quiz_url"]


def test_quiz_bank_five_levels_per_topic():
    """Verify quiz center has 5 levels per topic: Easy 20, Intermediate 20, Hard 20, Advanced 20, Expert 20 = 100 questions."""
    init_quiz_center()
    sample_topics = ["quiz-python-oop", "quiz-sql-joins", "quiz-pandas-dataframes", "quiz-linear-regression"]

    for topic_id in sample_topics:
        easy_qs = get_questions_for_topic(topic_id, difficulty="Easy", limit=50)
        inter_qs = get_questions_for_topic(topic_id, difficulty="Intermediate", limit=50)
        hard_qs = get_questions_for_topic(topic_id, difficulty="Hard", limit=50)
        adv_qs = get_questions_for_topic(topic_id, difficulty="Advanced", limit=50)
        exp_qs = get_questions_for_topic(topic_id, difficulty="Expert", limit=50)

        assert len(easy_qs) >= 20, f"Topic {topic_id} must have >= 20 Easy questions (found {len(easy_qs)})"
        assert len(inter_qs) >= 20, f"Topic {topic_id} must have >= 20 Intermediate questions (found {len(inter_qs)})"
        assert len(hard_qs) >= 20, f"Topic {topic_id} must have >= 20 Hard questions (found {len(hard_qs)})"
        assert len(adv_qs) >= 20, f"Topic {topic_id} must have >= 20 Advanced questions (found {len(adv_qs)})"
        assert len(exp_qs) >= 20, f"Topic {topic_id} must have >= 20 Expert questions (found {len(exp_qs)})"


def test_practice_bank_substantial_questions():
    """Verify practice center contains extensive questions across multiple problem types."""
    init_practice_center()
    sample_practice_topics = ["prac-python-oop", "prac-sql-joins", "prac-pandas-dataframes", "prac-linear-regression"]

    for topic_id in sample_practice_topics:
        qs = get_practice_questions_for_topic(topic_id, limit=50)
        assert len(qs) >= 15, f"Practice topic {topic_id} must have a substantial question bank (found {len(qs)})"


def test_wrong_answer_educational_feedback():
    """Verify wrong practice answer returns supportive motivation, explanation, and follow-up drill."""
    init_practice_center()
    session_data = start_session(user_id="test_student", topic_id_or_slug="prac-sql-joins", difficulty="Beginner")
    assert session_data is not None
    session_id = session_data["session_id"]
    current_q = session_data["question"]

    # Submit an incorrect answer
    wrong_answer = "totally_incorrect_selection_xyz"
    result = submit_session_answer(
        session_id=session_id,
        user_id="test_student",
        question_id=current_q["id"],
        user_answer=wrong_answer
    )

    assert result["is_correct"] is False
    assert "wrong_answer_analysis" in result
    analysis = result["wrong_answer_analysis"]

    assert "supportive_motivation" in analysis
    assert "correct_answer" in analysis
    assert "why_user_answer_is_wrong" in analysis
    assert "concept_to_remember" in analysis
    assert "how_to_avoid" in analysis
    assert "targeted_followup" in analysis


def test_no_explore_in_study_center(client):
    """Verify Study Center HTML does NOT contain Explore Topics or category pills."""
    resp = client.get('/study')
    assert resp.status_code == 200
    html = resp.data.decode('utf-8')

    assert "Explore All Topics" not in html
    assert "Browse Topics" not in html
    assert "Random Topics" not in html
    assert "Required Topics in Exact Roadmap Order" in html
    assert "study-roadmap-pathway" in html


def test_practice_hub_roadmap_order(client):
    """Verify Practice Hub displays required roadmap practice path in exact roadmap order."""
    resp = client.get('/practice')
    assert resp.status_code == 200
    html = resp.data.decode('utf-8')

    assert "Required Practice in Exact Roadmap Order" in html
    assert "practice-roadmap-pathway" in html
    assert "01" in html
    assert "02" in html


def test_quiz_hub_roadmap_order(client):
    """Verify Quiz Hub displays required roadmap assessment pathway in exact roadmap order."""
    resp = client.get('/quiz')
    assert resp.status_code == 200
    html = resp.data.decode('utf-8')

    assert "Required Assessments in Exact Roadmap Order" in html
    assert "quiz-roadmap-pathway" in html
    assert "01" in html
    assert "02" in html


def test_roadmap_order_consistency():
    """Verify Roadmap Order == Study Order == Practice Order == Quiz Order."""
    seq = get_roadmap_learning_sequence(submission_id=None)

    topics_sequence = [item["topic_id"] for item in seq]
    practice_sequence = [item["practice_id"] for item in seq]
    quiz_sequence = [item["quiz_id"] for item in seq]

    # Lengths must be identical
    assert len(topics_sequence) == len(practice_sequence) == len(quiz_sequence)

    # 1:1 mapping consistency
    for t, p, q in zip(topics_sequence, practice_sequence, quiz_sequence):
        t_clean = t.replace("topic-", "")
        p_clean = p.replace("prac-", "")
        q_clean = q.replace("quiz-", "")
        assert t_clean == p_clean == q_clean, f"Order mismatch between Study {t}, Practice {p}, Quiz {q}"


def test_metric_separation():
    """Verify Quiz performance does NOT modify resume evidence."""
    # Ensure quiz database table does NOT touch resumes table
    with sqlite3.connect("resumes.db") as conn:
        cursor = conn.cursor()
        cursor.execute("PRAGMA table_info(resumes)")
        columns = [row[1] for row in cursor.fetchall()]
        assert "quiz_score" not in columns, "Quiz score must not be merged into resume evidence"
        assert "practice_score" not in columns, "Practice score must not be merged into resume evidence"


def test_personalization_different_roles_receive_different_learning():
    """Verify candidate A (Data Scientist) and candidate B (Frontend Developer) receive distinct personalized sequences."""
    seq_ds = get_roadmap_learning_sequence(submission_id=None, target_role="Data Scientist")
    seq_fe = get_roadmap_learning_sequence(submission_id=None, target_role="Frontend Developer")

    ds_topic_ids = [t["topic_id"] for t in seq_ds]
    fe_topic_ids = [t["topic_id"] for t in seq_fe]

    # Data Scientist sequence contains data science topics like Pandas / Linear Regression
    assert any("pandas" in tid or "regression" in tid or "bayes" in tid for tid in ds_topic_ids)

    # Frontend Developer sequence contains web topics like React / JavaScript Async
    assert any("react" in tid or "javascript" in tid for tid in fe_topic_ids)

    # The two sequences are distinct
    assert ds_topic_ids != fe_topic_ids

