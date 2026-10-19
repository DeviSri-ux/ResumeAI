"""
Expanded Quiz Topics & Diagnostic Question Banks for Milestone 4.5.
Provides verified, concept-tagged quiz topics and diagnostic questions across:
- Computer Networks (OSI & TCP/IP)
- DBMS (ACID Transactions)
- Git (Branching, Merges & Conflict Resolution)
- Node.js (Event Loop & Asynchronous Runtimes)
- Machine Learning (Logistic Regression & Classification Metrics)
- Data Science (Pandas DataFrames)
- Linear Algebra (Matrices & Vector Spaces)
- Quantitative Aptitude (Percentages, Profit & Loss)
- Professional Communication (STAR Behavioral Interviewing)
"""

from typing import List, Dict, Any

EXPANDED_QUIZ_TOPICS: List[Dict[str, Any]] = [
    {
        "id": "quiz-osi-tcpip",
        "study_topic_id": "topic-osi-tcpip",
        "practice_topic_id": "prac-osi-tcpip",
        "domain": "Networks",
        "title": "Computer Networks: OSI 7-Layer & TCP/IP Suite",
        "slug": "osi-tcpip-protocol-suite",
        "description": "Assess network layering, encapsulation, TCP 3-way handshakes, and transport reliability guarantees.",
        "icon": "fas fa-network-wired",
        "course_id": "course-btech-cs",
        "subject_id": "subj-networks",
        "keywords": ["networks", "osi", "tcp", "udp", "ip", "packets", "layers", "sockets"],
        "order_index": 14
    },
    {
        "id": "quiz-acid-transactions",
        "study_topic_id": "topic-acid-transactions",
        "practice_topic_id": "prac-acid-transactions",
        "domain": "Databases",
        "title": "DBMS: ACID Transactions & Concurrency Control",
        "slug": "acid-transactions",
        "description": "Test atomicity, write-ahead logging (WAL), dirty reads, non-repeatable reads, and serializability.",
        "icon": "fas fa-database",
        "course_id": "course-btech-cs",
        "subject_id": "subj-dbms",
        "keywords": ["acid", "transactions", "wal", "isolation", "atomicity", "durability", "concurrency", "rdbms"],
        "order_index": 15
    },
    {
        "id": "quiz-git-branching",
        "study_topic_id": "topic-git-branching",
        "practice_topic_id": "prac-git-branching",
        "domain": "Tools",
        "title": "Git: Branching, Merges & Conflict Resolution",
        "slug": "git-branching-conflicts",
        "description": "Evaluate Git DAG mastery, fast-forward vs 3-way merges, conflict markers, and reflog recovery.",
        "icon": "fas fa-code-branch",
        "course_id": "course-programming",
        "subject_id": "subj-git",
        "keywords": ["git", "branching", "merge", "conflicts", "vcs", "dag", "version control", "rebase"],
        "order_index": 16
    },
    {
        "id": "quiz-nodejs-event-loop",
        "study_topic_id": "topic-nodejs-event-loop",
        "practice_topic_id": "prac-nodejs-event-loop",
        "domain": "Programming",
        "title": "Node.js: Event Loop & Asynchronous Architecture",
        "slug": "nodejs-event-loop",
        "description": "Test single-threaded non-blocking execution, libuv thread pool, Timers/Poll/Check phases, and microtasks.",
        "icon": "fab fa-node-js",
        "course_id": "course-programming",
        "subject_id": "subj-nodejs",
        "keywords": ["nodejs", "event loop", "libuv", "microtask", "setimmediate", "nexttick", "asynchronous"],
        "order_index": 17
    },
    {
        "id": "quiz-logistic-regression",
        "study_topic_id": "topic-logistic-regression",
        "practice_topic_id": "prac-logistic-regression",
        "domain": "Machine Learning",
        "title": "Machine Learning: Logistic Regression & Metrics",
        "slug": "logistic-regression-metrics",
        "description": "Evaluate binary classification, sigmoid mapping, cross-entropy loss, Precision, Recall, and ROC-AUC.",
        "icon": "fas fa-brain",
        "course_id": "course-btech-cs",
        "subject_id": "subj-ml-applied",
        "keywords": ["logistic regression", "classification", "sigmoid", "precision", "recall", "f1 score", "roc auc"],
        "order_index": 18
    },
    {
        "id": "quiz-pandas-dataframes",
        "study_topic_id": "topic-pandas-dataframes",
        "practice_topic_id": "prac-pandas-dataframes",
        "domain": "Data Science",
        "title": "Pandas: DataFrames, Indexing & Aggregations",
        "slug": "pandas-dataframes",
        "description": "Test tabular data manipulation, loc/iloc boundaries, boolean filtering, and split-apply-combine group operations.",
        "icon": "fas fa-table",
        "course_id": "course-programming",
        "subject_id": "subj-pandas",
        "keywords": ["pandas", "dataframe", "series", "loc", "iloc", "groupby", "data science", "python"],
        "order_index": 19
    },
    {
        "id": "quiz-matrices",
        "study_topic_id": "topic-matrices",
        "practice_topic_id": "prac-matrices",
        "domain": "Mathematics",
        "title": "Linear Algebra: Matrices & Linear Transformations",
        "slug": "matrices-linear-algebra",
        "description": "Assess matrix multiplication rules, determinants, geometric area scaling, invertible matrices, and eigenvectors.",
        "icon": "fas fa-vector-square",
        "course_id": "course-mathematics",
        "subject_id": "subj-linear-algebra",
        "keywords": ["matrices", "linear algebra", "determinant", "eigenvalues", "transformation", "vectors"],
        "order_index": 20
    },
    {
        "id": "quiz-percentages",
        "study_topic_id": "topic-percentages",
        "practice_topic_id": "prac-percentages",
        "domain": "Aptitude",
        "title": "Quantitative Aptitude: Percentages, Profit & Loss",
        "slug": "percentages-profit-loss",
        "description": "Test decimal multipliers, percentage changes, Cost Price vs Selling Price margins, and successive markdowns.",
        "icon": "fas fa-percentage",
        "course_id": "course-aptitude",
        "subject_id": "subj-quant-arithmetic",
        "keywords": ["percentages", "profit and loss", "aptitude", "quantitative", "multipliers", "discounts"],
        "order_index": 21
    },
    {
        "id": "quiz-star-method",
        "study_topic_id": "topic-star-method",
        "practice_topic_id": "prac-star-method",
        "domain": "Communication",
        "title": "Professional Communication: The STAR Interview Method",
        "slug": "star-interview-practice",
        "description": "Assess behavioral interview structuring, individual technical ownership, and quantifiable impact delivery.",
        "icon": "fas fa-comments",
        "course_id": "course-english",
        "subject_id": "subj-interview-communication",
        "keywords": ["star method", "behavioral interview", "communication", "interview skills", "leadership"],
        "order_index": 22
    }
]

