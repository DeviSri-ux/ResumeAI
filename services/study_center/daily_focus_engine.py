"""
Daily Learning Focus Engine for ResumeAI (Milestone 4.5).
Synthesizes multi-source evidence to compute a deterministic, explainable daily learning focus:
1. Resume-driven career gaps (DO FIRST / DO NEXT)
2. Roadmap priority stages
3. Weak quiz concepts (< 60% accuracy)
4. Weak practice topics (< 60% accuracy)
5. Universal Starter Core rotation (for unresumed/guest candidates)

Pedagogical Invariant: Never claims a recommendation came from a resume unless
verified resume evidence actually exists in the profile.
"""

from dataclasses import dataclass, field
from datetime import datetime, date
from typing import Optional, Dict, Any, List
from database.db import get_db_connection
from database.career_db import get_skill_gaps, get_roadmap, get_career_profile
from database.quiz_db import get_weak_concepts_for_user
from services.study_center.study_service import get_topic, list_courses


@dataclass
class DailyFocus:
    topic_id: str
    topic_title: str
    topic_slug: str
    domain: str
    difficulty: str
    summary: str
    reason: str
    has_resume_evidence: bool
    evidence_source: str  # 'resume_gap', 'roadmap_priority', 'weak_quiz_concept', 'weak_practice', 'starter_core'
    study_url: str
    practice_url: str
    quiz_url: str
    metadata: Dict[str, Any] = field(default_factory=dict)

    def to_dict(self) -> Dict[str, Any]:
        return {
            "topic_id": self.topic_id,
            "topic_title": self.topic_title,
            "topic_slug": self.topic_slug,
            "domain": self.domain,
            "difficulty": self.difficulty,
            "summary": self.summary,
            "reason": self.reason,
            "has_resume_evidence": self.has_resume_evidence,
            "evidence_source": self.evidence_source,
            "study_url": self.study_url,
            "practice_url": self.practice_url,
            "quiz_url": self.quiz_url,
            "metadata": self.metadata
        }


UNIVERSAL_STARTER_TOPICS = [
    ("topic-trees", "binary-trees-and-traversals", "Binary Trees & Traversals", "Data Structures & Algorithms", "Intermediate"),
    ("topic-sql-joins", "sql-joins-inner-left-right-outer", "SQL Joins: Combining Relational Data", "Databases", "Intermediate"),
    ("topic-python-oop", "python-classes-and-objects", "Classes, Objects & Encapsulation", "Programming", "Beginner"),
    ("topic-osi-tcpip", "osi-model-and-tcpip-protocol-suite", "OSI Model & TCP/IP Protocol Suite", "Networks", "Intermediate"),
    ("topic-git-branching", "git-branching-and-merge-conflicts", "Git Branching, Merges & Conflict Resolution", "Tools", "Beginner"),
    ("topic-acid-transactions", "acid-properties-and-transactions", "ACID Properties & Database Transactions", "Databases", "Intermediate"),
    ("topic-linear-regression", "linear-regression-gradient-descent", "Linear Regression & Gradient Descent", "Machine Learning", "Intermediate"),
    ("topic-react-components", "react-components-props-hooks", "React Components, Props & Hooks", "Web Development", "Intermediate")
]


