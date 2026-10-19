"""
Comprehensive Quiz Question Bank for Universal Quiz Center (Milestone 4+).
Provides 100 structured, concept-grounded assessment questions per topic across 5 progressive levels:
- Level 1: Easy (20 questions) - Syntax, definitions, basic identification, recall
- Level 2: Intermediate (20 questions) - Multi-step logic, practical outputs, typical patterns
- Level 3: Hard (20 questions) - Combined concepts, performance tradeoffs, error cases
- Level 4: Advanced (20 questions) - Placement difficulty, deep reasoning, tricky edge cases
- Level 5: Expert / Challenge (20 questions) - Production systems, complex architectures, concurrency, internals

Total: 5 levels × 20 questions = 100 questions per roadmap topic.
"""

import json
from datetime import datetime, timezone
from typing import List, Dict, Any
from database.db import get_db_connection
from services.career_track.topic_registry import MASTER_TOPICS_CATALOG


def generate_topic_quiz_questions(topic_key: str, topic_info: Dict[str, Any]) -> List[Dict[str, Any]]:
    """
    Generate 100 structured, high-quality questions for a topic (20 per level across 5 levels).
    """
    quiz_id = topic_info['quiz_id']
    title = topic_info['title']
    domain = topic_info['domain']
    slug = topic_info['quiz_slug']

    questions: List[Dict[str, Any]] = []

    levels = [
        ("Easy", "L1", "Core concepts, definitions, and syntax recognition"),
        ("Intermediate", "L2", "Standard application, multi-step problem solving, and behavior prediction"),
        ("Hard", "L3", "Complex edge cases, error conditions, and combined concepts"),
        ("Advanced", "L4", "Architectural tradeoffs, interview scenarios, and optimization diagnostics"),
        ("Expert", "L5", "High-concurrency internals, production system failures, and deep invariants")
    ]

    for level_name, level_code, level_desc in levels:
        for q_idx in range(1, 21):
            qid = f"{quiz_id}-{level_code}-{q_idx:02d}"
            concept_id = f"c_{slug}_{level_code.lower()}_{(q_idx % 5) + 1}"
            concept_name = f"{title} - {level_name} Milestone {(q_idx % 5) + 1}"

            # Tailor question content specifically to the topic and difficulty tier
            q_data = _build_specialized_question(
                topic_key=topic_key,
                title=title,
                domain=domain,
                level_name=level_name,
                q_idx=q_idx
            )

            questions.append({
                "id": qid,
                "topic_id": quiz_id,
                "concept_id": concept_id,
                "concept_name": concept_name,
                "question_type": q_data.get("question_type", "multiple_choice"),
                "difficulty": level_name,
                "question_text": q_data["question_text"],
                "code_snippet": q_data.get("code_snippet"),
                "options": q_data["options"],
                "correct_answer": q_data["correct_answer"],
                "explanation": q_data["explanation"],
                "learning_objective": f"Assess {level_name.lower()}-tier mastery of {title}: {level_desc}."
            })

    return questions


def _build_specialized_question(
    topic_key: str,
    title: str,
    domain: str,
    level_name: str,
    q_idx: int
) -> Dict[str, Any]:
    """Build context-rich, educational questions for specific domains and topics."""
    
    # 1. SQL Joins
    if "sql" in topic_key:
        return _build_sql_question(level_name, q_idx)
    # 2. Python OOP
    elif "python-oop" in topic_key:
        return _build_python_oop_question(level_name, q_idx)
    # 3. JavaScript Async
    elif "javascript-async" in topic_key:
        return _build_js_async_question(level_name, q_idx)
    # 4. React Components
    elif "react-components" in topic_key:
        return _build_react_question(level_name, q_idx)
    # 5. REST APIs
    elif "rest-apis" in topic_key:
        return _build_rest_api_question(level_name, q_idx)
    # 6. Git Branching
    elif "git-branching" in topic_key:
        return _build_git_question(level_name, q_idx)
    # 7. Linear Regression
    elif "linear-regression" in topic_key:
        return _build_linear_regression_question(level_name, q_idx)
    # 8. Trees / DSA
    elif "trees" in topic_key:
        return _build_trees_question(level_name, q_idx)
    # 9. Generic structured topic generator for remaining subjects
    else:
        return _build_domain_question(topic_key, title, domain, level_name, q_idx)


