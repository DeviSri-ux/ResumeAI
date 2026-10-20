"""
Universal Adaptive Practice Center Routes & REST API Blueprint for ResumeAI (Milestone 3).
Exposes:
- GET  /practice                         (Practice Center Main Hub)
- GET  /practice/topic/<id_or_slug>      (Topic Overview, Quick Revision & Mode Select)
- GET  /practice/session/<session_id>    (Interactive Practice Session Runner)
- GET  /api/practice/home                (Home Dashboard Data API)
- GET  /api/practice/topics              (Topics Catalog API)
- GET  /api/practice/topics/<topic_id>   (Topic Detail API)
- POST /api/practice/session/start       (Create Session API)
- GET  /api/practice/session/<id>        (Get Session State API)
- POST /api/practice/session/<id>/submit (Submit & Evaluate Answer API)
- POST /api/practice/session/<id>/hint   (Progressive Hint API)
- POST /api/practice/session/<id>/complete (Wrap Up & Progress API)
- GET  /api/practice/daily-stats         (Daily Practice Metrics API)
"""

from typing import Optional
from flask import Blueprint, render_template, request, jsonify, session, redirect, url_for
from services.practice_center.practice_service import (
    init_practice_center,
    get_practice_home_data,
    get_topic_overview,
    start_session,
    get_session_state,
    submit_session_answer,
    complete_session_and_record_progress,
    get_question_hint
)
from database.practice_db import (
    get_all_practice_topics,
    get_or_create_daily_summary,
    get_user_streak_info,
    get_user_weekly_activity
)
from services.practice_center.recommendation_engine import get_practice_recommendations_for_user
from services.resume_service import get_submission

practice_bp = Blueprint('practice', __name__)


def _resolve_user_id() -> str:
    """Resolve stable user identifier from session, query param, or submission ID."""
    return session.get('user_id') or request.args.get('id') or session.get('last_submission_id') or 'default_student'


def _resolve_submission_id() -> Optional[str]:
    """Resolve current submission ID if an analyzed resume exists."""
    sub_id = request.args.get('id') or session.get('last_submission_id')
    if sub_id:
        session['last_submission_id'] = sub_id
    return sub_id


# =============================================================================
# HTML Page Views
# =============================================================================

@practice_bp.route('/practice', methods=['GET'])
def practice_hub_view():
    """Render the Universal Adaptive Practice Center Hub."""
    init_practice_center()
    user_id = _resolve_user_id()
    submission_id = _resolve_submission_id()

    home_data = get_practice_home_data(user_id=user_id, submission_id=submission_id)

    # Filter domain if requested
    selected_domain = request.args.get('domain', 'all')
    search_q = request.args.get('q', '').strip()

    if selected_domain != 'all' or search_q:
        home_data['filtered_topics'] = get_all_practice_topics(
            domain=selected_domain if selected_domain != 'all' else None,
            search=search_q if search_q else None
        )
    else:
        home_data['filtered_topics'] = home_data['all_topics']

    home_data['selected_domain'] = selected_domain
    home_data['search_q'] = search_q

    from services.adaptive_learning import get_next_action
    from services.roadmap_learning import get_hub_sequence
    from services.career_track.topic_registry import get_roadmap_learning_sequence
    _shared_sequence = get_roadmap_learning_sequence(submission_id=submission_id, user_id=user_id)
    home_data['adaptive_next'] = get_next_action(user_id, submission_id)
    home_data['roadmap_sequence'] = get_hub_sequence(user_id, submission_id)
    home_data['submission_id'] = submission_id

    return render_template('practice/hub.html', data=home_data)


@practice_bp.route('/practice/topic/<topic_id_or_slug>', methods=['GET'])
def practice_topic_view(topic_id_or_slug: str):
    """Render topic overview with Quick Revision, Mastery stats, and Practice launcher."""
    init_practice_center()
    user_id = _resolve_user_id()
    submission_id = _resolve_submission_id()

    topic = get_topic_overview(topic_id_or_slug, user_id)
    if not topic:
        return render_template(
            'error.html',
            error_code=404,
            error_title="Topic Not Found",
            error_message="The requested practice topic does not exist in our universal catalog."
        ), 404

    return render_template(
        'practice/topic.html',
        topic=topic,
        user_id=user_id,
        submission_id=submission_id
    )


@practice_bp.route('/practice/session/<session_id>', methods=['GET'])
def practice_session_view(session_id: str):
    """Render the interactive practice session runner."""
    user_id = _resolve_user_id()
    state = get_session_state(session_id, user_id)
    if not state:
        return redirect(url_for('practice.practice_hub_view'))

    return render_template('practice/session.html', state=state, user_id=user_id)


# =============================================================================
# REST API Endpoints
# =============================================================================

