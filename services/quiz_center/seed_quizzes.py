"""
Deterministic Seed Catalog for Universal Quiz Center & Adaptive Assessment Foundation (Milestone 4).
Contains high-quality, verified, concept-tagged quiz questions across all 13 core disciplines:
- Python OOP
- SQL Joins
- Binary Trees
- Operating Systems Deadlocks
- Machine Learning (Linear Regression)
- JavaScript Async
- React Components
- Java Collections
- Bayes' Theorem
- Sequential Logic Flip-Flops
- Quantitative Aptitude (Time and Work)
- Professional Communication (Active Voice)
- RESTful APIs

Strict pedagogical standards:
- Factually accurate, unambiguous, concept-specific
- Meaningful educational explanations explaining why the answer is correct and what concept to review
- Conceptual difficulties: Foundation, Application, Reasoning, Challenge
- Multi-format: multiple_choice, multi_select, true_false, code_output, code_completion, query_writing, numerical, scenario
- Universal Search metadata: searchable keywords, course/subject linkage
"""

import json
from datetime import datetime, timezone
from typing import List, Dict, Any
from database.db import get_db_connection


SEED_QUIZ_TOPICS: List[Dict[str, Any]] = [
    {
        "id": "quiz-python-oop",
        "study_topic_id": "topic-python-oop",
        "practice_topic_id": "prac-python-oop",
        "domain": "Programming",
        "title": "Python Object-Oriented Programming",
        "slug": "python-oop",
        "description": "Assess encapsulation, inheritance hierarchy, polymorphism, and magic dunder methods.",
        "icon": "fab fa-python",
        "course_id": "course-programming",
        "subject_id": "subj-python",
        "keywords": ["python", "oop", "classes", "inheritance", "polymorphism", "encapsulation", "dunder methods"],
        "order_index": 1
    },
    {
        "id": "quiz-sql-joins",
        "study_topic_id": "topic-sql-joins",
        "practice_topic_id": "prac-sql-joins",
        "domain": "Databases",
        "title": "SQL Relational Joins & Aggregations",
        "slug": "sql-joins",
        "description": "Test multi-table INNER, LEFT, RIGHT, FULL joins, NULL handling, and GROUP BY execution.",
        "icon": "fas fa-database",
        "course_id": "course-professional-skills",
        "subject_id": "subj-databases",
        "keywords": ["sql", "joins", "inner join", "left join", "rdbms", "relational", "databases", "aggregation"],
        "order_index": 2
    },
    {
        "id": "quiz-trees",
        "study_topic_id": "topic-trees",
        "practice_topic_id": None,
        "domain": "Computer Science",
        "title": "Binary Trees & Graph Traversals",
        "slug": "binary-trees",
        "description": "Evaluate recursive traversals (In-order, Pre-order, Post-order), BST balance, and time complexities.",
        "icon": "fas fa-network-wired",
        "course_id": "course-btech-cs",
        "subject_id": "subj-dsa",
        "keywords": ["dsa", "trees", "bst", "inorder", "preorder", "postorder", "traversals", "recursion"],
        "order_index": 3
    },
    {
        "id": "quiz-deadlocks",
        "study_topic_id": "topic-deadlocks",
        "practice_topic_id": None,
        "domain": "Computer Science",
        "title": "Operating Systems Deadlocks & Concurrency",
        "slug": "os-deadlocks",
        "description": "Benchmark Coffman conditions, circular wait prevention, Banker's algorithm, and mutex synchronization.",
        "icon": "fas fa-lock",
        "course_id": "course-btech-cs",
        "subject_id": "subj-os",
        "keywords": ["os", "deadlocks", "concurrency", "coffman conditions", "mutex", "semaphores", "operating systems"],
        "order_index": 4
    },
    {
        "id": "quiz-linear-regression",
        "study_topic_id": "topic-linear-regression",
        "practice_topic_id": "prac-linear-regression",
        "domain": "Machine Learning",
        "title": "Linear Regression & Model Diagnostics",
        "slug": "linear-regression",
        "description": "Test cost functions, Mean Squared Error, gradient descent learning rate, and R-squared interpretation.",
        "icon": "fas fa-chart-line",
        "course_id": "course-btech-cs",
        "subject_id": "subj-ml",
        "keywords": ["machine learning", "ml", "linear regression", "gradient descent", "mse", "r2", "data science"],
        "order_index": 5
    },
    {
        "id": "quiz-javascript-async",
        "study_topic_id": "topic-javascript-async",
        "practice_topic_id": "prac-javascript-async",
        "domain": "Programming",
        "title": "Asynchronous JavaScript & Event Loop",
        "slug": "javascript-async",
        "description": "Examine call stack execution, microtask vs macrotask queues, Promises, and async/await error propagation.",
        "icon": "fab fa-js-square",
        "course_id": "course-programming",
        "subject_id": "subj-javascript",
        "keywords": ["javascript", "js", "async", "event loop", "promises", "microtasks", "async await"],
        "order_index": 6
    },
    {
        "id": "quiz-react-components",
        "study_topic_id": "topic-react-components",
        "practice_topic_id": "prac-react-components",
        "domain": "Frontend",
        "title": "React Components, Hooks & Immutability",
        "slug": "react-components",
        "description": "Verify useState batching, useEffect dependency arrays, component reconciliation, and custom hooks.",
        "icon": "fab fa-react",
        "course_id": "course-programming",
        "subject_id": "subj-react",
        "keywords": ["react", "components", "hooks", "usestate", "useeffect", "frontend", "reconciliation"],
        "order_index": 7
    },
    {
        "id": "quiz-java-collections",
        "study_topic_id": "topic-java-collections",
        "practice_topic_id": None,
        "domain": "Programming",
        "title": "Java Collections Framework & Generics",
        "slug": "java-collections",
        "description": "Test List vs Set vs Map contracts, HashMap collision buckets, equals/hashCode contract, and iterator fail-fast.",
        "icon": "fab fa-java",
        "course_id": "course-programming",
        "subject_id": "subj-java",
        "keywords": ["java", "collections", "hashmap", "arraylist", "hashcode", "equals", "generics"],
        "order_index": 8
    },
    {
        "id": "quiz-bayes-theorem",
        "study_topic_id": "topic-bayes-theorem",
        "practice_topic_id": "prac-bayes-theorem",
        "domain": "Mathematics",
        "title": "Bayes' Theorem & Probabilistic Inference",
        "slug": "bayes-theorem",
        "description": "Calculate prior, posterior, likelihood, and marginal probabilities in real-world diagnostic scenarios.",
        "icon": "fas fa-percentage",
        "course_id": "course-mathematics",
        "subject_id": "subj-probability",
        "keywords": ["mathematics", "probability", "bayes", "conditional probability", "prior", "posterior", "statistics"],
        "order_index": 9
    },
    {
        "id": "quiz-flip-flops",
        "study_topic_id": "topic-flip-flops",
        "practice_topic_id": "prac-flip-flops",
        "domain": "Electronics",
        "title": "Sequential Logic, Latches & Flip-Flops",
        "slug": "flip-flops",
        "description": "Assess SR, D, JK, and T flip-flop excitation tables, clock edge-triggering, and race-around condition prevention.",
        "icon": "fas fa-microchip",
        "course_id": "course-electronics",
        "subject_id": "subj-digital-logic",
        "keywords": ["electronics", "digital logic", "flip-flops", "latches", "jk flip-flop", "sequential circuits"],
        "order_index": 10
    },
    {
        "id": "quiz-time-and-work",
        "study_topic_id": "topic-time-and-work",
        "practice_topic_id": "prac-time-and-work",
        "domain": "Aptitude",
        "title": "Quantitative Aptitude: Time & Work",
        "slug": "time-and-work",
        "description": "Solve multi-person work rate problems, efficiency ratios, alternate day schedules, and pipe filling rates.",
        "icon": "fas fa-stopwatch",
        "course_id": "course-aptitude",
        "subject_id": "subj-quant",
        "keywords": ["aptitude", "time and work", "quantitative", "work rate", "efficiency", "placement"],
        "order_index": 11
    },
    {
        "id": "quiz-active-voice",
        "study_topic_id": "topic-active-voice",
        "practice_topic_id": "prac-active-voice",
        "domain": "Communication",
        "title": "Technical Voice & Resume Clarity",
        "slug": "active-voice",
        "description": "Identify passive constructions, apply XYZ formula, and transform weak bullets into active engineering metrics.",
        "icon": "fas fa-pen-nib",
        "course_id": "course-english",
        "subject_id": "subj-business-comm",
        "keywords": ["english", "active voice", "technical writing", "resume bullets", "communication"],
        "order_index": 12
    },
    {
        "id": "quiz-rest-apis",
        "study_topic_id": "topic-rest-apis",
        "practice_topic_id": "prac-rest-apis",
        "domain": "System Design",
        "title": "RESTful API Architecture & HTTP Standards",
        "slug": "rest-apis",
        "description": "Evaluate HTTP method idempotency, 2xx/4xx/5xx status code semantics, statelessness, and REST constraints.",
        "icon": "fas fa-plug",
        "course_id": "course-professional-skills",
        "subject_id": "subj-system-design",
        "keywords": ["rest", "api", "http", "idempotent", "post", "put", "patch", "system design"],
        "order_index": 13
    }
]