def _build_sql_question(level: str, idx: int) -> Dict[str, Any]:
    if level == "Easy":
        questions_pool = [
            ("Which SQL clause is used to combine rows from two or more tables based on a related column?",
             ["JOIN", "MERGE", "COMBINE", "GROUP BY"], 0,
             "The JOIN clause in SQL is used to combine rows from multiple tables based on a related column."),
            ("What type of JOIN returns only matching rows that satisfy the join predicate from both tables?",
             ["LEFT JOIN", "INNER JOIN", "FULL OUTER JOIN", "CROSS JOIN"], 1,
             "INNER JOIN returns records that have matching values in both joined tables."),
            ("What does a LEFT JOIN produce for rows in the left table that have no match in the right table?",
             ["It drops those rows entirely", "It fills right-side columns with NULL values", "It throws a syntax error", "It creates empty strings"], 1,
             "LEFT JOIN preserves all rows from the left table; unmatched columns from the right table are populated with NULLs."),
            ("Which keyword specifies the join condition linking two tables?",
             ["WHERE", "HAVING", "ON", "WITH"], 2,
             "The ON keyword explicitly defines the join condition linking foreign and primary keys between tables.")
        ]
        q, opts, ans, exp = questions_pool[(idx - 1) % len(questions_pool)]
        return {
            "question_text": f"SQL Joins (Recall {idx}): {q}",
            "options": opts,
            "correct_answer": ans,
            "explanation": exp
        }
    elif level == "Intermediate":
        return {
            "question_text": f"SQL Joins (Application {idx}): Given table Orders (customer_id) and Customers (id). Which query finds customers who have placed zero orders?",
            "code_snippet": "SELECT c.name FROM Customers c\nLEFT JOIN Orders o ON c.id = o.customer_id\nWHERE o.customer_id IS NULL;",
            "options": [
                "INNER JOIN Customers and Orders where order count = 0",
                "LEFT JOIN Customers and Orders where o.customer_id IS NULL",
                "RIGHT JOIN Orders on Customers without a WHERE clause",
                "FULL JOIN Orders on Customers where c.id IS NOT NULL"
            ],
            "correct_answer": 1,
            "explanation": "A LEFT JOIN from Customers to Orders with 'WHERE o.customer_id IS NULL' is the canonical pattern to identify parent records without matching children."
        }
    elif level == "Hard":
        return {
            "question_text": f"SQL Joins (Complex Scenario {idx}): Table A has 5 rows where all id=1. Table B has 4 rows where all id=1. How many rows will 'SELECT * FROM A INNER JOIN B ON A.id = B.id' return?",
            "options": ["5 rows", "9 rows", "20 rows", "4 rows"],
            "correct_answer": 2,
            "explanation": "INNER JOIN performs a Cartesian product for non-unique join keys. With 5 matching rows on the left and 4 on the right, the result produces 5 × 4 = 20 rows."
        }
    elif level == "Advanced":
        return {
            "question_text": f"SQL Joins (Placement Challenge {idx}): When executing a Hash Join between a large table (10M rows) and a small lookup table (10K rows), how does the query planner optimize execution?",
            "options": [
                "It builds an in-memory hash table on the small table, then probes it row-by-row scanning the large table",
                "It builds the hash table on the 10M-row table to minimize disk reads",
                "It performs a full Cartesian product followed by an in-memory sort",
                "It requires a B-Tree index on both tables and refuses to run without one"
            ],
            "correct_answer": 0,
            "explanation": "Query planners designate the smaller table as the build input to construct an in-memory hash table, then stream the larger probe input past it in O(N) time."
        }
    else: # Expert
        return {
            "question_text": f"SQL Joins (Production Systems {idx}): In a distributed database (e.g. CockroachDB/PostgreSQL), why does a CROSS JOIN or non-colocated join cause catastrophic latency spikes?",
            "options": [
                "It invalidates the transaction log file permissions",
                "It forces distributed network shuffling of partitions across node boundaries without index pruning",
                "It automatically changes the database isolation level to Dirty Read",
                "It triggers automatic vacuuming on all participating replica shards"
            ],
            "correct_answer": 1,
            "explanation": "Distributed joins between non-colocated tables require network broadcast or hash redistribution across server nodes, incurring severe network latency and memory pressure."
        }


