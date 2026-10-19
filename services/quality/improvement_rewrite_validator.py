import re
import logging
from typing import Dict, Any, List, Optional, Set, Tuple
from dataclasses import dataclass, field

from utils.logger import scrub_secrets
from .skill_verifier import SkillVerifier, KNOWN_SAFE_ALIASES
from .metric_guard import MetricGuard

logger = logging.getLogger(__name__)

STATUS_VALID = "VALID"
STATUS_REPAIRED = "REPAIRED"
STATUS_QUARANTINED = "QUARANTINED"

# Number words mapped to digits
WORD_NUMBERS: Dict[str, int] = {
    "zero": 0, "one": 1, "two": 2, "three": 3, "four": 4, "five": 5,
    "six": 6, "seven": 7, "eight": 8, "nine": 9, "ten": 10,
    "eleven": 11, "twelve": 12, "thirteen": 13, "fourteen": 14, "fifteen": 15,
    "twenty": 20, "thirty": 30, "forty": 40, "fifty": 50,
    "hundred": 100, "thousand": 1000
}

# Known software, cloud, and engineering technologies to guard against ungrounded hallucination
KNOWN_TECH_CATALOGUE: Set[str] = {
    # Languages
    "python", "javascript", "typescript", "java", "c", "c++", "cpp", "c#", "csharp",
    "golang", "go", "rust", "ruby", "php", "swift", "kotlin", "scala", "dart",
    "html", "html5", "css", "css3", "sql", "bash", "shell", "powershell", "solidity",
    # Frontend & Backend Frameworks / Libraries
    "react", "react.js", "reactjs", "angular", "angularjs", "vue", "vue.js", "vuejs",
    "svelte", "next.js", "nextjs", "nuxt", "node", "node.js", "nodejs", "express",
    "express.js", "nestjs", "django", "flask", "fastapi", "spring", "spring boot",
    "asp.net", "rails", "laravel", "pymupdf", "pandas", "numpy", "scipy", "scikit-learn",
    "tensorflow", "pytorch", "keras", "opencv", "jquery", "bootstrap", "tailwind",
    # Databases & Queues
    "postgresql", "postgres", "mysql", "sqlite", "mongodb", "mongo", "redis",
    "cassandra", "dynamodb", "oracle", "sql server", "elasticsearch", "firebase",
    "snowflake", "bigquery", "redshift", "kafka", "rabbitmq", "activemq",
    # Cloud, DevOps & Architectures
    "aws", "amazon web services", "gcp", "google cloud", "azure", "docker",
    "kubernetes", "k8s", "terraform", "ansible", "jenkins", "git", "github",
    "gitlab", "linux", "nginx", "apache", "graphql", "rest", "grpc"
}

# Safe technology alias expansions (e.g. HTML in resume allows HTML5 in rewrite)
SAFE_TECH_EXPANSIONS: Dict[str, Set[str]] = {
    "html5": {"html", "html5"},
    "css3": {"css", "css3"},
    "es6": {"javascript", "js", "es6"},
    "python3": {"python", "python3", "python 3"},
}

# Regex patterns for metrics and measurable claims requiring resume proof
RE_PERCENTAGE = re.compile(r'\b\d+(?:\.\d+)?%', re.IGNORECASE)
RE_MULTIPLIER = re.compile(r'\b\d+(?:\.\d+)?x\b|\b\d+-fold\b', re.IGNORECASE)
RE_CURRENCY = re.compile(r'\$\s*\d+(?:,\d{3})*(?:\.\d+)?\s*(?:k|m|b|million|billion)?\b', re.IGNORECASE)
RE_SCALE = re.compile(r'\b\d+(?:,\d{3})*(?:\.\d+)?\s*(?:k|m|b|million|billion)\+?\b', re.IGNORECASE)
RE_COUNT_NOUN = re.compile(
    r'\b(?:\d+|one|two|three|four|five|six|seven|eight|nine|ten)\s+'
    r'(?:major\s+|different\s+|distinct\s+)?'
    r'(?:browsers?|users?|clients?|customers?|records?|requests?|events?|rows?|projects?|'
    r'months?|years?|weeks?|days?|hours?|teams?|engineers?|developers?|servers?|nodes?|'
    r'clusters?|microservices?|apis?|endpoints?|features?)\b',
    re.IGNORECASE
)
RE_STANDALONE_INT = re.compile(r'\b\d+\b')

