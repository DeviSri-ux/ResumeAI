"""
Aptitude & English Practice Topics and Question Banks for ResumeAI Practice Center.
Provides comprehensive interactive questions across:
1. Number Systems, Divisibility, LCM & HCF
2. Ratio, Proportion, Mixtures & Alligation
3. Time, Speed, Distance, Trains & Boats
4. Series Completion & Coding-Decoding
5. Syllogisms & Deductive Reasoning
6. English Grammar: Tenses & Subject-Verb Agreement
7. Active/Passive Voice & Reported Speech
8. Professional Self-Introduction & HR Interviewing
"""

from typing import List, Dict, Any

APTITUDE_ENGLISH_PRACTICE_TOPICS: List[Dict[str, Any]] = [
    {
        "id": "prac-number-system",
        "study_topic_id": "topic-number-system",
        "domain": "aptitude",
        "title": "Quantitative: Number Systems, Divisibility, LCM & HCF",
        "slug": "number-system-lcm-hcf-simplification",
        "description": "Calculate prime factors, greatest common divisors, least common multiples, and divisibility rules.",
        "icon": "calculator",
        "supported_types": ["multiple_choice", "numerical", "scenario"],
        "revision_summary": {
            "concept": "Product of two positive integers equals the product of their HCF and LCM: A × B = HCF(A,B) × LCM(A,B).",
            "key_rules": [
                "HCF is the largest integer dividing all numbers without remainder.",
                "LCM is the smallest positive integer divisible by all numbers.",
                "Divisibility by 9: sum of digits must be divisible by 9.",
                "Divisibility by 11: difference between sum of odd-positioned and even-positioned digits must be 0 or multiple of 11."
            ],
            "common_mistakes": [
                "Assuming A × B = HCF × LCM holds for 3 or more numbers (it holds strictly for 2 numbers)."
            ]
        },
        "order_index": 20
    },
    {
        "id": "prac-ratio-proportion",
        "study_topic_id": "topic-ratio-proportion",
        "domain": "aptitude",
        "title": "Quantitative: Ratio, Proportion & Mixtures",
        "slug": "ratio-proportion-averages-alligation",
        "description": "Master unit multipliers, compound ratios, weighted averages, and alligation cross-diagrams.",
        "icon": "balance-scale",
        "supported_types": ["multiple_choice", "numerical", "scenario"],
        "revision_summary": {
            "concept": "Ratios describe relative magnitude; multiplying or dividing terms by a constant preserves the ratio.",
            "key_rules": [
                "If A:B = 2:3 and B:C = 4:5, unify B to 12 -> A:B:C = 8:12:15.",
                "Alligation rule: (Cheaper Quantity)/(Dearer Quantity) = (Dearer Price - Mean Price)/(Mean Price - Cheaper Price).",
                "Weighted average: A_w = (w1*x1 + w2*x2)/(w1 + w2)."
            ],
            "common_mistakes": [
                "Adding ratio components directly to raw numbers without a constant scaling factor (k)."
            ]
        },
        "order_index": 21
    },
    {
        "id": "prac-speed-distance",
        "study_topic_id": "topic-speed-distance",
        "domain": "aptitude",
        "title": "Quantitative: Time, Speed, Distance & Trains",
        "slug": "speed-distance-trains-boats",
        "description": "Solve relative speed problems, train bridge crossings, and downstream/upstream river velocities.",
        "icon": "train",
        "supported_types": ["multiple_choice", "numerical", "scenario"],
        "revision_summary": {
            "concept": "Speed = Distance / Time. To convert km/h to m/s, multiply by 5/18. To convert m/s to km/h, multiply by 18/5.",
            "key_rules": [
                "Relative speed (same direction): S1 - S2.",
                "Relative speed (opposite directions): S1 + S2.",
                "Train crossing a platform of length P: Total distance = Train Length + P.",
                "Boats: Downstream = Speed_boat + Speed_stream; Upstream = Speed_boat - Speed_stream."
            ],
            "common_mistakes": [
                "Forgetting to add the train's own length to the platform or tunnel length."
            ]
        },
        "order_index": 22
    },
    {
        "id": "prac-series-coding",
        "study_topic_id": "topic-series-coding",
        "domain": "aptitude",
        "title": "Logical Reasoning: Series & Coding-Decoding",
        "slug": "series-completion-coding-decoding",
        "description": "Analyze alphanumeric progressions, difference patterns, and letter substitution ciphers.",
        "icon": "brain",
        "supported_types": ["multiple_choice", "scenario"],
        "revision_summary": {
            "concept": "Number series follow arithmetic, geometric, alternating, square/cube, or Fibonacci recurrence relations.",
            "key_rules": [
                "First step: compute consecutive differences (first-order differences).",
                "Letter coding: remember EJOTY positions (5, 10, 15, 20, 25).",
                "Reverse alphabet pairings: A-Z, B-Y, C-X (sum of positions is always 27)."
            ],
            "common_mistakes": [
                "Assuming a pattern after only 2 terms without verifying across the remaining terms."
            ]
        },
        "order_index": 23
    },
    {
        "id": "prac-syllogisms-deduction",
        "study_topic_id": "topic-syllogisms-deduction",
        "domain": "aptitude",
        "title": "Logical Reasoning: Syllogisms & Venn Diagrams",
        "slug": "syllogisms-deductive-reasoning",
        "description": "Evaluate formal syllogistic premises, Venn diagram overlays, and affirmative/negative quantifiers.",
        "icon": "project-diagram",
        "supported_types": ["multiple_choice", "scenario"],
        "revision_summary": {
            "concept": "A deductive conclusion is valid if and only if it holds true in every single possible Venn diagram representation.",
            "key_rules": [
                "'All A are B' -> A is a complete subset inside B.",
                "'Some A are B' -> Non-empty intersection between set A and set B.",
                "'No A are B' -> Disjoint sets with zero overlap.",
                "If even ONE valid diagram invalidates a conclusion, the conclusion does not definitely follow."
            ],
            "common_mistakes": [
                "Assuming 'Some A are B' implies 'Some A are NOT B' (in formal logic, 'Some' means at least one, and could mean all)."
            ]
        },
        "order_index": 24
    },
    {
        "id": "prac-grammar-tenses",
        "study_topic_id": "topic-grammar-tenses",
        "domain": "english",
        "title": "Technical English: Tenses & Subject-Verb Agreement",
        "slug": "tenses-subject-verb-agreement",
        "description": "Identify grammatical agreement errors, aspect shifts, and subject-verb concord in technical documentation.",
        "icon": "spell-check",
        "supported_types": ["multiple_choice", "scenario"],
        "revision_summary": {
            "concept": "A singular subject requires a singular verb; a plural subject requires a plural verb, irrespective of intervening phrases.",
            "key_rules": [
                "Words intervening between subject and verb (e.g. 'as well as', 'along with') do not affect subject number.",
                "'Neither... nor' / 'Either... or': verb agrees with the closer subject.",
                "Use Past Simple for completed past actions; use Present Perfect for past actions with current relevance."
            ],
            "common_mistakes": [
                "Matching the verb to the nearest noun in a prepositional phrase instead of the true grammatical subject."
            ]
        },
        "order_index": 25
    },
    {
        "id": "prac-voice-speech",
        "study_topic_id": "topic-voice-speech",
        "domain": "english",
        "title": "Technical English: Active Voice & Reported Speech",
        "slug": "active-passive-voice-reported-speech",
        "description": "Transform passive technical prose into concise active statements and convert direct speech to reported speech.",
        "icon": "bullhorn",
        "supported_types": ["multiple_choice", "scenario"],
        "revision_summary": {
            "concept": "Active voice places the agent performing the action before the verb: [Actor] + [Action] + [Object].",
            "key_rules": [
                "Active voice: 'The caching layer reduced latency by 45%.' (Concise and direct).",
                "Passive voice: 'Latency was reduced by 45% by the caching layer.' (Wordy and weak).",
                "Reported speech: Backshift tenses (Present -> Past, Past -> Past Perfect) when reporting past utterances."
            ],
            "common_mistakes": [
                "Overusing passive voice in resume accomplishment bullet points, obscuring candidate ownership."
            ]
        },
        "order_index": 26
    },
    {
        "id": "prac-self-intro-hr",
        "study_topic_id": "topic-self-intro-hr",
        "domain": "english",
        "title": "Interview English: Self-Introduction & HR Technical Pitch",
        "slug": "self-introduction-hr-interview-pitch",
        "description": "Structure an articulate 90-second technical self-introduction and answer standard HR behavioral questions.",
        "icon": "user-tie",
        "supported_types": ["multiple_choice", "scenario"],
        "revision_summary": {
            "concept": "The 90-second elevator pitch follows: Present Identity -> Key Technical Strengths -> Measurable Project Achievement -> Alignment with Target Role.",
            "key_rules": [
                "Keep Situation short (15-20%) and dedicate the majority of time (50-60%) to your individual Actions.",
                "Quantify results with percentages, throughput, latency, or business impact.",
                "For weakness questions: state a real area, explain your self-awareness, and detail the automated system or habit you adopted to address it."
            ],
            "common_mistakes": [
                "Reciting an entire chronological resume line by line instead of delivering a curated narrative."
            ]
        },
        "order_index": 27
    }
]


