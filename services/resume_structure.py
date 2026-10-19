import re
from typing import Dict, List, Tuple, Optional

# Canonical sections expected in Phase 2 & Phase 3
CANONICAL_SECTIONS = [
    "contact",
    "summary",
    "education",
    "skills",
    "experience",
    "projects",
    "certifications",
    "achievements",
    "languages",
    "interests",
    "references"
]

# Patterns mapping section headings to canonical names
# Evaluated in priority order; regex is case-insensitive.
HEADING_PATTERNS = [
    # Contact
    (
        "contact",
        re.compile(
            r'^(?:contact(?:\s+information|\s+info|\s+details)?|personal\s+(?:details|information|info))$',
            re.IGNORECASE
        )
    ),
    # Summary / Profile / Objective / About
    (
        "summary",
        re.compile(
            r'^(?:(?:professional|executive|career|personal)\s+)?(?:summary|profile|overview|objective|bio)|about(?:\s+me)?$',
            re.IGNORECASE
        )
    ),
    # Education
    (
        "education",
        re.compile(
            r'^(?:education(?:\s+(?:&|and)\s+(?:training|qualifications))?|academic(?:\s+(?:background|history|qualifications|credentials))?|academics|qualifications)$',
            re.IGNORECASE
        )
    ),
    # Skills
    (
        "skills",
        re.compile(
            r'^(?:(?:technical|core|key|professional|computer|soft|hard)\s+)?(?:skills|competencies|proficiencies|technologies|toolkit|skill\s+set)|tools\s+(?:&|and)\s+technologies|areas\s+of\s+expertise$',
            re.IGNORECASE
        )
    ),
    # Experience
    (
        "experience",
        re.compile(
            r'^(?:(?:work|professional|employment|career|relevant|job)\s+)?(?:experience|history|employment)$',
            re.IGNORECASE
        )
    ),
    # Projects
    (
        "projects",
        re.compile(
            r'^(?:(?:personal|technical|key|academic|selected|notable)\s+)?projects$',
            re.IGNORECASE
        )
    ),
    # Certifications
    (
        "certifications",
        re.compile(
            r'^(?:certifications?|certificates?|licenses?(?:\s+(?:&|and)\s+certifications?)?|accreditations?|credentials)$',
            re.IGNORECASE
        )
    ),
    # Achievements / Awards
    (
        "achievements",
        re.compile(
            r'^(?:(?:honors?|awards?)(?:\s+(?:&|and)\s+(?:achievements?|honors?|accomplishments?))?|achievements?|accomplishments?)$',
            re.IGNORECASE
        )
    ),
    # Languages
    (
        "languages",
        re.compile(
            r'^(?:languages?(?:\s+(?:skills|proficiency|known))?)$',
            re.IGNORECASE
        )
    ),
    # Interests / Hobbies
    (
        "interests",
        re.compile(
            r'^(?:interests|hobbies(?:\s+(?:&|and)\s+interests)?|extracurricular(?:\s+activities)?|activities)$',
            re.IGNORECASE
        )
    ),
    # References
    (
        "references",
        re.compile(
            r'^(?:references?(?:\s+available\s+upon\s+request)?|professional\s+references)$',
            re.IGNORECASE
        )
    ),
]


def normalize_heading_candidate(line: str) -> str:
    """
    Clean a candidate line for heading classification:
    - Strips markdown symbols (##, **, __)
    - Strips surrounding brackets, colons, hyphens, bars
    - Collapses internal whitespace
    - Condenses single-spaced letters (e.g. 'E X P E R I E N C E' -> 'EXPERIENCE')
    """
    cleaned = line.strip()
    
    # Strip markdown headers or list markers
    cleaned = re.sub(r'^[#*\-•_\[\]]+\s*', '', cleaned)
    cleaned = re.sub(r'[\s#*\-•_:|\[\]]+$', '', cleaned)
    
    # Check for spaced out characters (e.g. "W O R K  E X P E R I E N C E" or "S K I L L S")
    multi_space_parts = [p.strip() for p in re.split(r'\s{2,}', cleaned) if p.strip()]
    if len(multi_space_parts) > 1 and all(all(len(c) == 1 for c in part.split()) for part in multi_space_parts):
        condensed_parts = ["".join(part.split()) for part in multi_space_parts]
        cleaned = " ".join(condensed_parts)
    else:
        words = cleaned.split()
        if words and all(len(w) == 1 for w in words) and len(words) >= 3:
            cleaned = "".join(words)
            
    # Normalize internal spaces
    cleaned = re.sub(r'\s+', ' ', cleaned).strip()
    return cleaned


def identify_heading(line: str) -> Optional[str]:
    """
    Determine if a line is a section heading.
    Returns canonical section name (e.g. 'education') or None.
    """
    if not line or len(line.strip()) > 60:
        return None

    candidate = normalize_heading_candidate(line)
    if not candidate or len(candidate) < 3:
        return None

    # Test candidate against known heading patterns
    for section_name, pattern in HEADING_PATTERNS:
        if pattern.match(candidate):
            return section_name

    return None


def extract_sections(text: str) -> Dict[str, str]:
    """
    Parse cleaned text into canonical sections.
    
    Returns a dictionary guaranteed to contain all canonical section keys.
    Missing sections have value "".
    """
    # Initialize all canonical sections with empty strings
    sections: Dict[str, str] = {sec: "" for sec in CANONICAL_SECTIONS}
    
    if not text or not text.strip():
        return sections

    lines = text.split('\n')
    current_section: Optional[str] = None
    section_buffers: Dict[str, List[str]] = {sec: [] for sec in CANONICAL_SECTIONS}
    preamble_lines: List[str] = []

    for line in lines:
        detected_heading = identify_heading(line)
        
        if detected_heading:
            current_section = detected_heading
            continue
            
        if current_section is None:
            # Lines before the first recognized section heading (typically contact/header info)
            if line.strip():
                preamble_lines.append(line)
        else:
            section_buffers[current_section].append(line)

    # Compile buffered text for each section
    for sec in CANONICAL_SECTIONS:
        sections[sec] = "\n".join(section_buffers[sec]).strip()

    # If contact section was not explicitly labeled, but preamble lines exist before the first heading,
    # assign the preamble to the contact section.
    if not sections["contact"] and preamble_lines:
        sections["contact"] = "\n".join(preamble_lines).strip()

    return sections
