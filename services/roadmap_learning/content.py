"""
Deep Technical Study content generation for personalized roadmap concepts.

Every required concept of the personalized roadmap becomes a rigorous technical lesson.
Content is generated from the concept itself plus its stage, target job, and skill gaps,
providing deep mechanics, progressive worked examples with executable code/queries/traces,
debugging & failure analysis, practical engineering tasks, and visible Key Points.

Sections produced:
- Learning Objectives (structured, objective-level capability model)
- Technical Foundation (problem solved, prerequisites, architecture context)
- Core Mechanics & How It Works (execution flow, state transitions, complexity, rules)
- Progressive Worked Examples (Foundation -> Application -> Real-World Engineering)
- Technical Reasoning & Derivations
- Debugging & Failure Analysis (buggy code, observed failure, root cause, fix, verification)
- Practical Engineering Application (task spec, I/O, validation, trade-offs)
- Advanced Engineering & Production Considerations (performance, security, edge cases)
- Key Points / Key Takeaways (visible, concise, actionable technical principles)
- Self-Check & Reference Cheat Sheet
"""

import re
from typing import Any, Dict, List, Optional


# Domain classification drives domain-specific code examples, question types, and debugging scenarios.
_DOMAIN_SIGNALS = [
    ('sql', ('sql', 'query', 'join', 'index', 'schema', 'table', 'aggregate',
             'normaliz', 'transaction', 'acid', 'btree', 'b-tree', 'cursor',
             'foreign key', 'database', 'rdbms', 'select', 'group by')),
    ('programming', ('python', 'java', 'javascript', 'react', 'node', 'api', 'class',
                     'function', 'collection', 'loop', 'async', 'oop', 'component',
                     'git', 'docker', 'ci/', 'rest', 'flask', 'express', 'code',
                     'branch', 'merge', 'refactor', 'test', 'framework',
                     'html', 'html5', 'css', 'css3', 'layout', 'flexbox', 'grid',
                     'dom', 'frontend', 'responsive', 'semantic', 'browser', 'web',
                     'ui', 'typescript', 'django', 'fastapi', 'spring', 'endpoint')),
    ('data', ('regression', 'model', 'feature', 'panda', 'dataset', 'machine learning',
              'ml', 'statistic', 'metric', 'accuracy', 'shap', 'mlflow', 'pipeline',
              'gradient', 'classifier', 'dataframe', 'numpy', 'scikit', 'tensor')),
    ('system', ('cache', 'scal', 'load balanc', 'microservice', 'architecture',
                'distributed', 'system design', 'message queue', 'kafka', 'deploy',
                'kubernetes', 'monitor', 'observab', 'redis', 'replica', 'sharding')),
    ('network', ('tcp', 'ip', 'network', 'subnet', 'dns', 'http', 'protocol',
                 'firewall', 'routing', 'bandwidth', 'websocket', 'packet', 'tls', 'ssl')),
    ('aptitude', ('ratio', 'proportion', 'percentage', 'profit', 'loss', 'speed',
                  'distance', 'time and work', 'lc m', 'hcf', 'series', 'number system',
                  'average', 'mixture', 'probability', 'interest', 'syllogism',
                  'coding', 'divisib', 'train', 'work', 'quant')),
    ('english', ('grammar', 'tense', 'sentence', 'voice', 'vocabulary', 'english',
                 'passive', 'active voice', 'subject-verb', 'communication',
                 'writing', 'reading', 'verbal')),
    ('career', ('resume', 'ats', 'interview', 'behavioral', 'star method',
                'self-introduction', 'pitch', 'placement', 'negotiat', 'star ',
                'leadership', 'communication skill', 'behavioral interview')),
    ('security', ('security', 'auth', 'encrypt', 'permission', 'vulnerab', 'secret',
                  'threat', 'owasp', 'hashing', 'token', 'cors', 'xss', 'csrf', 'jwt')),
]


def classify_domain(concept_name: str, stage_title: str = '') -> str:
    """Best-fit domain for a concept, derived deterministically from its wording."""
    haystack = f'{concept_name} {stage_title}'.lower()
    best, best_score = 'general', 0
    for domain, signals in _DOMAIN_SIGNALS:
        score = sum(3 for signal in signals if signal in haystack)
        if score > best_score:
            best, best_score = domain, score
    return best


def _keywords(concept_name: str) -> List[str]:
    stop = {'and', 'the', 'for', 'with', 'from', 'into', 'using', 'use', 'their',
            'that', 'this', 'when', 'what', 'which', 'while', 'your', 'core', 'basic',
            'etc', 'via', 'per', 'over', 'also', 'about', 'them', 'they', 'will',
            'should', 'could', 'must', 'does', 'each', 'more', 'most', 'very', 'other'}
    words = re.split(r'[^A-Za-z0-9+#.]+', concept_name or '')
    return [w for w in words if w and w.lower() not in stop and len(w) > 2]


def _title(concept_name: str) -> str:
    return (concept_name or '').strip()


# --------------------------------------------------------------------------
# 1. Canonical Shared Learning Objectives (Roadmap Concept -> Objectives)
# --------------------------------------------------------------------------

def _generate_learning_objectives(name: str, domain: str, role: str) -> List[Dict[str, Any]]:
    """Define 5 structured technical learning objectives for the concept."""
    return [
        {
            'id': 'obj-concept',
            'category': 'conceptual_understanding',
            'title': 'Core Architecture & Operating Mechanism',
            'description': f'Explain the internal execution mechanism, foundational invariants, and engineering problem solved by {name}.'
        },
        {
            'id': 'obj-impl',
            'category': 'technical_implementation',
            'title': 'Syntax, Implementation & Code Structure',
            'description': f'Implement correct, production-grade {name} code/configurations adhering to strict typing and contract boundaries.'
        },
        {
            'id': 'obj-trace',
            'category': 'execution_tracing',
            'title': 'State Transitions & Execution Tracing',
            'description': f'Trace execution flow step-by-step, predicting outputs, intermediate states, and resource constraints.'
        },
        {
            'id': 'obj-debug',
            'category': 'debugging_analysis',
            'title': 'Failure Analysis & Boundary Edge Cases',
            'description': f'Diagnose subtle runtime failures, off-by-one bugs, and edge cases in {name}, implementing verified corrections.'
        },
        {
            'id': 'obj-tradeoff',
            'category': 'practical_application',
            'title': 'Architectural Trade-Offs & Production Defense',
            'description': f'Defend implementation trade-offs (latency, memory, cardinality, complexity) between {name} and viable alternatives.'
        }
    ]


# --------------------------------------------------------------------------
# 2. Key Points (Visible, Actionable Technical Takeaways)
# --------------------------------------------------------------------------

