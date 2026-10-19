"""
Recommendation Engine for Study Center (Milestone 2.5).
Bridges Career Profile and Career Roadmap skill gaps to Study Center topics without locking the student.
Preserves educational autonomy:
Resume Analyzer -> Career Profile -> Skill Gaps -> Roadmap -> Personalized Study Recommendations -> Universal Catalog
"""

import re
from typing import List, Dict, Any, Optional
from database.db import get_db_connection
from database.career_db import (
    get_career_profile,
    get_skill_profile,
    get_skill_gaps,
    get_roadmap
)
from services.study_center.study_service import get_topic

# Regex pattern and rationale mappings for topics
TOPIC_PATTERNS = [
    (
        "topic-react-components",
        [r"\breact\b", r"\breact\.js\b", r"\breactjs\b", r"\bcomponents?\b", r"\bhooks\b", r"\bfrontend\b", r"\bui framework\b"],
        "Your roadmap identifies React and component architecture as a key development area requiring demonstrated evidence."
    ),
    (
        "topic-javascript-async",
        [r"\bjavascript\b", r"\bjs\b", r"\basync\b", r"\bpromises?\b", r"\bevent loop\b", r"\bes6\b", r"\bnode(?:\.js)?\b"],
        "Modern asynchronous JavaScript is essential for your engineering track to handle non-blocking asynchronous flows."
    ),
    (
        "topic-rest-apis",
        [r"\brest\b", r"\brestful\b", r"\bapis?\b", r"\bhttp\b", r"\bbackend\b", r"\bexpress\b", r"\bweb services\b", r"\bmicroservices\b"],
        "Your roadmap highlights RESTful API architecture and HTTP status design as a critical skill for backend integration."
    ),
    (
        "topic-sql-joins",
        [r"\bsql\b", r"\bdatabases?\b", r"\brelational\b", r"\bpostgres(?:ql)?\b", r"\bmysql\b", r"\bquerying\b", r"\bjoins?\b", r"\brdbms\b"],
        "Your career benchmark requires strong relational database querying; your profile shows an opportunity to deepen advanced SQL join mastery."
    ),
    (
        "topic-linear-regression",
        [r"\bmachine learning\b", r"\bml\b", r"\blinear regression\b", r"\bscikit-learn\b", r"\bregression\b", r"\bdata science\b", r"\bmodel evaluation\b"],
        "Your roadmap emphasizes statistical modeling and foundational supervised machine learning workflows."
    ),
    (
        "topic-bayes-theorem",
        [r"\bprobability\b", r"\bstatistics\b", r"\bbayes(?:ian)?\b", r"\bprobabilistic\b", r"\bhypothesis testing\b"],
        "Data science and quantitative benchmarks require rigorous probabilistic and statistical foundations."
    ),
    (
        "topic-python-oop",
        [r"\bpython\b", r"\boop\b", r"\bobject-oriented\b", r"\bclasses\b", r"\bencapsulation\b"],
        "Object-oriented software architecture in Python is a fundamental building block in your technical roadmap."
    ),
    (
        "topic-trees",
        [r"\btrees?\b", r"\bdata structures\b", r"\bdsa\b", r"\balgorithms?\b", r"\bbinary tree\b", r"\bgraphs?\b"],
        "Data structures and algorithms form the core problem-solving foundation required across technical interview benchmarks."
    ),
    (
        "topic-deadlocks",
        [r"\boperating systems?\b", r"\bconcurrency\b", r"\bmultithreading\b", r"\bdeadlocks?\b", r"\bthreads?\b", r"\bmutex\b"],
        "Operating systems concepts, concurrency, and deadlock prevention are core systems engineering benchmarks."
    ),
    (
        "topic-java-collections",
        [r"\bjava\b", r"\bjcf\b", r"\bhashmap\b", r"\bcollections?\b", r"\bjvm\b", r"\bgenerics\b"],
        "Enterprise backend benchmarks require deep mastery of the Java Collections Framework and runtime complexity tradeoffs."
    ),
    (
        "topic-flip-flops",
        [r"\bdigital logic\b", r"\bcircuits?\b", r"\bflip-?flops?\b", r"\belectronics?\b", r"\bvlsi\b", r"\bhardware architecture\b"],
        "Hardware and sequential logic design fundamentals for electronics and computer engineering tracks."
    ),
    (
        "topic-time-and-work",
        [r"\baptitude\b", r"\bquantitative aptitude\b", r"\btime and work\b", r"\bquant\b", r"\bproblem solving\b"],
        "Quantitative reasoning and time-and-work problem solving for competitive placement assessments."
    ),
    (
        "topic-active-voice",
        [r"\bcommunication\b", r"\btechnical writing\b", r"\benglish\b", r"\bdocumentation\b", r"\bactive voice\b"],
        "Clear professional communication and active voice writing for technical documentation and engineering collaboration."
    ),
    (
        "topic-osi-tcpip",
        [r"\bnetworks?\b", r"\btcp/?ip\b", r"\bosi\b", r"\bsockets?\b", r"\bprotocols?\b", r"\bnetworking\b"],
        "Your roadmap emphasizes computer networking foundations, protocol stacks, and transport-layer diagnostics."
    ),
    (
        "topic-acid-transactions",
        [r"\bacid\b", r"\btransactions?\b", r"\bconcurrency\b", r"\bwal\b", r"\bisolation\b", r"\brdbms internals\b"],
        "Production backend reliability requires mastery of database transaction isolation levels and ACID guarantees."
    ),
    (
        "topic-git-branching",
        [r"\bgit\b", r"\bbranching\b", r"\bversion control\b", r"\bmerge\b", r"\bgithub\b", r"\bpr\b"],
        "Engineering team collaboration requires structured Git branching, commit DAG manipulation, and merge conflict resolution."
    ),
    (
        "topic-nodejs-event-loop",
        [r"\bnode(?:\.js)?\b", r"\bevent loop\b", r"\blibuv\b", r"\bexpress\b", r"\bnon-blocking\b"],
        "Asynchronous runtime architecture and non-blocking I/O in Node.js are core backend engineering requirements."
    ),
    (
        "topic-logistic-regression",
        [r"\blogistic regression\b", r"\bclassification\b", r"\bprecision\b", r"\brecall\b", r"\bf1\b", r"\broc\b", r"\bconfusion matrix\b"],
        "Supervised classification modeling and diagnostic metric evaluation are critical for your machine learning roadmap."
    ),
    (
        "topic-pandas-dataframes",
        [r"\bpandas\b", r"\bdataframes?\b", r"\bedf\b", r"\bdata wrangling\b", r"\bdata cleaning\b", r"\bdata analysis\b"],
        "Tabular data wrangling and exploratory data analysis with Pandas form the bedrock of production data engineering."
    ),
    (
        "topic-matrices",
        [r"\bmatrices\b", r"\bmatrix\b", r"\blinear algebra\b", r"\beigen\b", r"\bvectors?\b", r"\btransformations?\b"],
        "Rigorous vector space transformations and matrix decompositions underpin machine learning and computer graphics."
    ),
    (
        "topic-percentages",
        [r"\bpercentages?\b", r"\bprofit\b", r"\bloss\b", r"\bmultipliers?\b", r"\bcommercial math\b"],
        "Rapid quantitative problem-solving and multiplier arithmetic for competitive technical placement benchmarks."
    ),
    (
        "topic-star-method",
        [r"\bstar method\b", r"\bbehavioral\b", r"\binterview\b", r"\bleadership\b", r"\bsoft skills\b"],
        "Structuring compelling, evidence-based behavioral interview answers using the Situation, Task, Action, Result framework."
    ),
    (
        "topic-number-system",
        [r"\bnumber systems?\b", r"\bdivisibility\b", r"\blcm\b", r"\bhcf\b", r"\bprime factors?\b"],
        "Foundational numerical ability, divisibility rules, and rapid prime factorization for placement assessments."
    ),
    (
        "topic-ratio-proportion",
        [r"\bratios?\b", r"\bproportions?\b", r"\bmixtures?\b", r"\balligations?\b", r"\baverages?\b"],
        "Essential proportion math, weighted averages, and alligation techniques for quantitative rounds."
    ),
    (
        "topic-speed-distance",
        [r"\bspeed\b", r"\bdistance\b", r"\btrains?\b", r"\bboats?\b", r"\brelative speed\b"],
        "Relative speed calculations and object-crossing problems frequently tested in placement tests."
    ),
    (
        "topic-series-coding",
        [r"\bnumber series\b", r"\bletter series\b", r"\bcoding-?decoding\b", r"\bpattern recognition\b"],
        "Logical pattern recognition and alphanumeric progression reasoning for cognitive rounds."
    ),
    (
        "topic-syllogisms-deduction",
        [r"\bsyllogisms?\b", r"\bdeductive reasoning\b", r"\bvenn diagrams?\b", r"\blogical deduction\b"],
        "Formal deductive logic and Venn diagram reasoning for technical aptitude tests."
    ),
    (
        "topic-grammar-tenses",
        [r"\btenses?\b", r"\bsubject-verb\b", r"\bconcord\b", r"\berror spotting\b", r"\bgrammar\b"],
        "Rigorous grammatical accuracy and concord required for technical documentation and verbal screening."
    ),
    (
        "topic-voice-speech",
        [r"\bpassive voice\b", r"\breported speech\b", r"\bindirect speech\b", r"\bvoice and speech\b"],
        "High-impact sentence phrasing and professional communication clarity."
    ),
    (
        "topic-self-intro-hr",
        [r"\bself introduction\b", r"\belevator pitch\b", r"\bhr interview\b", r"\bbehavioral interview\b"],
        "Mastering the 90-second technical narrative and articulating career strengths for placement rounds."
    )
]

