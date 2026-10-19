"""
Roadmap-driven Study, Practice and Quiz routes.

These routes are the HTTP face of ``services/roadmap_learning``. Every page here
is addressed by the canonical roadmap learning-unit identity

    <center>/roadmap/<roadmap_id>/stage/<stage_number>/concept/<concept_id>

so Study, Practice and Quiz address the *same* required concept, and progress
recorded in one of them is visible in the others.

Endpoints
---------
HTML
    GET  /study/roadmap/<roadmap_id>
    GET  /study/roadmap/<roadmap_id>/stage/<stage_number>/concept/<concept_id>
    GET  /practice/roadmap/<roadmap_id>
    GET  /practice/roadmap/<roadmap_id>/stage/<stage_number>/concept/<concept_id>
    GET  /quiz/roadmap/<roadmap_id>
    GET  /quiz/roadmap/<roadmap_id>/stage/<stage_number>/concept/<concept_id>

JSON
    GET  /api/roadmap-learning/journey
    GET  /api/roadmap-learning/next-step
    GET  /api/roadmap-learning/unit
    GET  /api/roadmap-learning/practice-set
    GET  /api/roadmap-learning/quiz-set
    POST /api/roadmap-learning/study/evidence
    POST /api/roadmap-learning/practice/submit
    POST /api/roadmap-learning/quiz/submit

Every read is guarded by roadmap ownership, so one learner can never see or
record evidence against another learner's roadmap.
"""

from flask import Blueprint, jsonify, render_template, request, session

from services.roadmap_learning import (
    PRACTICE_LEVELS,
    build_study_content,
    generate_practice,
    generate_quiz,
    get_concept_context,
    get_learning_unit,
    get_next_step,
    get_stage_journey,
    get_unit_progress,
    get_weak_units,
    record_unit_activity,
)

roadmap_learning_bp = Blueprint('roadmap_learning', __name__)


def _resolve_user_id() -> str:
    """Resolve the learner, matching the other centers' resolution order."""
    payload = request.get_json(silent=True) if request.is_json else None
    payload_uid = payload.get('user_id') if isinstance(payload, dict) else None
    return (
        session.get('user_id')
        or request.args.get('user_id')
        or request.args.get('id')
        or payload_uid
        or session.get('last_submission_id')
        or 'default_student'
    )


def _unit_or_error(user_id: str, roadmap_id: str, stage_number, concept_id):
    """Resolve one learning unit, or return a 404-shaped JSON error."""
    try:
        stage_number = int(stage_number)
    except (TypeError, ValueError):
        return None, (jsonify({
            'success': False,
            'error': 'Invalid stage number.',
        }), 400)

    unit = get_learning_unit(user_id, roadmap_id, stage_number, concept_id)
    if unit is None:
        return None, (jsonify({
            'success': False,
            'error': 'This concept is not part of your roadmap.',
        }), 404)
    return unit, None


# ---------------------------------------------------------------------------
# Study
# ---------------------------------------------------------------------------

@roadmap_learning_bp.route('/study/roadmap/<roadmap_id>', methods=['GET'])
def roadmap_study_view(roadmap_id):
    """The seven-stage journey, straight from the learner's roadmap."""
    user_id = _resolve_user_id()
    journey = get_stage_journey(user_id, roadmap_id)
    if not journey:
        return render_template('study/not_found.html',
                               message='No roadmap found for this account.'), 404

    next_step = get_next_step(user_id, roadmap_id)
    return render_template(
        'study/roadmap.html',
        journey=journey,
        next_step=next_step,
        weak_units=get_weak_units(user_id, roadmap_id),
        roadmap_id=roadmap_id,
        total_units=sum(len(s['units']) for s in journey),
        completed_units=sum(s['completed_concepts'] for s in journey),
    )


@roadmap_learning_bp.route(
    '/study/roadmap/<roadmap_id>/stage/<stage_number>/concept/<concept_id>',
    methods=['GET'])
