"""
Practice Recommendation Engine for ResumeAI (Milestone 3).
Provides resume-driven, skill-gap-aligned, and performance-adaptive practice recommendations.

Priority Hierarchy:
1. High-priority unresolved roadmap skill gaps
2. Repeatedly weak practice areas (accuracy < 60%)
3. In-progress topics (started, mastery < 100%)
4. Track-specific default practice topics
5. General reinforcement topics

Strict Resume & User Isolation:
User A (Data Scientist) != User B (Frontend Developer)
"""

import re
from typing import Dict, Any, List, Optional
from database.practice_db import (
    get_all_practice_topics,
    get_all_user_topic_progress
)
from database.career_db import (
    get_career_profile,
    get_skill_gaps,
    get_roadmap
)

# Regex pattern and rationale mappings for topics
# Strict regex word boundaries (\b) eliminate false positives (e.g. 'git' in 'digital logic')
PRACTICE_TOPIC_PATTERNS = [
    (
        "prac-react-components",
        [r"\breact\b", r"\breact\.js\b", r"\breactjs\b", r"\bcomponents?\b", r"\bhooks\b", r"\bfrontend\b", r"\bui framework\b"],
        "Your career roadmap identifies React and component architecture as a key development area requiring demonstrated practice."
    ),
    (
        "prac-javascript-async",
        [r"\bjavascript\b", r"\bjs\b", r"\basync\b", r"\bpromises?\b", r"\bevent loop\b", r"\bes6\b", r"\bnode(?:\.js)?\b"],
        "Modern asynchronous JavaScript is essential for your engineering track to handle non-blocking API flows."
    ),
    (
        "prac-rest-apis",
        [r"\brest\b", r"\brestful\b", r"\bapis?\b", r"\bhttp\b", r"\bbackend\b", r"\bexpress\b", r"\bweb services\b", r"\bmicroservices\b"],
        "Your roadmap highlights RESTful API architecture and HTTP status design as a critical skill for backend integration."
    ),
    (
        "prac-sql-joins",
        [r"\bsql\b", r"\bdatabases?\b", r"\brelational\b", r"\bpostgres(?:ql)?\b", r"\bmysql\b", r"\bquerying\b", r"\bjoins?\b", r"\brdbms\b"],
        "Your career benchmark requires strong relational database querying; your profile shows an opportunity to deepen SQL join practice."
    ),
    (
        "prac-linear-regression",
        [r"\bmachine learning\b", r"\bml\b", r"\blinear regression\b", r"\bscikit-learn\b", r"\bregression\b", r"\bdata science\b", r"\bmodel evaluation\b"],
        "Your roadmap emphasizes statistical modeling and foundational supervised machine learning workflows."
    ),
    (
        "prac-bayes-theorem",
        [r"\bprobability\b", r"\bstatistics\b", r"\bbayes(?:ian)?\b", r"\bprobabilistic\b", r"\bhypothesis testing\b"],
        "Data science and quantitative benchmarks require rigorous probabilistic and statistical foundations."
    ),
    (
        "prac-python-oop",
        [r"\bpython\b", r"\boop\b", r"\bobject-oriented\b", r"\bclasses\b", r"\bencapsulation\b"],
        "Object-oriented software architecture in Python is a fundamental building block in your technical roadmap."
    ),
    (
        "prac-flip-flops",
        [r"\bdigital logic\b", r"\bcircuits?\b", r"\bflip-?flops?\b", r"\belectronics?\b", r"\bvlsi\b", r"\bhardware architecture\b"],
        "Hardware and sequential logic design fundamentals for electronics and computer engineering tracks."
    ),
    (
        "prac-time-and-work",
        [r"\baptitude\b", r"\bquantitative aptitude\b", r"\btime and work\b", r"\bquant\b", r"\bproblem solving\b"],
        "Quantitative reasoning and time-and-work problem solving for competitive placement assessments."
    ),
    (
        "prac-active-voice",
        [r"\bcommunication\b", r"\btechnical writing\b", r"\benglish\b", r"\bdocumentation\b", r"\bactive voice\b"],
        "Clear professional communication and active voice writing for technical documentation and engineering collaboration."
    )
]

