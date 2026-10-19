"""
Canonical roadmap learning resolver.

**The personalized Career Roadmap is the single source of truth.** The learning
units are the roadmap's own ``Required Concepts & Learning Pathway`` entries -
never a parallel generic catalog.

Before this module, every center obtained its topics from
``topic_registry.get_roadmap_learning_sequence``, which pushed each roadmap
concept through ``resolve_topic_by_keyword`` against ``MASTER_TOPICS_CATALOG``.
A concept that did not match one of those 30 generic topics was silently
dropped. Measured on a real roadmap, that returned **7 of 27 required concepts
(74% discarded)** - so Study, Practice and Quiz were quietly teaching
something *different* from what the roadmap told the user to learn.

Canonical identity
------------------
    roadmap_id        = submission_id
    stage_id          = roadmap_items.id
    stage_number      = 1..7
    stage_title
    concept_id        = "concept-01" within its stage
    concept_name      = the roadmap's exact concept text
    concept_sequence  = position within the stage
    is_required       = True
    unit_id           = "<stage_id>::<concept_id>"  (stable per learner+roadmap)

The same ``unit_id`` is what Study, Practice, Quiz and progress all use.
"""

import json
import re
from typing import Any, Dict, List, Optional

from database.db import submission_belongs_to_user


def _slugify(text: str) -> str:
    return re.sub(r'[^a-z0-9]+', '-', (text or '').lower()).strip('-')


def _strip_stage_prefix(title: str) -> str:
    """Roadmap titles read "Stage 3: Data Persistence" - drop the duplicate."""
    if not title:
        return ''
    return re.sub(r'^\s*stage\s*\d+\s*[:\-]\s*', '', title, flags=re.IGNORECASE).strip()


def resolve_user_for_roadmap(roadmap_id: str, user_id: Optional[str]) -> Optional[str]:
    """Return the user id only when they own this roadmap.

    Guards every read in this module so one learner can never see another
    learner's roadmap concepts or progress.
    """
    if not roadmap_id or not user_id:
        return None
    if not submission_belongs_to_user(roadmap_id, user_id):
        return None
    return user_id


def get_learning_units_from_roadmap(
    user_id: Optional[str],
    roadmap_id: str,
) -> List[Dict[str, Any]]:
    """Ordered learning units for one learner's personalized roadmap.

    Returns every required concept of every stage, in roadmap order, with its
    canonical identity. Returns ``[]`` when the roadmap does not belong to this
    learner or does not exist.
    """
    from database.career_db import get_roadmap

    owner = resolve_user_for_roadmap(roadmap_id, user_id)
    if not owner:
        return []

    roadmap = get_roadmap(roadmap_id)
    if roadmap is None:
        return []

    units: List[Dict[str, Any]] = []
    global_sequence = 0
    for stage in sorted(roadmap.stages, key=lambda s: s.stage_number):
        concepts = [c for c in (stage.learn or []) if isinstance(c, str) and c.strip()]
        for index, concept in enumerate(concepts, 1):
            global_sequence += 1
            concept_name = concept.strip()
            concept_id = f'concept-{index:02d}'
            units.append({
                # canonical identity
                'roadmap_id': roadmap_id,
                'stage_id': stage.id,
                'stage_number': stage.stage_number,
                'stage_title': _strip_stage_prefix(stage.stage_title),
                'stage_title_raw': stage.stage_title,
                'concept_id': concept_id,
                'concept_name': concept_name,
                'concept_slug': _slugify(concept_name),
                'concept_sequence': index,
                'is_required': True,
                'unit_id': f'{stage.id}::{concept_id}',
                'sequence_order': global_sequence,
                # roadmap context that makes the unit meaningful
                'stage_objective': stage.what,
                'stage_why': stage.why,
                'stage_completion_condition': stage.completion_condition,
                'stage_practice': list(stage.practice or []),
                'stage_build': stage.build,
                'stage_resume_action': stage.resume_action,
                'target_role': roadmap.target_role,
                # progress is attached by the caller (needs the progress layer)
                'state': 'not_started',
                'status': 'not_started',
                'mastery_percentage': 0.0,
                # center links carry the identical identity
                'study_url': (
                    f'/study/roadmap/{roadmap_id}/stage/{stage.stage_number}'
                    f'/concept/{concept_id}'),
                'practice_url': (
                    f'/practice/roadmap/{roadmap_id}/stage/{stage.stage_number}'
                    f'/concept/{concept_id}'),
                'quiz_url': (
                    f'/quiz/roadmap/{roadmap_id}/stage/{stage.stage_number}'
                    f'/concept/{concept_id}'),
            })
    return units


