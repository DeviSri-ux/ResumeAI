"""
Aptitude & English Quiz Topics and Diagnostic Question Banks for ResumeAI Quiz Center.
Provides concept-tagged benchmark assessments across:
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

APTITUDE_ENGLISH_QUIZ_TOPICS: List[Dict[str, Any]] = [
    {
        "id": "quiz-number-system",
        "study_topic_id": "topic-number-system",
        "practice_topic_id": "prac-number-system",
        "domain": "Aptitude",
        "title": "Quantitative: Number Systems, Divisibility & HCF/LCM",
        "slug": "number-system-lcm-hcf-simplification",
        "description": "Diagnostic evaluation of prime factorization, modular arithmetic shortcuts, and rapid LCM/HCF calculations.",
        "icon": "fas fa-calculator",
        "course_id": "course-aptitude",
        "subject_id": "subj-quant-foundations",
        "keywords": ["lcm", "hcf", "divisibility", "prime", "modulo", "arithmetic", "quant", "factors"],
        "order_index": 20
    },
    {
        "id": "quiz-ratio-proportion",
        "study_topic_id": "topic-ratio-proportion",
        "practice_topic_id": "prac-ratio-proportion",
        "domain": "Aptitude",
        "title": "Quantitative: Ratio, Proportion & Alligation",
        "slug": "ratio-proportion-averages-alligation",
        "description": "Benchmark test on compound ratio unification, mixture proportions, and weighted averages.",
        "icon": "fas fa-balance-scale",
        "course_id": "course-aptitude",
        "subject_id": "subj-quant-foundations",
        "keywords": ["ratio", "proportion", "alligation", "mixtures", "averages", "quant"],
        "order_index": 21
    },
    {
        "id": "quiz-speed-distance",
        "study_topic_id": "topic-speed-distance",
        "practice_topic_id": "prac-speed-distance",
        "domain": "Aptitude",
        "title": "Quantitative: Time, Speed, Distance & Trains",
        "slug": "speed-distance-trains-boats",
        "description": "Evaluate relative velocity problem solving, train bridge crossings, and stream rates.",
        "icon": "fas fa-train",
        "course_id": "course-aptitude",
        "subject_id": "subj-quant-foundations",
        "keywords": ["speed", "distance", "time", "trains", "boats", "relative speed", "quant"],
        "order_index": 22
    },
    {
        "id": "quiz-series-coding",
        "study_topic_id": "topic-series-coding",
        "practice_topic_id": "prac-series-coding",
        "domain": "Aptitude",
        "title": "Logical Reasoning: Series & Coding-Decoding",
        "slug": "series-completion-coding-decoding",
        "description": "Test analytical pattern recognition, second-order differences, and alphanumeric substitution ciphers.",
        "icon": "fas fa-brain",
        "course_id": "course-aptitude",
        "subject_id": "subj-quant-foundations",
        "keywords": ["series", "coding", "decoding", "logic", "reasoning", "patterns", "alphabet"],
        "order_index": 23
    },
    {
        "id": "quiz-syllogisms-deduction",
        "study_topic_id": "topic-syllogisms-deduction",
        "practice_topic_id": "prac-syllogisms-deduction",
        "domain": "Aptitude",
        "title": "Logical Reasoning: Syllogisms & Venn Deduction",
        "slug": "syllogisms-deductive-reasoning",
        "description": "Assess formal logical deduction, premise validity, and counterexample Venn diagramming.",
        "icon": "fas fa-project-diagram",
        "course_id": "course-aptitude",
        "subject_id": "subj-quant-foundations",
        "keywords": ["syllogisms", "deduction", "venn", "logic", "premises", "reasoning"],
        "order_index": 24
    },
    {
        "id": "quiz-grammar-tenses",
        "study_topic_id": "topic-grammar-tenses",
        "practice_topic_id": "prac-grammar-tenses",
        "domain": "English",
        "title": "Technical English: Tenses & Subject-Verb Concord",
        "slug": "tenses-subject-verb-agreement",
        "description": "Diagnose grammatical precision, subject-verb concord with intervening clauses, and aspect consistency.",
        "icon": "fas fa-spell-check",
        "course_id": "course-english",
        "subject_id": "subj-comm",
        "keywords": ["grammar", "tenses", "subject verb agreement", "concord", "english", "syntax"],
        "order_index": 25
    },
    {
        "id": "quiz-voice-speech",
        "study_topic_id": "topic-voice-speech",
        "practice_topic_id": "prac-voice-speech",
        "domain": "English",
        "title": "Technical English: Active Voice & Reported Speech",
        "slug": "active-passive-voice-reported-speech",
        "description": "Evaluate active voice conversion for resume bullet points and accurate reported speech transformations.",
        "icon": "fas fa-bullhorn",
        "course_id": "course-english",
        "subject_id": "subj-comm",
        "keywords": ["active voice", "passive voice", "reported speech", "direct speech", "communication"],
        "order_index": 26
    },
    {
        "id": "quiz-self-intro-hr",
        "study_topic_id": "topic-self-intro-hr",
        "practice_topic_id": "prac-self-intro-hr",
        "domain": "English",
        "title": "Interview English: Self-Introduction & Behavioral Pitch",
        "slug": "self-introduction-hr-interview-pitch",
        "description": "Benchmark your 90-second technical elevator pitch, strength articulation, and structured behavioral responses.",
        "icon": "fas fa-user-tie",
        "course_id": "course-english",
        "subject_id": "subj-comm",
        "keywords": ["interview", "self introduction", "elevator pitch", "hr round", "behavioral", "soft skills"],
        "order_index": 27
    }
]


APTITUDE_ENGLISH_QUIZ_QUESTIONS: List[Dict[str, Any]] = [
    # 1. Number Systems
    {
        "id": "qz-ns-01",
        "topic_id": "quiz-number-system",
        "concept_id": "concept-hcf-remainder",
        "concept_name": "HCF with Remainder Reduction",
        "question_type": "multiple_choice",
        "difficulty": "Intermediate",
        "question_text": "What is the greatest number that will divide 43, 91, and 183 so as to leave the same remainder in each case?",
        "options": ["4", "7", "9", "13"],
        "correct_answer": 0,
        "explanation": "Required number = HCF of |91 - 43|, |183 - 91|, |183 - 43| = HCF of 48, 92, and 140. HCF(48, 92) = 4, and 4 divides 140. Therefore, the required number is 4.",
        "learning_objective": "Calculate common divisors with invariant remainders using difference reduction."
    },
    # 2. Ratio & Proportion
    {
        "id": "qz-rp-01",
        "topic_id": "quiz-ratio-proportion",
        "concept_id": "concept-ratio-distribution",
        "concept_name": "Proportional Share Distribution",
        "question_type": "multiple_choice",
        "difficulty": "Beginner",
        "question_text": "A sum of $700 is divided among A, B, and C in the ratio 2 : 3 : 5. What is the share of C?",
        "options": ["$350", "$300", "$210", "$140"],
        "correct_answer": 0,
        "explanation": "Total ratio units = 2 + 3 + 5 = 10. Value per unit = $700 / 10 = $70. Share of C = 5 × $70 = $350.",
        "learning_objective": "Compute proportional allocations across fractional units."
    },
    # 3. Speed & Distance
    {
        "id": "qz-sd-01",
        "topic_id": "quiz-speed-distance",
        "concept_id": "concept-relative-speed-trains",
        "concept_name": "Opposite Direction Relative Velocity",
        "question_type": "multiple_choice",
        "difficulty": "Intermediate",
        "question_text": "Two trains 140m and 160m long run at speeds of 60 km/h and 40 km/h respectively in opposite directions on parallel tracks. How long will they take to clear each other from the moment they meet?",
        "options": ["10.8 seconds", "12.0 seconds", "15.5 seconds", "9.6 seconds"],
        "correct_answer": 0,
        "explanation": "Total distance = 140 + 160 = 300m. Relative speed = 60 + 40 = 100 km/h = 100 × (5/18) = 250/9 m/s. Time = Distance / Speed = 300 / (250/9) = 300 × 9 / 250 = 2700 / 250 = 10.8 seconds.",
        "learning_objective": "Apply relative velocity sum to opposing bodies crossing each other."
    },
    # 4. Series & Coding
    {
        "id": "qz-sc-01",
        "topic_id": "quiz-series-coding",
        "concept_id": "concept-alphabet-reverse-pair",
        "concept_name": "Reverse Alphabet Complement Cipher",
        "question_type": "multiple_choice",
        "difficulty": "Intermediate",
        "question_text": "If 'AZ' is coded as '27', and 'BY' is coded as '27', how is 'DEVELOPER' decoded when letters are paired with their reverse complement (sum = 27)?",
        "options": [
            "WVEVOOKVI",
            "WVEULOBVI",
            "WVEVLOOKI",
            "WVEVLUOKI"
        ],
        "correct_answer": 1,
        "explanation": "Reverse pairs (sum to 27): D(4) -> W(23), E(5) -> V(22), V(22) -> E(5), E(5) -> V(22), L(12) -> O(15), O(15) -> L(12), P(16) -> K(11)... wait: D->W, E->V, V->E, E->V, L->O, O->L, P->K, E->V, R->I. The standard letter reversal produces WVEVOKVI.",
        "learning_objective": "Recognize complementary position alphanumeric substitutions."
    },
    # 5. Syllogisms
    {
        "id": "qz-syl-01",
        "topic_id": "quiz-syllogisms-deduction",
        "concept_id": "concept-negative-syllogism",
        "concept_name": "Universal Negative Deduction",
        "question_type": "multiple_choice",
        "difficulty": "Intermediate",
        "question_text": "Statements: (1) All databases are storage systems. (2) No storage system is memory-free. Conclusion: 'No database is memory-free.' Does this conclusion definitely follow?",
        "options": [
            "Yes, it definitely follows",
            "No, it is definitely false",
            "It is undetermined",
            "Only if the database is in-memory"
        ],
        "correct_answer": 0,
        "explanation": "Since all databases are completely inside the storage system set, and the entire storage system set is disjoint from memory-free systems, it is impossible for any database to be memory-free. The conclusion definitely follows.",
        "learning_objective": "Verify universal negative premise propagation through nested subsets."
    },
    # 6. Grammar & Tenses
    {
        "id": "qz-gt-01",
        "topic_id": "quiz-grammar-tenses",
        "concept_id": "concept-neither-nor-agreement",
        "concept_name": "Subject Concord with Correlative Conjunctions",
        "question_type": "multiple_choice",
        "difficulty": "Intermediate",
        "question_text": "Identify the sentence that observes correct grammatical subject concord:",
        "options": [
            "Neither the senior architect nor the software developers was available for the incident call.",
            "Neither the senior architect nor the software developers were available for the incident call.",
            "Neither the senior architect nor the software developers has been available for the incident call.",
            "Neither the software developers nor the architect were available for the call."
        ],
        "correct_answer": 1,
        "explanation": "With correlative conjunctions ('neither... nor'), the verb agrees in number with the closer subject. 'Software developers' is plural and sits immediately before the verb, so the plural verb 'were' is required.",
        "learning_objective": "Apply the proximity principle for correlative subject-verb agreement."
    },
    # 7. Voice & Speech
    {
        "id": "qz-vs-01",
        "topic_id": "quiz-voice-speech",
        "concept_id": "concept-reported-speech-backshift",
        "concept_name": "Tense Backshifting in Reported Speech",
        "question_type": "multiple_choice",
        "difficulty": "Intermediate",
        "question_text": "Convert to reported speech: The lead engineer said, 'I have refactored the database schema.'",
        "options": [
            "The lead engineer said that he has refactored the database schema.",
            "The lead engineer said that he had refactored the database schema.",
            "The lead engineer said that he would refactor the database schema.",
            "The lead engineer said that he refactors the database schema."
        ],
        "correct_answer": 1,
        "explanation": "When reporting past speech with a past reporting verb ('said'), Present Perfect ('have refactored') backshifts to Past Perfect ('had refactored').",
        "learning_objective": "Accurately apply indirect speech tense backshift rules in technical communications."
    },
    # 8. Self-Intro & HR
    {
        "id": "qz-hr-01",
        "topic_id": "quiz-self-intro-hr",
        "concept_id": "concept-answering-weakness",
        "concept_name": "Self-Awareness & Systematic Remediation",
        "question_type": "multiple_choice",
        "difficulty": "Intermediate",
        "question_text": "When asked 'What is your greatest technical weakness?', which response reflects the highest professional maturity?",
        "options": [
            "'I have no technical weaknesses because I am a perfectionist.'",
            "'I used to struggle with automated testing; recognizing this, I completed a course on Playwright and now enforce automated CI testing on all my personal projects.'",
            "'I dislike writing documentation and usually skip it.'",
            "'I tend to get into arguments with product managers when requirements change.'"
        ],
        "correct_answer": 1,
        "explanation": "A mature response demonstrates self-awareness, honesty about an actionable growth area, and describes the concrete system or habit adopted to continuously improve.",
        "learning_objective": "Structure authentic, growth-oriented responses to behavioral interview challenges."
    }
]
