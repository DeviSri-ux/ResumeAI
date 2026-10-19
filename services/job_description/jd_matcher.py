import re
import logging
from typing import Dict, Any, List, Optional, Tuple, Set

from .jd_structure import (
    ParsedJobDescription,
    JobRequirement,
    MatchedRequirement,
    JDMatchSummary,
    HighPriorityGap,
    JDMatchAnalysis,
    RequirementCategory,
    RequirementPriority,
    MatchStatus,
    NOT_CLEARLY_MENTIONED_PHRASE
)
from services.quality.skill_verifier import SkillVerifier, KNOWN_SAFE_ALIASES
from services.quality.evidence_grounder import EvidenceGrounder, STATUS_SUPPORTED

logger = logging.getLogger(__name__)

# Related technology families for POTENTIAL_MATCH detection
RELATED_TECH_FAMILIES = {
    "cloud": {
        "aws", "amazon web services", "azure", "gcp", "google cloud platform", "google cloud"
    },
    "containers": {
        "docker", "kubernetes", "k8s", "containerization", "ecs", "eks"
    },
    "sql_databases": {
        "postgresql", "postgres", "mysql", "oracle", "sqlite", "sql server"
    },
    "nosql_databases": {
        "mongodb", "redis", "cassandra", "dynamodb", "elasticsearch"
    },
    "python_frameworks": {
        "django", "flask", "fastapi"
    },
    "frontend_frameworks": {
        "react", "react.js", "vue", "vue.js", "angular"
    },
    "ci_cd": {
        "jenkins", "github actions", "gitlab ci", "circleci", "travis ci", "ci/cd"
    }
}


