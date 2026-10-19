"""
Next Best Action Engine for Universal Adaptive Learning Intelligence (Milestone 5).
Selects the single highest-leverage learning action grounded in real evidence,
providing transparent, human-readable explanations ('Why this action was recommended').
"""

from typing import Dict, Any, List, Optional
from services.adaptive_learning.models import (
    ActionType,
    MasteryState,
    TopicMastery,
    NextLearningAction,
    LearnerEvidence
)
from services.adaptive_learning.priority_engine import rank_topics_by_priority


def determine_next_action(
    evidence: LearnerEvidence,
    masteries: Dict[str, TopicMastery]
) -> NextLearningAction:
    """
    Evaluates learner evidence and mastery to determine the single Next Best Action.
    Follows pedagogical decision hierarchy:
    1. Weak Concept Targeted Remediation (REVIEW / PRACTICE)
    2. Roadmap Skill Completion & Advancement (ROADMAP_ADVANCE)
    3. High-Priority Unstudied Gap (STUDY)
    4. Conceptual Understanding Complete, Needs Applied Fluency (PRACTICE)
    5. Applied Fluency Established, Ready for Assessment (QUIZ)
    6. Learning Continuity in Progress (CONTINUE)
    7. Universal Starter Fallback
    """
    ranked_topics = rank_topics_by_priority(masteries, evidence)

    # -------------------------------------------------------------------------
    # Rule 1: Weak Concept Targeted Remediation (Highest urgency)
    # -------------------------------------------------------------------------
    if evidence.weak_concepts:
        # Find the highest priority topic that has an empirical weak concept
        for tm, p_score, _ in ranked_topics:
            topic_weak = [c for c in evidence.weak_concepts if c.get("topic_id") == tm.quiz_topic_id]
            if topic_weak:
                top_wc = topic_weak[0]
                c_name = top_wc["concept_name"]
                c_acc = top_wc["accuracy"]
                c_attempts = top_wc["total_attempts"]

                reason = (
                    f"Your recent quiz diagnostic showed {c_acc}% accuracy on '{c_name}' "
                    f"({c_attempts} attempt{'s' if c_attempts != 1 else ''}). "
                    f"A targeted conceptual review is recommended before retaking the assessment."
                )

                study_url = f"/study/topic/{tm.study_topic_id}" if tm.study_topic_id else f"/quiz/topic/{tm.quiz_topic_id}"

                return NextLearningAction(
                    action_type=ActionType.REVIEW,
                    topic_id=tm.canonical_id,
                    topic_title=tm.title,
                    topic_domain=tm.domain,
                    concept_id=top_wc.get("concept_id"),
                    concept_name=c_name,
                    reason=reason,
                    priority_score=min(1.0, p_score + 0.10),
                    target_url=study_url,
                    button_label=f"Review {c_name} →",
                    urgency="HIGH",
                    evidence_context={
                        "weak_concept": c_name,
                        "accuracy": c_acc,
                        "attempts": c_attempts,
                        "source": "quiz_diagnostic"
                    }
                )

    # -------------------------------------------------------------------------
    # Rule 2: Roadmap Stage Advancement (When current roadmap skill is mastered)
    # -------------------------------------------------------------------------
    if evidence.has_resume and evidence.roadmap_info:
        current_stage = evidence.roadmap_info.get("current_stage", 1)
        total_stages = evidence.roadmap_info.get("total_stages", 5)
        # Check if the top roadmap priority topic is MASTERED
        for tm, p_score, _ in ranked_topics:
            if tm.is_roadmap_priority and tm.state == MasteryState.MASTERED:
                sub_id = evidence.submission_id
                target_url = f"/career/dashboard?id={sub_id}#sectionRoadmap" if sub_id else "/career/dashboard"
                reason = (
                    f"You have achieved {tm.mastery_score}% mastery across Study, Practice, and Quiz "
                    f"in {tm.title}. You are eligible to advance to Stage {min(total_stages, current_stage + 1)}."
                )
                return NextLearningAction(
                    action_type=ActionType.ROADMAP_ADVANCE,
                    topic_id=tm.canonical_id,
                    topic_title=tm.title,
                    topic_domain=tm.domain,
                    reason=reason,
                    priority_score=0.90,
                    target_url=target_url,
                    button_label="Advance Roadmap Stage →",
                    urgency="HIGH",
                    evidence_context={"mastery": tm.mastery_score, "current_stage": current_stage}
                )

    # -------------------------------------------------------------------------
    # Rule 3: Process the Highest Priority Candidate Topic
    # -------------------------------------------------------------------------
    if ranked_topics:
        top_tm, top_priority, p_reason = ranked_topics[0]

        # Case A: Topic not studied yet -> STUDY
        if top_tm.state == MasteryState.NOT_STARTED or (top_tm.study_score < 30.0 and top_tm.total_attempts == 0):
            study_url = f"/study/topic/{top_tm.study_topic_id}" if top_tm.study_topic_id else f"/quiz/topic/{top_tm.quiz_topic_id}"
            if top_tm.is_career_gap:
                reason = (
                    f"{top_tm.title} is an unresolved '{top_tm.career_gap_tier or 'DO FIRST'}' skill gap "
                    f"for your target role ({evidence.target_role}). Begin with foundational concepts."
                )
            elif evidence.has_resume:
                reason = f"{top_tm.title} is a core milestone in your career roadmap. Begin by reviewing the study guide."
            else:
                reason = f"{top_tm.title} is a foundational engineering discipline. Review the core guide to start."

            return NextLearningAction(
                action_type=ActionType.STUDY,
                topic_id=top_tm.canonical_id,
                topic_title=top_tm.title,
                topic_domain=top_tm.domain,
                reason=reason,
                priority_score=top_priority,
                target_url=study_url,
                button_label=f"Study {top_tm.title} →",
                urgency="HIGH" if top_tm.career_gap_tier == "DO FIRST" else "MEDIUM",
                evidence_context={"state": top_tm.state, "gap_tier": top_tm.career_gap_tier}
            )

        # Case B: Study complete, but Practice weak or not attempted -> PRACTICE
        if top_tm.state in (MasteryState.LEARNING, MasteryState.DEVELOPING) or (top_tm.study_score >= 50.0 and top_tm.practice_score < 70.0):
            if top_tm.practice_topic_id:
                practice_url = f"/practice/topic/{top_tm.practice_topic_id}"
            else:
                practice_url = f"/quiz/topic/{top_tm.quiz_topic_id}"

            if top_tm.practice_score > 0 and top_tm.practice_score < 60.0:
                reason = (
                    f"Your recent practice accuracy in {top_tm.title} is {top_tm.practice_score}%, "
                    f"which is below the 75% target. Targeted interactive exercises will build fluency."
                )
                act_type = ActionType.PRACTICE
            elif top_tm.practice_score == 0:
                reason = (
                    f"You have completed conceptual reading for {top_tm.title}. "
                    f"Reinforce your knowledge with hands-on practice exercises."
                )
                act_type = ActionType.PRACTICE
            else:
                reason = (
                    f"Your practice progress in {top_tm.title} is developing ({top_tm.practice_score}%). "
                    f"Complete additional problem variations to reach proficiency."
                )
                act_type = ActionType.CONTINUE

            return NextLearningAction(
                action_type=act_type,
                topic_id=top_tm.canonical_id,
                topic_title=top_tm.title,
                topic_domain=top_tm.domain,
                reason=reason,
                priority_score=top_priority,
                target_url=practice_url,
                button_label=f"Practice {top_tm.title} →",
                urgency="MEDIUM",
                evidence_context={"practice_score": top_tm.practice_score, "study_score": top_tm.study_score}
            )

        # Case C: Practice strong, Quiz weak or not attempted -> QUIZ
        if top_tm.practice_score >= 70.0 and (top_tm.quiz_score == 0 or top_tm.quiz_score < 75.0):
            quiz_url = f"/quiz/topic/{top_tm.quiz_topic_id}" if top_tm.quiz_topic_id else f"/quiz"
            if top_tm.quiz_score == 0:
                reason = (
                    f"You have demonstrated strong practical skills in {top_tm.title} ({top_tm.practice_score}% accuracy). "
                    f"Take a diagnostic quiz to benchmark your exam readiness."
                )
            else:
                reason = (
                    f"Your quiz performance in {top_tm.title} ({top_tm.quiz_score}%) needs reinforcement "
                    f"to match your solid practice accuracy ({top_tm.practice_score}%)."
                )

            return NextLearningAction(
                action_type=ActionType.QUIZ,
                topic_id=top_tm.canonical_id,
                topic_title=top_tm.title,
                topic_domain=top_tm.domain,
                reason=reason,
                priority_score=top_priority,
                target_url=quiz_url,
                button_label=f"Take {top_tm.title} Quiz →",
                urgency="MEDIUM",
                evidence_context={"practice_score": top_tm.practice_score, "quiz_score": top_tm.quiz_score}
            )

        # Case D: In active learning momentum -> CONTINUE
        if top_tm.state == MasteryState.PRACTICING:
            target_url = f"/practice/topic/{top_tm.practice_topic_id}" if top_tm.practice_topic_id else f"/quiz/topic/{top_tm.quiz_topic_id}"
            reason = (
                f"You are making steady progress in {top_tm.title} ({top_tm.mastery_score}% mastery). "
                f"Continue your practice sessions to attain full mastery."
            )
            return NextLearningAction(
                action_type=ActionType.CONTINUE,
                topic_id=top_tm.canonical_id,
                topic_title=top_tm.title,
                topic_domain=top_tm.domain,
                reason=reason,
                priority_score=top_priority,
                target_url=target_url,
                button_label=f"Continue {top_tm.title} →",
                urgency="MEDIUM",
                evidence_context={"mastery": top_tm.mastery_score}
            )

    # -------------------------------------------------------------------------
    # Fallback: Universal Core Recommendation (No resume / Guest user)
    # -------------------------------------------------------------------------
    default_top = masteries.get("python-oop") or list(masteries.values())[0]
    return NextLearningAction(
        action_type=ActionType.STUDY,
        topic_id=default_top.canonical_id,
        topic_title=default_top.title,
        topic_domain=default_top.domain,
        reason="Core foundational engineering curriculum. Upload your resume to unlock personalized career track recommendations.",
        priority_score=0.70,
        target_url=f"/study/topic/{default_top.study_topic_id}",
        button_label=f"Study {default_top.title} →",
        urgency="STANDARD",
        evidence_context={"is_fallback": True}
    )
