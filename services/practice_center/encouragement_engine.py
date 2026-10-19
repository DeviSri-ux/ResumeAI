"""
Encouragement & Motivation Engine for Practice Center (Milestone 3).
Provides deterministic, supportive, and context-aware feedback messages
grounded in real learner activity. Never shaming, always empowering.
"""

from typing import Dict, Any, Optional


def get_session_encouragement(
    question_index: int,
    total_questions: int,
    is_correct: bool,
    consecutive_correct: int,
    difficulty: str,
    previous_was_incorrect: bool = False,
    is_first_attempt: bool = False
) -> str:
    """
    Generate an encouraging, psychologically safe message based on the attempt context.
    """
    if question_index == 1:
        if is_correct:
            return "Great opening answer! Off to a strong start."
        return "Everyone starts somewhere. Let's build this step by step."

    if is_correct:
        if previous_was_incorrect:
            return "Excellent recovery! Learning happens when you adjust and succeed."
        if difficulty.lower() == 'advanced':
            return "That was a challenging problem! You worked through it with real focus."
        if consecutive_correct >= 3:
            return f"Streak of {consecutive_correct}! You're really getting into the flow."
        return "Nice work! Keep this positive momentum going."
    else:
        if consecutive_correct > 0:
            return "Close one! Even experts miss questions. Let's inspect the concept and continue."
        return "That's a useful mistake to learn from. Practice is where you strengthen your skills."


def get_completion_encouragement(
    accuracy: float,
    improvement_delta: Optional[float] = None,
    total_exercises: int = 5
) -> Dict[str, str]:
    """
    Generate session summary encouragement and growth reflections.
    """
    if improvement_delta is not None and improvement_delta > 0:
        headline = "You're improving!"
        message = f"Your accuracy increased by {improvement_delta:.1f} percentage points compared to earlier attempts."
    elif accuracy >= 80.0:
        headline = "Outstanding Work!"
        message = "You demonstrated strong mastery on this topic. Ready to tackle more challenging concepts or take a topic quiz."
    elif accuracy >= 60.0:
        headline = "Solid Practice Session!"
        message = "Good progress today. You have a solid grasp of the core concepts, with just a few details to polish."
    else:
        headline = "Valuable Practice Completed!"
        message = "Every exercise builds intuition. Revisiting the quick revision and practicing again will lock in these concepts."

    return {
        "headline": headline,
        "message": message
    }
