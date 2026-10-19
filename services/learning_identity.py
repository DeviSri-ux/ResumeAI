"""
services/learning_identity.py
Cross-center identity resolver linking Study, Practice, and Quiz to stable canonical subtopics.
"""

from typing import Dict, Any, Optional
from services.career_track.topic_registry import resolve_topic_by_keyword, MASTER_TOPICS_CATALOG
from services.career_track.subtopic_catalog import get_subtopic, parse_subtopic_id


def resolve_learning_identity(topic_identifier: str, subtopic_id: str) -> Dict[str, Any]:
    """
    Resolve a topic identifier (study topic ID, practice slug, quiz ID, keyword)
    and a subtopic_id into a unified canonical learning identity.
    """
    topic_entry = resolve_topic_by_keyword(topic_identifier)
    if not topic_entry:
        return {
            'resolved': False,
            'topic_id': None,
            'subtopic_id': None,
            'subtopic_title': None,
            'sequence_order': None,
            'topic_title': None,
        }

    canonical_topic_id = topic_entry['id']
    parsed = parse_subtopic_id(subtopic_id)
    if not parsed or parsed.get('topic_id') != canonical_topic_id:
        return {
            'resolved': False,
            'topic_id': canonical_topic_id,
            'subtopic_id': None,
            'subtopic_title': None,
            'sequence_order': None,
            'topic_title': topic_entry.get('title'),
        }

    sub = get_subtopic(canonical_topic_id, subtopic_id)
    if not sub:
        return {
            'resolved': False,
            'topic_id': canonical_topic_id,
            'subtopic_id': None,
            'subtopic_title': None,
            'sequence_order': None,
            'topic_title': topic_entry.get('title'),
        }

    return {
        'resolved': True,
        'topic_id': canonical_topic_id,
        'subtopic_id': subtopic_id,
        'subtopic_title': sub.get('title'),
        'sequence_order': parsed.get('order'),
        'topic_title': topic_entry.get('title'),
    }
