"""
Mastery Evaluation Engine for Universal Adaptive Learning Intelligence (Milestone 5).
Computes deterministic, multimodal learning mastery states across Study, Practice, and Quiz
signals while eliminating single-signal biases and guaranteeing state consistency.
"""

from typing import Dict, Any, List, Optional
from services.adaptive_learning.models import MasteryState, TopicMastery, LearnerEvidence
from services.adaptive_learning.evidence_engine import CANONICAL_TOPICS_CATALOG, match_topic_for_skill_gap


def compute_topic_mastery(
    topic_meta: Dict[str, Any],
    evidence: LearnerEvidence
) -> TopicMastery:
    """
    Computes evidence-grounded multimodal mastery for a single curriculum topic.
    Blends Study Understanding, Practice Performance, Quiz Diagnostic Accuracy,
    and Concept Consistency.
    """
    canonical_id = topic_meta["canonical_id"]
    study_id = topic_meta["study_topic_id"]
    practice_id = topic_meta["practice_topic_id"]
    quiz_id = topic_meta["quiz_topic_id"]

    # Initialize container
    tm = TopicMastery(
        canonical_id=canonical_id,
        study_topic_id=study_id,
        practice_topic_id=practice_id,
        quiz_topic_id=quiz_id,
        domain=topic_meta["domain"],
        title=topic_meta["title"],
        slug=topic_meta["slug"]
    )

    # 1. Identify Career Gap relevance
    for gap in evidence.skill_gaps:
        matched = match_topic_for_skill_gap(gap["skill_name"])
        if matched and matched["canonical_id"] == canonical_id:
            tm.is_career_gap = True
            tm.career_gap_tier = gap["priority_tier"]
            break

    # 2. Identify Roadmap Priority relevance
    if evidence.roadmap_info and evidence.roadmap_info.get("current_stage_items"):
        for item in evidence.roadmap_info["current_stage_items"]:
            # Check what_text, why_text, learn_items
            text_bundle = f"{item.get('what_text', '')} {item.get('learn_items', '')} {item.get('practice_items', '')}".lower()
            for pat in topic_meta["patterns"]:
                import re
                if re.search(pat, text_bundle):
                    tm.is_roadmap_priority = True
                    break

    # 3. Collect Study Signal
    study_info = evidence.study_progress.get(study_id) if study_id else None
    has_study = False
    study_val = 0.0
    if study_info:
        has_study = True
        read_pts = 30.0 if study_info.get("read_completed") else 0.0
        check_pts = float(study_info.get("check_score", 0.0)) * 0.20 if study_info.get("check_completed") else 0.0
        under_pts = float(study_info.get("understanding_score", 0.0)) * 0.50
        study_val = min(100.0, read_pts + check_pts + under_pts)
        tm.study_score = study_val
        if study_info.get("last_studied_at"):
            tm.last_activity_date = study_info["last_studied_at"]

    # 4. Collect Practice Signal
    practice_info = evidence.practice_progress.get(practice_id) if practice_id else None
    has_practice = False
    practice_val = 0.0
    practice_attempts = 0
    if practice_info:
        practice_attempts = int(practice_info.get("exercises_attempted", 0))
        if practice_attempts > 0:
            has_practice = True
            rec_acc = float(practice_info.get("recent_accuracy", 0.0))
            best_acc = float(practice_info.get("best_accuracy", 0.0))
            # Blended accuracy (prefer recent, but acknowledge best)
            acc = (rec_acc * 0.70) + (best_acc * 0.30)
            confidence = min(1.0, practice_attempts / 4.0)
            practice_val = acc * confidence
            tm.practice_score = round(acc, 1)
            tm.total_attempts += practice_attempts
            if practice_info.get("last_practiced_at"):
                if not tm.last_activity_date or practice_info["last_practiced_at"] > tm.last_activity_date:
                    tm.last_activity_date = practice_info["last_practiced_at"]

    # 5. Collect Quiz Signal & Concept Performance
    quiz_info = evidence.quiz_performance.get(quiz_id) if quiz_id else None
    has_quiz = False
    quiz_val = 0.0
    quiz_attempts = 0

    # Look for concept-specific performance for this topic
    topic_concepts = [c for c in evidence.weak_concepts if c.get("topic_id") == quiz_id]
    topic_strong_concepts = [c for c in evidence.strong_concepts if c.get("topic_id") == quiz_id]
    tm.weak_concept_count = len(topic_concepts)
    tm.weak_concepts = topic_concepts

    if quiz_info:
        quiz_attempts = int(quiz_info.get("sessions_count", 0))
        if quiz_attempts > 0:
            has_quiz = True
            avg_acc = float(quiz_info.get("avg_accuracy", 0.0))
            quiz_val = avg_acc
            tm.quiz_score = round(avg_acc, 1)
            tm.total_attempts += quiz_attempts
            if quiz_info.get("last_completed"):
                if not tm.last_activity_date or quiz_info["last_completed"] > tm.last_activity_date:
                    tm.last_activity_date = quiz_info["last_completed"]

    # 6. Multimodal Synthesis (Formula)
    mastery = 0.0
    if has_study and has_practice and has_quiz:
        mastery = (study_val * 0.20) + (practice_val * 0.40) + (quiz_val * 0.40)
    elif has_study and has_practice:
        mastery = (study_val * 0.35) + (practice_val * 0.65)
    elif has_study and has_quiz:
        mastery = (study_val * 0.35) + (quiz_val * 0.65)
    elif has_practice and has_quiz:
        mastery = (practice_val * 0.50) + (quiz_val * 0.50)
    elif has_practice:
        # Cannot exceed 70% without conceptual reading or diagnostic quiz validation
        mastery = min(70.0, practice_val * 0.85)
    elif has_quiz:
        mastery = min(70.0, quiz_val * 0.85)
    elif has_study:
        # Conceptual reading alone is capped at 50%
        mastery = min(50.0, study_val * 0.50)
    else:
        mastery = 0.0

    # Weak concept penalty: if weak concepts are detected, reduce overall mastery
    if tm.weak_concept_count > 0:
        penalty = min(25.0, tm.weak_concept_count * 10.0)
        mastery = max(10.0, mastery - penalty)

    tm.mastery_score = round(mastery, 1)

    # 7. Evaluate Discrete Mastery State Deterministically
    if tm.total_attempts == 0 and not has_study:
        tm.state = MasteryState.NOT_STARTED
    elif not has_practice and not has_quiz:
        tm.state = MasteryState.LEARNING
    else:
        # Practice or quiz evidence exists
        eff_practice = tm.practice_score if has_practice else 100.0
        eff_quiz = tm.quiz_score if has_quiz else 100.0

        # Strict WEAK rule: accuracy below 60% with attempts or weak concepts
        if (has_practice and eff_practice < 60.0) or (has_quiz and eff_quiz < 60.0) or tm.weak_concept_count > 0:
            if has_study and tm.total_attempts >= 2:
                tm.state = MasteryState.WEAK
            else:
                tm.state = MasteryState.REVIEW_REQUIRED
        elif has_study and (has_practice and eff_practice >= 85.0) and (has_quiz and eff_quiz >= 85.0) and tm.weak_concept_count == 0 and tm.total_attempts >= 4:
            tm.state = MasteryState.MASTERED
        elif (has_practice and eff_practice >= 80.0) and (not has_quiz or eff_quiz >= 75.0) and tm.weak_concept_count == 0:
            tm.state = MasteryState.STRONG
        elif (has_practice and eff_practice >= 65.0) or (has_quiz and eff_quiz >= 65.0):
            tm.state = MasteryState.PRACTICING
        else:
            tm.state = MasteryState.DEVELOPING

    return tm


def compute_catalog_mastery(evidence: LearnerEvidence) -> Dict[str, TopicMastery]:
    """Computes mastery evaluations across all 22 topics in the catalog."""
    masteries = {}
    for topic_meta in CANONICAL_TOPICS_CATALOG:
        cid = topic_meta["canonical_id"]
        masteries[cid] = compute_topic_mastery(topic_meta, evidence)
    return masteries
