"""
Universal Quiz Center Service Orchestrator for ResumeAI (Milestone 4).
Connects Quiz routes, adaptive selection, evaluation engine, weak-concept detection,
and cross-system bridges to Study Center and Practice Center.
"""

import uuid
from datetime import datetime, timezone, date
from typing import Optional, Dict, Any, List, Set
from database.quiz_db import (
    init_quiz_tables,
    get_all_quiz_topics,
    get_quiz_topic_by_id_or_slug,
    get_questions_for_topic,
    get_quiz_question_by_id,
    get_all_quiz_questions,
    get_user_attempted_question_ids,
    create_quiz_session,
    get_quiz_session,
    record_quiz_attempt,
    get_attempts_for_session,
    complete_quiz_session_record,
    update_concept_performance,
    get_user_concept_performance,
    get_weak_concepts_for_user,
    get_strong_concepts_for_user,
    get_daily_quiz_record,
    record_daily_quiz_completion,
    get_user_quiz_history,
    QUIZ_DOMAINS,
    CATEGORY_ALIASES,
    TOPIC_ALIASES
)
from services.quiz_center.seed_quizzes import seed_quiz_catalog_if_empty
from services.quiz_center.evaluation_engine import evaluate_quiz_answer
from services.quiz_center.adaptive_engine import (
    determine_adaptive_difficulty,
    select_quiz_questions
)
from services.quiz_center.concept_engine import analyze_session_concept_breakdown
from services.quiz_center.recommendation_engine import get_quiz_recommendations_for_user
from database.db import get_db_connection


def init_quiz_center():
    """Ensure database tables and initial seed question catalog are provisioned."""
    conn = get_db_connection()
    try:
        init_quiz_tables(conn)
    finally:
        conn.close()
    seed_quiz_catalog_if_empty()
    from services.quiz_center.comprehensive_quiz_bank import seed_comprehensive_quiz_bank_if_needed
    seed_comprehensive_quiz_bank_if_needed()


def enrich_topics_with_metrics(topics: List[Dict[str, Any]], user_id: str) -> List[Dict[str, Any]]:
    """Enrich quiz topic dictionaries with user empirical accuracy and concept counts."""
    all_perf = get_user_concept_performance(user_id)
    perf_by_topic: Dict[str, List[Dict[str, Any]]] = {}
    for p in all_perf:
        top_id = p.get('topic_id')
        if top_id:
            perf_by_topic.setdefault(top_id, []).append(p)

    enriched_topics = []
    for t in topics:
        td = t.copy()
        t_perf = perf_by_topic.get(t['id'], [])
        if t_perf:
            avg_acc = round(sum(p['accuracy'] for p in t_perf) / len(t_perf), 1)
            td['user_accuracy'] = avg_acc
            td['tested_concepts_count'] = len(t_perf)
        else:
            td['user_accuracy'] = None
            td['tested_concepts_count'] = 0
        enriched_topics.append(td)
    return enriched_topics


def resolve_category_name(raw: Optional[str]) -> Optional[str]:
    """Resolve a raw category/domain string to canonical Title-Case domain name."""
    if not raw or not isinstance(raw, str):
        return None
    cleaned = raw.strip()
    if not cleaned:
        return None
    lower_c = cleaned.lower()
    if lower_c in CATEGORY_ALIASES:
        return CATEGORY_ALIASES[lower_c]
    for d in QUIZ_DOMAINS:
        if d.lower() == lower_c:
            return d
    return None


def resolve_quiz_entity(identifier: Optional[str]) -> Dict[str, Any]:
    """
    Safely resolves any raw identifier or user input into either:
    1. A Category entity (if input matches a known domain, e.g. 'Programming', 'Data Science')
    2. A Topic entity (if input matches a concrete quiz topic by ID, slug, or alias, e.g. 'Python', 'SQL')
    3. An Unknown entity (if no match is found, e.g. 'XYZ123')
    """
    if not identifier or not isinstance(identifier, str):
        return {
            "type": "unknown",
            "is_category": False,
            "is_topic": False,
            "identifier": ""
        }

    clean_id = identifier.strip()
    if not clean_id:
        return {
            "type": "unknown",
            "is_category": False,
            "is_topic": False,
            "identifier": ""
        }

    # 1. Check if it's a known parent Category / Domain
    canonical_cat = resolve_category_name(clean_id)
    if canonical_cat:
        child_topics = get_all_quiz_topics(domain=canonical_cat)
        return {
            "type": "category",
            "is_category": True,
            "is_topic": False,
            "category": canonical_cat,
            "topics": child_topics
        }

    # 2. Check if it's a concrete quiz topic (by canonical ID, slug, or alias)
    topic = get_quiz_topic_by_id_or_slug(clean_id)
    if topic:
        return {
            "type": "topic",
            "is_category": False,
            "is_topic": True,
            "topic": topic
        }

    # 3. Unknown input
    return {
        "type": "unknown",
        "is_category": False,
        "is_topic": False,
        "identifier": clean_id
    }