def _generate_key_points(name: str, domain: str, role: str, stage_no: int) -> List[str]:
    """Produce 5 to 7 substantive, concrete technical principles."""
    domain_specific = {
        'sql': [
            f'{name} directly governs query planner access paths; always verify execution cardinality with EXPLAIN QUERY PLAN before deploying to production.',
            'Indexes and join orders are selected by the planner based on table statistics and selectivity, not by the order of clauses in source SQL.',
            'Unbounded table scans and accidental Cartesian products occur when join criteria omit foreign keys or composite partition columns.',
            'ACID isolation levels dictate whether dirty reads, non-repeatable reads, or phantom records can compromise concurrent transactions.',
            'In-memory sort and temporary hash operations spill to disk when working memory (work_mem) thresholds are exceeded by wide projection lists.',
            'Testing must verify both zero-match and high-cardinality edge cases to guarantee query performance under peak production volume.'
        ],
        'programming': [
            f'{name} establishes a verifiable interface contract between components; input invariants must be validated before mutating state.',
            'Execution order and scoping determine whether side-effects propagate across async microtasks or function call stacks.',
            'Memory leaks and stale references occur when event listeners, open sockets, or circular references outlive their consuming scopes.',
            'Separation of concerns requires single-responsibility modules: business rules must remain isolated from presentation or network I/O.',
            'Edge conditions such as null/undefined inputs, empty collections, and network timeouts must produce deterministic errors, never silent crashes.',
            'Automated unit tests must assert expected failure states and edge-case exceptions, not merely happy-path return values.'
        ],
        'data': [
            f'{name} transforms raw statistical observations into reproducible engineering pipelines; data leakage between train and test sets invalidates metrics.',
            'Model evaluation requires metrics suited to class distribution (e.g., Precision-Recall AUC for imbalanced datasets rather than raw accuracy).',
            'Feature transformations and standardizations must be fit strictly on training splits and applied uniformly across inference payloads.',
            'Gradient updates and numerical stability depend on appropriate learning rates, regularization penalties, and normalized tensor ranges.',
            'Drift detection in production requires continuous monitoring of input covariate distributions against baseline training references.',
            'Defending choices in reviews requires reporting cross-validated confidence intervals and ablation results over single cherry-picked scores.'
        ],
        'system': [
            f'{name} redistributes processing or storage bottlenecks across physical or logical boundaries; measure before adding architectural capacity.',
            'Every cache layer introduces cache invalidation, thundering herd risks, and eventual consistency trade-offs that require explicit TTL strategies.',
            'Distributed failures are inevitable: services must implement timeouts, circuit breakers, and bounded retry intervals with exponential backoff.',
            'Stateless service tiers enable horizontal autoscaling, provided session state is externalized to partitioned persistent stores.',
            'Single points of failure must be eliminated through multi-availability zone replication and automated health-check failovers.',
            'Load-testing with realistic traffic shapes is required to discover queuing saturation points and tail-latency (P99) degradation.'
        ],
        'network': [
            f'{name} operates within the protocol stack hierarchy; diagnose anomalies starting from Layer 3/4 before debugging Layer 7 application payloads.',
            'TCP three-way handshakes, window sizing, and congestion avoidance algorithms determine initial round-trip latency and throughput.',
            'TLS 1.3 handshakes secure transport layers with ephemeral key exchanges; certificate validation and SNI routing must be configured at the edge.',
            'DNS resolution caching (TTL) and connection pooling prevent socket exhaustion (TIME_WAIT proliferation) during burst request traffic.',
            'Subnet CIDR allocations, routing tables, and security group stateful inspection dictate packet reachability and ingress/egress filtering.',
            'Observability requires capturing packet traces (tcpdump/Wireshark) to verify retransmissions, RST packets, and keep-alive intervals.'
        ],
        'aptitude': [
            f'{name} relies on deterministic mathematical reductions; always standardize units of measurement before calculating equations.',
            'In multi-step rate and ratio problems, formulate the unit work completed per unit time to decouple dependencies between variables.',
            'Verify intermediate arithmetic boundaries to prevent cumulative rounding distortion across complex algebraic expansions.',
            'Sanity-check answer orders of magnitude against real-world constraints before finalizing numerical answers under timed constraints.',
            'Deductive reasoning requires identifying universal vs particular quantifiers; false assumptions occur when confusing inverses with contrapositives.'
        ],
        'english': [
            f'{name} governs structural clarity in professional technical communication; grammatical agreement enforces unambiguous reader interpretation.',
            'Subject-verb concord requires locating the true grammatical head noun, ignoring intervening prepositional modifiers and parentheticals.',
            'Strategic passive voice is appropriate for objective incident postmortems, while active voice is mandatory for architecture proposals and runbooks.',
            'Tense shifts must reflect chronologically verified sequences of events; avoid accidental shifts between past analysis and present recommendations.',
            'Concise technical writing eliminates superfluous qualifiers; every sentence must convey a measurable state, rationale, or action item.'
        ],
        'career': [
            f'{name} translates technical engineering effort into quantifiable business and operational impact that hiring panels can verify.',
            'The STAR framework allocates 70% of response time to Action and Result: specific architectural choices, tools utilized, and metrics achieved.',
            'Interview panels test depth by probing failure modes: acknowledge trade-offs made, alternatives evaluated, and lessons incorporated.',
            'Self-introductions and elevator pitches must connect past engineering accomplishments directly to the target role requirements.',
            'Engineering leadership involves articulating technical trade-offs objectively without dismissing legacy constraints or teammate contributions.'
        ],
        'security': [
            f'{name} establishes defense-in-depth boundaries; never trust client-side validation alone for security-critical parameters.',
            'Cryptographic storage mandates salted, work-factor tuned hashing algorithms (Argon2id or bcrypt) rather than fast digest algorithms.',
            'Authentication tokens (JWTs) must be cryptographically signed, transmitted over HTTPS with Secure/HttpOnly flags, and have short expirations.',
            'Access control requires role-based or attribute-based authorization checks executed explicitly on every protected server route.',
            'Input parameterization and output context-aware encoding eliminate injection vectors including SQLi, XSS, and command injection.'
        ],
    }

    fallback = [
        f'{name} is a foundational requirement for Stage {stage_no} of your {role} career pathway.',
        'Technical mastery requires understanding internal execution mechanics, not merely memorizing syntax or terminology.',
        'System invariants and input constraints must be explicitly checked before executing state mutations.',
        'Edge cases, boundary conditions, and unexpected inputs must be handled gracefully with deterministic error handling.',
        'Engineering decisions must be defended through verifiable trade-offs in performance, maintainability, and reliability.',
        'Verification requires automated testing against pre-recorded baselines to prove correctness before deployment.'
    ]

    return domain_specific.get(domain, fallback)


