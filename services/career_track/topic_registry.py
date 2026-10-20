"""
Universal Topic Identity Registry & Roadmap Learning Bridge for ResumeAI.
Provides stable, canonical topic mappings across:
- Personalized Career Roadmap (stage_number, sequence_order)
- Universal Study Center (study_topic_id, study_slug)
- Adaptive Practice Center (practice_topic_id, practice_slug)
- Quiz Center (quiz_topic_id, quiz_slug)

Ensures:
Roadmap Topic <==> Study Topic <==> Practice Topic <==> Quiz Topic
Single Source of Truth for required career learning.
"""

from typing import Dict, Any, List, Optional
import re

# Canonical Master Registry of 30 Universal Topics
MASTER_TOPICS_CATALOG: Dict[str, Dict[str, Any]] = {
    # -------------------------------------------------------------------------
    # Programming & Software Development
    # -------------------------------------------------------------------------
    "topic-python-oop": {
        "id": "topic-python-oop",
        "title": "Python OOP: Classes, Objects & Encapsulation",
        "slug": "python-classes-and-objects",
        "domain": "Programming",
        "practice_id": "prac-python-oop",
        "practice_slug": "python-oop",
        "quiz_id": "quiz-python-oop",
        "quiz_slug": "python-oop",
        "course_id": "course-python-mastery",
        "subject_id": "subj-python-core",
        "summary": "Master object-oriented programming in Python, class syntax, methods, encapsulation, inheritance, and dunder protocols.",
        "why": "Object-oriented software architecture is the foundational building block for clean, maintainable backend code and engineering design patterns.",
        "keywords": ["python", "oop", "classes", "objects", "encapsulation", "inheritance", "polymorphism"]
    },
    "topic-javascript-async": {
        "id": "topic-javascript-async",
        "title": "Asynchronous JavaScript: Promises & Async/Await",
        "slug": "asynchronous-javascript-promises-and-async-await",
        "domain": "Programming",
        "practice_id": "prac-javascript-async",
        "practice_slug": "javascript-async",
        "quiz_id": "quiz-javascript-async",
        "quiz_slug": "javascript-async",
        "course_id": "course-web-development",
        "subject_id": "subj-javascript-core",
        "summary": "Master asynchronous JavaScript execution, callback queues, microtask queue, Promise lifecycle, and async/await syntax.",
        "why": "Modern web applications require asynchronous programming to interact with APIs, databases, and handle non-blocking event loops.",
        "keywords": ["javascript", "async", "promises", "async/await", "event loop", "callbacks", "es6"]
    },
    "topic-react-components": {
        "id": "topic-react-components",
        "title": "React Components, Props & Hooks",
        "slug": "react-components-props-and-hooks",
        "domain": "Programming",
        "practice_id": "prac-react-components",
        "practice_slug": "react-components",
        "quiz_id": "quiz-react-components",
        "quiz_slug": "react-components",
        "course_id": "course-web-development",
        "subject_id": "subj-frontend-frameworks",
        "summary": "Architect scalable UI components using functional React components, props, state management with useState, and lifecycle with useEffect.",
        "why": "React is the standard modern frontend library used by top tech teams to construct scalable and interactive user interfaces.",
        "keywords": ["react", "components", "props", "hooks", "useState", "useEffect", "jsx", "frontend"]
    },
    "topic-nodejs-event-loop": {
        "id": "topic-nodejs-event-loop",
        "title": "Node.js Event Loop & Libuv Architecture",
        "slug": "nodejs-event-loop-and-architecture",
        "domain": "Programming",
        "practice_id": "prac-nodejs-event-loop",
        "practice_slug": "nodejs-event-loop",
        "quiz_id": "quiz-nodejs-event-loop",
        "quiz_slug": "nodejs-event-loop",
        "course_id": "course-web-development",
        "subject_id": "subj-backend-systems",
        "summary": "Understand single-threaded concurrency in Node.js, event loop phases (timers, poll, check), and libuv worker thread pool.",
        "why": "Production Node.js backends require in-depth understanding of the event loop to avoid CPU-bound blocking and ensure high throughput.",
        "keywords": ["node.js", "nodejs", "event loop", "libuv", "backend", "concurrency", "streams"]
    },
    "topic-rest-apis": {
        "id": "topic-rest-apis",
        "title": "RESTful APIs: HTTP Methods & Status Codes",
        "slug": "restful-apis-http-methods-and-architecture",
        "domain": "Programming",
        "practice_id": "prac-rest-apis",
        "practice_slug": "rest-apis",
        "quiz_id": "quiz-rest-apis",
        "quiz_slug": "rest-apis",
        "course_id": "course-web-development",
        "subject_id": "subj-backend-systems",
        "summary": "Design and consume production-grade REST APIs, resource naming conventions, HTTP verbs, status codes, and JSON serialization.",
        "why": "REST APIs connect client applications to server databases and microservices; proper API design is a fundamental engineering competency.",
        "keywords": ["rest", "api", "restful", "http", "status codes", "json", "postman", "endpoints"]
    },
    "topic-git-branching": {
        "id": "topic-git-branching",
        "title": "Git Branching, Merges & Conflict Resolution",
        "slug": "git-branching-and-merge-conflicts",
        "domain": "Programming",
        "practice_id": "prac-git-branching",
        "practice_slug": "git-branching-conflicts",
        "quiz_id": "quiz-git-branching",
        "quiz_slug": "git-branching-conflicts",
        "course_id": "course-software-engineering",
        "subject_id": "subj-version-control",
        "summary": "Master Git DAG concepts, branching strategies, fast-forward vs three-way merges, rebase workflows, and manual merge conflict resolution.",
        "why": "Every professional software team collaborates using distributed version control; Git hygiene is a baseline prerequisite for engineering roles.",
        "keywords": ["git", "github", "branching", "merge", "rebase", "conflict resolution", "version control"]
    },
    "topic-java-collections": {
        "id": "topic-java-collections",
        "title": "Java Collections Framework & Generics",
        "slug": "java-collections-and-generics",
        "domain": "Programming",
        "practice_id": "prac-java-collections",
        "practice_slug": "java-collections",
        "quiz_id": "quiz-java-collections",
        "quiz_slug": "java-collections",
        "course_id": "course-java-enterprise",
        "subject_id": "subj-java-core",
        "summary": "Explore ArrayList, LinkedList, HashSet, TreeSet, HashMap, and ConcurrentHashMap with Big-O time and space tradeoffs.",
        "why": "Enterprise backend applications heavily depend on Java Collections; technical interviews frequently assess internal HashMap implementations.",
        "keywords": ["java", "collections", "hashmap", "arraylist", "generics", "jvm", "sets", "lists"]
    },

    # -------------------------------------------------------------------------
    # Databases & Data Engineering
    # -------------------------------------------------------------------------
    "topic-sql-joins": {
        "id": "topic-sql-joins",
        "title": "SQL Joins: Combining Relational Data",
        "slug": "sql-joins-inner-left-right-outer",
        "domain": "Databases",
        "practice_id": "prac-sql-joins",
        "practice_slug": "sql-joins",
        "quiz_id": "quiz-sql-joins",
        "quiz_slug": "sql-joins",
        "course_id": "course-database-systems",
        "subject_id": "subj-sql-querying",
        "summary": "Master relational querying across tables using INNER JOIN, LEFT JOIN, RIGHT JOIN, FULL OUTER JOIN, and CROSS JOIN.",
        "why": "Relational data extraction is required across every technical role from backend development to data analytics and data science.",
        "keywords": ["sql", "joins", "inner join", "left join", "relational", "database", "postgres", "mysql"]
    },
    "topic-acid-transactions": {
        "id": "topic-acid-transactions",
        "title": "ACID Properties & Database Transactions",
        "slug": "acid-properties-and-transactions",
        "domain": "Databases",
        "practice_id": "prac-acid-transactions",
        "practice_slug": "acid-transactions",
        "quiz_id": "quiz-acid-transactions",
        "quiz_slug": "acid-transactions",
        "course_id": "course-database-systems",
        "subject_id": "subj-database-internals",
        "summary": "Understand Atomicity, Consistency, Isolation, and Durability, write-ahead logging (WAL), and concurrency isolation levels.",
        "why": "Financial, e-commerce, and enterprise applications rely on transaction guarantees to prevent race conditions and dirty reads.",
        "keywords": ["acid", "transactions", "atomicity", "consistency", "isolation", "durability", "wal", "concurrency"]
    },

    # -------------------------------------------------------------------------
    # Computer Science Foundations & Systems
    # -------------------------------------------------------------------------
    "topic-trees": {
        "id": "topic-trees",
        "title": "Binary Trees & Traversals",
        "slug": "binary-trees-and-traversals",
        "domain": "Computer Science Core",
        "practice_id": "prac-trees",
        "practice_slug": "binary-trees",
        "quiz_id": "quiz-trees",
        "quiz_slug": "binary-trees",
        "course_id": "course-data-structures",
        "subject_id": "subj-non-linear-ds",
        "summary": "Understand hierarchical tree representations, binary search trees (BST), in-order, pre-order, post-order, and level-order traversals.",
        "why": "Hierarchical data structures power databases, file systems, syntax trees, and technical coding interview problem solving.",
        "keywords": ["trees", "binary tree", "bst", "traversals", "dfs", "bfs", "dsa", "algorithms"]
    },
    "topic-deadlocks": {
        "id": "topic-deadlocks",
        "title": "Deadlocks & Coffman Conditions",
        "slug": "operating-systems-deadlocks",
        "domain": "Computer Science Core",
        "practice_id": "prac-deadlocks",
        "practice_slug": "os-deadlocks",
        "quiz_id": "quiz-deadlocks",
        "quiz_slug": "os-deadlocks",
        "course_id": "course-operating-systems",
        "subject_id": "subj-os-concurrency",
        "summary": "Analyze mutual exclusion, hold and wait, no preemption, and circular wait, plus deadlock prevention, avoidance, and recovery.",
        "why": "High-performance multi-threaded servers and distributed systems must avoid resource deadlocks to maintain 99.99% uptime.",
        "keywords": ["deadlocks", "coffman conditions", "concurrency", "operating systems", "mutex", "resource allocation"]
    },
    "topic-osi-tcpip": {
        "id": "topic-osi-tcpip",
        "title": "OSI Model & TCP/IP Protocol Suite",
        "slug": "osi-model-and-tcpip-protocol-suite",
        "domain": "Computer Science Core",
        "practice_id": "prac-osi-tcpip",
        "practice_slug": "osi-tcpip-protocol-suite",
        "quiz_id": "quiz-osi-tcpip",
        "quiz_slug": "osi-tcpip-protocol-suite",
        "course_id": "course-computer-networks",
        "subject_id": "subj-network-layers",
        "summary": "Master the 7 layers of the OSI model and 4 layers of TCP/IP, packet encapsulation, TCP three-way handshake, and UDP tradeoffs.",
        "why": "Network diagnostics, distributed systems, web architectures, and cloud services operate on the foundation of the TCP/IP stack.",
        "keywords": ["osi", "tcp/ip", "networking", "protocols", "tcp", "udp", "ip addressing", "socket"]
    },
    "topic-flip-flops": {
        "id": "topic-flip-flops",
        "title": "Flip-Flops: SR, D, JK & T",
        "slug": "flip-flops-and-sequential-logic",
        "domain": "Electronics & Hardware",
        "practice_id": "prac-flip-flops",
        "practice_slug": "flip-flops",
        "quiz_id": "quiz-flip-flops",
        "quiz_slug": "flip-flops",
        "course_id": "course-digital-electronics",
        "subject_id": "subj-sequential-circuits",
        "summary": "Understand bistable multivibrators, clocking, truth tables, excitation tables, and timing diagrams for sequential logic design.",
        "why": "Flip-flops are the elementary memory cells inside registers, SRAM, microprocessors, and digital hardware architectures.",
        "keywords": ["flip-flops", "digital logic", "sequential circuits", "hardware", "registers", "clock"]
    },

    # -------------------------------------------------------------------------
    # Data Science & Machine Learning
    # -------------------------------------------------------------------------
    "topic-linear-regression": {
        "id": "topic-linear-regression",
        "title": "Linear Regression & Gradient Descent",
        "slug": "linear-regression-and-gradient-descent",
        "domain": "Data Science & AI",
        "practice_id": "prac-linear-regression",
        "practice_slug": "linear-regression",
        "quiz_id": "quiz-linear-regression",
        "quiz_slug": "linear-regression",
        "course_id": "course-machine-learning",
        "subject_id": "subj-supervised-learning",
        "summary": "Derive Ordinary Least Squares (OLS), loss functions (MSE), learning rates, batch gradient descent, and evaluation metrics (R2, RMSE).",
        "why": "Linear regression is the foundational baseline for all supervised predictive modeling and algorithmic optimization.",
        "keywords": ["linear regression", "machine learning", "gradient descent", "regression", "scikit-learn", "rmse", "r2"]
    },
    "topic-logistic-regression": {
        "id": "topic-logistic-regression",
        "title": "Logistic Regression & Classification Metrics",
        "slug": "logistic-regression-and-classification",
        "domain": "Data Science & AI",
        "practice_id": "prac-logistic-regression",
        "practice_slug": "logistic-regression-metrics",
        "quiz_id": "quiz-logistic-regression",
        "quiz_slug": "logistic-regression-metrics",
        "course_id": "course-machine-learning",
        "subject_id": "subj-classification-metrics",
        "summary": "Master the sigmoid activation function, log-loss (cross-entropy), decision thresholds, confusion matrices, ROC-AUC, and F1-score.",
        "why": "Classification is the most widely deployed ML task across fraud detection, medical diagnosis, recommendation, and NLP.",
        "keywords": ["logistic regression", "classification", "sigmoid", "roc-auc", "f1-score", "precision", "recall"]
    },
    "topic-pandas-dataframes": {
        "id": "topic-pandas-dataframes",
        "title": "Pandas DataFrames: Filtering, Indexing & Aggregations",
        "slug": "pandas-dataframes-and-data-wrangling",
        "domain": "Data Science & AI",
        "practice_id": "prac-pandas-dataframes",
        "practice_slug": "pandas-dataframes",
        "quiz_id": "quiz-pandas-dataframes",
        "quiz_slug": "pandas-dataframes",
        "course_id": "course-data-science",
        "subject_id": "subj-data-wrangling",
        "summary": "Perform vectorized data manipulation, boolean masking, loc/iloc indexing, groupby aggregations, and missing value imputation.",
        "why": "80% of data science work involves data cleaning and feature preparation; Pandas is the industry standard tabular data manipulation toolkit.",
        "keywords": ["pandas", "dataframe", "data wrangling", "groupby", "python data science", "cleaning"]
    },
    "topic-bayes-theorem": {
        "id": "topic-bayes-theorem",
        "title": "Bayes' Theorem & Inference",
        "slug": "bayes-theorem-and-conditional-probability",
        "domain": "Mathematics & Statistics",
        "practice_id": "prac-bayes-theorem",
        "practice_slug": "bayes-theorem",
        "quiz_id": "quiz-bayes-theorem",
        "quiz_slug": "bayes-theorem",
        "course_id": "course-applied-mathematics",
        "subject_id": "subj-probability",
        "summary": "Calculate conditional probabilities, prior and posterior distributions, likelihood, and apply Bayes' rule to diagnostic tests.",
        "why": "Probabilistic reasoning and Bayesian inference are critical for machine learning algorithms, A/B testing, and decision under uncertainty.",
        "keywords": ["bayes", "probability", "statistics", "conditional probability", "prior", "posterior", "inference"]
    },
    "topic-matrices": {
        "id": "topic-matrices",
        "title": "Matrices & Linear Transformations",
        "slug": "matrices-and-linear-transformations",
        "domain": "Mathematics & Statistics",
        "practice_id": "prac-matrices",
        "practice_slug": "matrices-linear-algebra",
        "quiz_id": "quiz-matrices",
        "quiz_slug": "matrices-linear-algebra",
        "course_id": "course-applied-mathematics",
        "subject_id": "subj-linear-algebra",
        "summary": "Perform matrix multiplication, compute determinants, eigenvalues, eigenvectors, and understand geometric transformations.",
        "why": "Linear algebra is the mathematical engine behind neural networks, computer graphics, dimensionality reduction (PCA), and computer vision.",
        "keywords": ["matrices", "linear algebra", "eigenvalues", "vectors", "determinants", "transformations"]
    },

    # -------------------------------------------------------------------------
    # Quantitative Aptitude & Placement
    # -------------------------------------------------------------------------
    "topic-time-and-work": {
        "id": "topic-time-and-work",
        "title": "Time and Work: The LCM Method",
        "slug": "time-and-work-problems",
        "domain": "Quantitative Aptitude",
        "practice_id": "prac-time-and-work",
        "practice_slug": "time-and-work",
        "quiz_id": "quiz-time-and-work",
        "quiz_slug": "time-and-work",
        "course_id": "course-quantitative-aptitude",
        "subject_id": "subj-arithmetic-speed",
        "summary": "Solve complex work efficiency, alternate day work, and pipes and cisterns problems rapidly using the total-work LCM approach.",
        "why": "Time and work is one of the highest-weightage topics in corporate recruitment, campus placement, and technical aptitude screenings.",
        "keywords": ["time and work", "aptitude", "lcm method", "pipes and cisterns", "efficiency", "placement"]
    },
    "topic-number-system": {
        "id": "topic-number-system",
        "title": "Number Systems, Divisibility, LCM & HCF",
        "slug": "number-system-lcm-hcf-simplification",
        "domain": "Quantitative Aptitude",
        "practice_id": "prac-number-system",
        "practice_slug": "number-system-lcm-hcf-simplification",
        "quiz_id": "quiz-number-system",
        "quiz_slug": "number-system-lcm-hcf-simplification",
        "course_id": "course-quantitative-aptitude",
        "subject_id": "subj-number-systems",
        "summary": "Master prime factorization, divisibility rules (2 through 13), cyclicity of units digits, remainder theorems, and LCM/HCF applications.",
        "why": "Number system properties form the logical foundation of quantitative problem solving and cryptography.",
        "keywords": ["number system", "lcm", "hcf", "divisibility", "remainders", "aptitude"]
    },
    "topic-percentages": {
        "id": "topic-percentages",
        "title": "Percentages, Multipliers, Profit & Loss",
        "slug": "percentages-profit-and-loss",
        "domain": "Quantitative Aptitude",
        "practice_id": "prac-percentages",
        "practice_slug": "percentages-profit-loss",
        "quiz_id": "quiz-percentages",
        "quiz_slug": "percentages-profit-loss",
        "course_id": "course-quantitative-aptitude",
        "subject_id": "subj-commercial-math",
        "summary": "Use fractional multipliers, percentage change tricks, successive percentage shortcuts, markup, and discount calculations.",
        "why": "Business metrics, ROI, error rates, and corporate placement tests rely on percentage shortcuts and commercial arithmetic.",
        "keywords": ["percentages", "profit and loss", "multipliers", "discounts", "aptitude", "commercial math"]
    },
    "topic-ratio-proportion": {
        "id": "topic-ratio-proportion",
        "title": "Ratio, Proportion, Averages & Mixtures",
        "slug": "ratio-proportion-averages-mixtures",
        "domain": "Quantitative Aptitude",
        "practice_id": "prac-ratio-proportion",
        "practice_slug": "ratio-proportion-averages-alligation",
        "quiz_id": "quiz-ratio-proportion",
        "quiz_slug": "ratio-proportion-averages-alligation",
        "course_id": "course-quantitative-aptitude",
        "subject_id": "subj-proportions-mixtures",
        "summary": "Apply ratio scaling, weighted averages, and alligation cross-diagrams to solve complex mixture and partnership problems.",
        "why": "Ratios and weighted averages are core problem-solving models for resource allocation and data interpretation.",
        "keywords": ["ratio", "proportion", "averages", "alligation", "mixtures", "aptitude"]
    },
    "topic-speed-distance": {
        "id": "topic-speed-distance",
        "title": "Time, Speed & Distance, Trains & Relative Speed",
        "slug": "time-speed-distance-trains-boats",
        "domain": "Quantitative Aptitude",
        "practice_id": "prac-speed-distance",
        "practice_slug": "speed-distance-trains-boats",
        "quiz_id": "quiz-speed-distance",
        "quiz_slug": "speed-distance-trains-boats",
        "course_id": "course-quantitative-aptitude",
        "subject_id": "subj-kinematics-speed",
        "summary": "Master unit conversions (km/h to m/s), average speed formulas, relative speed in trains, and downstream/upstream boat problems.",
        "why": "Kinematics questions test structured mathematical modeling and rapid calculation skills under time pressure.",
        "keywords": ["speed", "distance", "trains", "boats", "relative speed", "aptitude"]
    },
    "topic-series-coding": {
        "id": "topic-series-coding",
        "title": "Number & Letter Series, Coding-Decoding",
        "slug": "series-completion-and-coding-decoding",
        "domain": "Logical Reasoning",
        "practice_id": "prac-series-coding",
        "practice_slug": "series-completion-coding-decoding",
        "quiz_id": "quiz-series-coding",
        "quiz_slug": "series-completion-coding-decoding",
        "course_id": "course-logical-reasoning",
        "subject_id": "subj-pattern-recognition",
        "summary": "Decipher arithmetic, geometric, alternating, and Fibonacci-style series patterns, alphabet position indices, and substitution ciphers.",
        "why": "Pattern recognition and deductive indexing test mental agility and algorithmic thinking required in programming.",
        "keywords": ["series", "coding decoding", "patterns", "reasoning", "logical reasoning"]
    },
    "topic-syllogisms-deduction": {
        "id": "topic-syllogisms-deduction",
        "title": "Syllogisms & Deductive Reasoning",
        "slug": "syllogisms-and-deductive-logic",
        "domain": "Logical Reasoning",
        "practice_id": "prac-syllogisms-deduction",
        "practice_slug": "syllogisms-deductive-reasoning",
        "quiz_id": "quiz-syllogisms-deduction",
        "quiz_slug": "syllogisms-deductive-reasoning",
        "course_id": "course-logical-reasoning",
        "subject_id": "subj-deductive-logic",
        "summary": "Construct minimal Venn diagram models for categorical propositions (All, Some, No, Some-Not) and avoid deductive fallacies.",
        "why": "Logical rigor and Boolean truth evaluation are identical to software conditional branch validation.",
        "keywords": ["syllogisms", "deductive reasoning", "venn diagrams", "logic", "reasoning"]
    },

    # -------------------------------------------------------------------------
    # Professional English & Career Communication
    # -------------------------------------------------------------------------
    "topic-grammar-tenses": {
        "id": "topic-grammar-tenses",
        "title": "Grammar Mastery: Tenses & Subject-Verb Agreement",
        "slug": "grammar-tenses-subject-verb-agreement",
        "domain": "Professional Communication",
        "practice_id": "prac-grammar-tenses",
        "practice_slug": "tenses-subject-verb-agreement",
        "quiz_id": "quiz-grammar-tenses",
        "quiz_slug": "tenses-subject-verb-agreement",
        "course_id": "course-professional-english",
        "subject_id": "subj-grammar-foundations",
        "summary": "Master compound subjects, collective nouns, inverted word order, and precise tense consistency in professional writing.",
        "why": "Grammatical precision in technical proposals, bug reports, and emails directly influences professional credibility.",
        "keywords": ["grammar", "tenses", "subject verb agreement", "english", "communication"]
    },
    "topic-active-voice": {
        "id": "topic-active-voice",
        "title": "Active Voice in Technical Writing",
        "slug": "active-vs-passive-voice-in-technical-writing",
        "domain": "Professional Communication",
        "practice_id": "prac-active-voice",
        "practice_slug": "active-voice",
        "quiz_id": "quiz-active-voice",
        "quiz_slug": "active-voice",
        "course_id": "course-professional-english",
        "subject_id": "subj-technical-writing",
        "summary": "Transform passive, bureaucratic sentences into crisp, impactful active-voice statements that highlight ownership and measurable outcomes.",
        "why": "Strong resume bullet points and architecture documentation require concise active voice to communicate measurable engineering impact.",
        "keywords": ["active voice", "technical writing", "resume writing", "passive voice", "communication"]
    },
    "topic-voice-speech": {
        "id": "topic-voice-speech",
        "title": "Active vs Passive Voice & Technical Precision",
        "slug": "active-passive-voice-and-reported-speech",
        "domain": "Professional Communication",
        "practice_id": "prac-voice-speech",
        "practice_slug": "active-passive-voice-reported-speech",
        "quiz_id": "quiz-voice-speech",
        "quiz_slug": "active-passive-voice-reported-speech",
        "course_id": "course-professional-english",
        "subject_id": "subj-technical-writing",
        "summary": "Master reported speech rules, tense shifting, indirect quotations, and strategic passive voice in incident postmortems.",
        "why": "Technical incident reports and executive communications require objective, precise reported speech and tone modulation.",
        "keywords": ["reported speech", "voice", "technical precision", "communication", "english"]
    },
    "topic-self-intro-hr": {
        "id": "topic-self-intro-hr",
        "title": "Self-Introduction & HR Technical Pitch",
        "slug": "self-introduction-and-hr-communication",
        "domain": "Career Readiness",
        "practice_id": "prac-self-intro-hr",
        "practice_slug": "self-introduction-hr-interview-pitch",
        "quiz_id": "quiz-self-intro-hr",
        "quiz_slug": "self-introduction-hr-interview-pitch",
        "course_id": "course-career-readiness",
        "subject_id": "subj-interview-readiness",
        "summary": "Structure a compelling 90-second 'Tell me about yourself' pitch connecting your background, key technical strengths, and target role.",
        "why": "The opening self-introduction sets the tone for both behavioral and technical interviews with hiring managers.",
        "keywords": ["self introduction", "hr interview", "pitch", "elevator pitch", "career"]
    },
    "topic-star-method": {
        "id": "topic-star-method",
        "title": "The STAR Method for Engineering Behavioral Interviews",
        "slug": "star-interview-methodology",
        "domain": "Career Readiness",
        "practice_id": "prac-star-method",
        "practice_slug": "star-interview-practice",
        "quiz_id": "quiz-star-method",
        "quiz_slug": "star-interview-practice",
        "course_id": "course-career-readiness",
        "subject_id": "subj-interview-readiness",
        "summary": "Structure behavioral interview stories into Situation, Task, Action, and Result, focusing 70% of response time on concrete technical actions.",
        "why": "Tier-1 tech companies (Amazon, Google, Microsoft) mandate the STAR method to evaluate leadership principles and problem-solving.",
        "keywords": ["star method", "behavioral interview", "interview prep", "leadership", "results"]
    }
}


