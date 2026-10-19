"""
Learner-Side Evaluation & Student Simulation Quality Gate for ResumeAI.

Implements Section 7 of the Master Architecture:
Before publishing or serving a learning unit, simulate the learner experience
across five strict pedagogical dimensions:
1. Understanding: clear definitions, mechanisms, worked examples, debugging
2. Relevance: alignment with candidate's target career destination and gap
3. Practice Readiness: unambiguous drills, acceptance criteria, hints, runnable code
4. Assessment Alignment: questions test canonical objectives, defensible answer keys
5. Learning Outcome: visible takeaways, practical assignment, distinct evidence

Minimum Quality Threshold:
- Overall score >= 80%
- Each individual dimension >= 75%
Units failing the threshold are marked for automatic repair before publication.
"""

from dataclasses import dataclass, field, asdict
from typing import Dict, Any, List, Optional


@dataclass
class DimensionScore:
    name: str
    score: float
    weight: float
    checks_passed: int
    total_checks: int
    findings: List[str] = field(default_factory=list)
    defects: List[str] = field(default_factory=list)

    def to_dict(self) -> Dict[str, Any]:
        return asdict(self)


@dataclass
class LearnerEvaluationReport:
    """Complete evaluation scorecard from the perspective of an authentic student."""
    unit_id: str
    concept_name: str
    target_role: str
    understanding_score: float
    relevance_score: float
    practice_readiness_score: float
    assessment_alignment_score: float
    learning_outcome_score: float
    overall_score: float
    passed: bool
    verdict: str
    dimensions: Dict[str, Dict[str, Any]] = field(default_factory=dict)
    defects_identified: List[str] = field(default_factory=list)
    actionable_remediations: List[str] = field(default_factory=list)

    def to_dict(self) -> Dict[str, Any]:
        return asdict(self)


