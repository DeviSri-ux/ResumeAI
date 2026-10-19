"""
Evidence Collector Engine for Adaptive Learning Intelligence (Milestone 5).
Gathers empirical learning signals across Resume, Career Profile, Roadmap,
Study Center, Practice Center, and Quiz Center while guaranteeing strict user isolation.
"""

import re
from typing import Dict, Any, List, Optional, Tuple
from database.db import get_db_connection
from database.career_db import (
    get_career_profile,
    get_skill_gaps,
    get_roadmap,
    get_user_progress
)
from database.study_db import get_user_progress_for_topic
from database.practice_db import get_all_user_topic_progress
from database.quiz_db import (
    get_weak_concepts_for_user,
    get_strong_concepts_for_user,
    get_user_concept_performance,
    get_all_quiz_topics
)
from services.adaptive_learning.models import LearnerEvidence


# Canonical registry mapping the 22 multi-disciplinary curriculum topics across all 3 centers
CANONICAL_TOPICS_CATALOG = [
    {
        "canonical_id": "python-oop",
        "domain": "Programming",
        "title": "Python Object-Oriented Programming",
        "slug": "python-oop",
        "study_topic_id": "topic-python-oop",
        "practice_topic_id": "prac-python-oop",
        "quiz_topic_id": "quiz-python-oop",
        "patterns": [r"\bpython\b", r"\boop\b", r"\bobject-oriented\b", r"\bclasses\b", r"\bencapsulation\b", r"\binheritance\b"],
        "default_rationale": "Object-oriented architecture in Python is a foundational building block for backend and data engineering."
    },
    {
        "canonical_id": "javascript-async",
        "domain": "Programming",
        "title": "Asynchronous JavaScript & Event Loop",
        "slug": "javascript-async",
        "study_topic_id": "topic-javascript-async",
        "practice_topic_id": "prac-javascript-async",
        "quiz_topic_id": "quiz-javascript-async",
        "patterns": [r"\bjavascript\b", r"\bjs\b", r"\basync\b", r"\bpromises?\b", r"\bevent loop\b", r"\bes6\b"],
        "default_rationale": "Asynchronous JavaScript and event loop concurrency are essential for modern web applications."
    },
    {
        "canonical_id": "sql-joins",
        "domain": "Databases",
        "title": "SQL Joins & Relational Queries",
        "slug": "sql-joins",
        "study_topic_id": "topic-sql-joins",
        "practice_topic_id": "prac-sql-joins",
        "quiz_topic_id": "quiz-sql-joins",
        "patterns": [r"\bsql\b", r"\bdatabases?\b", r"\brelational\b", r"\bjoins?\b", r"\bpostgres\b", r"\bmysql\b", r"\brdbms\b"],
        "default_rationale": "Relational query composition and multi-table joins are critical for database interaction."
    },
    {
        "canonical_id": "react-components",
        "domain": "Frontend",
        "title": "React Components & State Architecture",
        "slug": "react-components",
        "study_topic_id": "topic-react-components",
        "practice_topic_id": "prac-react-components",
        "quiz_topic_id": "quiz-react-components",
        "patterns": [r"\breact\b", r"\breact\.js\b", r"\breactjs\b", r"\bcomponents?\b", r"\bhooks\b", r"\bfrontend\b"],
        "default_rationale": "React component architecture, state immutability, and hooks are core frontend requirements."
    },
    {
        "canonical_id": "linear-regression",
        "domain": "Machine Learning",
        "title": "Linear Regression & Gradient Descent",
        "slug": "linear-regression",
        "study_topic_id": "topic-linear-regression",
        "practice_topic_id": "prac-linear-regression",
        "quiz_topic_id": "quiz-linear-regression",
        "patterns": [r"\bmachine learning\b", r"\bml\b", r"\blinear regression\b", r"\bscikit-learn\b", r"\bgradient descent\b"],
        "default_rationale": "Statistical modeling, loss functions, and gradient descent underpin supervised machine learning."
    },
    {
        "canonical_id": "bayes-theorem",
        "domain": "Mathematics",
        "title": "Bayes' Theorem & Probabilistic Inference",
        "slug": "bayes-theorem",
        "study_topic_id": "topic-bayes-theorem",
        "practice_topic_id": "prac-bayes-theorem",
        "quiz_topic_id": "quiz-bayes-theorem",
        "patterns": [r"\bprobability\b", r"\bstatistics\b", r"\bbayes\b", r"\bprobabilistic\b", r"\bhypothesis testing\b"],
        "default_rationale": "Conditional probability and Bayesian inference are indispensable for quantitative and AI analysis."
    },
    {
        "canonical_id": "pandas-dataframes",
        "domain": "Data Science",
        "title": "Pandas DataFrames & Aggregations",
        "slug": "pandas-dataframes",
        "study_topic_id": "topic-pandas-dataframes",
        "practice_topic_id": "prac-pandas-dataframes",
        "quiz_topic_id": "quiz-pandas-dataframes",
        "patterns": [r"\bpandas\b", r"\bdataframes?\b", r"\bdata analysis\b", r"\bdata manipulation\b", r"\bdata science\b"],
        "default_rationale": "Tabular data manipulation and grouping operations in Pandas are foundational for data science."
    },
    {
        "canonical_id": "trees",
        "domain": "Computer Science",
        "title": "Binary Trees & Graph Traversals",
        "slug": "trees",
        "study_topic_id": "topic-trees",
        "practice_topic_id": None,
        "quiz_topic_id": "quiz-trees",
        "patterns": [r"\btrees?\b", r"\bdsa\b", r"\bdata structures\b", r"\bbst\b", r"\btraversals?\b", r"\bbinary tree\b"],
        "default_rationale": "Hierarchical data structures and depth-first traversals are required across algorithmic interviews."
    },
    {
        "canonical_id": "deadlocks",
        "domain": "Computer Science",
        "title": "Operating Systems & Deadlock Concurrency",
        "slug": "deadlocks",
        "study_topic_id": "topic-deadlocks",
        "practice_topic_id": None,
        "quiz_topic_id": "quiz-deadlocks",
        "patterns": [r"\boperating systems?\b", r"\bos\b", r"\bdeadlocks?\b", r"\bconcurrency\b", r"\bsemaphores?\b", r"\bmutex\b"],
        "default_rationale": "Resource allocation graphs, Coffman conditions, and deadlock prevention are core OS benchmarks."
    },
    {
        "canonical_id": "java-collections",
        "domain": "Programming",
        "title": "Java Collections Framework & Generics",
        "slug": "java-collections",
        "study_topic_id": "topic-java-collections",
        "practice_topic_id": None,
        "quiz_topic_id": "quiz-java-collections",
        "patterns": [r"\bjava\b", r"\bcollections\b", r"\bgenerics\b", r"\bhashmap\b", r"\barraylist\b"],
        "default_rationale": "Enterprise backend systems rely heavily on the Java Collections Framework contracts and time complexity."
    },
    {
        "canonical_id": "nodejs-event-loop",
        "domain": "Programming",
        "title": "Node.js Event Loop & Streams",
        "slug": "nodejs-event-loop",
        "study_topic_id": "topic-nodejs-event-loop",
        "practice_topic_id": "prac-nodejs-event-loop",
        "quiz_topic_id": "quiz-nodejs-event-loop",
        "patterns": [r"\bnode\b", r"\bnodejs\b", r"\bnode\.js\b", r"\bstreams?\b", r"\bbackend javascript\b"],
        "default_rationale": "Node.js non-blocking I/O and stream processing power scalable backend microservices."
    },
    {
        "canonical_id": "acid-transactions",
        "domain": "Databases",
        "title": "ACID Properties & Database Transactions",
        "slug": "acid-transactions",
        "study_topic_id": "topic-acid-transactions",
        "practice_topic_id": "prac-acid-transactions",
        "quiz_topic_id": "quiz-acid-transactions",
        "patterns": [r"\bacid\b", r"\btransactions?\b", r"\bisolation\b", r"\bconcurrency control\b", r"\bwal\b"],
        "default_rationale": "Database transaction isolation levels and durability guarantees ensure financial-grade data integrity."
    },
    {
        "canonical_id": "logistic-regression",
        "domain": "Machine Learning",
        "title": "Logistic Regression & Classification Metrics",
        "slug": "logistic-regression",
        "study_topic_id": "topic-logistic-regression",
        "practice_topic_id": "prac-logistic-regression",
        "quiz_topic_id": "quiz-logistic-regression",
        "patterns": [r"\blogistic regression\b", r"\bclassification\b", r"\broc\b", r"\bauc\b", r"\bprecision\b", r"\brecall\b"],
        "default_rationale": "Binary classification, cross-entropy loss, and ROC-AUC curve analysis are core machine learning standards."
    },
    {
        "canonical_id": "matrices",
        "domain": "Mathematics",
        "title": "Matrix Algebra & Linear Transformations",
        "slug": "matrices",
        "study_topic_id": "topic-matrices",
        "practice_topic_id": "prac-matrices",
        "quiz_topic_id": "quiz-matrices",
        "patterns": [r"\bmatrix\b", r"\bmatrices\b", r"\blinear algebra\b", r"\beigenvalues?\b", r"\bdot product\b"],
        "default_rationale": "Matrix operations and dimensional projections form the mathematical bedrock of graphics and neural networks."
    },
    {
        "canonical_id": "osi-tcpip",
        "domain": "Networks",
        "title": "OSI & TCP/IP Protocol Stack",
        "slug": "osi-tcpip",
        "study_topic_id": "topic-osi-tcpip",
        "practice_topic_id": "prac-osi-tcpip",
        "quiz_topic_id": "quiz-osi-tcpip",
        "patterns": [r"\bnetworks?\b", r"\bnetworking\b", r"\bosi\b", r"\btcp\b", r"\budp\b", r"\bip\b", r"\bhandshake\b"],
        "default_rationale": "Layered protocol encapsulation, TCP handshakes, and packet routing are essential for network resilience."
    },
    {
        "canonical_id": "rest-apis",
        "domain": "System Design",
        "title": "REST API Architecture & HTTP Contracts",
        "slug": "rest-apis",
        "study_topic_id": "topic-rest-apis",
        "practice_topic_id": "prac-rest-apis",
        "quiz_topic_id": "quiz-rest-apis",
        "patterns": [r"\brest\b", r"\brestful\b", r"\bapis?\b", r"\bhttp\b", r"\bmicroservices\b", r"\bendpoints?\b"],
        "default_rationale": "Designing idempotent, resource-oriented HTTP APIs is mandatory for modern backend software engineers."
    },
    {
        "canonical_id": "git-branching",
        "domain": "Tools",
        "title": "Git Branching, Rebasing & Merge Strategies",
        "slug": "git-branching",
        "study_topic_id": "topic-git-branching",
        "practice_topic_id": "prac-git-branching",
        "quiz_topic_id": "quiz-git-branching",
        "patterns": [r"\bgit\b", r"\bversion control\b", r"\bbranching\b", r"\bmerge\b", r"\brebase\b", r"\bgithub\b"],
        "default_rationale": "Distributed version control workflows, rebase hygiene, and conflict resolution are daily developer requirements."
    },
    {
        "canonical_id": "flip-flops",
        "domain": "Electronics",
        "title": "Sequential Logic & Flip-Flop Circuits",
        "slug": "flip-flops",
        "study_topic_id": "topic-flip-flops",
        "practice_topic_id": "prac-flip-flops",
        "quiz_topic_id": "quiz-flip-flops",
        "patterns": [r"\bflip-?flops?\b", r"\bsequential logic\b", r"\bcircuits?\b", r"\belectronics?\b", r"\bvlsi\b"],
        "default_rationale": "Clock-driven state retention, bistable multivibrators, and setup/hold times are hardware foundations."
    },
    {
        "canonical_id": "percentages",
        "domain": "Aptitude",
        "title": "Percentages, Profit & Quantitative Ratio",
        "slug": "percentages",
        "study_topic_id": "topic-percentages",
        "practice_topic_id": "prac-percentages",
        "quiz_topic_id": "quiz-percentages",
        "patterns": [r"\bpercentages?\b", r"\bprofit and loss\b", r"\bratios?\b", r"\baptitude\b", r"\bquant\b"],
        "default_rationale": "Rapid numerical calculation, percentage change, and margin analysis for placement exams."
    },
    {
        "canonical_id": "time-and-work",
        "domain": "Aptitude",
        "title": "Time, Work, Pipes & Cisterns",
        "slug": "time-and-work",
        "study_topic_id": "topic-time-and-work",
        "practice_topic_id": "prac-time-and-work",
        "quiz_topic_id": "quiz-time-and-work",
        "patterns": [r"\btime and work\b", r"\bwork and wages\b", r"\bpipes?\b", r"\befficiency\b"],
        "default_rationale": "Inverse variation and rate-of-work problem solving for technical screening tests."
    },
    {
        "canonical_id": "star-method",
        "domain": "Communication",
        "title": "STAR Behavioral Interview Framework",
        "slug": "star-method",
        "study_topic_id": "topic-star-method",
        "practice_topic_id": "prac-star-method",
        "quiz_topic_id": "quiz-star-method",
        "patterns": [r"\bstar\b", r"\bbehavioral\b", r"\binterview\b", r"\bsoft skills\b", r"\bcommunication\b"],
        "default_rationale": "Structuring Situation, Task, Action, and Result narratives to prove leadership and impact."
    },
    {
        "canonical_id": "active-voice",
        "domain": "Communication",
        "title": "Active Voice in Technical Writing",
        "slug": "active-voice",
        "study_topic_id": "topic-active-voice",
        "practice_topic_id": "prac-active-voice",
        "quiz_topic_id": "quiz-active-voice",
        "patterns": [r"\bactive voice\b", r"\btechnical writing\b", r"\bdocumentation\b", r"\bclarity\b", r"\bconciseness\b"],
        "default_rationale": "Writing high-impact, unambiguous technical documentation and resume accomplishment bullets."
    },
    {
        "canonical_id": "number-system",
        "domain": "Aptitude",
        "title": "Number Systems, Divisibility, LCM & HCF",
        "slug": "number-system-lcm-hcf-simplification",
        "study_topic_id": "topic-number-system",
        "practice_topic_id": "prac-number-system",
        "quiz_topic_id": "quiz-number-system",
        "patterns": [r"\bnumber systems?\b", r"\bdivisibility\b", r"\blcm\b", r"\bhcf\b", r"\bprime factors?\b"],
        "default_rationale": "Foundational numerical ability, divisibility rules, and rapid prime factorization for placement assessments."
    },
    {
        "canonical_id": "ratio-proportion",
        "domain": "Aptitude",
        "title": "Ratio, Proportion, Mixtures & Alligation",
        "slug": "ratio-proportion-averages-alligation",
        "study_topic_id": "topic-ratio-proportion",
        "practice_topic_id": "prac-ratio-proportion",
        "quiz_topic_id": "quiz-ratio-proportion",
        "patterns": [r"\bratios?\b", r"\bproportions?\b", r"\bmixtures?\b", r"\balligations?\b", r"\baverages?\b"],
        "default_rationale": "Essential proportion math, weighted averages, and alligation techniques for quantitative rounds."
    },
    {
        "canonical_id": "speed-distance",
        "domain": "Aptitude",
        "title": "Time, Speed, Distance & Trains",
        "slug": "speed-distance-trains-boats",
        "study_topic_id": "topic-speed-distance",
        "practice_topic_id": "prac-speed-distance",
        "quiz_topic_id": "quiz-speed-distance",
        "patterns": [r"\bspeed\b", r"\bdistance\b", r"\btrains?\b", r"\bboats?\b", r"\brelative speed\b"],
        "default_rationale": "Relative speed calculations and object-crossing problems frequently tested in placement tests."
    },
    {
        "canonical_id": "series-coding",
        "domain": "Aptitude",
        "title": "Series Completion & Coding-Decoding",
        "slug": "series-completion-coding-decoding",
        "study_topic_id": "topic-series-coding",
        "practice_topic_id": "prac-series-coding",
        "quiz_topic_id": "quiz-series-coding",
        "patterns": [r"\bnumber series\b", r"\bletter series\b", r"\bcoding-?decoding\b", r"\bpattern recognition\b"],
        "default_rationale": "Logical pattern recognition and alphanumeric progression reasoning for cognitive rounds."
    },
    {
        "canonical_id": "syllogisms-deduction",
        "domain": "Aptitude",
        "title": "Syllogisms & Deductive Reasoning",
        "slug": "syllogisms-deductive-reasoning",
        "study_topic_id": "topic-syllogisms-deduction",
        "practice_topic_id": "prac-syllogisms-deduction",
        "quiz_topic_id": "quiz-syllogisms-deduction",
        "patterns": [r"\bsyllogisms?\b", r"\bdeductive reasoning\b", r"\bvenn diagrams?\b", r"\blogical deduction\b"],
        "default_rationale": "Formal deductive logic and Venn diagram reasoning for technical aptitude tests."
    },
    {
        "canonical_id": "grammar-tenses",
        "domain": "English",
        "title": "Tenses & Subject-Verb Agreement",
        "slug": "tenses-subject-verb-agreement",
        "study_topic_id": "topic-grammar-tenses",
        "practice_topic_id": "prac-grammar-tenses",
        "quiz_topic_id": "quiz-grammar-tenses",
        "patterns": [r"\btenses?\b", r"\bsubject-verb\b", r"\bconcord\b", r"\berror spotting\b", r"\bgrammar\b"],
        "default_rationale": "Rigorous grammatical accuracy and concord required for technical documentation and verbal screening."
    },
    {
        "canonical_id": "voice-speech",
        "domain": "English",
        "title": "Active Voice & Reported Speech",
        "slug": "active-passive-voice-reported-speech",
        "study_topic_id": "topic-voice-speech",
        "practice_topic_id": "prac-voice-speech",
        "quiz_topic_id": "quiz-voice-speech",
        "patterns": [r"\bpassive voice\b", r"\breported speech\b", r"\bindirect speech\b", r"\bvoice and speech\b"],
        "default_rationale": "High-impact sentence phrasing and professional communication clarity."
    },
    {
        "canonical_id": "self-intro-hr",
        "domain": "English",
        "title": "Self-Introduction & HR Interview Pitch",
        "slug": "self-introduction-hr-interview-pitch",
        "study_topic_id": "topic-self-intro-hr",
        "practice_topic_id": "prac-self-intro-hr",
        "quiz_topic_id": "quiz-self-intro-hr",
        "patterns": [r"\bself introduction\b", r"\belevator pitch\b", r"\bhr interview\b", r"\bbehavioral interview\b"],
        "default_rationale": "Mastering the 90-second technical narrative and articulating career strengths for placement rounds."
    }
]