# Patterns for speculative outcome / impact clauses that LLMs often append without evidence
SPECULATIVE_OUTCOME_CLAUSES = [
    re.compile(r'[,;]?\s*(?:ensuring|guaranteeing|achieving|delivering|driving|resulting in|yielding)\s+[^.,;]+', re.IGNORECASE),
    re.compile(r'[,;]?\s*with\s+(?:100%|\d+%)\s+[^.,;]+', re.IGNORECASE),
    re.compile(r'[,;]?\s*achieving\s+[^.,;]+', re.IGNORECASE),
    re.compile(r'[,;]?\s*(?:improving|increasing|reducing|decreasing|optimizing|boosting|enhancing|accelerating)\s+[^.,;]+', re.IGNORECASE),
]

# Sensitive outcome keywords that cannot be introduced if absent from the resume
SPECULATIVE_OUTCOME_KEYWORDS = [
    "mobile responsiveness",
    "mobile compatibility",
    "cross-browser compatibility",
    "cross-browser testing",
    "cross-browser",
    "user engagement",
    "user satisfaction",
    "response times",
    "response time",
    "query response",
    "conversion rate",
    "retention rate",
    "efficiency by",
    "performance by",
    "latency by",
    "throughput by",
    "uptime",
    "zero downtime"
]


@dataclass
class RewriteValidationResult:
    is_valid: bool
    status: str  # VALID | REPAIRED | QUARANTINED
    repaired_rewrite: str
    original_rewrite: str
    original_bullet: str
    unsupported_metrics: List[str] = field(default_factory=list)
    unsupported_technologies: List[str] = field(default_factory=list)
    unsupported_outcomes: List[str] = field(default_factory=list)
    recommendation_note: Optional[str] = None
    was_repaired: bool = False
    was_quarantined: bool = False
    details: str = ""


