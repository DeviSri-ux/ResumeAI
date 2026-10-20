"""
Teaching Engine for ResumeAI.
Generates structured pedagogical learning content in English:
concept explanations, runnable code examples, practice challenges, progressive hints, and adaptive tutoring.
"""

import json
import logging
import re
from typing import Dict, Any, List, Optional

from services.llm_client import LLMClient
from services.multilingual.language_registry import (
    get_language_info,
    DEFAULT_LANGUAGE_CODE,
)

logger = logging.getLogger(__name__)


class MultilingualTeachingEngine:
    """
    Centralized educational AI engine for ResumeAI that generates
    structured learning content in clear, beginner-friendly English.
    """

    def __init__(self, llm_client: Optional[LLMClient] = None):
        self.llm_client = llm_client or LLMClient()

    def generate_explanation(
        self,
        topic: str,
        language_code: str = DEFAULT_LANGUAGE_CODE,
        level: str = "Beginner",
        target_role: Optional[str] = None,
        skill_gap_context: Optional[str] = None,
        mock_response: Optional[str] = None
    ) -> Dict[str, Any]:
        """
        Generate a pedagogical concept explanation in English.
        Keeps code keywords and syntax executable while explaining clearly and systematically.
        """
        lang = get_language_info()
        system_instruction = self._build_system_instruction(mode="explanation")

        user_prompt = f"""
Generate an educational lesson and explanation for the following topic:

Topic: {topic}
Target Learner Level: {level}
Target Role: {target_role or "Software Engineering / Technical Professional"}
Skill Gap Context: {skill_gap_context or "Standard core curriculum competency"}
Language: English

JSON Response Schema:
{{
    "language_code": "en",
    "language_name": "English",
    "topic": "{topic}",
    "learning_objective": "1-sentence learning objective",
    "explanation": "Clear, step-by-step conceptual explanation in beginner-friendly English",
    "analogy": "An intuitive real-world analogy",
    "key_points": ["Key takeaway 1", "Key takeaway 2", "Key takeaway 3"],
    "runnable_code_example": "Valid executable code snippet (standard Python/JS/SQL/Git commands)",
    "code_explanation": "Breakdown of the code snippet in English",
    "practice_question": {{
        "question": "Practice exercise question",
        "options": ["Option A", "Option B", "Option C", "Option D"],
        "correct_index": 0,
        "explanation": "Why this answer is correct"
    }},
    "hints": ["Hint 1", "Hint 2"],
    "next_step": "Recommended next step"
}}

Respond with valid JSON only.
"""

        res = self.llm_client.generate_structured_analysis(
            prompt=user_prompt,
            system_instruction=system_instruction,
            mock_response=mock_response
        )

        if res.get("success") and res.get("raw_response"):
            parsed = self._safe_parse_json(res["raw_response"])
            if parsed and isinstance(parsed, dict) and "explanation" in parsed:
                parsed["language_code"] = "en"
                parsed["language_name"] = "English"
                parsed["direction"] = "ltr"
                if "code_snippet" in parsed and "runnable_code_example" not in parsed:
                    parsed["runnable_code_example"] = parsed["code_snippet"]
                elif "runnable_code_example" in parsed and "code_snippet" not in parsed:
                    parsed["code_snippet"] = parsed["runnable_code_example"]
                return parsed

        logger.warning(f"Using structured pedagogical fallback for {topic} in English")
        return self._generate_fallback_explanation(topic, lang, level)

    def generate_practice_challenge(
        self,
        topic: str,
        language_code: str = DEFAULT_LANGUAGE_CODE,
        level: str = "Beginner",
        mock_response: Optional[str] = None
    ) -> Dict[str, Any]:
        """
        Generate a coding challenge / practice exercise with instructions, hints,
        and starter code in English.
        """
        lang = get_language_info()
        system_instruction = self._build_system_instruction(mode="practice")

        user_prompt = f"""
Create a practice exercise for:
Topic: {topic}
Difficulty Level: {level}
Language: English

JSON Response Schema:
{{
    "language_code": "en",
    "topic": "{topic}",
    "exercise_title": "Clear descriptive title in English",
    "scenario_instruction": "Detailed task description and requirements",
    "starter_code": "Runnable skeleton code snippet",
    "solution_code": "Complete working solution code",
    "hints": ["Progressive hint 1", "Progressive hint 2"],
    "verification_checklist": ["Check 1", "Check 2"]
}}

Respond with valid JSON only.
"""

        res = self.llm_client.generate_structured_analysis(
            prompt=user_prompt,
            system_instruction=system_instruction,
            mock_response=mock_response
        )

        if res.get("success") and res.get("raw_response"):
            parsed = self._safe_parse_json(res["raw_response"])
            if parsed and isinstance(parsed, dict) and "scenario_instruction" in parsed:
                parsed["language_code"] = "en"
                parsed["language_name"] = "English"
                parsed["direction"] = "ltr"
                return parsed

        return self._generate_fallback_practice(topic, lang, level)

    def generate_progressive_hint(
        self,
        topic: str,
        question: str,
        hint_level: int = 1,
        language_code: str = DEFAULT_LANGUAGE_CODE,
        mock_response: Optional[str] = None
    ) -> Dict[str, Any]:
        """
        Generate a tiered progressive hint in English.
        """
        lang = get_language_info()
        system_instruction = self._build_system_instruction(mode="hint")

        user_prompt = f"""
Provide a Tier {hint_level} hint for:
Topic: {topic}
Task / Question: {question}

Guidance for hint tier:
- Level 1: Conceptual clue without revealing code.
- Level 2: Structural / algorithmic strategy or intermediate pseudocode.
- Level 3: Concrete pattern or syntax snippet to unblock completion.

JSON Response Schema:
{{
    "language_code": "en",
    "hint_level": {hint_level},
    "hint_text": "Your helpful pedagogical hint in English",
    "guiding_question": "A question to stimulate critical thinking"
}}

Respond with valid JSON only.
"""

        res = self.llm_client.generate_structured_analysis(
            prompt=user_prompt,
            system_instruction=system_instruction,
            mock_response=mock_response
        )

        if res.get("success") and res.get("raw_response"):
            parsed = self._safe_parse_json(res["raw_response"])
            if parsed and isinstance(parsed, dict) and "hint_text" in parsed:
                parsed["language_code"] = "en"
                return parsed

        return self._generate_fallback_hint(topic, hint_level, lang)

    def tutor_conversation(
        self,
        message: str,
        conversation_history: Optional[List[Dict[str, str]]] = None,
        language_code: str = DEFAULT_LANGUAGE_CODE,
        topic_context: Optional[str] = None,
        mock_response: Optional[str] = None
    ) -> Dict[str, Any]:
        """
        Interactive conversational AI Tutor responding in English.
        """
        lang = get_language_info()
        system_instruction = (
            "You are ResumeAI's expert personal tutor teaching in English.\n"
            "Teach, explain, and answer questions using natural, supportive, and pedagogical English.\n"
            "Rule 1: Always respond in clear, grammatically correct English.\n"
            "Rule 2: Keep executable code syntax and keywords standard and valid.\n"
            "Rule 3: Break complex concepts into clear, encouraging steps.\n"
            "Rule 4: Provide 2 follow-up exploration questions."
        )

        history_text = ""
        if conversation_history:
            for turn in conversation_history[-4:]:
                role = turn.get("role", "user")
                content = turn.get("content", "")
                history_text += f"{role.capitalize()}: {content}\n"

        prompt = f"""
{history_text}
Student context/topic: {topic_context or "General Technical Learning"}
Student message: {message}

Respond in English in this JSON format:
{{
    "language_code": "en",
    "reply": "Your supportive, detailed explanation in English",
    "runnable_code_example": "Optional code snippet if relevant, or empty string",
    "follow_up_questions": ["Question 1 in English", "Question 2 in English"],
    "suggested_next_topic": "Suggested skill in English"
}}
Respond with valid JSON only.
"""

        res = self.llm_client.generate_structured_analysis(
            prompt=prompt,
            system_instruction=system_instruction,
            mock_response=mock_response
        )

        if res.get("success") and res.get("raw_response"):
            parsed = self._safe_parse_json(res["raw_response"])
            if parsed and isinstance(parsed, dict) and ("reply" in parsed or "tutor_response" in parsed):
                reply_text = parsed.get("reply") or parsed.get("tutor_response", "")
                parsed["reply"] = reply_text
                parsed["tutor_response"] = reply_text
                parsed["language_code"] = "en"
                parsed["direction"] = "ltr"
                return parsed

        fallback_reply = self._get_fallback_tutor_reply(message, topic_context, lang)
        return {
            "language_code": "en",
            "direction": "ltr",
            "reply": fallback_reply,
            "tutor_response": fallback_reply,
            "runnable_code_example": "",
            "follow_up_questions": [
                f"How would you apply {topic_context or 'this concept'} to your current project?",
                "Would you like to try a short coding exercise on this?"
            ],
            "suggested_next_topic": "Hands-on Practice"
        }

    # --------------------------------------------------------------------------
    # INTERNAL HELPERS
    # --------------------------------------------------------------------------

    def _build_system_instruction(self, mode: str) -> str:
        """Constructs standardized system instructions for English AI tutoring."""
        base = (
            "You are ResumeAI's Senior Engineering Educator and Personal AI Tutor.\n"
            "You teach exclusively in clear, professional English.\n"
            "CRITICAL RULES:\n"
            "1. Output language must always be English.\n"
            "2. All code snippets must use valid, standard executable syntax (Python, JavaScript, SQL, Git).\n"
            "3. Do not invent non-existent code syntax or translate programming keywords.\n"
            "4. Provide realistic, helpful explanations grounded in engineering best practices.\n"
            "5. Always return clean, well-formed JSON conforming exactly to the requested schema.\n"
        )
        if mode == "explanation":
            base += "Focus on conceptual clarity, real-world analogies, and beginner-friendly progression."
        elif mode == "practice":
            base += "Focus on practical software craftsmanship, robust edge-case handling, and clean code."
        elif mode == "hint":
            base += "Guide the learner to deduce the solution without immediately revealing the answer."
        return base

    def _safe_parse_json(self, raw_text: str) -> Optional[Dict[str, Any]]:
        """Safely parses JSON responses from LLM, removing markdown code fences if present."""
        if not raw_text or not isinstance(raw_text, str):
            return None

        clean_text = raw_text.strip()
        if clean_text.startswith("```json"):
            clean_text = clean_text[7:]
        elif clean_text.startswith("```"):
            clean_text = clean_text[3:]
        if clean_text.endswith("```"):
            clean_text = clean_text[:-3]
        clean_text = clean_text.strip()

        try:
            return json.loads(clean_text)
        except json.JSONDecodeError:
            pass

        match = re.search(r'\{.*\}', clean_text, re.DOTALL)
        if match:
            try:
                return json.loads(match.group(0))
            except json.JSONDecodeError:
                pass

        return None

    # --------------------------------------------------------------------------
    # DETERMINISTIC ENGLISH FALLBACKS
    # --------------------------------------------------------------------------

    def _generate_fallback_explanation(self, topic: str, lang: Dict[str, Any], level: str) -> Dict[str, Any]:
        """Educational fallback when LLM is offline or in mock test mode."""
        code_example = (
            f"# {topic} - Executable Demonstration\n"
            f"def demonstrate_concept(items):\n"
            f"    \"\"\"Demonstrates clean implementation of {topic}.\"\"\"\n"
            f"    return [item for item in items if item is not None]\n\n"
            f"result = demonstrate_concept(['alpha', 'beta', None, 'gamma'])\n"
            f"print(f'Processed: {{result}}')\n"
        )

        return {
            "language_code": "en",
            "language_name": "English",
            "direction": "ltr",
            "topic": topic,
            "learning_objective": f"Master the core foundations and practical implementation of {topic}.",
            "explanation": f"{topic} is an essential technical concept. Understanding its mechanics allows you to write resilient, maintainable production software.",
            "analogy": "Like modular building blocks: structured for predictable reusability and scalability.",
            "key_points": [
                f"Adhere to core {topic} idioms and standards",
                "Handle edge cases and execution hygiene",
                "Maintain readable, verified technical architecture"
            ],
            "runnable_code_example": code_example,
            "code_snippet": code_example,
            "code_explanation": "This example provides executable, verified syntax with robust structure.",
            "practice_question": {
                "question": f"What is the primary architectural purpose of {topic}?",
                "options": ["Structured reusability and clarity", "Visual decoration only", "Degrading runtime execution", "Unnecessary boilerplate"],
                "correct_index": 0,
                "explanation": f"Adhere to core {topic} idioms and standards"
            },
            "hints": [
                "Review fundamental definitions and patterns first.",
                "Verify input boundaries and output assertions."
            ],
            "next_step": "Proceed to hands-on practice exercises to solidify retention."
        }

    def _generate_fallback_practice(self, topic: str, lang: Dict[str, Any], level: str) -> Dict[str, Any]:
        """Fallback practice challenge in English."""
        return {
            "language_code": "en",
            "language_name": "English",
            "direction": "ltr",
            "topic": topic,
            "exercise_title": f"{topic} - Practical Exercise ({level})",
            "scenario_instruction": f"Implement a resilient function addressing {topic} requirements. Ensure proper error handling, standard syntax, and correct return values.",
            "starter_code": (
                f"# Complete the function below\n"
                f"def solve_problem(input_data):\n"
                f"    # Your implementation here\n"
                f"    pass\n"
            ),
            "solution_code": (
                f"def solve_problem(input_data):\n"
                f"    if not input_data:\n"
                f"        return []\n"
                f"    return [x for x in input_data if x is not None]\n"
            ),
            "hints": [
                "Consider input validation and empty collections.",
                "Ensure your return value matches the expected type signature."
            ],
            "verification_checklist": [
                "Returns expected data structure",
                "Handles boundary conditions correctly"
            ]
        }

    def _generate_fallback_hint(self, topic: str, level: int, lang: Dict[str, Any]) -> Dict[str, Any]:
        """Fallback hint at specified tier."""
        return {
            "language_code": "en",
            "hint_level": level,
            "hint_text": f"Guidance for {topic} (Level {level}): Focus on step-by-step logic and verify input parameters.",
            "guiding_question": "What state does the program enter before the operation completes?"
        }

    def _get_fallback_tutor_reply(self, message: str, topic_context: Optional[str], lang: Dict[str, Any]) -> str:
        """Fallback tutor reply."""
        topic = topic_context or "this technical topic"
        return f"Thank you for asking about {topic}. Regarding '{message}': Let's break this down into clear steps with practical examples."
