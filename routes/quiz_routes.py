"""
Universal Quiz Center & Adaptive Assessment Routes Blueprint for ResumeAI (Milestone 4).
Exposes:
- GET  /quiz                         (Quiz Center Main Hub)
- GET  /quiz/topic/<id_or_slug>      (Topic Quiz Launch & Concepts Overview)
- GET  /quiz/session/<session_id>    (Interactive Quiz Runner)
- GET  /quiz/result/<session_id>     (Quiz Results, Strong/Weak Concepts & Remediation)
- GET  /quiz/history                 (Historical Quiz Submissions)
- GET  /api/quiz/home                (Home Dashboard Data API)
- GET  /api/quiz/topics              (Quiz Topics Catalog API)
- GET  /api/quiz/topics/<topic_id>   (Topic Detail & Concept API)
- POST /api/quiz/session/start       (Initialize Session API)
- GET  /api/quiz/session/<id>        (Get Session State API)
- POST /api/quiz/session/<id>/submit (Submit & Evaluate Answer API)
- POST /api/quiz/session/<id>/complete (Wrap Up & Calculate Results API)
- GET  /api/quiz/history             (Quiz History API)
- GET  /api/quiz/daily               (Daily Quiz Status & Launcher API)
- GET  /api/quiz/recommendations     (Personalized Recommendations API)
"""

from typing import Optional
from datetime import date
from flask import Blueprint, render_template, request, jsonify, session, redirect, url_for
from services.quiz_center.quiz_service import (
    init_quiz_center,
    get_quiz_home_data,
    get_topic_quiz_overview,
    start_quiz_session,
    get_session_state,
    submit_quiz_answer,
    complete_quiz_and_record_results,
    enrich_topics_with_metrics,
    resolve_category_name,
    resolve_quiz_entity
)
from database.quiz_db import (
    get_all_quiz_topics,
    get_user_quiz_history,
    get_daily_quiz_record
)
from services.quiz_center.recommendation_engine import get_quiz_recommendations_for_user

quiz_bp = Blueprint('quiz', __name__)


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

@quiz_bp.route('/quiz', methods=['GET'])
def quiz_hub_view():
    """Render the Universal Quiz Center Hub."""
    init_quiz_center()
    user_id = _resolve_user_id()
    submission_id = _resolve_submission_id()

    home_data = get_quiz_home_data(user_id=user_id, submission_id=submission_id)

    raw_domain = request.args.get('domain') or request.args.get('category') or 'all'
    raw_domain = raw_domain.strip() if raw_domain else 'all'
    search_q = request.args.get('q', '').strip()

    if raw_domain.lower() != 'all':
        entity = resolve_quiz_entity(raw_domain)
        if entity.get('is_category'):
            selected_domain = entity['category']
            raw_filtered = get_all_quiz_topics(
                domain=selected_domain,
                search=search_q if search_q else None
            )
        elif entity.get('is_topic'):
            selected_domain = entity['topic'].get('domain', 'all')
            raw_filtered = [entity['topic']]
        else:
            selected_domain = raw_domain
            raw_filtered = get_all_quiz_topics(
                domain=selected_domain,
                search=search_q if search_q else None
            )
        home_data['filtered_topics'] = enrich_topics_with_metrics(raw_filtered, user_id)
    elif search_q:
        selected_domain = 'all'
        raw_filtered = get_all_quiz_topics(
            domain=None,
            search=search_q
        )
        home_data['filtered_topics'] = enrich_topics_with_metrics(raw_filtered, user_id)
    else:
        selected_domain = 'all'
        home_data['filtered_topics'] = home_data['all_topics']

    home_data['selected_domain'] = selected_domain
    home_data['search_q'] = search_q
    home_data['submission_id'] = submission_id

    from services.adaptive_learning import get_next_action
    from services.roadmap_learning import get_hub_sequence
    from services.career_track.topic_registry import get_roadmap_learning_sequence
    _shared_sequence = get_roadmap_learning_sequence(submission_id=submission_id, user_id=user_id)
    home_data['adaptive_next'] = get_next_action(user_id, submission_id)
    home_data['roadmap_sequence'] = get_hub_sequence(user_id, submission_id)

    return render_template('quiz/hub.html', data=home_data, active_page='quiz')