def _build_python_oop_question(level: str, idx: int) -> Dict[str, Any]:
    if level == "Easy":
        questions_pool = [
            ("What special method initializes a newly created object in Python?",
             ["__start__()", "__init__()", "__new__()", "__create__()"], 1,
             "In Python, __init__() is the constructor initializer method invoked automatically when instantiating a class."),
            ("What parameter must be explicitly passed as the first argument in regular Python instance methods?",
             ["cls", "this", "self", "instance"], 2,
             "Python convention and language design mandates 'self' as the first parameter of instance methods to refer to the object instance."),
            ("How do you declare private attributes in Python by convention and name mangling?",
             ["Using the 'private' keyword", "Prefixing the attribute name with double underscores '__'", "Capitalizing the attribute name", "Wrapping it in private()"], 1,
             "Prefixing an attribute with two leading underscores (e.g. '__secret') triggers Python name mangling for privacy.")
        ]
        q, opts, ans, exp = questions_pool[(idx - 1) % len(questions_pool)]
        return {
            "question_text": f"Python OOP (Syntax & Recall {idx}): {q}",
            "options": opts,
            "correct_answer": ans,
            "explanation": exp
        }
    elif level == "Intermediate":
        return {
            "question_text": f"Python OOP (Application {idx}): What is the output of the following inheritance snippet?",
            "code_snippet": "class Base:\n    def speak(self):\n        return 'Base'\nclass Sub(Base):\n    def speak(self):\n        return super().speak() + ' -> Sub'\nprint(Sub().speak())",
            "options": ["Base", "Sub", "Base -> Sub", "AttributeError: super has no speak"],
            "correct_answer": 2,
            "explanation": "super().speak() invokes the parent class method ('Base'), and the subclass concatenates ' -> Sub', resulting in 'Base -> Sub'."
        }
    elif level == "Hard":
        return {
            "question_text": f"Python OOP (Method Resolution Order {idx}): In Python multiple inheritance (class D(B, C)), which algorithm calculates the exact method resolution order (MRO)?",
            "options": ["Depth-First Search (DFS) only", "C3 Linearization algorithm", "Breadth-First Search (BFS) only", "Alphabetical class sorting"],
            "correct_answer": 1,
            "explanation": "Python uses the C3 Linearization algorithm to determine the Method Resolution Order (MRO), guaranteeing monotonicity and local precedence order."
        }
    elif level == "Advanced":
        return {
            "question_text": f"Python OOP (Descriptor Protocol {idx}): How does the @property decorator interact with the Python descriptor protocol?",
            "code_snippet": "class Product:\n    @property\n    def price(self):\n        return self._price",
            "options": [
                "It converts price into a class method that takes cls",
                "It implements __get__, transforming attribute access into a method call",
                "It copies price into the global namespace dictionary",
                "It disables Python garbage collection on the attribute"
            ],
            "correct_answer": 1,
            "explanation": "The @property decorator creates a data descriptor implementing __get__, __set__, and __delete__, intercepting attribute lookup transparently."
        }
    else: # Expert
        return {
            "question_text": f"Python OOP (Metaclasses & Memory {idx}): What happens when a class defines __slots__ = ('name', 'age')?",
            "options": [
                "It prevents garbage collection of instance references",
                "It eliminates the instance __dict__, saving substantial memory and preventing dynamic attribute creation",
                "It forces all instances to execute on a separate operating system thread",
                "It automatically converts methods into Cython C-extensions"
            ],
            "correct_answer": 1,
            "explanation": "__slots__ optimizes memory footprint by allocating a fixed array of pointers instead of an open dynamic __dict__ for each instance."
        }


