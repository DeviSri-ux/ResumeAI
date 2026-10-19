"""
Multilingual Teaching Engine for ResumeAI.
Provides direct educational generation in the learner's chosen Learning Medium,
preserving technical syntax accuracy while delivering natural explanations,
analogies, runnable practice, progressive hints, and adaptive tutoring.
"""

import json
import logging
import re
from typing import Dict, Any, List, Optional

from services.llm_client import LLMClient
from services.multilingual.language_registry import (
    get_language_info,
    normalize_language_code,
    DEFAULT_LANGUAGE_CODE,
    is_supported_language
)

logger = logging.getLogger(__name__)


class MultilingualTeachingEngine:
    """
    Centralized educational AI engine that generates structured learning content
    directly in the student's chosen Learning Medium.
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
        Generate a pedagogical concept explanation in the learner's selected language.
        Keeps code keywords and syntax executable while explaining naturally in the target language.
        """
        lang = get_language_info(language_code)
        lang_code = lang["code"]
        lang_name = lang["name"]
        native_name = lang["native_name"]
        direction = lang.get("direction", "ltr")

        system_instruction = self._build_system_instruction(
            lang_code=lang_code,
            lang_name=lang_name,
            native_name=native_name,
            direction=direction,
            mode="explanation"
        )

        user_prompt = f"""
Generate an educational lesson and explanation for the following topic:

Topic: {topic}
Target Learner Level: {level}
Target Role: {target_role or "Software Engineering / Technical Professional"}
Skill Gap Context: {skill_gap_context or "Standard core curriculum competency"}
Language to teach in: {lang_name} ({native_name}) [Code: {lang_code}]

JSON Response Schema:
{{
    "language_code": "{lang_code}",
    "language_name": "{lang_name}",
    "topic": "{topic}",
    "learning_objective": "1-sentence objective written in {lang_name}",
    "explanation": "Clear, step-by-step conceptual explanation written in {lang_name}",
    "analogy": "An intuitive real-world analogy written in {lang_name}",
    "key_points": ["Key takeaway 1 in {lang_name}", "Key takeaway 2 in {lang_name}", "Key takeaway 3 in {lang_name}"],
    "runnable_code_example": "Valid executable code snippet (standard Python/JS/SQL/Git commands; DO NOT translate syntax)",
    "code_explanation": "Breakdown of the code snippet written in {lang_name}",
    "practice_question": {{
        "question": "Practice exercise question written in {lang_name}",
        "options": ["Option A in {lang_name}", "Option B in {lang_name}", "Option C in {lang_name}", "Option D in {lang_name}"],
        "correct_index": 0,
        "explanation": "Why this answer is correct written in {lang_name}"
    }},
    "hints": ["Hint 1 in {lang_name}", "Hint 2 in {lang_name}"],
    "next_step": "Recommended next step written in {lang_name}"
}}

Respond with valid JSON only.
"""

        # Call LLM
        res = self.llm_client.generate_structured_analysis(
            prompt=user_prompt,
            system_instruction=system_instruction,
            mock_response=mock_response
        )

        if res.get("success") and res.get("raw_response"):
            parsed = self._safe_parse_json(res["raw_response"])
            if parsed and isinstance(parsed, dict) and "explanation" in parsed:
                parsed["language_code"] = lang_code
                parsed["language_name"] = lang_name
                parsed["direction"] = direction
                if "code_snippet" in parsed and "runnable_code_example" not in parsed:
                    parsed["runnable_code_example"] = parsed["code_snippet"]
                elif "runnable_code_example" in parsed and "code_snippet" not in parsed:
                    parsed["code_snippet"] = parsed["runnable_code_example"]
                return parsed

        # Robust localized fallback
        logger.warning(f"Using structured pedagogical fallback for {topic} in {lang_name}")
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
        and starter code in the learner's selected language.
        """
        lang = get_language_info(language_code)
        lang_code = lang["code"]
        lang_name = lang["name"]
        native_name = lang["native_name"]
        direction = lang.get("direction", "ltr")

        system_instruction = self._build_system_instruction(
            lang_code=lang_code,
            lang_name=lang_name,
            native_name=native_name,
            direction=direction,
            mode="practice"
        )

        user_prompt = f"""
