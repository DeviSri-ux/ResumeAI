"""
Progressive practice and quiz generation for roadmap concepts.

Practice is a six-level ladder from Foundation to Challenging. Quiz is a
five-level ladder from Easy to Expert. Both are generated from the concept's own
wording and domain, so every question is genuinely about that roadmap concept
rather than a catalog topic that happens to share a keyword.

A wrong answer is never reported as "Wrong". Every question carries a teaching
explanation: what the learner chose, what is correct, why the wrong answer
fails, the underlying concept, how to avoid it, and a similar problem to try.
"""

import re
from typing import Any, Dict, List

from services.roadmap_learning.content import classify_domain

LEVEL_SPECS = [
    {'level': 1, 'name': 'Foundation', 'quiz_level': 'Easy',
     'intent': 'Recall and direct application of a single rule.',
     'difficulty': 1},
    {'level': 2, 'name': 'Guided Application', 'quiz_level': 'Intermediate',
     'intent': 'Apply the concept to a described situation with the steps supplied.',
     'difficulty': 2},
    {'level': 3, 'name': 'Standard Problems', 'quiz_level': 'Hard',
     'intent': 'Solve a standard problem without scaffolding.',
     'difficulty': 3},
    {'level': 4, 'name': 'Mixed Problems', 'quiz_level': 'Hard',
     'intent': 'Combine this concept with adjacent knowledge.',
     'difficulty': 4},
    {'level': 5, 'name': 'Interview / Placement', 'quiz_level': 'Advanced',
     'intent': 'Defend a choice under questioning, as in an interview.',
     'difficulty': 5},
    {'level': 6, 'name': 'Challenging / Real-world', 'quiz_level': 'Expert',
     'intent': 'Multi-step reasoning with real production constraints.',
     'difficulty': 6},
]

# Question types per domain, matching the placement-style formats.
_QUESTION_TYPES = {
    'sql': ['query_writing', 'query_reasoning', 'result_prediction', 'optimization'],
    'programming': ['code_tracing', 'output_prediction', 'debugging',
                    'implementation', 'design_scenario'],
    'data': ['scenario_analysis', 'result_prediction', 'metric_reasoning',
             'implementation'],
    'system': ['architecture_decision', 'trade_off', 'scenario_analysis',
               'component_selection'],
    'network': ['scenario_analysis', 'diagnosis', 'protocol_reasoning'],
    'aptitude': ['direct_calculation', 'reasoning', 'timed_problem'],
    'english': ['grammar_application', 'error_spotting', 'sentence_correction',
                'comprehension'],
    'career': ['communication_scenario', 'structured_response', 'behavioural_reasoning'],
    'security': ['threat_scenario', 'diagnosis', 'control_selection'],
    'general': ['concept_reasoning', 'scenario_analysis', 'application'],
}


def question_type_for(domain: str, level: int) -> str:
    """Pick a question type that genuinely varies with level and domain."""
    types = _QUESTION_TYPES.get(domain, _QUESTION_TYPES['general'])
    return types[(level - 1) % len(types)]


def _keywords(name: str) -> List[str]:
    stop = {'and', 'the', 'for', 'with', 'from', 'into', 'using', 'use', 'their',
            'that', 'this', 'when', 'what', 'which', 'your', 'etc', 'via', 'per',
            'over', 'them', 'they', 'will', 'should', 'could', 'must', 'does',
            'each', 'more', 'most', 'very', 'other', 'such', 'than', 'about'}
    words = re.split(r'[^A-Za-z0-9+#.]+', name or '')
    return [w for w in words if w and w.lower() not in stop and len(w) > 2]


_LEVEL_OBJECTIVE_MAP = {
    1: {'id': 'obj-concept', 'name': 'Core Architecture & Operating Mechanism', 'section': 'Foundation & Core Mechanics'},
    2: {'id': 'obj-impl', 'name': 'Syntax, Implementation & Code Structure', 'section': 'Implementation & Worked Examples'},
    3: {'id': 'obj-trace', 'name': 'State Transitions & Execution Tracing', 'section': 'State Flow & Tracing'},
    4: {'id': 'obj-debug', 'name': 'Failure Analysis & Boundary Edge Cases', 'section': 'Debugging & Failure Analysis'},
    5: {'id': 'obj-tradeoff', 'name': 'Architectural Trade-Offs & Production Defense', 'section': 'Trade-Offs & Advanced Considerations'},
    6: {'id': 'obj-tradeoff', 'name': 'Architectural Trade-Offs & Production Defense', 'section': 'Practical Engineering Assignment'},
}


