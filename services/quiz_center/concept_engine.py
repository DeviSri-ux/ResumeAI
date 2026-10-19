"""
Concept Engine for ResumeAI (Milestone 4).
Analyzes performance by concept, identifies genuine weak and strong concepts,
and builds actionable bridges back to Study and Practice modules.
"""

from typing import Dict, Any, List, Optional
from database.quiz_db import (
    get_user_concept_performance,
    get_weak_concepts_for_user,
    get_strong_concepts_for_user,
    get_quiz_topic_by_id_or_slug
)
from database.study_db import get_topic_by_id_or_slug as get_study_topic
from database.practice_db import get_practice_topic_by_id


def analyze_session_concept_breakdown(
    session_attempts: List[Dict[str, Any]],
    user_id: str
) -> Dict[str, Any]:
    """
    Analyze attempts from a completed session to determine strong concepts,
    weak concepts needing revision, and actionable remediation links.
    """
    concept_stats: Dict[str, Dict[str, Any]] = {}

    for att in session_attempts:
        cid = att.get('concept_id')
        cname = att.get('concept_name') or cid
        top_id = att.get('topic_id')
        is_corr = att.get('is_correct', False)

        if cid not in concept_stats:
            concept_stats[cid] = {
                'concept_id': cid,
                'concept_name': cname,
                'topic_id': top_id,
                'total': 0,
                'correct': 0
            }
        concept_stats[cid]['total'] += 1
        if is_corr:
            concept_stats[cid]['correct'] += 1

    strong_concepts = []
    weak_concepts = []
    neutral_concepts = []

    for cid, stats in concept_stats.items():
        acc = round((stats['correct'] / stats['total']) * 100.0, 1) if stats['total'] > 0 else 0.0
        entry = {
            'concept_id': cid,
            'concept_name': stats['concept_name'],
            'topic_id': stats['topic_id'],
            'accuracy': acc,
            'correct': stats['correct'],
            'total': stats['total'],
            'actions': _resolve_remediation_actions(stats['topic_id'], stats['concept_name'])
        }

        if acc >= 80.0:
            strong_concepts.append(entry)
        elif acc < 60.0:
            weak_concepts.append(entry)
        else:
            neutral_concepts.append(entry)

    return {
        'strong_concepts': strong_concepts,
        'weak_concepts': weak_concepts,
        'neutral_concepts': neutral_concepts,
        'total_concepts_tested': len(concept_stats)
    }


def _resolve_remediation_actions(topic_id: str, concept_name: str) -> Dict[str, Any]:
    """
    Build direct navigation links to Study Center and Practice Center
    for remediation without duplicating educational content.
    """
    quiz_topic = get_quiz_topic_by_id_or_slug(topic_id)
    actions = {
        'study_url': None,
        'study_title': None,
        'practice_url': None,
        'practice_title': None
    }

    if not quiz_topic:
        return actions

    study_id = quiz_topic.get('study_topic_id')
    if study_id:
        actions['study_url'] = f"/study/topic/{study_id}"
        actions['study_title'] = f"Review {quiz_topic['title']} in Study Center"

    practice_id = quiz_topic.get('practice_topic_id')
    if practice_id:
        actions['practice_url'] = f"/practice/topic/{practice_id}"
        actions['practice_title'] = f"Practice {quiz_topic['title']}"

    return actions