def resolve_topic_by_keyword(text: str) -> Optional[Dict[str, Any]]:
    """
    Deterministically maps a text snippet (from roadmap learn items, skill gaps, or role names)
    to its canonical topic entry in MASTER_TOPICS_CATALOG.
    """
    if not text:
        return None
    cleaned = text.strip().lower()

    # 1. Exact or direct match by ID, title, or slug
    for tid, tinfo in MASTER_TOPICS_CATALOG.items():
        if tid == cleaned or tinfo['slug'] == cleaned or tinfo['title'].lower() == cleaned:
            return tinfo
        if tinfo['practice_id'] == cleaned or tinfo['practice_slug'] == cleaned:
            return tinfo
        if tinfo['quiz_id'] == cleaned or tinfo['quiz_slug'] == cleaned:
            return tinfo

    # 2. Pattern matching against topic-specific keywords
    best_match = None
    best_score = 0
    for tid, tinfo in MASTER_TOPICS_CATALOG.items():
        score = 0
        for kw in tinfo['keywords']:
            # Whole word or regex boundary match
            if re.search(r'\b' + re.escape(kw) + r'\b', cleaned):
                score += len(kw)
        if score > best_score:
            best_score = score
            best_match = tinfo

    if best_score > 0 and best_match:
        return best_match

    return None