def compute_daily_learning_focus(
    user_id: str,
    submission_id: Optional[str] = None
) -> DailyFocus:
    """
    Computes today's learning focus using deterministic hierarchy:
    Resume Gaps -> Roadmap Priority -> Weak Quiz Concepts -> Weak Practice -> Starter Core.
    """
    # -------------------------------------------------------------------------
    # 1. Resume-Driven Skill Gaps (DO FIRST)
    # -------------------------------------------------------------------------
    if submission_id:
        try:
            gaps = get_skill_gaps(submission_id)
            c_profile = get_career_profile(submission_id)
            target_role = c_profile.target_role if c_profile else "your target role"

            # Check DO FIRST gaps first, then DO NEXT
            sorted_gaps = sorted(
                gaps,
                key=lambda g: 0 if g.priority_tier == 'DO FIRST' else (1 if g.priority_tier == 'DO NEXT' else 2)
            )

            from services.study_center.recommendation_engine import _match_topic_for_text
            for gap in sorted_gaps:
                match = _match_topic_for_text(gap.skill_name)
                if match:
                    topic_id, _ = match
                    top_obj = get_topic(topic_id)
                    if top_obj:
                        slug = top_obj.get('slug', topic_id)
                        return DailyFocus(
                            topic_id=top_obj['id'],
                            topic_title=top_obj['title'],
                            topic_slug=slug,
                            domain="Career Track Gap",
                            difficulty=top_obj.get('difficulty', 'Intermediate'),
                            summary=top_obj.get('summary', ''),
                            reason=f"This topic is directly connected to verified skill gap '{gap.skill_name}' identified from your resume analysis, designated as {gap.priority_tier} for {target_role}.",
                            has_resume_evidence=True,
                            evidence_source="resume_gap",
                            study_url=f"/study/topic/{slug}",
                            practice_url=f"/practice/topic/{slug}",
                            quiz_url=f"/quiz/topic/{slug}",
                            metadata={"skill_name": gap.skill_name, "priority_tier": gap.priority_tier}
                        )
        except Exception:
            pass

    # -------------------------------------------------------------------------
    # 2. Roadmap Priority Stage
    # -------------------------------------------------------------------------
    if submission_id:
        try:
            roadmap = get_roadmap(submission_id)
            if roadmap and roadmap.items:
                for item in roadmap.items:
                    from services.study_center.recommendation_engine import _match_topic_for_text
                    match = _match_topic_for_text(item.skills_to_master or item.what_text or "")
                    if match:
                        topic_id, _ = match
                        top_obj = get_topic(topic_id)
                        if top_obj:
                            slug = top_obj.get('slug', topic_id)
                            return DailyFocus(
                                topic_id=top_obj['id'],
                                topic_title=top_obj['title'],
                                topic_slug=slug,
                                domain="Career Roadmap",
                                difficulty=top_obj.get('difficulty', 'Intermediate'),
                                summary=top_obj.get('summary', ''),
                                reason=f"This topic aligns with Stage {item.stage_number} ({item.stage_title}) in your personalized career roadmap.",
                                has_resume_evidence=True,
                                evidence_source="roadmap_priority",
                                study_url=f"/study/topic/{slug}",
                                practice_url=f"/practice/topic/{slug}",
                                quiz_url=f"/quiz/topic/{slug}",
                                metadata={"stage_number": item.stage_number, "stage_title": item.stage_title}
                            )
        except Exception:
            pass

    # -------------------------------------------------------------------------
    # 3. Weak Quiz Concepts (< 60% accuracy)
    # -------------------------------------------------------------------------
    try:
        weak_concepts = get_weak_concepts_for_user(user_id, threshold=60.0)
        if weak_concepts:
            wc = weak_concepts[0]
            top_obj = get_topic(wc.get('topic_id'))
            if top_obj:
                slug = top_obj.get('slug', top_obj['id'])
                return DailyFocus(
                    topic_id=top_obj['id'],
                    topic_title=top_obj['title'],
                    topic_slug=slug,
                    domain="Diagnostic Remediation",
                    difficulty=top_obj.get('difficulty', 'Intermediate'),
                    summary=top_obj.get('summary', ''),
                    reason=f"Your diagnostic quiz assessment flagged '{wc['concept_name']}' as a weak concept ({wc['accuracy']}% accuracy). Targeted review will elevate your comprehension to mastery.",
                    has_resume_evidence=False,
                    evidence_source="weak_quiz_concept",
                    study_url=f"/study/topic/{slug}",
                    practice_url=f"/practice/topic/{slug}",
                    quiz_url=f"/quiz/topic/{slug}",
                    metadata={"weak_concept": wc['concept_name'], "accuracy": wc['accuracy']}
                )
    except Exception:
        pass

    # -------------------------------------------------------------------------
    # 4. Weak Practice Topics (< 60% accuracy)
    # -------------------------------------------------------------------------
    try:
        conn = get_db_connection()
        try:
            cursor = conn.cursor()
            cursor.execute('''
                SELECT pt.id, pt.title, pt.slug, pt.study_topic_id, ps.correct_count, ps.total_questions
                FROM practice_sessions ps
                JOIN practice_topics pt ON ps.topic_id = pt.id
                WHERE ps.user_id = ? AND ps.status = 'completed' AND ps.total_questions > 0
                ORDER BY ps.completed_at DESC LIMIT 5
            ''', (user_id,))
            for row in cursor.fetchall():
                acc = (row['correct_count'] / row['total_questions']) * 100.0
                if acc < 60.0:
                    top_obj = get_topic(row['study_topic_id'] or row['id'])
                    if top_obj:
                        slug = top_obj.get('slug', top_obj['id'])
                        return DailyFocus(
                            topic_id=top_obj['id'],
                            topic_title=top_obj['title'],
                            topic_slug=slug,
                            domain="Practice Reinforcement",
                            difficulty=top_obj.get('difficulty', 'Intermediate'),
                            summary=top_obj.get('summary', ''),
                            reason=f"Your practice session on '{row['title']}' recorded {round(acc, 1)}% accuracy. Revisiting this topic will reinforce core patterns.",
                            has_resume_evidence=False,
                            evidence_source="weak_practice",
                            study_url=f"/study/topic/{slug}",
                            practice_url=f"/practice/topic/{row['slug']}",
                            quiz_url=f"/quiz/topic/{row['slug']}",
                            metadata={"accuracy": round(acc, 1)}
                        )
        finally:
            conn.close()
    except Exception:
        pass

    # -------------------------------------------------------------------------
    # 5. Fallback Universal Starter Core (Rotates deterministically by day)
    # -------------------------------------------------------------------------
    day_idx = date.today().timetuple().tm_yday % len(UNIVERSAL_STARTER_TOPICS)
    starter = UNIVERSAL_STARTER_TOPICS[day_idx]
    top_obj = get_topic(starter[0])
    summary_text = top_obj.get('summary', '') if top_obj else "Essential universal engineering discipline."

    return DailyFocus(
        topic_id=starter[0],
        topic_title=starter[2],
        topic_slug=starter[1],
        domain=starter[3],
        difficulty=starter[4],
        summary=summary_text,
        reason="This is a foundational engineering discipline recommended as today's universal starter focus for all technical learners.",
        has_resume_evidence=False,
        evidence_source="starter_core",
        study_url=f"/study/topic/{starter[1]}",
        practice_url=f"/practice/topic/{starter[1]}",
        quiz_url=f"/quiz/topic/{starter[1]}",
        metadata={"starter": True, "rotation_index": day_idx}
    )