Create a practice exercise for:
Topic: {topic}
Difficulty Level: {level}
Language for instructions and feedback: {lang_name} ({native_name})

JSON Response Schema:
{{
    "language_code": "{lang_code}",
    "topic": "{topic}",
    "exercise_title": "Exercise title in {lang_name}",
    "scenario_instruction": "Clear instructions in {lang_name}",
    "starter_code": "Runnable starter code snippet (valid syntax)",
    "solution_code": "Valid solution code",
    "hints": ["Progressive hint 1 in {lang_name}", "Progressive hint 2 in {lang_name}"],
    "verification_checklist": ["Item 1 in {lang_name}", "Item 2 in {lang_name}"]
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
                parsed["language_code"] = lang_code
                parsed["direction"] = direction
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
        Generate an instructive hint at levels 1, 2, or 3 in the learner's chosen language.
        """
        lang = get_language_info(language_code)
        lang_code = lang["code"]
        lang_name = lang["name"]
        native_name = lang["native_name"]

        system_instruction = self._build_system_instruction(
            lang_code=lang_code,
            lang_name=lang_name,
            native_name=native_name,
            direction=lang.get("direction", "ltr"),
            mode="hint"
        )

        user_prompt = f"""
Provide hint Level {hint_level} (1=gentle nudge, 2=key concept, 3=concrete syntax guidance)
for this practice problem:
Topic: {topic}
Question: {question}
Language: {lang_name} ({native_name})

JSON Response Schema:
{{
    "language_code": "{lang_code}",
    "hint_level": {hint_level},
    "hint_text": "Hint text written directly in {lang_name}",
    "guiding_question": "Socratic reflection question in {lang_name}"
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
                parsed["language_code"] = lang_code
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
        Interactive conversational AI Tutor responding directly in the chosen Learning Medium.
        """
        lang = get_language_info(language_code)
        lang_code = lang["code"]
        lang_name = lang["name"]
        native_name = lang["native_name"]
        direction = lang.get("direction", "ltr")

        system_instruction = (
            f"You are ResumeAI's expert personal tutor teaching directly in {lang_name} ({native_name}).\n"
            f"Teach, explain, and answer questions using natural, supportive, and pedagogical {lang_name}.\n"
            f"Rule 1: Always respond in {lang_name}.\n"
            f"Rule 2: Keep executable code syntax and keywords standard and valid (do not invent fake localized code keywords).\n"
            f"Rule 3: Break complex concepts into clear, encouraging steps.\n"
            f"Rule 4: Provide 2 follow-up exploration questions in {lang_name}."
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

Respond in {lang_name} ({native_name}) in this JSON format:
{{
    "language_code": "{lang_code}",
    "reply": "Your supportive, detailed explanation in {lang_name}",
    "runnable_code_example": "Optional code snippet if relevant, or empty string",
    "follow_up_questions": ["Question 1 in {lang_name}", "Question 2 in {lang_name}"],
    "suggested_next_topic": "Suggested skill in {lang_name}"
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
                parsed["language_code"] = lang_code
                parsed["direction"] = direction
                return parsed

        fallback_reply = self._get_fallback_tutor_reply(message, topic_context, lang)
        return {
            "language_code": lang_code,
            "direction": direction,
            "reply": fallback_reply,
            "tutor_response": fallback_reply,
            "runnable_code_example": "",
            "code_snippet": "",
            "follow_up_questions": [
                f"{topic_context or 'Concept'}: Practice core fundamentals?",
                "Would you like a step-by-step code demonstration?"
            ],
            "suggested_next_topic": topic_context or "Core Foundations"
        }

    # --------------------------------------------------------------------------
    # INTERNAL PROMPT BUILDERS & SAFE PARSERS
    # --------------------------------------------------------------------------

    def _build_system_instruction(
        self,
        lang_code: str,
        lang_name: str,
        native_name: str,
        direction: str,
        mode: str
    ) -> str:
        """
        Constructs strict educational system prompts enforcing direct multilingual generation
        and technical accuracy invariants.
        """
        return (
            f"You are the senior pedagogical AI tutor at ResumeAI.\n"
            f"Your teaching language for this learner is {lang_name} ({native_name}), code '{lang_code}'.\n"
            f"INVARIANTS YOU MUST STRICTLY FOLLOW:\n"
            f"1. DIRECT TEACHING: Teach and explain directly in {lang_name}. Do NOT generate English and translate it; write authentic, clear educational {lang_name}.\n"
            f"2. CODE SYNTAX PRESERVATION: Programming language keywords (e.g. def, class, import, return, function, SELECT, FROM, WHERE), API names, library imports, and command-line syntax MUST REMAIN IN STANDARD RUNNABLE SYNTAX. Never translate executable keywords.\n"
            f"3. EDUCATIONAL CLARITY: Explain concepts, analogies, hints, feedback, and instructions in {lang_name}.\n"
            f"4. SCRIPT DIRECTION: Output script direction is {direction}.\n"
            f"5. NO HALLUCINATIONS: Maintain factual technical accuracy."
        )

    def _safe_parse_json(self, raw_text: str) -> Optional[Dict[str, Any]]:
        """Safely extract and parse JSON object from raw LLM output."""
        if not raw_text or not isinstance(raw_text, str):
            return None

        clean_text = raw_text.strip()
        # Strip markdown fences if present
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

        # Regex search for outermost JSON object
        match = re.search(r'\{.*\}', clean_text, re.DOTALL)
        if match:
            try:
                return json.loads(match.group(0))
            except json.JSONDecodeError:
                pass

        return None

    # --------------------------------------------------------------------------
    # DETERMINISTIC LOCALIZED FALLBACKS
    # --------------------------------------------------------------------------

    def _generate_fallback_explanation(self, topic: str, lang: Dict[str, Any], level: str) -> Dict[str, Any]:
        """Localized educational fallback when LLM is offline or in mock test mode."""
        code = lang["code"]
        name = lang["name"]
        native = lang["native_name"]
        direction = lang.get("direction", "ltr")

        # Language-specific localized greeting & structure
        localizations = {
            "ja": {
                "objective": f"{topic}の基本概念と実践的な使い方を習得します。",
                "explanation": f"{topic}はソフトウェア開発において極めて重要な概念です。基礎構文を正しく理解し、効率的なコード設計を実現しましょう。",
                "analogy": "料理のレシピのように、手順を明確に定義して再利用する仕組みに似ています。",
                "key_points": [
                    f"{topic}のコア構文と命名規則を遵守する",
                    "エラー処理とエッジケースを考慮した実装を行う",
                    "再利用性と保守性の高いクリーンコードを心掛ける"
                ],
                "code_explanation": "上記のコードは標準的な構文に準拠しており、安全に実行可能です。",
                "question": f"{topic}の主な目的は何ですか？",
                "options": ["コードの再利用と構造化", "スタイルの装飾のみ", "実行速度の低下", "不要な記述の増加"],
                "next_step": "実践的な演習課題に取り組んで理解度を深めましょう。"
            },
            "de": {
                "objective": f"Grundlegendes Verständnis und praktische Anwendung von {topic} erlangen.",
                "explanation": f"{topic} ist ein wesentlicher Baustein in der modernen Softwareentwicklung. Durch sauberen Aufbau und standardisierte Syntax wird wartbarer Code gesichert.",
                "analogy": "Vergleichbar mit einem standardisierten Werkzeugkasten: Jedes Element erfüllt eine präzise Funktion.",
                "key_points": [
                    f"Kernprinzipien von {topic} beachten",
                    "Effiziente Fehlerbehandlung implementieren",
                    "Saubere Architektur und Best Practices einhalten"
                ],
                "code_explanation": "Dieses Codebeispiel verwendet standardisierte, ausführbare Syntax.",
                "question": f"Was ist der Hauptvorteil von {topic}?",
                "options": ["Strukturierte Wiederverwendbarkeit", "Nur visuelle Gestaltung", "Langsamerer Programmablauf", "Kein praktischer Nutzen"],
                "next_step": "Nächster Schritt: Vertiefe dein Wissen mit praxisnahen Übungen."
            },
            "ta": {
                "objective": f"{topic} குறித்த அடிப்படை கருத்துக்கள் மற்றும் நடைமுறை பயன்பாட்டை அறிந்துகொள்ளுதல்.",
                "explanation": f"{topic} என்பது மென்பொருள் உருவாக்கத்தில் மிக முக்கியமான கருத்தாகும். தெளிவான கட்டமைப்புடன் நிரல் எழுத இது உதவுகிறது.",
                "analogy": "ஒரு கட்டிடத்திற்கான நிலையான அடித்தளத்தைப் போன்றது.",
                "key_points": [
                    f"{topic} இன் அடிப்படை விதிகளை சரியாக பின்பற்றுதல்",
                    "பிழை கையாளுதலை (Error Handling) முறையாக அமைத்தல்",
                    "பயன்படுத்த எளிதான மற்றும் பாதுகாப்பான நிரலை உருவாக்குதல்"
                ],
                "code_explanation": "இந்த நிரல் துணுக்கு நிலையான தொடரியல் (syntax) விதிகளின்படி இயங்கக்கூடியது.",
                "question": f"{topic} இன் முக்கிய பயன் என்ன?",
                "options": ["மறுபயன்பாடு மற்றும் கட்டமைப்பு", "வடிவமைப்பு மட்டும்", "செயல்திறன் குறைவு", "பயனற்றது"],
                "next_step": "அடுத்த கட்டமாக மாதிரி பயிற்சிகளை செய்து பாருங்கள்."
            },
            "ar": {
                "objective": f"فهم المبادئ الأساسية والتطبيق العملي لمفهوم {topic}.",
                "explanation": f"يعد {topic} من المفاهيم الأساسية في تطوير البرمجيات، حيث يساهم في كتابة كود برمجي منظم وقابل لإعادة الاستخدام.",
                "analogy": "يشبه المخطط المعماري الذي يحدد خطوات البناء بدقة لضمان المتانة.",
                "key_points": [
                    f"فهم البنية الأساسية لـ {topic} وتطبيقها بدقة",
                    "التعامل الفعّال مع الأخطاء والحالات الاستثنائية",
                    "الحفاظ على نظافة الكود البرمجي وسهولة صيانته"
                ],
                "code_explanation": "هذا النموذج البرمجي صالح للتنفيذ ومبني وفق أفضل الممارسات القياسية.",
                "question": f"ما هو الهدف الرئيسي من استخدام {topic}؟",
                "options": ["إعادة استخدام الكود والتنظيم الهيكلي", "المظهر الجمالي فقط", "تقليل سرعة التنفيذ", "لا توجد فائدة"],
                "next_step": "الخطوة التالية: الانتقال إلى حل التمارين التفاعلية لتثبيت المعلومة."
            }
        }

        loc = localizations.get(code, {
            "objective": f"Master the core foundations and practical implementation of {topic}.",
            "explanation": f"{topic} is an essential technical concept. Understanding its mechanics allows you to write resilient, maintainable production software.",
            "analogy": "Like modular building blocks: structured for predictable reusability and scalability.",
            "key_points": [
                f"Adhere to core {topic} idioms and standards",
                "Handle edge cases and execution hygiene",
                "Maintain readable, verified technical architecture"
            ],
            "code_explanation": "This example provides executable, verified syntax with robust structure.",
            "question": f"What is the primary architectural purpose of {topic}?",
            "options": ["Structured reusability and clarity", "Visual decoration only", "Degrading runtime execution", "Unnecessary boilerplate"],
            "next_step": "Proceed to hands-on practice exercises to solidify retention."
        })

        # Provide a runnable standard code example
        code_example = (
            f"# {topic} - Executable Demonstration\n"
            f"def demonstrate_concept(items):\n"
            f"    \"\"\"Demonstrates clean implementation of {topic}.\"\"\"\n"
            f"    return [item for item in items if item is not None]\n\n"
            f"result = demonstrate_concept(['alpha', 'beta', None, 'gamma'])\n"
            f"print(f'Processed: {{result}}')\n"
        )

        return {
            "language_code": code,
            "language_name": name,
            "direction": direction,
            "topic": topic,
            "learning_objective": loc["objective"],
            "explanation": loc["explanation"],
            "analogy": loc["analogy"],
            "key_points": loc["key_points"],
            "runnable_code_example": code_example,
            "code_snippet": code_example,
            "code_explanation": loc["code_explanation"],
            "practice_question": {
                "question": loc["question"],
                "options": loc["options"],
                "correct_index": 0,
                "explanation": loc["key_points"][0]
            },
            "hints": [
                f"{native}: Review fundamental definitions first.",
                f"{native}: Verify input boundaries and output assertions."
            ],
            "next_step": loc["next_step"]
        }

    def _generate_fallback_practice(self, topic: str, lang: Dict[str, Any], level: str) -> Dict[str, Any]:
        """Fallback practice challenge in the specified language."""
        code = lang["code"]
        name = lang["name"]
        direction = lang.get("direction", "ltr")

        if code == "de":
            return {
                "language_code": code,
                "language_name": name,
                "direction": direction,
                "topic": topic,
                "exercise_title": f"{topic} - Praktische Programmierübung ({level})",
                "scenario_instruction": f"Implementiere eine robuste Lösung für {topic}. Achte auf saubere Fehlerbehandlung, standardkonforme Syntax und korrekte Rückgabewerte.",
                "starter_code": (
                    f"# Vervollständige die Implementierung für {topic}\n"
                    f"def solve_problem(input_data):\n"
                    f"    # TODO: Implementiere die Logik hier\n"
                    f"    pass\n"
                ),
                "solution_code": (
                    f"def solve_problem(input_data):\n"
                    f"    if not input_data:\n"
                    f"        return []\n"
                    f"    return [item for item in input_data if item is not None]\n"
                ),
                "hints": [
                    "Prüfe Eingabewerte und behandle leere Sammlungen oder None-Werte zuerst.",
                    "Stelle sicher, dass der Datentyp des Rückgabewerts exakt den Erwartungen entspricht."
                ],
                "verification_checklist": [
                    "Liefert die erwartete Datenstruktur zurück",
                    "Behandelt Grenzfälle und leere Eingaben fehlerfrei"
                ]
            }
        elif code == "ja":
            return {
                "language_code": code,
                "language_name": name,
                "direction": direction,
                "topic": topic,
                "exercise_title": f"{topic} - 実践コーディング課題 ({level})",
                "scenario_instruction": f"{topic}の要件を満たす堅牢な関数を実装してください。標準的な構文規則とエラーハンドリングに留意しましょう。",
                "starter_code": (
                    f"# {topic}の関数を完成させてください\n"
                    f"def solve_problem(input_data):\n"
                    f"    # ここに処理を実装\n"
                    f"    pass\n"
                ),
                "solution_code": (
                    f"def solve_problem(input_data):\n"
                    f"    if not input_data:\n"
                    f"        return []\n"
                    f"    return [x for x in input_data if x is not None]\n"
                ),
                "hints": [
                    "入力値の境界条件と空のコレクションを最初に検証してください。",
                    "戻り値のデータ型が期待される形式と一致していることを確認してください。"
                ],
                "verification_checklist": [
                    "期待されるデータ構造を正しく返す",
                    "エッジケースを安全に処理する"
                ]
            }

        return {
            "language_code": code,
            "language_name": name,
            "direction": direction,
            "topic": topic,
            "exercise_title": f"{topic} - Practical Exercise ({level})",
            "scenario_instruction": f"Implement a resilient function addressing {topic} requirements.",
            "starter_code": (
                f"# Complete the function below\n"
                f"def solve_problem(input_data):\n"
                f"    # Your implementation here\n"
                f"    pass\n"
            ),
            "solution_code": (
                f"def solve_problem(input_data):\n"
                f"    return [x for x in input_data if x]\n"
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
        code = lang["code"]
        if code == "de":
            de_hints = {
                1: ("Analysiere die Kernanforderung und zerlege die Aufgabe in logische Einzelschritte.", "Welcher Zustand muss vor Beginn der Operation erfüllt sein?"),
                2: ("Beachte die Datenstruktur und den Rückgabetyp. Welche Bedingungen müssen für jedes Element geprüft werden?", "Wie reagiert der Code auf leere oder fehlerhafte Eingabewerte?"),
                3: ("Nutze eine iterative Schleife oder Filterfunktion und gib das bereinigte Ergebnis direkt zurück.", "Wird das Resultat im korrekten Format übergeben?")
            }
            hint_txt, guide_q = de_hints.get(level, de_hints[1])
            return {
                "language_code": code,
                "hint_level": level,
                "hint_text": f"Schrittweiser Hinweis (Stufe {level}) zu {topic}: {hint_txt}",
                "guiding_question": guide_q
            }
        elif code == "ja":
            ja_hints = {
                1: ("要件を細かく分解し、入力から出力へのデータフローを確認しましょう。", "処理開始前に確認すべき前提条件は何ですか？"),
                2: ("データ構造とエッジケースを考慮し、空データやNoneの挙動を確認しましょう。", "無効な入力に対してどのように安全に例外を処理しますか？"),
                3: ("標準的な組み込み関数やリスト内包表記を活用してシンプルに記述しましょう。", "関数の戻り値の型は仕様通りですか？")
            }
            hint_txt, guide_q = ja_hints.get(level, ja_hints[1])
            return {
                "language_code": code,
                "hint_level": level,
                "hint_text": f"段階的ヒント (ステップ {level}) - {topic}: {hint_txt}",
                "guiding_question": guide_q
            }

        return {
            "language_code": lang["code"],
            "hint_level": level,
            "hint_text": f"Guidance for {topic} (Level {level}): Focus on step-by-step logic and verify input parameters.",
            "guiding_question": "What state does the program enter before the operation completes?"
        }

    def _get_fallback_tutor_reply(self, message: str, topic_context: Optional[str], lang: Dict[str, Any]) -> str:
        """Fallback tutor reply."""
        code = lang["code"]
        native = lang["native_name"]
        topic = topic_context or "this technical topic"

        if code == "ja":
            return f"「{topic}」についてご質問ありがとうございます。{message}のポイントについて、基本から段階的に確認していきましょう。具体例を見ながら進めます。"
        elif code == "de":
            return f"Vielen Dank für Ihre Frage zu {topic}. Zu Ihrer Frage '{message}': Wir gehen dies Schritt für Schritt durch, um das Verständnis zu sichern."
        elif code == "ta":
            return f"{topic} பற்றிய உங்கள் கேள்விக்கு நன்றி. '{message}' என்பதைப் புரிந்துகொள்ள படிப்படியாகப் பயிற்சிகளை மேற்கொள்வோம்."
        elif code == "ar":
            return f"شكراً لسؤالك حول {topic}. بخصوص استفسارك '{message}': سنقوم بتوضيح هذا المفهوم خطوة بخطوة لضمان الفهم الكامل والتطبيق العملي."
        return f"Thank you for asking about {topic}. Regarding '{message}': Let's break this down into clear steps with practical examples."
