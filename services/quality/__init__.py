"""
Phase 6 Document Evidence & Safety Quality Gate Subsystem.
Provides deterministic document-level fact checking, evidence grounding,
skill verification, metric validation, prompt boundary sanitization, and output bounds.
"""

from .evidence_grounder import (
    EvidenceGrounder,
    GroundingResult,
    GroundingStatus,
    STATUS_SUPPORTED,
    STATUS_UNGROUNDED,
    STATUS_SECTION_MISMATCH,
    STATUS_MISSING_EVIDENCE,
    STATUS_SYNTHETIC_REJECTED
)
from .skill_verifier import (
    SkillVerifier,
    SkillVerificationResult,
    KNOWN_SAFE_ALIASES
)
from .metric_guard import (
    MetricGuard,
    MetricCheckResult,
    STATUS_UNGROUNDED_METRIC
)
from .safety_guard import (
    SafetyGuard,
    SafetyCheckResult,
    SafetyFieldStatus,
    LIMIT_FINDING,
    LIMIT_EVIDENCE,
    LIMIT_RECOMMENDATION,
    LIMIT_SUMMARY,
    LIMIT_SUGGESTION
)
from .prompt_sanitizer import PromptSanitizer
from .quality_gate import DocumentEvidenceQualityGate, QualityGateReport
from .improvement_rewrite_validator import ImprovementRewriteValidator, RewriteValidationResult

__all__ = [
    "EvidenceGrounder",
    "GroundingResult",
    "GroundingStatus",
    "STATUS_SUPPORTED",
    "STATUS_UNGROUNDED",
    "STATUS_SECTION_MISMATCH",
    "STATUS_MISSING_EVIDENCE",
    "STATUS_SYNTHETIC_REJECTED",
    "SkillVerifier",
    "SkillVerificationResult",
    "KNOWN_SAFE_ALIASES",
    "MetricGuard",
    "MetricCheckResult",
    "STATUS_UNGROUNDED_METRIC",
    "SafetyGuard",
    "SafetyCheckResult",
    "SafetyFieldStatus",
    "LIMIT_FINDING",
    "LIMIT_EVIDENCE",
    "LIMIT_RECOMMENDATION",
    "LIMIT_SUMMARY",
    "LIMIT_SUGGESTION",
    "PromptSanitizer",
    "DocumentEvidenceQualityGate",
    "QualityGateReport",
    "ImprovementRewriteValidator",
    "RewriteValidationResult",
]
