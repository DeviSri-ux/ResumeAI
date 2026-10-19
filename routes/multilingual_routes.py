"""
Flask Routes and API Endpoints for ResumeAI Multilingual Learning Medium System.
Provides language preferences management and language-aware educational endpoints.
"""

import logging
from flask import Blueprint, request, jsonify, session, g
from database.auth_db import get_user_by_id, update_user_learning_language
from services.multilingual.language_registry import (
    get_supported_languages,
    get_language_info,
    is_supported_language,
    normalize_language_code,
    DEFAULT_LANGUAGE_CODE
)
from services.multilingual.teaching_engine import MultilingualTeachingEngine

from services.multilingual.translations import t, get_all_translations_for_lang

logger = logging.getLogger(__name__)

multilingual_bp = Blueprint('multilingual', __name__)
teaching_engine = MultilingualTeachingEngine()


def get_current_learning_language() -> str:
    """
    Resolves active learning medium code from session, authenticated user record,
    browser persistent cookie, or falls back to DEFAULT_LANGUAGE_CODE ('en').
    """
    # 1. Check Flask session
    sess_lang = session.get('learning_language')
    if sess_lang and is_supported_language(sess_lang):
        return normalize_language_code(sess_lang)

    # 2. Check authenticated user profile in DB
    user_id = session.get('user_id')
    if user_id:
        try:
            user = get_user_by_id(user_id)
            if user and user.get('learning_language'):
                u_lang = normalize_language_code(user['learning_language'])
                session['learning_language'] = u_lang
                return u_lang
        except Exception as e:
            logger.warning(f"Error reading user learning language: {e}")

    # 3. Check persistent cookie (survives guest browser navigation)
    cookie_lang = request.cookies.get('resumeai_learning_lang') if request else None
    if cookie_lang and is_supported_language(cookie_lang):
        c_lang = normalize_language_code(cookie_lang)
        session['learning_language'] = c_lang
        return c_lang

    # 4. Default fallback
    return DEFAULT_LANGUAGE_CODE


@multilingual_bp.route('/api/settings/learning-languages', methods=['GET'])
def api_get_languages():
    """Retrieve all supported learning media and the user's currently active language."""
    current_code = get_current_learning_language()
    return jsonify({
        "success": True,
        "current_language": get_language_info(current_code),
        "languages": get_supported_languages()
    })


@multilingual_bp.route('/api/settings/learning-language', methods=['GET', 'POST'])
def api_manage_learning_language():
    """Get or update active Learning Medium preference."""
    if request.method == 'GET':
        current_code = get_current_learning_language()
        return jsonify({
            "success": True,
            "language": get_language_info(current_code)
        })

    # POST - update language
    payload = request.get_json(silent=True) or request.form.to_dict() or {}
    raw_code = payload.get('language_code') or payload.get('language') or payload.get('code')

    if not raw_code:
        return jsonify({
            "success": False,
            "error": "language_code parameter is required"
        }), 400

    if not is_supported_language(raw_code):
        return jsonify({
            "success": False,
            "error": f"Language '{raw_code}' is not currently supported in the learning registry.",
            "supported_languages": [l['code'] for l in get_supported_languages()]
        }), 400

    norm_code = normalize_language_code(raw_code)
    session['learning_language'] = norm_code

    user_id = session.get('user_id')
    if user_id:
        try:
            update_user_learning_language(user_id, norm_code)
        except Exception as e:
            logger.error(f"Failed to persist learning language for user {user_id}: {e}")

    lang_info = get_language_info(norm_code)
    resp = jsonify({
        "success": True,
        "message": f"Learning Medium updated to {lang_info['name']} ({lang_info['native_name']})",
        "language": lang_info
    })
    # Set persistent cookie for 30 days
    resp.set_cookie('resumeai_learning_lang', norm_code, max_age=30 * 86400, path='/', samesite='Lax')
    return resp


