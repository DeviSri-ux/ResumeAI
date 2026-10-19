"""
Practice Service Coordinator for ResumeAI (Milestone 3).
High-level service coordinating database operations, evaluation,
recommendations, mastery calculation, streaks, and achievements.
"""

import uuid
from typing import Dict, Any, List, Optional
from database.practice_db import (
    get_all_practice_topics,
    get_practice_topic_by_id,
    get_questions_for_topic,
    get_question_by_id,
    create_practice_session,
    get_practice_session,
    update_practice_session_progress,
    complete_practice_session,
    save_practice_attempt,
    get_attempts_for_session,
    get_user_topic_progress,
    update_user_topic_mastery,
    get_or_create_daily_summary,
    update_daily_summary_activity,
    get_user_weekly_activity,
    get_user_streak_info,
    get_recent_practice_sessions,
    unlock_achievement_if_new,
    get_user_achievements
)
from services.practice_center.seed_questions import seed_practice_catalog_if_empty
from services.practice_center.evaluation_engine import evaluate_answer
from services.practice_center.encouragement_engine import (
    get_session_encouragement,
    get_completion_encouragement
)
from services.practice_center.mastery_engine import detect_real_improvement
from services.practice_center.recommendation_engine import get_practice_recommendations_for_user


def init_practice_center():
    """Seed catalog non-destructively on startup."""
    seed_practice_catalog_if_empty()
    from services.practice_center.comprehensive_practice_bank import seed_comprehensive_practice_bank_if_needed
    seed_comprehensive_practice_bank_if_needed()


def get_practice_home_data(user_id: str, submission_id: Optional[str] = None) -> Dict[str, Any]:
    """
    Assemble the complete home dataset for the /practice dashboard:
    - Daily practice stats & goal progress
    - Current streak and total XP
    - Personalized / Recommended practice
    - Continue Practicing in-progress topics
    - Universal Explore topics catalog
    - Recent practice sessions history
    """
    init_practice_center()

    # 1. Daily Summary & Streak
    daily_summary = get_or_create_daily_summary(user_id)
    streak_info = get_user_streak_info(user_id)
    weekly_activity = get_user_weekly_activity(user_id)

    # 2. Recommendations
    rec_data = get_practice_recommendations_for_user(user_id, submission_id)

    # 3. Explore Topics with User Mastery
    all_topics = get_all_practice_topics()
    for topic in all_topics:
        prog = get_user_topic_progress(user_id, topic['id'])
        topic['user_mastery'] = prog.get('mastery_percentage', 0.0) if prog else 0.0
        topic['user_accuracy'] = prog.get('recent_accuracy', 0.0) if prog else 0.0

    # 4. Continue Practicing (topics started with mastery > 0 and < 100)
    continue_topics = [
        t for t in all_topics
        if 0 < t.get('user_mastery', 0.0) < 100.0
    ]

    # 5. Recent Sessions
    recent_sessions = get_recent_practice_sessions(user_id, limit=5)

    return {
        'user_id': user_id,
        'submission_id': submission_id,
        'daily_summary': daily_summary,
        'streak_info': streak_info,
        'weekly_activity': weekly_activity,
        'recommendations': rec_data,
        'continue_topics': continue_topics,
        'all_topics': all_topics,
        'recent_sessions': recent_sessions
    }


def get_topic_overview(topic_id_or_slug: str, user_id: str) -> Optional[Dict[str, Any]]:
    """Fetch topic details, quick revision content, and user mastery."""
    init_practice_center()
    topic = get_practice_topic_by_id(topic_id_or_slug)
    if not topic:
        return None

    prog = get_user_topic_progress(user_id, topic['id'])
    topic['user_mastery'] = prog.get('mastery_percentage', 0.0) if prog else 0.0
    topic['user_accuracy'] = prog.get('recent_accuracy', 0.0) if prog else 0.0
    topic['total_attempted'] = prog.get('total_exercises_attempted', 0) if prog else 0

    # Question count per difficulty
    b_questions = get_questions_for_topic(topic['id'], difficulty='Beginner', limit=50)
    i_questions = get_questions_for_topic(topic['id'], difficulty='Intermediate', limit=50)
    a_questions = get_questions_for_topic(topic['id'], difficulty='Advanced', limit=50)

    topic['question_counts'] = {
        'Beginner': len(b_questions),
        'Intermediate': len(i_questions),
        'Advanced': len(a_questions),
        'Total': len(b_questions) + len(i_questions) + len(a_questions)
    }

    return topic