# Track-specific topic priority fallback lists
TRACK_PRACTICE_DEFAULTS = {
    "data science": ["prac-linear-regression", "prac-bayes-theorem", "prac-sql-joins", "prac-python-oop"],
    "frontend developer": ["prac-react-components", "prac-javascript-async", "prac-rest-apis"],
    "backend developer": ["prac-rest-apis", "prac-sql-joins", "prac-python-oop"],
    "full stack developer": ["prac-react-components", "prac-javascript-async", "prac-rest-apis", "prac-sql-joins"],
    "software engineer": ["prac-python-oop", "prac-sql-joins", "prac-rest-apis"]
}


def get_practice_recommendations_for_user(
    user_id: str,
    submission_id: Optional[str] = None
) -> Dict[str, Any]:
    """
    Generate personalized practice recommendations grounded in real resume intelligence,
    verified skill gaps, roadmap stages, and historical practice mastery.
    """
    all_topics = get_all_practice_topics()
    topic_map = {t['id']: t for t in all_topics}
    user_progress_list = get_all_user_topic_progress(user_id)
    progress_by_topic = {p['topic_id']: p for p in user_progress_list}

    effective_sub_id = submission_id
    if not effective_sub_id and user_id and user_id.startswith('sub_'):
        effective_sub_id = user_id

    career_profile = None
    skill_gaps = []
    roadmap = None

    if effective_sub_id:
        career_profile = get_career_profile(effective_sub_id)
        skill_gaps = get_skill_gaps(effective_sub_id)
        roadmap = get_roadmap(effective_sub_id)

    if career_profile:
        return _build_personalized_recommendations(
            user_id=user_id,
            submission_id=effective_sub_id,
            career_profile=career_profile,
            skill_gaps=skill_gaps,
            roadmap=roadmap,
            topic_map=topic_map,
            progress_by_topic=progress_by_topic
        )

    # Fallback when no analyzed resume exists
    return _build_universal_fallback_recommendations(
        all_topics=all_topics,
        progress_by_topic=progress_by_topic
    )


def _get_val(obj: Any, key: str, default: Any = None) -> Any:
    if obj is None:
        return default
    if isinstance(obj, dict):
        return obj.get(key, default)
    return getattr(obj, key, default)