class ImprovementRewriteValidator:
    """
    Phase 6 Deterministic Quality Gate Validator for Improvement Agent Rewrites.
    Enforces strict grounding for bullet rewrites (Google XYZ / Action-Metric-Outcome format):
      1. Every number, percentage, count, and metric must be verified against the resume.
      2. No new ungrounded technologies can be invented.
      3. No speculative outcomes can be asserted as accomplished facts.
      4. Safe deterministic repair or quarantine fallback to original bullet.
      5. Distinguishes fact-grounded rewrites from coaching recommendations.
    """

    def __init__(self):
        self.skill_verifier = SkillVerifier()
        self.metric_guard = MetricGuard()

    def _get_resume_corpus(self, structured_resume: Dict[str, Any]) -> str:
        """Assemble full lowercased text corpus of candidate resume."""
        clean_text = structured_resume.get("clean_text") or ""
        sections_dict = structured_resume.get("sections", {}) or {}
        sections_text = " ".join(str(v) for v in sections_dict.values() if v)
        return (clean_text + " " + sections_text).lower()

    def _is_number_supported(self, num_str: str, corpus: str, original_bullet: str) -> bool:
        """Check if an explicit number or quantity appears anywhere in the resume text."""
        norm_corpus = corpus.replace(',', '')
        norm_orig = original_bullet.lower().replace(',', '')

        # Direct number check
        if num_str in norm_corpus or num_str in norm_orig:
            return True

        # Word number equivalent
        if num_str.isdigit():
            val = int(num_str)
            for word, digit in WORD_NUMBERS.items():
                if digit == val and (word in norm_corpus or word in norm_orig):
                    return True

        return False

    def extract_metrics(self, text: str) -> List[str]:
        """Extract all candidate metric, count, percentage, and scale claims."""
        if not text:
            return []
        found = []
        for pat in [RE_PERCENTAGE, RE_MULTIPLIER, RE_CURRENCY, RE_SCALE, RE_COUNT_NOUN]:
            for m in pat.findall(text):
                m_clean = m.strip()
                if m_clean and m_clean.lower() not in [x.lower() for x in found]:
                    found.append(m_clean)
        return found

    def detect_unsupported_metrics(
        self,
        rewrite_text: str,
        corpus: str,
        original_bullet: str
    ) -> List[str]:
        """Identify metrics in the rewrite that are absent from the resume."""
        metrics = self.extract_metrics(rewrite_text)
        unsupported = []
        clean_corpus = corpus.lower()
        clean_orig = original_bullet.lower()

        for m in metrics:
            m_lower = m.lower()
            # If the exact metric phrase appears in corpus or original bullet, it is supported
            if m_lower in clean_corpus or m_lower in clean_orig:
                continue

            # Check individual numbers in the metric (e.g., '100%' -> '100')
            digits = re.findall(r'\d+', m)
            if digits:
                core_num = digits[0]
                if not self._is_number_supported(core_num, clean_corpus, clean_orig):
                    unsupported.append(m)
                    continue

            # Check word numbers (e.g. 'three browsers' -> 'three', 'browser')
            words = m_lower.split()
            word_num = None
            for w in words:
                if w in WORD_NUMBERS:
                    word_num = w
                    break
            if word_num:
                digit_val = str(WORD_NUMBERS[word_num])
                if not self._is_number_supported(digit_val, clean_corpus, clean_orig) and word_num not in clean_corpus:
                    unsupported.append(m)
                    continue

            # Check if key noun exists in resume
            noun_match = re.search(r'\b(browsers?|users?|clients?|customers?|records?|projects?)\b', m_lower)
            if noun_match:
                noun_core = noun_match.group(1).rstrip('s')
                if noun_core not in clean_corpus:
                    unsupported.append(m)
                    continue

        return unsupported

    def detect_unsupported_technologies(
        self,
        rewrite_text: str,
        corpus: str,
        original_bullet: str
    ) -> List[str]:
        """Detect technologies introduced in the rewrite that do not appear in the resume."""
        unsupported = []
        clean_corpus = corpus.lower()
        clean_orig = original_bullet.lower()
        clean_rewrite = rewrite_text.lower()

        # Tokenize rewrite to words and bigrams
        words = re.findall(r'\b[a-z0-9\.\+#]+(?:\.[a-z]+)?\b', clean_rewrite)

        for tech in KNOWN_TECH_CATALOGUE:
            tech_lower = tech.lower()
            # Check if tech appears as whole word/phrase in rewrite
            pattern = r'\b' + re.escape(tech_lower) + r'\b'
            if re.search(pattern, clean_rewrite):
                # Check if tech appears in corpus or original bullet
                if tech_lower in clean_corpus or tech_lower in clean_orig:
                    continue

                # Check safe expansions (e.g. HTML5 allowed if HTML is present)
                if tech_lower in SAFE_TECH_EXPANSIONS:
                    base_supported = any(base in clean_corpus for base in SAFE_TECH_EXPANSIONS[tech_lower])
                    if base_supported:
                        continue

                # Check safe alias mappings from SkillVerifier
                alias_supported = False
                for canonical, aliases in KNOWN_SAFE_ALIASES.items():
                    if tech_lower in aliases:
                        if canonical in clean_corpus or any(a in clean_corpus for a in aliases):
                            alias_supported = True
                            break
                if alias_supported:
                    continue

                unsupported.append(tech)

        return unsupported

    def detect_unsupported_outcomes(
        self,
        rewrite_text: str,
        corpus: str,
        original_bullet: str
    ) -> List[str]:
        """Detect outcome/performance claims introduced in rewrite without resume evidence."""
        unsupported = []
        clean_corpus = corpus.lower()
        clean_orig = original_bullet.lower()
        clean_rewrite = rewrite_text.lower()

        for kw in SPECULATIVE_OUTCOME_KEYWORDS:
            if kw in clean_rewrite:
                if kw not in clean_corpus and kw not in clean_orig:
                    unsupported.append(kw)

        return unsupported

    def attempt_deterministic_repair(
        self,
        original_bullet: str,
        generated_rewrite: str,
        corpus: str
    ) -> Optional[str]:
        """
        Attempt to repair the rewrite deterministically by stripping unsupported clauses
        and adjectives while preserving verified action verbs and supported facts.
        """
        repaired = generated_rewrite.strip()

        # 1. Strip speculative outcome clauses (e.g. ', ensuring 100% mobile responsiveness...')
        for pat in SPECULATIVE_OUTCOME_CLAUSES:
            repaired = pat.sub('', repaired)

        # 2. Strip speculative adjectives that were ungrounded
        for kw in ["responsive", "cross-browser"]:
            if kw not in corpus and kw not in original_bullet.lower():
                repaired = re.sub(r'\b' + re.escape(kw) + r'\s+', '', repaired, flags=re.IGNORECASE)

        # 3. Clean up punctuation and whitespace
        repaired = re.sub(r'\s*,\s*\.', '.', repaired)
        repaired = re.sub(r'\s{2,}', ' ', repaired).strip()
        if not repaired.endswith('.'):
            repaired += '.'

        # 4. Verify repaired sentence quality and grounding
        repaired_metrics = self.detect_unsupported_metrics(repaired, corpus, original_bullet)
        repaired_techs = self.detect_unsupported_technologies(repaired, corpus, original_bullet)
        repaired_outcomes = self.detect_unsupported_outcomes(repaired, corpus, original_bullet)

        if repaired_metrics or repaired_techs or repaired_outcomes:
            return None

        # Ensure sentence has substantive content and isn't truncated to a fragment
        if len(repaired.split()) < 4 or len(repaired) < 20:
            return None

        return repaired

    def validate_rewrite(
        self,
        original_bullet: str,
        generated_rewrite: str,
        structured_resume: Dict[str, Any]
    ) -> RewriteValidationResult:
        """
        Validate an individual bullet rewrite against resume evidence.
        Returns a structured RewriteValidationResult.
        """
        clean_orig = (original_bullet or "").strip()
        clean_gen = (generated_rewrite or "").strip()

        if not clean_gen:
            return RewriteValidationResult(
                is_valid=True,
                status=STATUS_VALID,
                repaired_rewrite=clean_orig,
                original_rewrite="",
                original_bullet=clean_orig,
                details="Empty rewrite provided; preserved original bullet."
            )

        corpus = self._get_resume_corpus(structured_resume)

        # 1. Detect ungrounded elements
        unsupported_metrics = self.detect_unsupported_metrics(clean_gen, corpus, clean_orig)
        unsupported_techs = self.detect_unsupported_technologies(clean_gen, corpus, clean_orig)
        unsupported_outcomes = self.detect_unsupported_outcomes(clean_gen, corpus, clean_orig)

        has_violations = bool(unsupported_metrics or unsupported_techs or unsupported_outcomes)

        if not has_violations:
            return RewriteValidationResult(
                is_valid=True,
                status=STATUS_VALID,
                repaired_rewrite=clean_gen,
                original_rewrite=clean_gen,
                original_bullet=clean_orig,
                details="Rewrite is fully grounded in resume evidence."
            )

        # 2. Formulate helpful recommendation note
        note_parts = []
        if unsupported_metrics:
            note_parts.append(f"metrics like {', '.join(unsupported_metrics)}")
        if unsupported_outcomes:
            note_parts.append(f"outcomes like {', '.join(unsupported_outcomes)}")
        if unsupported_techs:
            note_parts.append(f"technologies like {', '.join(unsupported_techs)}")

        reasons_text = " and ".join(note_parts)
        recommendation_note = (
            f"Consider quantifying {reasons_text} in your resume only if verified by actual project testing or outcomes."
        )

        # 3. Attempt Deterministic Repair (Option A)
        repaired_text = self.attempt_deterministic_repair(clean_orig, clean_gen, corpus)

        if repaired_text:
            logger.info(f"[ImprovementRewriteValidator] Deterministically repaired rewrite: '{clean_gen}' -> '{repaired_text}'")
            return RewriteValidationResult(
                is_valid=True,
                status=STATUS_REPAIRED,
                repaired_rewrite=repaired_text,
                original_rewrite=clean_gen,
                original_bullet=clean_orig,
                unsupported_metrics=unsupported_metrics,
                unsupported_technologies=unsupported_techs,
                unsupported_outcomes=unsupported_outcomes,
                recommendation_note=recommendation_note,
                was_repaired=True,
                was_quarantined=False,
                details=f"Unsupported {reasons_text} safely removed; verified content preserved."
            )

        # 4. Fallback to Original Bullet (Option B - Quarantine)
        logger.warning(
            f"[ImprovementRewriteValidator] Quarantined fabricated rewrite. "
            f"Unsupported: {reasons_text}. Falling back to original bullet."
        )
        return RewriteValidationResult(
            is_valid=False,
            status=STATUS_QUARANTINED,
            repaired_rewrite=clean_orig,
            original_rewrite=clean_gen,
            original_bullet=clean_orig,
            unsupported_metrics=unsupported_metrics,
            unsupported_technologies=unsupported_techs,
            unsupported_outcomes=unsupported_outcomes,
            recommendation_note=recommendation_note,
            was_repaired=False,
            was_quarantined=True,
            details=f"Rewrite contained unrepairable unsupported {reasons_text}; restored original bullet evidence."
        )

    def validate_bullet_guidance(
        self,
        bullets: List[Dict[str, Any]],
        structured_resume: Dict[str, Any]
    ) -> Tuple[List[Dict[str, Any]], List[Dict[str, Any]], List[Dict[str, Any]]]:
        """
        Validate all bullet points in high_leverage_bullet_guidance.
        Returns:
            (validated_bullets, quarantine_logs, synthetic_recommendations)
        """
        validated_bullets = []
        quarantine_logs = []
        new_recommendations = []

        for b in bullets:
            if not isinstance(b, dict):
                continue

            orig_bullet = str(b.get("current_bullet_evidence", ""))
            suggestion = str(b.get("suggestion", ""))

            res = self.validate_rewrite(
                original_bullet=orig_bullet,
                generated_rewrite=suggestion,
                structured_resume=structured_resume
            )

            # Update the suggestion to the safe verified version
            b["suggestion"] = res.repaired_rewrite
            b["grounding_status"] = res.status
            if res.was_repaired or res.was_quarantined:
                b["repaired"] = res.was_repaired
                b["quarantined"] = res.was_quarantined

            if res.recommendation_note:
                b["recommendation_note"] = res.recommendation_note
                new_recommendations.append({
                    "recommendation": res.recommendation_note,
                    "reason": "ResumeAI Quality Gate: Fact-checked bullet guidance to ensure only verified claims appear in the rewrite.",
                    "target_section": "experience",
                    "source_section": "experience"
                })

            if res.was_repaired or res.was_quarantined:
                quarantine_logs.append({
                    "source_agent": "improvement",
                    "claim_type": "bullet_guidance",
                    "original_rewrite": res.original_rewrite,
                    "repaired_rewrite": res.repaired_rewrite,
                    "status": "repaired" if res.was_repaired else "quarantined",
                    "unsupported_metrics": res.unsupported_metrics,
                    "unsupported_technologies": res.unsupported_technologies,
                    "unsupported_outcomes": res.unsupported_outcomes,
                    "reason": res.details
                })

            validated_bullets.append(b)

        return validated_bullets, quarantine_logs, new_recommendations