def get_quiz_home_data(user_id: str, submission_id: Optional[str] = None) -> Dict[str, Any]:
    """Retrieve full dashboard payload for Quiz Center hub."""
    init_quiz_center()
    all_topics = get_all_quiz_topics()
    recs = get_quiz_recommendations_for_user(user_id, submission_id)
    daily_record = get_daily_quiz_record(user_id)
    weak_concepts = get_weak_concepts_for_user(user_id, threshold=60.0)
    strong_concepts = get_strong_concepts_for_user(user_id, threshold=80.0)
    history = get_user_quiz_history(user_id, limit=5)

    enriched_topics = enrich_topics_with_metrics(all_topics, user_id)

    # Calculate overall quiz stats
    total_quizzes_taken = len(get_user_quiz_history(user_id, limit=100))
    avg_quiz_score = 0.0
    if history:
        avg_quiz_score = round(sum(h.get('accuracy', 0.0) for h in history) / len(history), 1)

    return {
        'all_topics': enriched_topics,
        'recommendations': recs,
        'daily_quiz': {
            'completed': bool(daily_record and daily_record.get('completed')),
            'date': date.today().isoformat(),
            'score': daily_record.get('score', 0) if daily_record else 0,
            'total_questions': daily_record.get('total_questions', 0) if daily_record else 0,
            'session_id': daily_record.get('session_id') if daily_record else None
        },
        'weak_concepts': weak_concepts,
        'strong_concepts': strong_concepts,
        'recent_history': history,
        'overall_stats': {
            'total_quizzes': total_quizzes_taken,
            'average_accuracy': avg_quiz_score,
            'mastered_concepts': len(strong_concepts),
            'needs_review_count': len(weak_concepts)
        }
    }


def get_topic_quiz_overview(topic_id_or_slug: str, user_id: str) -> Optional[Dict[str, Any]]:
    """Retrieve topic diagnostic details, concepts tested, and difficulty tier recommendation."""
    init_quiz_center()
    topic = get_quiz_topic_by_id_or_slug(topic_id_or_slug)
    if not topic:
        return None

    # Available questions count
    questions = get_questions_for_topic(topic['id'])
    concepts = {}
    for q in questions:
        cid = q['concept_id']
        concepts[cid] = q['concept_name']

    # User's empirical performance on this topic
    perf = get_user_concept_performance(user_id, topic_id=topic['id'])
    avg_accuracy = None
    if perf:
        avg_accuracy = round(sum(p['accuracy'] for p in perf) / len(perf), 1)

    suggested_difficulty = determine_adaptive_difficulty(avg_accuracy)

    return {
        'topic': topic,
        'total_available_questions': len(questions),
        'concepts': [{'id': cid, 'name': name} for cid, name in concepts.items()],
        'user_accuracy': avg_accuracy,
        'user_performance': perf,
        'suggested_difficulty': suggested_difficulty
    }


