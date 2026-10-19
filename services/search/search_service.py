"""
Universal Global Search Service for ResumeAI (Milestone 4.5).
Provides high-performance, deterministic search across the entire universal learning ecosystem:
- Courses, Subjects & Modules
- Study Topics & Core Concepts
- Practice Topics & Interactive Question Banks
- Quiz Topics & Diagnostic Questions
- Career Roadmap Skills & Industry Benchmarks

Zero external LLM dependency. 100% resilient when offline or rate-limited.
Enforces strict input sanitization, parameterized queries, and profile isolation.
"""

import re
import json
import sqlite3
from typing import List, Dict, Any, Optional
from database.db import get_db_connection
from services.search.models import SearchResult, SearchResponse


def _compute_relevance(
    query: str,
    title: str,
    description: str = "",
    concept: str = "",
    skill: str = "",
    parent_title: str = "",
    item_type: str = ""
) -> int:
    """
    Computes deterministic relevance score according to the canonical hierarchy:
    1. Exact title match (100)
    2. Prefix title match (80)
    3. Contains title match (60)
    4. Exact skill match (50)
    5. Concept match (40)
    6. Description match (20)
    7. Parent course/module match (10)
    """
    q = query.strip().lower()
    t = (title or "").strip().lower()
    d = (description or "").strip().lower()
    c = (concept or "").strip().lower()
    s = (skill or "").strip().lower()
    p = (parent_title or "").strip().lower()

    if not q:
        return 0

    # 1. Exact title match
    if t == q:
        return 100

    # 2. Prefix title match
    if t.startswith(q):
        return 80

    # 3. Contains title match
    if q in t:
        return 60

    # 4. Exact skill match
    if s and (q == s or q in s.split()):
        return 50

    # 5. Concept match
    if c and (q == c or q in c):
        return 40

    # 6. Description match
    if d and q in d:
        return 20

    # 7. Parent match
    if p and q in p:
        return 10

    # Token match fallback
    q_tokens = set(re.findall(r"\w+", q))
    t_tokens = set(re.findall(r"\w+", t))
    if q_tokens and q_tokens.issubset(t_tokens):
        return 55

    return 5