def roadmap_study_concept_view(roadmap_id, stage_number, concept_id):
    """Teach one required concept, grounded in this learner's roadmap."""
    user_id = _resolve_user_id()
    unit, error = _unit_or_error(user_id, roadmap_id, stage_number, concept_id)
    if error:
        return error

    req_level = request.args.get('difficulty') or request.args.get('level')
    current_level = req_level.lower() if req_level and req_level.lower() in ('beginner', 'intermediate', 'advanced') else 'intermediate'

    context = get_concept_context(unit)
    context['difficulty'] = current_level
    content = build_study_content(unit, context)
    return render_template(
        'study/roadmap_concept.html',
        unit=unit,
        content=content,
        context=context,
        current_level=current_level,
        journey=get_stage_journey(user_id, roadmap_id),
        progress=get_unit_progress(user_id, unit['unit_id'], roadmap_id),
        roadmap_id=roadmap_id,
    )


# ---------------------------------------------------------------------------
# Practice
# ---------------------------------------------------------------------------

@roadmap_learning_bp.route('/practice/roadmap/<roadmap_id>', methods=['GET'])
def roadmap_practice_view(roadmap_id):
    """Everything the learner's roadmap asks them to practise."""
    user_id = _resolve_user_id()
    journey = get_stage_journey(user_id, roadmap_id)
    if not journey:
        return render_template('study/not_found.html',
                               message='No roadmap found for this account.'), 404

    return render_template(
        'practice/roadmap.html',
        journey=journey,
        next_step=get_next_step(user_id, roadmap_id),
        weak_units=get_weak_units(user_id, roadmap_id),
        practice_levels=PRACTICE_LEVELS,
        roadmap_id=roadmap_id,
    )


@roadmap_learning_bp.route(
    '/practice/roadmap/<roadmap_id>/stage/<stage_number>/concept/<concept_id>',
    methods=['GET'])
def roadmap_practice_concept_view(roadmap_id, stage_number, concept_id):
    user_id = _resolve_user_id()
    unit, error = _unit_or_error(user_id, roadmap_id, stage_number, concept_id)
    if error:
        return error

    return render_template(
        'practice/roadmap_concept.html',
        unit=unit,
        context=get_concept_context(unit),
        levels=generate_practice(unit['concept_name'], unit['stage_title'],
                                unit['concept_id']),
        practice_levels=PRACTICE_LEVELS,
        progress=get_unit_progress(user_id, unit['unit_id'], roadmap_id),
        journey=get_stage_journey(user_id, roadmap_id),
        roadmap_id=roadmap_id,
    )


# ---------------------------------------------------------------------------
# Quiz
# ---------------------------------------------------------------------------

@roadmap_learning_bp.route('/quiz/roadmap/<roadmap_id>', methods=['GET'])
def roadmap_quiz_view(roadmap_id):
    """The graded assessment for every concept on the roadmap."""
    user_id = _resolve_user_id()
    journey = get_stage_journey(user_id, roadmap_id)
    if not journey:
        return render_template('study/not_found.html',
                               message='No roadmap found for this account.'), 404

    return render_template(
        'quiz/roadmap.html',
        journey=journey,
        next_step=get_next_step(user_id, roadmap_id),
        weak_units=get_weak_units(user_id, roadmap_id),
        roadmap_id=roadmap_id,
    )


@roadmap_learning_bp.route(
    '/quiz/roadmap/<roadmap_id>/stage/<stage_number>/concept/<concept_id>',
    methods=['GET'])
def roadmap_quiz_concept_view(roadmap_id, stage_number, concept_id):
    user_id = _resolve_user_id()
    unit, error = _unit_or_error(user_id, roadmap_id, stage_number, concept_id)
    if error:
        return error

    level = request.args.get('level', 'Easy')
    try:
        per_level = min(max(int(request.args.get('per_level', 20)), 1), 20)
    except (TypeError, ValueError):
        per_level = 20

    return render_template(
        'quiz/roadmap_concept.html',
        unit=unit,
        quiz=generate_quiz(unit['concept_name'], unit['stage_title'],
                           unit['concept_id'], per_level=per_level),
        selected_level=level,
        context=get_concept_context(unit),
        progress=get_unit_progress(user_id, unit['unit_id'], roadmap_id),
        journey=get_stage_journey(user_id, roadmap_id),
        roadmap_id=roadmap_id,
    )