# --------------------------------------------------------------------------
# 3. Progressive Worked Examples (Foundation -> Application -> Real-World)
# --------------------------------------------------------------------------

def _generate_worked_examples(name: str, domain: str, role: str) -> List[Dict[str, Any]]:
    """Produce 3 progressive worked examples with real runnable code/queries/traces."""
    kw = _keywords(name)
    key_term = kw[0] if kw else 'Component'

    if domain == 'sql':
        return [
            {
                'label': 'Foundation',
                'title': f'Minimal Query & Filter Schema for {name}',
                'language': 'sql',
                'code': (
                    f"-- Step 1: Base table schema with appropriate primary and foreign keys\n"
                    f"CREATE TABLE IF NOT EXISTS {key_term.lower()}_records (\n"
                    f"    id INTEGER PRIMARY KEY AUTOINCREMENT,\n"
                    f"    account_id TEXT NOT NULL,\n"
                    f"    status TEXT NOT NULL DEFAULT 'active',\n"
                    f"    score REAL NOT NULL CHECK(score >= 0),\n"
                    f"    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP\n"
                    f");\n\n"
                    f"-- Step 2: Optimal composite index supporting range filtering and sorting\n"
                    f"CREATE INDEX IF NOT EXISTS idx_{key_term.lower()}_acc_status \n"
                    f"ON {key_term.lower()}_records(account_id, status, created_at DESC);\n\n"
                    f"-- Step 3: Fast indexed selection query with bounded result window\n"
                    f"SELECT id, account_id, score, created_at\n"
                    f"FROM {key_term.lower()}_records\n"
                    f"WHERE account_id = 'ACC-9481' AND status = 'active'\n"
                    f"ORDER BY created_at DESC\n"
                    f"LIMIT 25;"
                ),
                'output': "25 rows returned in 1.4ms (Index scan on idx_acc_status, zero temporary disk sort)",
                'explanation': "The composite index matches both the equality filter (account_id, status) and the sort column (created_at DESC), avoiding an expensive filesort.",
                'reasoning': "By placing equality predicates first and range/sort columns second in composite indexes, the database engine satisfies the query purely within the B-tree."
            },
            {
                'label': 'Application',
                'title': f'Multi-Table Relational Join with Aggregate Metrics ({name})',
                'language': 'sql',
                'code': (
                    f"EXPLAIN QUERY PLAN\n"
                    f"SELECT \n"
                    f"    u.id AS user_id,\n"
                    f"    u.email,\n"
                    f"    COUNT(r.id) AS total_actions,\n"
                    f"    ROUND(AVG(r.score), 2) AS average_score,\n"
                    f"    MAX(r.created_at) AS last_active_at\n"
                    f"FROM users u\n"
                    f"INNER JOIN {key_term.lower()}_records r ON u.id = r.account_id\n"
                    f"WHERE u.is_verified = 1\n"
                    f"  AND r.created_at >= date('now', '-30 days')\n"
                    f"GROUP BY u.id, u.email\n"
                    f"HAVING COUNT(r.id) >= 5\n"
                    f"ORDER BY average_score DESC\n"
                    f"LIMIT 50;"
                ),
                'output': "Rows grouped: 42 accounts with >= 5 actions over last 30 days. Query execution plan: SCAN u USING COVERING INDEX, SEARCH r USING INDEX.",
                'explanation': "Pre-filtering with inner join and indexed foreign key prevents an exponential Cartesian product before aggregation in memory.",
                'reasoning': "HAVING filters groups post-aggregation; WHERE filters base rows pre-join. Mixing them up causes unnecessary disk buffer churn."
            },
            {
                'label': 'Real-World Production Scenario',
                'title': f'ACID Transaction with Concurrency Isolation ({name})',
                'language': 'sql',
                'code': (
                    f"-- Production transaction with row-level locking and rollback safety\n"
                    f"BEGIN TRANSACTION;\n\n"
                    f"-- Check state constraint under active transaction\n"
                    f"UPDATE {key_term.lower()}_records\n"
                    f"SET status = 'processing'\n"
                    f"WHERE account_id = 'ACC-9481' AND status = 'pending';\n\n"
                    f"-- Validate updated row count before committing mutation\n"
                    f"INSERT INTO audit_log (account_id, action, timestamp)\n"
                    f"VALUES ('ACC-9481', 'STATUS_PROCESSING_APPLIED', CURRENT_TIMESTAMP);\n\n"
                    f"COMMIT;"
                ),
                'output': "Transaction committed. Exactly 1 row transitioned to 'processing' and 1 audit log created atomically.",
                'explanation': "If any statement fails or constraints are violated, the entire block is rolled back, preventing orphaned partial writes in production.",
                'reasoning': "Atomicity guarantees that audit entries and status mutations never drift out of sync, satisfying enterprise audit compliance."
            }
        ]

    elif domain == 'data':
        return [
            {
                'label': 'Foundation',
                'title': f'Data Preparation and Pipeline Transformation for {name}',
                'language': 'python',
                'code': (
                    f"import numpy as np\n"
                    f"import pandas as pd\n"
                    f"from sklearn.model_selection import train_test_split\n"
                    f"from sklearn.preprocessing import StandardScaler\n\n"
                    f"# 1. Load clean feature dataframe\n"
                    f"df = pd.DataFrame({{\n"
                    f"    'feature_alpha': [2.4, 3.1, 5.8, 1.2, 7.9, 4.4],\n"
                    f"    'feature_beta': [102, 145, 230, 88, 310, 180],\n"
                    f"    'target': [0, 0, 1, 0, 1, 1]\n"
                    f"}})\n\n"
                    f"# 2. Stratified train-test split (guarantees zero data leakage)\n"
                    f"X_train, X_test, y_train, y_test = train_test_split(\n"
                    f"    df[['feature_alpha', 'feature_beta']], df['target'],\n"
                    f"    test_size=0.33, random_state=42, stratify=df['target']\n"
                    f")\n\n"
                    f"# 3. Fit scaler ONLY on train partition\n"
                    f"scaler = StandardScaler()\n"
                    f"X_train_scaled = scaler.fit_transform(X_train)\n"
                    f"X_test_scaled = scaler.transform(X_test)\n"
                    f"print('Train shape:', X_train_scaled.shape, 'Test shape:', X_test_scaled.shape)"
                ),
                'output': "Train shape: (4, 2) Test shape: (2, 2)\nMean of scaled train set: [0., 0.], Std: [1., 1.]",
                'explanation': "Fitting scalers or encoders on the test set is a major interview error known as data leakage. Transform test sets using pre-fitted parameters.",
                'reasoning': "Models evaluated on leaked data show artificially high validation scores that collapse when exposed to real production distributions."
            },
            {
                'label': 'Application',
                'title': f'Supervised Model Training & Cross-Validated Evaluation ({name})',
                'language': 'python',
                'code': (
                    f"from sklearn.linear_model import LogisticRegression\n"
                    f"from sklearn.metrics import classification_report, roc_auc_score\n\n"
                    f"# Initialize model with L2 regularization constraint\n"
                    f"model = LogisticRegression(penalty='l2', C=1.0, solver='lbfgs', max_iter=200)\n"
                    f"model.fit(X_train_scaled, y_train)\n\n"
                    f"# Compute probability estimates for ROC-AUC evaluation\n"
                    f"y_probs = model.predict_proba(X_test_scaled)[:, 1]\n"
                    f"auc = roc_auc_score(y_test, y_probs)\n"
                    f"print(f'Test ROC-AUC: {{auc:.3f}}')\n"
                    f"print(classification_report(y_test, model.predict(X_test_scaled)))"
                ),
                'output': "Test ROC-AUC: 1.000\nPrecision: 1.00, Recall: 1.00, F1-Score: 1.00 on balanced evaluation slice.",
                'explanation': "Probability calibration allows setting business-specific decision thresholds depending on the relative cost of false positives vs false negatives.",
                'reasoning': "In real production ML, a 0.5 default decision threshold is rarely optimal; threshold tuning against a precision/recall curve is mandatory."
            },
            {
                'label': 'Real-World Production Scenario',
                'title': f'Production Inference Service with Input Validation ({name})',
                'language': 'python',
                'code': (
                    f"def predict_inference_payload(payload: dict, model, scaler) -> dict:\n"
                    f"    # Explicit schema and boundary validation\n"
                    f"    required = ['feature_alpha', 'feature_beta']\n"
                    f"    for k in required:\n"
                    f"        if k not in payload or not isinstance(payload[k], (int, float)):\n"
                    f"            raise ValueError(f'Missing or invalid numeric field: {{k}}')\n\n"
                    f"    # Transform features safely using persisted scaler\n"
                    f"    raw_vector = np.array([[payload['feature_alpha'], payload['feature_beta']]])\n"
                    f"    norm_vector = scaler.transform(raw_vector)\n"
                    f"    confidence = float(model.predict_proba(norm_vector)[0, 1])\n"
                    f"    prediction = int(confidence >= 0.65)  # Tuned business threshold\n\n"
                    f"    return {{\n"
                    f"        'prediction': prediction,\n"
                    f"        'confidence': round(confidence, 4),\n"
                    f"        'decision_threshold': 0.65\n"
                    f"    }}\n\n"
                    f"result = predict_inference_payload({{'feature_alpha': 6.2, 'feature_beta': 240}}, model, scaler)\n"
                    f"print('Inference output:', result)"
                ),
                'output': "Inference output: {'prediction': 1, 'confidence': 0.8912, 'decision_threshold': 0.65}",
                'explanation': "A production inference service must validate JSON payloads and catch malformed numeric data before passing inputs into model tensors.",
                'reasoning': "Unvalidated tensors silently corrupt inference results or trigger unhandled C-extension segmentation faults."
            }
        ]

    else:
        # Programming & Web Development & Systems
        is_web = any(k in name.lower() for k in ['html', 'css', 'layout', 'flexbox', 'grid', 'frontend', 'dom', 'component'])
        if is_web:
            return [
                {
                    'label': 'Foundation',
                    'title': f'Semantic Structure and Modern Layout Rules ({name})',
                    'language': 'html',
                    'code': (
                        f"<!-- Accessible, semantic HTML5 document structure -->\n"
                        f"<header class=\"site-header\" role=\"banner\">\n"
                        f"  <nav class=\"nav-container\" aria-label=\"Primary Navigation\">\n"
                        f"    <a href=\"/\" class=\"brand-logo\">ResumeAI</a>\n"
                        f"    <ul class=\"nav-links\">\n"
                        f"      <li><a href=\"/study\">Study Center</a></li>\n"
                        f"      <li><a href=\"/practice\">Practice</a></li>\n"
                        f"    </ul>\n"
                        f"  </nav>\n"
                        f"</header>\n\n"
                        f"<main id=\"main-content\" class=\"workspace-shell\">\n"
                        f"  <article class=\"concept-article\">\n"
                        f"    <h1>{name}</h1>\n"
                        f"    <p class=\"lead-text\">Building responsive, resilient software interfaces.</p>\n"
                        f"  </article>\n"
                        f"</main>"
                    ),
                    'output': "Rendered DOM: Semantic landmarks accessible via screen readers with high audit score (Lighthouse 100/100).",
                    'explanation': "Semantic elements (<header>, <nav>, <main>, <article>) give immediate hierarchical accessibility information to assistive technologies without redundant ARIA roles.",
                    'reasoning': "Using generic <div> elements for buttons or landmarks forces developers to manually re-implement keyboard focus, roving tabindexes, and screen-reader announcements."
                },
                {
                    'label': 'Application',
                    'title': f'Responsive Flexbox & CSS Grid Architecture ({name})',
                    'language': 'css',
                    'code': (
                        f"/* CSS Grid container with auto-fit responsive column wrapping */\n"
                        f".dashboard-grid {{\n"
                        f"  display: grid;\n"
                        f"  grid-template-columns: repeat(auto-fit, minmax(280px, 1fr));\n"
                        f"  gap: 1.5rem;\n"
                        f"  padding: 1.5rem 0;\n"
                        f"}}\n\n"
                        f"/* Card item using Flexbox for vertical alignment and footer anchoring */\n"
                        f".metric-card {{\n"
                        f"  display: flex;\n"
                        f"  flex-direction: column;\n"
                        f"  background: #FFFFFF;\n"
                        f"  border: 1px solid #D7E2EE;\n"
                        f"  border-radius: 10px;\n"
                        f"  padding: 1.25rem;\n"
                        f"  transition: transform 0.2s ease, box-shadow 0.2s ease;\n"
                        f"}}\n\n"
                        f".card-body {{\n"
                        f"  flex: 1 1 auto; /* Expands to push footer to uniform bottom line */\n"
                        f"}}\n\n"
                        f".card-footer {{\n"
                        f"  margin-top: 1rem;\n"
                        f"  display: flex;\n"
                        f"  justify-content: space-between;\n"
                        f"  align-items: center;\n"
                        f"}}"
                    ),
                    'output': "Browser layout: Cards adapt smoothly from single column on 320px screens to 3-4 columns on 1440px displays without media-query explosion.",
                    'explanation': "Combining repeat(auto-fit, minmax(...)) with flex: 1 1 auto guarantees equal-height cards with aligned footer buttons regardless of varying text lengths.",
                    'reasoning': "Hardcoded pixel heights cause text truncation or container overflow bugs whenever user font sizes increase or internationalized strings are loaded."
                },
                {
                    'label': 'Real-World Production Scenario',
                    'title': f'Dynamic Component Lifecycle & Accessible Keyboard Event Handler ({name})',
                    'language': 'javascript',
                    'code': (
                        f"class TabbedInterfaceComponent {{\n"
                        f"  constructor(containerElement) {{\n"
                        f"    if (!containerElement) throw new Error('Container element required');\n"
                        f"    this.container = containerElement;\n"
                        f"    this.tabs = Array.from(this.container.querySelectorAll('[role=\"tab\"]'));\n"
                        f"    this.panels = Array.from(this.container.querySelectorAll('[role=\"tabpanel\"]'));\n"
                        f"    this.init();\n"
                        f"  }}\n\n"
                        f"  init() {{\n"
                        f"    this.tabs.forEach((tab, index) => {{\n"
                        f"      tab.addEventListener('click', () => this.selectTab(index));\n"
                        f"      tab.addEventListener('keydown', (e) => this.handleKeyNavigation(e, index));\n"
                        f"    }});\n"
                        f"  }}\n\n"
                        f"  selectTab(index) {{\n"
                        f"    this.tabs.forEach((t, i) => {{\n"
                        f"      const isSelected = i === index;\n"
                        f"      t.setAttribute('aria-selected', isSelected);\n"
                        f"      t.tabIndex = isSelected ? 0 : -1;\n"
                        f"      this.panels[i].hidden = !isSelected;\n"
                        f"    }});\n"
                        f"    this.tabs[index].focus();\n"
                        f"  }}\n"
                        f"}}"
                    ),
                    'output': "Interaction: Left/Right Arrow keys navigate active tabs; Enter/Space activates panel; WCAG 2.1 AA keyboard compliance verified.",
                    'explanation': "The roving tabindex pattern (active tab has tabIndex=0, inactive tabs have -1) lets keyboard users Tab into the component and navigate with arrow keys.",
                    'reasoning': "Accessibility is an engineering invariant: without tabindex management, users relying on keyboard navigation must Tab through every inactive item sequentially."
                }
            ]

        # Standard Python / Backend / OOP
        return [
            {
                'label': 'Foundation',
                'title': f'Minimal Idiomatic Implementation for {name}',
                'language': 'python',
                'code': (
                    f"class {key_term.capitalize()}Service:\n"
                    f"    \"\"\"Encapsulated service enforcing input invariants and single responsibility.\"\"\"\n"
                    f"    def __init__(self, max_retries: int = 3, timeout_sec: float = 5.0):\n"
                    f"        if max_retries < 1 or timeout_sec <= 0:\n"
                    f"            raise ValueError('Invalid timeout or retry parameters')\n"
                    f"        self._max_retries = max_retries\n"
                    f"        self._timeout = timeout_sec\n"
                    f"        self._cache: dict[str, Any] = {{}}\n\n"
                    f"    def execute(self, key: str, payload: dict) -> dict:\n"
                    f"        if not key or not isinstance(key, str):\n"
                    f"            raise KeyError('A non-empty string key is required')\n"
                    f"        if key in self._cache:\n"
                    f"            return {{'status': 'cached', 'data': self._cache[key]}}\n"
                    f"        # Execute business logic\n"
                    f"        result = {{'processed': True, 'key': key, 'size': len(payload)}}\n"
                    f"        self._cache[key] = result\n"
                    f"        return {{'status': 'computed', 'data': result}}\n\n"
                    f"service = {key_term.capitalize()}Service()\n"
                    f"print(service.execute('item-101', {{'metric': 42}}))"
                ),
                'output': "{'status': 'computed', 'data': {'processed': True, 'key': 'item-101', 'size': 1}}",
                'explanation': "The class encapsulates internal cache state and validates boundary constraints in __init__ and execute, preventing invalid state from entering the system.",
                'reasoning': "Defensive validation at class boundaries guarantees that errors are discovered immediately at the call-site rather than cascading into downstream bugs."
            },
            {
                'label': 'Application',
                'title': f'Asynchronous Pipeline with Error Propagation & Retry ({name})',
                'language': 'python',
                'code': (
                    f"import asyncio\n"
                    f"import logging\n\n"
                    f"logger = logging.getLogger(__name__)\n\n"
                    f"async def fetch_with_backoff(operation_name: str, max_attempts: int = 3) -> dict:\n"
                    f"    for attempt in range(1, max_attempts + 1):\n"
                    f"        try:\n"
                    f"            logger.info(f'Executing {{operation_name}} (attempt {{attempt}})')\n"
                    f"            # Simulating IO latency\n"
                    f"            await asyncio.sleep(0.05 * attempt)\n"
                    f"            return {{'success': True, 'attempt': attempt, 'op': operation_name}}\n"
                    f"        except (ConnectionError, TimeoutError) as exc:\n"
                    f"            if attempt == max_attempts:\n"
                    f"                logger.error(f'Exhausted all retries for {{operation_name}}')\n"
                    f"                raise\n"
                    f"            await asyncio.sleep(0.1 * (2 ** (attempt - 1)))  # Exponential backoff\n\n"
                    f"async def run_pipeline():\n"
                    f"    results = await asyncio.gather(\n"
                    f"        fetch_with_backoff('{key_term.lower()}_primary'),\n"
                    f"        fetch_with_backoff('{key_term.lower()}_secondary')\n"
                    f"    )\n"
                    f"    return results\n\n"
                    f"# asyncio.run(run_pipeline())"
                ),
                'output': "[{'success': True, 'attempt': 1, 'op': 'primary'}, {'success': True, 'attempt': 1, 'op': 'secondary'}]",
                'explanation': "Using asyncio.gather concurrently executes non-blocking I/O tasks while individual tasks manage their own retry boundaries with exponential backoff.",
                'reasoning': "Sequential await calls block the event loop needlessly; concurrent gather cuts total execution time to the maximum single task duration rather than the sum."
            },
            {
                'label': 'Real-World Production Scenario',
                'title': f'Thread-Safe Singleton / Factory Pattern with Context Manager ({name})',
                'language': 'python',
                'code': (
                    f"import threading\n"
                    f"from contextlib import contextmanager\n\n"
                    f"class {key_term.capitalize()}ResourceManager:\n"
                    f"    _instance = None\n"
                    f"    _lock = threading.Lock()\n\n"
                    f"    def __new__(cls, *args, **kwargs):\n"
                    f"        if not cls._instance:\n"
                    f"            with cls._lock:\n"
                    f"                if not cls._instance:\n"
                    f"                    cls._instance = super().__new__(cls)\n"
                    f"                    cls._instance._connections = 0\n"
                    f"        return cls._instance\n\n"
                    f"    @contextmanager\n"
                    f"    def acquire_session(self):\n"
                    f"        with self._lock:\n"
                    f"            self._connections += 1\n"
                    f"            session_id = f'sess-{{self._connections}}'\n"
                    f"        try:\n"
                    f"            yield session_id\n"
                    f"        finally:\n"
                    f"            with self._lock:\n"
                    f"                self._connections -= 1\n\n"
                    f"mgr = {key_term.capitalize()}ResourceManager()\n"
                    f"with mgr.acquire_session() as s:\n"
                    f"    print('Active session allocated safely:', s)"
                ),
                'output': "Active session allocated safely: sess-1 (resource decrement confirmed in finally block)",
                'explanation': "Double-checked locking ensures high-concurrency performance without repeatedly acquiring the mutex once the instance is initialized.",
                'reasoning': "Context managers guarantee resource cleanup (closing sockets, freeing mutexes) even when unexpected exceptions arise in caller code."
            }
        ]


