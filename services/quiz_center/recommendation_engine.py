"""
Quiz Recommendation Engine for ResumeAI (Milestone 4).
Provides personalized, resume-driven, skill-gap-aligned quiz recommendations
grounded in Career Intelligence while maintaining 100% universal direct exploration.
"""

import re
from typing import Dict, Any, List, Optional
from database.quiz_db import (
    get_all_quiz_topics,
    get_weak_concepts_for_user
)
from database.career_db import (
    get_career_profile,
    get_skill_gaps,
    get_roadmap
)


# Strict regex word boundaries (\b) eliminate false positives (e.g., 'git' in 'digital logic')
QUIZ_TOPIC_PATTERNS = [
    (
        "quiz-react-components",
        [r"\breact\b", r"\breact\.js\b", r"\breactjs\b", r"\bcomponents?\b", r"\bhooks\b", r"\bfrontend\b", r"\bui framework\b"],
        "Assess your mastery of React component lifecycle, custom hooks, and state immutability."
    ),
    (
        "quiz-javascript-async",
        [r"\bjavascript\b", r"\bjs\b", r"\basync\b", r"\bpromises?\b", r"\bevent loop\b", r"\bes6\b", r"\bnode(?:\.js)?\b"],
        "Verify your comprehension of the JS event loop, microtask queues, and non-blocking asynchronous execution."
    ),
    (
        "quiz-rest-apis",
        [r"\brest\b", r"\brestful\b", r"\bapis?\b", r"\bhttp\b", r"\bbackend\b", r"\bexpress\b", r"\bweb services\b", r"\bmicroservices\b"],
        "Evaluate your knowledge of HTTP idempotent methods, status codes, and scalable API contract design."
    ),
    (
        "quiz-sql-joins",
        [r"\bsql\b", r"\bdatabases?\b", r"\brelational\b", r"\bpostgres(?:ql)?\b", r"\bmysql\b", r"\bquerying\b", r"\bjoins?\b", r"\brdbms\b"],
        "Benchmark your relational query skills, multi-table JOIN operations, and aggregation execution."
    ),
    (
        "quiz-linear-regression",
        [r"\bmachine learning\b", r"\bml\b", r"\blinear regression\b", r"\bscikit-learn\b", r"\bregression\b", r"\bdata science\b", r"\bmodel evaluation\b"],
        "Test your understanding of cost functions, gradient descent convergence, and regression evaluation metrics."
    ),
    (
        "quiz-bayes-theorem",
        [r"\bprobability\b", r"\bstatistics\b", r"\bbayes(?:ian)?\b", r"\bprobabilistic\b", r"\bhypothesis testing\b"],
        "Verify your grasp of conditional probability, prior/posterior distributions, and Bayesian inference."
    ),
    (
        "quiz-python-oop",
        [r"\bpython\b", r"\boop\b", r"\bobject-oriented\b", r"\bclasses\b", r"\bencapsulation\b"],
        "Diagnostic assessment on Python class design, inheritance, polymorphism, and encapsulation patterns."
    ),
    (
        "quiz-flip-flops",
        [r"\bdigital logic\b", r"\bcircuits?\b", r"\bflip-?flops?\b", r"\belectronics?\b", r"\bvlsi\b", r"\bhardware architecture\b"],
        "Assess sequential logic state transitions, clock triggering, and bistable multivibrator circuits."
    ),
    (
        "quiz-time-and-work",
        [r"\baptitude\b", r"\bquantitative aptitude\b", r"\btime and work\b", r"\bquant\b", r"\bproblem solving\b"],
        "Quantitative speed and problem-solving assessment for placement benchmarks."
    ),
    (
        "quiz-active-voice",
        [r"\bcommunication\b", r"\btechnical writing\b", r"\benglish\b", r"\bdocumentation\b", r"\bactive voice\b"],
        "Test your ability to transform passive phrases into decisive, quantified technical statements."
    ),
    (
        "quiz-trees",
        [r"\btrees?\b", r"\bdsa\b", r"\bdata structures\b", r"\bbst\b", r"\btraversals?\b", r"\bbinary tree\b"],
        "Benchmark your depth-first search traversals, binary search tree invariant verification, and balance checks."
    ),
    (
        "quiz-deadlocks",
        [r"\boperating systems?\b", r"\bos\b", r"\bdeadlocks?\b", r"\bconcurrency\b", r"\bsemaphores?\b", r"\bmutex\b"],
        "Diagnostic evaluation of Coffman conditions, deadlock prevention strategies, and concurrency safety."
    ),
    (
        "quiz-java-collections",
        [r"\bjava\b", r"\bcollections\b", r"\bgenerics\b", r"\bhashmap\b", r"\barraylist\b"],
        "Assess Java Collections Framework contracts, equals/hashCode invariants, and generic type bounds."
    )
]