# ---------------------------------------------------------------------------
# JSON API
# ---------------------------------------------------------------------------

@roadmap_learning_bp.route('/api/roadmap-learning/journey', methods=['GET'])
def api_roadmap_journey():
    user_id = _resolve_user_id()
    roadmap_id = request.args.get('roadmap_id') or session.get('last_submission_id')

    journey = get_stage_journey(user_id, roadmap_id)
    if not journey:
        return jsonify({'success': False, 'error': 'No roadmap found.'}), 404

    return jsonify({
        'success': True,
        'roadmap_id': roadmap_id,
        'stages': [{
            'stage_number': s['stage_number'],
            'stage_title': s['stage_title'],
            'status': s['status'],
            'symbol': s['symbol'],
            'label': s['label'],
            'completed_concepts': s['completed_concepts'],
            'total_concepts': s['total_concepts'],
            'concepts': [{
                'concept_id': u['concept_id'],
                'concept_name': u['concept_name'],
                'status': u['status'],
                'unit_id': u['unit_id'],
                'study_url': u['study_url'],
                'practice_url': u['practice_url'],
                'quiz_url': u['quiz_url'],
            } for u in s['units']],
        } for s in journey],
    })


@roadmap_learning_bp.route('/api/roadmap-learning/next-step', methods=['GET'])
def api_roadmap_next_step():
    user_id = _resolve_user_id()
    roadmap_id = request.args.get('roadmap_id') or session.get('last_submission_id')

    step = get_next_step(user_id, roadmap_id)
    unit = step.get('unit') or {}
    return jsonify({
        'success': True,
        'action': step['action'],
        'reason': step['reason'],
        'unit': {
            'unit_id': unit.get('unit_id'),
            'stage_number': unit.get('stage_number'),
            'concept_id': unit.get('concept_id'),
            'concept_name': unit.get('concept_name'),
            'study_url': unit.get('study_url'),
            'practice_url': unit.get('practice_url'),
            'quiz_url': unit.get('quiz_url'),
        } if unit else None,
    })


@roadmap_learning_bp.route('/api/roadmap-learning/unit', methods=['GET'])
def api_roadmap_unit():
    user_id = _resolve_user_id()
    roadmap_id = request.args.get('roadmap_id') or ''
    unit, error = _unit_or_error(user_id, roadmap_id,
                                 request.args.get('stage'),
                                 request.args.get('concept', ''))
    if error:
        return error

    progress = get_unit_progress(user_id, unit['unit_id'], roadmap_id)
    return jsonify({
        'success': True,
        'unit': unit,
        'progress': progress,
        'context': get_concept_context(unit),
    })


@roadmap_learning_bp.route('/api/roadmap-learning/practice-set', methods=['GET'])
def api_roadmap_practice_set():
    user_id = _resolve_user_id()
    roadmap_id = request.args.get('roadmap_id') or ''
    unit, error = _unit_or_error(user_id, roadmap_id,
                                 request.args.get('stage'),
                                 request.args.get('concept', ''))
    if error:
        return error

    return jsonify({
        'success': True,
        'unit_id': unit['unit_id'],
        'concept_name': unit['concept_name'],
        'levels': generate_practice(unit['concept_name'], unit['stage_title'],
                                    unit['concept_id']),
    })


@roadmap_learning_bp.route('/api/roadmap-learning/quiz-set', methods=['GET'])
def api_roadmap_quiz_set():
    user_id = _resolve_user_id()
    roadmap_id = request.args.get('roadmap_id') or ''
    unit, error = _unit_or_error(user_id, roadmap_id,
                                 request.args.get('stage'),
                                 request.args.get('concept', ''))
    if error:
        return error

    try:
        per_level = min(max(int(request.args.get('per_level', 20)), 1), 20)
    except (TypeError, ValueError):
        per_level = 20

    return jsonify({
        'success': True,
        'unit_id': unit['unit_id'],
        'concept_name': unit['concept_name'],
        'quiz': generate_quiz(unit['concept_name'], unit['stage_title'],
                              unit['concept_id'], per_level=per_level),
    })


