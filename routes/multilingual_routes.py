"""
Educational AI Teaching Endpoints for ResumeAI.
Multilingual support has been removed; ResumeAI operates exclusively in English.
Provides AI concept explanations, practice challenges, hints, and tutoring in English.
"""

import logging
from flask import Blueprint, request, jsonify, session
from services.multilingual.language_registry import (
    get_supported_languages,
    get_language_info,
    DEFAULT_LANGUAGE_CODE
)
from services.multilingual.teaching_engine import MultilingualTeachingEngine
from services.multilingual.translations import t, get_all_translations_for_lang

logger = logging.getLogger(__name__)

multilingual_bp = Blueprint('multilingual', __name__)
teaching_engine = MultilingualTeachingEngine()


def get_current_learning_language() -> str:
    """Always returns 'en'. Multilingual UI and switching have been permanently removed."""
    return DEFAULT_LANGUAGE_CODE


@multilingual_bp.route('/api/settings/learning-languages', methods=['GET'])
def api_get_languages():
    """Retrieve supported language metadata (English only)."""
    return jsonify({
        "success": True,
        "current_language": get_language_info("en"),
        "languages": get_supported_languages()
    })


@multilingual_bp.route('/api/settings/learning-language', methods=['GET', 'POST'])
def api_manage_learning_language():
    """
    Language preference endpoint.
    GET returns English info.
    POST rejects language changes with HTTP 410 Gone.
    """
    if request.method == 'GET':
        return jsonify({
            "success": True,
            "language": get_language_info("en")
        })

    # POST - language switching is permanently removed
    return jsonify({
        "success": False,
        "error": "Multilingual language switching has been removed. ResumeAI operates exclusively in English."
    }), 410


@multilingual_bp.route('/api/translations', methods=['GET'])
def api_get_translations():
    """Returns the English translation dictionary."""
    return jsonify({
        "success": True,
        "language": "en",
        "language_code": "en",
        "language_info": get_language_info("en"),
        "translations": get_all_translations_for_lang("en")
    })


@multilingual_bp.route('/api/teaching/explain', methods=['POST'])
def api_teaching_explain():
    """Generate structured educational explanation in English."""
    payload = request.get_json(silent=True) or {}
    topic = payload.get('topic')
    if not topic:
        return jsonify({"success": False, "error": "topic parameter is required"}), 400

    level = payload.get('level', 'Beginner')
    target_role = payload.get('target_role')
    skill_gap = payload.get('skill_gap_context')
    mock_resp = payload.get('mock_response')

    content = teaching_engine.generate_explanation(
        topic=topic,
        language_code="en",
        level=level,
        target_role=target_role,
        skill_gap_context=skill_gap,
        mock_response=mock_resp
    )

    return jsonify({
        "success": True,
        "language": get_language_info("en"),
        "data": content
    })


@multilingual_bp.route('/api/teaching/practice', methods=['POST'])
def api_teaching_practice():
    """Generate coding exercise / practice challenge in English."""
    payload = request.get_json(silent=True) or {}
    topic = payload.get('topic')
    if not topic:
        return jsonify({"success": False, "error": "topic parameter is required"}), 400

    level = payload.get('level', 'Beginner')
    mock_resp = payload.get('mock_response')

    challenge = teaching_engine.generate_practice_challenge(
        topic=topic,
        language_code="en",
        level=level,
        mock_response=mock_resp
    )

    return jsonify({
        "success": True,
        "language": get_language_info("en"),
        "data": challenge
    })


@multilingual_bp.route('/api/teaching/hint', methods=['POST'])
def api_teaching_hint():
    """Generate progressive hint in English."""
    payload = request.get_json(silent=True) or {}
    topic = payload.get('topic') or "Practice Topic"
    question = payload.get('question') or "Practice Question"
    hint_level = int(payload.get('hint_level') or payload.get('step_number') or 1)
    mock_resp = payload.get('mock_response')

    hint = teaching_engine.generate_progressive_hint(
        topic=topic,
        question=question,
        hint_level=hint_level,
        language_code="en",
        mock_response=mock_resp
    )
    if isinstance(hint, dict) and 'step_number' not in hint:
        hint['step_number'] = hint_level

    return jsonify({
        "success": True,
        "language": get_language_info("en"),
        "data": hint
    })


@multilingual_bp.route('/api/teaching/tutor', methods=['POST'])
def api_teaching_tutor():
    """Interactive AI Tutor conversation in English."""
    payload = request.get_json(silent=True) or {}
    message = payload.get('message') or payload.get('user_message')
    if not message:
        return jsonify({"success": False, "error": "message parameter is required"}), 400

    history = payload.get('history', [])
    topic = payload.get('topic')
    mock_resp = payload.get('mock_response')

    tutor_reply = teaching_engine.tutor_conversation(
        message=message,
        conversation_history=history,
        language_code="en",
        topic_context=topic,
        mock_response=mock_resp
    )

    return jsonify({
        "success": True,
        "language": get_language_info("en"),
        "data": tutor_reply
    })
