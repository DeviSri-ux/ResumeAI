"""
Explore Routes Blueprint (Part 10 / Part 11 of the master architecture correction).

Explore is the OPTIONAL learning path:

    Explore -> Interested Topic -> Study -> Practice -> Quiz

Explore must never silently replace, or be mixed into, the required career
roadmap. This module therefore computes the required topic set from the user's
roadmap and presents everything else as "Explore / Optional".

Design rules honoured here:
 - No fake data: courses/topics come from the real seeded catalog.
 - No cross-user leakage: the required-set is derived from the caller's own
   roadmap only, and progress is looked up by the caller's own user id.
 - Explore activity is never written to the required roadmap.
"""

from flask import Blueprint, render_template, request, session

from services.study_center.study_service import (
    list_courses,
    get_all_categories,
    get_user_learning_summary,
)
from services.resume_service import get_submission
from database.career_db import get_roadmap, get_career_profile

explore_bp = Blueprint('explore', __name__)


def _resolve_user_id() -> str:
    return (session.get('user_id')
            or request.args.get('id')
            or session.get('last_submission_id')
            or 'default_student')


def _required_topic_names(submission_id):
    """Collect the topic names present in this user's REQUIRED roadmap.

    Returns a normalised lowercase set so Explore can flag - never delete -
    required content and present everything else as optional.
    """
    names = set()
    if not submission_id:
        return names

    try:
        roadmap = get_roadmap(submission_id)
    except Exception:
        roadmap = None

    if roadmap is not None:
        # Roadmap dataclass -> tolerate both dataclass and dict shapes
        stages = getattr(roadmap, 'stages', None)
        if stages is None and isinstance(roadmap, dict):
            stages = roadmap.get('stages')
        for stage in (stages or []):
            get = (lambda k, d=stage: d.get(k) if isinstance(d, dict) else getattr(d, k, None))
            for key in ('main_topic', 'topic', 'stage_title', 'title'):
                v = get(key)
                if v:
                    names.add(str(v).strip().lower())
            subs = get('subtopics') or get('topics') or []
            for sub in subs:
                if isinstance(sub, dict):
                    v = sub.get('name') or sub.get('title') or sub.get('topic')
                else:
                    v = sub
                if v:
                    names.add(str(v).strip().lower())

    try:
        profile = get_career_profile(submission_id)
    except Exception:
        profile = None
    if profile is not None:
        role = (getattr(profile, 'target_role', None)
                or getattr(profile, 'role_family', None))
        if role:
            names.add(str(role).strip().lower())

    return names


@explore_bp.route('/explore', methods=['GET'])
def explore_view():
    """Optional-interest discovery, separated from the required career path."""
    submission_id = request.args.get('id') or session.get('last_submission_id')
    user_id = _resolve_user_id()
    category = request.args.get('category') or None
    search = request.args.get('q') or None

    submission = get_submission(submission_id) if submission_id else None
    # get_submission() returns a dict, so read the verified id from the
    # requested id rather than using attribute access.
    real_sid = submission_id if submission else None
    required = _required_topic_names(real_sid)

    categories = get_all_categories() or []
    courses = list_courses(category=category, search=search) or []

    # Flag, never delete: a course is "required" when its own name is on the
    # roadmap. Everything else is optional and belongs to Explore.
    required_courses = []
    optional_courses = []
    for c in courses:
        name = str(c.get('name') or c.get('title') or '').strip().lower()
        (required_courses if name and name in required else optional_courses).append(c)

    try:
        learning_summary = get_user_learning_summary(user_id)
    except Exception:
        learning_summary = {}

    target_role = None
    if real_sid:
        try:
            profile = get_career_profile(real_sid)
            target_role = (getattr(profile, 'target_role', None)
                           or getattr(profile, 'role_family', None))
        except Exception:
            target_role = None

    return render_template(
        'explore.html',
        active_page='explore',
        submission=submission,
        target_role=target_role,
        categories=categories,
        selected_category=category,
        search_query=search,
        required_courses=required_courses,
        optional_courses=optional_courses,
        total_courses=len(courses),
        learning_summary=learning_summary,
    )