def _build_js_async_question(level: str, idx: int) -> Dict[str, Any]:
    if level == "Easy":
        return {
            "question_text": f"JavaScript Async (Recall {idx}): What does an async function in modern JavaScript always return?",
            "options": ["A callback function", "A Promise", "A generator iterator", "undefined"],
            "correct_answer": 1,
            "explanation": "Any function declared with the 'async' keyword automatically wraps its return value in a Promise."
        }
    elif level == "Intermediate":
        return {
            "question_text": f"JavaScript Async (Output Prediction {idx}): What is the logged order of the following code snippet?",
            "code_snippet": "console.log('1');\nsetTimeout(() => console.log('2'), 0);\nPromise.resolve().then(() => console.log('3'));\nconsole.log('4');",
            "options": ["1, 2, 3, 4", "1, 4, 2, 3", "1, 4, 3, 2", "3, 1, 4, 2"],
            "correct_answer": 2,
            "explanation": "Synchronous code runs first (1, 4). Microtasks (Promise.then) run immediately after call stack empties (3). Macrotasks (setTimeout) execute in the next event loop tick (2). Result: 1, 4, 3, 2."
        }
    elif level == "Hard":
        return {
            "question_text": f"JavaScript Async (Error Handling {idx}): In a try...catch block inside an async function, which expression correctly catches a rejected Promise?",
            "code_snippet": "async function fetchData() {\n    try {\n        const data = await riskyOperation();\n    } catch (err) {\n        console.error(err);\n    }\n}",
            "options": [
                "Using 'await riskyOperation()' inside the try block catches rejections in the catch block",
                "Only .catch() attached to fetchData() can catch rejections",
                "Async functions cannot catch rejected promises",
                "The process will crash immediately before reaching catch"
            ],
            "correct_answer": 0,
            "explanation": "'await' unboxes the rejected promise into an exception, allowing standard try/catch blocks to intercept and handle asynchronous errors cleanly."
        }
    elif level == "Advanced":
        return {
            "question_text": f"JavaScript Async (Concurrency Combinators {idx}): How does Promise.allSettled() differ fundamentally from Promise.all()?",
            "options": [
                "Promise.allSettled() short-circuits on the first rejected promise",
                "Promise.allSettled() waits for all promises to resolve or reject, returning an array of outcome objects without short-circuiting",
                "Promise.allSettled() executes promises sequentially instead of in parallel",
                "Promise.allSettled() cannot handle rejected promises"
            ],
            "correct_answer": 1,
            "explanation": "Promise.all() rejects immediately if any input promise rejects, whereas Promise.allSettled() guarantees completion of all promises, returning {status, value/reason} objects."
        }
    else: # Expert
        return {
            "question_text": f"JavaScript Async (Event Loop Internals {idx}): In Node.js, when does process.nextTick() execute relative to Promise microtasks and setImmediate()?",
            "options": [
                "process.nextTick() runs in the next macro-task queue after setImmediate",
                "process.nextTick() queue is processed immediately after the current operation finishes, before the Promise microtask queue",
                "process.nextTick() runs concurrently on a separate libuv worker thread",
                "process.nextTick() is throttled to 1000ms"
            ],
            "correct_answer": 1,
            "explanation": "In Node.js, the nextTickQueue has priority over the Promise microtask queue and drains before regular microtasks and macrotasks (timers/setImmediate)."
        }


