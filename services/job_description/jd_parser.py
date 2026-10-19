import re
import logging
from typing import List, Dict, Any, Optional, Tuple

from .jd_structure import (
    ParsedJobDescription,
    JobRequirement,
    JobMetadata,
    RequirementCategory,
    RequirementPriority
)
from services.quality.skill_verifier import KNOWN_SAFE_ALIASES

logger = logging.getLogger(__name__)

# Common bullet characters
BULLET_CHARS = r'[\u2022\u2023\u25E6\u2043\u2219\u25AA\u25AB\u25CF\u25CB\u25A0\u25A1\u25B6\u27A4\u2713\u2714\u2013\u2014\*\-]'

# Section headers detection
SECTION_PATTERNS = {
    "responsibilities": re.compile(
        r'^(?:key\s+)?(?:responsibilities|duties|what\s+you(?:\'ll|\s+will)\s+do|role\s+responsibilities|the\s+role|core\s+functions|day\s+to\s+day)\b',
        re.IGNORECASE
    ),
    "required": re.compile(
        r'^(?:basic\s+qualifications|minimum\s+qualifications|required\s+qualifications|requirements|must\s+haves?|what\s+you\s+need|what\s+you(?:\'ll|\s+will)\s+need|who\s+you\s+are|key\s+requirements|mandatory\s+skills?)\b',
        re.IGNORECASE
    ),
    "preferred": re.compile(
        r'^(?:preferred\s+qualifications|preferred\s+skills?|nice\s+to\s+haves?|good\s+to\s+haves?|bonus\s+points?|bonus\s+qualifications?|desired\s+skills?|additional\s+skills?)\b',
        re.IGNORECASE
    ),
    "education": re.compile(
        r'^(?:education|educational\s+background|academic\s+qualifications)\b',
        re.IGNORECASE
    ),
    "about": re.compile(
        r'^(?:about\s+the\s+role|about\s+us|job\s+summary|overview|company\s+overview)\b',
        re.IGNORECASE
    )
}

# Required / Preferred phrasing patterns
REQUIRED_PHRASES = [
    "required", "must have", "must", "mandatory", "essential",
    "minimum", "you will need", "required qualifications", "basic qualifications"
]
PREFERRED_PHRASES = [
    "preferred", "nice to have", "good to have", "bonus", "plus",
    "desirable", "preferred qualifications", "advantageous"
]

# Experience years patterns
EXPERIENCE_PATTERNS = [
    re.compile(r'(?:minimum|at least)\s+(?P<years>\d+(?:\.\d+)?)\s*\+?\s*years?(?:\s+of)?(?:\s+experience)?(?:\s+(?:in|with))?\s*(?P<context>[^,.;\n•]+)?', re.IGNORECASE),
    re.compile(r'(?P<years>\d+(?:\.\d+)?)\s*\+\s*years?(?:\s+of)?(?:\s+experience)?(?:\s+(?:in|with))?\s*(?P<context>[^,.;\n•]+)?', re.IGNORECASE),
    re.compile(r'(?P<years>\d+(?:\.\d+)?)\s*(?:to|-)\s*(?:\d+(?:\.\d+)?\s*)?years?(?:\s+of)?(?:\s+experience)?(?:\s+(?:in|with))?\s*(?P<context>[^,.;\n•]+)?', re.IGNORECASE),
    re.compile(r'(?P<years>\d+(?:\.\d+)?)\s*years?(?:\s+of)?(?:\s+experience)?(?:\s+(?:in|with))?\s*(?P<context>[^,.;\n•]+)?', re.IGNORECASE),
]

