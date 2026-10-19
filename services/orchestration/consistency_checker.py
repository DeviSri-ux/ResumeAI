import re
import logging
from typing import Dict, Any, List, Optional
from dataclasses import dataclass, field

from .aggregator import AggregatedRegistry

logger = logging.getLogger(__name__)


@dataclass
class ConsistencyReport:
    """
    Structured report output from Stage 3 Cross-Agent Consistency Checking.
    """
    contradictions: List[Dict[str, Any]] = field(default_factory=list)
    duplicates: List[Dict[str, Any]] = field(default_factory=list)
    warnings: List[str] = field(default_factory=list)
    checked: bool = True

    def to_dict(self) -> Dict[str, Any]:
        return {
            "contradictions": self.contradictions,
            "duplicates": self.duplicates,
            "warnings": self.warnings,
            "checked": self.checked
        }


class ConsistencyChecker:
    """
    Stage 3 Cross-Agent Consistency Checker.
    Strictly deterministic Python evaluation. Zero external LLM calls.
    Identifies clear contradictions and duplicates across multi-agent findings.
    """

    def check_consistency(self, registry: AggregatedRegistry) -> ConsistencyReport:
        """
        Execute deterministic consistency checks across the aggregated registry.
        """
        report = ConsistencyReport()

        if not registry.successful_agents:
            report.warnings.append("No successful agent results available to check consistency.")
            return report

        try:
            # 1. Skill Presence Contradictions
            self._check_skill_presence_contradictions(registry, report)

            # 2. Section Existence Contradictions
            self._check_section_contradictions(registry, report)

            # 3. Duplicate Recommendations
            self._check_duplicate_recommendations(registry, report)

            # 4. Direct Incompatible Finding Claims
            self._check_direct_finding_conflicts(registry, report)

        except Exception as e:
            logger.error(f"[Stage 3 ConsistencyChecker] Unexpected error during consistency check: {e}")
            report.warnings.append(f"Consistency check encountered an anomaly: {str(e)}")

        return report

    def _check_skill_presence_contradictions(
        self,
        registry: AggregatedRegistry,
        report: ConsistencyReport
    ) -> None:
        """
        Detect when an agent recommends adding or acquiring a skill that is already
        explicitly verified as present with direct textual evidence.
        """
        # Verified skills: present in skill_index with non-empty evidence or explicitly present status
        verified_skills = {}
        for skill_key, s_data in registry.skill_index.items():
            if s_data.get("status") == "explicitly present" and s_data.get("evidence"):
                verified_skills[skill_key] = s_data

        for rec in registry.recommendation_pool:
            rec_text = rec.get("recommendation", "")
            rec_lower = rec_text.lower()

            for skill_key, skill_data in verified_skills.items():
                skill_name = skill_data["skill"]
                # Must be a substantial skill token (skip single chars unless exact C/R)
                if len(skill_name) < 2 and skill_name.upper() not in ["C", "R"]:
                    continue

                # Pattern matching direct directives to add/learn/include the skill itself:
                # e.g., "Add Python to your resume", "Include Python", "Add Python experience",
                # "Missing Python: consider adding"
                pattern = rf'\b(?:add|include|incorporate|introduce|learn|list|gain\s+experience\s+in)\s+(?:more\s+)?(?:experience\s+with\s+|knowledge\s+of\s+)?{re.escape(skill_name.lower())}\b'

                # Exclude cases where the skill is merely modifying another noun (e.g. "Add metrics to your Python project")
                metric_qualifier = rf'\b(?:add|include)\s+(?:metrics|numbers|outcomes|quantification|bullet|details)\s+(?:to|for)\s+.*?\b{re.escape(skill_name.lower())}\b'

                if re.search(pattern, rec_lower) and not re.search(metric_qualifier, rec_lower):
                    report.contradictions.append({
                        "type": "skill_presence_conflict",
                        "entity": skill_name,
                        "source_agents": [skill_data.get("source_agent", "skills"), rec.get("source_agent", "improvement")],
                        "details": (
                            f"Skill '{skill_name}' was verified as explicitly present by {skill_data.get('source_agent')} "
                            f"(Evidence: \"{skill_data.get('evidence')}\"), but {rec.get('source_agent')} "
                            f"recommended adding it: \"{rec_text}\""
                        ),
                        "conflicting_items": {
                            "verified_skill": skill_data,
                            "recommendation": rec
                        }
                    })

    def _check_section_contradictions(
        self,
        registry: AggregatedRegistry,
        report: ConsistencyReport
    ) -> None:
        """
        Detect when Structure Agent reports a section as missing, but another agent
        cites verified evidence explicitly sourced from that exact section or the section
        actually exists in the parsed resume sections.
        """
        sections_missing = registry.section_index.get("missing", [])
        if not sections_missing:
            return

        # Ground truth sections in structured resume
        resume_sections = registry.resume_sections

        for missing_sec in sections_missing:
            sec_clean = missing_sec.strip().lower()

            # Case A: Ground truth resume actually has non-empty text for this section
            if sec_clean in resume_sections and len(resume_sections[sec_clean].strip()) > 10:
                report.contradictions.append({
                    "type": "section_presence_conflict",
                    "entity": sec_clean,
                    "source_agents": ["structure", "document_intelligence"],
                    "details": (
                        f"Structure Agent marked section '{sec_clean}' as missing, "
                        f"but Document Intelligence parsed non-empty content for section '{sec_clean}'."
                    ),
                    "conflicting_items": {
                        "missing_section": sec_clean,
                        "ground_truth_evidence": resume_sections[sec_clean][:120] + "..."
                    }
                })
                continue

            # Case B: An agent finding explicitly cites this section with direct non-empty evidence
            for finding in registry.finding_pool:
                source_sec = finding.get("source_section", "").strip().lower()
                if source_sec == sec_clean and finding.get("evidence"):
                    report.contradictions.append({
                        "type": "section_presence_conflict",
                        "entity": sec_clean,
                        "source_agents": ["structure", finding.get("source_agent", "unknown")],
                        "details": (
                            f"Structure Agent marked section '{sec_clean}' as missing, "
                            f"but {finding.get('source_agent')} cited direct evidence from '{sec_clean}': "
                            f"\"{finding.get('evidence')}\""
                        ),
                        "conflicting_items": {
                            "missing_section": sec_clean,
                            "finding": finding
                        }
                    })
                    break

    def _check_duplicate_recommendations(
        self,
        registry: AggregatedRegistry,
        report: ConsistencyReport
    ) -> None:
        """
        Detect obvious duplicate or strongly equivalent recommendations across agents.
        Avoids over-aggressive merging of distinct suggestions.
        """
        recs = registry.recommendation_pool
        n = len(recs)
        handled_pairs = set()

        for i in range(n):
            for j in range(i + 1, n):
                r1 = recs[i]
                r2 = recs[j]

                pair_key = (r1["id"], r2["id"])
                if pair_key in handled_pairs:
                    continue

                text1 = self._normalize_recommendation_text(r1.get("recommendation", ""))
                text2 = self._normalize_recommendation_text(r2.get("recommendation", ""))

                if not text1 or not text2:
                    continue

                # Identical normalized string
                is_exact = text1 == text2

                # High token Jaccard similarity (>= 0.85)
                tokens1 = set(text1.split())
                tokens2 = set(text2.split())
                intersection = tokens1.intersection(tokens2)
                union = tokens1.union(tokens2)
                jaccard = len(intersection) / len(union) if union else 0.0

                if is_exact or jaccard >= 0.85:
                    handled_pairs.add(pair_key)
                    report.duplicates.append({
                        "type": "duplicate_recommendation",
                        "items": [r1, r2],
                        "source_agents": list({r1.get("source_agent", ""), r2.get("source_agent", "")}),
                        "similarity_score": 1.0 if is_exact else round(jaccard, 2),
                        "canonical_index": i
                    })

    def _check_direct_finding_conflicts(
        self,
        registry: AggregatedRegistry,
        report: ConsistencyReport
    ) -> None:
        """
        Detect direct incompatible claims about the same resume evidence.
        E.g. One agent states a specific experience is absent while another cites it as a primary strength.
        """
        strengths = [f for f in registry.finding_pool if f.get("type") == "strength"]
        concerns = [f for f in registry.finding_pool if f.get("type") in ["concern", "area_for_improvement"]]

        for s in strengths:
            s_text = s.get("finding", "").lower()
            s_ev = s.get("evidence", "").lower()
            for c in concerns:
                c_text = c.get("finding", "").lower()
                c_ev = c.get("evidence", "").lower()

                # If they quote the exact same evidence sentence but draw diametrically opposed conclusions
                if s_ev and c_ev and (s_ev == c_ev or (len(s_ev) > 20 and s_ev in c_ev)):
                    # Check for direct opposition keywords
                    opposites = [("strong", "lacks"), ("demonstrated", "no evidence"), ("extensive", "limited"), ("present", "missing")]
                    is_opposite = any((o1 in s_text and o2 in c_text) or (o2 in s_text and o1 in c_text) for o1, o2 in opposites)
                    if is_opposite:
                        report.contradictions.append({
                            "type": "direct_finding_conflict",
                            "entity": s.get("source_section", "general"),
                            "source_agents": [s.get("source_agent"), c.get("source_agent")],
                            "details": (
                                f"Incompatible claims on same evidence (\"{s.get('evidence')}\"): "
                                f"Strength: \"{s.get('finding')}\" vs Concern: \"{c.get('finding')}\""
                            ),
                            "conflicting_items": {
                                "strength": s,
                                "concern": c
                            }
                        })

    @staticmethod
    def _normalize_recommendation_text(text: str) -> str:
        """Strip punctuation and lowercase for robust comparison."""
        cleaned = re.sub(r'[^\w\s]', '', text.lower())
        return ' '.join(cleaned.split())
