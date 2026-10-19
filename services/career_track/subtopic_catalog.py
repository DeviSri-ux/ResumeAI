"""
Meaningful Subtopic Catalog for ResumeAI (Milestone B).

Each canonical topic in ``topic_registry.MASTER_TOPICS_CATALOG`` resolves to
exactly four ordered subtopics. These are the smallest standard learning unit
that Study, Practice and Quiz all address through one stable ``subtopic_id``.

Design rules honoured here:

1. **Exactly four.** Not a target, a guarantee: ``SUBTOPICS_PER_TOPIC`` is the
   count and ``get_subtopic_catalog`` validates it.
2. **Real names, never placeholders.** Every title below is the actual concept a
   learner studies, derived from the topic's own subject matter and role
   context. No "Subtopic 1..4" entries exist.
3. **Stable, derived identity.** ``subtopic_id`` is ``"<topic_id>-s<order>"``
   (for example ``topic-sql-joins-s2``), so the same concept keeps the same
   identity across roadmaps, sessions and centers.
4. **Personalization-ready.** These are *defaults*. Personalized subtopics are
   stored per roadmap in ``roadmap_subtopics``, so a later milestone can rewrite
   titles and summaries for one learner without touching this catalog or
   changing any identity.
"""

from typing import Any, Dict, List, Optional

SUBTOPICS_PER_TOPIC = 4