def _sequence_status(state: str) -> str:
    """Map a canonical learning state onto the roadmap status vocabulary.

    Keeps the existing not_started / in_progress / completed values that the
    roadmap and hub templates already render, while sourcing the underlying
    state from the shared learning-progress layer.
    """
    if state == 'completed':
        return 'completed'
    if state == 'not_started':
        return 'not_started'
    return 'in_progress'


# Backward-compatible alias. The catalog itself stays because the topic
# experience (Explore and the seeded Practice/Quiz banks) still uses it.
TOPIC_REGISTRY = MASTER_TOPICS_CATALOG


def get_roadmap_learning_sequence(submission_id: Optional[str] = None, target_role: Optional[str] = None, user_id: Optional[str] = None) -> List[Dict[str, Any]]:
    """
    Return ordered sequence of learning topics with sequence_order, study_url, practice_url, quiz_url.
    """
    sequence = []
    catalog = MASTER_TOPICS_CATALOG
    selected_items = None

    if submission_id:
        try:
            from database.career_db import get_roadmap
            from database.roadmap_hierarchy_db import derive_stage_topics
            roadmap = get_roadmap(submission_id)
            if roadmap and roadmap.stages:
                roadmap_topics = []
                seen_tids = set()
                for stage in roadmap.stages:
                    for t in derive_stage_topics(stage):
                        tid = t['topic_id']
                        if tid not in seen_tids:
                            seen_tids.add(tid)
                            info = catalog.get(tid, {})
                            roadmap_topics.append((tid, info))
                if roadmap_topics:
                    selected_items = roadmap_topics
        except Exception:
            pass

    if selected_items is None:
        if target_role:
            role_lower = target_role.lower()
            if "data" in role_lower or "ml" in role_lower or "machine" in role_lower:
                selected_items = [
                    (tid, info) for tid, info in catalog.items()
                    if any(k in tid or k in info.get('title', '').lower() for k in ["pandas", "regression", "bayes", "python", "sql", "data"])
                ]
            elif "front" in role_lower or "react" in role_lower or "web" in role_lower:
                selected_items = [
                    (tid, info) for tid, info in catalog.items()
                    if any(k in tid or k in info.get('title', '').lower() for k in ["react", "javascript", "html", "css", "async", "api"])
                ]
            else:
                selected_items = list(catalog.items())
        else:
            selected_items = list(catalog.items())

    if not selected_items:
        selected_items = list(catalog.items())

    for idx, (tid, info) in enumerate(selected_items, start=1):
        slug = info.get('slug') or tid
        practice_slug = info.get('practice_slug') or slug
        quiz_slug = info.get('quiz_slug') or slug

        subtopics = []
        try:
            from services.career_track.subtopic_catalog import get_subtopic_catalog
            for sub in (get_subtopic_catalog(tid) or []):
                sub_id = sub['subtopic_id']
                subtopics.append({
                    'subtopic_id': sub_id,
                    'title': sub['title'],
                    'slug': sub.get('slug', sub_id),
                    'sequence_order': sub.get('sequence_order', 1),
                    'study_url': f"/study/topic/{sub_id}",
                    'practice_url': f"/practice/topic/{sub_id}",
                    'quiz_url': f"/quiz/topic/{sub_id}",
                })
        except Exception:
            pass

        state = 'not_started'
        status = 'not_started'
        study_mastery = 0.0
        practice_acc = None
        quiz_acc = None

        if user_id:
            try:
                from services.learning_progress import get_topic_progress, COMPLETED, NOT_STARTED
                prog = get_topic_progress(user_id, tid)
                state = prog.get('state', NOT_STARTED)
                status = 'completed' if state == COMPLETED else ('not_started' if state == NOT_STARTED else 'in_progress')
                study_mastery = float(prog.get('study', {}).get('mastery_percentage') or 0.0)
                practice_acc = prog.get('practice', {}).get('accuracy')
                quiz_acc = prog.get('quiz', {}).get('accuracy')
            except Exception:
                pass

        sequence.append({
            'sequence_order': f"{idx:02d}",
            'topic_id': tid,
            'practice_id': info.get('practice_id'),
            'quiz_id': info.get('quiz_id'),
            'title': info.get('title', tid),
            'domain': info.get('domain', 'General'),
            'study_url': f"/study/topic/{slug}",
            'practice_url': f"/practice/topic/{practice_slug}",
            'quiz_url': f"/quiz/topic/{quiz_slug}",
            'state': state,
            'status': status,
            'study_mastery_percentage': study_mastery,
            'mastery_percentage': study_mastery,
            'practice_accuracy': practice_acc,
            'quiz_accuracy': quiz_acc,
            'why_it_matters': info.get('why', 'Core required competency.'),
            'subtopics': subtopics,
            'subtopic_count': len(subtopics),
        })
    return sequence