SEED_QUIZ_QUESTIONS: List[Dict[str, Any]] = [
    # -------------------------------------------------------------------------
    # Python OOP
    # -------------------------------------------------------------------------
    {
        "id": "qz-py-01",
        "topic_id": "quiz-python-oop",
        "concept_id": "concept-py-encapsulation",
        "concept_name": "Encapsulation & Name Mangling",
        "question_type": "code_output",
        "difficulty": "Foundation",
        "question_text": "What is the output of the following Python code snippet?",
        "code_snippet": "class Account:\n    def __init__(self, balance):\n        self.__balance = balance\n\nacc = Account(500)\nprint(hasattr(acc, '__balance'))",
        "options": [],
        "correct_answer": "False",
        "explanation": "In Python, private attributes prefixed with double underscores (e.g. __balance) undergo name mangling to _ClassName__attributeName (i.e. _Account__balance). Therefore, hasattr(acc, '__balance') evaluates to False.",
        "learning_objective": "Understand Python private variable naming conventions and runtime name mangling."
    },
    {
        "id": "qz-py-02",
        "topic_id": "quiz-python-oop",
        "concept_id": "concept-py-polymorphism",
        "concept_name": "Polymorphism & Method Resolution Order",
        "question_type": "multiple_choice",
        "difficulty": "Application",
        "question_text": "Consider the following class hierarchy. Which method resolution order (MRO) applies when instantiating D?",
        "code_snippet": "class A: pass\nclass B(A): pass\nclass C(A): pass\nclass D(B, C): pass",
        "options": [
            "D -> B -> C -> A -> object",
            "D -> B -> A -> C -> object",
            "D -> A -> B -> C -> object",
            "D -> C -> B -> A -> object"
        ],
        "correct_answer": 0,
        "explanation": "Python employs the C3 Linearization algorithm to determine the Method Resolution Order. In multiple inheritance with a shared parent (diamond pattern), B and C are prioritized left-to-right before their common base A, yielding D -> B -> C -> A -> object.",
        "learning_objective": "Determine inheritance dispatch and MRO under multiple inheritance."
    },
    {
        "id": "qz-py-03",
        "topic_id": "quiz-python-oop",
        "concept_id": "concept-py-polymorphism",
        "concept_name": "Polymorphism & Abstract Base Classes",
        "question_type": "multiple_choice",
        "difficulty": "Reasoning",
        "question_text": "What happens if a subclass fails to implement an @abstractmethod defined in an abc.ABC parent class?",
        "code_snippet": "from abc import ABC, abstractmethod\n\nclass Connector(ABC):\n    @abstractmethod\n    def connect(self):\n        pass\n\nclass DBConnector(Connector):\n    pass\n\nconn = DBConnector()",
        "options": [
            "Instantiation raises TypeError: Can't instantiate abstract class with abstract method connect",
            "Instantiation succeeds, but calling conn.connect() raises NotImplementedError",
            "The program compiles with a warning and creates an empty dummy method",
            "Python dynamically injects None into connect()"
        ],
        "correct_answer": 0,
        "explanation": "Python's abc module prevents instantiation of any derived class that does not provide concrete overrides for all @abstractmethod declarations at constructor time, raising a TypeError immediately upon instantiation.",
        "learning_objective": "Enforce behavioral contracts using Python Abstract Base Classes."
    },
    {
        "id": "qz-py-04",
        "topic_id": "quiz-python-oop",
        "concept_id": "concept-py-inheritance",
        "concept_name": "Inheritance & super() Binding",
        "question_type": "code_output",
        "difficulty": "Challenge",
        "question_text": "What integer value is printed when execute() is called on instance x?",
        "code_snippet": "class Base:\n    def val(self):\n        return 10\n\nclass Left(Base):\n    def val(self):\n        return super().val() + 5\n\nclass Right(Base):\n    def val(self):\n        return super().val() * 2\n\nclass Combined(Left, Right):\n    pass\n\nprint(Combined().val())",
        "options": [],
        "correct_answer": "25",
        "explanation": "Under C3 Linearization, the MRO of Combined is Combined -> Left -> Right -> Base -> object. When Combined().val() executes: Left.val calls super().val(), which dispatches to Right.val()! Right.val() calls super().val(), dispatching to Base.val() -> returns 10. Right computes 10 * 2 = 20. Left adds 5: 20 + 5 = 25.",
        "learning_objective": "Trace cooperative multiple inheritance and dynamic super() dispatch."
    },

    # -------------------------------------------------------------------------
    # SQL Joins
    # -------------------------------------------------------------------------
    {
        "id": "qz-sql-01",
        "topic_id": "quiz-sql-joins",
        "concept_id": "concept-sql-left-join",
        "concept_name": "LEFT JOIN & NULL Matching",
        "question_type": "multiple_choice",
        "difficulty": "Foundation",
        "question_text": "Table Employees has 10 rows. Table Departments has 3 rows. 2 employees have NULL in their department_id column. How many rows will a `FROM Employees LEFT JOIN Departments ON Employees.department_id = Departments.id` return?",
        "options": [
            "Exactly 10 rows",
            "Exactly 8 rows",
            "Exactly 3 rows",
            "Between 8 and 10 rows depending on indexes"
        ],
        "correct_answer": 0,
        "explanation": "A LEFT JOIN preserves every row from the left table (Employees). For rows where department_id is NULL or does not match, NULL values are populated for Departments columns. Since each employee matches at most 1 department, exactly 10 rows are returned.",
        "learning_objective": "Understand row preservation in outer relational joins."
    },
    {
        "id": "qz-sql-02",
        "topic_id": "quiz-sql-joins",
        "concept_id": "concept-sql-filtering",
        "concept_name": "WHERE vs ON Clause Filtering in Outer Joins",
        "question_type": "multiple_choice",
        "difficulty": "Application",
        "question_text": "What is the key functional difference between placing a filter condition in the ON clause vs the WHERE clause in a LEFT JOIN?",
        "options": [
            "ON filters right-table rows before join preservation; WHERE filters after, potentially converting the LEFT JOIN into an INNER JOIN",
            "ON and WHERE produce identical result sets under all SQL dialects",
            "WHERE filters rows faster by bypassing table indexes",
            "ON only accepts equality operators (=), whereas WHERE accepts all predicates"
        ],
        "correct_answer": 0,
        "explanation": "In a LEFT JOIN, predicates in the ON clause dictate which right-table rows attach to the preserved left row. Placing a right-table predicate like `WHERE d.status = 'active'` in the WHERE clause discards the generated NULL rows, inadvertently turning the query into an INNER JOIN.",
        "learning_objective": "Differentiate outer join evaluation phases."
    },
    {
        "id": "qz-sql-03",
        "topic_id": "quiz-sql-joins",
        "concept_id": "concept-sql-anti-join",
        "concept_name": "Anti-Join Pattern (IS NULL)",
        "question_type": "query_writing",
        "difficulty": "Reasoning",
        "question_text": "Write the SQL query to select all customer_name values from Customers who have NEVER placed any order in the Orders table (foreign key: Orders.customer_id = Customers.id).",
        "options": [],
        "correct_answer": "SELECT c.customer_name FROM Customers c LEFT JOIN Orders o ON c.id = o.customer_id WHERE o.id IS NULL",
        "explanation": "The Anti-Join pattern performs a LEFT JOIN from the primary entity to the related table and uses `WHERE right_table.id IS NULL` to isolate rows with zero matches.",
        "learning_objective": "Construct optimal relational anti-joins."
    },

    # -------------------------------------------------------------------------
    # Binary Trees & Traversals
    # -------------------------------------------------------------------------
    {
        "id": "qz-tree-01",
        "topic_id": "quiz-trees",
        "concept_id": "concept-tree-traversals",
        "concept_name": "Depth-First Search Traversal Properties",
        "question_type": "multiple_choice",
        "difficulty": "Foundation",
        "question_text": "Which tree traversal order always produces values in ascending sorted order when applied to a valid Binary Search Tree (BST)?",
        "options": [
            "In-order Traversal (Left, Node, Right)",
            "Pre-order Traversal (Node, Left, Right)",
            "Post-order Traversal (Left, Right, Node)",
            "Level-order Traversal (Breadth-First)"
        ],
        "correct_answer": 0,
        "explanation": "Because a Binary Search Tree maintains the invariant that all values in the left subtree are smaller than the node, and all values in the right subtree are greater, in-order traversal (Left -> Node -> Right) visits values in strictly non-decreasing order.",
        "learning_objective": "Identify the relationship between BST invariants and DFS traversal orders."
    },
    {
        "id": "qz-tree-02",
        "topic_id": "quiz-trees",
        "concept_id": "concept-tree-complexity",
        "concept_name": "Tree Degeneracy & Complexity",
        "question_type": "true_false",
        "difficulty": "Application",
        "question_text": "Inserting pre-sorted data into an un-balanced Binary Search Tree results in a tree height of O(N) and search time of O(N).",
        "options": ["True", "False"],
        "correct_answer": "True",
        "explanation": "When elements are inserted in ascending order (e.g. 1, 2, 3, 4, 5), each new element becomes the right child of the previous node. The tree degenerates into a linear linked list with height N and O(N) worst-case search complexity.",
        "learning_objective": "Recognize the worst-case degradation of unbalanced BSTs."
    },
    {
        "id": "qz-tree-03",
        "topic_id": "quiz-trees",
        "concept_id": "concept-tree-reconstruction",
        "concept_name": "Tree Reconstruction from Inorder & Preorder",
        "question_type": "multiple_choice",
        "difficulty": "Reasoning",
        "question_text": "Given In-order traversal [4, 2, 5, 1, 3] and Pre-order traversal [1, 2, 4, 5, 3], which node is the left child of node 2?",
        "options": [
            "Node 4",
            "Node 5",
            "Node 1",
            "Node 3"
        ],
        "correct_answer": 0,
        "explanation": "From Pre-order [1, ...], node 1 is the Root. In In-order [4, 2, 5, 1, 3], nodes [4, 2, 5] lie in the left subtree of 1. In Pre-order, node 2 appears first among these, so 2 is root of the left subtree. In In-order, 4 is to the left of 2 and 5 is to the right of 2. Thus 4 is the left child of 2.",
        "learning_objective": "Reconstruct binary tree topology from dual traversal sequences."
    },

    # -------------------------------------------------------------------------
    # Operating Systems Deadlocks
    # -------------------------------------------------------------------------
    {
        "id": "qz-dl-01",
        "topic_id": "quiz-deadlocks",
        "concept_id": "concept-dl-coffman",
        "concept_name": "Coffman Conditions for Deadlock",
        "question_type": "multi_select",
        "difficulty": "Foundation",
        "question_text": "Which of the following conditions MUST hold simultaneously for a deadlock to occur in an operating system (Coffman conditions)?",
        "options": [
            "Mutual Exclusion",
            "Hold and Wait",
            "No Preemption",
            "Circular Wait"
        ],
        "correct_answer": [0, 1, 2, 3],
        "explanation": "All four Coffman conditions (Mutual Exclusion, Hold and Wait, No Preemption, and Circular Wait) must hold simultaneously for a system deadlock to occur. Breaking any single condition prevents deadlock.",
        "learning_objective": "Enumerate the four foundational Coffman deadlock conditions."
    },
    {
        "id": "qz-dl-02",
        "topic_id": "quiz-deadlocks",
        "concept_id": "concept-dl-prevention",
        "concept_name": "Circular Wait Prevention (Resource Ordering)",
        "question_type": "multiple_choice",
        "difficulty": "Application",
        "question_text": "How does the technique of global resource ordering (Havender's algorithm) prevent deadlock?",
        "options": [
            "It breaks the Circular Wait condition by requiring processes to acquire resources in strict ascending numerical order",
            "It breaks Mutual Exclusion by making all hardware resources sharable",
            "It forces processes to release all held resources every 10 milliseconds",
            "It invokes the Banker's algorithm on every memory access"
        ],
        "correct_answer": 0,
        "explanation": "Assigning an integer index to each resource and mandating that any process requesting resource Ri can only request Rj if j > i mathematically prevents a closed dependency cycle, thereby eliminating the Circular Wait condition.",
        "learning_objective": "Understand resource ordering mechanisms to prevent circular wait."
    },

    # -------------------------------------------------------------------------
    # Machine Learning: Linear Regression
    # -------------------------------------------------------------------------
    {
        "id": "qz-ml-01",
        "topic_id": "quiz-linear-regression",
        "concept_id": "concept-ml-cost-function",
        "concept_name": "Mean Squared Error & Convexity",
        "question_type": "multiple_choice",
        "difficulty": "Foundation",
        "question_text": "Why is the Mean Squared Error (MSE) cost function guaranteed to have a single global minimum in standard Linear Regression?",
        "options": [
            "Because MSE is a strictly convex parabolic function with respect to weights",
            "Because the learning rate automatically forces weights to zero",
            "Because linear regression eliminates all outlier points before training",
            "Because scikit-learn uses neural backpropagation"
        ],
        "correct_answer": 0,
        "explanation": "The MSE loss surface is a quadratic function of parameters (weights and bias). Quadratic functions have a positive semi-definite Hessian matrix, proving strict convexity and guaranteeing zero sub-optimal local minima.",
        "learning_objective": "Understand loss function convexity and optimization guarantees in linear regression."
    },
    {
        "id": "qz-ml-02",
        "topic_id": "quiz-linear-regression",
        "concept_id": "concept-ml-evaluation",
        "concept_name": "R-squared Interpretation",
        "question_type": "multiple_choice",
        "difficulty": "Application",
        "question_text": "An engineering model reports an R² score of 0.85 on the test dataset. What is the precise statistical meaning of this metric?",
        "options": [
            "85% of the variance in the target variable is explained by the model features",
            "85% of the model predictions were within 1 standard deviation of error",
            "The model will be correct on 85 out of 100 future requests",
            "The Pearson correlation between actual and predicted is 0.85"
        ],
        "correct_answer": 0,
        "explanation": "The coefficient of determination R² = 1 - (SS_res / SS_tot). It quantifies the proportion of total variance in the dependent variable that is explained by the linear combination of independent predictors.",
        "learning_objective": "Interpret goodness-of-fit metrics in supervised regression."
    },

    # -------------------------------------------------------------------------
    # Asynchronous JavaScript & Event Loop
    # -------------------------------------------------------------------------
    {
        "id": "qz-js-01",
        "topic_id": "quiz-javascript-async",
        "concept_id": "concept-js-microtasks",
        "concept_name": "Microtasks vs Macrotasks Order",
        "question_type": "code_output",
        "difficulty": "Application",
        "question_text": "What is the exact logged sequence of numbers output by the following JavaScript snippet?",
        "code_snippet": "console.log(1);\nsetTimeout(() => console.log(2), 0);\nPromise.resolve().then(() => console.log(3));\nconsole.log(4);",
        "options": [],
        "correct_answer": "1\n4\n3\n2",
        "explanation": "Synchronous code runs first (1, 4). Next, the microtask queue (Promise.then) is completely drained before yielding to the macrotask/task queue (setTimeout), logging 3, and finally 2.",
        "learning_objective": "Trace the browser and Node.js event loop scheduling priorities."
    },

    # -------------------------------------------------------------------------
    # React Components & Hooks
    # -------------------------------------------------------------------------
    {
        "id": "qz-react-01",
        "topic_id": "quiz-react-components",
        "concept_id": "concept-react-immutability",
        "concept_name": "State Immutability & Re-rendering",
        "question_type": "multiple_choice",
        "difficulty": "Application",
        "question_text": "Why will the following component fail to re-render when addItem() is clicked?",
        "code_snippet": "const [items, setItems] = useState([1, 2]);\nconst addItem = () => {\n  items.push(3);\n  setItems(items);\n};",
        "options": [
            "React performs shallow Object.is() equality check on state; mutating the array in-place does not change its reference",
            "push() is an asynchronous operation not recognized by React",
            "useState only accepts primitive numbers, not arrays",
            "setItems must be called inside a useEffect hook"
        ],
        "correct_answer": 0,
        "explanation": "React compares old and new state references using Object.is. Mutating the existing array in-place preserves the memory reference, causing React to conclude the state is unchanged and bail out of the render cycle. The solution is creating a new array: `setItems([...items, 3])`.",
        "learning_objective": "Understand React state reconciliation and reference immutability."
    },

    # -------------------------------------------------------------------------
    # Java Collections
    # -------------------------------------------------------------------------
    {
        "id": "qz-java-01",
        "topic_id": "quiz-java-collections",
        "concept_id": "concept-java-hashcode",
        "concept_name": "equals() and hashCode() Contract",
        "question_type": "multiple_choice",
        "difficulty": "Reasoning",
        "question_text": "What happens if a custom Java class overrides equals() but fails to override hashCode(), and is subsequently used as a key in a HashMap?",
        "options": [
            "Two logically equal objects may produce different hash codes, placing them in different buckets and making retrieval impossible",
            "The JVM throws an IllegalStateException during class loading",
            "The HashMap degrades to a LinkedList but correctly finds elements in O(N)",
            "Java automatically generates a cryptographic hash using reflection"
        ],
        "correct_answer": 0,
        "explanation": "The Java contract states: If two objects are equal according to equals(), their hashCode() must return identical integers. If not overridden, the default Object.hashCode() allocates arbitrary hash codes based on memory address, causing HashMap.get() to look in the wrong bucket.",
        "learning_objective": "Maintain the equals and hashCode contract for hash-based data structures."
    },

    # -------------------------------------------------------------------------
    # Bayes' Theorem
    # -------------------------------------------------------------------------
    {
        "id": "qz-bayes-01",
        "topic_id": "quiz-bayes-theorem",
        "concept_id": "concept-bayes-formula",
        "concept_name": "Bayes' Theorem Formula & Prior",
        "question_type": "multiple_choice",
        "difficulty": "Foundation",
        "question_text": "In Bayes' formula P(A|B) = [P(B|A) * P(A)] / P(B), what is P(A) called?",
        "options": [
            "The Prior probability",
            "The Posterior probability",
            "The Likelihood",
            "The Marginal Evidence"
        ],
        "correct_answer": 0,
        "explanation": "P(A) represents the Prior probability: our belief in event A occurring before observing evidence B. P(A|B) is the Posterior, P(B|A) is the Likelihood, and P(B) is the Marginal probability.",
        "learning_objective": "Identify the distinct probabilistic components of Bayes' theorem."
    },

    # -------------------------------------------------------------------------
    # Electronics Flip-Flops
    # -------------------------------------------------------------------------
    {
        "id": "qz-ff-01",
        "topic_id": "quiz-flip-flops",
        "concept_id": "concept-ff-jk-toggle",
        "concept_name": "JK Flip-Flop Toggle State",
        "question_type": "multiple_choice",
        "difficulty": "Application",
        "question_text": "What is the output state Q(next) of a JK flip-flop when inputs J=1 and K=1 upon the arrival of an active clock pulse?",
        "options": [
            "Toggle (Q_next = NOT Q_current)",
            "Reset (Q_next = 0)",
            "Set (Q_next = 1)",
            "Invalid / Forbidden state"
        ],
        "correct_answer": 0,
        "explanation": "Unlike the basic SR latch where S=1, R=1 produces an invalid state, the JK flip-flop resolves this condition: when J=1 and K=1, the output toggles to the complement of its current state (Q_next = Q').",
        "learning_objective": "Understand JK flip-flop truth tables and toggle operations."
    },

    # -------------------------------------------------------------------------
    # Quantitative Aptitude: Time & Work
    # -------------------------------------------------------------------------
    {
        "id": "qz-tw-01",
        "topic_id": "quiz-time-and-work",
        "concept_id": "concept-tw-combined-rate",
        "concept_name": "Combined Work Rate",
        "question_type": "numerical",
        "difficulty": "Foundation",
        "question_text": "Worker A can complete a software sprint in 10 days. Worker B can complete the same sprint in 15 days. Working together at constant speed, how many days will it take them to finish the sprint?",
        "options": [],
        "correct_answer": "6",
        "explanation": "A's daily work rate = 1/10. B's daily work rate = 1/15. Combined daily rate = (1/10) + (1/15) = (3 + 2)/30 = 5/30 = 1/6 of the sprint per day. Total time needed = 1 / (1/6) = 6 days.",
        "learning_objective": "Calculate combined inverse work rates."
    },

    # -------------------------------------------------------------------------
    # English: Active Voice
    # -------------------------------------------------------------------------
    {
        "id": "qz-eng-01",
        "topic_id": "quiz-active-voice",
        "concept_id": "concept-eng-xyz",
        "concept_name": "Active Voice & XYZ Formula",
        "question_type": "multiple_choice",
        "difficulty": "Application",
        "question_text": "Which resume statement best follows Google's XYZ formula ('Accomplished [X] as measured by [Y], by doing [Z]') using decisive active voice?",
        "options": [
            "Decreased API latency by 35% across 2M daily requests by implementing a Redis distributed caching layer.",
            "Was responsible for assisting with latency reduction and caching on the backend servers.",
            "A 35% latency reduction was observed by our team after Redis was deployed.",
            "Worked on Redis to make things faster for about 2 million people."
        ],
        "correct_answer": 0,
        "explanation": "Option 1 leads with an active past-tense verb ('Decreased'), provides concrete quantified metrics (35%, 2M requests), and specifies the engineering implementation ('implementing a Redis distributed caching layer').",
        "learning_objective": "Transform passive resume descriptions into quantified engineering achievements."
    },

    # -------------------------------------------------------------------------
    # RESTful APIs
    # -------------------------------------------------------------------------
    {
        "id": "qz-rest-01",
        "topic_id": "quiz-rest-apis",
        "concept_id": "concept-rest-idempotency",
        "concept_name": "HTTP Method Idempotency",
        "question_type": "multi_select",
        "difficulty": "Foundation",
        "question_text": "Which of the following HTTP methods are classified as IDEMPOTENT according to the RFC 9110 specification?",
        "options": [
            "GET",
            "PUT",
            "DELETE",
            "POST"
        ],
        "correct_answer": [0, 1, 2],
        "explanation": "An HTTP method is idempotent if the intended effect on the server of multiple identical requests is the same as for a single request. GET, PUT, and DELETE are idempotent. POST is NOT idempotent because repeating it creates duplicate resources or triggers additional side effects.",
        "learning_objective": "Differentiate idempotent vs non-idempotent HTTP verbs."
    },
    {
        "id": "qz-rest-02",
        "topic_id": "quiz-rest-apis",
        "concept_id": "concept-rest-status-codes",
        "concept_name": "REST HTTP Status Code Semantics",
        "question_type": "multiple_choice",
        "difficulty": "Application",
        "question_text": "A client attempts to create an account with an email that already exists in the database. Which HTTP status code should the REST API return?",
        "options": [
            "409 Conflict",
            "404 Not Found",
            "500 Internal Server Error",
            "204 No Content"
        ],
        "correct_answer": 0,
        "explanation": "HTTP 409 Conflict indicates that the request could not be completed due to a conflict with the current state of the target resource (e.g., unique email constraint violation).",
        "learning_objective": "Apply correct HTTP status codes in REST service architecture."
    }
]