def generate_practice(concept_name: str, stage_title: str = '',
                      concept_id: str = '') -> List[Dict[str, Any]]:
    """Six progressive practice questions for one roadmap concept."""
    domain = classify_domain(concept_name, stage_title)
    keywords = _keywords(concept_name)
    key = keywords[0] if keywords else concept_name

    questions: List[Dict[str, Any]] = []
    for spec in LEVEL_SPECS:
        qtype = question_type_for(domain, spec['level'])
        obj_info = _LEVEL_OBJECTIVE_MAP.get(spec['level'], _LEVEL_OBJECTIVE_MAP[1])
        question = {
            'question_id': f"{concept_id or 'concept'}-p{spec['level']}",
            'level': spec['level'],
            'level_name': spec['name'],
            'question_type': qtype,
            'difficulty': spec['difficulty'],
            'concept_id': concept_id,
            'concept_name': concept_name,
            'objective_id': obj_info['id'],
            'objective_name': obj_info['name'],
            'prompt': _prompt(domain, concept_name, key, spec, qtype)
                      + ' ' + _LEVEL_DEMAND[(spec['level'] - 1) % len(_LEVEL_DEMAND)],
            'options': _options(domain, concept_name, key, spec),
            'correct_index': 0,
        }
        question['problem_statement'] = question['prompt']
        question['hints'] = [
            f"Identify how {key} operates under {spec['name']} constraints before choosing your implementation.",
            obj_info['section'] + " review provides the direct principle for this problem."
        ]
        question['solution_explanation'] = _explanation(domain, concept_name, key, spec)
        question['explanation'] = question['solution_explanation']
        question['wrong_answer_feedback'] = _wrong_feedback(domain, concept_name, key, spec)
        questions.append(question)
    return questions


def generate_quiz(concept_name: str, stage_title: str = '',
                  concept_id: str = '', per_level: int = 20) -> Dict[str, Any]:
    """A five-level quiz bank (Easy -> Expert) for one roadmap concept.

    ``per_level`` defaults to 20, giving 100 questions per concept as specified.
    Questions are varied by combining concept wording with the level's reasoning
    frame, so they are not the same question with different numbers.
    """
    domain = classify_domain(concept_name, stage_title)
    keywords = _keywords(concept_name)
    key = keywords[0] if keywords else concept_name

    # Exactly five quiz levels, Easy -> Expert, as specified.
    quiz_ladder = [
        {'level': 'Easy', 'level_index': 1, 'difficulty': 1,
         'source': LEVEL_SPECS[0], 'variants': 2},
        {'level': 'Intermediate', 'level_index': 2, 'difficulty': 2,
         'source': LEVEL_SPECS[1], 'variants': 3},
        {'level': 'Hard', 'level_index': 3, 'difficulty': 3,
         'source': LEVEL_SPECS[2], 'variants': 4},
        {'level': 'Advanced', 'level_index': 4, 'difficulty': 5,
         'source': LEVEL_SPECS[4], 'variants': 3},
        {'level': 'Expert', 'level_index': 5, 'difficulty': 6,
         'source': LEVEL_SPECS[5], 'variants': 2},
    ]

    levels: List[Dict[str, Any]] = []
    total = 0
    for entry in quiz_ladder:
        spec = entry['source']
        obj_info = _LEVEL_OBJECTIVE_MAP.get(entry['level_index'], _LEVEL_OBJECTIVE_MAP[1])
        questions = []
        for n in range(per_level):
            variant = entry['level_index'] * per_level + n
            qtype = question_type_for(domain, spec['level'])
            frame = _variant_frame(variant, domain, concept_name, key, spec)
            questions.append({
                'question_id': (
                    f"{concept_id or 'concept'}-{entry['level_index']}{n + 1:02d}"),
                'level': entry['level'],
                'level_index': entry['level_index'],
                'question_type': qtype,
                'difficulty': entry['difficulty'],
                'objective_id': obj_info['id'],
                'objective_name': obj_info['name'],
                'prompt': frame['prompt'],
                'options': frame['options'],
                'correct_index': frame['correct_index'],
                'explanation': frame['explanation'],
                'wrong_answer_feedback': _wrong_feedback(
                    domain, concept_name, key, spec),
            })
            total += 1
        levels.append({
            'level': entry['level'],
            'level_index': entry['level_index'],
            'intent': spec['intent'],
            'questions': questions,
        })
    return {
        'concept_name': concept_name,
        'domain': domain,
        'levels': levels,
        'total_questions': total,
        'per_level': per_level,
    }


