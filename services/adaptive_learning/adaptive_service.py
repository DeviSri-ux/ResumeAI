"""
Adaptive Learning Intelligence Service Facade (Milestone 5).
Orchestrates evidence aggregation, mastery calculation, priority ranking,
next-action selection, and personalized daily planning across ResumeAI.
"""

import logging
from typing import Dict, Any, List, Optional
from datetime import datetime, timezone
from services.adaptive_learning.models import (
    LearnerEvidence,
    AdaptiveLearningState,
    NextLearningAction,
    DailyLearningPlan
)
from services.adaptive_learning.evidence_engine import collect_learner_evidence, CANONICAL_TOPICS_CATALOG
from services.adaptive_learning.mastery_engine import compute_catalog_mastery
from services.adaptive_learning.next_action_engine import determine_next_action
from services.adaptive_learning.daily_plan_engine import generate_daily_learning_plan
from services.adaptive_learning.recommendation_engine import get_adaptive_recommendations
from database.adaptive_db import (
    init_adaptive_tables,
    save_adaptive_state,
    get_cached_adaptive_state,
    record_action_taken,
    get_user_action_history
)

logger = logging.getLogger(__name__)


def init_adaptive_learning() -> None:
    """Ensure database tables for adaptive learning are initialized."""
    try:
        init_adaptive_tables()
    except Exception as e:
        logger.error(f"Error initializing adaptive tables: {e}")


def get_adaptive_state(
    user_id: str,
    submission_id: Optional[str] = None,
    force_refresh: bool = False
) -> Dict[str, Any]:
    """
    Computes and returns the complete, real-time adaptive learning intelligence state.
    Persists derived snapshot to database for fast caching and auditing.
    """
    init_adaptive_learning()

    # Sanitize inputs defensively
    clean_user = str(user_id or "default_student").strip()
    clean_sub = str(submission_id).strip() if submission_id else None
    if clean_sub in ("", "None", "null"):
        clean_sub = None

    try:
        # 1. Collect multi-source evidence
        evidence = collect_learner_evidence(user_id=clean_user, submission_id=clean_sub)

        # 2. Evaluate multimodal mastery across all catalog topics
        masteries = compute_catalog_mastery(evidence)

        # 3. Determine single Next Best Action
        next_action = determine_next_action(evidence, masteries)

        # 4. Generate personalized 3-action Daily Plan
        daily_plan = generate_daily_learning_plan(evidence, masteries)

        # 5. Generate top ranked recommendations
        top_recs = get_adaptive_recommendations(evidence, masteries, limit=5)

        # 6. Calculate overall aggregated learner mastery
        active_masteries = [tm.mastery_score for tm in masteries.values() if tm.total_attempts > 0 or tm.study_score > 0]
        avg_mastery = round(sum(active_masteries) / len(active_masteries), 1) if active_masteries else 0.0

        # Construct comprehensive state
        state_obj = AdaptiveLearningState(
            user_id=clean_user,
            submission_id=clean_sub,
            target_role=evidence.target_role,
            current_skill=next_action.topic_domain,
            current_topic=next_action.topic_title,
            mastery_score=avg_mastery,
            learning_state=masteries.get(next_action.topic_id).state if masteries.get(next_action.topic_id) else "NOT_STARTED",
            recommended_action=next_action,
            daily_plan=daily_plan,
            weak_concepts=evidence.weak_concepts,
            top_recommendations=top_recs
        )

        state_dict = state_obj.to_dict()
        state_dict["has_resume"] = evidence.has_resume
        state_dict["verified_skills_count"] = len(evidence.verified_skills)
        state_dict["skill_gaps_count"] = len(evidence.skill_gaps)

        # 7. Persist cached snapshot into SQLite
        try:
            save_adaptive_state({
                "user_id": clean_user,
                "submission_id": clean_sub,
                "current_topic_id": next_action.topic_id,
                "current_concept": next_action.concept_name,
                "mastery_score": avg_mastery,
                "learning_state": state_obj.learning_state,
                "recommended_action": next_action.action_type,
                "priority_score": next_action.priority_score,
                "reason": next_action.reason,
                "snapshot": state_dict
            })
        except Exception as db_err:
            logger.warning(f"Could not persist adaptive state snapshot: {db_err}")

        return state_dict

    except Exception as err:
        logger.error(f"Error computing adaptive learning state: {err}", exc_info=True)
        # Safe fallback response (Never crash or 500)
        return _build_safe_fallback_state(clean_user, clean_sub)