def attach_progress(user_id: str, units: List[Dict[str, Any]]) -> List[Dict[str, Any]]:
    """Attach real, separate per-channel evidence to each learning unit.

    Study mastery, practice accuracy and quiz accuracy stay separate; no single
    combined score is invented.
    """
    from services.roadmap_learning.progress import get_unit_progress

    for unit in units:
        progress = get_unit_progress(user_id, unit['unit_id'], unit['roadmap_id'])
        unit['state'] = progress['state']
        unit['status'] = progress['status']
        unit['study_mastery_percentage'] = progress['study_mastery_percentage']
        unit['practice_accuracy'] = progress['practice_accuracy']
        unit['quiz_accuracy'] = progress['quiz_accuracy']
        unit['has_evidence'] = progress['has_evidence']
    return units


def get_learning_sequence(user_id: Optional[str],
                          roadmap_id: Optional[str]) -> List[Dict[str, Any]]:
    """Roadmap learning units with progress attached - what the hubs render."""
    units = get_learning_units_from_roadmap(user_id, roadmap_id)
    if not units or not user_id:
        return units
    return attach_progress(user_id, units)


def get_stage_journey(user_id: Optional[str],
                      roadmap_id: Optional[str]) -> List[Dict[str, Any]]:
    """The seven-stage journey used by Study, Practice and Quiz.

    Every stage is listed even when it currently resolves to no concept, so the
    learner never sees a stage silently disappear.
    """
    from database.career_db import get_roadmap

    owner = resolve_user_for_roadmap(roadmap_id, user_id)
    if not owner:
        return []

    roadmap = get_roadmap(roadmap_id)
    if roadmap is None:
        return []

    units = get_learning_sequence(owner, roadmap_id)
    by_stage: Dict[int, List[Dict[str, Any]]] = {}
    for unit in units:
        by_stage.setdefault(unit['stage_number'], []).append(unit)

    journey: List[Dict[str, Any]] = []
    for stage in sorted(roadmap.stages, key=lambda s: s.stage_number):
        stage_units = by_stage.get(stage.stage_number, [])
        completed = sum(1 for u in stage_units if u['status'] == 'completed')
        total = len(stage_units)
        if total and completed == total:
            status = 'completed'
        elif any(u['status'] != 'not_started' for u in stage_units):
            status = 'in_progress'
        else:
            status = 'not_started'
        journey.append({
            'stage_id': stage.id,
            'stage_number': stage.stage_number,
            'stage_title': _strip_stage_prefix(stage.stage_title),
            'status': status,
            'symbol': {'completed': '✓', 'in_progress': '●'}.get(status, '○'),
            'label': {'completed': 'Completed', 'in_progress': 'Current'}.get(
                status, 'Upcoming'),
            'completed_concepts': completed,
            'total_concepts': total,
            'units': stage_units,
        })
    return journey


def get_current_stage(user_id: Optional[str],
                      roadmap_id: Optional[str]) -> Optional[int]:
    journey = get_stage_journey(user_id, roadmap_id)
    for stage in journey:
        if stage['status'] != 'completed':
            return stage['stage_number']
    return journey[-1]['stage_number'] if journey else None


def get_learning_unit(user_id: Optional[str], roadmap_id: str, stage_number: int,
                      concept_id: str) -> Optional[Dict[str, Any]]:
    """Resolve exactly one learning unit, proving it belongs to this roadmap."""
    owner = resolve_user_for_roadmap(roadmap_id, user_id)
    if not owner:
        return None
    for unit in get_learning_units_from_roadmap(owner, roadmap_id):
        if unit['stage_number'] == int(stage_number) and unit['concept_id'] == concept_id:
            unit = attach_progress(owner, [unit])[0]
            return unit
    return None


def get_first_incomplete_unit(user_id: Optional[str],
                              roadmap_id: Optional[str]) -> Optional[Dict[str, Any]]:
    """The unit Today's Study / Practice / Quiz should all point at."""
    units = get_learning_sequence(user_id, roadmap_id)
    if not units:
        return None
    for unit in units:
        if unit['status'] != 'completed':
            return unit
    return units[-1]