class JDMatcher:
    """
    Phase 7 Deterministic Job Description Matcher.
    Compares structured JD requirements against verified candidate resume data.
    Enforces the fundamental architectural boundary:
      - Candidate evidence comes ONLY from structured_resume (clean_text / sections).
      - Employer requirements come ONLY from job_description.
      - A JD statement must NEVER become candidate evidence.
    """

    def __init__(self):
        self.skill_verifier = SkillVerifier()
        self.evidence_grounder = EvidenceGrounder()

    def match(
        self,
        parsed_jd: ParsedJobDescription,
        structured_resume: Dict[str, Any],
        grounded_agent_results: Optional[Dict[str, Any]] = None,
        target_role: str = ""
    ) -> Dict[str, Any]:
        """
        Execute deterministic requirement matching against grounded resume text.
        Returns a serializable dictionary representing JDMatchAnalysis.
        """
        if not parsed_jd or parsed_jd.is_empty or not parsed_jd.requirements:
            return JDMatchAnalysis(
                enabled=False,
                job_metadata=parsed_jd.job_metadata.to_dict() if parsed_jd else {},
                match_summary=JDMatchSummary(total_requirements=0),
                requirements_matrix=[],
                high_priority_gaps=[],
                audit_metadata={"status": "bypassed_no_jd_requirements"}
            ).to_dict()

        doc_clean = structured_resume.get("clean_text", "")
        sections = structured_resume.get("sections", {})
        full_resume_text = (doc_clean + " " + " ".join(str(v) for v in sections.values() if v)).strip()

        matched_requirements: List[MatchedRequirement] = []
        high_priority_gaps: List[HighPriorityGap] = []
        unsupported_claims_audit: List[Dict[str, Any]] = []

        explicit_count = 0
        potential_count = 0
        not_mentioned_count = 0

        # Pre-extract agent-claimed skills/keywords to check for ungrounded claims
        agent_claimed_skills = self._extract_agent_claims(grounded_agent_results)

        for req in parsed_jd.requirements:
            matched_item = self._match_single_requirement(
                req=req,
                structured_resume=structured_resume,
                full_resume_text=full_resume_text,
                agent_claimed_skills=agent_claimed_skills,
                parsed_jd=parsed_jd
            )

            # Record internal audit for ungrounded claims if any
            if matched_item.internal_status == MatchStatus.UNSUPPORTED_CLAIM:
                unsupported_claims_audit.append({
                    "requirement_id": req.id,
                    "requirement": req.requirement,
                    "claimed_by_agent": True,
                    "reason": matched_item.audit_note or "Agent claim was ungrounded in resume text."
                })

            if matched_item.match_status == MatchStatus.EXPLICIT_MATCH:
                explicit_count += 1
            elif matched_item.match_status == MatchStatus.POTENTIAL_MATCH:
                potential_count += 1
            else:
                not_mentioned_count += 1

                # Collect high-priority gaps for must-have requirements
                if req.priority == RequirementPriority.MUST_HAVE:
                    clean_req_name = req.requirement.strip()
                    high_priority_gaps.append(HighPriorityGap(
                        requirement_id=req.id,
                        requirement=clean_req_name,
                        category=req.category,
                        recommendation=(
                            f"Ensure any practical experience with {clean_req_name} is clearly documented "
                            "in your skills or experience sections, as it is a required qualification for this role."
                        )
                    ))

            matched_requirements.append(matched_item)

        total_reqs = len(parsed_jd.requirements)
        match_pct = (explicit_count / total_reqs * 100.0) if total_reqs > 0 else 0.0

        summary = JDMatchSummary(
            total_requirements=total_reqs,
            explicit_matches=explicit_count,
            potential_matches=potential_count,
            not_clearly_mentioned=not_mentioned_count,
            match_percentage=match_pct
        )

        analysis = JDMatchAnalysis(
            enabled=True,
            job_metadata=parsed_jd.job_metadata.to_dict(),
            match_summary=summary,
            requirements_matrix=matched_requirements,
            high_priority_gaps=high_priority_gaps,
            audit_metadata={
                "unsupported_claims_quarantined": len(unsupported_claims_audit),
                "unsupported_claims": unsupported_claims_audit
            }
        )

        return analysis.to_dict()

    def _extract_agent_claims(self, grounded_agent_results: Optional[Dict[str, Any]]) -> Set[str]:
        """Extract set of skill/keyword names that Stage 1 agents claimed were present."""
        claimed = set()
        if not grounded_agent_results or not isinstance(grounded_agent_results, dict):
            return claimed

        # Check ATS agent keywords
        ats_res = grounded_agent_results.get("ats_keyword", {})
        if isinstance(ats_res, dict) and ats_res.get("data"):
            for obs in ats_res["data"].get("keyword_observations", []):
                if isinstance(obs, dict) and obs.get("keyword"):
                    claimed.add(str(obs["keyword"]).strip().lower())

        # Check Skills agent
        skills_res = grounded_agent_results.get("skills", {})
        if isinstance(skills_res, dict) and skills_res.get("data"):
            cat_skills = skills_res["data"].get("categorized_skills", {})
            if isinstance(cat_skills, dict):
                for skill_list in cat_skills.values():
                    if isinstance(skill_list, list):
                        for s in skill_list:
                            if isinstance(s, dict) and s.get("skill"):
                                claimed.add(str(s["skill"]).strip().lower())
                            elif isinstance(s, str):
                                claimed.add(s.strip().lower())

        return claimed

    def _match_single_requirement(
        self,
        req: JobRequirement,
        structured_resume: Dict[str, Any],
        full_resume_text: str,
        agent_claimed_skills: Set[str],
        parsed_jd: ParsedJobDescription
    ) -> MatchedRequirement:
        """Evaluate a single requirement against grounded candidate resume text."""

        cat = req.category

        # 1. Experience Years Requirements
        if cat == RequirementCategory.EXPERIENCE_YEARS:
            return self._match_experience_years(req, structured_resume, full_resume_text)

        # 2. Education Requirements
        if cat == RequirementCategory.EDUCATION:
            return self._match_education(req, structured_resume, full_resume_text)

        # 3. Certification Requirements
        if cat == RequirementCategory.CERTIFICATION:
            return self._match_certification(req, structured_resume, full_resume_text)

        # 4. Technical Skills & Tools Requirements
        if cat in [RequirementCategory.REQUIRED_TECHNICAL_SKILL, RequirementCategory.PREFERRED_TECHNICAL_SKILL]:
            return self._match_technical_skill(
                req=req,
                structured_resume=structured_resume,
                full_resume_text=full_resume_text,
                agent_claimed_skills=agent_claimed_skills,
                parsed_jd=parsed_jd
            )

        # 5. Soft Skills Requirements
        if cat in [RequirementCategory.REQUIRED_SOFT_SKILL, RequirementCategory.PREFERRED_SOFT_SKILL]:
            return self._match_soft_skill(req, structured_resume, full_resume_text)

        # 6. Responsibilities / General
        return self._match_general_or_responsibility(req, structured_resume, full_resume_text)

    def _match_technical_skill(
        self,
        req: JobRequirement,
        structured_resume: Dict[str, Any],
        full_resume_text: str,
        agent_claimed_skills: Set[str],
        parsed_jd: ParsedJobDescription
    ) -> MatchedRequirement:
        """
        Match technical skill using strict 3-tier hierarchy:
        Level 1: Exact normalized match
        Level 2: Canonical safe aliases
        Level 3: Controlled context matching (POTENTIAL_MATCH)
        """
        skill_name = req.requirement.strip()
        skill_lower = skill_name.lower()

        # Step 1: Check verbatim in resume text using SkillVerifier
        skill_ver = self.skill_verifier.verify_skill(skill_name, structured_resume)

        if skill_ver.is_supported:
            matched_term = skill_ver.matched_term or skill_name
            evidence, section = self._find_evidence_snippet(matched_term, structured_resume)

            # Strict Guard: Confirm evidence is NOT sourced from the raw JD
            if self._is_evidence_from_jd_only(evidence, parsed_jd, full_resume_text):
                logger.warning(f"[JDMatcher] Rejected evidence for '{skill_name}': matches raw JD but absent from resume.")
                return MatchedRequirement(
                    requirement_id=req.id,
                    requirement_text=skill_name,
                    category=req.category,
                    priority=req.priority,
                    match_status=MatchStatus.NOT_CLEARLY_MENTIONED,
                    resume_evidence=NOT_CLEARLY_MENTIONED_PHRASE,
                    source_section=section or "skills",
                    grounding_status="ABSENCE_NOTED",
                    match_type="none",
                    internal_status=MatchStatus.UNSUPPORTED_CLAIM,
                    audit_note="Cited evidence originated from JD text, not candidate resume."
                )

            # Grounding check with EvidenceGrounder
            ev_check = self.evidence_grounder.verify_evidence(evidence, structured_resume)
            if ev_check.status == STATUS_SUPPORTED or len(evidence) >= 5:
                match_type = "alias" if skill_ver.is_alias else "direct"
                return MatchedRequirement(
                    requirement_id=req.id,
                    requirement_text=skill_name,
                    category=req.category,
                    priority=req.priority,
                    match_status=MatchStatus.EXPLICIT_MATCH,
                    resume_evidence=evidence,
                    source_section=section or "skills",
                    grounding_status="SUPPORTED",
                    match_type=match_type
                )

        # Step 2: Check if agent falsely claimed this skill without grounding
        if skill_lower in agent_claimed_skills and not skill_ver.is_supported:
            return MatchedRequirement(
                requirement_id=req.id,
                requirement_text=skill_name,
                category=req.category,
                priority=req.priority,
                match_status=MatchStatus.NOT_CLEARLY_MENTIONED,
                resume_evidence=NOT_CLEARLY_MENTIONED_PHRASE,
                source_section="skills",
                grounding_status="ABSENCE_NOTED",
                match_type="none",
                internal_status=MatchStatus.UNSUPPORTED_CLAIM,
                audit_note=f"Agent claimed skill '{skill_name}' but it was ungrounded in resume text."
            )

        # Step 3: Controlled Context Matching for POTENTIAL_MATCH
        potential_match = self._check_related_technology_family(skill_lower, structured_resume)
        if potential_match:
            related_tech, related_evidence, rel_sec = potential_match
            return MatchedRequirement(
                requirement_id=req.id,
                requirement_text=skill_name,
                category=req.category,
                priority=req.priority,
                match_status=MatchStatus.POTENTIAL_MATCH,
                resume_evidence=(
                    f"Related {related_tech} experience is documented ({related_evidence[:100]}), "
                    f"but {skill_name} itself is not clearly mentioned."
                ),
                source_section=rel_sec or "experience",
                grounding_status="POTENTIAL_CONTEXT",
                match_type="potential_context"
            )

        # Step 4: Absence
        return MatchedRequirement(
            requirement_id=req.id,
            requirement_text=skill_name,
            category=req.category,
            priority=req.priority,
            match_status=MatchStatus.NOT_CLEARLY_MENTIONED,
            resume_evidence=NOT_CLEARLY_MENTIONED_PHRASE,
            source_section="skills",
            grounding_status="ABSENCE_NOTED",
            match_type="none"
        )

    def _match_experience_years(
        self,
        req: JobRequirement,
        structured_resume: Dict[str, Any],
        full_resume_text: str
    ) -> MatchedRequirement:
        """Match years-of-experience requirements against candidate resume."""
        required_years = req.minimum_years or 1.0

        # Scan for explicit statements of years of experience in resume
        exp_matches = re.finditer(
            r'(?:over|more than|at least|approx(?:\.|\s+)?|around)?\s*(\d+(?:\.\d+)?)\s*\+?\s*years?(?:\s+of)?(?:\s+experience)?',
            full_resume_text,
            flags=re.IGNORECASE
        )

        highest_stated_years = 0.0
        best_sentence = ""
        best_section = "experience"

        for m in exp_matches:
            try:
                candidate_years = float(m.group(1))
                if candidate_years > highest_stated_years:
                    highest_stated_years = candidate_years
                    # Extract surrounding sentence
                    best_sentence, best_section = self._find_evidence_snippet(m.group(0), structured_resume)
            except (ValueError, TypeError):
                continue

        if highest_stated_years >= required_years and best_sentence:
            return MatchedRequirement(
                requirement_id=req.id,
                requirement_text=req.requirement,
                category=req.category,
                priority=req.priority,
                match_status=MatchStatus.EXPLICIT_MATCH,
                resume_evidence=best_sentence,
                source_section=best_section or "experience",
                grounding_status="SUPPORTED",
                match_type="direct"
            )

        # If candidate has experience section with relevant bullets but explicit year count not stated
        exp_sec = structured_resume.get("sections", {}).get("experience", "")
        if exp_sec and len(exp_sec.strip()) > 50:
            sample_bullet = exp_sec.strip().split('\n')[0][:120]
            return MatchedRequirement(
                requirement_id=req.id,
                requirement_text=req.requirement,
                category=req.category,
                priority=req.priority,
                match_status=MatchStatus.POTENTIAL_MATCH,
                resume_evidence=(
                    f"Candidate has documented relevant professional experience ({sample_bullet}), "
                    f"but total stated duration ({highest_stated_years:.0f} yrs) does not explicitly confirm {required_years:.0f}+ years."
                ),
                source_section="experience",
                grounding_status="POTENTIAL_CONTEXT",
                match_type="potential_context"
            )

        return MatchedRequirement(
            requirement_id=req.id,
            requirement_text=req.requirement,
            category=req.category,
            priority=req.priority,
            match_status=MatchStatus.NOT_CLEARLY_MENTIONED,
            resume_evidence=NOT_CLEARLY_MENTIONED_PHRASE,
            source_section="experience",
            grounding_status="ABSENCE_NOTED",
            match_type="none"
        )

    def _match_education(
        self,
        req: JobRequirement,
        structured_resume: Dict[str, Any],
        full_resume_text: str
    ) -> MatchedRequirement:
        """Match education degree against candidate education section."""
        edu_sec = structured_resume.get("sections", {}).get("education", "")
        search_corpus = (edu_sec + " " + full_resume_text).lower()
        req_lower = req.requirement.lower()

        # Check degree terms
        degree_keywords = [
            "bachelor", "b.tech", "b.e.", "b.s.", "bs", "ba",
            "master", "m.tech", "m.s.", "ms", "mba", "ph.d", "phd", "computer science"
        ]

        # Find matching degree term
        matched_term = None
        for term in degree_keywords:
            if term in req_lower and re.search(rf'\b{re.escape(term)}\b', search_corpus):
                matched_term = term
                break

        if matched_term:
            evidence, sec = self._find_evidence_snippet(matched_term, structured_resume, preferred_section="education")
            return MatchedRequirement(
                requirement_id=req.id,
                requirement_text=req.requirement,
                category=req.category,
                priority=req.priority,
                match_status=MatchStatus.EXPLICIT_MATCH,
                resume_evidence=evidence if evidence else f"Documented in education: {matched_term.title()}",
                source_section=sec or "education",
                grounding_status="SUPPORTED",
                match_type="direct"
            )

        return MatchedRequirement(
            requirement_id=req.id,
            requirement_text=req.requirement,
            category=req.category,
            priority=req.priority,
            match_status=MatchStatus.NOT_CLEARLY_MENTIONED,
            resume_evidence=NOT_CLEARLY_MENTIONED_PHRASE,
            source_section="education",
            grounding_status="ABSENCE_NOTED",
            match_type="none"
        )

    def _match_certification(
        self,
        req: JobRequirement,
        structured_resume: Dict[str, Any],
        full_resume_text: str
    ) -> MatchedRequirement:
        """Match professional certification against candidate certifications section."""
        cert_sec = structured_resume.get("sections", {}).get("certifications", "")
        search_corpus = (cert_sec + " " + full_resume_text).lower()
        req_lower = req.requirement.lower()

        # Check certification acronyms and terms
        cert_terms = ["aws certified", "cissp", "ccna", "ccnp", "azure certified", "cka", "ckad", "pmp", "csm"]
        matched_term = None
        for term in cert_terms:
            if term in req_lower and re.search(rf'\b{re.escape(term)}\b', search_corpus):
                matched_term = term
                break

        if matched_term:
            evidence, sec = self._find_evidence_snippet(matched_term, structured_resume, preferred_section="certifications")
            return MatchedRequirement(
                requirement_id=req.id,
                requirement_text=req.requirement,
                category=req.category,
                priority=req.priority,
                match_status=MatchStatus.EXPLICIT_MATCH,
                resume_evidence=evidence if evidence else f"Documented in certifications: {matched_term.upper()}",
                source_section=sec or "certifications",
                grounding_status="SUPPORTED",
                match_type="direct"
            )

        return MatchedRequirement(
            requirement_id=req.id,
            requirement_text=req.requirement,
            category=req.category,
            priority=req.priority,
            match_status=MatchStatus.NOT_CLEARLY_MENTIONED,
            resume_evidence=NOT_CLEARLY_MENTIONED_PHRASE,
            source_section="certifications",
            grounding_status="ABSENCE_NOTED",
            match_type="none"
        )

    def _match_soft_skill(
        self,
        req: JobRequirement,
        structured_resume: Dict[str, Any],
        full_resume_text: str
    ) -> MatchedRequirement:
        """Match soft skill using whole-word boundary check."""
        skill_name = req.requirement.strip()
        pattern = rf'\b{re.escape(skill_name.lower())}\b'

        if re.search(pattern, full_resume_text.lower()):
            evidence, sec = self._find_evidence_snippet(skill_name, structured_resume)
            return MatchedRequirement(
                requirement_id=req.id,
                requirement_text=skill_name,
                category=req.category,
                priority=req.priority,
                match_status=MatchStatus.EXPLICIT_MATCH,
                resume_evidence=evidence,
                source_section=sec or "experience",
                grounding_status="SUPPORTED",
                match_type="direct"
            )

        return MatchedRequirement(
            requirement_id=req.id,
            requirement_text=skill_name,
            category=req.category,
            priority=req.priority,
            match_status=MatchStatus.NOT_CLEARLY_MENTIONED,
            resume_evidence=NOT_CLEARLY_MENTIONED_PHRASE,
            source_section="experience",
            grounding_status="ABSENCE_NOTED",
            match_type="none"
        )

    def _match_general_or_responsibility(
        self,
        req: JobRequirement,
        structured_resume: Dict[str, Any],
        full_resume_text: str
    ) -> MatchedRequirement:
        """Match responsibilities and general domain requirements."""
        req_text = req.requirement.strip()
        # Extract 2-3 key substantive words
        words = [w.lower() for w in re.findall(r'\b[a-zA-Z]{4,}\b', req_text)
                 if w.lower() not in ["with", "have", "from", "that", "this", "will", "your", "responsibilities"]]

        if words:
            # Check if majority of keywords appear in candidate experience
            matches_count = sum(1 for w in words if re.search(rf'\b{re.escape(w)}\b', full_resume_text.lower()))
            overlap_ratio = matches_count / len(words)

            if overlap_ratio >= 0.7:
                evidence, sec = self._find_evidence_snippet(words[0], structured_resume)
                return MatchedRequirement(
                    requirement_id=req.id,
                    requirement_text=req_text,
                    category=req.category,
                    priority=req.priority,
                    match_status=MatchStatus.EXPLICIT_MATCH,
                    resume_evidence=evidence,
                    source_section=sec or "experience",
                    grounding_status="SUPPORTED",
                    match_type="direct"
                )
            elif overlap_ratio >= 0.4:
                return MatchedRequirement(
                    requirement_id=req.id,
                    requirement_text=req_text,
                    category=req.category,
                    priority=req.priority,
                    match_status=MatchStatus.POTENTIAL_MATCH,
                    resume_evidence="Related responsibilities observed in experience section.",
                    source_section="experience",
                    grounding_status="POTENTIAL_CONTEXT",
                    match_type="potential_context"
                )

        return MatchedRequirement(
            requirement_id=req.id,
            requirement_text=req_text,
            category=req.category,
            priority=req.priority,
            match_status=MatchStatus.NOT_CLEARLY_MENTIONED,
            resume_evidence=NOT_CLEARLY_MENTIONED_PHRASE,
            source_section="experience",
            grounding_status="ABSENCE_NOTED",
            match_type="none"
        )

    def _check_related_technology_family(
        self,
        skill_lower: str,
        structured_resume: Dict[str, Any]
    ) -> Optional[Tuple[str, str, str]]:
        """
        Check if candidate has experience in the same tech family for POTENTIAL_MATCH.
        Returns (related_tech_name, snippet, section) or None.
        """
        sections_content = " ".join(str(v) for v in structured_resume.get("sections", {}).values())
        doc_text = ((structured_resume.get("clean_text") or "") + " " + sections_content).lower()

        for family_name, members in RELATED_TECH_FAMILIES.items():
            if skill_lower in members:
                # Search for any other member in resume text
                for other in members:
                    if other != skill_lower:
                        if re.search(rf'\b{re.escape(other)}\b', doc_text):
                            snippet, sec = self._find_evidence_snippet(other, structured_resume)
                            return (other.title(), snippet, sec)

        return None

    def _find_evidence_snippet(
        self,
        term: str,
        structured_resume: Dict[str, Any],
        preferred_section: Optional[str] = None
    ) -> Tuple[str, str]:
        """
        Find the exact sentence or bullet in structured resume containing term.
        Returns (snippet, section_name).
        """
        sections = structured_resume.get("sections", {})

        # 1. Search preferred section first
        if preferred_section and preferred_section in sections:
            sec_text = sections[preferred_section]
            snippet = self._extract_matching_sentence(term, sec_text)
            if snippet:
                return (snippet, preferred_section)

        # 2. Search other sections in order: experience, skills, projects, summary, education, certifications
        for sec_name in ["experience", "skills", "projects", "summary", "education", "certifications"]:
            if sec_name in sections:
                sec_text = sections[sec_name]
                snippet = self._extract_matching_sentence(term, sec_text)
                if snippet:
                    return (snippet, sec_name)

        # 3. Search raw clean_text
        doc_clean = structured_resume.get("clean_text", "")
        snippet = self._extract_matching_sentence(term, doc_clean)
        if snippet:
            return (snippet, "experience")

        return (f"Mentioned in resume: {term.title()}", "experience")

    def _extract_matching_sentence(self, term: str, text: Optional[str]) -> Optional[str]:
        """Extract a single clean sentence or bullet containing the term."""
        if not text:
            return None

        # Split into lines / bullets
        lines = [line.strip().lstrip('• ') for line in text.split('\n') if line.strip()]
        term_lower = term.lower()

        for line in lines:
            if re.search(rf'\b{re.escape(term_lower)}\b', line.lower()):
                # Bound length to 200 chars
                return line[:200].strip()

        return None

    def _is_evidence_from_jd_only(
        self,
        evidence: str,
        parsed_jd: ParsedJobDescription,
        full_resume_text: str
    ) -> bool:
        """
        Strict Security Guard:
        Returns True if the evidence string appears verbatim in the raw JD
        but is completely missing from the candidate's resume text.
        """
        if not evidence or evidence == NOT_CLEARLY_MENTIONED_PHRASE:
            return False

        norm_ev = ' '.join(evidence.lower().split())
        norm_jd = ' '.join(parsed_jd.raw_text.lower().split()) if parsed_jd.raw_text else ""
        norm_res = ' '.join(full_resume_text.lower().split())

        if len(norm_ev) > 20 and norm_ev in norm_jd and norm_ev not in norm_res:
            return True

        return False


# Singleton instance
default_jd_matcher = JDMatcher()

def match_job_description(
    parsed_jd: ParsedJobDescription,
    structured_resume: Dict[str, Any],
    grounded_agent_results: Optional[Dict[str, Any]] = None,
    target_role: str = ""
) -> Dict[str, Any]:
    """Module-level convenience helper for JD matching."""
    return default_jd_matcher.match(
        parsed_jd=parsed_jd,
        structured_resume=structured_resume,
        grounded_agent_results=grounded_agent_results,
        target_role=target_role
    )