def match_topic_for_skill_gap(skill_name: str) -> Optional[Dict[str, Any]]:
    """Deterministically match a skill gap name to a canonical curriculum topic."""
    if not skill_name:
        return None
    cleaned = skill_name.strip().lower()
    for topic in CANONICAL_TOPICS_CATALOG:
        for pat in topic["patterns"]:
            if re.search(pat, cleaned):
                return topic
    return None


def collect_learner_evidence(
    user_id: str,
    submission_id: Optional[str] = None
) -> LearnerEvidence:
    """
    Collects multi-modal empirical learning signals across all subsystems.
    Enforces strict user and submission isolation.
    """
    evidence = LearnerEvidence(user_id=user_id, submission_id=submission_id)
    conn = get_db_connection()
    try:
        cursor = conn.cursor()

        # ---------------------------------------------------------------------
        # 1. Career & Resume Evidence (if submission exists)
        # ---------------------------------------------------------------------
        if submission_id:
            c_profile = get_career_profile(submission_id)
            if c_profile:
                evidence.has_resume = True
                evidence.target_role = c_profile.target_role or "Engineering Candidate"
                evidence.experience_level = getattr(c_profile, 'experience_level', 'Mid-Level') or 'Mid-Level'
                evidence.verified_skills = getattr(c_profile, 'current_strengths', []) or []
            
            # Fetch Skill Gaps
            gaps = get_skill_gaps(submission_id)
            for g in gaps:
                evidence.skill_gaps.append({
                    "id": g.id,
                    "skill_name": g.skill_name,
                    "priority_tier": g.priority_tier,
                    "status": g.status,
                    "why_it_matters": g.why_it_matters,
                    "what_to_learn": g.what_to_learn,
                    "what_to_practice": g.what_to_practice
                })

            # Fetch Roadmap Info
            rm = get_roadmap(submission_id)
            if rm:
                current_stage_items = []
                cursor.execute(
                    "SELECT * FROM roadmap_items WHERE submission_id = ? AND stage_number = ? ORDER BY id",
                    (submission_id, rm.current_stage)
                )
                for row in cursor.fetchall():
                    current_stage_items.append(dict(row))

                evidence.roadmap_info = {
                    "current_stage": rm.current_stage,
                    "total_stages": rm.total_stages,
                    "completion_percentage": rm.completion_percentage,
                    "current_stage_items": current_stage_items
                }

        # ---------------------------------------------------------------------
        # 2. Study Center Evidence
        # ---------------------------------------------------------------------
        cursor.execute(
            "SELECT * FROM study_user_progress WHERE user_id = ?",
            (user_id,)
        )
        for row in cursor.fetchall():
            d = dict(row)
            evidence.study_progress[d['topic_id']] = {
                "status": d.get('status', 'not_started'),
                "mastery_percentage": d.get('mastery_percentage', 0.0),
                "understanding_score": d.get('understanding_score', 0.0),
                "read_completed": bool(d.get('read_completed')),
                "check_completed": bool(d.get('check_completed')),
                "check_score": d.get('check_score', 0.0),
                "last_studied_at": d.get('last_studied_at')
            }

        # ---------------------------------------------------------------------
        # 3. Practice Center Evidence
        # ---------------------------------------------------------------------
        cursor.execute(
            "SELECT * FROM practice_user_topic_progress WHERE user_id = ?",
            (user_id,)
        )
        for row in cursor.fetchall():
            d = dict(row)
            evidence.practice_progress[d['topic_id']] = {
                "mastery_percentage": d.get('mastery_percentage', 0.0),
                "exercises_attempted": d.get('total_exercises_attempted', 0),
                "exercises_correct": d.get('total_exercises_correct', 0),
                "best_accuracy": d.get('best_accuracy', 0.0),
                "recent_accuracy": d.get('recent_accuracy', 0.0),
                "last_practiced_at": d.get('last_practiced_at')
            }

        # ---------------------------------------------------------------------
        # 4. Quiz Center Evidence & Weak/Strong Concepts
        # ---------------------------------------------------------------------
        cursor.execute(
            """
            SELECT qs.topic_id, COUNT(qs.id) as sessions_count, AVG(qs.accuracy) as avg_accuracy,
                   MAX(qs.completed_at) as last_completed
            FROM quiz_sessions qs
            WHERE qs.user_id = ? AND qs.status = 'completed'
            GROUP BY qs.topic_id
            """,
            (user_id,)
        )
        for row in cursor.fetchall():
            d = dict(row)
            if d.get('topic_id'):
                evidence.quiz_performance[d['topic_id']] = {
                    "sessions_count": d.get('sessions_count', 0),
                    "avg_accuracy": round(float(d.get('avg_accuracy') or 0.0), 1),
                    "last_completed": d.get('last_completed')
                }

        # Concept-Level Performance Breakdown (<60% weak, >=80% strong)
        cursor.execute(
            "SELECT * FROM quiz_concept_performance WHERE user_id = ? ORDER BY accuracy ASC",
            (user_id,)
        )
        for row in cursor.fetchall():
            d = dict(row)
            acc = float(d.get('accuracy', 0.0))
            attempts = int(d.get('total_attempts', 0))
            concept_record = {
                "topic_id": d.get('topic_id'),
                "concept_id": d.get('concept_id'),
                "concept_name": d.get('concept_name'),
                "total_attempts": attempts,
                "correct_attempts": int(d.get('correct_attempts', 0)),
                "accuracy": round(acc, 1),
                "last_tested_at": d.get('last_tested_at')
            }
            if attempts > 0 and acc < 60.0:
                evidence.weak_concepts.append(concept_record)
            elif attempts > 0 and acc >= 80.0:
                evidence.strong_concepts.append(concept_record)

        # ---------------------------------------------------------------------
        # 5. Recent Activity Log (Cross-Subsystem Recency)
        # ---------------------------------------------------------------------
        cursor.execute(
            """
            SELECT 'quiz' as src, topic_id, score, accuracy, completed_at as activity_time
            FROM quiz_sessions
            WHERE user_id = ? AND status = 'completed'
            UNION ALL
            SELECT 'practice' as src, topic_id, correct_count as score, 
                   CAST(correct_count AS REAL) / MAX(total_questions, 1) * 100 as accuracy, completed_at as activity_time
            FROM practice_sessions
            WHERE user_id = ? AND status = 'completed'
            ORDER BY activity_time DESC LIMIT 10
            """,
            (user_id, user_id)
        )
        for row in cursor.fetchall():
            evidence.recent_activity.append(dict(row))

        return evidence
    finally:
        conn.close()
