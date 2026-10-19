import re
import logging
from typing import Dict, Any, Optional, Set, List
from dataclasses import dataclass

logger = logging.getLogger(__name__)

STATUS_SUPPORTED = "SUPPORTED"
STATUS_UNGROUNDED = "UNGROUNDED"

# Explicit safe bidirectional / canonical alias mappings
KNOWN_SAFE_ALIASES: Dict[str, Set[str]] = {
    "javascript": {"js", "javascript"},
    "js": {"javascript", "js"},
    "typescript": {"ts", "typescript"},
    "ts": {"typescript", "ts"},
    "postgresql": {"postgres", "postgresql", "psql"},
    "postgres": {"postgresql", "postgres", "psql"},
    "golang": {"go", "golang"},
    "go": {"golang", "go"},
    "kubernetes": {"k8s", "kubernetes"},
    "k8s": {"kubernetes", "k8s"},
    "amazon web services": {"aws", "amazon web services"},
    "aws": {"amazon web services", "aws"},
    "google cloud platform": {"gcp", "google cloud platform", "google cloud"},
    "gcp": {"google cloud platform", "google cloud", "gcp"},
    "react": {"react.js", "reactjs", "react"},
    "react.js": {"react", "reactjs", "react.js"},
    "reactjs": {"react", "react.js", "reactjs"},
    "node.js": {"node", "nodejs", "node.js"},
    "nodejs": {"node.js", "node", "nodejs"},
    "node": {"node.js", "nodejs", "node"},
    "vue.js": {"vue", "vuejs", "vue.js"},
    "vue": {"vue.js", "vuejs", "vue"},
}


@dataclass
class SkillVerificationResult:
    skill: str
    status: str  # SUPPORTED | UNGROUNDED
    matched_term: Optional[str] = None
    is_alias: bool = False
    details: str = ""

    @property
    def is_supported(self) -> bool:
        return self.status == STATUS_SUPPORTED

    @property
    def matched_via(self) -> Optional[str]:
        if not self.is_supported:
            return None
        if self.is_alias and self.matched_term:
            return f"alias:{self.skill.lower()}->{self.matched_term.lower()}"
        return "direct"


class SkillVerifier:
    """
    Phase 6 Deterministic Skill Verification Engine.
    Verifies that extracted candidate skills literally appear in the resume clean text
    or match a known safe alias. Strictly disallows speculative inference (e.g. Flask -> React).
    """

    def verify_skill(
        self,
        skill_name: Optional[str],
        structured_resume: Dict[str, Any]
    ) -> SkillVerificationResult:
        """
        Verify whether the skill is explicitly supported by document clean text.
        """
        if not skill_name or not str(skill_name).strip():
            return SkillVerificationResult(
                skill="",
                status=STATUS_UNGROUNDED,
                details="Skill name is empty or absent."
            )

        clean_skill = str(skill_name).strip()
        skill_lower = clean_skill.lower()
        sections_content = " ".join(str(v) for v in structured_resume.get("sections", {}).values())
        doc_text = ((structured_resume.get("clean_text") or "") + " " + sections_content).lower()

        # 1. Direct whole-word check for candidate skill name
        if self._matches_term(skill_lower, doc_text):
            return SkillVerificationResult(
                skill=clean_skill,
                status=STATUS_SUPPORTED,
                matched_term=clean_skill,
                is_alias=False,
                details=f"Skill '{clean_skill}' confirmed verbatim in document."
            )

        # 2. Check explicitly defined safe aliases
        aliases = KNOWN_SAFE_ALIASES.get(skill_lower, set())
        for alias in aliases:
            if alias != skill_lower and self._matches_term(alias, doc_text):
                return SkillVerificationResult(
                    skill=clean_skill,
                    status=STATUS_SUPPORTED,
                    matched_term=alias,
                    is_alias=True,
                    details=f"Skill '{clean_skill}' confirmed via verified alias '{alias}'."
                )

        # 3. Not found in document text
        logger.info(f"[SkillVerifier] Rejected ungrounded skill: '{clean_skill}' (0 occurrences in resume).")
        return SkillVerificationResult(
            skill=clean_skill,
            status=STATUS_UNGROUNDED,
            matched_term=None,
            is_alias=False,
            details=f"Skill '{clean_skill}' does not appear in the submitted resume text."
        )

    def _matches_term(self, term: str, text: str) -> bool:
        """
        Match term in text with boundary safety.
        Handles terms ending in symbols (+, #, .) such as C++, C#, .NET.
        """
        if not term or not text:
            return False

        # If term has non-word characters at edges (e.g., C++, C#, .NET)
        if re.search(r'[+#\.]', term):
            escaped = re.escape(term)
            pattern = rf'(?:^|[\s,;/()|\[\]:–—-]|\b){escaped}(?:[\s,;/()|\[\]:–—-]|\b|$)'
            return bool(re.search(pattern, text, flags=re.IGNORECASE))

        # Standard word boundary matching
        pattern = rf'\b{re.escape(term)}\b'
        return bool(re.search(pattern, text, flags=re.IGNORECASE))
