import re
import logging
from typing import Dict, Any, List, Optional, Set
from dataclasses import dataclass, field

logger = logging.getLogger(__name__)

STATUS_SUPPORTED = "SUPPORTED"
STATUS_UNGROUNDED_METRIC = "UNGROUNDED_METRIC"
STATUS_NO_METRICS = "NO_METRICS"

# Regex patterns detecting prominent factual metric claims
METRIC_PATTERNS = [
    # Percentages: 25%, 35.5%
    r'\b\d+(?:\.\d+)?%',
    # Dollar amounts: $1M, $500k, $50,000, $1.5B
    r'\$\s*\d+(?:,\d{3})*(?:\.\d+)?\s*(?:k|m|b|million|billion)?\b',
    # Multipliers: 2x, 10x, 3-fold
    r'\b\d+(?:\.\d+)?x\b|\b\d+-fold\b',
    # Rates / Throughput: 50k events/sec, 500 req/s, 10k rps
    r'\b\d+(?:,\d{3})*(?:\.\d+)?\s*(?:k|m|b)?\s*(?:events|req|requests|queries|ops|rps|tps|qps)\s*/\s*(?:sec|s|second|min|day)\b',
    # Large quantities with k/m/b or commas: 50k, 50,000, 10M+, 100M
    r'\b\d+(?:,\d{3})+\b|\b\d+(?:\.\d+)?\s*(?:k|m|b)\+?\b'
]


@dataclass
class MetricCheckResult:
    status: str  # SUPPORTED | UNGROUNDED_METRIC | NO_METRICS
    detected_metrics: List[str] = field(default_factory=list)
    unsupported_metrics: List[str] = field(default_factory=list)
    details: str = ""

    @property
    def is_supported(self) -> bool:
        return self.status in [STATUS_SUPPORTED, STATUS_NO_METRICS]

    @property
    def supported_metrics(self) -> List[str]:
        return [m for m in self.detected_metrics if m not in self.unsupported_metrics]


class MetricGuard:
    """
    Phase 6 Metric & Numerical Hallucination Guard.
    Scans factual findings for numerical claims and cross-checks with resume text
    to ensure numbers (percentages, scale, dollar amounts) are grounded in reality.
    """

    def extract_metrics(self, text: str) -> List[str]:
        """Extract all candidate numerical/scale metric tokens from text."""
        if not text:
            return []

        clean_text = text.lower()
        found_metrics = []
        for pattern in METRIC_PATTERNS:
            matches = re.findall(pattern, clean_text, flags=re.IGNORECASE)
            for m in matches:
                m_clean = m.strip()
                if m_clean not in found_metrics:
                    found_metrics.append(m_clean)
        return found_metrics

    def verify_metric_claims(
        self,
        claim_text: Optional[str],
        structured_resume: Dict[str, Any]
    ) -> MetricCheckResult:
        """Alias for verify_metrics."""
        return self.verify_metrics(claim_text=claim_text, structured_resume=structured_resume)

    def verify_metrics(
        self,
        claim_text: Optional[str],
        structured_resume: Dict[str, Any]
    ) -> MetricCheckResult:
        """
        Verify that all numerical metrics stated in a factual claim appear in the resume text.
        """
        if not claim_text or not str(claim_text).strip():
            return MetricCheckResult(status=STATUS_NO_METRICS, details="No text to evaluate.")

        sections_content = " ".join(str(v) for v in structured_resume.get("sections", {}).values() if v)
        doc_text = ((structured_resume.get("clean_text") or "") + " " + sections_content).lower()
        claim_metrics = self.extract_metrics(str(claim_text))

        if not claim_metrics:
            return MetricCheckResult(
                status=STATUS_NO_METRICS,
                details="No specific numerical claims detected."
            )

        unsupported = []
        for metric in claim_metrics:
            # Check if this metric is present in the document text
            # Normalize whitespace/commas
            metric_norm = metric.replace(' ', '')
            doc_norm = doc_text.replace(' ', '')

            # Direct match
            if metric in doc_text or metric_norm in doc_norm:
                continue

            # Fallback numeric core check: e.g. for "50k", extract 50
            num_match = re.search(r'\d+', metric)
            if num_match:
                core_num = num_match.group(0)
                # If the core number itself is nowhere in the document
                if core_num not in doc_text:
                    unsupported.append(metric)
                else:
                    # Core number exists, check if unit is compatible
                    unsupported.append(metric) if not self._is_loosely_grounded(metric, doc_text) else None
            else:
                unsupported.append(metric)

        if unsupported:
            logger.info(f"[MetricGuard] Flagged ungrounded metric claim(s): {unsupported}")
            return MetricCheckResult(
                status=STATUS_UNGROUNDED_METRIC,
                detected_metrics=claim_metrics,
                unsupported_metrics=unsupported,
                details=f"Numerical claim(s) {unsupported} were not found in the submitted resume text."
            )

        return MetricCheckResult(
            status=STATUS_SUPPORTED,
            detected_metrics=claim_metrics,
            unsupported_metrics=[],
            details="All numerical claims verified in document text."
        )

    def _is_loosely_grounded(self, metric: str, doc_text: str) -> bool:
        """Check for equivalent metric notation (e.g. 50,000 vs 50k)."""
        # E.g. "50k" -> check for "50,000" or "50000"
        m = re.match(r'(\d+)\s*k', metric)
        if m:
            val = int(m.group(1)) * 1000
            if f"{val:,}" in doc_text or str(val) in doc_text:
                return True
        # E.g. "10m" -> check for "10,000,000"
        m_mil = re.match(r'(\d+)\s*m', metric)
        if m_mil:
            val = int(m_mil.group(1)) * 1000000
            if f"{val:,}" in doc_text or str(val) in doc_text:
                return True
        return False