APTITUDE_ENGLISH_PRACTICE_QUESTIONS: List[Dict[str, Any]] = [
    # 1. Number Systems
    {
        "id": "q-ns-01",
        "topic_id": "prac-number-system",
        "concept_id": "concept-lcm-hcf-formula",
        "concept_name": "Two-Number HCF-LCM Product Formula",
        "practice_type": "numerical",
        "difficulty": "Beginner",
        "question_text": "The HCF of two numbers is 16 and their product is 3072. What is their LCM?",
        "options": ["192", "184", "172", "204"],
        "correct_answer": 0,
        "explanation": "By the fundamental theorem for two numbers: Product = HCF × LCM. Therefore, LCM = 3072 / 16 = 192.",
        "hints": [
            "Use the relationship Product = HCF × LCM.",
            "Divide 3072 by 16."
        ]
    },
    {
        "id": "q-ns-02",
        "topic_id": "prac-number-system",
        "concept_id": "concept-divisibility-11",
        "concept_name": "Divisibility by 11 Rule",
        "practice_type": "multiple_choice",
        "difficulty": "Intermediate",
        "question_text": "In the number 738A6A, what digit must replace 'A' so that the number is divisible by 11?",
        "options": ["3", "4", "9", "6"],
        "correct_answer": 2,
        "explanation": "Sum of odd-position digits (from left): 7 + 8 + 6 = 21. Sum of even-position digits: 3 + A + A = 3 + 2A. Difference = 21 - (3 + 2A) = 18 - 2A. For divisibility by 11, 18 - 2A must be a multiple of 11 (or 0). Setting 18 - 2A = 0 gives 2A = 18 -> A = 9.",
        "hints": [
            "Calculate (Sum of odd-position digits) - (Sum of even-position digits).",
            "Set the difference equal to 0 or 11."
        ]
    },

    # 2. Ratio & Proportion
    {
        "id": "q-rp-01",
        "topic_id": "prac-ratio-proportion",
        "concept_id": "concept-ratio-unification",
        "concept_name": "Compound Ratio Unification",
        "practice_type": "multiple_choice",
        "difficulty": "Beginner",
        "question_text": "If A : B = 3 : 4 and B : C = 8 : 9, what is the combined ratio A : B : C?",
        "options": ["3 : 8 : 9", "6 : 8 : 9", "3 : 4 : 9", "6 : 4 : 9"],
        "correct_answer": 1,
        "explanation": "To unify the ratio across B, scale the first ratio by 2 so B becomes 8: A : B = 6 : 8. Since B : C is 8 : 9, the unified ratio is 6 : 8 : 9.",
        "hints": [
            "Find the common multiple of the shared term B (4 and 8).",
            "Multiply the first ratio by 2."
        ]
    },
    {
        "id": "q-rp-02",
        "topic_id": "prac-ratio-proportion",
        "concept_id": "concept-alligation-rule",
        "concept_name": "Rule of Alligation",
        "practice_type": "numerical",
        "difficulty": "Intermediate",
        "question_text": "In what ratio must tea worth $60/kg be mixed with tea worth $65/kg so that the mixture is worth $62/kg?",
        "options": ["3 : 2", "2 : 3", "3 : 5", "1 : 2"],
        "correct_answer": 0,
        "explanation": "By the rule of alligation: (Quantity of Cheaper) / (Quantity of Dearer) = (Dearer Price - Mean Price) / (Mean Price - Cheaper Price) = (65 - 62) / (62 - 60) = 3 / 2. Ratio is 3 : 2.",
        "hints": [
            "Use the cross difference: (65 - 62) : (62 - 60).",
            "Difference with dearer on left, difference with cheaper on right."
        ]
    },

    # 3. Speed & Distance
    {
        "id": "q-sd-01",
        "topic_id": "prac-speed-distance",
        "concept_id": "concept-train-platform",
        "concept_name": "Train Crossing Fixed Object with Length",
        "practice_type": "numerical",
        "difficulty": "Intermediate",
        "question_text": "A train 150m long moving at 54 km/h crosses a platform in 20 seconds. What is the length of the platform in meters?",
        "options": ["150m", "180m", "200m", "220m"],
        "correct_answer": 0,
        "explanation": "Convert speed to m/s: 54 × (5/18) = 15 m/s. In 20 seconds, total distance covered = 15 × 20 = 300m. Total distance = Train Length + Platform Length -> 300 = 150 + P -> P = 150m.",
        "hints": [
            "Convert 54 km/h to m/s by multiplying by 5/18.",
            "Total distance covered = Speed × Time = Train Length + Platform Length."
        ]
    },

    # 4. Series & Coding
    {
        "id": "q-sc-01",
        "topic_id": "prac-series-coding",
        "concept_id": "concept-difference-series",
        "concept_name": "Second-Order Difference Progression",
        "practice_type": "multiple_choice",
        "difficulty": "Beginner",
        "question_text": "What is the next number in the sequence: 2, 5, 10, 17, 26, ___?",
        "options": ["35", "37", "39", "41"],
        "correct_answer": 1,
        "explanation": "Compute consecutive differences: 5 - 2 = 3; 10 - 5 = 5; 17 - 10 = 7; 26 - 17 = 9. The differences are consecutive odd numbers (3, 5, 7, 9). The next difference is 11, so 26 + 11 = 37. Alternatively, each term is n² + 1: 1²+1, 2²+1, 3²+1, 4²+1, 5²+1, 6²+1 = 37.",
        "hints": [
            "Look at the differences between adjacent numbers: 3, 5, 7, 9...",
            "Or notice the pattern n² + 1."
        ]
    },

    # 5. Syllogisms
    {
        "id": "q-syl-01",
        "topic_id": "prac-syllogisms-deduction",
        "concept_id": "concept-syllogism-validity",
        "concept_name": "Deductive Syllogism Evaluation",
        "practice_type": "multiple_choice",
        "difficulty": "Intermediate",
        "question_text": "Statements: (1) All software engineers are problem solvers. (2) Some problem solvers are mathematicians. Which conclusion definitely follows?",
        "options": [
            "All software engineers are mathematicians",
            "Some software engineers are mathematicians",
            "Neither conclusion definitely follows",
            "No software engineers are mathematicians"
        ],
        "correct_answer": 2,
        "explanation": "Software engineers are inside the problem-solver circle. Mathematicians intersect with problem solvers, but that intersection does not necessarily overlap with the software engineer subset. Therefore, neither conclusion definitely follows.",
        "hints": [
            "Draw two possible Venn diagrams.",
            "Can mathematicians intersect problem solvers without touching software engineers?"
        ]
    },

    # 6. Grammar & Tenses
    {
        "id": "q-gt-01",
        "topic_id": "prac-grammar-tenses",
        "concept_id": "concept-subject-verb-agreement",
        "concept_name": "Subject-Verb Agreement with Intervening Phrases",
        "practice_type": "multiple_choice",
        "difficulty": "Beginner",
        "question_text": "Choose the grammatically correct sentence for technical documentation:",
        "options": [
            "The cluster of database nodes are experiencing high disk I/O.",
            "The cluster of database nodes is experiencing high disk I/O.",
            "The cluster of database nodes were experiencing high disk I/O currently.",
            "The cluster of database nodes have experienced high disk I/O right now."
        ],
        "correct_answer": 1,
        "explanation": "The grammatical subject is 'The cluster' (singular). The intervening prepositional phrase 'of database nodes' does not alter the singular subject. Therefore, the singular verb 'is' is required.",
        "hints": [
            "Identify the true subject: is it 'cluster' or 'nodes'?",
            "'The cluster' is singular."
        ]
    },

    # 7. Voice & Speech
    {
        "id": "q-vs-01",
        "topic_id": "prac-voice-speech",
        "concept_id": "concept-active-voice-resume",
        "concept_name": "Active Voice in Resume Accomplishments",
        "practice_type": "multiple_choice",
        "difficulty": "Beginner",
        "question_text": "Which bullet point demonstrates superior impact and active voice for an engineering resume?",
        "options": [
            "A 40% reduction in query latency was achieved by me through the introduction of Redis caching.",
            "Architected Redis caching layer, decreasing multi-table query latency by 40% across 50,000 daily requests.",
            "It was decided that Redis caching would be implemented to help improve query response times.",
            "Query latency was helped because Redis was installed on the server nodes."
        ],
        "correct_answer": 1,
        "explanation": "Active voice with strong action verbs ('Architected', 'decreasing') directly attributes ownership and couples the technical implementation to quantified business metrics.",
        "hints": [
            "Look for the bullet point that begins with an active verb and highlights measurable impact.",
            "Avoid passive constructions like 'was achieved by me'."
        ]
    },

    # 8. Self-Intro & HR
    {
        "id": "q-hr-01",
        "topic_id": "prac-self-intro-hr",
        "concept_id": "concept-elevator-pitch-structure",
        "concept_name": "Technical Elevator Pitch Architecture",
        "practice_type": "multiple_choice",
        "difficulty": "Beginner",
        "question_text": "When an interviewer says 'Tell me about yourself', what is the recommended closing of your 90-second response?",
        "options": [
            "Recite your primary school achievements and hobbies",
            "State your salary expectation and ask how many vacation days you get",
            "Connect your core technical expertise to why you are specifically excited to solve problems in this target role",
            "Stop speaking abruptly without concluding"
        ],
        "correct_answer": 2,
        "explanation": "The closing transition bridges your past achievements directly to the prospective employer's current technical challenges and mission.",
        "hints": [
            "How do you tie your background back to the company's needs?",
            "The conclusion should demonstrate alignment with the target position."
        ]
    }
]