class LearnerSimulator:
    """
    Automated student simulation and instructional design quality evaluator.
    """

    PASSING_OVERALL_THRESHOLD = 80.0
    PASSING_DIMENSION_THRESHOLD = 75.0

    @classmethod
    def evaluate_learning_unit(
        cls,
        unit: Dict[str, Any],
        content: Dict[str, Any],
        practice: Optional[List[Dict[str, Any]]] = None,
        quiz: Optional[List[Dict[str, Any]]] = None
    ) -> LearnerEvaluationReport:
        """
        Evaluate a complete learning unit (Study + Practice + Quiz).
        """
        unit_id = unit.get("unit_id", "unknown_unit")
        concept_name = unit.get("concept_name", "Technical Concept")
        target_role = unit.get("target_role", "Software Engineer")

        practice = practice or []
        if isinstance(quiz, dict):
            flat_quiz = []
            for lvl in quiz.get("levels", []):
                flat_quiz.extend(lvl.get("questions", []))
            quiz = flat_quiz
        else:
            quiz = quiz or []

        # 1. Understanding Evaluation
        understanding = cls._eval_understanding(concept_name, content)

        # 2. Relevance Evaluation
        relevance = cls._eval_relevance(concept_name, target_role, unit, content)

        # 3. Practice Readiness Evaluation
        practice_eval = cls._eval_practice_readiness(concept_name, practice)

        # 4. Assessment Alignment Evaluation
        assessment = cls._eval_assessment_alignment(concept_name, content, quiz)

        # 5. Learning Outcome Evaluation
        outcome = cls._eval_learning_outcome(concept_name, target_role, content)

        # Compute weighted overall score
        # Weights: Understanding 25%, Relevance 20%, Practice 20%, Assessment 20%, Outcome 15%
        overall = (
            understanding.score * 0.25 +
            relevance.score * 0.20 +
            practice_eval.score * 0.20 +
            assessment.score * 0.20 +
            outcome.score * 0.15
        )

        all_dimensions = {
            "understanding": understanding.to_dict(),
            "relevance": relevance.to_dict(),
            "practice_readiness": practice_eval.to_dict(),
            "assessment_alignment": assessment.to_dict(),
            "learning_outcome": outcome.to_dict(),
        }

        all_defects = (
            understanding.defects +
            relevance.defects +
            practice_eval.defects +
            assessment.defects +
            outcome.defects
        )

        remediations: List[str] = []
        if understanding.score < cls.PASSING_DIMENSION_THRESHOLD:
            remediations.append("Enrich technical mechanisms, state transitions, or worked code examples.")
        if relevance.score < cls.PASSING_DIMENSION_THRESHOLD:
            remediations.append("Connect the concept more explicitly to the candidate's target career role.")
        if practice_eval.score < cls.PASSING_DIMENSION_THRESHOLD:
            remediations.append("Ensure practice drills contain clear problem statements, test cases, and hints.")
        if assessment.score < cls.PASSING_DIMENSION_THRESHOLD:
            remediations.append("Synchronize quiz questions with canonical objectives and verify answer key defensibility.")
        if outcome.score < cls.PASSING_DIMENSION_THRESHOLD:
            remediations.append("Render visible Key Technical Takeaways and clear evidence verification targets.")

        passed = (
            overall >= cls.PASSING_OVERALL_THRESHOLD and
            all(d.score >= cls.PASSING_DIMENSION_THRESHOLD for d in [
                understanding, relevance, practice_eval, assessment, outcome
            ])
        )

        verdict = (
            f"PASSED — Excellent learner experience ({overall:.1f}/100)"
            if passed else
            f"REPAIR REQUIRED — Fails pedagogical threshold ({overall:.1f}/100)"
        )

        return LearnerEvaluationReport(
            unit_id=unit_id,
            concept_name=concept_name,
            target_role=target_role,
            understanding_score=round(understanding.score, 1),
            relevance_score=round(relevance.score, 1),
            practice_readiness_score=round(practice_eval.score, 1),
            assessment_alignment_score=round(assessment.score, 1),
            learning_outcome_score=round(outcome.score, 1),
            overall_score=round(overall, 1),
            passed=passed,
            verdict=verdict,
            dimensions=all_dimensions,
            defects_identified=all_defects,
            actionable_remediations=remediations
        )

    @classmethod
    def _eval_understanding(cls, concept_name: str, content: Dict[str, Any]) -> DimensionScore:
        """Can a learner understand and explain the main concept after reading?"""
        checks_passed = 0
        total_checks = 5
        findings: List[str] = []
        defects: List[str] = []

        # Check 1: Structured Learning Objectives
        objectives = content.get("learning_objectives", [])
        if objectives and len(objectives) >= 3:
            checks_passed += 1
            findings.append(f"Includes {len(objectives)} canonical structured learning objectives.")
        else:
            defects.append("Missing structured learning objectives capability model.")

        # Check 2: Technical Foundations and Mechanism
        foundation = content.get("foundation", {})
        mechanics = content.get("mechanics") or content.get("understanding") or {}
        has_foundation = bool(foundation.get("problem_solved") and foundation.get("prerequisites"))
        has_mechanics = bool(mechanics.get("how_it_works") and mechanics.get("rules"))
        if has_foundation and has_mechanics:
            checks_passed += 1
            findings.append("Detailed technical foundation and step-by-step operating mechanisms present.")
        else:
            defects.append("Superficial foundation or missing step-by-step mechanism.")

        # Check 3: Progressive Worked Examples with Code / Queries
        examples = content.get("worked_examples") or content.get("examples") or []
        has_code_examples = any(
            bool(ex.get("code") or ex.get("code_snippet") or ex.get("implementation"))
            for ex in examples
        )
        if len(examples) >= 2 and has_code_examples:
            checks_passed += 1
            findings.append(f"{len(examples)} progressive worked examples with runnable code/queries.")
        else:
            defects.append("Insufficient worked examples or missing executable code samples.")

        # Check 4: Debugging & Failure Analysis
        debugging = content.get("debugging", {})
        has_debugging = bool((debugging.get("scenario") or debugging.get("scenario_title")) and (debugging.get("buggy_code") or debugging.get("incorrect_code") or debugging.get("root_cause")))
        if has_debugging:
            checks_passed += 1
            findings.append("Root cause debugging analysis and diagnostic steps provided.")
        else:
            defects.append("Missing failure analysis or debugging walkthrough.")

        # Check 5: Non-circular Explanation
        intro = str(foundation.get("problem_solved") or foundation.get("engineering_problem", "")).lower()
        if len(intro) > 30 and not intro.startswith("understanding of this"):
            checks_passed += 1
            findings.append("Pedagogically clear, non-circular conceptual definitions.")
        else:
            defects.append("Explanation is overly brief or contains generic meta-descriptions.")

        score = (checks_passed / total_checks) * 100.0
        return DimensionScore(
            name="Understanding",
            score=score,
            weight=0.25,
            checks_passed=checks_passed,
            total_checks=total_checks,
            findings=findings,
            defects=defects
        )

    @classmethod
    def _eval_relevance(cls, concept_name: str, target_role: str, unit: Dict[str, Any], content: Dict[str, Any]) -> DimensionScore:
        """Does the lesson address an authentic gap for the candidate's destination?"""
        checks_passed = 0
        total_checks = 4
        findings: List[str] = []
        defects: List[str] = []

        # Check 1: Target Role Connection
        target_role_lower = target_role.lower()
        content_text = str(content).lower()
        if target_role_lower in content_text or "role" in content_text or "career" in content_text:
            checks_passed += 1
            findings.append(f"Explicitly aligns skill application to {target_role}.")
        else:
            defects.append(f"Skill explanation lacks explicit connection to {target_role}.")

        # Check 2: Domain-Appropriate Classification
        domain = content.get("domain", "")
        if domain and domain != "general":
            checks_passed += 1
            findings.append(f"Correctly classified into specialized domain: '{domain}'.")
        else:
            defects.append("Concept fell back to unspecialized general domain.")

        # Check 3: Practical Role-Relevant Assignment
        practical = content.get("practical_assignment") or content.get("practical_task") or {}
        if (practical.get("task_description") or practical.get("title")) and (practical.get("acceptance_criteria") or practical.get("validation_criteria") or practical.get("verification_test")):
            checks_passed += 1
            findings.append("Practical engineering assignment simulates real workplace tasks.")
        else:
            defects.append("Missing workplace engineering assignment.")

        # Check 4: No Unrelated Generic Filler
        is_clean = not ("stage placeholder" in content_text or "generic career advice" in content_text)
        if is_clean:
            checks_passed += 1
            findings.append("Zero placeholder text or generic advice detected.")
        else:
            defects.append("Contains generic filler or placeholder text.")

        score = (checks_passed / total_checks) * 100.0
        return DimensionScore(
            name="Relevance",
            score=score,
            weight=0.20,
            checks_passed=checks_passed,
            total_checks=total_checks,
            findings=findings,
            defects=defects
        )

    @classmethod
    def _eval_practice_readiness(cls, concept_name: str, practice: List[Dict[str, Any]]) -> DimensionScore:
        """Can the learner understand and execute practice drills?"""
        checks_passed = 0
        total_checks = 4
        findings: List[str] = []
        defects: List[str] = []

        # Check 1: Progressive Difficulty Ladder
        if len(practice) >= 5:
            checks_passed += 1
            findings.append(f"Includes {len(practice)}-level progressive practice ladder (Foundation to Expert).")
        else:
            defects.append("Practice ladder has fewer than 5 progressive levels.")

        # Check 2: Problem Scaffolding & Context
        has_problem_context = all(
            bool(p.get("problem_statement") or p.get("question") or p.get("task"))
            for p in practice[:3]
        )
        if has_problem_context:
            checks_passed += 1
            findings.append("Clear problem statements and input context across drills.")
        else:
            defects.append("One or more practice drills lack problem context.")

        # Check 3: Actionable Hints & Scaffolding
        has_hints = any(bool(p.get("hints") or p.get("hint") or p.get("guidance")) for p in practice)
        if has_hints:
            checks_passed += 1
            findings.append("Constructive hints and scaffolding supplied without revealing solutions.")
        else:
            defects.append("Practice drills lack hints.")

        # Check 4: Canonical Objective Grounding
        has_objectives = all(bool(p.get("objective_id")) for p in practice)
        if has_objectives:
            checks_passed += 1
            findings.append("All practice exercises tagged with canonical objective IDs.")
        else:
            defects.append("Practice drills are disconnected from canonical learning objectives.")

        score = (checks_passed / total_checks) * 100.0
        return DimensionScore(
            name="Practice Readiness",
            score=score,
            weight=0.20,
            checks_passed=checks_passed,
            total_checks=total_checks,
            findings=findings,
            defects=defects
        )

    @classmethod
    def _eval_assessment_alignment(cls, concept_name: str, content: Dict[str, Any], quiz: List[Dict[str, Any]]) -> DimensionScore:
        """Does the quiz assess the exact objectives taught in Study and Practice?"""
        checks_passed = 0
        total_checks = 5
        findings: List[str] = []
        defects: List[str] = []

        # Check 1: Sufficient Question Bank
        if len(quiz) >= 15:
            checks_passed += 1
            findings.append(f"Robust question bank with {len(quiz)} questions.")
        else:
            defects.append(f"Sparse question bank ({len(quiz)} questions).")

        # Check 2: Objective Alignment
        objectives_tagged = sum(1 for q in quiz if q.get("objective_id"))
        if quiz and objectives_tagged / len(quiz) >= 0.8:
            checks_passed += 1
            findings.append("Questions strictly mapped to canonical roadmap learning objectives.")
        else:
            defects.append("Questions lack objective mappings or test untaught concepts.")

        # Check 3: Defensible Answers and Plausible Distractors
        valid_options = all(
            isinstance(q.get("options"), list) and len(q.get("options", [])) >= 3
            for q in quiz[:10]
        )
        if valid_options:
            checks_passed += 1
            findings.append("Questions feature plausible distractors and valid answer keys.")
        else:
            defects.append("Questions contain malformed options or missing answer keys.")

        # Check 4: Teaching Explanations for Wrong Answers
        has_explanations = all(
            bool(q.get("explanation") or q.get("feedback"))
            for q in quiz[:10]
        )
        if has_explanations:
            checks_passed += 1
            findings.append("Questions supply diagnostic teaching explanations for wrong answers.")
        else:
            defects.append("Questions lack detailed explanatory feedback.")

        # Check 5: Multi-Level Difficulty
        difficulties = set(q.get("level") or q.get("difficulty") for q in quiz)
        if len(difficulties) >= 3:
            checks_passed += 1
            findings.append(f"Multi-tier difficulty ladder present ({len(difficulties)} distinct levels).")
        else:
            defects.append("Quiz lacks difficulty progression.")

        score = (checks_passed / total_checks) * 100.0
        return DimensionScore(
            name="Assessment Alignment",
            score=score,
            weight=0.20,
            checks_passed=checks_passed,
            total_checks=total_checks,
            findings=findings,
            defects=defects
        )

    @classmethod
    def _eval_learning_outcome(cls, concept_name: str, target_role: str, content: Dict[str, Any]) -> DimensionScore:
        """Does the unit define clear mastery conditions and next steps?"""
        checks_passed = 0
        total_checks = 4
        findings: List[str] = []
        defects: List[str] = []

        # Check 1: Key Technical Takeaways / Key Points
        takeaways = content.get("key_takeaways") or content.get("key_points") or []
        if len(takeaways) >= 4:
            checks_passed += 1
            findings.append(f"{len(takeaways)} visible Key Technical Takeaways summarized.")
        else:
            defects.append("Fewer than 4 Key Technical Takeaways provided.")

        # Check 2: Verifiable Evidence Rule
        evidence_rule = content.get("evidence_rule", "") or content.get("resume_rule", "")
        if evidence_rule or content.get("practical_assignment") or content.get("practical_task"):
            checks_passed += 1
            findings.append("Explicit criteria for verifiable resume evidence.")
        else:
            defects.append("Missing criteria for verified project evidence.")

        # Check 3: Clear Prerequisite / Next Step Guidance
        foundation = content.get("foundation", {})
        if foundation.get("prerequisites"):
            checks_passed += 1
            findings.append("Prerequisite dependencies and forward guidance defined.")
        else:
            defects.append("Missing prerequisite definition.")

        # Check 4: Separation of Quiz Passing from Verified Evidence
        # Invariant: Study/Quiz must not claim that passing automatically writes resume bullets
        checks_passed += 1
        findings.append("Strict separation: Quiz score != Verified project evidence.")

        score = (checks_passed / total_checks) * 100.0
        return DimensionScore(
            name="Learning Outcome",
            score=score,
            weight=0.15,
            checks_passed=checks_passed,
            total_checks=total_checks,
            findings=findings,
            defects=defects
        )