def start_quiz_session(
    user_id: str,
    topic_id_or_slug: Optional[str] = None,
    quiz_type: str = 'topic',
    difficulty: str = 'Adaptive',
    question_count: int = 5
) -> Optional[Dict[str, Any]]:
    """
    Initialize a new server-persisted quiz session with deterministic adaptive question selection.
    Supports:
    - topic quizzes (e.g. Python OOP, SQL Joins)
    - mixed quizzes (multiple core domains)
    - daily quizzes (today's curated assessment)
    - retest quizzes (targeted re-evaluation of weak concepts)
    """
    init_quiz_center()
    target_topic: Optional[Dict[str, Any]] = None

    if quiz_type == 'topic':
        if not topic_id_or_slug or topic_id_or_slug == 'mixed' or resolve_category_name(topic_id_or_slug):
            return None
        target_topic = get_quiz_topic_by_id_or_slug(topic_id_or_slug)
        if not target_topic:
            return None
        candidate_pool = get_questions_for_topic(target_topic['id'])
    elif topic_id_or_slug and topic_id_or_slug != 'mixed':
        target_topic = get_quiz_topic_by_id_or_slug(topic_id_or_slug)
        if not target_topic:
            return None
        candidate_pool = get_questions_for_topic(target_topic['id'])
    else:
        # Mixed or Daily Quiz draws across topics
        candidate_pool = get_all_quiz_questions()

    if not candidate_pool:
        return None

    # Gather user's history for adaptive prioritization
    attempted_qids = set(get_user_attempted_question_ids(user_id))
    
    # Calculate user past accuracy for adaptive difficulty selection
    all_perf = get_user_concept_performance(user_id)
    past_acc = round(sum(p['accuracy'] for p in all_perf) / len(all_perf), 1) if all_perf else None
    resolved_difficulty = determine_adaptive_difficulty(past_acc, requested_difficulty=difficulty)

    # Identify user's weak concept IDs
    weak_concepts = get_weak_concepts_for_user(user_id, threshold=60.0)
    weak_concept_ids = {w['concept_id'] for w in weak_concepts}

    # Identify previously missed questions
    missed_qids: Set[str] = set()
    history = get_user_quiz_history(user_id, limit=20)
    for h in history:
        for att in h.get('result_summary', {}).get('attempts', []):
            if not att.get('is_correct'):
                missed_qids.add(att.get('question_id'))

    # Select questions
    selected_questions, bank_status = select_quiz_questions(
        candidate_questions=candidate_pool,
        attempted_question_ids=attempted_qids,
        missed_question_ids=missed_qids,
        weak_concept_ids=weak_concept_ids,
        target_difficulty=resolved_difficulty,
        count=question_count
    )

    if not selected_questions:
        # Fallback: take any available question
        selected_questions = candidate_pool[:question_count]

    session_id = f"qzs_{uuid.uuid4().hex[:12]}"
    question_ids = [q['id'] for q in selected_questions]

    topic_id_val = target_topic['id'] if target_topic else 'mixed'
    session_data = create_quiz_session(
        session_id=session_id,
        user_id=user_id,
        topic_id=topic_id_val,
        quiz_type=quiz_type,
        difficulty=resolved_difficulty,
        question_ids=question_ids
    )

    session_data['topic_title'] = target_topic['title'] if target_topic else 'Universal Mixed Assessment'
    session_data['bank_status'] = bank_status
    return session_data


def get_session_state(session_id: str, user_id: str) -> Optional[Dict[str, Any]]:
    """Retrieve active session state and current active question without answer leakage."""
    session = get_quiz_session(session_id, user_id=user_id)
    if not session:
        return None

    topic_title = "Universal Mixed Assessment"
    topic_slug = "mixed"
    if session.get('topic_id') and session['topic_id'] != 'mixed':
        top = get_quiz_topic_by_id_or_slug(session['topic_id'])
        if top:
            topic_title = top['title']
            topic_slug = top['slug']

    curr_idx = session.get('current_question_index', 0)
    total_q = session.get('total_questions', len(session['question_ids']))
    question_ids = session['question_ids']

    is_completed = session.get('status') == 'completed' or curr_idx >= total_q

    current_question = None
    if not is_completed and curr_idx < len(question_ids):
        qid = question_ids[curr_idx]
        q_data = get_quiz_question_by_id(qid)
        if q_data:
            # Strip answer keys before sending to runner
            current_question = {
                'id': q_data['id'],
                'topic_id': q_data['topic_id'],
                'concept_id': q_data['concept_id'],
                'concept_name': q_data['concept_name'],
                'question_type': q_data['question_type'],
                'difficulty': q_data['difficulty'],
                'question_text': q_data['question_text'],
                'code_snippet': q_data.get('code_snippet'),
                'options': q_data.get('options', []),
                'learning_objective': q_data.get('learning_objective', '')
            }

    return {
        'session_id': session['id'],
        'user_id': session['user_id'],
        'topic_id': session.get('topic_id'),
        'topic_title': topic_title,
        'topic_slug': topic_slug,
        'quiz_type': session.get('quiz_type', 'topic'),
        'difficulty': session.get('difficulty', 'Application'),
        'status': session.get('status', 'in_progress'),
        'total_questions': total_q,
        'current_index': curr_idx,
        'score': session.get('score', 0),
        'accuracy': session.get('accuracy', 0.0),
        'current_question': current_question,
        'is_completed': is_completed,
        'result_summary': session.get('result_summary', {})
    }


