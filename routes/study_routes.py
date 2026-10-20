"""
Study Center Routes and REST API Blueprint for ResumeAI (Milestone 2).
Exposes:
- GET  /study                        (Study Center Main Hub)
- GET  /study/course/<id>            (Course Detail & Topic Directory)
- GET  /study/topic/<id_or_slug>     (Progressive 10-Step Learning Experience)
- GET  /api/study/courses            (Catalog API)
- GET  /api/study/search             (Search API)
- GET  /api/study/topic/<id>         (Topic JSON API)
- POST /api/study/progress           (Activity & Progress Update API)
- POST /api/study/knowledge-check    (Knowledge Check Evaluation API)
- POST /api/study/notes              (Student Personal Notes API)
- GET  /api/study/summary            (Student Real Learning Metrics API)
"""

from datetime import datetime
from flask import Blueprint, render_template, request, jsonify, session
from services.study_center.study_service import (
    list_courses,
    get_course,
    get_topic,
    search_catalog,
    get_user_learning_summary,
    save_note,
    update_reading_progress,
    update_practice_progress,
    evaluate_knowledge_check,
    get_all_categories
)
from services.study_center.recommendation_engine import get_recommendations_for_submission
from services.resume_service import get_submission
from routes.multilingual_routes import get_current_learning_language
from services.multilingual.curriculum_localizer import localize_topic_curriculum

study_bp = Blueprint('study', __name__)


def _resolve_user_id() -> str:
    """Resolve stable user identifier from session, query param, or submission ID."""
    return session.get('user_id') or request.args.get('id') or session.get('last_submission_id') or 'default_student'


def _resolve_user_name() -> str:
    """Resolve student's name from latest submission if available, else 'Student'."""
    submission_id = request.args.get('id') or session.get('last_submission_id')
    if submission_id:
        sub = get_submission(submission_id)
        if sub:
            parsed = sub.get('parsed') if isinstance(sub, dict) else getattr(sub, 'parsed', {})
            if isinstance(parsed, dict) and parsed.get('contact', {}).get('name'):
                return parsed['contact']['name']
    return "Learner"


# =============================================================================
# HTML Page Routes
# =============================================================================

@study_bp.route('/study', methods=['GET'])
def study_hub_view():
    """
    Render Universal Study Center Hub.
    Accessible independently without requiring Resume Analyzer.
    """
    query_sub_id = request.args.get('id')
    if query_sub_id:
        session['last_submission_id'] = query_sub_id

    submission_id = query_sub_id or session.get('last_submission_id')
    user_id = _resolve_user_id()
    user_name = _resolve_user_name()

    # Selected category filter
    selected_category = request.args.get('category', 'All')
    search_query = request.args.get('q', '').strip()

    # Real learning metrics from DB
    learning_summary = get_user_learning_summary(user_id)

    # Catalog & Categories
    categories = ["All"] + get_all_categories()
    if search_query:
        search_results = search_catalog(search_query)
        courses = list_courses()
    else:
        search_results = []
        courses = list_courses(category=selected_category if selected_category != 'All' else None)

    # Master Roadmap-Driven Learning Sequence (Single Source of Truth)
    # These are the roadmap's own required concepts, in roadmap order. Nothing
    # here is matched against a generic catalog, so no concept can be dropped
    # or silently replaced by an unrelated topic.
    from services.roadmap_learning import get_hub_sequence
    from services.career_track.topic_registry import get_roadmap_learning_sequence
    _shared_sequence = get_roadmap_learning_sequence(submission_id=submission_id, user_id=user_id)
    roadmap_sequence = get_hub_sequence(user_id, submission_id)

    # Learning recommendations from Career Roadmap if available (non-locking)
    recommendations_data = get_recommendations_for_submission(submission_id)

    # Determine Today's Focused Objective synchronized with Daily Focus Engine
    from services.study_center.daily_focus_engine import compute_daily_learning_focus
    daily_focus = compute_daily_learning_focus(user_id, submission_id)

    user_mastery = 0.0
    action_label = "Start Learning"
    if learning_summary.get('recent_topics'):
        for rt in learning_summary['recent_topics']:
            if rt.get('topic_id') == daily_focus.topic_id or rt.get('topic_slug') == daily_focus.topic_slug:
                user_mastery = rt.get('mastery_percentage', 0.0)
                if rt.get('status') != 'completed':
                    action_label = "Resume Learning"
                break

    todays_objective = {
        "topic_id": daily_focus.topic_id,
        "topic_title": daily_focus.topic_title,
        "topic_slug": daily_focus.topic_slug,
        "subject_title": daily_focus.domain,
        "course_title": daily_focus.domain,
        "mastery": user_mastery,
        "est_minutes": 20,
        "reason": daily_focus.reason,
        "matched_gap": daily_focus.metadata.get("skill_name") or "Daily Objective",
        "is_personalized": daily_focus.has_resume_evidence,
        "action_label": action_label
    }

    # Greeting by time of day
    hour = datetime.now().hour
    if hour < 12:
        greeting_prefix = "Good morning"
    elif hour < 17:
        greeting_prefix = "Good afternoon"
    else:
        greeting_prefix = "Good evening"

    return render_template(
        'study/hub.html',
        active_page='study',
        user_name=user_name,
        greeting_prefix=greeting_prefix,
        learning_summary=learning_summary,
        todays_objective=todays_objective,
        courses=courses,
        categories=categories,
        selected_category=selected_category,
        search_query=search_query,
        search_results=search_results,
        recommendations=recommendations_data,
        roadmap_sequence=roadmap_sequence
    )


