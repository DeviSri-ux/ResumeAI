"""
Adaptive Learning Intelligence API Routes Blueprint for ResumeAI (Milestone 5).
Exposes:
- GET  /api/adaptive/state           (Complete adaptive learner state snapshot)
- GET  /api/adaptive/next-action     (Single highest-priority Next Best Action)
- GET  /api/adaptive/recommendations (Top ranked adaptive recommendations)
- GET  /api/adaptive/daily-plan      (Personalized 3-step Daily Learning Plan)
- GET  /api/adaptive/mastery         (Diagnostic topic & domain mastery breakdown)
- POST /api/adaptive/refresh         (Force recalculation of adaptive state)
- POST /api/adaptive/action-feedback (Log learner interaction with adaptive recommendations)
"""

from typing import Optional
from flask import Blueprint, request, jsonify, session
from services.adaptive_learning import (
    get_adaptive_state,
    get_next_action,
    get_daily_plan,
    get_recommendations,
    get_mastery_overview,
    record_action_feedback
)

adaptive_bp = Blueprint('adaptive', __name__)


def _resolve_user_id() -> str:
    """Resolve stable user identifier from session or query param."""
    return (
        session.get('user_id') or
        request.args.get('user_id') or
        request.args.get('id') or
        session.get('last_submission_id') or
        'default_student'
    )


def _resolve_submission_id() -> Optional[str]:
    """Resolve current resume submission ID if available."""
    sub_id = (
        request.args.get('submission_id') or
        request.args.get('id') or
        session.get('last_submission_id')
    )
    if sub_id:
        session['last_submission_id'] = sub_id
    return sub_id


@adaptive_bp.route('/api/adaptive/state', methods=['GET'])
def api_adaptive_state():
    """Retrieve full derived adaptive state JSON for current learner."""
    user_id = _resolve_user_id()
    submission_id = _resolve_submission_id()
    state = get_adaptive_state(user_id=user_id, submission_id=submission_id)
    return jsonify({
        "success": True,
        "state": state
    })


@adaptive_bp.route('/api/adaptive/next-action', methods=['GET'])
def api_adaptive_next_action():
    """Retrieve single highest-leverage next best learning action."""
    user_id = _resolve_user_id()
    submission_id = _resolve_submission_id()
    action = get_next_action(user_id=user_id, submission_id=submission_id)
    return jsonify({
        "success": True,
        "next_action": action
    })


@adaptive_bp.route('/api/adaptive/daily-plan', methods=['GET'])
def api_adaptive_daily_plan():
    """Retrieve personalized 3-step Daily Learning Plan."""
    user_id = _resolve_user_id()
    submission_id = _resolve_submission_id()
    plan = get_daily_plan(user_id=user_id, submission_id=submission_id)
    return jsonify({
        "success": True,
        "daily_plan": plan
    })


@adaptive_bp.route('/api/adaptive/recommendations', methods=['GET'])
def api_adaptive_recommendations():
    """Retrieve top ranked adaptive learning recommendations with rationales."""
    user_id = _resolve_user_id()
    submission_id = _resolve_submission_id()
    limit = int(request.args.get('limit', 5))
    recs = get_recommendations(user_id=user_id, submission_id=submission_id, limit=limit)
    return jsonify({
        "success": True,
        "count": len(recs),
        "recommendations": recs
    })


@adaptive_bp.route('/api/adaptive/mastery', methods=['GET'])
def api_adaptive_mastery():
    """Retrieve multimodal mastery diagnostics across all catalog topics."""
    user_id = _resolve_user_id()
    submission_id = _resolve_submission_id()
    overview = get_mastery_overview(user_id=user_id, submission_id=submission_id)
    return jsonify({
        "success": True,
        "mastery_overview": overview
    })


@adaptive_bp.route('/api/adaptive/refresh', methods=['POST'])
def api_adaptive_refresh():
    """Force re-computation and cache update of adaptive learning state."""
    payload = request.get_json(silent=True) or {}
    user_id = payload.get('user_id') or _resolve_user_id()
    submission_id = payload.get('submission_id') or _resolve_submission_id()
    state = get_adaptive_state(user_id=user_id, submission_id=submission_id, force_refresh=True)
    return jsonify({
        "success": True,
        "refreshed": True,
        "state": state
    })


@adaptive_bp.route('/api/adaptive/action-feedback', methods=['POST'])
def api_adaptive_action_feedback():
    """Record learner interaction with an adaptive recommendation."""
    user_id = _resolve_user_id()
    submission_id = _resolve_submission_id()
    payload = request.get_json(silent=True) or {}
    
    action_type = payload.get('action_type', 'STUDY')
    topic_id = payload.get('topic_id', '')
    concept_id = payload.get('concept_id')
    outcome = payload.get('outcome', {})

    if not topic_id:
        return jsonify({"success": False, "error": "topic_id is required"}), 400

    action_id = record_action_feedback(
        user_id=user_id,
        action_type=action_type,
        topic_id=topic_id,
        concept_id=concept_id,
        outcome=outcome,
        submission_id=submission_id
    )

    return jsonify({
        "success": True,
        "action_id": action_id
    })