def submit_quiz_answer(
    session_id: str,
    user_id: str,
    question_id: str,
    user_answer: Any,
    time_spent: int = 15
) -> Dict[str, Any]:
    """Evaluate an answer, record attempt, update concept performance, and advance session."""
    session = get_quiz_session(session_id, user_id=user_id)
    if not session:
        return {'success': False, 'error': 'Quiz session not found'}

    if session.get('status') == 'completed':
        return {'success': False, 'error': 'Quiz session is already completed'}

    question = get_quiz_question_by_id(question_id)
    if not question:
        return {'success': False, 'error': 'Question not found'}

    # Evaluate answer deterministically with rich concept feedback
    is_correct, feedback = evaluate_quiz_answer(
        question_type=question['question_type'],
        user_answer=user_answer,
        correct_answer=question['correct_answer'],
        explanation=question['explanation'],
        concept_name=question['concept_name'],
        learning_objective=question.get('learning_objective', '')
    )

    # Persist attempt
    attempt_id = f"qza_{uuid.uuid4().hex[:12]}"
    record_quiz_attempt(
        attempt_id=attempt_id,
        session_id=session_id,
        user_id=user_id,
        question_id=question_id,
        topic_id=question['topic_id'],
        concept_id=question['concept_id'],
        concept_name=question['concept_name'],
        user_answer=user_answer,
        is_correct=is_correct,
        time_spent=time_spent,
        feedback_text=feedback
    )

    # Update long-term concept performance
    update_concept_performance(
        user_id=user_id,
        topic_id=question['topic_id'],
        concept_id=question['concept_id'],
        concept_name=question['concept_name'],
        is_correct=is_correct
    )

    # Check if this was the last question
    curr_idx = session.get('current_question_index', 0) + 1
    total_q = session.get('total_questions', len(session['question_ids']))
    is_last = curr_idx >= total_q

    updated_score = session.get('score', 0) + (1 if is_correct else 0)

    return {
        'success': True,
        'is_correct': is_correct,
        'feedback': feedback,
        'explanation': question['explanation'],
        'correct_answer': question['correct_answer'],
        'updated_score': updated_score,
        'next_question_index': curr_idx,
        'is_last_question': is_last
    }


def complete_quiz_and_record_results(session_id: str, user_id: str) -> Dict[str, Any]:
    """Finalize quiz session, calculate final score and accuracy, and generate weak/strong concept report."""
    session = get_quiz_session(session_id, user_id=user_id)
    if not session:
        return {'success': False, 'error': 'Quiz session not found'}

    attempts = get_attempts_for_session(session_id)
    total_questions = len(attempts) if attempts else session.get('total_questions', 1)
    score = sum(1 for a in attempts if a['is_correct'])
    accuracy = round((score / total_questions) * 100.0, 1) if total_questions > 0 else 0.0

    total_time = sum(a.get('time_spent_seconds', 0) for a in attempts)
    xp_earned = (score * 20) + 50  # 20 XP per correct + 50 completion bonus

    # Analyze concepts tested in this session
    concept_breakdown = analyze_session_concept_breakdown(attempts, user_id)

    result_summary = {
        'session_id': session_id,
        'score': score,
        'total_questions': total_questions,
        'accuracy': accuracy,
        'time_spent_seconds': total_time,
        'xp_earned': xp_earned,
        'strong_concepts': concept_breakdown['strong_concepts'],
        'weak_concepts': concept_breakdown['weak_concepts'],
        'neutral_concepts': concept_breakdown['neutral_concepts'],
        'attempts': [
            {
                'question_id': a['question_id'],
                'concept_name': a['concept_name'],
                'is_correct': a['is_correct'],
                'feedback': a['feedback_text']
            }
            for a in attempts
        ]
    }

    # Save to database
    complete_quiz_session_record(
        session_id=session_id,
        user_id=user_id,
        score=score,
        total_questions=total_questions,
        accuracy=accuracy,
        time_spent_seconds=total_time,
        xp_earned=xp_earned,
        result_summary=result_summary
    )

    # If this was a Daily Quiz, record daily completion
    if session.get('quiz_type') == 'daily':
        record_daily_quiz_completion(
            user_id=user_id,
            session_id=session_id,
            score=score,
            total_questions=total_questions
        )

    return {
        'success': True,
        'session_id': session_id,
        'score': score,
        'total_questions': total_questions,
        'accuracy': accuracy,
        'time_spent_seconds': total_time,
        'xp_earned': xp_earned,
        'result_summary': result_summary
    }