def start_session(
    user_id: str,
    topic_id_or_slug: str,
    difficulty: str = "Beginner",
    practice_type: str = "all",
    question_count: int = 5
) -> Optional[Dict[str, Any]]:
    """Initialize a new practice session and return the session ID and first question."""
    init_practice_center()
    topic = get_practice_topic_by_id(topic_id_or_slug)
    if not topic:
        return None

    # Retrieve matching questions
    questions = get_questions_for_topic(
        topic['id'],
        difficulty=difficulty,
        practice_type=practice_type if practice_type != 'all' else None,
        limit=question_count
    )

    # Fallback to any difficulty if none found for chosen tier
    if not questions:
        questions = get_questions_for_topic(topic['id'], limit=question_count)

    if not questions:
        return None

    session_id = f"sess_{uuid.uuid4().hex[:12]}"
    sess = create_practice_session(
        session_id=session_id,
        user_id=user_id,
        topic_id=topic['id'],
        practice_type=practice_type,
        difficulty=difficulty,
        total_questions=len(questions)
    )

    first_q = sanitize_question_for_client(questions[0])

    return {
        'session_id': session_id,
        'topic': topic,
        'difficulty': difficulty,
        'practice_type': practice_type,
        'total_questions': len(questions),
        'current_index': 0,
        'question': first_q
    }


def get_session_state(session_id: str, user_id: str) -> Optional[Dict[str, Any]]:
    """Retrieve current session state and current active question."""
    sess = get_practice_session(session_id)
    if not sess or sess['user_id'] != user_id:
        return None

    topic = get_practice_topic_by_id(sess['topic_id'])
    questions = get_questions_for_topic(
        sess['topic_id'],
        difficulty=sess['difficulty'],
        practice_type=sess['practice_type'] if sess['practice_type'] != 'all' else None,
        limit=sess['total_questions']
    )
    if not questions:
        questions = get_questions_for_topic(sess['topic_id'], limit=sess['total_questions'])

    curr_idx = sess['current_question_index']
    active_q = None
    if curr_idx < len(questions):
        active_q = sanitize_question_for_client(questions[curr_idx])

    attempts = get_attempts_for_session(session_id)

    return {
        'session': sess,
        'topic': topic,
        'active_question': active_q,
        'current_index': curr_idx,
        'is_completed': sess['status'] == 'completed',
        'attempts': attempts
    }


