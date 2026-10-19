"""
Daily Learning Planner for Universal Adaptive Learning Intelligence (Milestone 5).
Generates a deterministic, personalized 3-action daily plan grounded in career gaps,
weak concepts, and active roadmap milestones, with an honest fallback for guest learners.
"""

from datetime import date
from typing import Dict, Any, List
from services.adaptive_learning.models import (
    ActionType,
    MasteryState,
    TopicMastery,
    NextLearningAction,
    DailyLearningPlan,
    LearnerEvidence
)
from services.adaptive_learning.next_action_engine import determine_next_action
from services.adaptive_learning.priority_engine import rank_topics_by_priority


def generate_daily_learning_plan(
    evidence: LearnerEvidence,
    masteries: Dict[str, TopicMastery]
) -> DailyLearningPlan:
    """
    Synthesizes multi-source evidence into a balanced, 3-step personalized Daily Learning Plan:
    Step 1: Primary Focus (High-Priority Skill Gap or Weak Concept)
    Step 2: Applied Fluency (Interactive Practice or Targeted Concept Exercise)
    Step 3: Verification & Assessment (Diagnostic Quiz or Retest)
    """
    today_iso = date.today().isoformat()
    ranked = rank_topics_by_priority(masteries, evidence)
    primary_action = determine_next_action(evidence, masteries)

    plan_items: List[NextLearningAction] = [primary_action]
    seen_topic_ids = {primary_action.topic_id}

    # -------------------------------------------------------------------------
    # Scenario A: Candidate With Resume & Grounded Career Evidence
    # -------------------------------------------------------------------------
    if evidence.has_resume:
        top_tm = masteries.get(primary_action.topic_id)

        # Step 2 Selection: Complementary Hands-on Practice or Remediation
        step2_action = None
        # Check if there is an unaddressed weak concept in another topic
        for wc in evidence.weak_concepts:
            wc_topic = None
            for tm in masteries.values():
                if tm.quiz_topic_id == wc.get("topic_id"):
                    wc_topic = tm
                    break
            if wc_topic and wc_topic.canonical_id not in seen_topic_ids:
                step2_action = NextLearningAction(
                    action_type=ActionType.PRACTICE,
                    topic_id=wc_topic.canonical_id,
                    topic_title=wc_topic.title,
                    topic_domain=wc_topic.domain,
                    concept_id=wc.get("concept_id"),
                    concept_name=wc.get("concept_name"),
                    reason=f"Targeted practice on weak concept '{wc.get('concept_name')}' ({wc.get('accuracy')}% accuracy).",
                    priority_score=0.85,
                    target_url=f"/practice/topic/{wc_topic.practice_topic_id}" if wc_topic.practice_topic_id else f"/quiz/topic/{wc_topic.quiz_topic_id}",
                    button_label=f"Practice {wc.get('concept_name')} →",
                    urgency="HIGH"
                )
                seen_topic_ids.add(wc_topic.canonical_id)
                break

        # If no separate weak concept, select next highest priority gap for practice
        if not step2_action:
            for tm, p_score, _ in ranked:
                if tm.canonical_id not in seen_topic_ids:
                    p_url = f"/practice/topic/{tm.practice_topic_id}" if tm.practice_topic_id else f"/study/topic/{tm.study_topic_id}"
                    step2_action = NextLearningAction(
                        action_type=ActionType.PRACTICE if tm.practice_topic_id else ActionType.STUDY,
                        topic_id=tm.canonical_id,
                        topic_title=tm.title,
                        topic_domain=tm.domain,
                        reason=f"Interactive problem solving aligned with your career development in {tm.domain}.",
                        priority_score=p_score,
                        target_url=p_url,
                        button_label=f"Practice {tm.title} →",
                        urgency="MEDIUM"
                    )
                    seen_topic_ids.add(tm.canonical_id)
                    break

        if step2_action:
            plan_items.append(step2_action)

        # Step 3 Selection: Diagnostic Quiz or Retest Benchmark
        step3_action = None
        # Look for a topic ready for diagnostic benchmarking
        for tm, p_score, _ in ranked:
            if tm.canonical_id not in seen_topic_ids:
                q_url = f"/quiz/topic/{tm.quiz_topic_id}" if tm.quiz_topic_id else "/quiz"
                step3_action = NextLearningAction(
                    action_type=ActionType.QUIZ,
                    topic_id=tm.canonical_id,
                    topic_title=tm.title,
                    topic_domain=tm.domain,
                    reason=f"Diagnostic assessment to benchmark retention and verify concept mastery in {tm.title}.",
                    priority_score=p_score,
                    target_url=q_url,
                    button_label=f"Benchmark {tm.title} Quiz →",
                    urgency="STANDARD"
                )
                seen_topic_ids.add(tm.canonical_id)
                break

        if not step3_action and top_tm and top_tm.quiz_topic_id:
            # Consolidation quiz on the primary topic
            step3_action = NextLearningAction(
                action_type=ActionType.QUIZ,
                topic_id=top_tm.canonical_id,
                topic_title=top_tm.title,
                topic_domain=top_tm.domain,
                reason=f"Wrap up today's learning with a diagnostic quiz on {top_tm.title}.",
                priority_score=0.75,
                target_url=f"/quiz/topic/{top_tm.quiz_topic_id}",
                button_label=f"Take {top_tm.title} Quiz →",
                urgency="STANDARD"
            )

        if step3_action:
            plan_items.append(step3_action)

        summary = (
            f"Personalized 3-step learning plan for {evidence.target_role}. "
            f"Focused on high-priority career gaps, weak-concept remediation, and diagnostic verification."
        )

    # -------------------------------------------------------------------------
    # Scenario B: Universal Starter Plan (Guest / No Resume)
    # -------------------------------------------------------------------------
    else:
        tm_python = masteries.get("python-oop") or list(masteries.values())[0]
        tm_sql = masteries.get("sql-joins") or list(masteries.values())[1]
        tm_trees = masteries.get("trees") or list(masteries.values())[2]

        plan_items = [
            NextLearningAction(
                action_type=ActionType.STUDY,
                topic_id=tm_python.canonical_id,
                topic_title=tm_python.title,
                topic_domain=tm_python.domain,
                reason="Core object-oriented architecture foundation for software development.",
                priority_score=0.85,
                target_url=f"/study/topic/{tm_python.study_topic_id}",
                button_label=f"Study {tm_python.title} →",
                urgency="STANDARD"
            ),
            NextLearningAction(
                action_type=ActionType.PRACTICE,
                topic_id=tm_sql.canonical_id,
                topic_title=tm_sql.title,
                topic_domain=tm_sql.domain,
                reason="Hands-on relational query practice across multi-table SQL joins.",
                priority_score=0.80,
                target_url=f"/practice/topic/{tm_sql.practice_topic_id}",
                button_label=f"Practice {tm_sql.title} →",
                urgency="STANDARD"
            ),
            NextLearningAction(
                action_type=ActionType.QUIZ,
                topic_id=tm_trees.canonical_id,
                topic_title=tm_trees.title,
                topic_domain=tm_trees.domain,
                reason="Diagnostic benchmark on binary tree traversals and algorithmic complexity.",
                priority_score=0.75,
                target_url=f"/quiz/topic/{tm_trees.quiz_topic_id}",
                button_label=f"Take {tm_trees.title} Quiz →",
                urgency="STANDARD"
            )
        ]
        summary = (
            "Universal starter curriculum across core engineering disciplines. "
            "Upload your resume to tailor daily plans to your specific career benchmarks."
        )

    return DailyLearningPlan(
        activity_date=today_iso,
        target_role=evidence.target_role,
        has_resume=evidence.has_resume,
        plan_items=plan_items,
        summary=summary
    )
