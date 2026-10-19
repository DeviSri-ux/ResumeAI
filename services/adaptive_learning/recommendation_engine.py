"""
Adaptive Recommendation Engine for Universal Adaptive Learning Intelligence (Milestone 5).
Produces prioritized multi-topic learning recommendations with transparent rationales.
"""

from typing import Dict, Any, List, Optional
from services.adaptive_learning.models import (
    ActionType,
    TopicMastery,
    NextLearningAction,
    LearnerEvidence
)
from services.adaptive_learning.priority_engine import rank_topics_by_priority


def get_adaptive_recommendations(
    evidence: LearnerEvidence,
    masteries: Dict[str, TopicMastery],
    limit: int = 5
) -> List[NextLearningAction]:
    """
    Returns the top ranked adaptive recommendations with explicit evidence-based reasons.
    Ensures diverse and balanced recommendations across Study, Practice, and Quiz.
    """
    ranked = rank_topics_by_priority(masteries, evidence)
    recommendations: List[NextLearningAction] = []

    for tm, p_score, p_reason in ranked[:limit]:
        # Determine appropriate action type for each recommended topic
        if tm.weak_concept_count > 0:
            c_name = tm.weak_concepts[0]["concept_name"]
            c_acc = tm.weak_concepts[0]["accuracy"]
            act_type = ActionType.REVIEW
            act_reason = f"Diagnostic results show a weak concept in '{c_name}' ({c_acc}%). Conceptual review is recommended."
            t_url = f"/study/topic/{tm.study_topic_id}" if tm.study_topic_id else f"/quiz/topic/{tm.quiz_topic_id}"
            btn = f"Review {c_name} →"
            cid = tm.weak_concepts[0].get("concept_id")
        elif tm.study_score < 40.0 and tm.total_attempts == 0:
            act_type = ActionType.STUDY
            act_reason = f"Unresolved foundational skill in your {tm.domain} curriculum. Study the core principles."
            t_url = f"/study/topic/{tm.study_topic_id}" if tm.study_topic_id else f"/quiz/topic/{tm.quiz_topic_id}"
            btn = f"Study {tm.title} →"
            cid = None
            c_name = None
        elif tm.practice_score < 75.0 and tm.practice_topic_id:
            act_type = ActionType.PRACTICE
            act_reason = f"Applied practice recommended to elevate current accuracy ({tm.practice_score}%) toward proficiency."
            t_url = f"/practice/topic/{tm.practice_topic_id}"
            btn = f"Practice {tm.title} →"
            cid = None
            c_name = None
        else:
            act_type = ActionType.QUIZ
            act_reason = f"Solid foundation established ({tm.mastery_score}% mastery). Benchmark knowledge under diagnostic assessment."
            t_url = f"/quiz/topic/{tm.quiz_topic_id}" if tm.quiz_topic_id else f"/quiz"
            btn = f"Take {tm.title} Quiz →"
            cid = None
            c_name = None

        recommendations.append(NextLearningAction(
            action_type=act_type,
            topic_id=tm.canonical_id,
            topic_title=tm.title,
            topic_domain=tm.domain,
            concept_id=cid,
            concept_name=c_name,
            reason=act_reason,
            priority_score=p_score,
            target_url=t_url,
            button_label=btn,
            urgency="HIGH" if p_score >= 0.80 else "MEDIUM",
            evidence_context={
                "mastery_score": tm.mastery_score,
                "state": tm.state,
                "priority_reason": p_reason
            }
        ))

    return recommendations