def get_next_action(
    user_id: str,
    submission_id: Optional[str] = None
) -> Dict[str, Any]:
    """Retrieve only the primary next best learning action."""
    state = get_adaptive_state(user_id=user_id, submission_id=submission_id)
    return state.get("recommended_action") or {}


def get_daily_plan(
    user_id: str,
    submission_id: Optional[str] = None
) -> Dict[str, Any]:
    """Retrieve only today's 3-action personalized learning plan."""
    state = get_adaptive_state(user_id=user_id, submission_id=submission_id)
    return state.get("daily_plan") or {}


def get_recommendations(
    user_id: str,
    submission_id: Optional[str] = None,
    limit: int = 5
) -> List[Dict[str, Any]]:
    """Retrieve top ranked adaptive recommendations with rationales."""
    state = get_adaptive_state(user_id=user_id, submission_id=submission_id)
    recs = state.get("top_recommendations") or []
    return recs[:limit]


def get_mastery_overview(
    user_id: str,
    submission_id: Optional[str] = None
) -> Dict[str, Any]:
    """Retrieve diagnostic mastery breakdown across all curriculum disciplines."""
    init_adaptive_learning()
    clean_user = str(user_id or "default_student").strip()
    clean_sub = str(submission_id).strip() if submission_id else None
    evidence = collect_learner_evidence(user_id=clean_user, submission_id=clean_sub)
    masteries = compute_catalog_mastery(evidence)

    by_domain: Dict[str, List[Dict[str, Any]]] = {}
    for tm in masteries.values():
        by_domain.setdefault(tm.domain, []).append(tm.to_dict())

    return {
        "user_id": clean_user,
        "submission_id": clean_sub,
        "total_topics": len(masteries),
        "mastered_count": sum(1 for m in masteries.values() if m.state == "MASTERED"),
        "strong_count": sum(1 for m in masteries.values() if m.state == "STRONG"),
        "weak_count": sum(1 for m in masteries.values() if m.state == "WEAK"),
        "in_progress_count": sum(1 for m in masteries.values() if m.state in ("LEARNING", "PRACTICING", "DEVELOPING")),
        "topics_by_domain": by_domain
    }


def record_action_feedback(
    user_id: str,
    action_type: str,
    topic_id: str,
    concept_id: Optional[str] = None,
    outcome: Optional[Dict[str, Any]] = None,
    submission_id: Optional[str] = None
) -> str:
    """Record that the student engaged with an adaptive recommendation."""
    init_adaptive_learning()
    status = "completed" if outcome and outcome.get("completed") else "started"
    return record_action_taken(
        user_id=user_id,
        action_type=action_type,
        topic_id=topic_id,
        concept_id=concept_id,
        priority_score=0.8,
        reason=outcome.get("reason", "Learner initiated action"),
        outcome_status=status,
        submission_id=submission_id
    )


def _build_safe_fallback_state(user_id: str, submission_id: Optional[str]) -> Dict[str, Any]:
    """Build a deterministic, uncrashable fallback state."""
    fallback_action = {
        "action_type": "STUDY",
        "topic_id": "python-oop",
        "topic_title": "Python Object-Oriented Programming",
        "topic_domain": "Programming",
        "concept_id": None,
        "concept_name": None,
        "reason": "Universal starter engineering curriculum. Upload a resume to personalize recommendations.",
        "priority_score": 0.70,
        "target_url": "/study/topic/topic-python-oop",
        "button_label": "Study Python OOP →",
        "urgency": "STANDARD",
        "evidence_context": {"fallback": True}
    }
    return {
        "user_id": user_id,
        "submission_id": submission_id,
        "target_role": "Engineering Candidate",
        "current_skill": "Programming",
        "current_topic": "Python Object-Oriented Programming",
        "mastery_score": 0.0,
        "learning_state": "NOT_STARTED",
        "has_resume": False,
        "verified_skills_count": 0,
        "skill_gaps_count": 0,
        "recommended_action": fallback_action,
        "daily_plan": {
            "activity_date": datetime.now(timezone.utc).strftime("%Y-%m-%d"),
            "target_role": "Engineering Candidate",
            "has_resume": False,
            "plan_items": [fallback_action],
            "summary": "Universal foundational engineering curriculum."
        },
        "weak_concepts": [],
        "top_recommendations": [fallback_action],
        "updated_at": datetime.now(timezone.utc).isoformat()
    }