@quiz_bp.route('/quiz/topic', methods=['GET'])
@quiz_bp.route('/quiz/topic/<topic_id_or_slug>', methods=['GET'])
def quiz_topic_view(topic_id_or_slug: str = None):
    """Render topic quiz overview with tested concepts, difficulty picker, and launch button,
    or redirect to category hub view if a category was passed."""
    init_quiz_center()
    if not topic_id_or_slug:
        topic_id_or_slug = request.args.get('topic_id_or_slug') or request.args.get('slug') or request.args.get('id')
    if not topic_id_or_slug:
        return redirect(url_for('quiz.quiz_hub_view'))

    user_id = _resolve_user_id()
    submission_id = _resolve_submission_id()

    entity = resolve_quiz_entity(topic_id_or_slug)

    # 1. If it's a category/domain (e.g. Programming, Data Science, Mathematics):
    # Selecting it must NOT attempt to create a quiz session or 404,
    # but instead open the available topics for that category.
    if entity.get('is_category'):
        cat_name = entity.get('category')
        return redirect(url_for('quiz.quiz_hub_view', domain=cat_name))

    # 2. If it's a concrete topic (e.g. quiz-python-oop, python, sql, js):
    if entity.get('is_topic'):
        topic = entity['topic']
        overview = get_topic_quiz_overview(topic['id'], user_id)
        if overview:
            return render_template(
                'quiz/topic.html',
                overview=overview,
                user_id=user_id,
                submission_id=submission_id,
                active_page='quiz'
            )

    # 3. Invalid/unknown input (e.g. XYZ123):
    # Controlled 404 response without exception page or fake quiz
    clean_id = (topic_id_or_slug or "").strip()
    return render_template(
        'error.html',
        error_code=404,
        error_title="Quiz Topic Not Found",
        error_message=f"No quiz topic or category matching '{clean_id}' was found in the universal catalog."
    ), 404


@quiz_bp.route('/quiz/session/<session_id>', methods=['GET'])
def quiz_session_view(session_id: str):
    """Render the interactive quiz runner."""
    user_id = _resolve_user_id()
    state = get_session_state(session_id, user_id)
    if not state:
        return redirect(url_for('quiz.quiz_hub_view'))

    if state.get('is_completed'):
        return redirect(url_for('quiz.quiz_result_view', session_id=session_id))

    return render_template('quiz/session.html', state=state, user_id=user_id, active_page='quiz')


@quiz_bp.route('/quiz/result/<session_id>', methods=['GET'])
def quiz_result_view(session_id: str):
    """Render diagnostic quiz result breakdown with strong/weak concepts and Study/Practice links."""
    user_id = _resolve_user_id()
    state = get_session_state(session_id, user_id)
    if not state:
        return redirect(url_for('quiz.quiz_hub_view'))

    # If not yet completed, finalize now
    if not state.get('is_completed'):
        complete_quiz_and_record_results(session_id, user_id)
        state = get_session_state(session_id, user_id)

    return render_template('quiz/result.html', state=state, user_id=user_id, active_page='quiz')


@quiz_bp.route('/quiz/history', methods=['GET'])
def quiz_history_view():
    """Render candidate's full chronological quiz history."""
    init_quiz_center()
    user_id = _resolve_user_id()
    history = get_user_quiz_history(user_id, limit=50)
    return render_template('quiz/history.html', history=history, user_id=user_id, active_page='quiz')


# =============================================================================
# REST API Endpoints
# =============================================================================

@quiz_bp.route('/api/quiz/home', methods=['GET'])
def api_quiz_home():
    """Retrieve full quiz home JSON payload."""
    user_id = _resolve_user_id()
    submission_id = _resolve_submission_id()
    data = get_quiz_home_data(user_id=user_id, submission_id=submission_id)
    return jsonify({'success': True, 'data': data})


@quiz_bp.route('/api/quiz/topics', methods=['GET'])
def api_quiz_topics():
    """List quiz topics, optionally filtered by domain or search keyword."""
    raw_domain = request.args.get('domain') or request.args.get('category')
    search = request.args.get('q')
    user_id = _resolve_user_id()

    canonical_domain = None
    if raw_domain and raw_domain.strip().lower() != 'all':
        canonical_domain = resolve_category_name(raw_domain.strip()) or raw_domain.strip()

    topics = get_all_quiz_topics(domain=canonical_domain, search=search)
    enriched = enrich_topics_with_metrics(topics, user_id)
    return jsonify({
        'success': True,
        'count': len(enriched),
        'domain': canonical_domain or 'all',
        'topics': enriched
    })


@quiz_bp.route('/api/quiz/topics/<topic_id>', methods=['GET'])
def api_quiz_topic_detail(topic_id: str):
    """Retrieve topic quiz overview and tested concepts, or return category topic list."""
    user_id = _resolve_user_id()
    entity = resolve_quiz_entity(topic_id)

    if entity.get('is_category'):
        cat_name = entity.get('category')
        child_topics = enrich_topics_with_metrics(entity.get('topics') or [], user_id)
        return jsonify({
            'success': True,
            'is_category': True,
            'is_topic': False,
            'category': cat_name,
            'message': f"'{cat_name}' is a parent category containing {len(child_topics)} quiz topic(s).",
            'available_topics': child_topics
        })

    if entity.get('is_topic'):
        overview = get_topic_quiz_overview(entity['topic']['id'], user_id)
        if overview:
            return jsonify({
                'success': True,
                'is_category': False,
                'is_topic': True,
                'topic': overview
            })

    return jsonify({
        'success': False,
        'is_category': False,
        'is_topic': False,
        'error': f"Quiz topic or category '{topic_id}' not found."
    }), 404


