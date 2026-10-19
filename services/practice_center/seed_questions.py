"""
Universal Adaptive Practice Center - Seed Catalog & Question Banks (Milestone 3).
Provides verified, multi-disciplinary practice topics and validated question banks
across all supported disciplines:
- SQL
- Programming (Python, JavaScript, React)
- Data Science & Machine Learning
- Mathematics & Probability
- Electronics & Digital Logic
- Aptitude & Quantitative Reasoning
- English & Technical Communication
- Computer Science (Trees, Operating Systems)
- Professional Skills & REST APIs

Zero external LLM dependency. 100% deterministic, testable, and robust.
"""

import json
import sqlite3
from datetime import datetime, timezone
from database.db import get_db_connection


# =============================================================================
# Practice Topics Definitions
# =============================================================================

PRACTICE_TOPICS = [
    {
        "id": "prac-sql-joins",
        "study_topic_id": "topic-sql-joins",
        "domain": "sql",
        "title": "SQL Joins: Combining Relational Data",
        "slug": "sql-joins",
        "description": "Master INNER, LEFT, RIGHT, and FULL OUTER joins to combine relational tables without losing critical data.",
        "icon": "database",
        "supported_types": ["multiple_choice", "query_writing", "code_output", "scenario"],
        "revision_summary": {
            "concept": "A JOIN combines rows from two or more tables based on a related column between them.",
            "key_rules": [
                "INNER JOIN: Keeps only rows where the join condition matches in BOTH tables.",
                "LEFT JOIN: Keeps ALL rows from the left table, plus matched rows from the right table (NULL if no match).",
                "RIGHT JOIN: Keeps ALL rows from the right table, plus matched rows from the left table.",
                "FULL OUTER JOIN: Keeps all rows from both tables, filling with NULL wherever matches do not exist."
            ],
            "common_mistakes": [
                "Using INNER JOIN when records without corresponding child records must still be visible in reports.",
                "Filtering the right table in a WHERE clause rather than the ON clause in a LEFT JOIN, inadvertently converting it into an INNER JOIN."
            ],
            "diagram": {
                "type": "venn_diagram",
                "left_label": "Employees",
                "right_label": "Departments",
                "overlap_label": "Matching DeptID"
            }
        },
        "order_index": 1
    },
    {
        "id": "prac-python-oop",
        "study_topic_id": "topic-python-oop",
        "domain": "programming",
        "title": "Python OOP: Classes, Objects & Encapsulation",
        "slug": "python-oop",
        "description": "Construct maintainable class hierarchies, initialize instance state with __init__, and protect internal state.",
        "icon": "code",
        "supported_types": ["multiple_choice", "code_output", "code_completion", "debugging"],
        "revision_summary": {
            "concept": "Object-Oriented Programming (OOP) organizes code into classes that bind data attributes with behaviors (methods).",
            "key_rules": [
                "__init__(self, ...) initializes fresh instances upon creation.",
                "'self' represents the specific instance being operated on.",
                "Prefixing an attribute with an underscore (e.g. _balance) indicates internal/protected usage.",
                "Inheritance allows a subclass to reuse and specialize superclass logic via super().__init__()."
            ],
            "common_mistakes": [
                "Forgetting 'self' as the first parameter in instance method definitions.",
                "Using mutable default arguments (like def __init__(self, items=[])) which share state across all instances."
            ],
            "diagram": {
                "type": "class_hierarchy",
                "parent": "Account (balance, deposit())",
                "child": "SavingsAccount (interest_rate, calculate_interest())"
            }
        },
        "order_index": 2
    },
    {
        "id": "prac-linear-regression",
        "study_topic_id": "topic-linear-regression",
        "domain": "data_science",
        "title": "Linear Regression & Gradient Descent",
        "slug": "linear-regression",
        "description": "Fit predictive hyperplanes, formulate Mean Squared Error cost functions, and tune gradient descent parameters.",
        "icon": "chart-line",
        "supported_types": ["multiple_choice", "numerical", "scenario", "true_false"],
        "revision_summary": {
            "concept": "Linear Regression models the linear relationship between independent input features X and a continuous target y.",
            "key_rules": [
                "Hypothesis function: y_pred = w * x + b.",
                "Cost Function: Mean Squared Error (MSE) penalizes large residual errors quadratically.",
                "Gradient Descent: Iteratively updates weights w = w - alpha * (dJ/dw) in the opposite direction of the gradient.",
                "Learning Rate (alpha): Too high causes divergence; too low results in sluggish convergence."
            ],
            "common_mistakes": [
                "Failing to standardize/normalize numerical feature scales before training gradient descent.",
                "Confusing correlation with causation when interpreting regression slope coefficients."
            ],
            "diagram": {
                "type": "scatter_fit",
                "x_axis": "Experience (Years)",
                "y_axis": "Salary ($k)",
                "fit_line": "y = 8.5x + 35"
            }
        },
        "order_index": 3
    },
    {
        "id": "prac-javascript-async",
        "study_topic_id": "topic-javascript-async",
        "domain": "programming",
        "title": "Asynchronous JavaScript: Promises & Async/Await",
        "slug": "javascript-async",
        "description": "Master non-blocking asynchronous execution, event loop microtask queuing, and robust try/catch error handling.",
        "icon": "terminal",
        "supported_types": ["multiple_choice", "code_output", "debugging", "code_completion"],
        "revision_summary": {
            "concept": "JavaScript is single-threaded; asynchronous operations offload I/O to the runtime environment, returning Promises.",
            "key_rules": [
                "A Promise exists in one of three states: Pending, Fulfilled, or Rejected.",
                "async functions automatically wrap their return values into a resolved Promise.",
                "'await' pauses the execution of the enclosing async function until the Promise settles.",
                "Promise microtasks execute immediately after the current synchronous call stack clears, before setTimeout macrotasks."
            ],
            "common_mistakes": [
                "Using await inside a standard Array.forEach loop instead of Promise.all(items.map(...)).",
                "Forgetting to wrap await operations in try/catch, resulting in unhandled promise rejections."
            ],
            "diagram": {
                "type": "event_loop",
                "call_stack": "Call Stack (Sync)",
                "microtasks": "Microtask Queue (Promises)",
                "macrotasks": "Task Queue (Timers/DOM)"
            }
        },
        "order_index": 4
    },
    {
        "id": "prac-react-components",
        "study_topic_id": "topic-react-components",
        "domain": "programming",
        "title": "React Components, Props & Hooks",
        "slug": "react-components",
        "description": "Structure declarative UI components, manage local and derived state with useState, and handle lifecycles with useEffect.",
        "icon": "layers",
        "supported_types": ["multiple_choice", "code_output", "debugging", "short_answer"],
        "revision_summary": {
            "concept": "React builds user interfaces out of reusable, isolated component functions that react to state and prop changes.",
            "key_rules": [
                "Props are immutable data passed down from parent to child components.",
                "State (useState) holds mutable internal component memory that triggers re-renders on update.",
                "Hook rules: Only call hooks at the top level of function components; never inside conditionals or loops.",
                "useEffect runs after rendering; the dependency array controls when the effect re-synchronizes."
            ],
            "common_mistakes": [
                "Directly mutating state variables (e.g. state.count = 5) instead of calling the setter function.",
                "Omitting referenced state variables from the useEffect dependency array, creating stale closures."
            ],
            "diagram": {
                "type": "unidirectional_data_flow",
                "parent": "Parent (State)",
                "arrow": "Props Down, Events Up",
                "child": "Child (Render)"
            }
        },
        "order_index": 5
    },
    {
        "id": "prac-rest-apis",
        "study_topic_id": "topic-rest-apis",
        "domain": "professional_skills",
        "title": "RESTful APIs: HTTP Methods & Status Codes",
        "slug": "rest-apis",
        "description": "Design resource-oriented HTTP endpoints, apply idempotent operations, and return standard status codes.",
        "icon": "globe",
        "supported_types": ["multiple_choice", "scenario", "true_false", "short_answer"],
        "revision_summary": {
            "concept": "REST is an architectural style for networked systems centered around stateless client-server communication with resources.",
            "key_rules": [
                "GET: Retrieve resource representation (Safe & Idempotent).",
                "POST: Create a new subordinate resource (Not idempotent).",
                "PUT: Replace a resource entirely (Idempotent).",
                "PATCH: Partially update a resource.",
                "DELETE: Remove a resource (Idempotent)."
            ],
            "common_mistakes": [
                "Using GET requests for operations that mutate server state.",
                "Returning 200 OK when an internal database or validation failure occurred instead of 4xx or 5xx."
            ],
            "diagram": {
                "type": "http_flow",
                "client": "Client (Request)",
                "method": "POST /api/v1/orders",
                "server": "Server -> 201 Created"
            }
        },
        "order_index": 6
    },
    {
        "id": "prac-bayes-theorem",
        "study_topic_id": "topic-bayes-theorem",
        "domain": "mathematics",
        "title": "Bayes' Theorem & Conditional Probability",
        "slug": "bayes-theorem",
        "description": "Calculate posterior probabilities by updating prior beliefs with new conditional evidence.",
        "icon": "percent",
        "supported_types": ["multiple_choice", "numerical", "scenario"],
        "revision_summary": {
            "concept": "Bayes' Theorem describes the probability of an event based on prior knowledge of conditions related to the event.",
            "key_rules": [
                "Formula: P(A|B) = [P(B|A) * P(A)] / P(B).",
                "P(A): Prior probability of hypothesis A before evidence B is observed.",
                "P(B|A): Likelihood of observing evidence B given hypothesis A is true.",
                "P(B): Total marginal probability of observing evidence B across all states.",
                "P(A|B): Posterior probability of hypothesis A after observing evidence B."
            ],
            "common_mistakes": [
                "Neglecting the base rate P(A) (the base rate fallacy), leading to dramatic overestimation of false positives in rare disease screening.",
                "Confusing P(A|B) with P(B|A)."
            ],
            "diagram": {
                "type": "probability_tree",
                "root": "Population",
                "branch1": "Disease (1%) -> Pos Test (95%)",
                "branch2": "Healthy (99%) -> False Pos (5%)"
            }
        },
        "order_index": 7
    },
    {
        "id": "prac-flip-flops",
        "study_topic_id": "topic-flip-flops",
        "domain": "electronics",
        "title": "Digital Electronics: Flip-Flops & Registers",
        "slug": "flip-flops",
        "description": "Analyze bistable multivibrators, clock-triggered transitions, and truth tables for SR, D, JK, and T flip-flops.",
        "icon": "cpu",
        "supported_types": ["multiple_choice", "true_false", "code_output"],
        "revision_summary": {
            "concept": "Flip-flops are fundamental 1-bit memory storage circuits whose output changes state synchronously with clock pulses.",
            "key_rules": [
                "SR Flip-Flop: S=1 Sets Q=1, R=1 Resets Q=0; S=R=1 is an invalid/forbidden condition.",
                "D Flip-Flop: Transparent data latch; next state Q(next) = D on the active clock edge.",
                "JK Flip-Flop: Eliminates the invalid state; J=K=1 toggles the output Q(next) = ~Q.",
                "T Flip-Flop: Toggle flip-flop; T=1 inverts output on clock, T=0 maintains state."
            ],
            "common_mistakes": [
                "Confusing level-sensitive latches with edge-triggered flip-flops.",
                "Failing to account for clock setup and hold time violations in high-frequency circuits."
            ],
            "diagram": {
                "type": "logic_gate",
                "inputs": "Clock, D",
                "block": "D Flip-Flop",
                "outputs": "Q, Q_bar"
            }
        },
        "order_index": 8
    },
    {
        "id": "prac-time-and-work",
        "study_topic_id": "topic-time-and-work",
        "domain": "aptitude",
        "title": "Quantitative Aptitude: Time and Work (LCM Method)",
        "slug": "time-and-work",
        "description": "Solve multi-worker efficiency problems, pipe/cistern rates, and shared project deadlines using LCM total work units.",
        "icon": "clock",
        "supported_types": ["multiple_choice", "numerical", "short_answer"],
        "revision_summary": {
            "concept": "Time and Work problems calculate the combined duration required by agents of varying efficiencies to complete a task.",
            "key_rules": [
                "Total Work = LCM of individual completion times (expressed in arbitrary 'units' of work).",
                "Efficiency (Rate) = Total Work Units / Days Taken.",
                "Combined Efficiency = Sum of individual efficiencies (Eff_A + Eff_B).",
                "Days Taken Together = Total Work Units / Combined Efficiency."
            ],
            "common_mistakes": [
                "Directly adding completion days (e.g. 10 days + 15 days = 25 days) instead of combining fractional or unit work rates.",
                "Forgetting to account for negative work rates in pipe and cistern drainage problems."
            ],
            "diagram": {
                "type": "lcm_bar",
                "total": "Total Work = 30 Units (LCM of 10 and 15)",
                "a_rate": "A = 3 units/day",
                "b_rate": "B = 2 units/day"
            }
        },
        "order_index": 9
    },
    {
        "id": "prac-active-voice",
        "study_topic_id": "topic-active-voice",
        "domain": "english",
        "title": "Technical Communication: Active Voice & Clarity",
        "slug": "active-voice",
        "description": "Transform passive resume bullet points and engineering documentation into clear, decisive active statements.",
        "icon": "edit-3",
        "supported_types": ["multiple_choice", "scenario", "short_answer"],
        "revision_summary": {
            "concept": "In active voice, the subject performs the action stated by the verb. In passive voice, the subject is acted upon.",
            "key_rules": [
                "Active formula: Subject (Actor) + Strong Verb + Object (Result).",
                "Active sentences are more concise, punchy, and make individual ownership explicit in technical resumes.",
                "Use passive voice only when the actor is completely unknown or the object is intentionally the primary emphasis."
            ],
            "common_mistakes": [
                "Writing resume bullets such as 'A 20% latency reduction was achieved' instead of 'Optimized SQL queries, reducing API latency by 20%'.",
                "Overusing weak filler verbs like 'was involved in', 'responsible for', or 'helped with'."
            ],
            "diagram": {
                "type": "sentence_structure",
                "passive": "Passive: The code was deployed by the engineer.",
                "active": "Active: The engineer deployed the code."
            }
        },
        "order_index": 10
    }
]