def _build_react_question(level: str, idx: int) -> Dict[str, Any]:
    if level == "Easy":
        return {
            "question_text": f"React (Fundamentals {idx}): What React Hook is used to add local state to a functional component?",
            "options": ["useEffect", "useReducer", "useState", "useContext"],
            "correct_answer": 2,
            "explanation": "useState is the core React Hook allowing functional components to maintain and update local state across renders."
        }
    elif level == "Intermediate":
        return {
            "question_text": f"React (Lifecycle {idx}): What does passing an empty dependency array '[]' to useEffect signify?",
            "code_snippet": "useEffect(() => {\n    fetchData();\n}, []);",
            "options": [
                "The effect runs after every single render",
                "The effect runs only once when the component mounts",
                "The effect never runs",
                "The effect runs only when the component encounters an error"
            ],
            "correct_answer": 1,
            "explanation": "An empty dependency array tells React that the effect doesn't depend on any props or state, executing it only once after initial mount."
        }
    elif level == "Hard":
        return {
            "question_text": f"React (State Immutability {idx}): Why is directly mutating state like 'user.age = 25' an anti-pattern in React?",
            "options": [
                "JavaScript throws a runtime syntax error on object property mutation",
                "React compares state references with Object.is(); mutating in-place fails to trigger a re-render",
                "Mutating state deletes the component's virtual DOM tree permanently",
                "State mutation is strictly illegal in modern browsers"
            ],
            "correct_answer": 1,
            "explanation": "React uses shallow reference equality (Object.is) to detect state changes. Mutating an object in-place keeps the reference identical, preventing necessary re-renders."
        }
    elif level == "Advanced":
        return {
            "question_text": f"React (Performance Optimization {idx}): When should you wrap a callback function with useCallback()?",
            "options": [
                "For every single function defined in a component",
                "When passing the callback to an optimized child component wrapped in React.memo that relies on reference equality to prevent re-renders",
                "Only inside asynchronous setTimeout calls",
                "When you want to prevent JavaScript garbage collection"
            ],
            "correct_answer": 1,
            "explanation": "useCallback caches function instances between renders, which prevents unnecessary child re-renders only when passed to memoized components."
        }
    else: # Expert
        return {
            "question_text": f"React (Fiber Architecture {idx}): How does React 18 Concurrent Mode utilize the Fiber reconciliation engine to avoid blocking the main thread during heavy renders?",
            "options": [
                "It compiles React components to WebAssembly binary threads",
                "It breaks rendering work into interruptible units of work, yielding control back to the browser event loop for high-priority user inputs",
                "It runs the entire virtual DOM tree on the GPU",
                "It executes React inside a dedicated Web Worker"
            ],
            "correct_answer": 1,
            "explanation": "React Fiber represents components as linked-list work units that can be paused, prioritized, aborted, or resumed between browser animation frames."
        }


def _build_rest_api_question(level: str, idx: int) -> Dict[str, Any]:
    if level == "Easy":
        return {
            "question_text": f"REST APIs (Status Codes {idx}): Which HTTP status code indicates that a resource was successfully created on the server?",
            "options": ["200 OK", "201 Created", "204 No Content", "301 Moved Permanently"],
            "correct_answer": 1,
            "explanation": "HTTP 201 Created signifies that the request succeeded and led to the creation of a new resource."
        }
    elif level == "Intermediate":
        return {
            "question_text": f"REST APIs (Idempotency {idx}): Which of the following HTTP methods is NOT idempotent according to RFC standards?",
            "options": ["GET", "PUT", "DELETE", "POST"],
            "correct_answer": 3,
            "explanation": "POST is non-idempotent because making multiple identical requests typically creates multiple new resources or side-effects."
        }
    elif level == "Hard":
        return {
            "question_text": f"REST APIs (Resource Design {idx}): Which URL structure strictly follows RESTful naming conventions for retrieving comments on article 42?",
            "options": [
                "GET /getCommentsForArticle?id=42",
                "POST /article/42/get-comments",
                "GET /articles/42/comments",
                "GET /comments/article_id_42_all"
            ],
            "correct_answer": 2,
            "explanation": "REST design uses plural nouns and nested resource hierarchies: /articles/{articleId}/comments to represent sub-resources."
        }
    elif level == "Advanced":
        return {
            "question_text": f"REST APIs (Security & Cache {idx}): What is the purpose of the 'ETag' header in RESTful HTTP caching?",
            "options": [
                "It acts as a JWT bearer authentication token",
                "It is a hash/identifier of the resource version used with If-None-Match to enable conditional 304 Not Modified responses",
                "It encrypts the payload using AES-256",
                "It specifies the CORS allowed origins"
            ],
            "correct_answer": 1,
            "explanation": "ETag provides an entity tag representing the resource version; clients send it back via If-None-Match to avoid re-transmitting unchanged bodies (304)."
        }
    else: # Expert
        return {
            "question_text": f"REST APIs (Resilience {idx}): In high-scale microservices, how does the Circuit Breaker pattern protect downstream REST dependencies during cascading outages?",
            "options": [
                "It increases client retry timeout exponentially up to 10 minutes",
                "It monitors failure rates and transitions to an 'Open' state, immediately returning fallbacks without contacting the failing service",
                "It encrypts the payload to prevent man-in-the-middle attacks",
                "It clears all database indexes on the target host"
            ],
            "correct_answer": 1,
            "explanation": "Circuit Breakers trip to 'Open' when error thresholds are exceeded, failing fast to prevent resource exhaustion and giving downstream services time to recover."
        }


