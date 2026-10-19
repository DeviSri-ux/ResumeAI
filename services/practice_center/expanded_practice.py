"""
Expanded Practice Topics & Question Banks for Milestone 4.5.
Provides verified, multi-disciplinary interactive practice topics and questions across:
- Computer Networks (OSI & TCP/IP)
- DBMS (ACID Transactions)
- Version Control (Git Branching & Conflicts)
- Node.js (Event Loop & Asynchronous I/O)
- Machine Learning (Logistic Regression & Metrics)
- Data Science (Pandas DataFrames)
- Linear Algebra (Matrices & Transformations)
- Quantitative Aptitude (Percentages, Profit & Loss)
- Professional Communication (STAR Behavioral Method)
"""

from typing import List, Dict, Any

EXPANDED_PRACTICE_TOPICS: List[Dict[str, Any]] = [
    {
        "id": "prac-osi-tcpip",
        "study_topic_id": "topic-osi-tcpip",
        "domain": "networks",
        "title": "Computer Networks: OSI 7-Layer & TCP/IP Suite",
        "slug": "osi-tcpip-protocol-suite",
        "description": "Analyze network encapsulation, port multiplexing, TCP sliding window, and socket layer diagnostics.",
        "icon": "network-wired",
        "supported_types": ["multiple_choice", "scenario", "code_output"],
        "revision_summary": {
            "concept": "Network protocols operate in encapsulated layers: Application (L7), Transport (L4), Network (L3), Link (L2), Physical (L1).",
            "key_rules": [
                "Layer 4 (TCP/UDP) handles process-to-process multiplexing via port numbers.",
                "Layer 3 (IP) handles host-to-host routing via IP addresses and subnet masks.",
                "Layer 2 (Ethernet/WiFi) handles hop-to-hop frame delivery via hardware MAC addresses.",
                "TCP guarantees ordered byte-stream delivery with congestion control; UDP guarantees minimal latency without retransmissions."
            ],
            "common_mistakes": [
                "Assuming routers inspect HTTP URLs (standard L3/L4 routers only inspect IP and Port headers).",
                "Confusing TCP sequence numbers with packet counts."
            ]
        },
        "order_index": 11
    },
    {
        "id": "prac-acid-transactions",
        "study_topic_id": "topic-acid-transactions",
        "domain": "databases",
        "title": "DBMS: ACID Transactions & Concurrency",
        "slug": "acid-transactions",
        "description": "Master transaction atomicity, write-ahead logging (WAL), isolation levels, and concurrency anomaly prevention.",
        "icon": "database",
        "supported_types": ["multiple_choice", "query_writing", "scenario"],
        "revision_summary": {
            "concept": "ACID transactions provide all-or-nothing execution, invariant preservation, isolated concurrency, and persistent durability.",
            "key_rules": [
                "Atomicity: Rolls back partial updates if an error occurs before COMMIT.",
                "Read Committed: Prevents Dirty Reads but permits Non-repeatable Reads and Phantoms.",
                "Repeatable Read: Prevents Dirty Reads and Non-repeatable Reads.",
                "Serializable: Guarantees execution is equivalent to serial order, eliminating all anomalies.",
                "Write-Ahead Logging (WAL): Changes are written to persistent log files before dirty memory pages are committed."
            ],
            "common_mistakes": [
                "Relying on application-level checks instead of database row locks or atomic SQL statements under concurrent load."
            ]
        },
        "order_index": 12
    },
    {
        "id": "prac-git-branching",
        "study_topic_id": "topic-git-branching",
        "domain": "tools",
        "title": "Git: Branching, Merges & Conflict Resolution",
        "slug": "git-branching-conflicts",
        "description": "Practice tree manipulation, fast-forward merges, three-way merge commits, conflict marker editing, and reflog recoveries.",
        "icon": "code-branch",
        "supported_types": ["multiple_choice", "scenario", "code_completion"],
        "revision_summary": {
            "concept": "A Git branch is a movable reference to a commit in a DAG. Merging integrates branches via Fast-Forward or Three-Way Merges.",
            "key_rules": [
                "Fast-forward occurs when the target branch is a direct ancestor of the incoming branch.",
                "Conflict markers: <<<<<<< HEAD marks local edits; >>>>>>> marks incoming branch edits.",
                "After editing conflict files, run 'git add <file>' then 'git commit' to complete the merge.",
                "Use 'git reflog' to recover lost commits after hard resets."
            ],
            "common_mistakes": [
                "Rebasing public shared branches after pushing to remote repositories."
            ]
        },
        "order_index": 13
    },
    {
        "id": "prac-nodejs-event-loop",
        "study_topic_id": "topic-nodejs-event-loop",
        "domain": "programming",
        "title": "Node.js: Event Loop & Asynchronous Architecture",
        "slug": "nodejs-event-loop",
        "description": "Predict asynchronous callback execution order across Timers, Poll, Check phases, process.nextTick, and Promise microtasks.",
        "icon": "node-js",
        "supported_types": ["code_output", "multiple_choice", "debugging"],
        "revision_summary": {
            "concept": "Node.js runs single-threaded JavaScript, offloading async I/O to libuv and prioritizing microtasks between event loop phases.",
            "key_rules": [
                "Synchronous code runs first to completion.",
                "process.nextTick microtasks execute before Promise microtasks.",
                "Microtasks drain immediately after the current operation, before transitioning between event loop phases.",
                "Timers phase runs setTimeout; Check phase runs setImmediate."
            ],
            "common_mistakes": [
                "Performing CPU-heavy loops on the main thread, blocking I/O for all clients."
            ]
        },
        "order_index": 14
    },
    {
        "id": "prac-logistic-regression",
        "study_topic_id": "topic-logistic-regression",
        "domain": "data_science",
        "title": "Machine Learning: Logistic Regression & Metrics",
        "slug": "logistic-regression-metrics",
        "description": "Evaluate binary classification models, compute Precision, Recall, F1 scores from confusion matrices, and calibrate decision thresholds.",
        "icon": "brain",
        "supported_types": ["multiple_choice", "numerical", "scenario"],
        "revision_summary": {
            "concept": "Logistic regression maps linear outputs to probabilities via the sigmoid function σ(z) = 1 / (1 + e^-z).",
            "key_rules": [
                "Precision = TP / (TP + FP) measures exactness.",
                "Recall = TP / (TP + FN) measures sensitivity/completeness.",
                "F1-Score = 2 * (P * R) / (P + R) is the harmonic mean balancing Precision and Recall.",
                "Accuracy is unreliable on imbalanced datasets."
            ],
            "common_mistakes": [
                "Using accuracy to evaluate high-imbalance models (e.g. 99% negative class)."
            ]
        },
        "order_index": 15
    },
    {
        "id": "prac-pandas-dataframes",
        "study_topic_id": "topic-pandas-dataframes",
        "domain": "data_science",
        "title": "Pandas: DataFrames, Indexing & Aggregations",
        "slug": "pandas-dataframes",
        "description": "Perform label-based (loc) and position-based (iloc) slicing, boolean mask filtering, and GroupBy aggregations on tabular data.",
        "icon": "table",
        "supported_types": ["code_output", "multiple_choice", "debugging"],
        "revision_summary": {
            "concept": "DataFrames provide 2D labeled tabular structures with high-performance vectorized operations.",
            "key_rules": [
                "df.loc[row_label, col_label] is label-based and endpoint-inclusive.",
                "df.iloc[row_idx, col_idx] is integer position-based (0-indexed) and endpoint-exclusive.",
                "Combine conditions using bitwise operators: (df['a'] > 1) & (df['b'] < 5).",
                "df.groupby('col').agg({'val': 'mean'}) groups rows and computes summary metrics."
            ],
            "common_mistakes": [
                "Using Python 'and'/'or' keywords instead of '&'/'|' for boolean masks."
            ]
        },
        "order_index": 16
    },
    {
        "id": "prac-matrices",
        "study_topic_id": "topic-matrices",
        "domain": "mathematics",
        "title": "Linear Algebra: Matrices & Transformations",
        "slug": "matrices-linear-algebra",
        "description": "Calculate matrix products, determinants, geometric area scalings, inverse matrices, and eigenvalue equations.",
        "icon": "vector-square",
        "supported_types": ["multiple_choice", "numerical", "scenario"],
        "revision_summary": {
            "concept": "Matrices represent linear transformations of vector space. Matrix multiplication composes successive transformations.",
            "key_rules": [
                "Multiplication (m x k) * (k x n) yields dimension (m x n); inner dimensions must match.",
                "2x2 determinant of [[a, b], [c, d]] is ad - bc.",
                "If det(A) == 0, the matrix is singular and has no inverse.",
                "Eigenvector equation: A * v = λ * v."
            ],
            "common_mistakes": [
                "Assuming matrix multiplication is commutative (AB != BA in general)."
            ]
        },
        "order_index": 17
    },
    {
        "id": "prac-percentages",
        "study_topic_id": "topic-percentages",
        "domain": "aptitude",
        "title": "Quantitative Aptitude: Percentages, Profit & Loss",
        "slug": "percentages-profit-loss",
        "description": "Apply decimal multipliers to rapid percentage change calculations, Cost Price / Selling Price margins, and successive discounts.",
        "icon": "percentage",
        "supported_types": ["numerical", "multiple_choice", "scenario"],
        "revision_summary": {
            "concept": "Decimal multipliers streamline arithmetic: +x% multiply by (1 + x/100); -x% multiply by (1 - x/100).",
            "key_rules": [
                "Profit % = ((SP - CP) / CP) * 100 (always calculated on Cost Price).",
                "Two successive discounts d1% and d2% equal [d1 + d2 - (d1*d2/100)]%.",
                "Markup is based on Cost Price; Discount is based on Marked Price."
            ],
            "common_mistakes": [
                "Adding successive discount percentages directly (e.g. 20% + 20% != 40%)."
            ]
        },
        "order_index": 18
    },
    {
        "id": "prac-star-method",
        "study_topic_id": "topic-star-method",
        "domain": "english",
        "title": "Professional Skills: STAR Behavioral Interviews",
        "slug": "star-interview-practice",
        "description": "Structure technical interview stories into Situation, Task, Action, and Result with quantifiable engineering metrics.",
        "icon": "comments",
        "supported_types": ["scenario", "multiple_choice"],
        "revision_summary": {
            "concept": "STAR (Situation, Task, Action, Result) structures behavioral interview answers with individual ownership and measurable business impact.",
            "key_rules": [
                "Dedicate 50-60% of speech time to the Action: your specific decisions, architecture, and code.",
                "Focus on 'I', not passive 'We', to clarify your individual contribution.",
                "Always conclude with a quantifiable Result (latency, cost, uptime, users).",
                "Use STAR-L (Learning) for questions regarding past technical failures."
            ],
            "common_mistakes": [
                "Spending too much time describing context/situation, leaving no time for actions taken."
            ]
        },
        "order_index": 19
    }
]