@study_bp.route('/study/course/<course_id>', methods=['GET'])
def course_detail_view(course_id: str):
    """Render course curriculum breakdown."""
    course = get_course(course_id)
    if not course:
        return render_template('study/not_found.html', item_type='Course', item_id=course_id), 404

    user_id = _resolve_user_id()
    learning_summary = get_user_learning_summary(user_id)

    return render_template(
        'study/course.html',
        active_page='study',
        course=course,
        learning_summary=learning_summary
    )


@study_bp.route('/study/topic/<identifier>', methods=['GET'])
def topic_learning_view(identifier: str):
    """Render the progressive 10-step topic learning experience."""
    user_id = _resolve_user_id()
    topic = get_topic(identifier, user_id=user_id)
    if not topic:
        return render_template('study/not_found.html', item_type='Topic', item_id=identifier), 404

    # Explanation level from query param, saved progress, or default intermediate
    req_level = request.args.get('difficulty') or request.args.get('level')
    user_prog = topic.get('user_progress')
    saved_level = user_prog.get('current_level', 'intermediate') if user_prog else 'intermediate'
    current_level = req_level.lower() if req_level and req_level.lower() in ('beginner', 'intermediate', 'advanced') else saved_level

    # Localize topic curriculum based on active Learning Medium
    active_lang = get_current_learning_language()
    topic = localize_topic_curriculum(topic, active_lang)

    return render_template(
        'study/topic.html',
        active_page='study',
        topic=topic,
        current_level=current_level
    )


@study_bp.route('/api/study/courses', methods=['GET'])
def api_list_courses():
    """Retrieve all available courses."""
    cat = request.args.get('category')
    search = request.args.get('search')
    courses = list_courses(category=cat, search=search)
    return jsonify({"success": True, "courses": courses}), 200


@study_bp.route('/api/study/courses/<course_id>', methods=['GET'])
def api_get_course(course_id: str):
    """Retrieve detailed course hierarchy."""
    course = get_course(course_id)
    if not course:
        return jsonify({"success": False, "error": f"Course '{course_id}' not found."}), 404
    return jsonify({"success": True, "course": course}), 200


@study_bp.route('/api/study/topics/<identifier>', methods=['GET'])
def api_get_topic(identifier: str):
    """Retrieve complete topic data."""
    user_id = _resolve_user_id()
    topic = get_topic(identifier, user_id=user_id)
    if not topic:
        return jsonify({"success": False, "error": f"Topic '{identifier}' not found."}), 404
    active_lang = request.args.get('lang') or get_current_learning_language()
    topic = localize_topic_curriculum(topic, active_lang)
    return jsonify({"success": True, "topic": topic}), 200


@study_bp.route('/api/study/search', methods=['GET'])
def api_search_catalog():
    """Search study topics and courses."""
    query = request.args.get('q', '').strip()
    if not query:
        return jsonify({"success": True, "results": []}), 200
    results = search_catalog(query)
    return jsonify({"success": True, "results": results}), 200


@study_bp.route('/api/study/summary', methods=['GET'])
def api_get_user_summary():
    """Retrieve current user's genuine learning statistics."""
    user_id = _resolve_user_id()
    summary = get_user_learning_summary(user_id)
    return jsonify({"success": True, "summary": summary}), 200


@study_bp.route('/api/study/progress', methods=['POST'])
def api_update_progress():
    """
    Record user learning actions:
    - action: 'read' (marks reading section completed)
    - action: 'practice' (marks try-it-yourself practice completed)
    """
    data = request.get_json() or {}
    topic_id = data.get('topic_id')
    action = data.get('action')
    level = data.get('level', 'intermediate')
    user_id = _resolve_user_id()

    if not topic_id or not action:
        return jsonify({"success": False, "error": "Missing topic_id or action."}), 400

    if action == 'read':
        progress = update_reading_progress(user_id, topic_id, level=level)
        return jsonify({"success": True, "progress": progress}), 200
    elif action == 'practice':
        progress = update_practice_progress(user_id, topic_id)
        return jsonify({"success": True, "progress": progress}), 200
    else:
        return jsonify({"success": False, "error": f"Unknown action '{action}'."}), 400


@study_bp.route('/api/study/knowledge-check', methods=['POST'])
def api_submit_knowledge_check():
    """
    Evaluate student's answers to the 3-5 concept verification questions.
    Returns score, question feedback, and updated mastery calculation.
    """
    data = request.get_json() or {}
    topic_id = data.get('topic_id')
    answers = data.get('answers')  # Dict mapping question_id -> chosen option index
    user_id = _resolve_user_id()

    if not topic_id or answers is None:
        return jsonify({"success": False, "error": "Missing topic_id or answers."}), 400

    result = evaluate_knowledge_check(user_id, topic_id, answers)
    if "error" in result:
        return jsonify({"success": False, "error": result["error"]}), 404

    return jsonify({"success": True, "result": result}), 200


@study_bp.route('/api/study/notes', methods=['POST'])
def api_save_note():
    """Save student's personal notes on a topic."""
    data = request.get_json() or {}
    topic_id = data.get('topic_id')
    note_text = data.get('note_text', '')
    user_id = _resolve_user_id()

    if not topic_id:
        return jsonify({"success": False, "error": "Missing topic_id."}), 400

    save_note(user_id, topic_id, note_text)
    return jsonify({"success": True, "message": "Note saved successfully."}), 200