def resolve_roadmap_action_urls(item: Dict[str, Any]) -> Dict[str, Any]:
    """
    Resolve a roadmap item to matching study, practice, quiz URLs.
    """
    skill = item.get('skill') or item.get('title') or item.get('concept_name') or ''
    topic = resolve_topic_by_keyword(skill)
    if topic:
        slug = topic.get('slug', '')
        pslug = topic.get('practice_slug', slug)
        qslug = topic.get('quiz_slug', slug)
        return {
            'resolved': True,
            'topic_id': topic.get('id'),
            'study_url': f"/study/topic/{slug}",
            'practice_url': f"/practice/topic/{pslug}",
            'quiz_url': f"/quiz/topic/{qslug}",
        }
    return {
        'resolved': False,
        'study_url': '/study',
        'practice_url': '/practice',
        'quiz_url': '/quiz',
    }


# Backward-compatible function aliases
get_learning_sequence = get_roadmap_learning_sequence

def resolve_topic(arg1: str, arg2: Optional[str] = None) -> Optional[Dict[str, Any]]:
    if arg2 is not None:
        try:
            from database.roadmap_hierarchy_db import get_topic_row
            return get_topic_row(arg1, arg2)
        except Exception:
            return None
    return resolve_topic_by_keyword(arg1)

def resolve_stage(submission_id: str, stage_number: Optional[Any] = None) -> Optional[Dict[str, Any]]:
    if stage_number is not None:
        try:
            from database.roadmap_hierarchy_db import get_stage_hierarchy
            return get_stage_hierarchy(submission_id, int(stage_number))
        except Exception:
            return None
    return None

def resolve_subtopic(submission_id: str, subtopic_id: Optional[str] = None) -> Optional[Dict[str, Any]]:
    if subtopic_id is not None:
        try:
            from database.roadmap_hierarchy_db import get_subtopic_row
            return get_subtopic_row(submission_id, subtopic_id)
        except Exception:
            return None
    return None