@multilingual_bp.route('/api/translations', methods=['GET'])
def api_get_translations():
    """Returns resolved translation dictionary for the active or requested language."""
    requested_lang = request.args.get('lang') or request.args.get('language')
    lang_code = normalize_language_code(requested_lang) if requested_lang else get_current_learning_language()
    lang_info = get_language_info(lang_code)
    return jsonify({
        "success": True,
        "language": lang_code,
        "language_code": lang_code,
        "language_info": lang_info,
        "translations": get_all_translations_for_lang(lang_code)
    })


@multilingual_bp.route('/api/teaching/explain', methods=['POST'])
def api_teaching_explain():
    """Generate structured educational explanation in selected or active Learning Medium."""
    payload = request.get_json(silent=True) or {}
    topic = payload.get('topic')
    if not topic:
        return jsonify({"success": False, "error": "topic parameter is required"}), 400

    requested_lang = payload.get('language_code') or payload.get('language')
    lang_code = normalize_language_code(requested_lang) if requested_lang else get_current_learning_language()

    level = payload.get('level', 'Beginner')
    target_role = payload.get('target_role')
    skill_gap = payload.get('skill_gap_context')
    mock_resp = payload.get('mock_response')

    content = teaching_engine.generate_explanation(
        topic=topic,
        language_code=lang_code,
        level=level,
        target_role=target_role,
        skill_gap_context=skill_gap,
        mock_response=mock_resp
    )

    return jsonify({
        "success": True,
        "language": get_language_info(lang_code),
        "data": content
    })


@multilingual_bp.route('/api/teaching/practice', methods=['POST'])
def api_teaching_practice():
    """Generate localized coding exercise / practice challenge."""
    payload = request.get_json(silent=True) or {}
    topic = payload.get('topic')
    if not topic:
        return jsonify({"success": False, "error": "topic parameter is required"}), 400

    requested_lang = payload.get('language_code') or payload.get('language')
    lang_code = normalize_language_code(requested_lang) if requested_lang else get_current_learning_language()

    level = payload.get('level', 'Beginner')
    mock_resp = payload.get('mock_response')

    challenge = teaching_engine.generate_practice_challenge(
        topic=topic,
        language_code=lang_code,
        level=level,
        mock_response=mock_resp
    )

    return jsonify({
        "success": True,
        "language": get_language_info(lang_code),
        "data": challenge
    })


@multilingual_bp.route('/api/teaching/hint', methods=['POST'])
def api_teaching_hint():
    """Generate progressive hint in learner's chosen language."""
    payload = request.get_json(silent=True) or {}
    topic = payload.get('topic') or "Practice Topic"
    question = payload.get('question') or "Practice Question"
    hint_level = int(payload.get('hint_level') or payload.get('step_number') or 1)

    requested_lang = payload.get('language_code') or payload.get('language')
    lang_code = normalize_language_code(requested_lang) if requested_lang else get_current_learning_language()
    mock_resp = payload.get('mock_response')

    hint = teaching_engine.generate_progressive_hint(
        topic=topic,
        question=question,
        hint_level=hint_level,
        language_code=lang_code,
        mock_response=mock_resp
    )
    if isinstance(hint, dict) and 'step_number' not in hint:
        hint['step_number'] = hint_level

    return jsonify({
        "success": True,
        "language": get_language_info(lang_code),
        "data": hint
    })


@multilingual_bp.route('/api/teaching/tutor', methods=['POST'])
def api_teaching_tutor():
    """Interactive AI Tutor conversation in the chosen Learning Medium."""
    payload = request.get_json(silent=True) or {}
    message = payload.get('message') or payload.get('user_message')
    if not message:
        return jsonify({"success": False, "error": "message parameter is required"}), 400

    history = payload.get('history', [])
    topic = payload.get('topic')
    requested_lang = payload.get('language_code') or payload.get('language')
    lang_code = normalize_language_code(requested_lang) if requested_lang else get_current_learning_language()
    mock_resp = payload.get('mock_response')

    tutor_reply = teaching_engine.tutor_conversation(
        message=message,
        conversation_history=history,
        language_code=lang_code,
        topic_context=topic,
        mock_response=mock_resp
    )

    return jsonify({
        "success": True,
        "language": get_language_info(lang_code),
        "data": tutor_reply
    })