# =============================================================================
# Practice Questions Bank
# =============================================================================

PRACTICE_QUESTIONS = [
    # --- SQL Joins Questions ---
    {
        "id": "q-sql-01",
        "topic_id": "prac-sql-joins",
        "concept_id": "concept-sql-inner-left",
        "concept_name": "INNER vs LEFT JOIN",
        "practice_type": "multiple_choice",
        "difficulty": "Beginner",
        "question_text": "You have a Customers table (100 rows) and an Orders table (80 orders placed by 60 unique customers). Which query returns exactly 100 rows, including customers who have never placed an order?",
        "options": [
            "SELECT * FROM Customers c INNER JOIN Orders o ON c.id = o.customer_id;",
            "SELECT * FROM Customers c LEFT JOIN Orders o ON c.id = o.customer_id;",
            "SELECT * FROM Orders o LEFT JOIN Customers c ON o.customer_id = c.id;",
            "SELECT * FROM Customers c CROSS JOIN Orders o;"
        ],
        "correct_answer": 1,
        "explanation": "A LEFT JOIN preserves every row from the left table (Customers) regardless of whether matching records exist in the right table (Orders). Unmatched columns will simply be populated with NULL values.",
        "hints": [
            "Consider which table must have all of its records retained.",
            "Remember that an INNER JOIN drops rows that have no match on the other side.",
            "Customers is on the left side of the JOIN. What join preserves all left-table records?"
        ]
    },
    {
        "id": "q-sql-02",
        "topic_id": "prac-sql-joins",
        "concept_id": "concept-sql-query-write",
        "concept_name": "Writing Join Syntax",
        "practice_type": "query_writing",
        "difficulty": "Intermediate",
        "question_text": "Write a query to retrieve employee names and department names by joining employees 'e' and departments 'd' on 'dept_id'.",
        "options": [],
        "correct_answer": [
            "select e.name, d.name from employees e join departments d on e.dept_id = d.id",
            "select e.name, d.name from employees e inner join departments d on e.dept_id = d.id",
            "select e.name, d.dept_name from employees e join departments d on e.dept_id = d.id",
            "select e.name, d.name from employees e inner join departments d on e.dept_id = d.dept_id"
        ],
        "explanation": "Standard SQL uses 'FROM employees e JOIN departments d ON e.dept_id = d.id' to associate related records.",
        "hints": [
            "Start with SELECT e.name, d.name",
            "Use the FROM clause specifying the employees table with alias 'e'",
            "Include 'JOIN departments d ON e.dept_id = d.id'"
        ]
    },
    {
        "id": "q-sql-03",
        "topic_id": "prac-sql-joins",
        "concept_id": "concept-sql-where-trap",
        "concept_name": "LEFT JOIN WHERE Filtering Trap",
        "practice_type": "scenario",
        "difficulty": "Advanced",
        "question_text": "A developer runs 'SELECT * FROM users u LEFT JOIN subscriptions s ON u.id = s.user_id WHERE s.status = 'active';'. Why did all users without subscriptions disappear from the result set?",
        "options": [
            "Users without subscriptions have a NULL s.status, and NULL = 'active' evaluates to UNKNOWN, which WHERE filters out.",
            "LEFT JOIN automatically ignores NULL values before the WHERE clause runs.",
            "The query produces a syntax error because subqueries are required for status checks.",
            "Relational databases convert all LEFT JOINs to FULL OUTER JOINs when WHERE is present."
        ],
        "correct_answer": 0,
        "explanation": "The WHERE clause filters after the join is formed. Users without subscriptions have NULL for all 's' columns. Since NULL = 'active' evaluates to UNKNOWN, WHERE discards them, effectively converting the LEFT JOIN into an INNER JOIN. The condition should be placed in the ON clause instead.",
        "hints": [
            "What value does s.status have for users who do not have a subscription record?",
            "How does SQL three-valued logic handle comparing NULL to a literal string in WHERE?",
            "Think about the difference in evaluation order between the ON clause and the WHERE clause."
        ]
    },

    # --- Python OOP Questions ---
    {
        "id": "q-py-01",
        "topic_id": "prac-python-oop",
        "concept_id": "concept-py-output",
        "concept_name": "Predict Instance Output",
        "practice_type": "code_output",
        "difficulty": "Beginner",
        "question_text": "What will this Python script print?",
        "code_snippet": "class Greeter:\n    def __init__(self, name):\n        self.name = name\n    def greet(self):\n        return f'Hello, {self.name}!'\n\ng = Greeter('Devi')\nprint(g.greet())",
        "options": [],
        "correct_answer": "Hello, Devi!",
        "explanation": "The Greeter class instantiates with name='Devi', which is bound to self.name. g.greet() formats and returns 'Hello, Devi!'.",
        "hints": [
            "Inspect what argument is passed to Greeter('Devi').",
            "Look at the f-string inside the greet() method.",
            "The expected output matches the exact string printed to console."
        ]
    },
    {
        "id": "q-py-02",
        "topic_id": "prac-python-oop",
        "concept_id": "concept-py-debug",
        "concept_name": "Fix Missing Self Bug",
        "practice_type": "debugging",
        "difficulty": "Intermediate",
        "question_text": "Which line in this Python class definition causes a TypeError when calling counter.increment()?",
        "code_snippet": "1: class Counter:\n2:     def __init__(self):\n3:         self.value = 0\n4:     def increment():\n5:         self.value += 1",
        "options": ["Line 1", "Line 2", "Line 3", "Line 4", "Line 5"],
        "correct_answer": 3,
        "explanation": "Line 4 defines 'def increment():' without the 'self' parameter. In Python, instance methods automatically receive the instance as their first positional argument upon invocation.",
        "hints": [
            "Check the parameter list of all methods in the class.",
            "Notice how __init__ has (self) but increment does not.",
            "Line 4 is missing the self parameter: def increment():"
        ]
    },
    {
        "id": "q-py-03",
        "topic_id": "prac-python-oop",
        "concept_id": "concept-py-encapsulation",
        "concept_name": "Encapsulation & Name Mangling",
        "practice_type": "multiple_choice",
        "difficulty": "Advanced",
        "question_text": "What happens when you define an attribute as 'self.__secret = 42' inside a Python class 'Vault' and then execute 'v = Vault(); print(v.__secret)'?",
        "options": [
            "It raises an AttributeError because double underscores trigger private name mangling to _Vault__secret.",
            "It prints 42 without any restriction because Python has no private variables.",
            "It raises a SyntaxError at runtime during class compilation.",
            "It prints None because private attributes cannot be inspected outside the class."
        ],
        "correct_answer": 0,
        "explanation": "Attributes prefixed with two leading underscores (and at most one trailing underscore) undergo name mangling in Python, transforming self.__secret into self._Vault__secret to prevent accidental namespace collisions in subclasses.",
        "hints": [
            "Think about Python's 'name mangling' mechanism for double-underscore attributes.",
            "The attribute is renamed internally with the class name prefixed.",
            "Direct access to v.__secret fails with AttributeError."
        ]
    },

    # --- Data Science & Linear Regression Questions ---
    {
        "id": "q-ml-01",
        "topic_id": "prac-linear-regression",
        "concept_id": "concept-ml-mse",
        "concept_name": "MSE Residual Calculation",
        "practice_type": "numerical",
        "difficulty": "Beginner",
        "question_text": "Given actual targets y = [10, 20] and model predictions y_hat = [12, 18], calculate the Mean Squared Error (MSE).",
        "options": [],
        "correct_answer": 4.0,
        "explanation": "Residuals are (10 - 12) = -2, and (20 - 18) = 2. Squared residuals are (-2)^2 = 4 and (2)^2 = 4. The mean of [4, 4] is 4.0.",
        "hints": [
            "Find the difference between actual and predicted for each sample.",
            "Square each of those difference values.",
            "Take the arithmetic average of the squared differences."
        ]
    },
    {
        "id": "q-ml-02",
        "topic_id": "prac-linear-regression",
        "concept_id": "concept-ml-gradient",
        "concept_name": "Gradient Descent Learning Rate Tuning",
        "practice_type": "scenario",
        "difficulty": "Intermediate",
        "question_text": "During training, your Mean Squared Error cost J(w) increases exponentially with every iteration instead of decreasing. What is the most effective immediate remedy?",
        "options": [
            "Significantly decrease the learning rate alpha, as the step size is overshooting the local minimum.",
            "Increase the learning rate alpha to escape saddle points faster.",
            "Switch to Mean Absolute Error to avoid computing derivatives.",
            "Add more polynomial features to increase model capacity."
        ],
        "correct_answer": 0,
        "explanation": "When cost diverges and increases across iterations, the gradient descent step size alpha is too large, causing the updates to overshoot the valley and bounce upward along the cost surface.",
        "hints": [
            "What parameter controls how far weights step along the negative gradient vector?",
            "If you overshoot the bottom of the bowl and climb higher on each step, were your steps too big or too small?",
            "Decreasing alpha prevents overshooting and ensures stable convergence."
        ]
    },

    # --- Asynchronous JavaScript Questions ---
    {
        "id": "q-js-01",
        "topic_id": "prac-javascript-async",
        "concept_id": "concept-js-event-loop",
        "concept_name": "Event Loop Microtask Order",
        "practice_type": "code_output",
        "difficulty": "Intermediate",
        "question_text": "What will be printed to the console in order?",
        "code_snippet": "console.log('1');\nsetTimeout(() => console.log('2'), 0);\nPromise.resolve().then(() => console.log('3'));\nconsole.log('4');",
        "options": [],
        "correct_answer": "1\n4\n3\n2",
        "explanation": "Synchronous statements run first ('1', '4'). Next, microtasks (Promise.then callbacks) drain immediately before the next event loop tick ('3'). Finally, timer macrotasks execute ('2').",
        "hints": [
            "Synchronous console logs execute immediately.",
            "Promise callbacks are microtasks, which take priority over setTimeout macrotasks.",
            "The execution order is Sync -> Microtasks -> Macrotasks."
        ]
    },
    {
        "id": "q-js-02",
        "topic_id": "prac-javascript-async",
        "concept_id": "concept-js-promise-all",
        "concept_name": "Parallel Execution with Promise.all",
        "practice_type": "code_completion",
        "difficulty": "Intermediate",
        "question_text": "Complete the statement to execute an array of promise-returning fetch calls in parallel and wait for all to resolve:",
        "code_snippet": "const results = await __________([fetchUser(), fetchPosts(), fetchSettings()]);",
        "options": [],
        "correct_answer": "Promise.all",
        "explanation": "Promise.all takes an iterable of promises and returns a single Promise that fulfills when all of the input promises have fulfilled.",
        "hints": [
            "What built-in static method on the Promise constructor awaits an array of promises concurrently?",
            "It begins with capital 'Promise.'",
            "Answer is Promise.all"
        ]
    },

    # --- React Components Questions ---
    {
        "id": "q-react-01",
        "topic_id": "prac-react-components",
        "concept_id": "concept-react-usestate",
        "concept_name": "State Setter Immutability",
        "practice_type": "multiple_choice",
        "difficulty": "Beginner",
        "question_text": "Why must you pass a callback function to the state setter (e.g. setCount(prev => prev + 1)) when updating state based on its previous value?",
        "options": [
            "React batches state updates asynchronously, so referencing the outer variable directly may read a stale state value.",
            "Passing an arrow function prevents the component from re-rendering.",
            "React will throw an unhandled TypeError if you pass an integer expression directly.",
            "It binds the state variable permanently to the window global object."
        ],
        "correct_answer": 0,
        "explanation": "Because React state updates are batched and scheduled asynchronously, calling setCount(count + 1) multiple times in the same handler uses the stale snapshot value. The updater function receives the guaranteed latest state value.",
        "hints": [
            "Think about state batching in React event handlers.",
            "What happens if three updates are queued within the same microtask?",
            "The updater function receives the latest pending state safely."
        ]
    },

    # --- RESTful APIs Questions ---
    {
        "id": "q-rest-01",
        "topic_id": "prac-rest-apis",
        "concept_id": "concept-rest-idempotence",
        "concept_name": "HTTP Method Idempotency",
        "practice_type": "multiple_choice",
        "difficulty": "Intermediate",
        "question_text": "Which of the following HTTP methods is NOT idempotent?",
        "options": [
            "GET",
            "PUT",
            "DELETE",
            "POST"
        ],
        "correct_answer": 3,
        "explanation": "An operation is idempotent if executing it multiple times produces the same server state as executing it once. POST creates a new subordinate resource on each invocation, making it non-idempotent.",
        "hints": [
            "Idempotency means N identical requests have the exact same effect on the server as 1 request.",
            "Consider which method creates a new entity each time it is submitted.",
            "POST creates multiple records if repeated."
        ]
    },

    # --- Mathematics: Bayes' Theorem Questions ---
    {
        "id": "q-bayes-01",
        "topic_id": "prac-bayes-theorem",
        "concept_id": "concept-bayes-calc",
        "concept_name": "Posterior Probability Calculation",
        "practice_type": "numerical",
        "difficulty": "Intermediate",
        "question_text": "A disease has a prevalence P(D) = 0.01. A test has true positive rate P(T|D) = 0.90 and false positive rate P(T|~D) = 0.05. If a random person tests positive, calculate the total probability of testing positive P(T) to two decimal places.",
        "options": [],
        "correct_answer": 0.06,
        "explanation": "P(T) = P(T|D)*P(D) + P(T|~D)*P(~D) = (0.90 * 0.01) + (0.05 * 0.99) = 0.009 + 0.0495 = 0.0585 ≈ 0.06.",
        "hints": [
            "Use the Law of Total Probability: P(T) = P(T|D)P(D) + P(T|Healthy)P(Healthy).",
            "Calculate disease branch: 0.90 * 0.01 = 0.009.",
            "Calculate healthy branch: 0.05 * 0.99 = 0.0495. Sum both values."
        ]
    },

    # --- Electronics: Flip-Flops Questions ---
    {
        "id": "q-ff-01",
        "topic_id": "prac-flip-flops",
        "concept_id": "concept-ff-jk",
        "concept_name": "JK Flip-Flop Toggle State",
        "practice_type": "multiple_choice",
        "difficulty": "Beginner",
        "question_text": "In a positive edge-triggered JK flip-flop, what is the next state Q(next) when J = 1 and K = 1?",
        "options": [
            "Toggles (inverts the current output Q to ~Q)",
            "Remains unchanged (Hold state)",
            "Sets to 1 unconditionally",
            "Resets to 0 unconditionally"
        ],
        "correct_answer": 0,
        "explanation": "When both J and K inputs are HIGH (1), the JK flip-flop toggles its output state on each active clock transition. This overcomes the invalid condition of the basic SR latch.",
        "hints": [
            "Remember that JK flip-flops were designed to fix the invalid S=1, R=1 condition.",
            "When both inputs are 1, what does the output do on every clock tick?",
            "It alternates/toggles its output."
        ]
    },

    # --- Aptitude: Time and Work Questions ---
    {
        "id": "q-tw-01",
        "topic_id": "prac-time-and-work",
        "concept_id": "concept-tw-lcm",
        "concept_name": "Combined Work Duration",
        "practice_type": "numerical",
        "difficulty": "Beginner",
        "question_text": "Person A can complete a project in 10 days. Person B can complete the same project in 15 days. Working together, how many days will it take them to finish the project?",
        "options": [],
        "correct_answer": 6.0,
        "explanation": "Total Work = LCM(10, 15) = 30 units. A's rate = 30/10 = 3 units/day. B's rate = 30/15 = 2 units/day. Combined rate = 3 + 2 = 5 units/day. Days required = 30 / 5 = 6 days.",
        "hints": [
            "Find the Least Common Multiple (LCM) of 10 and 15 to represent total work units.",
            "LCM(10, 15) = 30 units. What are A's and B's daily work rates?",
            "A does 3 units/day, B does 2 units/day. Together they do 5 units/day."
        ]
    },

    # --- English: Active Voice Questions ---
    {
        "id": "q-eng-01",
        "topic_id": "prac-active-voice",
        "concept_id": "concept-eng-transform",
        "concept_name": "Resume Bullet Transformation",
        "practice_type": "multiple_choice",
        "difficulty": "Beginner",
        "question_text": "Which of the following revisions transforms the passive bullet 'The application architecture was redesigned by our team, resulting in a 40% memory reduction' into a strong, active engineering statement?",
        "options": [
            "Redesigned the application architecture, reducing runtime memory consumption by 40%.",
            "Was responsible for redesigning the application architecture and memory was reduced.",
            "Assisted the team in which application architecture was being redesigned by everyone.",
            "A 40% memory reduction occurred after our team redesigned the application architecture."
        ],
        "correct_answer": 0,
        "explanation": "Option 1 leads directly with a decisive action verb ('Redesigned'), clearly identifies the object ('application architecture'), and states the quantified metric outcome ('reducing memory consumption by 40%').",
        "hints": [
            "Look for the sentence that leads with a strong, active past-tense verb.",
            "Avoid weak filler phrases like 'was responsible for' or passive phrasing 'occurred after'.",
            "The strongest bullet starts immediately with 'Redesigned'."
        ]
    }
]

