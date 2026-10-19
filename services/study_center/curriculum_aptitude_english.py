"""
Comprehensive Aptitude & English Curriculum Expansion for ResumeAI Universal Study Center.
Provides complete 10-step pedagogical structures across:
1. Quantitative Aptitude:
   - Number System, LCM & HCF
   - Ratio & Proportion, Averages
   - Time, Speed & Distance, Trains & Boats
   - Simple & Compound Interest
   - Permutations, Combinations & Probability
   - Data Interpretation & Statistical Charts
2. Logical Reasoning:
   - Series Completion & Coding-Decoding
   - Blood Relations & Direction Sense
   - Syllogisms & Deductive Reasoning
   - Seating Arrangements & Puzzles
3. Technical & Interview English:
   - Tenses & Subject-Verb Agreement
   - Active/Passive Voice & Reported Speech
   - Error Spotting & Sentence Correction
   - Contextual Vocabulary & Professional Idioms
   - Reading Comprehension & Analytical Inference
   - Professional Self-Introduction & HR Technical Pitch
   - Technical Email Writing & Engineering Communication
"""

from typing import List, Dict, Any

APTITUDE_ENGLISH_EXPANSION: List[Dict[str, Any]] = [
    # =========================================================================
    # A. QUANTITATIVE APTITUDE & LOGICAL REASONING
    # =========================================================================
    {
        "course_id": "course-aptitude",
        "subject": {
            "id": "subj-quant-foundations",
            "title": "Quantitative Foundations & Advanced Arithmetic",
            "description": "Essential mathematical reasoning, number properties, algebra, rate calculations, and analytical data interpretation.",
            "icon": "fas fa-calculator",
            "order_index": 3,
            "modules": [
                {
                    "id": "mod-number-theory",
                    "title": "Number Systems & Ratios",
                    "description": "Divisibility rules, LCM/HCF, ratios, mixtures, and interest calculations.",
                    "order_index": 1,
                    "topics": [
                        {
                            "id": "topic-number-system",
                            "slug": "number-system-lcm-hcf-simplification",
                            "title": "Number Systems, Divisibility, LCM & HCF",
                            "summary": "Master prime factorization, modular arithmetic shortcuts, divisibility rules (2 through 13), and rapid LCM/HCF calculation techniques.",
                            "est_minutes": 20,
                            "difficulty": "Beginner",
                            "visual_type": "lcm_ladder",
                            "visual_data": """   2 | 24,  36,  60
   2 | 12,  18,  30
   3 |  6,   9,  15
     |  2,   3,   5
HCF = 2 × 2 × 3 = 12
LCM = 12 × 2 × 3 × 5 = 360""",
                            "content": {
                                "what_is_it": "The Number System governs the classifications (integers, rational, irrational, prime), place values, and fundamental divisibility rules of real numbers. LCM (Lowest Common Multiple) is the smallest positive integer divisible by all given numbers; HCF (Highest Common Factor) is the greatest common divisor.",
                                "why_it_matters": "Number system questions are mandatory gatekeepers in placement screening tests (TCS, Infosys, Cognizant, Amazon, Google). In software engineering, modular arithmetic underpins cryptographic hashing (SHA-256), hash table bucket distribution, and ring buffer wrap-around logic.",
                                "explanations": {
                                    "beginner": {
                                        "summary": "Fast divisibility shortcuts without full division.",
                                        "explanation": "Divisibility rules allow instant evaluation:\n- By 3: Sum of digits is divisible by 3.\n- By 4: Last two digits form a number divisible by 4.\n- By 8: Last three digits form a number divisible by 8.\n- By 9: Sum of digits is divisible by 9.\n- By 11: Alternating sum of digits difference is 0 or multiple of 11.\n\nProduct Rule: For any two numbers A and B, A × B = LCM(A, B) × HCF(A, B).",
                                        "analogy": "Finding common meeting times: two blinking LEDs flashing every 4s and 6s will flash together at LCM(4, 6) = 12s.",
                                        "example_code_or_text": "def gcd(a, b):\n    while b:\n        a, b = b, a % b\n    return a\ndef lcm(a, b):\n    return (a * b) // gcd(a, b)",
                                        "edge_cases": ["Product rule A × B = LCM × HCF only holds strictly for 2 numbers, not 3+ numbers."]
                                    },
                                    "intermediate": {
                                        "summary": "Co-primes, remainder theorems, and unit digit cycles.",
                                        "explanation": "Unit digit patterns repeat in cycles of 4 for powers (e.g. 2^1=2, 2^2=4, 2^3=8, 2^4=16, 2^5=32 -> cycle [2,4,8,6]). To find the unit digit of 7^105: 105 % 4 = 1, so unit digit is 7^1 = 7.",
                                        "analogy": "A circular 4-position clock where hands return to the start every 4 clicks.",
                                        "example_code_or_text": "remainder = (17 ** 45) % 10  # Cycle of 7 is [7, 9, 3, 1]",
                                        "edge_cases": ["Negative remainders in modular arithmetic"]
                                    }
                                },
                                "worked_example": {
                                    "problem": "Find the least number which when divided by 12, 15, and 20 leaves a remainder of 4 in each case.",
                                    "steps": [
                                        "Step 1: Calculate LCM(12, 15, 20). Prime factors: 12 = 2² × 3, 15 = 3 × 5, 20 = 2² × 5.",
                                        "Step 2: Highest power of each prime = 2² × 3 × 5 = 60.",
                                        "Step 3: Since remainder must be 4 in every case, add remainder to LCM.",
                                        "Step 4: Desired number = LCM + remainder = 60 + 4 = 64."
                                    ]
                                },
                                "try_it_yourself": {
                                    "prompt": "Two numbers have an HCF of 16 and their product is 3072. What is their LCM?",
                                    "hint": "Use the formula: Product of numbers = LCM × HCF.",
                                    "solution": "LCM = Product / HCF = 3072 / 16 = 192."
                                },
                                "key_takeaways": [
                                    "Product of two numbers = LCM × HCF.",
                                    "Divisibility by 11: (Sum of odd-position digits) - (Sum of even-position digits) must be 0 or divisible by 11.",
                                    "Power unit digits repeat with periodicity at most 4."
                                ]
                            },
                            "knowledge_checks": [
                                {
                                    "id": "kc-num-1",
                                    "question": "If HCF(a, b) = 15 and a × b = 1800, what is LCM(a, b)?",
                                    "options": ["120", "150", "90", "240"],
                                    "correct_index": 0,
                                    "explanation": "LCM = (a × b) / HCF = 1800 / 15 = 120.",
                                    "concept_tested": "LCM and HCF Product Theorem",
                                    "order_index": 1
                                },
                                {
                                    "id": "kc-num-2",
                                    "question": "What is the unit digit of 3^42?",
                                    "options": ["1", "3", "7", "9"],
                                    "correct_index": 3,
                                    "explanation": "The cyclicity of 3 is 4 ([3, 9, 7, 1]). 42 % 4 = 2. Therefore, unit digit is 3^2 = 9.",
                                    "concept_tested": "Cyclicity and Unit Digits",
                                    "order_index": 2
                                }
                            ]
                        },
                        {
                            "id": "topic-ratio-proportion",
                            "slug": "ratio-proportion-averages-mixtures",
                            "title": "Ratio, Proportion, Averages & Mixtures",
                            "summary": "Master compound ratios, direct and inverse proportion, weighted averages, and alligation cross-diagrams for replacement problems.",
                            "est_minutes": 20,
                            "difficulty": "Intermediate",
                            "visual_type": "alligation_cross",
                            "visual_data": """Cheaper Price (c)               Dearer Price (d)
           \\                     /
            \\                   /
             Mean Price (m)
            /                   \\
           /                     \\
      (d - m)         :         (m - c)  <-- Ratio of quantities""",
                            "content": {
                                "what_is_it": "Ratio compares two quantities of the same kind by division (a:b). An average is the central balance point (sum / count). Alligation is a rapid visual rule for determining the ratio in which two ingredients of given prices must be mixed to produce a mixture of a desired mean price.",
                                "why_it_matters": "Averages and weighted ratios measure real-world performance, team velocity, and portfolio allocation. The rule of alligation cuts solution times from 3 minutes of simultaneous equations to 15 seconds.",
                                "explanations": {
                                    "beginner": {
                                        "summary": "Direct vs inverse ratios and the cross-multiplication method.",
                                        "explanation": "If a:b = 2:3 and b:c = 4:5, combine them by equalizing b: a:b = 8:12, b:c = 12:15, so a:b:c = 8:12:15.\nWeighted Average formula: Average = (n1 × x1 + n2 × x2) / (n1 + n2).",
                                        "analogy": "Mixing warm and cold water: the final temperature is a weighted average based on the volume of each.",
                                        "example_code_or_text": "ratio_a, ratio_b = 8, 15\ntotal_parts = ratio_a + ratio_b",
                                        "edge_cases": ["Assuming arithmetic mean equals weighted mean when sample sizes differ"]
                                    }
                                },
                                "worked_example": {
                                    "problem": "In what ratio must rice at $60/kg be mixed with rice at $75/kg so that the mixture is worth $65/kg?",
                                    "steps": [
                                        "Step 1: Cheaper = 60, Dearer = 75, Mean = 65.",
                                        "Step 2: (Dearer - Mean) = 75 - 65 = 10.",
                                        "Step 3: (Mean - Cheaper) = 65 - 60 = 5.",
                                        "Step 4: Ratio of Cheaper to Dearer = 10 : 5 = 2 : 1."
                                    ]
                                },
                                "try_it_yourself": {
                                    "prompt": "If A:B = 3:4 and B:C = 8:9, find A:C.",
                                    "hint": "Multiply the fractions: (A/B) × (B/C) = A/C.",
                                    "solution": "(3/4) × (8/9) = 24/36 = 2/3 (or 2:3)."
                                },
                                "key_takeaways": [
                                    "A:C = (A/B) × (B/C).",
                                    "Alligation cross ratio: (Dearer - Mean) : (Mean - Cheaper).",
                                    "If average of N numbers is A, and one number X is added making new average A', new number X = A' + N(A' - A)."
                                ]
                            },
                            "knowledge_checks": [
                                {
                                    "id": "kc-ratio-1",
                                    "question": "If A:B = 2:3 and B:C = 5:6, what is A:B:C?",
                                    "options": ["10:15:18", "2:5:6", "10:12:18", "4:15:18"],
                                    "correct_index": 0,
                                    "explanation": "Multiply first ratio by 5 (10:15) and second by 3 (15:18) -> 10:15:18.",
                                    "concept_tested": "Compound Ratio Unification",
                                    "order_index": 1
                                }
                            ]
                        },
                        {
                            "id": "topic-speed-distance",
                            "slug": "time-speed-distance-trains-boats",
                            "title": "Time, Speed & Distance, Trains & Relative Speed",
                            "summary": "Master relative velocity, unit conversions (km/h to m/s), trains crossing poles vs platforms, and upstream/downstream boat calculations.",
                            "est_minutes": 25,
                            "difficulty": "Intermediate",
                            "visual_type": "relative_speed",
                            "visual_data": """Same Direction:      Speed = |S1 - S2|  (Overtaking takes longer)
Opposite Direction:  Speed = S1 + S2    (Approaching takes shorter)
Downstream:          Boat Speed + Stream Speed (B + S)
Upstream:            Boat Speed - Stream Speed (B - S)""",
                            "content": {
                                "what_is_it": "Distance = Speed × Time. Relative speed is the rate at which distance decreases or increases between two moving bodies. Trains crossing objects with length require covering (Train Length + Object Length).",
                                "why_it_matters": "Relative speed models latency, packet transmission windows, and rendezvous scheduling in distributed networks.",
                                "explanations": {
                                    "beginner": {
                                        "summary": "Speed conversions and relative motion fundamentals.",
                                        "explanation": "Conversion shortcut:\n- km/h to m/s: Multiply by 5/18.\n- m/s to km/h: Multiply by 18/5.\n\nRelative Speed Rules:\n- Moving in opposite directions: Relative Speed = S1 + S2.\n- Moving in same direction: Relative Speed = |S1 - S2|.",
                                        "analogy": "Passing oncoming traffic feels twice as fast as driving past trees because relative speeds add.",
                                        "example_code_or_text": "speed_ms = speed_kmh * (5 / 18)",
                                        "edge_cases": ["Forgetting that crossing a platform requires covering Train Length + Platform Length, whereas crossing a pole only requires Train Length."]
                                    }
                                },
                                "worked_example": {
                                    "problem": "A 180m train running at 54 km/h crosses a 120m platform. How much time does it take?",
                                    "steps": [
                                        "Step 1: Convert speed: 54 × (5/18) = 15 m/s.",
                                        "Step 2: Total distance = Train Length + Platform Length = 180 + 120 = 300 m.",
                                        "Step 3: Time = Distance / Speed = 300 / 15 = 20 seconds."
                                    ]
                                },
                                "try_it_yourself": {
                                    "prompt": "A boat travels 24 km downstream in 2 hours and upstream in 4 hours. What is the boat's speed in still water?",
                                    "hint": "Downstream speed = 24/2 = 12 km/h. Upstream speed = 24/4 = 6 km/h. Boat speed in still water = (Downstream + Upstream) / 2.",
                                    "solution": "(12 + 6) / 2 = 9 km/h."
                                },
                                "key_takeaways": [
                                    "km/h × (5/18) = m/s.",
                                    "Opposite directions: Add speeds. Same direction: Subtract speeds.",
                                    "Still water speed = (Downstream + Upstream) / 2."
                                ]
                            },
                            "knowledge_checks": [
                                {
                                    "id": "kc-speed-1",
                                    "question": "A train passes a telegraph post in 8 seconds. If speed is 72 km/h, what is the length of the train?",
                                    "options": ["160 m", "180 m", "200 m", "140 m"],
                                    "correct_index": 0,
                                    "explanation": "Speed = 72 × (5/18) = 20 m/s. Length = Speed × Time = 20 × 8 = 160 m.",
                                    "concept_tested": "Train Crossing Fixed Point",
                                    "order_index": 1
                                }
                            ]
                        }
                    ]
                },
                {
                    "id": "mod-logical-deductions",
                    "title": "Logical Reasoning & Deductive Logic",
                    "description": "Coding-decoding, blood relations, direction tests, syllogisms, and seating puzzles.",
                    "order_index": 2,
                    "topics": [
                        {
                            "id": "topic-series-coding",
                            "slug": "series-completion-and-coding-decoding",
                            "title": "Number & Letter Series, Coding-Decoding",
                            "summary": "Crack numeric patterns (geometric, prime, alternating, double difference) and alphabetic shift cipher keys.",
                            "est_minutes": 20,
                            "difficulty": "Beginner",
                            "visual_type": "alphabet_matrix",
                            "visual_data": """A  B  C  D  E  F  G  H  I  J  K  L  M
1  2  3  4  5  6  7  8  9 10 11 12 13
Z  Y  X  W  V  U  T  S  R  Q  P  O  N
26 25 24 23 22 21 20 19 18 17 16 15 14 (Opposite Letter Pairs: Sum = 27)""",
                            "content": {
                                "what_is_it": "Series completion tests recognition of arithmetic progression, polynomial differences, squares/cubes, and letter positioning. Coding-decoding evaluates rule extraction from transformed strings.",
                                "why_it_matters": "Directly evaluates pattern recognition and debugging skill. In programming, recognizing sequences translates to loop termination logic, dynamic programming transitions, and parser design.",
                                "explanations": {
                                    "beginner": {
                                        "summary": "EJOTY rule and double differences.",
                                        "explanation": "Remember EJOTY positions: E=5, J=10, O=15, T=20, Y=25. Opposite letter pairs always sum to 27 (A[1] + Z[26] = 27; B[2] + Y[25] = 27).\nDouble difference method: If primary differences don't yield an obvious pattern, find the difference between the differences.",
                                        "analogy": "Reverse engineering an obfuscated function to discover the underlying mathematical formula.",
                                        "example_code_or_text": "# EJOTY reference:\n# E:5, J:10, O:15, T:20, Y:25",
                                        "edge_cases": ["Alternating two independent interleaved series into one list"]
                                    }
                                },
                                "worked_example": {
                                    "problem": "Find next in sequence: 2, 6, 12, 20, 30, ?",
                                    "steps": [
                                        "Step 1: Differences: 6 - 2 = 4, 12 - 6 = 6, 20 - 12 = 8, 30 - 20 = 10.",
                                        "Step 2: Differences are consecutive even numbers: 4, 6, 8, 10, ...",
                                        "Step 3: Next difference must be 12.",
                                        "Step 4: Next number = 30 + 12 = 42. (Also n² + n: 1²+1, 2²+2, 3²+3, 4²+4, 5²+5, 6²+6=42)."
                                    ]
                                },
                                "try_it_yourself": {
                                    "prompt": "If 'TECH' is coded as 'VGEJ', how is 'CODE' coded?",
                                    "hint": "Examine shifts: T(+2)=V, E(+2)=G, C(+2)=E, H(+2)=J.",
                                    "solution": "C(+2)=E, O(+2)=Q, D(+2)=F, E(+2)=G -> 'EQFG'."
                                },
                                "key_takeaways": [
                                    "Opposite letters sum to 27.",
                                    "Examine double differences when single differences are non-uniform.",
                                    "Check for interleaved alternating series."
                                ]
                            },
                            "knowledge_checks": [
                                {
                                    "id": "kc-series-1",
                                    "question": "What is the next number in: 3, 5, 9, 17, 33, ?",
                                    "options": ["65", "64", "49", "51"],
                                    "correct_index": 0,
                                    "explanation": "Differences are powers of 2: +2, +4, +8, +16, so next is +32 -> 33 + 32 = 65.",
                                    "concept_tested": "Geometric Difference Series",
                                    "order_index": 1
                                }
                            ]
                        },
                        {
                            "id": "topic-syllogisms-deduction",
                            "slug": "syllogisms-and-deductive-logic",
                            "title": "Syllogisms & Deductive Reasoning",
                            "summary": "Master Venn diagram logic, universal and particular statements, and 'Either Or' complement pairs for campus placements.",
                            "est_minutes": 20,
                            "difficulty": "Intermediate",
                            "visual_type": "venn_diagram",
                            "visual_data": """Statement: All Apples are Fruits. Some Fruits are Sweet.
       ┌────────────────────────┐
       │         Fruits         │
       │   ┌────────┐           │
       │   │ Apples │     ┌─────┴──────┐
       │   └────────┘     │   Sweet    │
       │                  └─────┬──────┘
       └────────────────────────┘""",
                            "content": {
                                "what_is_it": "Syllogisms test formal deductive logic: given two or more premises assumed true, deduce which conclusions strictly and inevitably follow. Statements are Universal Affirmative (All A are B), Universal Negative (No A is B), Particular Affirmative (Some A are B), or Particular Negative (Some A are not B).",
                                "why_it_matters": "Directly mirrors Boolean logic, predicate calculus, database relational algebra, and formal verification in software systems.",
                                "explanations": {
                                    "beginner": {
                                        "summary": "Venn diagrams and strict deductive certainty.",
                                        "explanation": "Rule 1: If statements are positive, a negative conclusion can never follow directly.\nRule 2: 'Some' means at least one, and does not automatically imply 'Some are NOT'.\nRule 3: A conclusion is valid ONLY if it holds true in EVERY possible Venn diagram interpretation.",
                                        "analogy": "SQL query filters: WHERE clause must guarantee results across all possible database row variations.",
                                        "example_code_or_text": "# Boolean equivalent:\n# All A are B => A <= B",
                                        "edge_cases": ["Assuming real-world knowledge overrides the stated premises (e.g. 'All dogs are birds')"]
                                    }
                                },
                                "worked_example": {
                                    "problem": "Statements: (1) All cats are pets. (2) All pets are animals. Conclusion: (I) All cats are animals. (II) Some animals are cats.",
                                    "steps": [
                                        "Step 1: Set Cats ⊆ Pets, and Pets ⊆ Animals.",
                                        "Step 2: By transitivity, Cats ⊆ Animals. Conclusion I is valid.",
                                        "Step 3: Since Cats ⊆ Animals and Cats is non-empty, Some animals are cats. Conclusion II is valid.",
                                        "Step 4: Both conclusions I and II follow."
                                    ]
                                },
                                "try_it_yourself": {
                                    "prompt": "Statements: Some pens are books. All books are papers. Can we definitely conclude that 'Some pens are papers'?",
                                    "hint": "Overlap pens with books. Since all books are papers, that overlapping section must also be papers.",
                                    "solution": "Yes! The intersection between Pens and Books is inside Papers, so Some pens are definitely papers."
                                },
                                "key_takeaways": [
                                    "Conclusions must hold in ALL possible diagrams, not just one.",
                                    "All A are B does NOT mean All B are A.",
                                    "Some + No forms a complementary 'Either / Or' pair."
                                ]
                            },
                            "knowledge_checks": [
                                {
                                    "id": "kc-syl-1",
                                    "question": "Statements: All cars are vehicles. No vehicle is a boat. Can a car ever be a boat?",
                                    "options": ["Never", "Always", "Sometimes", "Only when amphibious"],
                                    "correct_index": 0,
                                    "explanation": "Since all cars are vehicles and no vehicle is a boat, cars and boats are completely disjoint sets. A car can never be a boat.",
                                    "concept_tested": "Disjoint Venn Sets",
                                    "order_index": 1
                                }
                            ]
                        }
                    ]
                }
            ]
        }
    },

    # =========================================================================
    # B. TECHNICAL & INTERVIEW ENGLISH CURRICULUM
    # =========================================================================
    {
        "course_id": "course-english",
        "subject": {
            "id": "subj-technical-english",
            "title": "Technical English, Grammar & Communication",
            "description": "Precise grammatical mechanics, active voice writing, sentence correction, and professional verbal confidence.",
            "icon": "fas fa-pen-fancy",
            "order_index": 3,
            "modules": [
                {
                    "id": "mod-grammar-mechanics",
                    "title": "Grammar, Tenses & Syntax",
                    "description": "Subject-verb agreement, active voice, and professional sentence mechanics.",
                    "order_index": 1,
                    "topics": [
                        {
                            "id": "topic-grammar-tenses",
                            "slug": "grammar-tenses-subject-verb-agreement",
                            "title": "Grammar Mastery: Tenses & Subject-Verb Agreement",
                            "summary": "Master singular vs plural subject-verb rules, compound subjects, perfect vs simple past, and modal auxiliaries in technical documentation.",
                            "est_minutes": 20,
                            "difficulty": "Beginner",
                            "visual_type": "grammar_table",
                            "visual_data": """Subject Type             Example                         Verb Rule
Singular Noun            The server                      responds (singular: +s)
Plural Noun              The microservices               respond  (plural: base)
Collective Noun          The engineering team            decides  (treated as singular)
Neither... Nor...        Neither CPU nor GPUs            were     (agrees with nearest)""",
                            "content": {
                                "what_is_it": "Subject-verb agreement requires that a subject and its verb agree in grammatical number (singular subject takes a singular verb; plural subject takes a plural verb). Tense consistency dictates logical alignment across time frames.",
                                "why_it_matters": "Grammar and tense errors in resumes, cover letters, and client emails immediately degrade credibility. ATS resume parsers and hiring managers associate poor syntax with poor technical documentation.",
                                "explanations": {
                                    "beginner": {
                                        "summary": "Core subject-verb rules and avoiding intervening clause traps.",
                                        "explanation": "Trap: Words between subject and verb do not change the subject's number.\nIncorrect: 'The list of open database connections are long.'\nCorrect: 'The list [singular] of open database connections is long.'\n\nPast tense rule for resumes: Past roles MUST use past tense ('Engineered', 'Optimized'); current roles use present tense ('Architect', 'Maintain').",
                                        "analogy": "Matching data types in code: passing a string to a function expecting an integer triggers a type error; mismatched plural subjects and verbs trigger a grammatical type error.",
                                        "example_code_or_text": "# Resume bullet rule:\n# Past Role: 'Implemented OAuth2 authentication pipeline...'\n# Present Role: 'Lead weekly cross-functional architecture reviews...'",
                                        "edge_cases": ["Subjects preceded by 'Each of', 'Either of', 'Neither of' take singular verbs"]
                                    }
                                },
                                "worked_example": {
                                    "problem": "Identify the error in: 'Each of the cluster nodes have an independent memory cache.'",
                                    "steps": [
                                        "Step 1: Identify the true subject. The subject is 'Each', not 'nodes' (which is in the prepositional phrase).",
                                        "Step 2: 'Each' is singular.",
                                        "Step 3: Singular subjects require 'has', not 'have'.",
                                        "Step 4: Correct sentence: 'Each of the cluster nodes has an independent memory cache.'"
                                    ]
                                },
                                "try_it_yourself": {
                                    "prompt": "Which is correct: 'The data pipelines and the API gateway (has / have) been deployed'?",
                                    "hint": "Two subjects connected by 'and' form a compound plural subject.",
                                    "solution": "'have been deployed' (compound plural subject)."
                                },
                                "key_takeaways": [
                                    "Don't let intervening prepositional phrases distract from the true subject.",
                                    "'Each', 'Everyone', 'Neither' are grammatically singular.",
                                    "Always use past tense action verbs for completed resume experiences."
                                ]
                            },
                            "knowledge_checks": [
                                {
                                    "id": "kc-gram-1",
                                    "question": "Choose the correct sentence:",
                                    "options": [
                                        "The quality of the code reviews were subpar.",
                                        "The quality of the code reviews was subpar.",
                                        "The quality of the code reviews are subpar.",
                                        "The quality of the code reviews being subpar."
                                    ],
                                    "correct_index": 1,
                                    "explanation": "The subject is 'The quality' (singular), so the correct verb is 'was'.",
                                    "concept_tested": "Intervening Prepositional Phrase Agreement",
                                    "order_index": 1
                                }
                            ]
                        },
                        {
                            "id": "topic-voice-speech",
                            "slug": "active-passive-voice-and-reported-speech",
                            "title": "Active vs Passive Voice & Technical Precision",
                            "summary": "Convert passive, weak writing into impactful, active voice engineering bullet points and master indirect reporting.",
                            "est_minutes": 20,
                            "difficulty": "Intermediate",
                            "visual_type": "voice_comparison",
                            "visual_data": """Passive (Weak / Wordy):
A 40% reduction in query latency was achieved by the database indexing team.

Active (Powerful / Impactful):
Engineered compound database indexes, slashing query latency by 40%.""",
                            "content": {
                                "what_is_it": "In Active Voice, the subject performs the action (Actor + Verb + Object). In Passive Voice, the subject receives the action (Object + be-verb + Past Participle + by Actor).",
                                "why_it_matters": "Active voice is mandatory for impactful resume bullet points, architecture design docs (RFCs), and incident reports. Active writing is 30% shorter, direct, and clearly establishes engineering ownership.",
                                "explanations": {
                                    "beginner": {
                                        "summary": "Transforming passive sentences into action-oriented statements.",
                                        "explanation": "Passive: 'Docker containers were deployed by me.'\nActive: 'Deployed Docker containers across Kubernetes clusters.'\n\nWhen passive is acceptable: In scientific writing or post-mortems when the actor is unknown or when deliberately focusing on the recipient: 'The server was shut down to prevent data corruption.'",
                                        "analogy": "Direct function calls (Active: user.save()) versus indirect event listening (Passive: user_saved_event was emitted).",
                                        "example_code_or_text": "# Formula for Active Resume Bullet:\n# [Strong Action Verb] + [Specific Technology] + [Measurable Business Outcome]",
                                        "edge_cases": ["Overusing passive 'was responsible for' instead of direct action verbs"]
                                    }
                                },
                                "worked_example": {
                                    "problem": "Convert to active voice: 'A new caching layer was integrated into Redis by our team, which resulted in latency improvements.'",
                                    "steps": [
                                        "Step 1: Identify actor: 'Our team' (or 'I' for individual resume).",
                                        "Step 2: Choose active verb: 'Integrated' or 'Architected'.",
                                        "Step 3: Combine with metrics.",
                                        "Step 4: Active version: 'Architected and integrated a Redis caching layer, significantly reducing database response latency.'"
                                    ]
                                },
                                "try_it_yourself": {
                                    "prompt": "Rewrite: 'Bug fixes were deployed by the DevOps engineer.'",
                                    "hint": "Put the engineer first with an active verb.",
                                    "solution": "'The DevOps engineer deployed bug fixes.'"
                                },
                                "key_takeaways": [
                                    "Active voice = Actor + Action + Outcome.",
                                    "Eliminate 'was responsible for' and 'duties included'.",
                                    "Start every resume bullet with a past-tense power verb."
                                ]
                            },
                            "knowledge_checks": [
                                {
                                    "id": "kc-voice-1",
                                    "question": "Which of the following is in active voice?",
                                    "options": [
                                        "The codebase was refactored by the senior developer.",
                                        "Refactored legacy monolith into microservices, cutting build times by 50%.",
                                        "Build times were cut by 50% through microservice refactoring.",
                                        "Monolith refactoring was conducted across the team."
                                    ],
                                    "correct_index": 1,
                                    "explanation": "Option B starts with an active verb ('Refactored') and establishes direct action and result without passive auxiliary verbs.",
                                    "concept_tested": "Active Voice Identification",
                                    "order_index": 1
                                }
                            ]
                        },
                        {
                            "id": "topic-self-intro-hr",
                            "slug": "self-introduction-and-hr-communication",
                            "title": "Self-Introduction & HR Technical Pitch",
                            "summary": "Structure a compelling 90-second professional self-introduction ('Tell me about yourself') that highlights technical competencies, career direction, and cultural alignment.",
                            "est_minutes": 20,
                            "difficulty": "Beginner",
                            "visual_type": "pitch_structure",
                            "visual_data": """[Present]  Who you are now: Current role, primary technical stack (30s)
   ↓
[Past]     Key past achievements: High-impact projects, tangible metrics (30s)
   ↓
[Future]   Why this company & role: Career direction, value you bring (30s)""",
                            "content": {
                                "what_is_it": "The professional self-introduction (or 'Elevator Pitch') is the opening answer to 'Tell me about yourself' or 'Walk me through your background'. It bridges your educational foundation, engineering strengths, and career aspirations.",
                                "why_it_matters": "First impressions anchor the entire interview. A rambling, unfocused introduction signals disorganization; a crisp, confident 90-second pitch sets a high-competence baseline for subsequent technical rounds.",
                                "explanations": {
                                    "beginner": {
                                        "summary": "The Present-Past-Future 3-act structure.",
                                        "explanation": "1. Present: 'I am a backend engineer specializing in Python and distributed systems...'\n2. Past: 'In my recent project, I designed a real-time event pipeline handling 10k events/sec with Redis...'\n3. Future: 'I'm excited about this opportunity at your company because of your focus on scalable AI infrastructure.'",
                                        "analogy": "A movie trailer: brief, exciting highlights that make the viewer eager to watch the full feature.",
                                        "example_code_or_text": "# 90-Second Script Blueprint:\n# 1. Title + Core Stack\n# 2. Key Quantifiable Achievement\n# 3. Excitement for Target Role",
                                        "edge_cases": ["Reciting your entire resume chronologically from high school onwards"]
                                    }
                                },
                                "worked_example": {
                                    "problem": "Candidate is interviewing for a Full-Stack position. Draft a model 90-second response.",
                                    "steps": [
                                        "Present: 'I am a Full-Stack developer with expertise in React, TypeScript, and Node.js, focused on building accessible, high-performance web applications.'",
                                        "Past: 'Recently, I architected an AI resume evaluation platform that cut client onboarding drop-offs by 24% while maintaining sub-second API response times.'",
                                        "Future: 'I'm particularly drawn to this role because your team is solving large-scale data ingestion challenges, where my background in real-time UI state and API design will deliver immediate value.'"
                                    ]
                                },
                                "try_it_yourself": {
                                    "prompt": "What is the single biggest mistake candidates make in 'Tell me about yourself'?",
                                    "hint": "Think about time and irrelevant biographical details.",
                                    "solution": "Spending too much time on chronological biography (birthplace, school hobbies) instead of professional engineering accomplishments and relevant skills."
                                },
                                "key_takeaways": [
                                    "Keep self-introductions between 60 and 90 seconds.",
                                    "Follow Present -> Past -> Future.",
                                    "Connect your strengths directly to the company's technical domain."
                                ]
                            },
                            "knowledge_checks": [
                                {
                                    "id": "kc-pitch-1",
                                    "question": "What is the recommended duration for an opening interview self-introduction?",
                                    "options": ["15 seconds", "60 to 90 seconds", "5 to 7 minutes", "10 minutes"],
                                    "correct_index": 1,
                                    "explanation": "60 to 90 seconds is optimal. Longer answers turn into monologues and cause interviewer disengagement.",
                                    "concept_tested": "Interview Pitch Duration",
                                    "order_index": 1
                                }
                            ]
                        }
                    ]
                }
            ]
        }
    }
]