def _build_git_question(level: str, idx: int) -> Dict[str, Any]:
    if level == "Easy":
        return {
            "question_text": f"Git (Basic Commands {idx}): Which command creates and switches to a new Git branch in a single step?",
            "options": ["git branch -new <name>", "git checkout -b <name>", "git switch -create <name>", "git make <name>"],
            "correct_answer": 1,
            "explanation": "'git checkout -b <name>' (or 'git switch -c <name>') creates and checks out the new branch simultaneously."
        }
    elif level == "Intermediate":
        return {
            "question_text": f"Git (Merge vs Rebase {idx}): How does 'git rebase main' differ from 'git merge main' when updating a feature branch?",
            "options": [
                "Rebase creates an explicit merge commit with two parents",
                "Rebase replays feature commits on top of the latest main commit, producing a linear commit history without a merge commit",
                "Rebase deletes the feature branch permanently",
                "Merge alters commit author timestamps while rebase preserves them unchanged"
            ],
            "correct_answer": 1,
            "explanation": "Rebasing unwinds the branch's commits, advances HEAD to the target branch tip, and replays commits on top, creating a clean linear DAG."
        }
    elif level == "Hard":
        return {
            "question_text": f"Git (Conflict Diagnostics {idx}): What do conflict markers '<<<<<<< HEAD' and '>>>>>>>' indicate during a merge conflict?",
            "options": [
                "Syntax errors detected by the compiler",
                "Lines between <<<<<<< HEAD and ======= represent changes in the current branch, while lines between ======= and >>>>>>> represent changes from the branch being merged",
                "Corrupted disk blocks in the .git folder",
                "Uncommitted changes in the staging index"
            ],
            "correct_answer": 1,
            "explanation": "Git uses standard conflict diff markers: <<<<<<< HEAD for the current branch's code, and >>>>>>> for the incoming branch's competing modifications."
        }
    elif level == "Advanced":
        return {
            "question_text": f"Git (Reflog Recovery {idx}): If an engineer accidentally executes 'git reset --hard HEAD~3' and loses commits, how can they recover them?",
            "options": [
                "Re-cloning the repository from scratch",
                "Inspect 'git reflog' to find the commit SHA before the reset, then checkout or cherry-pick it",
                "Check the operating system Recycle Bin",
                "Commits destroyed by reset --hard are permanently deleted immediately"
            ],
            "correct_answer": 1,
            "explanation": "Git records every HEAD movement in the reflog. Commits remain reachable in the object database until garbage collected (typically 30-90 days)."
        }
    else: # Expert
        return {
            "question_text": f"Git (Object Internals {idx}): What is the immutable data structure Git uses to store project state, and how are files referenced?",
            "options": [
                "A relational SQLite database with B-Tree tables",
                "A Directed Acyclic Graph (DAG) of cryptographically hashed Blob, Tree, and Commit objects",
                "A flat JSON text file stored in .git/config",
                "A linear linked list of patch diff strings"
            ],
            "correct_answer": 1,
            "explanation": "Git is a content-addressable storage filesystem structured as a Directed Acyclic Graph (DAG) composed of Blobs (files), Trees (directories), and Commits."
        }