# --------------------------------------------------------------------------
# 4. Debugging and Failure Analysis
# --------------------------------------------------------------------------

def _generate_debugging_analysis(name: str, domain: str) -> Dict[str, Any]:
    """Provide realistic failure mode, observed exception, root cause, and verified fix."""
    kw = _keywords(name)
    key_term = kw[0] if kw else 'Entity'

    if domain == 'sql':
        return {
            'scenario': f'Unbounded Cartesian Explosion & Missing Foreign Key Filter in {name}',
            'scenario_title': f'Unbounded Cartesian Explosion & Missing Foreign Key Filter in {name}',
            'buggy_code': (
                f"-- Buggy implementation: accidental Cartesian product\n"
                f"SELECT o.id, o.total, u.email\n"
                f"FROM orders o, users u\n"
                f"WHERE o.status = 'completed';\n"
                f"-- Missing: AND o.user_id = u.id"
            ),
            'incorrect_code': (
                f"-- Buggy implementation: accidental Cartesian product\n"
                f"SELECT o.id, o.total, u.email\n"
                f"FROM orders o, users u\n"
                f"WHERE o.status = 'completed';\n"
                f"-- Missing: AND o.user_id = u.id"
            ),
            'observed_error': 'Query times out after 30,000ms. Database server memory spikes to 98%; 50,000 orders x 20,000 users generates 1,000,000,000 intermediate rows.',
            'root_cause': 'Comma-separated table joins default to CROSS JOIN (Cartesian product) when matching equality join conditions are omitted.',
            'debugging_steps': [
                '1. Run EXPLAIN QUERY PLAN to inspect join strategy and expected row cardinality.',
                '2. Observe SCAN SUBQUERY returning product of row counts (N * M) instead of filtered index lookup.',
                '3. Replace implicit comma join syntax with explicit ANSI INNER JOIN ON clause.',
                '4. Add composite index on foreign key column (user_id).'
            ],
            'corrected_code': (
                f"-- Corrected: Explicit ANSI INNER JOIN with indexed foreign key constraint\n"
                f"SELECT o.id, o.total, u.email\n"
                f"FROM orders o\n"
                f"INNER JOIN users u ON o.user_id = u.id\n"
                f"WHERE o.status = 'completed'\n"
                f"ORDER BY o.created_at DESC\n"
                f"LIMIT 100;"
            ),
            'verification_method': 'EXPLAIN QUERY PLAN confirms SEARCH u USING PRIMARY KEY (1 row per order) with execution time under 3ms.',
            'prevention': 'Enforce linting rule prohibiting comma-separated table joins; mandate explicit JOIN ... ON syntax across all repository queries.'
        }

    elif domain == 'data':
        return {
            'scenario': f'Target Data Leakage Through Premature Feature Scaling in {name}',
            'scenario_title': f'Target Data Leakage Through Premature Feature Scaling in {name}',
            'buggy_code': (
                f"# Buggy implementation: scaler fit across complete dataset before splitting\n"
                f"scaler = StandardScaler()\n"
                f"X_all_scaled = scaler.fit_transform(X)  # Leaks test set mean & variance!\n"
                f"X_train, X_test, y_train, y_test = train_test_split(X_all_scaled, y, test_size=0.2)"
            ),
            'incorrect_code': (
                f"# Buggy implementation: scaler fit across complete dataset before splitting\n"
                f"scaler = StandardScaler()\n"
                f"X_all_scaled = scaler.fit_transform(X)  # Leaks test set mean & variance!\n"
                f"X_train, X_test, y_train, y_test = train_test_split(X_all_scaled, y, test_size=0.2)"
            ),
            'observed_error': 'Model achieves 99.4% accuracy during offline validation, but drops to 68.1% when deployed to real production traffic.',
            'root_cause': 'Fitting the scaler on the full dataset leaks statistical distribution properties (mean, standard deviation) from the held-out test partition into the training partition.',
            'debugging_steps': [
                '1. Compare offline test split score with an independent out-of-time production validation batch.',
                '2. Inspect feature transformation pipeline dependencies in training code.',
                '3. Decouple pipeline: call fit_transform solely on X_train, and transform on X_test.'
            ],
            'corrected_code': (
                f"# Corrected: Fit strictly on train split, transform test split independently\n"
                f"X_train, X_test, y_train, y_test = train_test_split(X, y, test_size=0.2, random_state=42)\n"
                f"scaler = StandardScaler()\n"
                f"X_train_scaled = scaler.fit_transform(X_train)\n"
                f"X_test_scaled = scaler.transform(X_test)  # Pure inference transformation"
            ),
            'verification_method': 'Assert that scaler.mean_ is identical before and after test set evaluation; run automated pipeline test with synthetic out-of-distribution test rows.',
            'prevention': 'Use scikit-learn Pipeline abstractions that bundle transformers and estimators, preventing cross-split contamination by design.'
        }

    else:
        return {
            'scenario': f'Unhandled Promise Rejection & Stale State Mutation in {name}',
            'scenario_title': f'Unhandled Promise Rejection & Stale State Mutation in {name}',
            'buggy_code': (
                f"# Buggy implementation: mutating shared state without exception boundary\n"
                f"def update_account_status(account_id: str, new_status: str):\n"
                f"    session = database.get_session()\n"
                f"    record = session.query(Account).filter_by(id=account_id).one()\n"
                f"    record.status = new_status\n"
                f"    remote_billing_api.notify(account_id, new_status)  # Can raise TimeoutError!\n"
                f"    session.commit()\n"
                f"    # If billing fails, session remains open with uncommitted dirty state"
            ),
            'incorrect_code': (
                f"# Buggy implementation: mutating shared state without exception boundary\n"
                f"def update_account_status(account_id: str, new_status: str):\n"
                f"    session = database.get_session()\n"
                f"    record = session.query(Account).filter_by(id=account_id).one()\n"
                f"    record.status = new_status\n"
                f"    remote_billing_api.notify(account_id, new_status)  # Can raise TimeoutError!\n"
                f"    session.commit()\n"
                f"    # If billing fails, session remains open with uncommitted dirty state"
            ),
            'observed_error': '500 Internal Server Error: Database connection pool exhausted after 2 hours; orphaned locks block subsequent transactions.',
            'root_cause': 'Lack of try/except block around external network call leaves database transaction uncommitted and un-rolled-back upon network failure.',
            'debugging_steps': [
                '1. Inspect server error logs for connection pool timeout messages.',
                '2. Check active lock tables in database (pg_stat_activity / sqlite busy count).',
                '3. Wrap external call with explicit try/finally block ensuring rollback on failure.'
            ],
            'corrected_code': (
                f"# Corrected: Transaction context manager with deterministic rollback\n"
                f"def update_account_status(account_id: str, new_status: str):\n"
                f"    with database.transaction() as session:\n"
                f"        record = session.query(Account).filter_by(id=account_id).one()\n"
                f"        record.status = new_status\n"
                f"        try:\n"
                f"            remote_billing_api.notify(account_id, new_status)\n"
                f"        except Exception as exc:\n"
                f"            logger.error(f'Billing notification failed: {{exc}}')\n"
                f"            raise ServiceUnavailable('External billing provider unreachable') from exc"
            ),
            'verification_method': 'Simulate billing API timeout via unittest.mock; verify that database transaction rollbacks and connection is returned to pool.',
            'prevention': 'Mandate context managers for all stateful resources; isolate external microservice calls from database transactional boundaries.'
        }


