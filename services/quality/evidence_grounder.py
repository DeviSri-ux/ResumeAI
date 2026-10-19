import re
import difflib
import logging
from typing import Dict, Any, Optional, Tuple, List
from dataclasses import dataclass

logger = logging.getLogger(__name__)

# Grounding Status Enumeration
STATUS_SUPPORTED = "SUPPORTED"
STATUS_UNGROUNDED = "UNGROUNDED"
STATUS_SECTION_MISMATCH = "SECTION_MISMATCH"
STATUS_MISSING_EVIDENCE = "MISSING_EVIDENCE"
STATUS_SYNTHETIC_REJECTED = "SYNTHETIC_REJECTED"


class GroundingStatus:
    SUPPORTED = STATUS_SUPPORTED
    UNGROUNDED = STATUS_UNGROUNDED
    SECTION_MISMATCH = STATUS_SECTION_MISMATCH
    MISSING_EVIDENCE = STATUS_MISSING_EVIDENCE
    SYNTHETIC_REJECTED = STATUS_SYNTHETIC_REJECTED


SYNTHETIC_EVIDENCE_PHRASES = {
    "mentioned in resume.",
    "mentioned in resume",
    "observed in document structure.",
    "observed in document structure",
    "observed in resume flow.",
    "observed in resume flow",
    "not clearly mentioned in the submitted resume.",
    "not clearly mentioned in the submitted resume",
    "not clearly mentioned",
    "observed in document",
}


@dataclass
class GroundingResult:
    status: str  # SUPPORTED | UNGROUNDED | SECTION_MISMATCH | MISSING_EVIDENCE | SYNTHETIC_REJECTED
    evidence: str
    source_section: str
    similarity_score: float = 0.0
    matched_in_section: bool = False
    details: str = ""
    verified_section: Optional[str] = None

    @property
    def is_grounded(self) -> bool:
        return self.status == STATUS_SUPPORTED

    @property
    def reason(self) -> str:
        return self.details


