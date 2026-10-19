"""
Routes and APIs for Universal Global Search (Milestone 4.5).
Provides:
- GET /api/search: Parameterized JSON search API across courses, topics, practice, quizzes, and skills.
- GET /search: Full exploration search view supporting deep-dive learning navigation.
"""

from flask import Blueprint, request, jsonify, render_template, session
from services.search.search_service import search_learning_catalog

search_bp = Blueprint('search', __name__)


@search_bp.route('/api/search', methods=['GET'])
def api_search():
    """
    Public, deterministic search API for the Universal Learning Engine.
    Query parameters:
    - q: string search term (max 100 chars)
    - type: optional filter ('topic', 'practice', 'quiz', 'course', 'skill', etc.)
    - limit: optional integer max results (1..50, default 25)
    """
    raw_query = request.args.get('q', '')
    filter_type = request.args.get('type')
    try:
        limit = int(request.args.get('limit', 25))
    except (ValueError, TypeError):
        limit = 25

    if not raw_query or not raw_query.strip():
        return jsonify({
            "success": True,
            "query": "",
            "total": 0,
            "results": [],
            "grouped_results": {
                "topics": [],
                "practice": [],
                "quizzes": [],
                "courses": [],
                "skills": []
            }
        }), 200

    response = search_learning_catalog(raw_query, filter_type=filter_type, limit=limit)
    return jsonify({
        "success": True,
        "query": response.query,
        "total": response.total,
        "results": [r.to_dict() for r in response.results],
        "grouped_results": response.grouped_results
    }), 200


@search_bp.route('/search', methods=['GET'])
def search_page():
    """
    Renders the dedicated global search and exploration page.
    """
    query = request.args.get('q', '').strip()
    filter_type = request.args.get('type')
    response = search_learning_catalog(query, filter_type=filter_type, limit=50) if query else None

    submission_id = session.get('last_submission_id')

    return render_template(
        'search/results.html',
        query=query,
        response=response,
        filter_type=filter_type,
        submission_id=submission_id,
        active_page='search'
    )
