"""
Evidence-Based Mastery & Improvement Engine (Milestone 3).
Computes deterministic mastery percentages and detects genuine historical improvements.
Never fabricates progress or claims improvement without prior evidence.
"""

from typing import Dict, Any, Optional, Tuple


def calculate_evidence_based_mastery(
    total_attempted: int,
    total_correct: int,
    recent_session_accuracy: float,
    difficulty: str = "Beginner"
) -> float:
    """
    Evidence-based mastery formula:
    - Base accuracy: lifetime correct / attempted
    - Volume confidence: scales up to 20 exercises (1.0 maximum confidence)
    - Difficulty multiplier: Beginner (0.85), Intermediate (1.0), Advanced (1.15)
    - Returns a bounded float 0.0 - 100.0
    """
    if total_attempted <= 0:
        return 0.0

    lifetime_acc = (total_correct / total_attempted) * 100.0
    volume_factor = min(total_attempted / 20.0, 1.0)

    diff_mult = {
        'beginner': 0.90,
        'intermediate': 1.0,
        'advanced': 1.10
    }.get(difficulty.lower(), 1.0)

    blended_acc = (lifetime_acc * 0.6) + (recent_session_accuracy * 0.4)
    raw_mastery = blended_acc * volume_factor * diff_mult
    return round(min(max(raw_mastery, 0.0), 100.0), 1)


def detect_real_improvement(
    current_accuracy: float,
    previous_accuracy: Optional[float]
) -> Tuple[bool, Optional[float], str]:
    """
    Detect if current performance exceeds previous performance.
    Returns: (has_improved: bool, delta: Optional[float], description: str)
    """
    if previous_accuracy is None or previous_accuracy <= 0.0:
        return False, None, "First practice completed on this topic. Baseline established."

    delta = round(current_accuracy - previous_accuracy, 1)
    if delta > 0:
        return True, delta, f"Your accuracy increased by {delta} percentage points compared to earlier attempts."
    elif delta == 0:
        return False, 0.0, "Consistent performance matching your previous practice."
    else:
        return False, delta, "Slight dip from previous session — revisitation will help reinforce the gaps."