def submit_session_answer(
    session_id: str,
    user_id: str,
    question_id: str,
    user_answer: Any,
    time_spent: int = 10,
    hints_used: int = 0
) -> Dict[str, Any]:
    """Evaluate submitted answer, save attempt, update counters, and return feedback."""
    sess = get_practice_session(session_id)
    if not sess or sess['user_id'] != user_id:
        return {'success': False, 'error': 'Session not found or unauthorized.'}

    question = get_question_by_id(question_id)
    if not question:
        return {'success': False, 'error': 'Question not found.'}

    # Evaluate using the deterministic evaluation engine
    is_correct, feedback = evaluate_answer(
        practice_type=question['practice_type'],
        user_answer=user_answer,
        correct_answer=question['correct_answer'],
        explanation=question['explanation']
    )

    # Save attempt
    attempt_id = f"att_{uuid.uuid4().hex[:12]}"
    save_practice_attempt(
        attempt_id=attempt_id,
        session_id=session_id,
        user_id=user_id,
        question_id=question_id,
        user_answer=user_answer,
        is_correct=is_correct,
        hints_revealed=hints_used,
        time_spent=time_spent,
        feedback_text=feedback
    )

    # Update session counters
    new_correct = sess['correct_count'] + (1 if is_correct else 0)
    new_incorrect = sess['incorrect_count'] + (0 if is_correct else 1)
    new_idx = sess['current_question_index'] + 1
    new_hints = sess['hints_used'] + hints_used
    new_time = sess['time_spent_seconds'] + time_spent

    update_practice_session_progress(
        session_id=session_id,
        current_index=new_idx,
        correct_count=new_correct,
        incorrect_count=new_incorrect,
        skipped_count=sess['skipped_count'],
        hints_used=new_hints,
        time_spent=new_time
    )

    # Contextual encouragement
    encouragement = get_session_encouragement(
        question_index=new_idx,
        total_questions=sess['total_questions'],
        is_correct=is_correct,
        consecutive_correct=new_correct,
        difficulty=question['difficulty']
    )

    # Immediate XP for correct answer (+10 XP)
    xp_gained = 10 if is_correct else 0

    # Educational wrong-answer breakdown according to pedagogical standards
    wrong_answer_analysis = None
    if not is_correct:
        options = question.get('options', [])
        user_str = str(user_answer)
        correct_str = str(question['correct_answer'])
        try:
            u_idx = int(user_answer)
            if 0 <= u_idx < len(options):
                user_str = options[u_idx]
        except Exception:
            pass
        try:
            c_idx = int(question['correct_answer'])
            if 0 <= c_idx < len(options):
                correct_str = options[c_idx]
        except Exception:
            pass

        meta = question.get('metadata') or {}
        if not isinstance(meta, dict):
            try:
                meta = json.loads(meta)
            except Exception:
                meta = {}

        why_wrong = meta.get('why_user_answer_is_wrong') or f"Common pitfall: overlooking key operational invariants in {question.get('concept_name', 'this concept')}."
        concept_to_remember = meta.get('concept_to_remember') or question.get('explanation') or "Review the core definition and verify boundary invariants."
        how_to_avoid = meta.get('how_to_avoid') or "Always double-check assumptions and trace execution step-by-step."
        follow_up = f"Concept Check: In future drills on {question.get('concept_name', 'this topic')}, remember that {concept_to_remember}"

        wrong_answer_analysis = {
            "supportive_motivation": "You're close — this is a common mistake. Let's understand what changed.",
            "user_answer": user_str,
            "correct_answer": correct_str,
            "why_user_answer_is_wrong": why_wrong,
            "concept_to_remember": concept_to_remember,
            "how_to_avoid": how_to_avoid,
            "follow_up_drill": follow_up,
            "targeted_followup": follow_up
        }

    return {
        'success': True,
        'is_correct': is_correct,
        'feedback': feedback,
        'explanation': question['explanation'],
        'encouragement': encouragement,
        'wrong_answer_analysis': wrong_answer_analysis,
        'xp_gained': xp_gained,
        'current_index': new_idx,
        'total_questions': sess['total_questions'],
        'is_last_question': new_idx >= sess['total_questions']
    }