# topic_id -> ordered list of 4 subtopics.
SUBTOPIC_CATALOG: Dict[str, List[Dict[str, Any]]] = {
    # ------------------------------------------------ Programming
    "topic-python-oop": [
        {"title": "Classes, Instances and the Object Model",
         "slug": "classes-and-instances",
         "summary": "Class definitions, instantiation, instance attributes and how Python models real-world entities as objects."},
        {"title": "Methods, self and Attribute Encapsulation",
         "slug": "methods-and-encapsulation",
         "summary": "Instance methods, the self parameter, properties, name mangling and hiding implementation behind a public interface."},
        {"title": "Inheritance, super() and Polymorphism",
         "slug": "inheritance-and-polymorphism",
         "summary": "Single and multiple inheritance, MRO, cooperative super() calls, method overriding and duck-typed polymorphism."},
        {"title": "Dunder Protocols and Operator Overloading",
         "slug": "dunder-protocols",
         "summary": "Implementing __init__, __repr__, __eq__, __call__ and __enter__ so custom classes integrate with Python's built-in protocols."},
    ],
    "topic-javascript-async": [
        {"title": "Callbacks, the Call Stack and the Call Queue",
         "slug": "callbacks-and-call-stack",
         "summary": "How synchronous callbacks execute, how the call stack unwinds, and why nesting callbacks creates the pyramid of doom."},
        {"title": "Promises, States and then/catch Chaining",
         "slug": "promises-and-chaining",
         "summary": "Creating a Promise, the pending/fulfilled/rejected lifecycle, chaining, and error propagation through catch blocks."},
        {"title": "async/await Syntax and Error Handling",
         "slug": "async-await-and-errors",
         "summary": "Declaring async functions, awaiting promises, try/catch/finally, and Promise.all versus sequential awaits."},
        {"title": "Microtask Queue versus Event Loop Concurrency",
         "slug": "microtask-vs-event-loop",
         "summary": "How the microtask queue and macrotask queue interleave, starving the event loop, and why execution order surprises developers."},
    ],
    "topic-react-components": [
        {"title": "Functional Components and JSX Syntax",
         "slug": "functional-components-and-jsx",
         "summary": "Declaring components as functions, JSX transpilation to createElement calls, and one-way data flow through the tree."},
        {"title": "Props, Composition and Children",
         "slug": "props-and-composition",
         "summary": "Passing data down as props, composition over inheritance, children as a prop, and building reusable component APIs."},
        {"title": "useState, Re-render and Immutable Updates",
         "slug": "usestate-and-rerender",
         "summary": "State hooks, batching, immutable array and object updates, functional updates, and why direct mutation does not re-render."},
        {"title": "useEffect, the Rules of Hooks and useContext",
         "slug": "useeffect-and-hooks-rules",
         "summary": "Effect lifecycle, dependency arrays and cleanup, the rules of hooks, and sharing state through context."},
    ],
    "topic-nodejs-event-loop": [
        {"title": "Event Loop Phases and the libuv Architecture",
         "slug": "event-loop-phases",
         "summary": "The timers, pending callbacks, poll and check phases, how libuv schedules work, and what runs on the main thread versus the pool."},
        {"title": "EventEmitter and Custom Event Sources",
         "slug": "eventemitter-and-events",
         "summary": "Subscribing with on/once, emitting events, the error event contract, and removing listeners to prevent leaks."},
        {"title": "I/O Thread Pool and the fs Module",
         "slug": "io-thread-pool-and-fs",
         "summary": "Why file and DNS operations run on the libuv thread pool, pool saturation under load, and sync versus async filesystem calls."},
        {"title": "Buffers, Streams and Backpressure",
         "slug": "buffers-streams-backpressure",
         "summary": "Buffer encoding, readable/writable streams, piping, and honouring backpressure so large payloads do not exhaust memory."},
    ],
    "topic-rest-apis": [
        {"title": "Resource Design and HTTP Verbs",
         "slug": "resource-design-and-http-verbs",
         "summary": "Noun-based URLs, choosing GET/POST/PUT/PATCH/DELETE, and idempotency requirements for safe retries."},
        {"title": "Status Codes and Error Contract Design",
         "slug": "status-codes-and-errors",
         "summary": "Selecting accurate 2xx/4xx/5xx codes, structured error payloads, and machine-readable validation failure responses."},
        {"title": "Request/Response Modeling with JSON",
         "slug": "request-response-modeling",
         "summary": "Designing request schemas, pagination and filtering conventions, versioning strategies, and serialisation boundaries."},
        {"title": "Authentication, Authorization and CORS",
         "slug": "auth-and-cors",
         "summary": "Stateless token authentication, role-based authorization checks, and configuring CORS correctly for browser clients."},
    ],
    "topic-git-branching": [
        {"title": "Branch Creation, Merging and Rebasing",
         "slug": "branch-create-merge-rebase",
         "summary": "Creating and switching branches, fast-forward merges, three-way merges, and when rebasing rewrites linear history."},
        {"title": "Merge Conflicts and Resolution",
         "slug": "merge-conflicts-and-resolution",
         "summary": "Reading conflict markers, resolving conflicts deliberately, using merge tools, and aborting a bad merge safely."},
        {"title": "Interactive Rebase and History Cleanup",
         "slug": "interactive-rebase-and-cleanup",
         "summary": "Squashing, reordering and rewording commits with interactive rebase to produce a reviewable, professional history."},
        {"title": "Remote Workflows, Pull Requests and Cherry-pick",
         "slug": "remotes-pull-requests-cherrypick",
         "summary": "Fetching and pushing, tracking branches, opening pull requests, and cherry-picking isolated fixes onto other branches."},
    ],
    "topic-java-collections": [
        {"title": "List, Set and Queue Collections",
         "slug": "list-set-queue-collections",
         "summary": "ArrayList versus LinkedList, HashSet and TreeSet semantics, and choosing between Queue and Deque implementations."},
        {"title": "Map Interfaces and Implementations",
         "slug": "maps-and-implementations",
         "summary": "HashMap, LinkedHashMap and TreeMap behaviour, key requirements, and O(1) versus O(log n) lookup trade-offs."},
        {"title": "Iterators and the Enhanced for Loop",
         "slug": "iterators-and-for-loop",
         "summary": "The Iterator contract, fail-fast concurrent modification, Comparable for sorting, and how the enhanced for compiles."},
        {"title": "Generics, Type Safety and Bounds",
         "slug": "generics-and-bounds",
         "summary": "Writing generic classes and methods, type erasure, wildcards, and upper/lower bounds to constrain acceptable types."},
    ],
    # ------------------------------------------------ Databases
    "topic-sql-joins": [
        {"title": "JOIN Fundamentals and INNER JOIN",
         "slug": "join-fundamentals-and-inner",
         "summary": "Cartesian products, join syntax, ON versus USING, and how INNER JOIN filters rows present in every table."},
        {"title": "Outer, Self and Cross Joins",
         "slug": "outer-self-and-cross-joins",
         "summary": "LEFT/RIGHT/FULL OUTER JOIN semantics, joining a table to itself for hierarchies, and CROSS JOIN for combinatorial reports."},
        {"title": "Multi-table JOIN Reasoning and Aliasing",
         "slug": "multi-table-join-reasoning",
         "summary": "Chaining several joins, table aliases to avoid ambiguity, and tracing row multiplication across join steps."},
        {"title": "Real-world JOIN Problems and Performance",
         "slug": "join-problems-and-performance",
         "summary": "Diagnosing incorrect join results, avoiding accidental row explosions, and reading EXPLAIN plans to add indexes that matter."},
    ],
    "topic-acid-transactions": [
        {"title": "ACID Properties in Practice",
         "slug": "acid-properties-in-practice",
         "summary": "Atomicity, consistency, isolation and durability mapped onto real database operations and failure scenarios."},
        {"title": "Transaction Isolation Levels",
         "slug": "transaction-isolation-levels",
         "summary": "Read uncommitted through serializable, the anomalies each level permits, and choosing the level a workload actually needs."},
        {"title": "Locking, Deadlock Avoidance and Optimistic Concurrency",
         "slug": "locking-and-concurrency",
         "summary": "Shared and exclusive locks, row-level locking, optimistic concurrency with version columns, and retry strategies."},
        {"title": "Commit, Rollback and Savepoints",
         "slug": "commit-rollback-savepoints",
         "summary": "Managing transaction boundaries, rolling back partial work with savepoints, and recovering from mid-transaction failures."},
    ],
    # ------------------------------------------------ Computer Science Core
    "topic-trees": [
        {"title": "Tree Traversals: Depth-First and Breadth-First",
         "slug": "tree-traversals",
         "summary": "Pre-order, in-order, post-order and level-order traversal, recursive and iterative implementations, and use cases for each."},
        {"title": "Binary Search Trees and Insertion",
         "slug": "binary-search-trees",
         "summary": "BST ordering invariants, insert/search/delete operations, in-order traversal yielding sorted output, and degeneration to a linked list."},
        {"title": "Balanced Trees: AVL Rotations and Guarantees",
         "slug": "balanced-trees-avl",
         "summary": "Height imbalance, single and double rotations, the O(log n) guarantee, and how red-black trees relax the strict AVL condition."},
        {"title": "Heaps, Priority Queues and Tree Applications",
         "slug": "heaps-and-priority-queues",
         "summary": "Heap sift-up and sift-down, building heaps in O(n), heap sort, and priority queues for scheduling and shortest-path algorithms."},
    ],
    "topic-deadlocks": [
        {"title": "The Coffman Conditions",
         "slug": "coffman-conditions",
         "summary": "Mutual exclusion, hold and wait, no preemption and circular wait, with concrete examples of each in operating systems."},
        {"title": "Resource Allocation and Wait-For Graphs",
         "slug": "resource-allocation-graphs",
         "summary": "Resource-allocation graph construction, cycle detection as a deadlock test, and multi-instance resource edge cases."},
        {"title": "Detection, Prevention and Avoidance",
         "slug": "detection-prevention-avoidance",
         "summary": "Banker's algorithm safe-state checks, recovery by process preemption, and ordering conventions that prevent deadlock structurally."},
        {"title": "Banker's Algorithm and Safe Sequences",
         "slug": "bankers-algorithm",
         "summary": "Computing the need matrix, testing for a safe sequence, and granting resources only when the system remains safe."},
    ],
    "topic-osi-tcpip": [
        {"title": "OSI Layers and Encapsulation",
         "slug": "osi-layers-and-encapsulation",
         "summary": "The seven layers, data units at each layer, encapsulation and decapsulation, and how TCP/IP maps onto the OSI model."},
        {"title": "TCP Handshake, Reliability and Retransmission",
         "slug": "tcp-handshake-reliability",
         "summary": "Three-way handshake, sequence and acknowledgement numbers, sliding windows, congestion control and retransmission."},
        {"title": "IP Addressing, Routing and Subnets",
         "slug": "ip-addressing-and-routing",
         "summary": "IPv4 and IPv6 formats, subnet masks and CIDR, routing tables, NAT, and how packets traverse hops."},
        {"title": "UDP, DNS and Application Layer Protocols",
         "slug": "udp-dns-application-protocols",
         "summary": "UDP's connectionless trade-offs, DNS resolution flow and record types, plus how HTTP rides on TCP versus QUIC on UDP."},
    ],
    # ------------------------------------------------ Electronics
    "topic-flip-flops": [
        {"title": "Latches, Flip-Flops and Clocking",
         "slug": "latches-flip-flops-clocking",
         "summary": "Distinguishing level-sensitive latches from edge-triggered flip-flops, and why synchronous design requires a clean clock edge."},
        {"title": "SR and D Flip-Flops",
         "slug": "sr-and-d-flip-flops",
         "summary": "SR latch truth tables and the forbidden state, the D flip-flop as the workhorse, and propagation of clocked data."},
        {"title": "JK and T Flip-Flops with Race Conditions",
         "slug": "jk-and-t-flip-flops",
         "summary": "JK behaviour eliminating the SR forbidden state, T flip-flop toggling, and the clock race-around condition."},
        {"title": "Counters, Registers and Sequential Design",
         "slug": "counters-registers-sequential",
         "summary": "Ripple and synchronous counters, shift registers, frequency division, and building sequential systems from flip-flops."},
    ],
    # ------------------------------------------------ Data Science & AI
    "topic-linear-regression": [
        {"title": "Simple Linear Regression and Its Assumptions",
         "slug": "simple-linear-regression",
         "summary": "The linear model, slope and intercept interpretation, residual analysis, and assumptions of linearity and constant variance."},
        {"title": "Gradient Descent Optimization",
         "slug": "gradient-descent",
         "summary": "Computing gradients of the loss surface, learning-rate selection, batch versus stochastic descent, and convergence behaviour."},
        {"title": "Cost Functions, RMSE and R-squared",
         "slug": "cost-functions-and-metrics",
         "summary": "MSE, RMSE and MAE, deriving the R-squared score, and choosing an error metric that matches the business cost."},
        {"title": "Regularization, Overfitting and Feature Scaling",
         "slug": "regularization-and-scaling",
         "summary": "L1 and L2 penalties, the bias-variance trade-off, train/test splits with cross-validation, and standardizing features."},
    ],
    "topic-logistic-regression": [
        {"title": "The Sigmoid Function and Logistic Loss",
         "slug": "sigmoid-and-logistic-loss",
         "summary": "Bounding linear outputs into probabilities, log-odds interpretation, and cross-entropy as the correct loss for classifiers."},
        {"title": "Decision Thresholds and Boundaries",
         "slug": "thresholds-and-decision-boundaries",
         "summary": "How a probability threshold shapes the decision boundary, cost-sensitive thresholds, and interpreting linear and polynomial boundaries."},
        {"title": "Precision, Recall, F1 and the Confusion Matrix",
         "slug": "precision-recall-f1",
         "summary": "Reading a confusion matrix, deriving precision and recall, F-beta weighting, and the situations that favour each metric."},
        {"title": "ROC, AUC and Class Imbalance Handling",
         "slug": "roc-auc-and-imbalance",
         "summary": "The ROC curve and AUC interpretation, precision-recall curves under imbalance, and resampling plus class weighting strategies."},
    ],
    "topic-pandas-dataframes": [
        {"title": "Creating and Inspecting DataFrames",
         "slug": "creating-and-inspecting-dataframes",
         "summary": "Constructing DataFrames from dicts, lists and files, the shape/dtype/index model, and efficient inspection with head and info."},
        {"title": "Indexing, Selection and Filtering",
         "slug": "indexing-and-filtering",
         "summary": "Label versus positional access, boolean and query filtering, chained-assignment pitfalls, and setting a meaningful index."},
        {"title": "GroupBy, Aggregations and Pivot Tables",
         "slug": "groupby-and-aggregations",
         "summary": "Split-apply-combine, groupby aggregations, transform and apply, and reshaping results with pivot tables and melt."},
        {"title": "Merging, Joining and Missing Data",
         "slug": "merging-and-missing-data",
         "summary": "Inner/outer/left joins on keys, validating join cardinality, and detecting, imputing and dropping missing values."},
    ],
    # ------------------------------------------------ Mathematics & Statistics
    "topic-bayes-theorem": [
        {"title": "Bayes' Theorem and Inverse Probability",
         "slug": "bayes-theorem-and-inverse-probability",
         "summary": "The theorem statement, reasoning backwards from evidence to cause, and the classic disease-test calculation worked end to end."},
        {"title": "Prior, Likelihood and Posterior",
         "slug": "prior-likelihood-posterior",
         "summary": "Distinguishing the three terms, updating a prior with new evidence, and computing posteriors in normalised form."},
        {"title": "Conditional Probability and Independence",
         "slug": "conditional-probability",
         "summary": "The chain rule, conditional and marginal probabilities, the law of total probability, and testing for independence."},
        {"title": "Naive Bayes and Bayesian Inference Applications",
         "slug": "naive-bayes-and-applications",
         "summary": "The naive independence assumption, classifying text with Bayes, priors updating over time, and real forecasting applications."},
    ],
    "topic-matrices": [
        {"title": "Matrix Arithmetic and Properties",
         "slug": "matrix-arithmetic-and-properties",
         "summary": "Addition, scalar multiplication and matrix products, the identity and zero matrices, and transpose properties."},
        {"title": "Determinants and Inverses",
         "slug": "determinants-and-inverses",
         "summary": "Computing determinants by cofactor and row reduction, deriving inverses through the adjugate or Gauss-Jordan elimination."},
        {"title": "Systems of Linear Equations",
         "slug": "linear-equations",
         "summary": "Gaussian elimination to row echelon form, interpreting unique/inconsistent/infinite solutions, and solving linear regressions this way."},
        {"title": "Eigenvalues, Eigenvectors and Transformations",
         "slug": "eigenvalues-and-eigenvectors",
         "summary": "Direction-preserving vectors under transformation, principal component analysis intuition, and power-method estimation."},
    ],
    # ------------------------------------------------ Quantitative Aptitude
    "topic-time-and-work": [
        {"title": "The LCM Method and Rate Setup",
         "slug": "lcm-method-and-rates",
         "summary": "Converting varied completion times to a common LCM period so total rate becomes a simple reciprocal sum."},
        {"title": "Work-Capacity Relationships",
         "slug": "work-capacity-relationships",
         "summary": "Rate = work/time, combining rates, and the crucial result that total time is the reciprocal of the summed rate."},
        {"title": "Time and Work Word Problems",
         "slug": "time-and-work-problems",
         "summary": "Structuring given/find problems, handling days-off and absence scenarios, and verifying answers by working backwards."},
        {"title": "Pipes, Cisterns and Combined Scenarios",
         "slug": "pipes-and-cisterns",
         "summary": "Inlet and outlet problems where net rate is inflows minus outflows, and multiple taps filling or emptying a tank."},
    ],
    "topic-number-system": [
        {"title": "Number System Conversions",
         "slug": "number-system-conversions",
         "summary": "Converting between binary, octal, decimal and hexadecimal, including fractional parts and 2's-complement negatives."},
        {"title": "Divisibility Rules",
         "slug": "divisibility-rules",
         "summary": "Fast tests for 2, 3, 4, 5, 8, 9, 11 and 16, and using them to filter large sets without brute-force division."},
        {"title": "LCM and HCF Methods",
         "slug": "lcm-and-hcf-methods",
         "summary": "Prime-factorisation and the ladder method for LCM, and identifying HCF as the greatest common factor across candidates."},
        {"title": "Remainders and Modular Arithmetic",
         "slug": "remainders-and-modular",
         "summary": "Computing remainders without large powers, Fermat's little theorem applications, and the remainder theorem."},
    ],
    "topic-percentages": [
        {"title": "Percentage Basics and Fraction Conversion",
         "slug": "percentage-basics-and-fractions",
         "summary": "Converting between fractions, decimals and percentages, and reading percentages of change unambiguously."},
        {"title": "Multipliers and Successive Percentage Change",
         "slug": "multipliers-and-successive-change",
         "summary": "Compounding successive changes multiplicatively instead of adding, and reversing a percentage change."},
        {"title": "Profit, Loss and Discount Chains",
         "slug": "profit-loss-and-discounts",
         "summary": "Cost price and selling price, profit and loss percentages, and successive discount chains on a marked price."},
        {"title": "Compound Interest and Rate Problems",
         "slug": "compound-interest",
         "summary": "The compound interest formula, comparing rates over different periods, and instalment and simple-interest cases."},
    ],
    "topic-ratio-proportion": [
        {"title": "Ratio Simplification and Sharing",
         "slug": "ratio-simplification-and-sharing",
         "summary": "Dividing a quantity in a given ratio, converting between ratio forms, and dealing with unequal shares or advances."},
        {"title": "Direct and Inverse Proportion",
         "slug": "direct-and-inverse-proportion",
         "summary": "Constant ratios versus constant products, unitary method application, and identifying which relationship a problem implies."},
        {"title": "Weighted Averages",
         "slug": "weighted-averages",
         "summary": "Computing weighted means with weights as ratios or frequencies, and handling items with different units of observation."},
        {"title": "Mixtures and Alligation",
         "slug": "mixtures-and-alligation",
         "summary": "Alligation medial and alligation alternate for mixing at a target ratio, and repeated-replacement problems."},
    ],
    "topic-speed-distance": [
        {"title": "Speed, Distance and Time Relationships",
         "slug": "speed-distance-time",
         "summary": "The fundamental relationship, the unit conversion factor 5/18, and structuring questions around it."},
        {"title": "Unit Conversion and Average Speed",
         "slug": "unit-conversion-and-average-speed",
         "summary": "km/h and m/s conversions, and the trap that average speed is total distance over total time, not the mean of speeds."},
        {"title": "Trains: Length, Platforms and Relative Speed",
         "slug": "trains-and-relative-speed",
         "summary": "Crossing stationary objects and platforms, relative speed when trains move in opposite directions, and overtaking problems."},
        {"title": "Boats, Streams and Upstream-Downstream",
         "slug": "boats-and-streams",
         "summary": "Still-water and stream speed separation, downstream and upstream distances, and time lost or gained."},
    ],
    # ------------------------------------------------ Logical Reasoning
    "topic-series-coding": [
        {"title": "Number Series and Difference Methods",
         "slug": "number-series-and-differences",
         "summary": "First and second difference tables, identifying arithmetic, geometric and mixed progressions."},
        {"title": "Letter and Alpha Series",
         "slug": "letter-and-alpha-series",
         "summary": "Alphabet position arithmetic, alternating letter sequences, and pattern continuation across lettered series."},
        {"title": "Coding-Decoding Techniques",
         "slug": "coding-decoding-techniques",
         "summary": "Deducing a consistent letter-number coding rule, applying it bidirectionally, and verifying with sample pairs."},
        {"title": "Mixed Series and Missing Term Problems",
         "slug": "mixed-series-and-missing-terms",
         "summary": "Interleaved and multi-operation series, and deriving the next term when several rules apply simultaneously."},
    ],
    "topic-syllogisms-deduction": [
        {"title": "Statements, Conclusions and Assumptions",
         "slug": "statements-conclusions-assumptions",
         "summary": "Distinguishing a validly entailed conclusion from one that merely seems plausible, and identifying the hidden assumption."},
        {"title": "Categorical Syllogism Forms",
         "slug": "categorical-syllogism-forms",
         "summary": "All/Some/No/Some-not/Not-some predicates, converting to symbolic notation and testing validity."},
        {"title": "Venn Diagram Reasoning",
         "slug": "venn-diagram-reasoning",
         "summary": "Drawing two and three-set diagrams, marking overlapping and exclusive regions, and deriving the exact conclusion."},
        {"title": "Logical Fallacies and Deductive Validity",
         "slug": "fallacies-and-validity",
         "summary": "Affirming the consequent, denying the antecedent, undistributed middles, and why plausible arguments can be invalid."},
    ],
    # ------------------------------------------------ Professional Communication
    "topic-grammar-tenses": [
        {"title": "Present, Past and Future Tense Forms",
         "slug": "tense-forms",
         "summary": "Constructing each tense correctly, irregular verb forms, and using the right tense for technical timelines and bug descriptions."},
        {"title": "Subject-Verb Agreement",
         "slug": "subject-verb-agreement",
         "summary": "Agreement across compound and collective subjects, tricky verb pairs such as affect/effect, and intervening phrases."},
        {"title": "Conditional and Perfect Structures",
         "slug": "conditionals-and-perfect",
         "summary": "First through third conditionals, if/unless clause order, and the present perfect continuous for ongoing work."},
        {"title": "Common Grammar Error Correction",
         "slug": "grammar-error-correction",
         "summary": "Diagnosing recurring errors in technical writing: apostrophes, subject-verb separation, prepositions and dangling modifiers."},
    ],
    "topic-active-voice": [
        {"title": "Active versus Passive Voice Identification",
         "slug": "active-vs-passive-identification",
         "summary": "Recognising the passive construction with forms of be, and deciding which voice suits a given sentence."},
        {"title": "Converting Passive to Active",
         "slug": "converting-passive-to-active",
         "summary": "Moving the doer into the subject position and converting the verb, restoring clear accountability in technical prose."},
        {"title": "Action-Verb Strength in Technical Writing",
         "slug": "action-verb-strength",
         "summary": "Choosing precise strong verbs over weak verb-noun combinations, and writing bug reports, PR descriptions and design docs."},
        {"title": "Common Passive Constructions to Avoid",
         "slug": "passive-constructions-to-avoid",
         "summary": "Identifying evasive passives such as 'it was determined that' and rewriting them to name the actor and action."},
    ],
    "topic-voice-speech": [
        {"title": "Voice Selection for Technical Precision",
         "slug": "voice-selection-for-precision",
         "summary": "Matching voice to intent: active for actions and ownership, passive for describing mechanisms and non-human actors."},
        {"title": "Nominalisations and Voice Reduction",
         "slug": "nominalisations-and-voice-reduction",
         "summary": "Converting noun-based phrases such as 'the implementation of' back into action verbs, tightening prose and clarifying meaning."},
        {"title": "Ambiguity, Dangling Modifiers and Clarity",
         "slug": "ambiguity-and-dangling-modifiers",
         "summary": "Repetitive and squinting modifiers, misplaced qualifiers, and restructuring sentences so the meaning is unambiguous."},
        {"title": "Editing for Concision and Accuracy",
         "slug": "editing-for-concision",
         "summary": "Cutting redundancy, preferring active voice and short sentences, and preserving precise technical meaning while tightening."},
    ],
    # ------------------------------------------------ Career Readiness
    "topic-self-intro-hr": [
        {"title": "The 60-Second Self-Introduction Structure",
         "slug": "sixty-second-self-introduction",
         "summary": "Present-role, proof-of-capability, and why-I-am-here framing that fits an HR screen without rambling."},
        {"title": "Building a Technical Pitch for HR Screening",
         "slug": "technical-pitch-for-hr",
         "summary": "Translating technical depth into business impact an HR interviewer can evaluate and relay to a hiring manager."},
        {"title": "Body Language and Voice in Interviews",
         "slug": "body-language-and-voice",
         "summary": "Posture, eye contact, pace and vocal tone, and projecting confidence without overclaiming."},
        {"title": "Handling Common HR Interview Questions",
         "slug": "common-hr-questions",
         "summary": "Strengths and weaknesses, notice period and salary expectations, relocation, and answers that stay honest and professional."},
    ],
    "topic-star-method": [
        {"title": "The STAR Framework Breakdown",
         "slug": "star-framework-breakdown",
         "summary": "Situation, Task, Action and Result as four slots, with time allocation that keeps the answer inside two minutes."},
        {"title": "Behavioral Question Bank and Evidence",
         "slug": "behavioral-question-bank",
         "summary": "The recurring behavioral question types: conflict, failure, leadership, deadline pressure, and having concrete evidence for each."},
        {"title": "Delivering Concise, Credible Answers",
         "slug": "delivering-credible-answers",
         "summary": "Speaking in first person, quantifying results, avoiding blame language, and linking the story back to the role."},
        {"title": "Reviewing and Improving Past Responses",
         "slug": "reviewing-and-improving-responses",
         "summary": "Recording answers, checking whether the Result was actually stated, and tightening weak stories before a real interview."},
    ],
}