EXPANDED_PRACTICE_QUESTIONS: List[Dict[str, Any]] = [
    # Networks
    {
        "id": "q-net-01",
        "topic_id": "prac-osi-tcpip",
        "concept_id": "concept-net-layer4",
        "concept_name": "Transport Layer Multiplexing",
        "practice_type": "multiple_choice",
        "difficulty": "Beginner",
        "question_text": "A developer runs a web server on port 8080 and a database on port 5432 on the same physical machine. Which layer of the network stack uses these port numbers to direct incoming traffic to the correct application?",
        "options": [
            "Network Layer (Layer 3)",
            "Transport Layer (Layer 4)",
            "Data Link Layer (Layer 2)",
            "Physical Layer (Layer 1)"
        ],
        "correct_answer": 1,
        "explanation": "The Transport Layer (Layer 4, TCP/UDP) handles port multiplexing, allowing multiple independent network services to run simultaneously on a single IP address.",
        "hints": [
            "Think about where TCP and UDP operate.",
            "Port numbers are distinct from IP addresses."
        ]
    },
    # DBMS ACID
    {
        "id": "q-acid-01",
        "topic_id": "prac-acid-transactions",
        "concept_id": "concept-acid-isolation",
        "concept_name": "Transaction Isolation Levels",
        "practice_type": "multiple_choice",
        "difficulty": "Intermediate",
        "question_text": "Transaction A reads a bank balance of $500. While Transaction A is still open, Transaction B updates the balance to $700 and commits. If Transaction A re-reads the balance and now sees $700, what concurrency anomaly occurred?",
        "options": [
            "Dirty Read",
            "Non-repeatable Read",
            "Phantom Read",
            "Deadlock"
        ],
        "correct_answer": 1,
        "explanation": "A Non-repeatable Read occurs when a transaction reads the same row twice and obtains different data values because another committed transaction modified that row in between.",
        "hints": [
            "Notice that Transaction B already committed before the re-read (so it is not a dirty read).",
            "The same row returned a different value upon being re-read."
        ]
    },
    # Git
    {
        "id": "q-git-01",
        "topic_id": "prac-git-branching",
        "concept_id": "concept-git-ff",
        "concept_name": "Fast-Forward Merges",
        "practice_type": "multiple_choice",
        "difficulty": "Beginner",
        "question_text": "You create a branch `feature` from `main` and make 3 commits. No commits were added to `main` during this time. What type of merge occurs by default when you run `git merge feature` from `main`?",
        "options": [
            "A three-way merge commit is created with two parents",
            "A fast-forward merge simply advances the main pointer forward without a merge commit",
            "Git halts with a merge conflict",
            "All commits are automatically squashed into one"
        ],
        "correct_answer": 1,
        "explanation": "When `main` has not diverged from `feature`, Git performs a Fast-Forward merge by simply advancing the `main` branch pointer forward to the tip of `feature`.",
        "hints": [
            "Did the branches diverge into separate paths?",
            "Can Git simply move the pointer forward in a straight line?"
        ]
    },
    # Node.js
    {
        "id": "q-node-01",
        "topic_id": "prac-nodejs-event-loop",
        "concept_id": "concept-node-microtask",
        "concept_name": "Event Loop Microtask Priority",
        "practice_type": "code_output",
        "difficulty": "Intermediate",
        "question_text": "What is the console output order of the following Node.js snippet?\n\nconsole.log('1');\nsetTimeout(() => console.log('2'), 0);\nPromise.resolve().then(() => console.log('3'));\nconsole.log('4');",
        "code_snippet": "console.log('1');\nsetTimeout(() => console.log('2'), 0);\nPromise.resolve().then(() => console.log('3'));\nconsole.log('4');",
        "options": [
            "1, 2, 3, 4",
            "1, 4, 3, 2",
            "1, 4, 2, 3",
            "1, 3, 4, 2"
        ],
        "correct_answer": 1,
        "explanation": "Synchronous code runs first ('1', '4'). Next, Promise microtasks drain before event loop phase callbacks ('3'). Finally, the Timers phase executes the setTimeout callback ('2'). Order: 1, 4, 3, 2.",
        "hints": [
            "Synchronous console.log statements execute immediately.",
            "Promise callbacks are microtasks that jump ahead of timer callbacks."
        ]
    },
    # ML Logistic
    {
        "id": "q-logreg-01",
        "topic_id": "prac-logistic-regression",
        "concept_id": "concept-ml-precision",
        "concept_name": "Precision vs Recall Calculation",
        "practice_type": "numerical",
        "difficulty": "Intermediate",
        "question_text": "A classification model produces 80 True Positives, 20 False Positives, and 40 False Negatives. What is the Precision of the model as a percentage?",
        "options": ["80.0%", "66.7%", "50.0%", "75.0%"],
        "correct_answer": 0,
        "explanation": "Precision = TP / (TP + FP) = 80 / (80 + 20) = 80 / 100 = 80.0%.",
        "hints": [
            "Formula for Precision is TP / (TP + FP).",
            "Notice TP is 80 and FP is 20."
        ]
    },
    # Pandas
    {
        "id": "q-pandas-01",
        "topic_id": "prac-pandas-dataframes",
        "concept_id": "concept-pd-loc-iloc",
        "concept_name": "loc vs iloc Indexing",
        "practice_type": "code_output",
        "difficulty": "Intermediate",
        "question_text": "Given `df = pd.DataFrame({'val': [10, 20, 30, 40]})` with default 0..3 index. How many rows are returned by `df.loc[0:2]` compared to `df.iloc[0:2]`?",
        "code_snippet": "import pandas as pd\ndf = pd.DataFrame({'val': [10, 20, 30, 40]})\nprint(len(df.loc[0:2]), len(df.iloc[0:2]))",
        "options": [
            "2 and 2",
            "3 and 2",
            "2 and 3",
            "3 and 3"
        ],
        "correct_answer": 1,
        "explanation": "`loc` is label-based and INCLUSIVE of the endpoint, returning rows 0, 1, 2 (3 rows). `iloc` is integer position-based and EXCLUSIVE of the endpoint, returning rows 0, 1 (2 rows).",
        "hints": [
            "Remember that loc includes both start and stop labels.",
            "iloc follows standard Python slicing where stop is excluded."
        ]
    },
    # Matrices
    {
        "id": "q-mat-01",
        "topic_id": "prac-matrices",
        "concept_id": "concept-mat-det",
        "concept_name": "2x2 Determinant Calculation",
        "practice_type": "numerical",
        "difficulty": "Beginner",
        "question_text": "Compute the determinant of matrix A = [[5, 3], [2, 4]].",
        "options": ["14", "26", "20", "6"],
        "correct_answer": 0,
        "explanation": "det(A) = ad - bc = (5 * 4) - (3 * 2) = 20 - 6 = 14.",
        "hints": [
            "Multiply the main diagonal (5 * 4) and subtract the off-diagonal (3 * 2)."
        ]
    },
    # Percentages
    {
        "id": "q-pct-01",
        "topic_id": "prac-percentages",
        "concept_id": "concept-pct-mult",
        "concept_name": "Successive Discount Multipliers",
        "practice_type": "numerical",
        "difficulty": "Beginner",
        "question_text": "An item priced at $200 receives two successive discounts of 20% and 10%. What is the final selling price?",
        "options": ["$144", "$140", "$150", "$160"],
        "correct_answer": 0,
        "explanation": "Final price = 200 * (1 - 0.20) * (1 - 0.10) = 200 * 0.80 * 0.90 = 200 * 0.72 = $144.",
        "hints": [
            "Multiply by 0.80 for the first discount, then by 0.90 for the second."
        ]
    },
    # STAR Method
    {
        "id": "q-star-01",
        "topic_id": "prac-star-method",
        "concept_id": "concept-star-action",
        "concept_name": "STAR Framework Balance",
        "practice_type": "scenario",
        "difficulty": "Beginner",
        "question_text": "During an interview for a Senior Backend role, a candidate spends 4 minutes describing the market background of their previous company and only 45 seconds on how they engineered the caching solution. What advice best aligns with the STAR method?",
        "options": [
            "The candidate spent appropriate time because market context is the most important part of an engineering answer",
            "Compress the Situation to ~15-20% of the answer and dedicate 50-60% of the time to the Action detailing technical decisions and individual ownership",
            "Eliminate the Result section entirely to talk more about the team's culture",
            "Always use the word 'We' to avoid appearing confident"
        ],
        "correct_answer": 1,
        "explanation": "The STAR framework emphasizes the 'Action' (50-60% of the response). Interviewers assess engineering capability through the technical choices, trade-offs, and personal ownership demonstrated in the Action.",
        "hints": [
            "Which part of STAR showcases the candidate's actual engineering skill?",
            "How much time should be spent on background vs core technical execution?"
        ]
    }
]

# Merge Milestone 5+ Comprehensive Aptitude & English Practice Expansion
try:
    from services.practice_center.curriculum_practice_expansion import (
        APTITUDE_ENGLISH_PRACTICE_TOPICS,
        APTITUDE_ENGLISH_PRACTICE_QUESTIONS
    )
    for _pt in APTITUDE_ENGLISH_PRACTICE_TOPICS:
        if not any(t["id"] == _pt["id"] for t in EXPANDED_PRACTICE_TOPICS):
            EXPANDED_PRACTICE_TOPICS.append(_pt)
    for _pq in APTITUDE_ENGLISH_PRACTICE_QUESTIONS:
        if not any(q["id"] == _pq["id"] for q in EXPANDED_PRACTICE_QUESTIONS):
            EXPANDED_PRACTICE_QUESTIONS.append(_pq)
except Exception:
    pass