# Education regex patterns
EDUCATION_PATTERNS = [
    re.compile(r'\b(?:bachelor\'?s(?:\s+degree)?|b\.?tech|b\.?e\.?|b\.?s\.?|ba)\b(?:\s+(?:in|of)\s+[A-Za-z\s]+)?', re.IGNORECASE),
    re.compile(r'\b(?:master\'?s(?:\s+degree)?|m\.?tech|m\.?s\.?|mba|m\.?e\.?)\b(?:\s+(?:in|of)\s+[A-Za-z\s]+)?', re.IGNORECASE),
    re.compile(r'\b(?:ph\.?d\.?|doctorate)\b', re.IGNORECASE),
    re.compile(r'\b(?:computer\s+science\s+degree|degree\s+in\s+(?:computer\s+science|engineering|information\s+technology|stem))\b', re.IGNORECASE),
    re.compile(r'\bequivalent\s+(?:practical\s+)?(?:degree|experience)\b', re.IGNORECASE)
]

# Certification patterns
CERTIFICATION_PATTERNS = [
    re.compile(r'\b(?:aws\s+certified(?:\s+(?:solutions\s+architect|developer|sysops|devops))?)\b', re.IGNORECASE),
    re.compile(r'\b(?:azure\s+(?:certified|certification)(?:\s+[A-Za-z]+)?)\b', re.IGNORECASE),
    re.compile(r'\b(?:google\s+cloud\s+(?:certified|certification|pca))\b', re.IGNORECASE),
    re.compile(r'\b(?:gcp\s+(?:certified|certification))\b', re.IGNORECASE),
    re.compile(r'\b(?:cissp|cism|ceh|ccna|ccnp|cka|ckad|pmp|scrum\s+master|csm)\b', re.IGNORECASE)
]

# Standard technical competencies & tools
TECHNICAL_SKILLS = [
    "python", "java", "javascript", "typescript", "golang", "go", "c++", "c#", "ruby", "php", "rust", "solidity",
    "swift", "kotlin", "scala", "sql", "html", "css", "bash", "shell",
    "react", "react.js", "reactjs", "angular", "vue", "vue.js", "vuejs", "node", "node.js", "nodejs",
    "express", "django", "flask", "fastapi", "spring", "spring boot", ".net", "asp.net", "ruby on rails",
    "postgresql", "postgres", "mysql", "mongodb", "redis", "cassandra", "oracle", "sqlite", "dynamodb", "elasticsearch",
    "aws", "amazon web services", "azure", "gcp", "google cloud platform", "google cloud",
    "docker", "kubernetes", "k8s", "terraform", "ansible", "ci/cd", "git", "github", "gitlab", "linux",
    "kafka", "rabbitmq", "graphql", "rest", "restful api", "microservices", "grpc",
    "machine learning", "deep learning", "pytorch", "tensorflow", "pandas", "numpy", "spark", "hadoop",
    "airflow", "databricks", "snowflake"
]

# Soft skills
SOFT_SKILLS = [
    "communication", "leadership", "mentorship", "agile", "scrum", "collaboration",
    "teamwork", "problem solving", "critical thinking", "time management", "stakeholder management"
]


