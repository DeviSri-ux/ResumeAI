from dataclasses import dataclass, field
from typing import List, Dict, Any, Optional

NOT_CLEARLY_MENTIONED_PHRASE = "Not clearly mentioned in the submitted resume."


class RequirementCategory:
    REQUIRED_TECHNICAL_SKILL = "required_technical_skill"
    PREFERRED_TECHNICAL_SKILL = "preferred_technical_skill"
    REQUIRED_SOFT_SKILL = "required_soft_skill"
    PREFERRED_SOFT_SKILL = "preferred_soft_skill"
    EXPERIENCE_YEARS = "experience_years"
    EXPERIENCE_DOMAIN = "experience_domain"
    EDUCATION = "education"
    CERTIFICATION = "certification"
    RESPONSIBILITY = "responsibility"
    DOMAIN_REQUIREMENT = "domain_requirement"
    OTHER = "other"

    ALL_CATEGORIES = [
        REQUIRED_TECHNICAL_SKILL,
        PREFERRED_TECHNICAL_SKILL,
        REQUIRED_SOFT_SKILL,
        PREFERRED_SOFT_SKILL,
        EXPERIENCE_YEARS,
        EXPERIENCE_DOMAIN,
        EDUCATION,
        CERTIFICATION,
        RESPONSIBILITY,
        DOMAIN_REQUIREMENT,
        OTHER
    ]


class RequirementPriority:
    MUST_HAVE = "must_have"
    NICE_TO_HAVE = "nice_to_have"
    UNSPECIFIED = "unspecified"

    ALL_PRIORITIES = [MUST_HAVE, NICE_TO_HAVE, UNSPECIFIED]


class MatchStatus:
    EXPLICIT_MATCH = "EXPLICIT_MATCH"
    POTENTIAL_MATCH = "POTENTIAL_MATCH"
    NOT_CLEARLY_MENTIONED = "NOT_CLEARLY_MENTIONED"
    UNSUPPORTED_CLAIM = "UNSUPPORTED_CLAIM"

    USER_FACING_STATUSES = [EXPLICIT_MATCH, POTENTIAL_MATCH, NOT_CLEARLY_MENTIONED]


@dataclass
class JobMetadata:
    role_title: str = ""
    seniority_level: str = ""
    employment_type: str = ""
    industry_domain: str = ""

    def to_dict(self) -> Dict[str, Any]:
        return {
            "role_title": self.role_title,
            "seniority_level": self.seniority_level,
            "employment_type": self.employment_type,
            "industry_domain": self.industry_domain
        }


@dataclass
class JobRequirement:
    id: str  # e.g., "req_001", "req_002"
    category: str
    requirement: str
    priority: str = RequirementPriority.UNSPECIFIED
    context: str = ""
    minimum_years: Optional[float] = None
    source_text: str = ""

    def to_dict(self) -> Dict[str, Any]:
        return {
            "id": self.id,
            "category": self.category,
            "requirement": self.requirement,
            "priority": self.priority,
            "context": self.context,
            "minimum_years": self.minimum_years,
            "source_text": self.source_text
        }


@dataclass
class ParsedJobDescription:
    job_metadata: JobMetadata = field(default_factory=JobMetadata)
    requirements: List[JobRequirement] = field(default_factory=list)
    raw_text: str = ""
    clean_text: str = ""
    is_empty: bool = True

    def to_dict(self) -> Dict[str, Any]:
        return {
            "job_metadata": self.job_metadata.to_dict(),
            "requirements": [r.to_dict() for r in self.requirements],
            "raw_text": self.raw_text,
            "clean_text": self.clean_text,
            "is_empty": self.is_empty
        }


@dataclass
class MatchedRequirement:
    requirement_id: str
    requirement_text: str
    category: str
    priority: str
    match_status: str  # EXPLICIT_MATCH | POTENTIAL_MATCH | NOT_CLEARLY_MENTIONED
    resume_evidence: str
    source_section: str = "general"
    grounding_status: str = "SUPPORTED"
    match_type: str = "direct"  # direct | alias | potential_context | none
    internal_status: Optional[str] = None  # UNSUPPORTED_CLAIM if overridden
    audit_note: Optional[str] = None

    def to_dict(self) -> Dict[str, Any]:
        d = {
            "requirement_id": self.requirement_id,
            "requirement_text": self.requirement_text,
            "category": self.category,
            "priority": self.priority,
            "match_status": self.match_status,
            "resume_evidence": self.resume_evidence,
            "source_section": self.source_section,
            "grounding_status": self.grounding_status,
            "match_type": self.match_type
        }
        if self.internal_status:
            d["internal_status"] = self.internal_status
        if self.audit_note:
            d["audit_note"] = self.audit_note
        return d


@dataclass
class JDMatchSummary:
    total_requirements: int = 0
    explicit_matches: int = 0
    potential_matches: int = 0
    not_clearly_mentioned: int = 0
    match_percentage: float = 0.0

    def to_dict(self) -> Dict[str, Any]:
        return {
            "total_requirements": self.total_requirements,
            "explicit_matches": self.explicit_matches,
            "potential_matches": self.potential_matches,
            "not_clearly_mentioned": self.not_clearly_mentioned,
            "match_percentage": round(self.match_percentage, 1)
        }


@dataclass
class HighPriorityGap:
    requirement_id: str
    requirement: str
    category: str
    recommendation: str

    def to_dict(self) -> Dict[str, Any]:
        return {
            "requirement_id": self.requirement_id,
            "requirement": self.requirement,
            "category": self.category,
            "recommendation": self.recommendation
        }


@dataclass
class JDMatchAnalysis:
    enabled: bool = True
    job_metadata: Dict[str, Any] = field(default_factory=dict)
    match_summary: JDMatchSummary = field(default_factory=JDMatchSummary)
    requirements_matrix: List[MatchedRequirement] = field(default_factory=list)
    high_priority_gaps: List[HighPriorityGap] = field(default_factory=list)
    audit_metadata: Dict[str, Any] = field(default_factory=dict)

    def to_dict(self) -> Dict[str, Any]:
        return {
            "enabled": self.enabled,
            "job_metadata": self.job_metadata,
            "match_summary": self.match_summary.to_dict(),
            "requirements_matrix": [m.to_dict() for m in self.requirements_matrix],
            "high_priority_gaps": [g.to_dict() for g in self.high_priority_gaps],
            "audit_metadata": self.audit_metadata
        }