def get_hub_sequence(user_id: Optional[str],
                     roadmap_id: Optional[str]) -> List[Dict[str, Any]]:
    """Roadmap learning units in the field shape the three centre hubs render.

    The hubs already read ``topic_title`` / ``domain`` / ``mastery_percentage``;
    this maps the roadmap's own concept fields onto those names so the existing
    templates keep working without being redesigned. Nothing here introduces a
    topic: the row *is* the roadmap concept.
    """
    from services.roadmap_learning.assessment import classify_domain

    rows: List[Dict[str, Any]] = []
    units = get_learning_sequence(user_id, roadmap_id)
    if not units and not roadmap_id:
        from services.career_track.topic_registry import get_roadmap_learning_sequence
        for item in get_roadmap_learning_sequence(submission_id=None):
            rows.append({
                'sequence_order': item['sequence_order'],
                'stage_number': 1,
                'stage_title': item.get('domain', 'Foundations'),
                'concept_id': item['topic_id'],
                'unit_id': f"stage-01::{item['topic_id']}",
                'topic_title': item['title'],
                'title': item['title'],
                'domain': item.get('domain', 'General'),
                'state': 'not_started',
                'status': 'not_started',
                'mastery_percentage': 0.0,
                'study_mastery_percentage': 0.0,
                'practice_accuracy': 0.0,
                'quiz_accuracy': 0.0,
                'target_role': 'Target Role',
                'study_url': item['study_url'],
                'practice_url': item['practice_url'],
                'quiz_url': item['quiz_url'],
                'why_it_matters': item.get('why_it_matters', 'Core required competency.'),
            })
        return rows

    for unit in units:
        rows.append({
            'sequence_order': f"{unit['sequence_order']:02d}" if isinstance(unit['sequence_order'], int) else str(unit['sequence_order']),
            'stage_number': unit['stage_number'],
            'stage_title': unit['stage_title'],
            'concept_id': unit['concept_id'],
            'unit_id': unit['unit_id'],
            # The concept's own roadmap wording is the title everywhere.
            'topic_title': unit['concept_name'],
            'title': unit['concept_name'],
            'domain': classify_domain(unit['concept_name'], unit['stage_title']),
            'state': unit['status'],
            'status': unit['status'],
            'mastery_percentage': unit['study_mastery_percentage'],
            'study_mastery_percentage': unit['study_mastery_percentage'],
            'practice_accuracy': unit['practice_accuracy'],
            'quiz_accuracy': unit['quiz_accuracy'],
            'target_role': unit['target_role'],
            'study_url': unit['study_url'],
            'practice_url': unit['practice_url'],
            'quiz_url': unit['quiz_url'],
            'why_it_matters': unit.get('stage_why', 'Core required competency.'),
        })
    return rows


def get_concept_links(stage: Any, index: int) -> Dict[str, str]:
    """Study / Practice / Quiz URLs for one concept of one stage.

    This is the roadmap's own concept, addressed by its real position in the
    stage. It replaces the old keyword match against a generic catalog, which
    either pointed the learner at an unrelated topic or fell back to a text
    search - and so never linked a concept to the learning unit it actually is.
    """
    if isinstance(stage, dict):
        submission_id = stage.get('submission_id')
        stage_number = stage.get('stage_number')
        concept_name = stage.get('learn', [])[index - 1] if stage.get('learn') else ''
    else:
        submission_id = getattr(stage, 'submission_id', None)
        stage_number = getattr(stage, 'stage_number', None)
        learn = getattr(stage, 'learn', None) or []
        concept_name = learn[index - 1] if index <= len(learn) else ''

    concept_id = f'concept-{int(index):02d}'
    base = f'/roadmap/{submission_id}/stage/{stage_number}/concept/{concept_id}'
    return {
        'concept_id': concept_id,
        'concept_name': concept_name,
        'study_url': f'/study{base}',
        'practice_url': f'/practice{base}',
        'quiz_url': f'/quiz{base}',
    }


def get_concept_context(unit: Dict[str, Any]) -> Dict[str, Any]:
    """Target-job / stage / skill-gap context for one concept.

    Answers, for the learner: why is this required, what evidence exists, and
    what the learning objective is.
    """
    from database.career_db import get_career_profile, get_skill_gaps

    context: Dict[str, Any] = {
        'target_job': unit.get('target_role'),
        'stage_number': unit.get('stage_number'),
        'stage_title': unit.get('stage_title'),
        'concept_name': unit.get('concept_name'),
        'why_required': unit.get('stage_why') or '',
        'learning_objective': unit.get('stage_objective') or '',
        'current_evidence': '',
        'skill_gap': None,
        'priority_tier': None,
        'resume_action': unit.get('stage_resume_action') or '',
        'completion_condition': unit.get('stage_completion_condition') or '',
    }

    roadmap_id = unit.get('roadmap_id')
    try:
        profile = get_career_profile(roadmap_id) if roadmap_id else None
    except Exception:
        profile = None
    if profile:
        context['career_summary'] = getattr(profile, 'summary', '') or ''

    # Match the concept against this learner's own prioritised skill gaps so the
    # "why" is grounded in their resume, not a generic sentence.
    if roadmap_id:
        try:
            gaps = get_skill_gaps(roadmap_id)
        except Exception:
            gaps = []
        needle = (unit.get('concept_name') or '').lower()
        tokens = {t for t in re.split(r'[^a-z0-9]+', needle) if len(t) > 3}
        best = None
        best_score = 0
        for gap in gaps:
            haystack = f"{gap.skill_name} {gap.what_to_learn}".lower()
            score = sum(1 for token in tokens if token in haystack)
            if score > best_score:
                best, best_score = gap, score
        if best is not None:
            context['skill_gap'] = best.skill_name
            context['priority_tier'] = best.priority_tier
            context['current_evidence'] = best.resume_evidence or ''
            if best.why_it_matters:
                context['why_required'] = best.why_it_matters
    return context