# Merge Milestone 4.5 Expanded Practice Content
try:
    from services.practice_center.expanded_practice import EXPANDED_PRACTICE_TOPICS, EXPANDED_PRACTICE_QUESTIONS
    for _pt in EXPANDED_PRACTICE_TOPICS:
        if not any(t["id"] == _pt["id"] for t in PRACTICE_TOPICS):
            PRACTICE_TOPICS.append(_pt)
    for _pq in EXPANDED_PRACTICE_QUESTIONS:
        if not any(q["id"] == _pq["id"] for q in PRACTICE_QUESTIONS):
            PRACTICE_QUESTIONS.append(_pq)
except Exception:
    pass


# =============================================================================
# Seeding Execution Function
# =============================================================================

def seed_practice_catalog_if_empty():
    """
    Non-destructively seed practice topics and question banks using INSERT OR IGNORE.
    Preserves all existing user records, submissions, and session progress.
    """
    conn = get_db_connection()
    try:
        cursor = conn.cursor()
        now_iso = datetime.now(timezone.utc).isoformat()

        # 1. Seed Topics
        for topic in PRACTICE_TOPICS:
            cursor.execute('''
                INSERT OR IGNORE INTO practice_topics (
                    id, study_topic_id, domain, title, slug, description,
                    icon, supported_types_json, revision_summary_json,
                    order_index, created_at
                ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
            ''', (
                topic['id'],
                topic.get('study_topic_id'),
                topic['domain'],
                topic['title'],
                topic['slug'],
                topic['description'],
                topic['icon'],
                json.dumps(topic['supported_types']),
                json.dumps(topic['revision_summary']),
                topic['order_index'],
                now_iso
            ))

        # 2. Seed Questions
        for q in PRACTICE_QUESTIONS:
            cursor.execute('''
                INSERT OR IGNORE INTO practice_questions (
                    id, topic_id, concept_id, concept_name, practice_type,
                    difficulty, question_text, code_snippet, options_json,
                    correct_answer_json, explanation, hints_json, metadata_json,
                    created_at
                ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
            ''', (
                q['id'],
                q['topic_id'],
                q['concept_id'],
                q['concept_name'],
                q['practice_type'],
                q['difficulty'],
                q['question_text'],
                q.get('code_snippet'),
                json.dumps(q.get('options', [])),
                json.dumps(q['correct_answer']),
                q['explanation'],
                json.dumps(q.get('hints', [])),
                json.dumps(q.get('metadata', {})),
                now_iso
            ))

        conn.commit()
    finally:
        conn.close()