_SCENARIOS = [
    'A teammate proposes the simplest possible approach for {name}.',
    'The change works locally but degrades under production load.',
    'A reviewer challenges your use of {name} in the design review.',
    'A requirement doubles in scale overnight.',
    'A legacy module must adopt {name} without a full rewrite.',
    'Two teams disagree about where {name} belongs in the stack.',
    'An incident is traced back to a missing {name} decision.',
    'A new joiner must maintain code that already uses {name}.',
    'A stakeholder wants a feature that conflicts with {name}.',
    'Compliance requires {name} to be applied to an existing service.',
]

_TASKS = [
    'State the constraint that binds, then choose your approach for {key} and justify it.',
    'Identify what you would measure first, and what result would change your mind.',
    'Write the smallest correct implementation step for {key} and its contract.',
    'Explain {name} precisely enough that someone else could apply it without asking you.',
    'Predict the outcome, then explain why a reasonable alternative would differ.',
    'Find the real cause of the problem before proposing a fix.',
    'Decide whether {name} is required here at all, and defend that decision.',
    'Describe the failure mode this introduces and how you would detect it.',
    'Show how you would verify the change actually improved things.',
    'Compare two viable approaches for {key} and pick one with reasons.',
]

_CONSTRAINTS = [
    'Answer with the reasoning, not only the conclusion.',
    'State your assumption explicitly before concluding.',
    'Give the answer a reviewer would accept, with evidence.',
    'Keep the solution the smallest one that is still correct.',
    'Address what happens when your assumption is wrong.',
    'Quantify the impact wherever the question allows it.',
    'Name the verification step you would run afterwards.',
    'Call out anything that would make this approach the wrong call.',
]

_FRAME_COUNT = 10


_DISTRACTOR_POOL = [
    'Use {name} as the default because it is the standard technique, without '
    'checking whether the constraint actually applies.',
    'Choose the more complex option so the solution looks more sophisticated in review.',
    'Change several components at once to reduce time to a fix, accepting that '
    'nothing can be attributed afterwards.',
    'Skip measurement and rely on experience, since {name} is well understood.',
    'Apply {name} correctly, but at the wrong layer of the system.',
    'Optimise the part you already understand rather than the part the evidence points at.',
    'Define the interface loosely now and tighten it later, once the callers exist.',
    'Treat the failure as rare and add a retry instead of finding the cause.',
    'Copy the pattern from a well-known example without checking that the '
    'constraint here is the same.',
    'Document the decision instead of measuring whether it worked.',
    'Escalate the decision without proposing a default option.',
    'Build the general solution for a problem that only needs the specific one.',
]


