"""
Learning Priority Engine for Universal Adaptive Learning Intelligence (Milestone 5).
Deterministically scores and ranks learning priorities based on Career Gaps,
Roadmap Stages, Empirical Weaknesses, Continuity, and Mastery Deductions.
"""

from typing import Dict, Any, List, Tuple
from services.adaptive_learning.models import MasteryState, TopicMastery, LearnerEvidence


def compute_topic_priority(
    tm: TopicMastery,
    evidence: LearnerEvidence
) -> Tuple[float, str]:
    """
    Computes a normalized priority score [0.05, 1.00] and detailed evidence reason.
    Formula:
      Priority = Baseline (0.30)
               + Career Gap Importance (0.15 - 0.35)
               + Roadmap Priority (0.10 - 0.20)
               + Weakness Severity (0.15 - 0.25)
               + Recent Failure (0.15)
               + Learning Continuity (0.10)
               + Prerequisite Importance (0.05)
               - Mastery Deduction (0.10 - 0.40)
    """
    score = 0.30
    reasons = []

    # 1. Career Gap Importance
    if tm.is_career_gap:
        if tm.career_gap_tier == "DO FIRST":
            score += 0.35
            reasons.append("High-priority 'DO FIRST' career skill gap")
        elif tm.career_gap_tier == "DO NEXT":
            score += 0.25
            reasons.append("Important 'DO NEXT' career skill gap")
        else:
            score += 0.15
            reasons.append("Identified career roadmap development area")

    # 2. Roadmap Priority
    if tm.is_roadmap_priority:
        score += 0.20
        reasons.append("Directly aligned with current career roadmap stage")

    # 3. Weakness Severity
    if tm.state == MasteryState.WEAK:
        score += 0.25
        reasons.append(f"Recent empirical accuracy is below target ({tm.practice_score or tm.quiz_score}%)")
    elif tm.state == MasteryState.REVIEW_REQUIRED:
        score += 0.20
        reasons.append("Needs focused revision before testing again")

    if tm.weak_concept_count > 0:
        score += 0.15
        concept_names = [c["concept_name"] for c in tm.weak_concepts[:2]]
        reasons.append(f"Contains {tm.weak_concept_count} weak concept(s): {', '.join(concept_names)}")

    # 4. Recent Failure
    for act in evidence.recent_activity[:3]:
        act_tid = act.get("topic_id")
        if act_tid in (tm.quiz_topic_id, tm.practice_topic_id, tm.study_topic_id):
            if float(act.get("accuracy", 100.0)) < 60.0:
                score += 0.15
                reasons.append("Recent assessment score was below passing benchmark")
                break

    # 5. Learning Continuity
    if tm.state in (MasteryState.LEARNING, MasteryState.PRACTICING, MasteryState.DEVELOPING):
        score += 0.10
        reasons.append("Active learning momentum in progress")

    # 6. Prerequisite Need (core foundational disciplines)
    if tm.canonical_id in ("python-oop", "sql-joins", "trees", "javascript-async"):
        score += 0.05

    # 7. Mastery Subtraction (Lower priority if already mastered)
    if tm.state == MasteryState.MASTERED:
        score -= 0.40
        reasons.append("Skill already mastered; maintenance priority")
    elif tm.state == MasteryState.STRONG:
        score -= 0.25
        reasons.append("Strong proficiency demonstrated")
    else:
        # Continuous slight deduction as mastery score rises
        score -= (tm.mastery_score / 100.0) * 0.15

    # Normalized clamp
    normalized_score = max(0.05, min(1.00, round(score, 2)))
    combined_reason = "; ".join(reasons) if reasons else "Core foundational engineering curriculum"

    return normalized_score, combined_reason


def rank_topics_by_priority(
    masteries: Dict[str, TopicMastery],
    evidence: LearnerEvidence
) -> List[Tuple[TopicMastery, float, str]]:
    """
    Ranks all catalog topics in descending priority order.
    Returns list of (TopicMastery, priority_score, priority_reason).
    """
    ranked = []
    for cid, tm in masteries.items():
        p_score, p_reason = compute_topic_priority(tm, evidence)
        ranked.append((tm, p_score, p_reason))

    # Sort descending by priority score, breaking ties by lower mastery (needs more help first)
    ranked.sort(key=lambda item: (item[1], -item[0].mastery_score), reverse=True)
    return ranked