def complete_session_and_record_progress(session_id: str, user_id: str) -> Dict[str, Any]:
    """Wrap up session, compute mastery and improvement, and award completion XP."""
    sess = get_practice_session(session_id)
    if not sess or sess['user_id'] != user_id:
        return {'success': False, 'error': 'Session not found'}

    tot_questions = max(sess['correct_count'] + sess['incorrect_count'], 1)
    accuracy = round((sess['correct_count'] / tot_questions) * 100.0, 1)

    # Calculate completion XP (+25 base completion, + bonus for high accuracy)
    base_xp = 25
    accuracy_bonus = 25 if accuracy >= 80.0 else (10 if accuracy >= 60.0 else 0)
    total_session_xp = base_xp + accuracy_bonus + (sess['correct_count'] * 10)

    # Check previous accuracy before updating mastery
    prev_prog = get_user_topic_progress(user_id, sess['topic_id'])
    prev_acc = prev_prog.get('recent_accuracy') if prev_prog else None

    # Update evidence-based mastery in DB
    updated_prog = update_user_topic_mastery(
        user_id=user_id,
        topic_id=sess['topic_id'],
        session_exercises=tot_questions,
        session_correct=sess['correct_count'],
        session_time_seconds=sess['time_spent_seconds']
    )

    # Detect real improvement
    has_improved, delta, imp_desc = detect_real_improvement(accuracy, prev_acc)

    # Update daily tracking summary
    minutes_spent = max(sess['time_spent_seconds'] // 60, 1)
    daily_stats = update_daily_summary_activity(
        user_id=user_id,
        exercises_done=tot_questions,
        exercises_correct=sess['correct_count'],
        minutes_spent=minutes_spent,
        xp_gained=total_session_xp
    )

    # Mark session completed in DB
    complete_practice_session(session_id, xp_earned=total_session_xp, time_spent=sess['time_spent_seconds'])

    # Check for achievements
    achievements_unlocked = []
    # 1. First practice achievement
    ach_first = unlock_achievement_if_new(
        user_id, 'first_practice', 'First Step Taken',
        'Completed your very first practice session.', 'award', xp_reward=25
    )
    if ach_first:
        achievements_unlocked.append(ach_first)

    # 2. Perfect session
    if accuracy >= 100.0:
        ach_perfect = unlock_achievement_if_new(
            user_id, 'perfect_session', 'Flawless Precision',
            'Completed a practice session with 100% accuracy.', 'star', xp_reward=50
        )
        if ach_perfect:
            achievements_unlocked.append(ach_perfect)

    # 3. Topic Mastered (>80% mastery)
    if updated_prog.get('mastery_percentage', 0.0) >= 80.0:
        ach_master = unlock_achievement_if_new(
            user_id, f"master_{sess['topic_id']}", 'Topic Mastery',
            f"Achieved 80%+ mastery on this topic.", 'shield-check', xp_reward=50
        )
        if ach_master:
            achievements_unlocked.append(ach_master)

    # Celebration messages
    celebration = get_completion_encouragement(accuracy, delta if has_improved else None, tot_questions)

    streak_info = get_user_streak_info(user_id)

    return {
        'success': True,
        'session_id': session_id,
        'total_questions': tot_questions,
        'correct_count': sess['correct_count'],
        'accuracy': accuracy,
        'time_spent_seconds': sess['time_spent_seconds'],
        'xp_earned': total_session_xp,
        'new_mastery': updated_prog.get('mastery_percentage', 0.0),
        'has_improved': has_improved,
        'improvement_delta': delta,
        'improvement_description': imp_desc,
        'celebration': celebration,
        'achievements_unlocked': achievements_unlocked,
        'streak_info': streak_info,
        'daily_goal_completed': bool(daily_stats.get('daily_goal_completed'))
    }


def get_question_hint(question_id: str, hint_level: int = 1) -> Dict[str, Any]:
    """Retrieve progressive hint (level 1, 2, or 3) for a question."""
    q = get_question_by_id(question_id)
    if not q:
        return {'success': False, 'error': 'Question not found'}

    hints = q.get('hints', [])
    if not hints:
        return {
            'success': True,
            'hint_level': hint_level,
            'hint_text': "Review the key concept definition in the quick revision card above."
        }

    # Clamp hint level 1 to len(hints)
    idx = max(0, min(hint_level - 1, len(hints) - 1))
    return {
        'success': True,
        'hint_level': idx + 1,
        'total_hints': len(hints),
        'hint_text': hints[idx]
    }


def sanitize_question_for_client(q: Dict[str, Any]) -> Dict[str, Any]:
    """Strip correct answers and explanations before transmitting to client."""
    return {
        'id': q['id'],
        'topic_id': q['topic_id'],
        'concept_name': q['concept_name'],
        'practice_type': q['practice_type'],
        'difficulty': q['difficulty'],
        'question_text': q['question_text'],
        'code_snippet': q.get('code_snippet'),
        'options': q.get('options', []),
        'total_hints': len(q.get('hints', []))
    }