# Track-specific topic priority fallback lists (used if fewer than 3 topics match raw gaps)
TRACK_TOPIC_DEFAULTS = {
    "data science": ["topic-linear-regression", "topic-bayes-theorem", "topic-sql-joins", "topic-python-oop"],
    "frontend developer": ["topic-react-components", "topic-javascript-async", "topic-rest-apis"],
    "backend developer": ["topic-rest-apis", "topic-sql-joins", "topic-python-oop", "topic-trees"],
    "full stack developer": ["topic-react-components", "topic-javascript-async", "topic-rest-apis", "topic-sql-joins"],
    "software engineer": ["topic-trees", "topic-python-oop", "topic-sql-joins", "topic-deadlocks"]
}


def _match_topic_for_text(text: str) -> Optional[tuple]:
    """Matches text against topic patterns using strict regex word boundaries."""
    if not text:
        return None
    for topic_id, patterns, default_reason in TOPIC_PATTERNS:
        for pat in patterns:
            if re.search(pat, text, re.IGNORECASE):
                return (topic_id, default_reason)
    return None


def get_recommendations_for_submission(
    submission_id: Optional[str] = None
) -> Dict[str, Any]:
    """
    Get targeted study recommendations based on the candidate's verified career profile,
    skill gaps, and roadmap stages.

    Deterministic: Operates safely with 0 external LLM calls.
    Multi-user safe: All queries are strictly scoped to the submission_id.
    """
    recommended_topics = []
    seen_topic_ids = set()
    gap_skills = []
    target_role = "Software Engineering"
    verified_skills_count = 0
    has_profile = False
    unresolved_gap_skills = []

    if submission_id:
        # Check target_role from submissions table
        conn = get_db_connection()
        try:
            cursor = conn.cursor()
            cursor.execute("SELECT target_role FROM submissions WHERE id = ?", (submission_id,))
            s_row = cursor.fetchone()
            if s_row and s_row['target_role']:
                target_role = s_row['target_role']
        finally:
            conn.close()

        # 1. Fetch career profile and skill profile
        try:
            career_prof = get_career_profile(submission_id)
            if career_prof:
                has_profile = True
                if career_prof.target_role:
                    target_role = career_prof.target_role

            skill_prof = get_skill_profile(submission_id)
            if skill_prof:
                verified_skills_count = skill_prof.total_detected
        except Exception:
            pass

        # 2. Retrieve skill gaps
        try:
            gaps = get_skill_gaps(submission_id)
            for gap in gaps:
                if gap.status != "Demonstrated":
                    unresolved_gap_skills.append(gap)
                    gap_skills.append({
                        "name": gap.skill_name,
                        "priority": gap.priority_tier,
                        "reason": gap.why_it_matters or gap.priority_reason
                    })

                    # Match gap name to a study topic using strict word boundaries
                    match = _match_topic_for_text(gap.skill_name)
                    if not match:
                        # Try what_to_learn or why_it_matters if skill_name didn't match directly
                        match = _match_topic_for_text(gap.what_to_learn)

                    if match:
                        topic_id, default_reason = match
                        if topic_id not in seen_topic_ids:
                            t = get_topic(topic_id)
                            if t:
                                seen_topic_ids.add(topic_id)
                                grounded_reason = (
                                    f"Your career benchmark for {target_role} requires {gap.skill_name}. "
                                    f"{gap.why_it_matters or default_reason}"
                                )
                                recommended_topics.append({
                                    "id": t['id'],
                                    "title": t['title'],
                                    "slug": t['slug'],
                                    "summary": t['summary'],
                                    "est_minutes": t['est_minutes'],
                                    "difficulty": t['difficulty'],
                                    "subject_title": t.get('subject_title', ''),
                                    "course_title": t.get('course_title', ''),
                                    "matched_gap": gap.skill_name,
                                    "priority": gap.priority_tier,
                                    "why_recommended": grounded_reason
                                })
        except Exception:
            pass

        # 3. Retrieve roadmap stages to discover active / upcoming stage learning items
        try:
            roadmap = get_roadmap(submission_id)
            if roadmap and roadmap.stages:
                for stage in roadmap.stages:
                    if stage.status != 'completed':
                        stage_text = f"{stage.stage_title} {stage.what} {' '.join(stage.learn)}"
                        match = _match_topic_for_text(stage_text)
                        if match:
                            topic_id, default_reason = match
                            if topic_id not in seen_topic_ids:
                                t = get_topic(topic_id)
                                if t:
                                    seen_topic_ids.add(topic_id)
                                    grounded_reason = (
                                        f"Roadmap Stage {stage.stage_number} ({stage.stage_title}) focuses on this topic "
                                        f"to advance your {target_role} profile."
                                    )
                                    recommended_topics.append({
                                        "id": t['id'],
                                        "title": t['title'],
                                        "slug": t['slug'],
                                        "summary": t['summary'],
                                        "est_minutes": t['est_minutes'],
                                        "difficulty": t['difficulty'],
                                        "subject_title": t.get('subject_title', ''),
                                        "course_title": t.get('course_title', ''),
                                        "matched_gap": stage.stage_title,
                                        "priority": f"STAGE {stage.stage_number}",
                                        "why_recommended": grounded_reason
                                    })
        except Exception:
            pass

        # 4. If fewer than 3 topics matched, backfill using role-specific defaults (NOT random topics!)
        role_key = target_role.lower()
        matched_track = None
        for track_name in TRACK_TOPIC_DEFAULTS:
            if track_name in role_key:
                matched_track = track_name
                break

        if matched_track:
            for tid in TRACK_TOPIC_DEFAULTS[matched_track]:
                if len(recommended_topics) >= 4:
                    break
                if tid not in seen_topic_ids:
                    t = get_topic(tid)
                    if t:
                        seen_topic_ids.add(tid)
                        recommended_topics.append({
                            "id": t['id'],
                            "title": t['title'],
                            "slug": t['slug'],
                            "summary": t['summary'],
                            "est_minutes": t['est_minutes'],
                            "difficulty": t['difficulty'],
                            "subject_title": t.get('subject_title', ''),
                            "course_title": t.get('course_title', ''),
                            "matched_gap": f"{target_role} Core Competency",
                            "priority": "RECOMMENDED",
                            "why_recommended": f"Core technical foundation for {target_role} professionals."
                        })

    # If no submission or no profile exists, return universal starter topics with honest fallback metadata
    if not recommended_topics:
        starter_ids = ["topic-python-oop", "topic-sql-joins", "topic-trees"]
        for tid in starter_ids:
            t = get_topic(tid)
            if t:
                recommended_topics.append({
                    "id": t['id'],
                    "title": t['title'],
                    "slug": t['slug'],
                    "summary": t['summary'],
                    "est_minutes": t['est_minutes'],
                    "difficulty": t['difficulty'],
                    "subject_title": t.get('subject_title', ''),
                    "course_title": t.get('course_title', ''),
                    "matched_gap": "Foundational Engineering",
                    "priority": "CORE",
                    "why_recommended": "Universal foundational skill recommended for all engineering disciplines."
                })

    has_resume_link = bool(submission_id and (has_profile or gap_skills or verified_skills_count > 0))

    return {
        "has_resume_link": has_resume_link,
        "submission_id": submission_id,
        "target_role": target_role,
        "verified_skills_count": verified_skills_count,
        "gaps_count": len(gap_skills),
        "unresolved_gaps": [g.skill_name for g in unresolved_gap_skills[:5]],
        "recommended_topics": recommended_topics
    }