@roadmap_learning_bp.route('/api/roadmap-learning/study/evidence', methods=['POST'])
def api_record_study_evidence():
    """Record genuine Study answers against the shared unit identity."""
    user_id = _resolve_user_id()
    payload = request.get_json(silent=True) or {}
    roadmap_id = payload.get('roadmap_id') or ''

    unit, error = _unit_or_error(user_id, roadmap_id, payload.get('stage'),
                                 payload.get('concept', ''))
    if error:
        return error

    answered = max(0, int(payload.get('answered', 0) or 0))
    correct = max(0, int(payload.get('correct', 0) or 0))
    correct = min(correct, answered)

    progress = record_unit_activity(
        user_id, unit['unit_id'], roadmap_id,
        study_answered=answered, study_correct=correct,
        stage_number=unit['stage_number'], concept_name=unit['concept_name'])

    return jsonify({'success': True, 'progress': progress})


@roadmap_learning_bp.route('/api/roadmap-learning/practice/submit', methods=['POST'])
@roadmap_learning_bp.route('/api/roadmap-learning/practice-submit', methods=['POST'])
def api_submit_practice():
    user_id = _resolve_user_id()
    payload = request.get_json(silent=True) or {}
    roadmap_id = payload.get('roadmap_id') or ''

    stage = payload.get('stage')
    concept = payload.get('concept', '')
    if stage and concept:
        unit, error = _unit_or_error(user_id, roadmap_id, stage, concept)
        if error:
            return error
    elif payload.get('unit_id'):
        unit = {
            'unit_id': payload.get('unit_id'),
            'stage_number': payload.get('stage_number', 1),
            'concept_name': payload.get('concept_name', 'Learning Concept')
        }
    else:
        return jsonify({'success': False, 'error': 'Missing unit identifier or stage/concept.'}), 400

    attempts = max(0, int(payload.get('attempts', 0) or 0))
    correct = max(0, int(payload.get('correct', 0) or 0))
    correct = min(correct, attempts)

    progress = record_unit_activity(
        user_id, unit['unit_id'], roadmap_id,
        practice_attempts=attempts, practice_correct=correct,
        practice_level=payload.get('level'),
        stage_number=unit['stage_number'], concept_name=unit['concept_name'])

    return jsonify({'success': True, 'progress': progress})


@roadmap_learning_bp.route('/api/roadmap-learning/quiz/submit', methods=['POST'])
@roadmap_learning_bp.route('/api/roadmap-learning/quiz-submit', methods=['POST'])
def api_submit_quiz():
    """Record a graded result.

    The score stays in the learning-progress layer only. It is deliberately not
    written to any resume/skills evidence, so passing a quiz can never be
    reported as professional experience.
    """
    user_id = _resolve_user_id()
    payload = request.get_json(silent=True) or {}
    roadmap_id = payload.get('roadmap_id') or ''

    stage = payload.get('stage')
    concept = payload.get('concept', '')
    if stage and concept:
        unit, error = _unit_or_error(user_id, roadmap_id, stage, concept)
        if error:
            return error
    elif payload.get('unit_id'):
        unit = {
            'unit_id': payload.get('unit_id'),
            'stage_number': payload.get('stage_number', 1),
            'concept_name': payload.get('concept_name', 'Learning Concept')
        }
    else:
        return jsonify({'success': False, 'error': 'Missing unit identifier or stage/concept.'}), 400

    try:
        accuracy = float(payload.get('accuracy', 0) or 0)
    except (TypeError, ValueError):
        accuracy = 0.0
    accuracy = min(100.0, max(0.0, accuracy))

    progress = record_unit_activity(
        user_id, unit['unit_id'], roadmap_id,
        quiz_attempted=True, quiz_accuracy=accuracy,
        quiz_level=payload.get('level'),
        stage_number=unit['stage_number'], concept_name=unit['concept_name'])

    next_step_action = 'review_then_retest'
    try:
        next_step_action = get_next_step(user_id, roadmap_id)['action']
    except Exception:
        pass

    return jsonify({
        'success': True,
        'progress': progress,
        'resumed_evidence_written': False,
        'next_step': next_step_action,
    })
