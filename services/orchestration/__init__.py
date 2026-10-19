"""
Phase 5 Staged Agent-Orchestration Subsystem.
Provides Stage 2 Aggregation, Stage 3 Consistency Checking,
Stage 4 Deterministic Conflict Resolution, and Stage 5 Quality Validation.
"""

from .aggregator import ResultAggregator, AggregatedRegistry
from .consistency_checker import ConsistencyChecker, ConsistencyReport
from .conflict_resolver import ConflictResolver, ResolutionResult
from .quality_validator import QualityValidator, ValidationResult

__all__ = [
    "ResultAggregator",
    "AggregatedRegistry",
    "ConsistencyChecker",
    "ConsistencyReport",
    "ConflictResolver",
    "ResolutionResult",
    "QualityValidator",
    "ValidationResult",
]