def get_quiz_recommendations_for_user(
    user_id: str,
    submission_id: Optional[str] = None
) -> Dict[str, Any]:
    """
    Generate personalized quiz recommendations grounded in Career Intelligence.
    Returns:
    - has_resume_link: bool
    - target_role: str
    - recommended_topics: List[Dict]
    - weak_concept_alerts: List[Dict]
    """
    all_topics = get_all_quiz_topics()
    topic_by_id = {t['id']: t for t in all_topics}

    # 1. Fetch weak concepts from empirical user quiz history
    weak_concepts = get_weak_concepts_for_user(user_id, threshold=60.0)

    # 2. Check for grounded resume submission
    career_profile = get_career_profile(submission_id) if submission_id else None
    skill_gaps = get_skill_gaps(submission_id) if submission_id else []

    if not submission_id or not career_profile:
        # Universal starter recommendation
        defaults = ["quiz-python-oop", "quiz-sql-joins", "quiz-trees"]
        rec_topics = []
        for tid in defaults:
            if tid in topic_by_id:
                t = topic_by_id[tid].copy()
                t['reason'] = "Core foundational discipline. Upload a resume to personalize quiz priorities."
                t['priority'] = "UNIVERSAL CORE"
                rec_topics.append(t)

        return {
            "has_resume_link": False,
            "target_role": "Engineering Candidate",
            "recommended_topics": rec_topics,
            "weak_concepts": weak_concepts
        }

    # Priority matching: DO FIRST gaps -> DO NEXT gaps
    matched_topic_ids = set()
    recommended_topics = []

    # Map gaps
    gaps_by_priority = sorted(
        skill_gaps,
        key=lambda g: 0 if g.priority_tier == "DO FIRST" else (1 if g.priority_tier == "DO NEXT" else 2)
    )

    for gap in gaps_by_priority:
        skill_name = gap.skill_name.lower()
        for q_id, patterns, rationale in QUIZ_TOPIC_PATTERNS:
            if q_id in matched_topic_ids or q_id not in topic_by_id:
                continue
            for pat in patterns:
                if re.search(pat, skill_name):
                    matched_topic_ids.add(q_id)
                    item = topic_by_id[q_id].copy()
                    item['reason'] = rationale
                    item['priority'] = gap.priority_tier
                    item['matched_gap'] = gap.skill_name
                    recommended_topics.append(item)
                    break

    # If gaps didn't match enough topics, pad with relevant defaults
    if len(recommended_topics) < 3:
        for q_id, _, rationale in QUIZ_TOPIC_PATTERNS:
            if q_id not in matched_topic_ids and q_id in topic_by_id:
                item = topic_by_id[q_id].copy()
                item['reason'] = rationale
                item['priority'] = "CAREER TRACK"
                item['matched_gap'] = "Curriculum Benchmark"
                recommended_topics.append(item)
                matched_topic_ids.add(q_id)
                if len(recommended_topics) >= 4:
                    break

    return {
        "has_resume_link": True,
        "target_role": career_profile.target_role,
        "verified_skills_count": len(getattr(career_profile, 'current_strengths', []) or []),
        "gaps_count": len(skill_gaps),
        "recommended_topics": recommended_topics,
        "weak_concepts": weak_concepts
    }