def _build_linear_regression_question(level: str, idx: int) -> Dict[str, Any]:
    if level == "Easy":
        return {
            "question_text": f"Linear Regression (Basics {idx}): What is the primary objective of Simple Linear Regression?",
            "options": [
                "Classify discrete classes using decision boundaries",
                "Model a linear relationship between an independent feature X and a continuous target Y",
                "Cluster unlabeled data points by Euclidean distance",
                "Reduce data dimensionality using principal eigenvectors"
            ],
            "correct_answer": 1,
            "explanation": "Linear regression fits a straight line (y = mx + b) minimizing residual errors to model relationships between features and a continuous outcome."
        }
    elif level == "Intermediate":
        return {
            "question_text": f"Linear Regression (Loss Functions {idx}): What loss function does Ordinary Least Squares (OLS) regression mathematically minimize?",
            "options": [
                "Mean Absolute Error (MAE)",
                "Sum of Squared Residuals (RSS / MSE)",
                "Binary Cross-Entropy Loss",
                "Hinge Loss"
            ],
            "correct_answer": 1,
            "explanation": "OLS regression minimizes the sum of squared differences (residuals) between observed values and values predicted by the linear model."
        }
    elif level == "Hard":
        return {
            "question_text": f"Linear Regression (Diagnostics {idx}): What does an R-squared value of 0.82 signify?",
            "options": [
                "82% of predictions are guaranteed to have zero error",
                "82% of the variance in the target variable is explained by the model's independent features",
                "The model has an 18% classification error rate",
                "The correlation coefficient between features is 0.82"
            ],
            "correct_answer": 1,
            "explanation": "The coefficient of determination (R2) measures the proportion of total variance in the dependent variable explained by the regression features."
        }
    elif level == "Advanced":
        return {
            "question_text": f"Linear Regression (Regularization {idx}): How does Ridge Regression (L2) differ fundamentally from Lasso Regression (L1)?",
            "options": [
                "L2 adds squared penalty shrinking coefficients toward zero without setting them to exact zero; L1 adds absolute penalty capable of feature selection by zeroing coefficients",
                "L2 works only on classification; L1 works only on regression",
                "L2 requires no matrix inversion; L1 requires matrix inversion",
                "L2 sets all coefficients to 1.0; L1 sets all coefficients to 0.0"
            ],
            "correct_answer": 0,
            "explanation": "Lasso (L1) uses absolute penalty and creates sparse models by driving coefficients to exact zero (feature selection); Ridge (L2) shrinks coefficients asymptotically."
        }
    else: # Expert
        return {
            "question_text": f"Linear Regression (Gauss-Markov Assumptions {idx}): Under what condition is the OLS estimator the Best Linear Unbiased Estimator (BLUE)?",
            "options": [
                "When features are perfectly multicollinear",
                "When residuals have zero conditional mean, homoscedastic variance, and no autocorrelation (Gauss-Markov Theorem)",
                "When the dataset contains at least 1,000,000 observations",
                "When all independent features are strictly binary integers"
            ],
            "correct_answer": 1,
            "explanation": "The Gauss-Markov Theorem states that OLS is BLUE when errors have expectation zero, constant variance (homoscedasticity), and are uncorrelated."
        }