@quiz_bp.route('/api/quiz/session/start', methods=['POST'])
def api_quiz_session_start():
    """Create and start a new quiz session."""
    user_id = _resolve_user_id()
    payload = request.get_json(silent=True) or {}
    topic_id = payload.get('topic_id')
    quiz_type = payload.get('quiz_type', 'topic')
    difficulty = payload.get('difficulty', 'Adaptive')
    question_count = int(payload.get('question_count', 5))

    target_topic_id = None
    if quiz_type == 'topic':
        if not topic_id:
            return jsonify({'success': False, 'error': 'topic_id is required for topic quizzes'}), 400
        entity = resolve_quiz_entity(topic_id)
        if entity.get('is_category'):
            cat_name = entity.get('category')
            child_topics = entity.get('topics') or []
            return jsonify({
                'success': False,
                'is_category': True,
                'category': cat_name,
                'error': f"'{cat_name}' is a parent category, not a concrete quiz topic. Please select a specific topic from this category.",
                'available_topics': [
                    {'id': t['id'], 'title': t['title'], 'slug': t['slug']}
                    for t in child_topics
                ]
            }), 400
        elif entity.get('is_topic'):
            target_topic_id = entity['topic']['id']
        else:
            return jsonify({
                'success': False,
                'error': f"Quiz topic '{topic_id}' not found."
            }), 404
    else:
        target_topic_id = topic_id

    session_info = start_quiz_session(
        user_id=user_id,
        topic_id_or_slug=target_topic_id,
        quiz_type=quiz_type,
        difficulty=difficulty,
        question_count=question_count
    )

    if not session_info:
        return jsonify({'success': False, 'error': 'Could not initialize quiz session'}), 400

    return jsonify({'success': True, 'session': session_info})


@quiz_bp.route('/api/quiz/session/<session_id>', methods=['GET'])
def api_quiz_session_state(session_id: str):
    """Retrieve active session state and current question."""
    user_id = _resolve_user_id()
    state = get_session_state(session_id, user_id)
    if not state:
        return jsonify({'success': False, 'error': 'Quiz session not found'}), 404
    return jsonify({'success': True, 'state': state})


@quiz_bp.route('/api/quiz/session/<session_id>/submit', methods=['POST'])
def api_quiz_session_submit(session_id: str):
    """Submit an answer to the current quiz question."""
    user_id = _resolve_user_id()
    payload = request.get_json(silent=True) or {}
    question_id = payload.get('question_id')
    user_answer = payload.get('user_answer')
    time_spent = int(payload.get('time_spent', 15))

    if not question_id:
        return jsonify({'success': False, 'error': 'question_id is required'}), 400

    result = submit_quiz_answer(
        session_id=session_id,
        user_id=user_id,
        question_id=question_id,
        user_answer=user_answer,
        time_spent=time_spent
    )
    return jsonify(result)


@quiz_bp.route('/api/quiz/session/<session_id>/complete', methods=['POST'])
def api_quiz_session_complete(session_id: str):
    """Wrap up quiz session and compile diagnostic results."""
    user_id = _resolve_user_id()
    result = complete_quiz_and_record_results(session_id, user_id)
    return jsonify(result)


@quiz_bp.route('/api/quiz/history', methods=['GET'])
def api_quiz_history():
    """Retrieve candidate's chronological quiz history."""
    user_id = _resolve_user_id()
    limit = int(request.args.get('limit', 20))
    history = get_user_quiz_history(user_id, limit=limit)
    return jsonify({'success': True, 'count': len(history), 'history': history})


@quiz_bp.route('/api/quiz/daily', methods=['GET'])
def api_quiz_daily():
    """Retrieve today's Daily Quiz status."""
    user_id = _resolve_user_id()
    record = get_daily_quiz_record(user_id)
    return jsonify({
        'success': True,
        'daily_quiz': {
            'completed': bool(record and record.get('completed')),
            'activity_date': date.today().isoformat(),
            'score': record.get('score', 0) if record else 0,
            'total_questions': record.get('total_questions', 0) if record else 0,
            'session_id': record.get('session_id') if record else None
        }
    })


@quiz_bp.route('/api/quiz/recommendations', methods=['GET'])
def api_quiz_recommendations():
    """Retrieve personalized quiz recommendations."""
    user_id = _resolve_user_id()
    submission_id = _resolve_submission_id()
    recs = get_quiz_recommendations_for_user(user_id, submission_id)
    return jsonify({'success': True, 'recommendations': recs})