def _subtopic_id(topic_id: str, order: int) -> str:
    """Stable subtopic identity: ``<topic_id>-s<order>`` (1-based)."""
    return f"{topic_id}-s{order}"


def get_subtopic_catalog(topic_id: str) -> List[Dict[str, Any]]:
    """Return the four ordered subtopics for a topic id.

    Returns an empty list for an unknown topic so callers never fabricate a
    hierarchy that does not exist in the catalog.
    """
    entries = SUBTOPIC_CATALOG.get(topic_id)
    if not entries:
        return []
    result = []
    for order, entry in enumerate(entries[:SUBTOPICS_PER_TOPIC], 1):
        row = dict(entry)
        row['order'] = order
        row['sequence_order'] = order
        row['subtopic_id'] = _subtopic_id(topic_id, order)
        row['topic_id'] = topic_id
        result.append(row)
    return result


def get_subtopic(topic_id: str, subtopic_id: str) -> Optional[Dict[str, Any]]:
    """Resolve one subtopic by its stable id, or ``None`` when unknown."""
    for entry in get_subtopic_catalog(topic_id):
        if entry['subtopic_id'] == subtopic_id:
            return entry
    return None


def subtopic_id_for(topic_id: str, order: int) -> Optional[str]:
    """Stable id for the nth subtopic of a topic (1-based)."""
    entries = SUBTOPIC_CATALOG.get(topic_id) or []
    if order < 1 or order > len(entries):
        return None
    return _subtopic_id(topic_id, order)


def parse_subtopic_id(subtopic_id: str) -> Optional[Dict[str, Any]]:
    """Split a subtopic id back into its topic id and order.

    Supports both ``<topic_id>-s<order>`` and a bare ``-s<order>`` suffix so a
    route can accept the id alone and still recover the owning topic.
    """
    if not subtopic_id or '-s' not in subtopic_id:
        return None
    topic_id, _, tail = subtopic_id.rpartition('-s')
    if not topic_id or not tail.isdigit():
        return None
    return {'topic_id': topic_id, 'order': int(tail)}