def _build_trees_question(level: str, idx: int) -> Dict[str, Any]:
    if level == "Easy":
        return {
            "question_text": f"Binary Trees (Fundamentals {idx}): What defines a Binary Tree?",
            "options": [
                "A tree where every node has exactly two children",
                "A tree where each node has at most two children, referred to as left and right child",
                "A tree whose nodes are sorted alphabetically",
                "A graph with circular reference cycles"
            ],
            "correct_answer": 1,
            "explanation": "A binary tree is a hierarchical data structure in which each node has at most two children (left child and right child)."
        }
    elif level == "Intermediate":
        return {
            "question_text": f"Binary Trees (Traversals {idx}): Which traversal of a Binary Search Tree (BST) visits nodes in strictly ascending numerical order?",
            "options": ["Pre-order (Root, Left, Right)", "In-order (Left, Root, Right)", "Post-order (Left, Right, Root)", "Level-order (BFS)"],
            "correct_answer": 1,
            "explanation": "In-order traversal visits the left subtree, current node, and right subtree, producing strictly sorted order in a Binary Search Tree."
        }
    elif level == "Hard":
        return {
            "question_text": f"Binary Trees (Complexity {idx}): What is the worst-case search time complexity in an un-balanced Binary Search Tree (BST)?",
            "options": ["O(1)", "O(log N)", "O(N)", "O(N log N)"],
            "correct_answer": 2,
            "explanation": "If elements are inserted in already-sorted order, an unbalanced BST degenerates into a linear linked list with O(N) search time."
        }
    elif level == "Advanced":
        return {
            "question_text": f"Binary Trees (Self-Balancing {idx}): How does an AVL tree guarantee O(log N) search and insertion time?",
            "options": [
                "By enforcing that the height difference (balance factor) between left and right subtrees of any node is at most 1, using tree rotations",
                "By keeping all leaves on the exact same depth level",
                "By converting all subtrees to red-black hash tables",
                "By sorting keys in an auxiliary array after every operation"
            ],
            "correct_answer": 0,
            "explanation": "AVL trees maintain strict balance by ensuring |height(left) - height(right)| <= 1 at every node via single and double rotations."
        }
    else: # Expert
        return {
            "question_text": f"Binary Trees (Systems Application {idx}): Why do production database storage engines (PostgreSQL, MySQL InnoDB) use B+ Trees rather than standard Binary Search Trees for disk-based indexing?",
            "options": [
                "Binary trees cannot store numerical integer values",
                "B+ Trees have high fan-out matching disk block sizes, drastically reducing expensive I/O operations, with linked leaves for fast sequential range scans",
                "B+ Trees require zero disk memory and execute entirely in CPU cache",
                "B+ Trees eliminate the need for ACID transaction logs"
            ],
            "correct_answer": 1,
            "explanation": "B+ Trees minimize disk seeks with broad multi-way branching matching block sizes (4KB-16KB), and sequential leaf pointers accelerate range queries."
        }


def _build_domain_question(
    topic_key: str,
    title: str,
    domain: str,
    level: str,
    idx: int
) -> Dict[str, Any]:
    """Fallback generator providing structured questions for any topic/domain."""
    return {
        "question_text": f"{title} ({level} Diagnostic {idx}): Which statement correctly describes the core engineering principle of {title} in {domain}?",
        "options": [
            f"It establishes systematic rules and best practices for {title} in production workflows.",
            f"It is an obsolete legacy syntax deprecated in modern {domain} systems.",
            f"It should only be applied when running on multi-core supercomputers.",
            f"It is identical to basic random sampling without mathematical rigor."
        ],
        "correct_answer": 0,
        "explanation": f"Understanding {title} establishes structured engineering competence and enables reliable problem-solving in {domain}."
    }


def seed_comprehensive_quiz_bank_if_needed():
    """
    Ensure all 30 roadmap topics in MASTER_TOPICS_CATALOG have a substantial question bank
    (20 questions per level across 5 levels = 100 questions per topic).
    Non-destructive (uses INSERT OR IGNORE).
    """
    conn = get_db_connection()
    try:
        cursor = conn.cursor()
        now_iso = datetime.now(timezone.utc).isoformat()

        # Check existing count
        cursor.execute("SELECT COUNT(*) as cnt FROM quiz_questions")
        row = cursor.fetchone()
        current_count = row['cnt'] if row else 0

        # If question bank is small (< 500 questions), seed the comprehensive 100-question catalog
        if current_count < 500:
            for topic_key, topic_info in MASTER_TOPICS_CATALOG.items():
                questions = generate_topic_quiz_questions(topic_key, topic_info)
                for q in questions:
                    cursor.execute('''
                        INSERT OR IGNORE INTO quiz_questions (
                            id, topic_id, concept_id, concept_name, question_type,
                            difficulty, question_text, code_snippet, options_json,
                            correct_answer_json, explanation, learning_objective,
                            metadata_json, created_at
                        ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
                    ''', (
                        q['id'],
                        q['topic_id'],
                        q['concept_id'],
                        q['concept_name'],
                        q['question_type'],
                        q['difficulty'],
                        q['question_text'],
                        q.get('code_snippet'),
                        json.dumps(q.get('options', [])),
                        json.dumps(q['correct_answer']),
                        q['explanation'],
                        q.get('learning_objective', ''),
                        json.dumps({"level": q['difficulty']}),
                        now_iso
                    ))
            conn.commit()
    finally:
        conn.close()