class JDParser:
    """
    Deterministic Job Description Parser.
    Extracts structured requirements (skills, experience, education, certifications,
    responsibilities) and priorities (must-have vs. nice-to-have) from raw JD text.
    Zero external network or LLM calls.
    """

    def clean_text(self, text: Optional[str]) -> str:
        """Normalize line endings, whitespace, and bullet glyphs."""
        if not text or not isinstance(text, str):
            return ""

        # Normalize line endings
        cleaned = text.replace('\r\n', '\n').replace('\r', '\n')
        # Remove zero-width & non-breaking spaces
        cleaned = cleaned.replace('\xa0', ' ').replace('\u200b', '').replace('\ufeff', '')
        # Standardize bullets to '• '
        cleaned = re.sub(rf'^[ \t]*{BULLET_CHARS}[ \t]*', '• ', cleaned, flags=re.MULTILINE)

        # Clean line by line
        lines = []
        for line in cleaned.split('\n'):
            line_str = line.strip()
            if line_str.startswith('• '):
                body = ' '.join(line_str[2:].split())
                lines.append(f"• {body}")
            else:
                lines.append(' '.join(line_str.split()))

        # Collapse excess empty lines
        return '\n'.join(lines)

    def parse(self, raw_text: Optional[str], target_role: str = "") -> ParsedJobDescription:
        """
        Parse raw job description into structured requirements and metadata.
        """
        if not raw_text or not str(raw_text).strip():
            return ParsedJobDescription(
                job_metadata=JobMetadata(role_title=target_role.strip()),
                requirements=[],
                raw_text=raw_text or "",
                clean_text="",
                is_empty=True
            )

        clean = self.clean_text(raw_text)
        if not clean.strip():
            return ParsedJobDescription(
                job_metadata=JobMetadata(role_title=target_role.strip()),
                requirements=[],
                raw_text=raw_text,
                clean_text="",
                is_empty=True
            )

        metadata = self._extract_metadata(clean, target_role)
        sections = self._split_sections(clean)
        requirements = self._extract_requirements(sections, clean)

        return ParsedJobDescription(
            job_metadata=metadata,
            requirements=requirements,
            raw_text=raw_text,
            clean_text=clean,
            is_empty=False
        )

    def _extract_metadata(self, text: str, target_role: str) -> JobMetadata:
        """Extract high-level role, seniority, and employment type."""
        meta = JobMetadata(role_title=target_role.strip())
        text_lower = text.lower()

        # Seniority signals
        if "senior" in text_lower or "sr." in text_lower or "lead" in text_lower or "principal" in text_lower:
            meta.seniority_level = "Senior / Lead"
        elif "junior" in text_lower or "jr." in text_lower or "entry" in text_lower or "intern" in text_lower:
            meta.seniority_level = "Junior / Entry"
        elif "mid" in text_lower or "intermediate" in text_lower:
            meta.seniority_level = "Mid-Level"

        # Employment type
        if "full-time" in text_lower or "full time" in text_lower:
            meta.employment_type = "Full-Time"
        elif "part-time" in text_lower or "part time" in text_lower:
            meta.employment_type = "Part-Time"
        elif "contract" in text_lower or "contractor" in text_lower:
            meta.employment_type = "Contract"

        return meta

    def _split_sections(self, clean_text: str) -> List[Tuple[str, str]]:
        """
        Split document into list of (section_type, line_content).
        section_type is one of: 'required', 'preferred', 'responsibilities', 'education', 'about', 'general'.
        """
        lines = clean_text.split('\n')
        current_section = "general"
        sections_data: List[Tuple[str, str]] = []

        for line in lines:
            line_str = line.strip()
            if not line_str:
                continue

            # Check if line is a section heading
            heading_type = self._detect_section_heading(line_str)
            if heading_type:
                current_section = heading_type
                continue

            sections_data.append((current_section, line_str))

        return sections_data

    def _detect_section_heading(self, line: str) -> Optional[str]:
        """Check if a line matches known section heading patterns."""
        trimmed = line.strip()
        if trimmed.startswith(('•', '-', '*', '–', '+')):
            return None

        clean_line = trimmed.rstrip(':').strip()
        if len(clean_line) > 60 or len(clean_line.split()) > 6:
            return None

        for sec_name, pattern in SECTION_PATTERNS.items():
            if pattern.search(clean_line):
                return sec_name
        return None

    def _extract_requirements(
        self,
        sections: List[Tuple[str, str]],
        full_text: str
    ) -> List[JobRequirement]:
        """
        Extract requirements deterministically with stable IDs (req_001, req_002, ...).
        """
        requirements: List[JobRequirement] = []
        seen_keys = set()
        req_counter = 1

        for sec_type, line in sections:
            clean_line = line.lstrip('• ').strip()
            if not clean_line or len(clean_line) < 3:
                continue

            line_lower = clean_line.lower()

            # Determine line priority
            priority = self._determine_priority(sec_type, line_lower)

            # 1. Check Experience Years
            exp_item = self._extract_experience(clean_line, priority)
            if exp_item:
                dedup_key = f"exp_{exp_item.minimum_years}_{exp_item.requirement.lower()}"
                if dedup_key not in seen_keys:
                    exp_item.id = f"req_{req_counter:03d}"
                    requirements.append(exp_item)
                    seen_keys.add(dedup_key)
                    req_counter += 1

            # 2. Check Education
            edu_item = self._extract_education(clean_line, priority)
            if edu_item:
                dedup_key = f"edu_{edu_item.requirement.lower()}"
                if dedup_key not in seen_keys:
                    edu_item.id = f"req_{req_counter:03d}"
                    requirements.append(edu_item)
                    seen_keys.add(dedup_key)
                    req_counter += 1

            # 3. Check Certifications
            cert_item = self._extract_certification(clean_line, priority)
            if cert_item:
                dedup_key = f"cert_{cert_item.requirement.lower()}"
                if dedup_key not in seen_keys:
                    cert_item.id = f"req_{req_counter:03d}"
                    requirements.append(cert_item)
                    seen_keys.add(dedup_key)
                    req_counter += 1

            # 4. Check Technical Skills
            tech_items = self._extract_technical_skills(clean_line, priority)
            for t_item in tech_items:
                dedup_key = f"tech_{t_item.requirement.lower()}"
                if dedup_key not in seen_keys:
                    t_item.id = f"req_{req_counter:03d}"
                    requirements.append(t_item)
                    seen_keys.add(dedup_key)
                    req_counter += 1

            # 5. Check Soft Skills
            soft_items = self._extract_soft_skills(clean_line, priority)
            for s_item in soft_items:
                dedup_key = f"soft_{s_item.requirement.lower()}"
                if dedup_key not in seen_keys:
                    s_item.id = f"req_{req_counter:03d}"
                    requirements.append(s_item)
                    seen_keys.add(dedup_key)
                    req_counter += 1

            # 6. Check Responsibilities
            if sec_type == "responsibilities" and not (exp_item or edu_item or cert_item or tech_items):
                resp_item = self._extract_responsibility(clean_line)
                if resp_item:
                    dedup_key = f"resp_{resp_item.requirement[:40].lower()}"
                    if dedup_key not in seen_keys:
                        resp_item.id = f"req_{req_counter:03d}"
                        requirements.append(resp_item)
                        seen_keys.add(dedup_key)
                        req_counter += 1

        return requirements

    def _determine_priority(self, section_type: str, line_lower: str) -> str:
        """Determine must-have vs. nice-to-have vs. unspecified."""
        # 1. In-line keywords have highest specificity
        for pref in PREFERRED_PHRASES:
            if re.search(rf'\b{re.escape(pref)}\b', line_lower):
                return RequirementPriority.NICE_TO_HAVE

        for req in REQUIRED_PHRASES:
            if re.search(rf'\b{re.escape(req)}\b', line_lower):
                return RequirementPriority.MUST_HAVE

        # 2. Section-level context
        if section_type == "preferred":
            return RequirementPriority.NICE_TO_HAVE
        elif section_type == "required":
            return RequirementPriority.MUST_HAVE

        return RequirementPriority.UNSPECIFIED

    def _extract_experience(self, line: str, priority: str) -> Optional[JobRequirement]:
        """Extract explicit years-of-experience requirement."""
        for pattern in EXPERIENCE_PATTERNS:
            match = pattern.search(line)
            if match:
                years_str = match.group("years")
                try:
                    years = float(years_str)
                except (ValueError, TypeError):
                    years = 1.0

                context = match.group("context") or ""
                context_clean = ' '.join(context.split())[:120].strip()

                req_text = f"{int(years) if years.is_integer() else years}+ years of experience"
                if context_clean:
                    req_text += f" in {context_clean}"

                # Prioritize must_have for minimum experience requirements
                final_priority = RequirementPriority.MUST_HAVE if priority == RequirementPriority.UNSPECIFIED else priority

                return JobRequirement(
                    id="",
                    category=RequirementCategory.EXPERIENCE_YEARS,
                    requirement=req_text,
                    priority=final_priority,
                    context=line[:200],
                    minimum_years=years,
                    source_text=line[:300]
                )
        return None

    def _extract_education(self, line: str, priority: str) -> Optional[JobRequirement]:
        """Extract explicit education requirement."""
        for pattern in EDUCATION_PATTERNS:
            match = pattern.search(line)
            if match:
                edu_text = ' '.join(match.group(0).split())
                return JobRequirement(
                    id="",
                    category=RequirementCategory.EDUCATION,
                    requirement=edu_text.title(),
                    priority=priority,
                    context=line[:200],
                    source_text=line[:300]
                )
        return None

    def _extract_certification(self, line: str, priority: str) -> Optional[JobRequirement]:
        """Extract explicit certification requirement."""
        for pattern in CERTIFICATION_PATTERNS:
            match = pattern.search(line)
            if match:
                cert_text = ' '.join(match.group(0).split())
                return JobRequirement(
                    id="",
                    category=RequirementCategory.CERTIFICATION,
                    requirement=cert_text.title(),
                    priority=priority,
                    context=line[:200],
                    source_text=line[:300]
                )
        return None

    def _extract_technical_skills(self, line: str, priority: str) -> List[JobRequirement]:
        """Extract recognized technical tools and frameworks from the line."""
        found = []
        line_lower = f" {line.lower()} "

        cat = (
            RequirementCategory.PREFERRED_TECHNICAL_SKILL
            if priority == RequirementPriority.NICE_TO_HAVE
            else RequirementCategory.REQUIRED_TECHNICAL_SKILL
        )

        for skill in TECHNICAL_SKILLS:
            # Word boundary check
            escaped = re.escape(skill)
            if re.search(r'[+#\.]', skill):
                pattern = rf'(?:^|[\s,;/()|\[\]:–—-]|\b){escaped}(?:[\s,;/()|\[\]:–—-]|\b|$)'
            else:
                pattern = rf'\b{escaped}\b'

            if re.search(pattern, line_lower):
                # Standard display name format
                display_name = skill.upper() if len(skill) <= 3 and skill not in ["go", "git"] else skill.title()
                if skill == "postgresql":
                    display_name = "PostgreSQL"
                elif skill in ["k8s", "kubernetes"]:
                    display_name = "Kubernetes"
                elif skill in ["node.js", "nodejs", "node"]:
                    display_name = "Node.js"
                elif skill in ["react.js", "reactjs", "react"]:
                    display_name = "React"
                elif skill in ["vue.js", "vuejs", "vue"]:
                    display_name = "Vue.js"
                elif skill in ["aws", "amazon web services"]:
                    display_name = "AWS"
                elif skill in ["gcp", "google cloud platform", "google cloud"]:
                    display_name = "Google Cloud Platform (GCP)"
                elif skill == "ci/cd":
                    display_name = "CI/CD"

                found.append(JobRequirement(
                    id="",
                    category=cat,
                    requirement=display_name,
                    priority=priority,
                    context=line[:200],
                    source_text=line[:300]
                ))

        return found

    def _extract_soft_skills(self, line: str, priority: str) -> List[JobRequirement]:
        """Extract recognized soft skills."""
        found = []
        line_lower = f" {line.lower()} "

        cat = (
            RequirementCategory.PREFERRED_SOFT_SKILL
            if priority == RequirementPriority.NICE_TO_HAVE
            else RequirementCategory.REQUIRED_SOFT_SKILL
        )

        for skill in SOFT_SKILLS:
            if re.search(rf'\b{re.escape(skill)}\b', line_lower):
                found.append(JobRequirement(
                    id="",
                    category=cat,
                    requirement=skill.title(),
                    priority=priority,
                    context=line[:200],
                    source_text=line[:300]
                ))

        return found

    def _extract_responsibility(self, line: str) -> Optional[JobRequirement]:
        """Extract clean responsibility bullet."""
        clean = line.lstrip('• ').strip()
        if len(clean) < 15 or len(clean) > 250:
            return None

        return JobRequirement(
            id="",
            category=RequirementCategory.RESPONSIBILITY,
            requirement=clean,
            priority=RequirementPriority.UNSPECIFIED,
            context=clean,
            source_text=clean
        )


# Singleton instance
default_jd_parser = JDParser()

def parse_job_description(raw_text: Optional[str], target_role: str = "") -> ParsedJobDescription:
    """Module-level convenience helper for JD parsing."""
    return default_jd_parser.parse(raw_text, target_role=target_role)
