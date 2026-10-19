"""
Integration Adapter for ResumeAI Career Track.
Connects existing Phase 1-8 submission outputs with the Career Track modules.
Guarantees:
- Zero modifications to Phase 1-8 multi-agent orchestration or quality gates.
- Graceful deterministic execution even if AI analysis is in standby or failed mode.
- Extracts verified evidence from structured resume sections and analysis records.
"""

import re
import json
from typing import Dict, Any, Optional, List, Tuple
from services.resume_service import get_submission
from services.career_track.models import (
    SkillProfile,
    SkillItem,
    CareerProfile,
    SkillGap,
    Roadmap,
    UserProgress,
    NotificationItem
)
from services.career_track.skill_gap_engine import SkillGapEngine
from services.career_track.career_profile_service import CareerProfileService
from services.career_track.roadmap_engine import RoadmapEngine
from services.career_track.progress_service import ProgressService
from services.career_track.notification_service import NotificationService
from database.career_db import (
    save_skill_profile,
    get_skill_profile,
    save_career_profile,
    get_career_profile,
    save_skill_gaps,
    get_skill_gaps,
    save_roadmap,
    get_roadmap
)


# Known technology lexicon for deterministic resume extraction when AI is standby
KNOWN_SKILLS_LEXICON = [
    ("Python", r"\bpython\b"),
    ("Java", r"\bjava\b"),
    ("JavaScript", r"\bjavascript\b|\bjs\b|\bes6\b"),
    ("TypeScript", r"\btypescript\b|\bts\b"),
    ("C++", r"\bc\+\+\b"),
    ("C#", r"\bc#\b"),
    ("HTML", r"\bhtml\b|\bhtml5\b"),
    ("CSS", r"\bcss\b|\bcss3\b"),
    ("React", r"\breact\b|\breactjs\b"),
    ("Next.js", r"\bnext\.?js\b"),
    ("Angular", r"\bangular\b"),
    ("Vue", r"\bvue\b|\bvuejs\b"),
    ("Node.js", r"\bnode\b|\bnodejs\b|\bnode\.js\b"),
    ("Express", r"\bexpress\b|\bexpress\.?js\b"),
    ("Flask", r"\bflask\b"),
    ("Django", r"\bdjango\b"),
    ("SQL", r"\bsql\b"),
    ("PostgreSQL", r"\bpostgresql\b|\bpostgres\b"),
    ("MySQL", r"\bmysql\b"),
    ("MongoDB", r"\bmongodb\b|\bmongo\b"),
    ("Redis", r"\bredis\b"),
    ("REST APIs", r"\brest\b|\brestful\b|\brest api\b|\bapis\b"),
    ("Git", r"\bgit\b|\bgithub\b|\bgitlab\b"),
    ("Docker", r"\bdocker\b"),
    ("Kubernetes", r"\bkubernetes\b|\bk8s\b"),
    ("AWS", r"\baws\b|\bamazon web services\b"),
    ("Data Structures", r"\bdata structures\b|\balgorithms\b"),
    ("Machine Learning", r"\bmachine learning\b|\bml\b"),
    ("Pandas", r"\bpandas\b"),
    ("NumPy", r"\bnumpy\b"),
    ("Scikit-Learn", r"\bscikit-learn\b|\bsklearn\b"),
    ("Statistics", r"\bstatistics\b|\bstatistical analysis\b|\bprobability\b"),
    ("Data Analysis", r"\bdata analysis\b|\beda\b"),
    ("Deep Learning", r"\bdeep learning\b|\bneural networks\b"),
    ("Tailwind CSS", r"\btailwind\b|\btailwindcss\b"),
    ("System Design", r"\bsystem design\b|\bdistributed systems\b"),
    ("Object-Oriented Programming", r"\boop\b|\bobject-oriented\b"),
]