EXPANDED_QUIZ_QUESTIONS: List[Dict[str, Any]] = [
    # Networks
    {
        "id": "qz-net-01",
        "topic_id": "quiz-osi-tcpip",
        "concept_id": "concept-net-encapsulation",
        "concept_name": "Protocol Stack Encapsulation",
        "question_type": "multiple_choice",
        "difficulty": "Foundation",
        "question_text": "During data encapsulation, in what order does outgoing application data pass through the TCP/IP layers?",
        "options": [
            "Application -> Network (IP) -> Transport (TCP) -> Network Access (Ethernet)",
            "Application -> Transport (TCP) -> Network (IP) -> Network Access (Ethernet)",
            "Network Access -> Network (IP) -> Transport (TCP) -> Application",
            "Transport (TCP) -> Application -> Network (IP) -> Network Access"
        ],
        "correct_answer": 1,
        "explanation": "Outbound data originates in the Application layer, receives transport headers (ports/SEQ), then network headers (IP addresses), and finally link layer frame headers (MAC addresses). Review Concept: Protocol Stack Encapsulation in Study Center.",
        "learning_objective": "Understand top-down encapsulation sequence"
    },
    # DBMS ACID
    {
        "id": "qz-acid-01",
        "topic_id": "quiz-acid-transactions",
        "concept_id": "concept-acid-atomicity",
        "concept_name": "Atomicity and Rollback",
        "question_type": "multiple_choice",
        "difficulty": "Foundation",
        "question_text": "If a transaction successfully updates 3 out of 4 rows but fails on the 4th row due to a constraint violation, what does Atomicity require the database engine to do?",
        "options": [
            "Commit the 3 successful rows and ignore the 4th row",
            "Automatically roll back all 4 updates so no changes persist",
            "Pause execution indefinitely until an administrator fixes the row",
            "Write the partial changes to an error table"
        ],
        "correct_answer": 1,
        "explanation": "Atomicity enforces an 'all-or-nothing' execution guarantee. If any statement in a transaction fails before commit, the entire transaction is rolled back to leave the database in its pre-transaction state.",
        "learning_objective": "Understand atomic rollback guarantees"
    },
    # Git
    {
        "id": "qz-git-01",
        "topic_id": "quiz-git-branching",
        "concept_id": "concept-git-conflict-markers",
        "concept_name": "Git Conflict Resolution Markers",
        "question_type": "multiple_choice",
        "difficulty": "Application",
        "question_text": "In a Git merge conflict file, which marker precedes the lines from the currently checked-out branch (HEAD)?",
        "options": [
            ">>>>>>>",
            "<<<<<<< HEAD",
            "=======",
            "||||||| merged common ancestors"
        ],
        "correct_answer": 1,
        "explanation": "`<<<<<<< HEAD` marks the beginning of the conflicting lines from the current branch you have checked out, followed by `=======` as a divider, and `>>>>>>> <branch_name>` marking the incoming branch lines.",
        "learning_objective": "Identify Git conflict marker syntax"
    },
    # Node.js
    {
        "id": "qz-node-01",
        "topic_id": "quiz-nodejs-event-loop",
        "concept_id": "concept-node-phases",
        "concept_name": "Event Loop Check Phase",
        "question_type": "multiple_choice",
        "difficulty": "Reasoning",
        "question_text": "In which event loop phase will a callback passed to `setImmediate()` execute?",
        "options": [
            "Timers phase",
            "Poll phase",
            "Check phase",
            "Pending callbacks phase"
        ],
        "correct_answer": 2,
        "explanation": "`setImmediate()` callbacks are specifically designed to execute during the Check phase, which runs immediately after the Poll phase has retrieved any pending I/O events.",
        "learning_objective": "Understand setImmediate and the Check phase"
    },
    # ML Logistic
    {
        "id": "qz-logreg-01",
        "topic_id": "quiz-logistic-regression",
        "concept_id": "concept-ml-f1-score",
        "concept_name": "Harmonic Mean and F1 Score",
        "question_type": "multiple_choice",
        "difficulty": "Reasoning",
        "question_text": "Why is the F1-score computed as the harmonic mean of Precision and Recall, rather than the arithmetic mean (average)?",
        "options": [
            "Because harmonic mean is faster to compute on GPUs",
            "Because the harmonic mean heavily penalizes extreme imbalances where one of the two metrics is very low",
            "Because arithmetic mean cannot be calculated for fractions",
            "Because the F1-score only applies to unsupervised learning"
        ],
        "correct_answer": 1,
        "explanation": "The harmonic mean 2PR / (P + R) tends toward the lower value. If a model has 100% Precision but 1% Recall, the arithmetic mean would misleadingly report ~50%, while the F1-score accurately drops to ~2%.",
        "learning_objective": "Understand harmonic mean penalty in F1-score"
    },
    # Pandas
    {
        "id": "qz-pandas-01",
        "topic_id": "quiz-pandas-dataframes",
        "concept_id": "concept-pd-groupby-agg",
        "concept_name": "DataFrame GroupBy Operations",
        "question_type": "multiple_choice",
        "difficulty": "Application",
        "question_text": "What design paradigm does the Pandas `df.groupby()` method implement?",
        "options": [
            "Map-Reduce-Shuffle",
            "Split-Apply-Combine",
            "Divide-and-Conquer Search",
            "Model-View-Controller"
        ],
        "correct_answer": 1,
        "explanation": "`groupby()` implements the Split-Apply-Combine paradigm: splitting data into groups based on key criteria, applying a function (mean, sum, custom transformation) independently to each group, and combining the results into a single data structure.",
        "learning_objective": "Understand the Split-Apply-Combine pattern"
    },
    # Matrices
    {
        "id": "qz-mat-01",
        "topic_id": "quiz-matrices",
        "concept_id": "concept-mat-invertibility",
        "concept_name": "Matrix Invertibility Condition",
        "question_type": "multiple_choice",
        "difficulty": "Foundation",
        "question_text": "What necessary and sufficient condition must a square matrix A satisfy in order to possess a multiplicative inverse (A^-1)?",
        "options": [
            "All elements of A must be positive integers",
            "The determinant of A must be non-zero: det(A) != 0",
            "Matrix A must be symmetric (A = A^T)",
            "The trace of matrix A must equal 1"
        ],
        "correct_answer": 1,
        "explanation": "A square matrix is invertible (non-singular) if and only if its determinant is non-zero (det(A) != 0). A determinant of 0 collapses dimensions, making a unique inverse impossible.",
        "learning_objective": "Identify matrix invertibility condition"
    },
    # Percentages
    {
        "id": "qz-pct-01",
        "topic_id": "quiz-percentages",
        "concept_id": "concept-pct-profit-base",
        "concept_name": "Cost Price Base for Profit Calculation",
        "question_type": "multiple_choice",
        "difficulty": "Foundation",
        "question_text": "Unless explicitly stated otherwise as 'margin on sales', on which price is Profit Percentage always calculated?",
        "options": [
            "Selling Price (SP)",
            "Marked Price (MP)",
            "Cost Price (CP)",
            "Discounted Price"
        ],
        "correct_answer": 2,
        "explanation": "Standard profit and loss percentages quantify the financial return relative to the initial investment, meaning the denominator is always the Cost Price (CP): Profit % = (Profit / CP) * 100.",
        "learning_objective": "Recall the standard Cost Price base"
    },
    # STAR Method
    {
        "id": "qz-star-01",
        "topic_id": "quiz-star-method",
        "concept_id": "concept-star-quantifiable-result",
        "concept_name": "Quantifiable Interview Results",
        "question_type": "multiple_choice",
        "difficulty": "Application",
        "question_text": "Which of the following concluding statements provides the strongest 'Result' in a STAR behavioral response?",
        "options": [
            "'Everyone on the team was really happy and my manager said good job.'",
            "'The feature was deployed and we moved on to the next sprint.'",
            "'The redesign reduced API p95 response time from 650ms to 120ms (an 81% reduction) and cut cloud infrastructure costs by $14,000 monthly.'",
            "'I worked very hard and learned a lot about databases.'"
        ],
        "correct_answer": 2,
        "explanation": "Strong STAR results use concrete, quantifiable engineering and business metrics (percentages, latency, monetary savings) rather than vague subjective opinions.",
        "learning_objective": "Formulate metric-driven STAR results"
    }
]

# Merge Milestone 5+ Comprehensive Aptitude & English Quiz Expansion
try:
    from services.quiz_center.curriculum_quizzes_expansion import (
        APTITUDE_ENGLISH_QUIZ_TOPICS,
        APTITUDE_ENGLISH_QUIZ_QUESTIONS
    )
    for _qt in APTITUDE_ENGLISH_QUIZ_TOPICS:
        if not any(t["id"] == _qt["id"] for t in EXPANDED_QUIZ_TOPICS):
            EXPANDED_QUIZ_TOPICS.append(_qt)
    for _qq in APTITUDE_ENGLISH_QUIZ_QUESTIONS:
        if not any(q["id"] == _qq["id"] for q in EXPANDED_QUIZ_QUESTIONS):
            EXPANDED_QUIZ_QUESTIONS.append(_qq)
except Exception:
    pass