@practice_bp.route('/api/practice/home', methods=['GET'])
def api_practice_home():
    """Retrieve full practice home JSON payload."""
    user_id = _resolve_user_id()
    submission_id = _resolve_submission_id()
    data = get_practice_home_data(user_id=user_id, submission_id=submission_id)
    return jsonify({'success': True, 'data': data})


@practice_bp.route('/api/practice/topics', methods=['GET'])
def api_practice_topics():
    """List practice topics, optionally filtered by domain or search keyword."""
    domain = request.args.get('domain')
    search = request.args.get('q')
    topics = get_all_practice_topics(domain=domain, search=search)
    return jsonify({'success': True, 'count': len(topics), 'topics': topics})


@practice_bp.route('/api/practice/topics/<topic_id>', methods=['GET'])
def api_practice_topic_detail(topic_id: str):
    """Retrieve topic overview and quick revision details."""
    user_id = _resolve_user_id()
    topic = get_topic_overview(topic_id, user_id)
    if not topic:
        return jsonify({'success': False, 'error': 'Topic not found'}), 404
    return jsonify({'success': True, 'topic': topic})


@practice_bp.route('/api/practice/session/start', methods=['POST'])
def api_practice_session_start():
    """Create and start a new practice session."""
    user_id = _resolve_user_id()
    payload = request.get_json(silent=True) or {}
    topic_id = payload.get('topic_id')
    difficulty = payload.get('difficulty', 'Beginner')
    practice_type = payload.get('practice_type', 'all')
    question_count = int(payload.get('question_count', 5))

    if not topic_id:
        return jsonify({'success': False, 'error': 'topic_id is required'}), 400

    session_info = start_session(
        user_id=user_id,
        topic_id_or_slug=topic_id,
        difficulty=difficulty,
        practice_type=practice_type,
        question_count=question_count
    )

    if not session_info:
        return jsonify({'success': False, 'error': 'Could not initialize session for this topic'}), 400

    return jsonify({'success': True, 'session': session_info})


@practice_bp.route('/api/practice/session/<session_id>', methods=['GET'])
def api_practice_session_state(session_id: str):
    """Retrieve active session state."""
    user_id = _resolve_user_id()
    state = get_session_state(session_id, user_id)
    if not state:
        return jsonify({'success': False, 'error': 'Session not found'}), 404
    return jsonify({'success': True, 'state': state})


@practice_bp.route('/api/practice/session/<session_id>/submit', methods=['POST'])
def api_practice_session_submit(session_id: str):
    """Submit an answer to the current active question."""
    user_id = _resolve_user_id()
    payload = request.get_json(silent=True) or {}
    question_id = payload.get('question_id')
    user_answer = payload.get('user_answer')
    time_spent = int(payload.get('time_spent', 10))
    hints_used = int(payload.get('hints_used', 0))

    if not question_id:
        return jsonify({'success': False, 'error': 'question_id is required'}), 400

    result = submit_session_answer(
        session_id=session_id,
        user_id=user_id,
        question_id=question_id,
        user_answer=user_answer,
        time_spent=time_spent,
        hints_used=hints_used
    )
    return jsonify(result)


@practice_bp.route('/api/practice/session/<session_id>/hint', methods=['POST'])
def api_practice_session_hint(session_id: str):
    """Reveal progressive hint (level 1-3) for a question."""
    payload = request.get_json(silent=True) or {}
    question_id = payload.get('question_id')
    hint_level = int(payload.get('hint_level', 1))

    if not question_id:
        return jsonify({'success': False, 'error': 'question_id is required'}), 400

    hint_data = get_question_hint(question_id, hint_level)
    return jsonify(hint_data)


@practice_bp.route('/api/practice/session/<session_id>/complete', methods=['POST'])
def api_practice_session_complete(session_id: str):
    """Wrap up session, calculate evidence-based mastery, and award completion XP."""
    user_id = _resolve_user_id()
    result = complete_session_and_record_progress(session_id, user_id)
    return jsonify(result)


@practice_bp.route('/api/practice/daily-stats', methods=['GET'])
def api_practice_daily_stats():
    """Retrieve daily summary, weekly streak, and activity data."""
    user_id = _resolve_user_id()
    summary = get_or_create_daily_summary(user_id)
    streak = get_user_streak_info(user_id)
    weekly = get_user_weekly_activity(user_id)
    return jsonify({
        'success': True,
        'daily_summary': summary,
        'streak_info': streak,
        'weekly_activity': weekly
    })


@practice_bp.route('/api/practice/recommendations', methods=['GET'])
def api_practice_recommendations():
    """Retrieve personalized practice recommendations."""
    user_id = _resolve_user_id()
    submission_id = _resolve_submission_id()
    recs = get_practice_recommendations_for_user(user_id, submission_id)
    return jsonify({'success': True, 'recommendations': recs})
