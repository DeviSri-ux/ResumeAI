"""
Universal Adaptive Practice Evaluation Engine (Milestone 3).
Provides deterministic evaluation, grading, and positive educational feedback
across all supported practice types:
- multiple_choice
- multi_select
- true_false
- short_answer
- numerical
- code_output
- code_completion
- debugging
- query_writing
- scenario
"""

import re
from typing import Any, Dict, List, Tuple


def evaluate_answer(
    practice_type: str,
    user_answer: Any,
    correct_answer: Any,
    explanation: str = ""
) -> Tuple[bool, str]:
    """
    Evaluate user submission deterministically against expected answer.
    Returns (is_correct: bool, feedback_text: str).
    Feedback is always educational, positive, and grounded in the concept.
    """
    if user_answer is None or (isinstance(user_answer, str) and not user_answer.strip()):
        return False, "No answer provided. Give it a shot — trying is the first step to learning."

    handler = {
        'multiple_choice': _eval_multiple_choice,
        'multi_select': _eval_multi_select,
        'true_false': _eval_true_false,
        'short_answer': _eval_short_answer,
        'numerical': _eval_numerical,
        'code_output': _eval_code_output,
        'code_completion': _eval_code_completion,
        'debugging': _eval_debugging,
        'query_writing': _eval_query_writing,
        'scenario': _eval_scenario,
    }.get(practice_type, _eval_generic)

    is_correct = handler(user_answer, correct_answer)

    if is_correct:
        feedback = f"Great work! That's correct. {explanation}"
    else:
        feedback = f"Not quite, but good attempt. Let's understand why: {explanation}"

    return is_correct, feedback.strip()


def _eval_multiple_choice(user_ans: Any, correct_ans: Any) -> bool:
    """Compare choice index (0-based) or string value."""
    try:
        # If both are castable to int
        return int(user_ans) == int(correct_ans)
    except (ValueError, TypeError):
        return str(user_ans).strip().lower() == str(correct_ans).strip().lower()


def _eval_multi_select(user_ans: Any, correct_ans: Any) -> bool:
    """Compare set of selections."""
    if not isinstance(user_ans, (list, tuple, set)):
        user_ans = [user_ans]
    if not isinstance(correct_ans, (list, tuple, set)):
        correct_ans = [correct_ans]

    def _normalize(val):
        try:
            return int(val)
        except (ValueError, TypeError):
            return str(val).strip().lower()

    user_set = {_normalize(x) for x in user_ans}
    correct_set = {_normalize(x) for x in correct_ans}
    return user_set == correct_set


def _eval_true_false(user_ans: Any, correct_ans: Any) -> bool:
    """Evaluate boolean answers."""
    def _to_bool(val):
        if isinstance(val, bool):
            return val
        s = str(val).strip().lower()
        if s in ('true', '1', 't', 'yes'):
            return True
        if s in ('false', '0', 'f', 'no'):
            return False
        return None

    u_bool = _to_bool(user_ans)
    c_bool = _to_bool(correct_ans)
    return u_bool is not None and u_bool == c_bool


def _eval_short_answer(user_ans: Any, correct_ans: Any) -> bool:
    """Compare string answer against expected answer or list of acceptable alternatives."""
    u_str = re.sub(r'\s+', ' ', str(user_ans).strip().lower())
    u_str = re.sub(r'[^\w\s]', '', u_str)

    if isinstance(correct_ans, (list, tuple)):
        targets = correct_ans
    else:
        targets = [correct_ans]

    for t in targets:
        c_str = re.sub(r'\s+', ' ', str(t).strip().lower())
        c_str = re.sub(r'[^\w\s]', '', c_str)
        if u_str == c_str:
            return True
    return False


def _eval_numerical(user_ans: Any, correct_ans: Any) -> bool:
    """Compare numerical answers with standard float tolerance (0.05)."""
    try:
        u_val = float(str(user_ans).strip())
        c_val = float(str(correct_ans).strip())
        return abs(u_val - c_val) < 0.05
    except (ValueError, TypeError):
        return False


def _eval_code_output(user_ans: Any, correct_ans: Any) -> bool:
    """Compare code output line-by-line, ignoring surrounding whitespace."""
    u_lines = [line.strip() for line in str(user_ans).replace('\r\n', '\n').split('\n') if line.strip()]
    c_lines = [line.strip() for line in str(correct_ans).replace('\r\n', '\n').split('\n') if line.strip()]
    return u_lines == c_lines


def _eval_code_completion(user_ans: Any, correct_ans: Any) -> bool:
    """Compare code snippet line, normalizing internal whitespace and quotes."""
    def _clean_code(c: str) -> str:
        s = str(c).strip()
        s = s.replace('"', "'")
        s = re.sub(r'\s+', ' ', s)
        return s

    u_clean = _clean_code(user_ans)
    if isinstance(correct_ans, (list, tuple)):
        return any(u_clean == _clean_code(cand) for cand in correct_ans)
    return u_clean == _clean_code(correct_ans)


def _eval_debugging(user_ans: Any, correct_ans: Any) -> bool:
    """Identify buggy line number or corrected line."""
    try:
        return int(user_ans) == int(correct_ans)
    except (ValueError, TypeError):
        return _eval_code_completion(user_ans, correct_ans)


def _eval_query_writing(user_ans: Any, correct_ans: Any) -> bool:
    """Normalize SQL syntax: check keywords, table names, join clauses."""
    def _clean_sql(q: str) -> str:
        s = str(q).strip().lower()
        s = s.replace(';', '')
        s = re.sub(r'\s+', ' ', s)
        return s

    u_sql = _clean_sql(user_ans)
    if isinstance(correct_ans, (list, tuple)):
        return any(u_sql == _clean_sql(c) for c in correct_ans)
    return u_sql == _clean_sql(correct_ans)


def _eval_scenario(user_ans: Any, correct_ans: Any) -> bool:
    """Evaluate scenario decision."""
    return _eval_multiple_choice(user_ans, correct_ans)


def _eval_generic(user_ans: Any, correct_ans: Any) -> bool:
    """Fallback generic evaluation."""
    return str(user_ans).strip().lower() == str(correct_ans).strip().lower()