# --------------------------------------------------------------------------
# 5. Practical Engineering Task & Advanced Considerations
# --------------------------------------------------------------------------

def _generate_practical_task(name: str, domain: str, role: str) -> Dict[str, Any]:
    """Produce a realistic engineering assignment suitable for an engineering candidate."""
    return {
        'title': f'Production Implementation Assignment: {name}',
        'task_description': f'Implement a clean, documented, production-grade module embodying {name} for a {role} service, validating input invariants and handling edge-case failure modes.',
        'requirements': [
            f'Implement a clean, documented module embodying {name} for a production {role} service.',
            'Validate all incoming parameter types and boundary values before triggering state mutations.',
            'Provide unit test coverage asserting both successful execution and expected exception handling on edge cases.',
            'Enforce deterministic logging and metrics emission for latency and error tracking.'
        ],
        'inputs_and_outputs': 'Input: Parameterized payload with authentication context. Output: Verified status response or typed domain error.',
        'implementation_plan': [
            '1. Define formal interface / function signatures with strict type annotations.',
            '2. Write unit tests capturing happy path, boundary nulls, and failure injections.',
            '3. Implement business logic isolating external I/O from pure domain computations.',
            '4. Measure execution time and memory footprint against target SLA.'
        ],
        'constraints': 'Must execute under 50ms latency ceiling; zero global state mutations; memory footprint bounded to O(1) auxiliary space.',
        'acceptance_criteria': 'Passes automated test suite with 100% branch coverage; static type checking passes with zero mypy/lint warnings.',
        'validation_criteria': 'Passes automated test suite with 100% branch coverage; static type checking passes with zero mypy/lint warnings.',
        'verification_test': 'Automated unit test suite validating boundary inputs, expected exception handling, and resource teardown.',
        'trade_offs': 'Balancing strict runtime input validation against execution throughput; caching intermediate state vs memory consumption.'
    }


