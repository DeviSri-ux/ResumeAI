"""
Adaptive Selection & Question Picker Engine for ResumeAI (Milestone 4).
Implements deterministic difficulty adaptation and intelligent question prioritization:
1. Prefers unseen questions
2. Targets identified weak concepts
3. Dynamically adapts difficulty tier according to empirical performance:
   - Below 50%: Foundation
   - 50% - 69%: Application (Guided)
   - 70% - 84%: Application
   - 85% - 94%: Reasoning
   - 95%+: Challenge
4. Honestly tracks question exhaustion without fabricating unlimited questions.
5. Treats the two supported difficulty vocabularies as equivalent:
   - conceptual tiers: Foundation / Application / Reasoning / Challenge
   - product levels:    Easy / Intermediate / Hard / Advanced / Expert
"""

from typing import List, Dict, Any, Optional, Tuple, Set


DIFFICULTY_TIERS = ['Foundation', 'Application', 'Reasoning', 'Challenge']

# The question bank stores difficulty using two vocabularies that describe the
# same progression. Comparing raw strings made adaptive targeting silently match
# almost nothing once the 5-level product bank was seeded, so every label is
# normalized to a single conceptual tier before comparison.
_DIFFICULTY_EQUIVALENTS = {
    'foundation': 'Foundation',
    'easy': 'Foundation',
    'application': 'Application',
    'intermediate': 'Application',
    'reasoning': 'Reasoning',
    'hard': 'Reasoning',
    'advanced': 'Reasoning',
    'challenge': 'Challenge',
    'expert': 'Challenge',
}


def normalize_difficulty(value: Optional[str]) -> Optional[str]:
    """Map any supported difficulty label to its canonical conceptual tier."""
    if not value:
        return None
    return _DIFFICULTY_EQUIVALENTS.get(str(value).strip().lower())


def determine_adaptive_difficulty(
    past_accuracy: Optional[float],
    requested_difficulty: Optional[str] = None
) -> str:
    """
    Determine appropriate quiz difficulty tier based on empirical performance.
    Selection rules update dynamically with every quiz without labeling the student permanently.
    """
    if requested_difficulty:
        normalized_request = normalize_difficulty(requested_difficulty)
        if normalized_request:
            return normalized_request

    if past_accuracy is None:
        return 'Application'  # Standard balanced default

    if past_accuracy < 50.0:
        return 'Foundation'
    elif past_accuracy < 70.0:
        return 'Application'
    elif past_accuracy < 85.0:
        return 'Application'
    elif past_accuracy < 95.0:
        return 'Reasoning'
    else:
        return 'Challenge'


def select_quiz_questions(
    candidate_questions: List[Dict[str, Any]],
    attempted_question_ids: Set[str],
    missed_question_ids: Set[str],
    weak_concept_ids: Set[str],
    target_difficulty: str = 'Application',
    count: int = 5
) -> Tuple[List[Dict[str, Any]], str]:
    """
    Select optimal questions with deterministic prioritization.
    Returns: (selected_questions: List[Dict], bank_status: str)
    bank_status in: 'fresh', 'review_missed', 'bank_exhausted'
    """
    if not candidate_questions:
        return [], 'bank_exhausted'

    # Filter out questions into distinct prioritization buckets
    target_tier = normalize_difficulty(target_difficulty) or 'Application'

    unseen_weak_target: List[Dict[str, Any]] = []
    unseen_weak_other: List[Dict[str, Any]] = []
    unseen_target: List[Dict[str, Any]] = []
    unseen_other: List[Dict[str, Any]] = []
    previously_missed: List[Dict[str, Any]] = []
    previously_correct: List[Dict[str, Any]] = []

    for q in candidate_questions:
        qid = q['id']
        cid = q.get('concept_id', '')
        diff = q.get('difficulty', 'Application')

        is_unseen = qid not in attempted_question_ids
        is_weak = cid in weak_concept_ids
        is_target_diff = normalize_difficulty(diff) == target_tier

        if is_unseen:
            if is_weak and is_target_diff:
                unseen_weak_target.append(q)
            elif is_weak:
                unseen_weak_other.append(q)
            elif is_target_diff:
                unseen_target.append(q)
            else:
                unseen_other.append(q)
        else:
            if qid in missed_question_ids:
                previously_missed.append(q)
            else:
                previously_correct.append(q)

    # Assemble questions in strict priority order
    ordered_pool: List[Dict[str, Any]] = []
    ordered_pool.extend(unseen_weak_target)
    ordered_pool.extend(unseen_weak_other)
    ordered_pool.extend(unseen_target)
    ordered_pool.extend(unseen_other)

    bank_status = 'fresh'
    if len(ordered_pool) < count:
        if previously_missed:
            bank_status = 'review_missed'
            ordered_pool.extend(previously_missed)
        if len(ordered_pool) < count and previously_correct:
            if bank_status == 'fresh':
                bank_status = 'bank_exhausted'
            ordered_pool.extend(previously_correct)

    selected = ordered_pool[:count]
    return selected, bank_status