# Merge Milestone 4.5 Expanded Quiz Content
try:
    from services.quiz_center.expanded_quizzes import EXPANDED_QUIZ_TOPICS, EXPANDED_QUIZ_QUESTIONS
    for _qt in EXPANDED_QUIZ_TOPICS:
        if not any(t["id"] == _qt["id"] for t in SEED_QUIZ_TOPICS):
            SEED_QUIZ_TOPICS.append(_qt)
    for _qq in EXPANDED_QUIZ_QUESTIONS:
        if not any(q["id"] == _qq["id"] for q in SEED_QUIZ_QUESTIONS):
            SEED_QUIZ_QUESTIONS.append(_qq)
except Exception:
    pass


def seed_quiz_catalog_if_empty():
    """
    Non-destructively seed quiz topics and question bank items using INSERT OR IGNORE.
    Preserves all existing user records, attempts, and historical session progress.
    """
    conn = get_db_connection()
    try:
        cursor = conn.cursor()
        now_iso = datetime.now(timezone.utc).isoformat()

        # 1. Seed Quiz Topics
        for top in SEED_QUIZ_TOPICS:
            cursor.execute('''
                INSERT OR IGNORE INTO quiz_topics (
                    id, study_topic_id, practice_topic_id, domain, title, slug,
                    description, icon, course_id, subject_id, keywords_json,
                    order_index, created_at
                ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
            ''', (
                top['id'],
                top.get('study_topic_id'),
                top.get('practice_topic_id'),
                top['domain'],
                top['title'],
                top['slug'],
                top['description'],
                top['icon'],
                top.get('course_id'),
                top.get('subject_id'),
                json.dumps(top.get('keywords', [])),
                top.get('order_index', 0),
                now_iso
            ))

        # 2. Seed Quiz Questions
        for q in SEED_QUIZ_QUESTIONS:
            cursor.execute('''
                INSERT OR IGNORE INTO quiz_questions (
                    id, topic_id, concept_id, concept_name, question_type, difficulty,
                    question_text, code_snippet, options_json, correct_answer_json,
                    explanation, learning_objective, metadata_json, created_at
                ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
            ''', (
                q['id'],
                q['topic_id'],
                q['concept_id'],
                q['concept_name'],
                q.get('question_type', 'multiple_choice'),
                q['difficulty'],
                q['question_text'],
                q.get('code_snippet'),
                json.dumps(q.get('options', [])),
                json.dumps(q['correct_answer']),
                q['explanation'],
                q.get('learning_objective', ''),
                json.dumps(q.get('metadata', {})),
                now_iso
            ))

        conn.commit()
    finally:
        conn.close()