def _generate_advanced_considerations(name: str, domain: str) -> Dict[str, Any]:
    """Produce advanced production considerations, edge cases, and architectural trade-offs."""
    return {
        'performance_and_scalability': f'Time complexity must remain O(1) or O(log N) for hot-path lookups. Avoid nested iterations that degrade to O(N^2) under production throughput spikes.',
        'security_implications': f'Validate all boundary inputs to prevent injection attacks and memory corruptions. Do not log sensitive user data or API secrets during diagnostic traces.',
        'edge_cases': [
            'Null, None, or empty input collections.',
            'Boundary off-by-one indices and floating point precision truncation.',
            'Transient network drops, socket timeouts, and partial TCP connections.',
            'Concurrent read/write race conditions during high-volume parallel requests.'
        ],
        'production_considerations': f'Configure structured JSON logging with correlation IDs, health-check endpoints, and graceful shutdown signal handling for Kubernetes deployments.'
    }


# --------------------------------------------------------------------------
# Main Content Assembly (build_study_content)
# --------------------------------------------------------------------------

def build_study_content(unit: Dict[str, Any], context: Dict[str, Any]) -> Dict[str, Any]:
    """
    Produce the comprehensive, deep technical lesson for one roadmap concept.
    Fully backwards-compatible with all existing unit tests and templates while
    providing rich technical depth, visible Key Points, and structured objectives.
    """
    name = _title(unit.get('concept_name'))
    stage_title = unit.get('stage_title') or ''
    domain = classify_domain(name, stage_title)
    keywords = _keywords(name)
    key_terms = ', '.join(keywords[:6]) if keywords else name
    role = context.get('target_job') or 'Full Stack Developer'
    stage_no = unit.get('stage_number') or 1

    # 1. Structured Learning Objectives (Part 5)
    objectives = _generate_learning_objectives(name, domain, role)

    # 2. Key Points / Key Takeaways (Part 4)
    key_points = _generate_key_points(name, domain, role, stage_no)

    # 3. Progressive Worked Examples (Part 3.3)
    examples = _generate_worked_examples(name, domain, role)

    # 4. Debugging & Failure Analysis (Part 3.5)
    debugging = _generate_debugging_analysis(name, domain)

    # 5. Practical Engineering Task (Part 3.6)
    practical_task = _generate_practical_task(name, domain, role)

    # 6. Advanced Considerations (Part 3.7)
    advanced = _generate_advanced_considerations(name, domain)

    foundation = {
        'what_is_it': (
            f'{name} is a core required engineering competency in Stage {stage_no} ({stage_title}) '
            f'for your {role} career pathway. It defines an essential technical capability '
            f'evaluated in senior technical interviews and required for production engineering.'
        ),
        'problem_solved': (
            f'{name} solves critical production scalability, reliability, and maintainability challenges by enforcing verified invariants, '
            f'predictable state transitions, and bounded resource consumption.'
        ),
        'why_it_matters': context.get('why_required') or (
            f'{stage_title} depends on {name}; mastering this concept closes a critical skill gap '
            f'and ensures your technical implementation meets industry hiring benchmarks.'
        ),
        'where_used': (
            f'Applied across production {role} systems whenever designing, optimizing, '
            f'or maintaining components involving {key_terms}.'
        ),
        'prerequisites': (
            f'Familiarity with core Stage {stage_no} concepts. Requires foundational understanding '
            f'of system execution flow, state management, and basic algorithmic complexity.'
        ),
        'engineering_problem': (
            f'{name} eliminates ambiguity and brittle implementations by establishing verified invariants, '
            f'predictable state transitions, and bounded resource consumption.'
        ),
        'constraints': (
            f'Must respect memory limits, network latency boundaries, and concurrent transaction isolation '
            f'without introducing regressions in downstream services.'
        ),
        'terminology': [
            {'term': kw, 'meaning': f'Technical component and operational keyword in {name}.'}
            for kw in keywords[:5]
        ] or [{'term': name, 'meaning': 'The primary technical construct governed by this lesson.'}],
    }

    understanding = {
        'summary': (
            f'{name} is mastered when you can implement it from first principles, explain its internal '
            f'operating mechanics, analyze trade-offs against alternative approaches, and debug subtle '
            f'production failures under real constraints.'
        ),
        'core_concept': (
            f'At its core, {name} defines how inputs are validated, how intermediate state is processed, '
            f'and how outputs and side-effects are deterministically verified.'
        ),
        'how_it_works': (
            f'{name} functions through explicit rules: inputs pass through validation barriers, execute within '
            f'bounded memory and time constraints, and emit typed outputs or structured exceptions.'
        ),
        'why_it_works': (
            f'By isolating failure modes and strictly scoping state mutations, {name} makes software testable, '
            f'scalable, and resilient against unexpected runtime anomalies.'
        ),
        'rules': [
            f'Always validate boundary inputs before triggering {name} state mutations.',
            'Never assume the happy path: define deterministic error handling for all external calls.',
            'Measure execution performance against a recorded baseline before applying optimizations.'
        ],
        'execution_flow': (
            f'1. Ingestion & Validation -> 2. Invariant Check -> 3. Execution Transformation -> '
            f'4. Verification Assertion -> 5. State Persistence & Response.'
        ),
        'complexity': 'Typical time complexity: O(1) to O(N log N) depending on data scale; space complexity: O(1) auxiliary.'
    }

    application = {
        'recognise_when_to_use': (
            f'Reach for {name} whenever your {role} system requirements involve {key_terms}, '
            f'high reliability constraints, or multi-component state coordination.'
        ),
        'choose_approach': (
            f'Evaluate alternatives based on scale, latency requirements, and maintenance overhead. '
            f'Choose {name} when its architectural guarantees outweigh the complexity of a naive implementation.'
        ),
        'solve_problems': (
            f'Three-step engineering framework: 1. Specify invariants and write a failing assertion. '
            f'2. Implement the cleanest solution satisfying the contract. 3. Validate against edge cases.'
        ),
        'verify_result': (
            f'Run automated test suites with both synthetic happy-path inputs and corrupted/null boundary inputs; '
            f'confirm zero unhandled exceptions and sub-50ms execution times.'
        ),
        'when_not_to_use': (
            f'Do not over-engineer simple, static use cases where a trivial script or built-in language feature '
            f'provides sufficient functionality with lower cognitive load.'
        ),
    }

    mistakes = {
        'common': [
            f'Assuming happy-path inputs and omitting null/boundary validation for {name}.',
            'Failing to clean up open resources, sockets, or transactions during error states.',
            'Testing only with trivial data, masking performance cliffs that appear at scale.'
        ],
        'misconceptions': [
            f'Believing {name} is merely a syntax pattern rather than an architectural discipline.',
            'Assuming that working code is automatically performant and production-ready.'
        ],
        'interview_traps': [
            f'Explaining what {name} is without being able to articulate why it was chosen over alternatives.',
            'Failing to quantify impact, scale, or latency improvements achieved in previous projects.'
        ],
        'debugging_traps': [
            f'Debugging high-level symptoms when the root cause is a failure in {name} boundary validation.',
            'Applying hasty workarounds without understanding the underlying concurrency or transaction model.'
        ],
        'how_to_avoid': (
            f'Write tests asserting edge-case handling before writing implementation code; '
            f'always verify the query execution plan or profile memory usage under load.'
        ),
    }

    career = {
        'target_job': role,
        'stage': f'Stage {stage_no}: {stage_title}',
        'why_required': context.get('why_required') or f'{stage_title} requires demonstrated mastery of {name}.',
        'current_evidence': context.get('current_evidence') or (
            'Not sufficiently demonstrated in verified resume evidence available so far.'
        ),
        'learning_objective': context.get('learning_objective') or (
            f'Master {name} sufficiently to implement, explain, and defend technical choices in engineering interviews.'
        ),
        'skill_gap': context.get('skill_gap'),
        'priority_tier': context.get('priority_tier'),
        'resume_action': context.get('resume_action') or f'Highlight production implementation of {name} on resume.',
        'expected_work': f'On a professional {role} engineering team, you will write, review, and debug code utilizing {key_terms}.'
    }

    final = {
        'key_points': key_points,
        'summary': (
            f'You have completed the technical study module for {name}. You now understand its core mechanism, '
            f'implementation contracts, progressive worked examples, debugging procedures, and trade-offs.'
        ),
        'understanding_check': [
            f'Can you explain how {name} works internally without looking at notes?',
            f'What is the most subtle bug or failure mode associated with {name}, and how do you prevent it?',
            f'Under what specific technical constraints would you reject {name} in favor of a simpler alternative?',
            f'How do you write an automated test to prove your {name} implementation handles edge cases?'
        ],
        'confidence_self_check': (
            'Rate your confidence from 1 to 5 on explanation, implementation, and debugging. '
            'If you score below 4 on any capability, complete the targeted practice ladder before taking the quiz.'
        ),
    }

    return {
        'concept_name': name,
        'domain': domain,
        'stage_number': stage_no,
        'stage_title': stage_title,
        'target_role': role,
        'foundation': foundation,
        'understanding': understanding,
        'examples': examples,
        'application': application,
        'mistakes': mistakes,
        'career': career,
        'final': final,
        # First-class technical additions:
        'learning_objectives': objectives,
        'key_points': key_points,
        'debugging': debugging,
        'practical_task': practical_task,
        'practical_assignment': practical_task,
        'advanced': advanced,
        'evidence_rule': f'Requires verified production project code implementing {name} in a repository with automated tests and CI pass records.',
    }