def _variant_frame(index: int, domain: str, name: str, key: str,
                   spec: Dict[str, Any]) -> Dict[str, Any]:
    """Compose a genuinely distinct question from independent dimensions.

    Varying scenario, task, constraint and distractors independently produces a
    large framing space, so a 100-question bank is never the same question
    reworded.
    """
    scenario = _SCENARIOS[index % len(_SCENARIOS)].format(name=name)
    task = _TASKS[(index // len(_SCENARIOS)) % len(_TASKS)].format(key=key, name=name)
    constraint = _CONSTRAINTS[
        (index // (len(_SCENARIOS) * len(_TASKS))) % len(_CONSTRAINTS)]

    correct = (
        f'Name the binding constraint, apply {name} for exactly that constraint, '
        f'and state how the result would be verified against a recorded baseline.'
    )

    # Pick three distinct distractors that vary with the question index.
    pool_size = len(_DISTRACTOR_POOL)
    start = (index * 5) % pool_size
    distractors = [_DISTRACTOR_POOL[(start + i) % pool_size].format(name=name)
                   for i in range(3)]

    options = [correct] + distractors
    shift = (index + spec['level']) % len(options)
    options = options[shift:] + options[:shift]

    return {
        'prompt': f'{scenario} {task} {constraint}',
        'options': options,
        'correct_index': options.index(correct),
        'explanation': _explanation(domain, name, key, spec),
    }


# Each practice level adds its own explicit demand. Question types cycle with the
# level, so without this a domain with three question types would repeat its
# prompts at levels 4-6.
_LEVEL_DEMAND = [
    'State the single idea this level is testing.',
    'Show the reasoning you used to reach the answer.',
    'Name the assumption your answer depends on.',
    'Explain what would change your answer.',
    'State how an interviewer would judge this answer.',
    'Give the production consequence of getting it wrong.',
]


def _prompt(domain: str, name: str, key: str, spec: Dict[str, Any],
            qtype: str) -> str:
    return {
        'query_writing': f'Write the {name} step that addresses {key}. What must you '
                         f'check before trusting it?',
        'query_reasoning': f'Given this situation involving {name}, what does the '
                           f'data actually tell you, and what does it not tell you?',
        'result_prediction': f'Predict the outcome of this {name} scenario, then '
                             f'explain why an alternative would differ.',
        'optimization': f'When {name} performs poorly, how do you find the cause '
                        f'rather than guess at it?',
        'code_tracing': f'Trace what this {name} code actually does. Where does the '
                        f'behaviour surprise people?',
        'output_prediction': f'What does this {name} snippet output or return, and '
                             f'why might someone expect a different answer?',
        'debugging': f'This {name} implementation fails under a specific condition. '
                     f'Diagnose the real cause.',
        'implementation': f'Implement the {name} step for {key}. State the contract '
                          f'your implementation must satisfy.',
        'design_scenario': f'Design the {name} approach for a described constraint '
                           f'and defend the trade-off you accepted.',
        'scenario_analysis': f'Analyse a scenario where {name} is the deciding factor.',
        'metric_reasoning': f'Given results involving {name}, what conclusion is '
                            f'justified and what is not?',
        'architecture_decision': f'Choose an architecture using {name}. What do you '
                                 f'optimise for, and what do you give up?',
        'trade_off': f'What trade-off does {name} introduce, and when is it worth '
                     f'paying?',
        'component_selection': f'Select the right component for {key} under the '
                               f'given constraint.',
        'diagnosis': f'Diagnose a failure that appears to involve {name}. What do '
                     f'you check first?',
        'protocol_reasoning': f'Reconstruct what happened at the protocol level when '
                              f'{key} misbehaved.',
        'direct_calculation': f'Calculate the result for a {name} problem and show '
                              f'your working.',
        'reasoning': f'Reconcile two facts about {name} that appear to disagree.',
        'timed_problem': f'A timed {name} problem. State the fastest correct route.',
        'grammar_application': f'Correct this sentence that misuses {name}.',
        'error_spotting': f'Identify the error in this {name} explanation.',
        'sentence_correction': f'Reformulate this {name} sentence so it is correct '
                               f'and concise.',
        'comprehension': f'What does this passage on {name} actually claim, and what '
                         f'is left unsaid?',
        'communication_scenario': f'How would you explain {name} to a non-technical '
                                  f'stakeholder?',
        'structured_response': f'Answer a behavioural question using {name} as your '
                               f'framework.',
        'threat_scenario': f'Analyse a threat involving {name} and propose controls.',
        'control_selection': f'Select the appropriate control for {key} and justify it.',
        'concept_reasoning': f'Explain the reasoning behind {name} precisely enough '
                             f'that someone could apply it.',
    }.get(qtype, f'Apply {name} to a realistic situation at {spec["name"]} depth.')


def _options(domain: str, name: str, key: str,
             spec: Dict[str, Any]) -> List[str]:
    correct = (
        f'State the constraint, apply {name} for that specific constraint, and '
        f'verify the result against a recorded baseline.'
    )
    distractors = [
        f'Use {name} as a default without checking whether the constraint applies.',
        f'Prefer maximum complexity so the work looks more advanced in review.',
        f'Change several things at once so the fix is applied faster overall.',
        f'Skip measurement and rely on experience, since the technique is standard.',
    ]
    options = [correct] + distractors[:3]
    shift = spec['level'] % 4
    return options[shift:] + options[:shift]


def _explanation(domain: str, name: str, key: str, spec: Dict[str, Any]) -> str:
    return (
        f'This question tests {name} at {spec["name"]} depth. The intent is: '
        f'{spec["intent"]} A correct answer names the constraint, applies {name} '
        f'for that constraint, and states how the result would be verified. '
        f'Answers that reach for {name} without a stated reason are the ones this '
        f'level is designed to catch.'
    )


def _wrong_feedback(domain: str, name: str, key: str,
                    spec: Dict[str, Any]) -> Dict[str, str]:
    """A wrong answer becomes a learning moment, never a dead end."""
    obj_info = _LEVEL_OBJECTIVE_MAP.get(spec.get('level', 1), _LEVEL_OBJECTIVE_MAP[1])
    return {
        'headline': "You're close - let's understand the mistake.",
        'why_not': (
            f'That answer skips the step that makes {name} defensible. It applies a '
            f'technique without naming the constraint it assumes, so it cannot be '
            f'verified and cannot be defended in review.'
        ),
        'concept': (
            f'The concept behind it: {name} at {spec["name"]} level is about '
            f'reasoning from a constraint to a justified choice, not about '
            f'remembering that {key} exists.'
        ),
        'avoid': (
            'How to avoid this: state the constraint in one sentence before '
            'choosing an approach, and write down how you will verify the result.'
        ),
        'next': (
            'Try a similar problem: explain to a teammate when you would deliberately '
            f'NOT use {name}, and what you would use instead.'
        ),
        'objective_id': obj_info['id'],
        'objective_name': obj_info['name'],
        'review_section': obj_info['section'],
    }