class CareerTrackAdapter:
    """
    Adapter between existing resume submission records and the Career Track.
    """

    def __init__(self):
        self.gap_engine = SkillGapEngine()
        self.profile_service = CareerProfileService()
        self.roadmap_engine = RoadmapEngine()
        self.progress_service = ProgressService()
        self.notification_service = NotificationService()

    def extract_skills_from_submission(self, submission: Dict[str, Any]) -> SkillProfile:
        """
        Extract demonstrated skills from parsed resume text and AI analysis findings.
        Grounded directly in resume text quotes.
        """
        submission_id = submission.get("id", "")
        parsed = submission.get("parsed") or {}
        sections = parsed.get("sections") or {}
        analysis = submission.get("analysis") or {}

        detected: List[SkillItem] = []
        found_names = set()

        # 1. First priority: categorized_skills from completed Phase 5 multi-agent analysis
        if isinstance(analysis, dict) and "categorized_skills" in analysis:
            categorized = analysis.get("categorized_skills") or {}
            for cat_name, skill_list in categorized.items():
                if isinstance(skill_list, list):
                    for s in skill_list:
                        s_name = str(s).strip()
                        if s_name and s_name.lower() not in found_names:
                            found_names.add(s_name.lower())
                            detected.append(SkillItem(
                                name=s_name,
                                category=cat_name,
                                evidence=f"Verified in resume skills analysis ({cat_name})",
                                source_section="skills",
                                status="Demonstrated"
                            ))

        # 1b. Support flat skills lists from parsed JSON or analysis data
        flat_skills = []
        if isinstance(analysis, dict):
            flat_skills.extend(analysis.get("detected_skills") or [])
            flat_skills.extend(analysis.get("technical_skills") or [])
        if isinstance(parsed, dict):
            p_skills = parsed.get("skills")
            if isinstance(p_skills, list):
                flat_skills.extend(p_skills)
            elif isinstance(p_skills, dict):
                for cat_items in p_skills.values():
                    if isinstance(cat_items, list):
                        flat_skills.extend(cat_items)
            flat_skills.extend(parsed.get("detected_skills") or [])

        for s in flat_skills:
            if isinstance(s, dict):
                s_name = s.get("name") or s.get("skill") or ""
            else:
                s_name = str(s).strip()
            if s_name and s_name.lower() not in found_names:
                found_names.add(s_name.lower())
                detected.append(SkillItem(
                    name=s_name,
                    category="technical",
                    evidence="Verified in parsed resume skills",
                    source_section="skills",
                    status="Demonstrated"
                ))

        # 2. Extract from structured sections or raw clean resume text
        search_targets = [
            ("skills", sections.get("skills", "")),
            ("experience", sections.get("experience", "")),
            ("projects", sections.get("projects", "")),
            ("education", sections.get("education", "")),
            ("resume_text", submission.get("clean_text") or submission.get("extracted_text") or "")
        ]

        for sec_name, sec_text in search_targets:
            if not sec_text:
                continue
            for skill_name, pattern in KNOWN_SKILLS_LEXICON:
                if skill_name.lower() in found_names:
                    continue
                match = re.search(pattern, sec_text, re.IGNORECASE)
                if match:
                    found_names.add(skill_name.lower())
                    # Extract snippet around match for evidence grounding
                    start = max(0, match.start() - 30)
                    end = min(len(sec_text), match.end() + 30)
                    snippet = sec_text[start:end].replace("\n", " ").strip()
                    detected.append(SkillItem(
                        name=skill_name,
                        category="technical",
                        evidence=f"Found in {sec_name}: '...{snippet}...'",
                        source_section=sec_name,
                        status="Demonstrated"
                    ))

        return SkillProfile(
            submission_id=submission_id,
            detected_skills=detected,
            total_detected=len(detected)
        )

    def initialize_career_track(self, submission_id: str) -> Dict[str, Any]:
        """
        Orchestrate complete deterministic initialization of the Career Track
        for a given submission record.
        """
        submission = get_submission(submission_id)
        if not submission:
            raise ValueError(f"Submission with ID '{submission_id}' not found.")

        raw_role = (submission.get("target_role") or "").strip()
        job_description = submission.get("job_description", "")
        analysis = submission.get("analysis") or {}

        # 1. Extract candidate skills
        skill_profile = self.extract_skills_from_submission(submission)
        save_skill_profile(skill_profile)

        # 2. Resolve or infer candidate career track
        detected_names = set(s.name.lower() for s in skill_profile.detected_skills)
        if raw_role and raw_role.lower() not in ("software developer", "developer", "engineer", "software professional"):
            target_role = raw_role
        else:
            # Deterministic inference based on verified resume skills
            data_skills = {"pandas", "numpy", "machine learning", "scikit-learn", "statistics", "data analysis", "deep learning"}
            frontend_skills = {"html", "css", "react", "javascript", "typescript", "angular", "vue", "tailwind css", "next.js"}
            backend_skills = {"node.js", "flask", "django", "postgresql", "mysql", "mongodb", "rest apis", "express"}

            data_score = len(detected_names.intersection(data_skills))
            fe_score = len(detected_names.intersection(frontend_skills))
            be_score = len(detected_names.intersection(backend_skills))

            if data_score >= 2 and data_score >= fe_score and data_score >= be_score:
                target_role = "Data Scientist"
            elif fe_score >= 2 and fe_score > be_score and fe_score >= data_score:
                target_role = "Frontend Developer"
            elif be_score >= 2 and be_score > fe_score and be_score >= data_score:
                target_role = "Backend Developer"
            elif fe_score >= 1 and be_score >= 1:
                target_role = "Full Stack Developer"
            elif raw_role:
                target_role = raw_role
            else:
                target_role = "Software Engineer"


        # 2. Extract JD required/preferred skills if present
        jd_required: List[str] = []
        jd_preferred: List[str] = []
        if isinstance(analysis, dict) and "job_description_analysis" in analysis:
            jd_info = analysis.get("job_description_analysis") or {}
            jd_required = jd_info.get("missing_skills", []) + jd_info.get("matched_skills", [])
        elif job_description:
            # Deterministic scan of JD text for required skills
            for s_name, pattern in KNOWN_SKILLS_LEXICON:
                if re.search(pattern, job_description, re.IGNORECASE):
                    jd_required.append(s_name)

        # 3. Analyze skill gaps
        skill_gaps = self.gap_engine.analyze_gaps(
            submission_id=submission_id,
            skill_profile=skill_profile,
            target_role=target_role,
            jd_required_skills=jd_required,
            jd_preferred_skills=jd_preferred
        )
        save_skill_gaps(skill_gaps, submission_id)

        # 4. Synthesize Career Profile
        career_profile = self.profile_service.build_profile(
            submission_id=submission_id,
            target_role=target_role,
            skill_profile=skill_profile,
            skill_gaps=skill_gaps,
            structured_resume=submission.get("parsed") or {}
        )
        save_career_profile(career_profile)

        # 5. Generate Roadmap
        roadmap = self.roadmap_engine.generate_roadmap(
            submission_id=submission_id,
            target_role=target_role,
            skill_profile=skill_profile,
            skill_gaps=skill_gaps
        )
        save_roadmap(roadmap)

        # 6. Initialize Progress Tracking
        progress = self.progress_service.get_or_create_progress(submission_id)

        # 7. Generate Initial State-Based Notifications
        notifications = self.notification_service.generate_initial_notifications(
            submission_id=submission_id,
            target_role=target_role,
            skill_gaps=skill_gaps
        )

        return {
            "success": True,
            "submission_id": submission_id,
            "target_role": target_role,
            "career_profile": career_profile.to_dict(),
            "skill_profile": skill_profile.to_dict(),
            "skill_gaps": [g.to_dict() for g in skill_gaps],
            "roadmap": roadmap.to_dict(),
            "user_progress": progress.to_dict(),
            "notifications": [n.to_dict() for n in notifications]
        }