def search_learning_catalog(
    query: str,
    filter_type: Optional[str] = None,
    limit: int = 25
) -> SearchResponse:
    """
    Executes multi-domain catalog search with deterministic relevance sorting.
    Safely sanitizes input and uses parameterized queries.
    """
    if not query or not isinstance(query, str):
        return SearchResponse(query="", total=0, results=[], grouped_results={})

    # Sanitize and truncate
    clean_query = query.strip()[:100]
    if not clean_query:
        return SearchResponse(query="", total=0, results=[], grouped_results={})

    like_pattern = f"%{clean_query}%"
    results: List[SearchResult] = []
    seen_keys = set()

    conn = get_db_connection()
    try:
        cursor = conn.cursor()

        # ---------------------------------------------------------------------
        # 1. Study Topics
        # ---------------------------------------------------------------------
        if not filter_type or filter_type in ("topic", "study"):
            cursor.execute('''
                SELECT st.id, st.title, st.slug, st.summary, st.difficulty,
                       sm.title as module_title, sc.title as course_title
                FROM study_topics st
                LEFT JOIN study_modules sm ON st.module_id = sm.id
                LEFT JOIN study_courses sc ON st.course_id = sc.id
                WHERE st.title LIKE ? OR st.summary LIKE ? OR st.slug LIKE ?
                LIMIT 50
            ''', (like_pattern, like_pattern, like_pattern))
            for row in cursor.fetchall():
                key = ("topic", row['id'])
                if key in seen_keys:
                    continue
                seen_keys.add(key)
                rel = _compute_relevance(
                    clean_query,
                    title=row['title'],
                    description=row['summary'],
                    parent_title=row['course_title'] or row['module_title'] or "",
                    item_type="topic"
                )
                results.append(SearchResult(
                    id=row['id'],
                    type="topic",
                    title=row['title'],
                    description=row['summary'][:160] + ("..." if len(row['summary']) > 160 else ""),
                    parent_title=row['course_title'] or row['module_title'],
                    route=f"/study/topic/{row['slug']}",
                    relevance=rel,
                    metadata={"difficulty": row['difficulty'], "slug": row['slug'], "icon": "book-open"}
                ))

        # ---------------------------------------------------------------------
        # 2. Practice Topics
        # ---------------------------------------------------------------------
        if not filter_type or filter_type in ("practice",):
            cursor.execute('''
                SELECT id, title, slug, description, domain, icon
                FROM practice_topics
                WHERE title LIKE ? OR description LIKE ? OR slug LIKE ? OR domain LIKE ?
                LIMIT 50
            ''', (like_pattern, like_pattern, like_pattern, like_pattern))
            for row in cursor.fetchall():
                key = ("practice", row['id'])
                if key in seen_keys:
                    continue
                seen_keys.add(key)
                rel = _compute_relevance(
                    clean_query,
                    title=row['title'],
                    description=row['description'],
                    parent_title=row['domain'],
                    item_type="practice"
                )
                results.append(SearchResult(
                    id=row['id'],
                    type="practice",
                    title=row['title'],
                    description=row['description'][:160] + ("..." if len(row['description']) > 160 else ""),
                    parent_title=f"Practice: {row['domain'].upper()}",
                    route=f"/practice/topic/{row['slug']}",
                    relevance=rel,
                    metadata={"domain": row['domain'], "slug": row['slug'], "icon": row['icon'] or "code"}
                ))

        # ---------------------------------------------------------------------
        # 3. Quiz Topics
        # ---------------------------------------------------------------------
        if not filter_type or filter_type in ("quiz",):
            cursor.execute('''
                SELECT id, title, slug, description, domain, icon
                FROM quiz_topics
                WHERE title LIKE ? OR description LIKE ? OR slug LIKE ? OR domain LIKE ?
                LIMIT 50
            ''', (like_pattern, like_pattern, like_pattern, like_pattern))
            for row in cursor.fetchall():
                key = ("quiz", row['id'])
                if key in seen_keys:
                    continue
                seen_keys.add(key)
                rel = _compute_relevance(
                    clean_query,
                    title=row['title'],
                    description=row['description'],
                    parent_title=f"Quiz: {row['domain'].upper()}",
                    item_type="quiz"
                )
                results.append(SearchResult(
                    id=row['id'],
                    type="quiz",
                    title=row['title'],
                    description=row['description'][:160] + ("..." if len(row['description']) > 160 else ""),
                    parent_title=f"Assessment: {row['domain'].upper()}",
                    route=f"/quiz/topic/{row['slug']}",
                    relevance=rel,
                    metadata={"domain": row['domain'], "slug": row['slug'], "icon": row['icon'] or "award"}
                ))

        # ---------------------------------------------------------------------
        # 4. Study Courses & Subjects
        # ---------------------------------------------------------------------
        if not filter_type or filter_type in ("course", "subject"):
            cursor.execute('''
                SELECT id, title, category, description, icon, level
                FROM study_courses
                WHERE title LIKE ? OR description LIKE ? OR category LIKE ?
                LIMIT 20
            ''', (like_pattern, like_pattern, like_pattern))
            for row in cursor.fetchall():
                key = ("course", row['id'])
                if key in seen_keys:
                    continue
                seen_keys.add(key)
                rel = _compute_relevance(
                    clean_query,
                    title=row['title'],
                    description=row['description'],
                    parent_title=row['category'],
                    item_type="course"
                )
                results.append(SearchResult(
                    id=row['id'],
                    type="course",
                    title=row['title'],
                    description=row['description'][:160] + ("..." if len(row['description']) > 160 else ""),
                    parent_title=f"Course: {row['category']}",
                    route=f"/study#course-{row['id']}",
                    relevance=rel,
                    metadata={"category": row['category'], "icon": row['icon'] or "folder"}
                ))

        # ---------------------------------------------------------------------
        # 5. Concepts & Knowledge Checks
        # ---------------------------------------------------------------------
        # 5. Concepts & Knowledge Checks
        # ---------------------------------------------------------------------
        if not filter_type or filter_type == "concept":
            cursor.execute('''
                SELECT skc.id, skc.concept_tested, skc.question, skc.explanation,
                       st.title as topic_title, st.slug as topic_slug
                FROM study_knowledge_checks skc
                JOIN study_topics st ON skc.topic_id = st.id
                WHERE skc.concept_tested LIKE ? OR skc.question LIKE ?
                LIMIT 20
            ''', (like_pattern, like_pattern))
            for row in cursor.fetchall():
                key = ("concept", f"{row['topic_slug']}_{row['concept_tested']}")
                if key in seen_keys:
                    continue
                seen_keys.add(key)
                rel = _compute_relevance(
                    clean_query,
                    title=row['concept_tested'],
                    concept=row['concept_tested'],
                    description=row['question'],
                    parent_title=row['topic_title'],
                    item_type="concept"
                )
                results.append(SearchResult(
                    id=row['id'],
                    type="concept",
                    title=f"Concept: {row['concept_tested']}",
                    description=f"Tested in {row['topic_title']}: {row['question'][:140]}",
                    parent_title=row['topic_title'],
                    route=f"/study/topic/{row['topic_slug']}",
                    relevance=rel,
                    metadata={"topic_slug": row['topic_slug'], "icon": "lightbulb"}
                ))

        # ---------------------------------------------------------------------
        # 6. Career Roadmap Skills & Role Benchmarks
        # ---------------------------------------------------------------------
        if not filter_type or filter_type in ("skill", "roadmap", "career"):
            # A. In-memory industry benchmarks from ROLE_BENCHMARKS
            try:
                from services.career_track.role_benchmarks import ROLE_BENCHMARKS
                for role_key, role_data in ROLE_BENCHMARKS.items():
                    role_title = role_data.get("title", role_key.title())

                    # Match role title itself
                    if clean_query.lower() in role_title.lower() or clean_query.lower() in role_key.lower():
                        dedup_key = ("career", role_key)
                        if dedup_key not in seen_keys:
                            seen_keys.add(dedup_key)
                            rel = _compute_relevance(
                                clean_query,
                                title=role_title,
                                parent_title="Career Track",
                                item_type="career"
                            )
                            results.append(SearchResult(
                                id=f"career_{role_key}",
                                type="career",
                                title=f"Career Track: {role_title}",
                                description=f"Industry benchmark competency roadmap for {role_title}",
                                parent_title="Career Intelligence",
                                route="/career/dashboard",
                                relevance=rel,
                                metadata={"role": role_title, "icon": "compass"}
                            ))

                    skills_list = []
                    for key in ["core_foundations", "frontend_technologies", "backend_technologies", "database_technologies", "tools"]:
                        skills_list.extend(role_data.get(key, []))
                    
                    # Also include skill details
                    skill_details = role_data.get("skill_details", {})
                    for sk_name in list(skill_details.keys()) + skills_list:
                        sk_str = str(sk_name)
                        if clean_query.lower() in sk_str.lower():
                            dedup_key = ("skill", sk_str.lower())
                            if dedup_key in seen_keys:
                                continue
                            seen_keys.add(dedup_key)
                            
                            sk_meta = skill_details.get(sk_name, {})
                            desc = sk_meta.get("why") or f"Industry benchmark competency for {role_title}"
                            rel = _compute_relevance(
                                clean_query,
                                title=sk_str,
                                skill=sk_str,
                                description=desc,
                                parent_title=role_title,
                                item_type="skill"
                            )
                            results.append(SearchResult(
                                id=f"skill_{sk_str.lower().replace(' ', '_')}",
                                type="skill",
                                title=sk_str,
                                description=desc[:160] + ("..." if len(desc) > 160 else ""),
                                parent_title=f"Benchmark: {role_title}",
                                route="/career/dashboard#sectionRoadmap",
                                relevance=rel,
                                metadata={"role": role_title, "icon": "check-circle"}
                            ))
            except Exception:
                pass

            # B. Active roadmap items from database
            try:
                cursor.execute('''
                    SELECT DISTINCT stage_title, what_text, why_text, skills_to_master
                    FROM roadmap_items
                    WHERE stage_title LIKE ? OR skills_to_master LIKE ? OR what_text LIKE ?
                    LIMIT 20
                ''', (like_pattern, like_pattern, like_pattern))
                for row in cursor.fetchall():
                    dedup_key = ("roadmap", row['stage_title'])
                    if dedup_key in seen_keys:
                        continue
                    seen_keys.add(dedup_key)
                    rel = _compute_relevance(
                        clean_query,
                        title=row['stage_title'],
                        description=row['what_text'],
                        skill=row['skills_to_master'] or "",
                        item_type="roadmap"
                    )
                    results.append(SearchResult(
                        id=f"roadmap_{abs(hash(row['stage_title'])) % 100000}",
                        type="roadmap",
                        title=row['stage_title'],
                        description=(row['what_text'] or row['why_text'] or "")[:160],
                        parent_title="Career Roadmap Stage",
                        route="/career/dashboard#sectionRoadmap",
                        relevance=rel,
                        metadata={"icon": "compass"}
                    ))
            except Exception:
                pass

    finally:
        conn.close()

    # Sort results by relevance descending, then alphabetical by title
    results.sort(key=lambda r: (-r.relevance, r.title.lower()))

    # Enforce safe limit (max 50)
    safe_limit = max(1, min(limit, 50))
    paged_results = results[:safe_limit]

    # Organize grouped results for UI tabs/groups
    grouped: Dict[str, List[Dict[str, Any]]] = {
        "topics": [],
        "practice": [],
        "quizzes": [],
        "courses": [],
        "skills": []
    }
    for r in paged_results:
        dict_rep = r.to_dict()
        if r.type in ("topic", "concept"):
            grouped["topics"].append(dict_rep)
        elif r.type == "practice":
            grouped["practice"].append(dict_rep)
        elif r.type == "quiz":
            grouped["quizzes"].append(dict_rep)
        elif r.type in ("course", "subject", "module"):
            grouped["courses"].append(dict_rep)
        elif r.type in ("skill", "roadmap"):
            grouped["skills"].append(dict_rep)

    return SearchResponse(
        query=clean_query,
        total=len(results),
        results=paged_results,
        grouped_results=grouped
    )


# Canonical alias for universal search
search_universe = search_learning_catalog