class EvidenceGrounder:
    """
    Phase 6 Document Evidence Grounding Engine.
    Deterministically verifies whether evidence cited by an agent actually exists
    in the candidate's parsed resume text or declared document sections.
    """

    def __init__(self, fuzzy_threshold: float = 0.85):
        self.fuzzy_threshold = fuzzy_threshold

    @staticmethod
    def normalize_text(text: Optional[str]) -> str:
        """
        Normalize text for robust comparison without semantic distortion:
        lowercased, standardized whitespace, normalized quotes and bullets.
        """
        if not text or not isinstance(text, str):
            return ""

        t = text.lower()
        # Normalize smart quotes and dashes
        t = t.replace('“', '"').replace('”', '"').replace('‘', "'").replace('’', "'")
        t = t.replace('–', '-').replace('—', '-')

        # Remove bullet symbols
        t = re.sub(r'[\u2022\u25cf\u25e6\u25aa\*\•]', ' ', t)

        # Collapse whitespace
        t = ' '.join(t.split())
        return t

    def verify_evidence(
        self,
        evidence: Optional[str],
        structured_resume: Dict[str, Any],
        source_section: Optional[str] = None
    ) -> GroundingResult:
        """
        Verify whether the provided evidence is grounded in the structured resume.
        """
        if not evidence or not str(evidence).strip():
            return GroundingResult(
                status=STATUS_MISSING_EVIDENCE,
                evidence="",
                source_section=source_section or "unknown",
                similarity_score=0.0,
                details="Evidence string is empty or absent."
            )

        raw_ev = str(evidence).strip()
        norm_ev = self.normalize_text(raw_ev)

        # Check for synthetic placeholder evidence
        if norm_ev in SYNTHETIC_EVIDENCE_PHRASES:
            return GroundingResult(
                status=STATUS_SYNTHETIC_REJECTED,
                evidence=raw_ev,
                source_section=source_section or "unknown",
                similarity_score=0.0,
                details="Evidence contains an artificial or synthetic placeholder phrase."
            )
        if len(norm_ev) < 5:
            return GroundingResult(
                status=STATUS_MISSING_EVIDENCE,
                evidence=raw_ev,
                source_section=source_section or "unknown",
                similarity_score=0.0,
                details="Evidence string is too short to represent substantive proof."
            )

        clean_doc_text = self.normalize_text(structured_resume.get("clean_text", ""))
        sections = structured_resume.get("sections", {})
        sections_combined = " ".join(self.normalize_text(v) for v in sections.values() if v)
        full_doc_text = (clean_doc_text + " " + sections_combined).strip()

        # Find actual containing section if any
        actual_section = None
        for sec_name, sec_val in sections.items():
            if sec_val and norm_ev in self.normalize_text(sec_val):
                actual_section = sec_name
                break

        # Normalize declared section
        target_section_key = str(source_section).strip().lower() if source_section else ""
        section_text = ""
        if target_section_key and target_section_key in sections:
            section_text = self.normalize_text(sections[target_section_key])

        # 1. Check exact normalized substring match
        found_in_doc = norm_ev in full_doc_text
        found_in_section = bool(section_text and norm_ev in section_text)

        if found_in_doc:
            if target_section_key and section_text and not found_in_section:
                # Evidence exists in document, but NOT in claimed section
                return GroundingResult(
                    status=STATUS_SECTION_MISMATCH,
                    evidence=raw_ev,
                    source_section=target_section_key,
                    similarity_score=1.0,
                    matched_in_section=False,
                    details=f"Evidence found in document, but absent from declared section '{target_section_key}'.",
                    verified_section=actual_section or "other"
                )

            return GroundingResult(
                status=STATUS_SUPPORTED,
                evidence=raw_ev,
                source_section=target_section_key,
                similarity_score=1.0,
                matched_in_section=found_in_section,
                details="Verbatim evidence verified in document text.",
                verified_section=actual_section or target_section_key
            )

        # 2. Check safe normalized sequence matching (handles token wrapping or hyphenation)
        doc_words = full_doc_text.split()
        ev_words = norm_ev.split()
        n_ev = len(ev_words)

        best_score = 0.0
        best_in_section = False

        if n_ev >= 3 and len(doc_words) >= n_ev:
            window_size = n_ev
            # Scan sliding window
            for i in range(0, len(doc_words) - window_size + 1):
                window_str = ' '.join(doc_words[i:i + window_size])
                matcher = difflib.SequenceMatcher(None, norm_ev, window_str)
                score = matcher.ratio()
                if score > best_score:
                    best_score = score
                    if best_score >= 0.95:
                        break

            # Also check section text sliding window
            if section_text and best_score >= self.fuzzy_threshold:
                sec_words = section_text.split()
                if len(sec_words) >= n_ev:
                    for i in range(0, len(sec_words) - window_size + 1):
                        window_sec = ' '.join(sec_words[i:i + window_size])
                        sec_score = difflib.SequenceMatcher(None, norm_ev, window_sec).ratio()
                        if sec_score >= self.fuzzy_threshold:
                            best_in_section = True
                            break

        if best_score >= self.fuzzy_threshold:
            if target_section_key and section_text and not best_in_section:
                return GroundingResult(
                    status=STATUS_SECTION_MISMATCH,
                    evidence=raw_ev,
                    source_section=target_section_key,
                    similarity_score=round(best_score, 3),
                    matched_in_section=False,
                    details=f"Fuzzy evidence match ({round(best_score*100,1)}%) found in document, but absent from section '{target_section_key}'."
                )

            return GroundingResult(
                status=STATUS_SUPPORTED,
                evidence=raw_ev,
                source_section=target_section_key,
                similarity_score=round(best_score, 3),
                matched_in_section=best_in_section,
                details=f"Grounded via sequence matching ({round(best_score*100, 1)}% alignment)."
            )

        # 3. Not found anywhere
        return GroundingResult(
            status=STATUS_UNGROUNDED,
            evidence=raw_ev,
            source_section=target_section_key,
            similarity_score=round(best_score, 3),
            matched_in_section=False,
            details="Evidence text does not exist in the submitted resume document."
        )

    def ground_evidence(
        self,
        evidence: Optional[str],
        structured_resume: Dict[str, Any],
        claimed_section: Optional[str] = None
    ) -> GroundingResult:
        """Alias for verify_evidence matching the Grounder naming convention."""
        return self.verify_evidence(
            evidence=evidence,
            structured_resume=structured_resume,
            source_section=claimed_section
        )
