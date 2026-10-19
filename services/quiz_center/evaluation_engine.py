"""
Quiz Evaluation Engine for ResumeAI (Milestone 4).
Evaluates quiz answers deterministically across supported question formats.
Generates educationally constructive feedback explaining the underlying concept
and directing the learner toward revision when needed.
Never uses unhelpful generic feedback like "Wrong answer".
"""

import re
from typing import Any, Dict, List, Tuple
from services.practice_center.evaluation_engine import evaluate_answer as base_evaluate_answer


def evaluate_quiz_answer(
    question_type: str,
    user_answer: Any,
    correct_answer: Any,
    explanation: str = "",
    concept_name: str = "",
    learning_objective: str = ""
) -> Tuple[bool, str]:
    """
    Evaluate user quiz answer and return (is_correct, feedback_text).
    Constructs concept-grounded feedback with positive educational guidance.
    """
    if user_answer is None or (isinstance(user_answer, str) and not user_answer.strip()):
        return False, f"No answer was submitted. The concept '{concept_name or 'under review'}' tests: {explanation}"

    # Handle specialized types if needed, else delegate to verified base evaluator
    if question_type == 'ordering':
        is_correct = _eval_ordering(user_answer, correct_answer)
    elif question_type == 'matching':
        is_correct = _eval_matching(user_answer, correct_answer)
    elif question_type == 'error_identification':
        is_correct = _eval_error_identification(user_answer, correct_answer)
    else:
        is_correct, _ = base_evaluate_answer(question_type, user_answer, correct_answer, explanation)

    # Formulate rich educational feedback
    if is_correct:
        feedback = f"Correct! {explanation}"
        if learning_objective:
            feedback += f" (Objective mastered: {learning_objective})"
    else:
        target_concept = f"'{concept_name}'" if concept_name else "this concept"
        feedback = f"Not quite. Key concept to review for {target_concept}: {explanation}"

    return is_correct, feedback.strip()


def _eval_ordering(user_ans: Any, correct_ans: Any) -> bool:
    """Evaluate ordered list comparison."""
    if not isinstance(user_ans, (list, tuple)) or not isinstance(correct_ans, (list, tuple)):
        return False
    if len(user_ans) != len(correct_ans):
        return False
    return [str(x).strip().lower() for x in user_ans] == [str(y).strip().lower() for y in correct_ans]


def _eval_matching(user_ans: Any, correct_ans: Any) -> bool:
    """Evaluate dictionary key-value matching."""
    if not isinstance(user_ans, dict) or not isinstance(correct_ans, dict):
        return False
    if len(user_ans) != len(correct_ans):
        return False
    for k, v in correct_ans.items():
        user_val = user_ans.get(k) or user_ans.get(str(k))
        if str(user_val).strip().lower() != str(v).strip().lower():
            return False
    return True


def _eval_error_identification(user_ans: Any, correct_ans: Any) -> bool:
    """Evaluate identifying the erroneous line, index, or token."""
    try:
        return int(user_ans) == int(correct_ans)
    except (ValueError, TypeError):
        return str(user_ans).strip().lower() == str(correct_ans).strip().lower()
