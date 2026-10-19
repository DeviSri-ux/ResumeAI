"""
Career Track API Blueprint for ResumeAI.
Exposes REST endpoints for:
- Initializing Career Track from a submission
- Career Profile & Skill Profile
- Skill Gap Analysis
- Personalized Roadmap
- Progress Tracking
- Actionable Notifications
"""

from flask import Blueprint, jsonify, request, session
from services.career_track.integration import CareerTrackAdapter
from services.career_track.progress_service import ProgressService
from services.career_track.notification_service import NotificationService
from database.career_db import (
    get_career_profile,
    get_skill_profile,
    get_skill_gaps,
    get_roadmap,
    get_user_progress,
    get_notifications,
    mark_notification_read
)
from services.resume_service import get_submission

career_bp = Blueprint('career', __name__, url_prefix='/api/career')
adapter = CareerTrackAdapter()


def _check_submission_access(submission: dict) -> bool:
    """Ensure submission belongs to the current authenticated account."""
    current_user_id = session.get('user_id')
    if not current_user_id:
        return True
    sub_user_id = submission.get('user_id')
    if sub_user_id and sub_user_id != current_user_id:
        return False
    return True


@career_bp.route('/initialize/<submission_id>', methods=['POST'])
def initialize_career_track_endpoint(submission_id: str):
    """
    Idempotently initialize or refresh the Career Track for a given submission.
    """
    if not submission_id:
        return jsonify({"success": False, "error": "Missing submission ID."}), 400

    submission = get_submission(submission_id)
    if not submission:
        return jsonify({"success": False, "error": f"Submission '{submission_id}' not found."}), 404

    if not _check_submission_access(submission):
        return jsonify({"success": False, "error": "Access denied: unauthorized access to another user's records."}), 403

    try:
        result = adapter.initialize_career_track(submission_id)
        return jsonify(result), 200
    except Exception as e:
        return jsonify({"success": False, "error": str(e)}), 500


@career_bp.route('/profile/<submission_id>', methods=['GET'])
def get_career_profile_endpoint(submission_id: str):
    """
    Retrieve grounded CareerProfile and SkillProfile for a submission.
    Auto-initializes if not yet generated.
    """
    if not submission_id:
        return jsonify({"success": False, "error": "Missing submission ID."}), 400

    submission = get_submission(submission_id)
    if not submission:
        return jsonify({"success": False, "error": f"Submission '{submission_id}' not found."}), 404

    if not _check_submission_access(submission):
        return jsonify({"success": False, "error": "Access denied: unauthorized access to another user's records."}), 403

    career_profile = get_career_profile(submission_id)
    skill_profile = get_skill_profile(submission_id)

    if not career_profile or not skill_profile:
        # Auto-initialize
        adapter.initialize_career_track(submission_id)
        career_profile = get_career_profile(submission_id)
        skill_profile = get_skill_profile(submission_id)

    return jsonify({
        "success": True,
        "submission_id": submission_id,
        "career_profile": career_profile.to_dict() if career_profile else None,
        "skill_profile": skill_profile.to_dict() if skill_profile else None
    }), 200


@career_bp.route('/gaps/<submission_id>', methods=['GET'])
def get_skill_gaps_endpoint(submission_id: str):
    """
    Retrieve deterministic skill gaps with priority tiers.
    """
    if not submission_id:
        return jsonify({"success": False, "error": "Missing submission ID."}), 400

    submission = get_submission(submission_id)
    if not submission:
        return jsonify({"success": False, "error": f"Submission '{submission_id}' not found."}), 404

    if not _check_submission_access(submission):
        return jsonify({"success": False, "error": "Access denied: unauthorized access to another user's records."}), 403

    gaps = get_skill_gaps(submission_id)
    if not gaps:
        adapter.initialize_career_track(submission_id)
        gaps = get_skill_gaps(submission_id)

    # Group by priority for easy frontend consumption
    do_first = [g.to_dict() for g in gaps if g.priority_tier == "DO FIRST"]
    do_next = [g.to_dict() for g in gaps if g.priority_tier == "DO NEXT"]
    later = [g.to_dict() for g in gaps if g.priority_tier == "LATER"]

    return jsonify({
        "success": True,
        "submission_id": submission_id,
        "total_gaps": len(gaps),
        "gaps": [g.to_dict() for g in gaps],
        "priority_summary": {
            "do_first": do_first,
            "do_next": do_next,
            "later": later
        }
    }), 200


@career_bp.route('/roadmap/<submission_id>', methods=['GET'])
def get_roadmap_endpoint(submission_id: str):
    """
    Retrieve personalized dynamic roadmap.
    """
    if not submission_id:
        return jsonify({"success": False, "error": "Missing submission ID."}), 400

    submission = get_submission(submission_id)
    if not submission:
        return jsonify({"success": False, "error": f"Submission '{submission_id}' not found."}), 404

    if not _check_submission_access(submission):
        return jsonify({"success": False, "error": "Access denied: unauthorized access to another user's records."}), 403

    roadmap = get_roadmap(submission_id)
    if not roadmap:
        adapter.initialize_career_track(submission_id)
        roadmap = get_roadmap(submission_id)

    return jsonify({
        "success": True,
        "submission_id": submission_id,
        "roadmap": roadmap.to_dict() if roadmap else None
    }), 200


@career_bp.route('/progress/<submission_id>', methods=['GET'])
def get_progress_endpoint(submission_id: str):
    """
    Retrieve candidate progress metrics.
    """
    if not submission_id:
        return jsonify({"success": False, "error": "Missing submission ID."}), 400

    submission = get_submission(submission_id)
    if not submission:
        return jsonify({"success": False, "error": f"Submission '{submission_id}' not found."}), 404

    if not _check_submission_access(submission):
        return jsonify({"success": False, "error": "Access denied: unauthorized access to another user's records."}), 403

    progress = ProgressService.get_or_create_progress(submission_id)
    return jsonify({
        "success": True,
        "submission_id": submission_id,
        "progress": progress.to_dict()
    }), 200


@career_bp.route('/notifications/<submission_id>', methods=['GET'])
def get_notifications_endpoint(submission_id: str):
    """
    Retrieve notifications for a candidate.
    """
    if not submission_id:
        return jsonify({"success": False, "error": "Missing submission ID."}), 400

    submission = get_submission(submission_id)
    if not submission:
        return jsonify({"success": False, "error": f"Submission '{submission_id}' not found."}), 404

    if not _check_submission_access(submission):
        return jsonify({"success": False, "error": "Access denied: unauthorized access to another user's records."}), 403

    unread_only = request.args.get('unread_only', 'false').lower() in ('true', '1')
    notifications = NotificationService.get_user_notifications(submission_id, unread_only=unread_only)

    if not notifications and not unread_only:
        # Check if initialized
        adapter.initialize_career_track(submission_id)
        notifications = NotificationService.get_user_notifications(submission_id, unread_only=False)

    return jsonify({
        "success": True,
        "submission_id": submission_id,
        "total_notifications": len(notifications),
        "notifications": [n.to_dict() for n in notifications]
    }), 200


@career_bp.route('/notifications/<target_id>/read', methods=['POST'])
def mark_notification_read_endpoint(target_id: str):
    """
    Mark a notification as read (supports either notification ID or submission ID).
    """
    if not target_id:
        return jsonify({"success": False, "error": "Missing notification or submission ID."}), 400

    NotificationService.mark_as_read(target_id)
    return jsonify({"success": True, "id": target_id, "read": True}), 200