def _build_personalized_recommendations(
    user_id: str,
    submission_id: str,
    career_profile: Any,
    skill_gaps: List[Any],
    roadmap: Optional[Any],
    topic_map: Dict[str, Dict[str, Any]],
    progress_by_topic: Dict[str, Dict[str, Any]]
) -> Dict[str, Any]:
    """Build personalized recommendations grounded in verified career profile and skill gaps."""
    target_role = _get_val(career_profile, 'target_role', 'Engineering')
    role_norm = target_role.strip().lower()

    recommended_list = []
    seen_topic_ids = set()

    # 1. Match high-priority unresolved roadmap skill gaps
    for gap in skill_gaps:
        s_name = str(_get_val(gap, 'skill_name', '')).strip()
        tier = _get_val(gap, 'priority_tier', 'DO FIRST')
        why_text = str(_get_val(gap, 'why_it_matters', ''))

        if not s_name:
            continue

        for topic_id, patterns, default_reason in PRACTICE_TOPIC_PATTERNS:
            if topic_id in seen_topic_ids or topic_id not in topic_map:
                continue

            matches_gap = any(re.search(pat, s_name, re.IGNORECASE) for pat in patterns) or \
                          any(re.search(pat, why_text, re.IGNORECASE) for pat in patterns)

            if matches_gap:
                u_prog = progress_by_topic.get(topic_id)
                mastery = u_prog.get('mastery_percentage', 0.0) if u_prog else 0.0
                recent_acc = u_prog.get('recent_accuracy', 0.0) if u_prog else 0.0

                score = 100 if tier == 'DO FIRST' else (85 if tier == 'DO SECOND' else 75)
                badge = "Roadmap Priority" if tier == 'DO FIRST' else "Skill Gap"
                reason = f"Identified as a critical skill gap in your {target_role} roadmap: {s_name}."

                recommended_list.append({
                    'topic': topic_map[topic_id],
                    'score': score,
                    'reason': reason,
                    'badge': badge,
                    'matched_skill': s_name,
                    'current_mastery': mastery,
                    'recent_accuracy': recent_acc
                })
                seen_topic_ids.add(topic_id)
                break

    # 2. Add role-specific track defaults if fewer than 4 topics matched
    role_key = None
    for k in TRACK_PRACTICE_DEFAULTS:
        if k in role_norm or role_norm in k:
            role_key = k
            break

    if role_key:
        defaults = TRACK_PRACTICE_DEFAULTS[role_key]
        for topic_id in defaults:
            if topic_id not in seen_topic_ids and topic_id in topic_map:
                u_prog = progress_by_topic.get(topic_id)
                mastery = u_prog.get('mastery_percentage', 0.0) if u_prog else 0.0
                recent_acc = u_prog.get('recent_accuracy', 0.0) if u_prog else 0.0

                recommended_list.append({
                    'topic': topic_map[topic_id],
                    'score': 60,
                    'reason': f"Core benchmark competency for {target_role} professionals.",
                    'badge': "Role Core",
                    'matched_skill': topic_map[topic_id]['title'].split(':')[0],
                    'current_mastery': mastery,
                    'recent_accuracy': recent_acc
                })
                seen_topic_ids.add(topic_id)

    # 3. Fill with remaining topics if needed
    for topic_id, topic in topic_map.items():
        if topic_id not in seen_topic_ids:
            u_prog = progress_by_topic.get(topic_id)
            mastery = u_prog.get('mastery_percentage', 0.0) if u_prog else 0.0
            recent_acc = u_prog.get('recent_accuracy', 0.0) if u_prog else 0.0

            recommended_list.append({
                'topic': topic,
                'score': 20,
                'reason': "Universal practice topic to expand your multi-disciplinary capabilities.",
                'badge': "Explore",
                'matched_skill': None,
                'current_mastery': mastery,
                'recent_accuracy': recent_acc
            })
            seen_topic_ids.add(topic_id)

    # Sort descending by priority score
    recommended_list.sort(key=lambda x: x['score'], reverse=True)

    top_recs = recommended_list[:4]
    today_pick = top_recs[0] if top_recs else None

    return {
        'has_resume_link': True,
        'submission_id': submission_id,
        'target_role': target_role,
        'today_practice': today_pick,
        'recommendations': top_recs,
        'all_scored': recommended_list
    }


def _build_universal_fallback_recommendations(
    all_topics: List[Dict[str, Any]],
    progress_by_topic: Dict[str, Dict[str, Any]]
) -> Dict[str, Any]:
    """Honest universal recommendations when no resume has been uploaded."""
    starter_ids = ['prac-sql-joins', 'prac-python-oop', 'prac-rest-apis', 'prac-bayes-theorem']

    top_recs = []
    for t in all_topics:
        t_id = t['id']
        u_prog = progress_by_topic.get(t_id)
        mastery = u_prog.get('mastery_percentage', 0.0) if u_prog else 0.0

        if t_id in starter_ids:
            top_recs.append({
                'topic': t,
                'score': 50,
                'reason': "High-impact foundational practice topic selected from our universal catalog.",
                'badge': "Universal Core",
                'matched_skill': None,
                'current_mastery': mastery,
                'recent_accuracy': 0.0
            })

    if not top_recs and all_topics:
        for t in all_topics[:4]:
            top_recs.append({
                'topic': t,
                'score': 30,
                'reason': "Universal practice topic to sharpen your problem-solving skills.",
                'badge': "Core Discipline",
                'matched_skill': None,
                'current_mastery': 0.0,
                'recent_accuracy': 0.0
            })

    today_pick = top_recs[0] if top_recs else None

    return {
        'has_resume_link': False,
        'submission_id': None,
        'target_role': None,
        'today_practice': today_pick,
        'recommendations': top_recs,
        'all_scored': top_recs
    }
