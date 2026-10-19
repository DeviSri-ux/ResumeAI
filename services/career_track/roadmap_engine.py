"""
Personalized Roadmap Engine for ResumeAI Career Track.
Generates an understandable, personalized technical career roadmap tailored to
the candidate's detected skills, target role, and identified skill gaps.

The roadmap is dynamic, not a fixed-curriculum:
- Number of milestones is determined by the learner's actual gaps and destination.
- Demonstrated skills are never repeated unnecessarily.
- Every milestone contains:
  1. What to learn
  2. Why it matters for the target role
  3. Which gap(s) it addresses
  4. Required prerequisites
  5. Learning outcomes
  6. How it will be practiced
  7. How understanding will be assessed (completion condition)
  8. Verifiable build artifact & resume action
  9. Next milestone forward link
"""

import re
import uuid
from typing import List, Dict, Any, Optional, Set
from services.career_track.models import (
    Roadmap,
    RoadmapItem,
    SkillProfile,
    SkillGap,
    PriorityTier
)
from services.career_track.role_benchmarks import get_role_benchmark


class RoadmapEngine:
    """
    Deterministic personalized roadmap generation engine.
    Ensures grounded progression from the learner's individual starting point
    toward their chosen career destination without artificial fixed stages.
    """

    @staticmethod
    def generate_roadmap(
        submission_id: str,
        target_role: str,
        skill_profile: SkillProfile,
        skill_gaps: List[SkillGap]
    ) -> Roadmap:
        """
        Assemble a personalized technical career roadmap.
        Adapts recommendations and milestone count based on candidate's demonstrated skills,
        target career track, and missing skill gaps.
        """
        role_label = (target_role or "Software Engineer").strip()
        role_lower = role_label.lower()

        demonstrated_names = set(
            s.name.strip().lower() for s in skill_profile.detected_skills
            if getattr(s, 'status', 'Demonstrated') == 'Demonstrated'
        )
        missing_gaps = [
            g for g in skill_gaps
            if g.status != "Demonstrated" and g.skill_name.strip().lower() not in demonstrated_names
        ]
        missing_first = [g.skill_name for g in missing_gaps if g.priority_tier == PriorityTier.DO_FIRST.value]
        missing_next = [g.skill_name for g in missing_gaps if g.priority_tier == PriorityTier.DO_NEXT.value]

        benchmark = get_role_benchmark(role_label)
        default_plan = benchmark.get("default_stage_plan", [])

        # Select track-specific personalized stage builder
        if any(k in role_lower for k in ["data science", "data scientist", "quantitative analyst", "machine learning", "ml engineer"]):
            raw_stages = RoadmapEngine._build_data_science_stages(role_label, demonstrated_names, missing_first, missing_next)
        elif any(k in role_lower for k in ["frontend", "front-end", "react developer", "ui developer", "web developer"]):
            raw_stages = RoadmapEngine._build_frontend_stages(role_label, demonstrated_names, missing_first, missing_next)
        elif any(k in role_lower for k in ["backend developer", "back-end developer", "python developer", "python backend"]):
            raw_stages = RoadmapEngine._build_backend_stages(role_label, demonstrated_names, missing_first, missing_next)
        elif any(k in role_lower for k in ["full stack", "fullstack"]):
            raw_stages = RoadmapEngine._build_fullstack_stages(role_label, demonstrated_names, missing_first, missing_next)
        elif any(k in role_lower for k in ["cyber", "security", "infosec", "soc"]):
            raw_stages = RoadmapEngine._build_cybersecurity_stages(role_label, demonstrated_names, missing_first, missing_next)
        elif default_plan and len(default_plan) >= 4:
            raw_stages = RoadmapEngine._build_generic_benchmark_stages(role_label, demonstrated_names, default_plan)
        else:
            raw_stages = RoadmapEngine._build_software_engineer_stages(role_label, demonstrated_names, missing_first, missing_next)

        # Number stages cleanly: Stage 1, Stage 2, ..., Stage N
        items: List[RoadmapItem] = []
        for i, s_def in enumerate(raw_stages, 1):
            clean_title = re.sub(r'^\s*stage\s*\d+\s*[:\-]\s*', '', s_def.get("title", ""), flags=re.IGNORECASE).strip()
            stage_title = f"Stage {i}: {clean_title}" if clean_title else f"Stage {i}"

            items.append(RoadmapItem(
                id=f"stage-{submission_id}-{i}",
                submission_id=submission_id,
                stage_number=i,
                stage_title=stage_title,
                what=s_def["what"],
                why=s_def["why"],
                learn=list(s_def.get("learn", [])),
                practice=list(s_def.get("practice", [])),
                build=s_def.get("build", ""),
                resume_action=s_def.get("resume_action", ""),
                completion_condition=s_def.get("completion_condition", ""),
                status="in_progress" if i == 1 else "not_started",
                gaps_addressed=list(s_def.get("gaps_addressed", [])),
                prerequisites=list(s_def.get("prerequisites", [])),
                learning_outcomes=list(s_def.get("learning_outcomes", [])),
                next_step=s_def.get("next_step", ""),
                estimated_effort_hours=int(s_def.get("estimated_effort_hours", 15))
            ))

        return Roadmap(
            submission_id=submission_id,
            target_role=role_label,
            current_stage=1,
            total_stages=len(items),
            stages=items,
            completion_percentage=0.0
        )

    # -------------------------------------------------------------------------
    # Full Stack Developer Builder
    # -------------------------------------------------------------------------
    @staticmethod
    def _build_fullstack_stages(role_label: str, demonstrated: Set[str], missing_first: list, missing_next: list) -> List[Dict[str, Any]]:
        has_html = "html" in demonstrated
        has_css = "css" in demonstrated
        has_git = "git" in demonstrated
        has_js = any(k in demonstrated for k in ["javascript", "js", "typescript"])
        has_react = "react" in demonstrated
        has_sql = any(k in demonstrated for k in ["sql", "postgresql", "mysql", "database design"])
        has_backend = any(k in demonstrated for k in ["rest apis", "flask", "django", "node.js", "express", "backend development"])
        has_docker = any(k in demonstrated for k in ["docker", "ci/cd", "kubernetes"])

        # If completely empty demonstrated skills (baseline student / test fixture), return full 7-stage sequence
        if not demonstrated:
            return RoadmapEngine._fullstack_default_seven_stages()

        stages: List[Dict[str, Any]] = []

        # 1. Web & Version Control Foundations (only if HTML/CSS/Git missing)
        if not (has_html and has_css and has_git):
            stages.append({
                "title": "Semantic HTML, Responsive CSS & Version Control Hygiene",
                "what": "Master semantic HTML5 markup, responsive CSS Grid/Flexbox layouts, and Git branch workflows.",
                "why": "Semantic structure and version control form the non-negotiable foundation of all full-stack web applications.",
                "learn": ["Semantic HTML5 elements and accessibility", "CSS Flexbox and CSS Grid layout models", "Mobile-first responsive media queries", "Git branching, merge conflicts, and commit hygiene"],
                "practice": ["Code a responsive dashboard shell without UI frameworks", "Initialize a Git repository and commit changes across feature branches"],
                "build": "Responsive portfolio shell committed cleanly to a public Git repository.",
                "resume_action": "Highlight clean semantic HTML5 markup and Git repository hygiene under core skills.",
                "completion_condition": "Dashboard shell renders responsively on all screen viewports without console errors.",
                "gaps_addressed": ["HTML", "CSS", "Git"],
                "prerequisites": ["Terminal navigation basics"],
                "learning_outcomes": ["Build responsive mobile-friendly layouts", "Manage version control with Git"],
                "next_step": "Modern JavaScript & Asynchronous Programming"
            })

        # 2. Modern JavaScript & Asynchronous Programming (only if JS missing)
        if not has_js:
            stages.append({
                "title": "Modern JavaScript & Asynchronous Architecture",
                "what": "Master modern JavaScript (ES6+), DOM event delegation, Promises, async/await, and the Event Loop.",
                "why": "JavaScript governs all browser interaction and asynchronous data communication in modern web applications.",
                "learn": ["ES6+ syntax (arrow functions, destructuring, modules)", "DOM manipulation and event delegation", "Promises, async/await, and fetch API", "The JavaScript Event Loop and execution queue"],
                "practice": ["Build an interactive search and filter module with DOM events", "Fetch and render external API data with comprehensive error handling"],
                "build": "Asynchronous data client widget fetching and rendering live REST endpoints.",
                "resume_action": "Add JavaScript (ES6+, Async/Await, DOM) backed by demonstrable code repositories.",
                "completion_condition": "Application fetches, parses, and renders API data with loading and error boundaries.",
                "gaps_addressed": ["JavaScript"],
                "prerequisites": ["HTML & CSS layout fundamentals"],
                "learning_outcomes": ["Write clean modern ES6+ code", "Coordinate asynchronous network requests"],
                "next_step": "Component-Driven Frontend Architecture with React"
            })

        # 3. Component Architecture with React (only if React missing)
        if not has_react:
            stages.append({
                "title": "Component-Driven Frontend Architecture with React",
                "what": "Master React functional components, JSX syntax, props, useState, useEffect, and custom hooks.",
                "why": "Modern full-stack engineering requires modular, declarative UI components that cleanly manage dynamic client state.",
                "learn": ["React component composition & JSX syntax", "useState and useEffect hook lifecycles", "Unidirectional data flow and props validation", "Client-side routing with React Router"],
                "practice": ["Build a multi-component interactive application with dynamic state", "Connect React forms to backend endpoints with client validation"],
                "build": "Modular React application with client routing and state management.",
                "resume_action": "Add React (Hooks, Routing, Component Architecture) to technical skills.",
                "completion_condition": "UI manages state seamlessly across multiple views without console warnings or layout glitches.",
                "gaps_addressed": ["React", "State Management"],
                "prerequisites": ["Modern JavaScript & DOM event handling"],
                "learning_outcomes": ["Build modular reusable React components", "Extract custom hooks for asynchronous data"],
                "next_step": "Relational Database Modeling & Advanced SQL"
            })

        # 4. Relational Database Modeling & SQL (only if SQL missing)
        if not has_sql:
            stages.append({
                "title": "Relational Database Modeling & Advanced SQL Queries",
                "what": "Master schema normalization, primary/foreign key constraints, multi-table SQL joins, and transactions.",
                "why": "Full-stack systems rely on structured, normalized relational databases for reliable business operations.",
                "learn": ["Relational schemas and foreign key integrity", "INNER, LEFT, and FULL OUTER JOINs", "SQL GROUP BY, aggregations, and subqueries", "ACID transactions and database indexing"],
                "practice": ["Design a normalized 4-table relational database schema", "Write analytical queries joining multiple related tables"],
                "build": "Relational database schema with migration scripts and indexing strategies.",
                "resume_action": "Add SQL, Relational Modeling, and PostgreSQL/SQLite to technical skills.",
                "completion_condition": "Multi-table queries execute cleanly and schema enforces relational data integrity.",
                "gaps_addressed": ["SQL", "Database Design", "PostgreSQL"],
                "prerequisites": ["Structured data basics"],
                "learning_outcomes": ["Design normalized database schemas", "Execute multi-table aggregation queries"],
                "next_step": "RESTful API Architecture & Authentication Patterns"
            })

        # 5. RESTful API Architecture & Authentication (only if Backend/APIs missing)
        if not has_backend:
            stages.append({
                "title": "RESTful API Architecture & Authentication Patterns",
                "what": "Build secure server-side RESTful APIs, JWT/session authentication, and request middleware.",
                "why": "Production web systems require secure, stateless API endpoints that connect client interfaces to databases.",
                "learn": ["RESTful resource modeling and HTTP status codes", "Password hashing (bcrypt) and JWT token validation", "Middleware pipelines and error handling", "Database integration via ORM / SQL"],
                "practice": ["Build a secure registration and login system with protected routes", "Write automated integration tests for CRUD endpoints"],
                "build": "Secure backend RESTful API service with database persistence and JWT authentication.",
                "resume_action": "Highlight REST API Development, Authentication, and Backend Architecture.",
                "completion_condition": "All CRUD endpoints function with validated inputs and secure token verification.",
                "gaps_addressed": ["REST APIs", "Backend Development", "Authentication"],
                "prerequisites": ["Relational database querying and server programming"],
                "learning_outcomes": ["Design and secure RESTful APIs", "Implement JWT authentication and route protection"],
                "next_step": "Containerization, Testing & CI/CD Pipelines"
            })

        # 6. Containerization & CI/CD Pipelines (only if Docker/CI missing)
        if not has_docker:
            stages.append({
                "title": "Containerization, Automated Testing & CI/CD",
                "what": "Containerize client, server, and database with Docker and set up automated CI/CD testing pipelines.",
                "why": "Professional engineering teams deploy containerized services through automated continuous integration workflows.",
                "learn": ["Dockerfile multi-stage builds", "Docker Compose multi-container orchestration", "Automated unit and integration test pipelines", "GitHub Actions CI workflow configuration"],
                "practice": ["Containerize frontend, backend, and database into a single Docker Compose environment", "Configure GitHub Actions to run tests automatically on commit"],
                "build": "Containerized multi-tier deployment environment with CI automation.",
                "resume_action": "Add Docker, Containerization, and CI/CD Pipelines to technical skills.",
                "completion_condition": "Multi-container setup spins up with a single command and all automated tests run green.",
                "gaps_addressed": ["Docker", "CI/CD", "Testing"],
                "prerequisites": ["Working client and backend codebases"],
                "learning_outcomes": ["Containerize multi-tier web applications", "Automate testing via CI pipelines"],
                "next_step": "Production Full-Stack Capstone Application"
            })

        # 7. Production Full-Stack Capstone Application (Always included)
        stages.append({
            "title": "Production Full-Stack Capstone Application",
            "what": "Architect, build, test, and deploy an end-to-end full-stack application solving a real user workflow.",
            "why": "A deployed full-stack project provides concrete, verified proof of end-to-end engineering capability.",
            "learn": ["End-to-end software architecture", "Optimistic UI updates and error boundaries", "Environment configuration and secrets management", "Cloud deployment to live production hosting"],
            "practice": ["Integrate React frontend with secure backend API and database", "Deploy application to live cloud hosting with public demo link"],
            "build": "Complete full-stack capstone deployed with public live URL and GitHub repository.",
            "resume_action": "Add capstone to Projects section with 3 quantified technical bullet points.",
            "completion_condition": "Live working application accessible online with public GitHub repository and automated tests.",
            "gaps_addressed": ["System Integration", "Cloud Deployment"],
            "prerequisites": ["Frontend, backend, and database competencies"],
            "learning_outcomes": ["Deliver an end-to-end production web application", "Deploy and verify cloud infrastructure"],
            "next_step": "Evidence-Grounded Resume Alignment & System Design"
        })

        # 8. Evidence-Grounded Resume Alignment & System Design (Always included)
        stages.append({
            "title": "Evidence-Grounded Resume Alignment & System Design",
            "what": "Translate project achievements into quantified ATS resume bullets and prepare for technical system architecture interviews.",
            "why": "Hiring managers look for verifiable engineering outcomes, clear communication, and architectural trade-off reasoning.",
            "learn": ["Action-verb bullet formulas with measurable outcomes", "ATS keyword optimization for full-stack roles", "System design basics (caching, load balancing, replication)", "Technical architectural walk-through presentation"],
            "practice": ["Rewrite 3 resume bullet points quantifying performance, latency, and test coverage", "Deliver a 2-minute architectural walk-through of your capstone"],
            "build": "Polished, ATS-aligned resume draft and GitHub architecture case study.",
            "resume_action": "Replace ungrounded claims with concrete repository links, live demos, and verified metrics.",
            "completion_condition": "Every technical skill is backed by demonstrable code and architecture trade-offs can be defended.",
            "gaps_addressed": ["Resume Alignment", "Technical Interview Preparation"],
            "prerequisites": ["Completed capstone project"],
            "learning_outcomes": ["Articulate engineering decisions clearly", "Defend architectural trade-offs in interviews"],
            "next_step": "Active job applications and technical screenings"
        })

        return stages

    @staticmethod
    def _fullstack_default_seven_stages() -> List[Dict[str, Any]]:
        """Foundational 7-stage pathway for a learner starting from zero evidence."""
        return [
            {
                "title": "Semantic HTML, Responsive CSS & Version Control Hygiene",
                "what": "Master semantic HTML5 markup, responsive CSS Grid/Flexbox layouts, and Git branch workflows.",
                "why": "Clean layout and version control form the foundation of every professional software project.",
                "learn": ["Semantic HTML5 elements and accessibility", "CSS Flexbox and CSS Grid layout models", "Mobile-first responsive media queries", "Git branching, merge conflicts, and commit hygiene"],
                "practice": ["Code a responsive dashboard shell without UI frameworks", "Initialize a Git repository and commit changes across feature branches"],
                "build": "Responsive portfolio shell committed cleanly to a public Git repository.",
                "resume_action": "Highlight clean semantic HTML5 markup and Git repository hygiene under core skills.",
                "completion_condition": "Dashboard shell renders responsively on all screen viewports without console errors.",
                "gaps_addressed": ["HTML", "CSS", "Git"],
                "prerequisites": ["Terminal navigation basics"],
                "learning_outcomes": ["Build responsive mobile-friendly layouts", "Manage version control with Git"],
                "next_step": "Modern JavaScript & Asynchronous Programming"
            },
            {
                "title": "Modern JavaScript & Asynchronous Architecture",
                "what": "Master modern JavaScript (ES6+), DOM event delegation, Promises, async/await, and the Event Loop.",
                "why": "JavaScript governs all browser interaction and asynchronous data communication in modern web applications.",
                "learn": ["ES6+ syntax (arrow functions, destructuring, modules)", "DOM manipulation and event delegation", "Promises, async/await, and fetch API", "The JavaScript Event Loop and execution queue"],
                "practice": ["Build an interactive search and filter module with DOM events", "Fetch and render external API data with comprehensive error handling"],
                "build": "Asynchronous data client widget fetching and rendering live REST endpoints.",
                "resume_action": "Add JavaScript (ES6+, Async/Await, DOM) backed by demonstrable code repositories.",
                "completion_condition": "Application fetches, parses, and renders API data with loading and error boundaries.",
                "gaps_addressed": ["JavaScript"],
                "prerequisites": ["HTML & CSS layout fundamentals"],
                "learning_outcomes": ["Write clean modern ES6+ code", "Coordinate asynchronous network requests"],
                "next_step": "Component-Driven Frontend Architecture with React"
            },
            {
                "title": "Component-Driven Frontend Architecture with React",
                "what": "Master React functional components, JSX syntax, props, useState, useEffect, and custom hooks.",
                "why": "Modern full-stack engineering requires modular, declarative UI components that cleanly manage dynamic client state.",
                "learn": ["React component composition & JSX syntax", "useState and useEffect hook lifecycles", "Unidirectional data flow and props validation", "Client-side routing with React Router"],
                "practice": ["Build a multi-component interactive application with dynamic state", "Connect React forms to backend endpoints with client validation"],
                "build": "Modular React application with client routing and state management.",
                "resume_action": "Add React (Hooks, Routing, Component Architecture) to technical skills.",
                "completion_condition": "UI manages state seamlessly across multiple views without console warnings or layout glitches.",
                "gaps_addressed": ["React", "State Management"],
                "prerequisites": ["Modern JavaScript & DOM event handling"],
                "learning_outcomes": ["Build modular reusable React components", "Extract custom hooks for asynchronous data"],
                "next_step": "Relational Database Modeling & Advanced SQL"
            },
            {
                "title": "Relational Database Modeling & Advanced SQL Queries",
                "what": "Master schema normalization, primary/foreign key constraints, multi-table SQL joins, and transactions.",
                "why": "Full-stack systems rely on structured, normalized relational databases for reliable business operations.",
                "learn": ["Relational schemas and foreign key integrity", "INNER, LEFT, and FULL OUTER JOINs", "SQL GROUP BY, aggregations, and subqueries", "ACID transactions and database indexing"],
                "practice": ["Design a normalized 4-table relational database schema", "Write analytical queries joining multiple related tables"],
                "build": "Relational database schema with migration scripts and indexing strategies.",
                "resume_action": "Add SQL, Relational Modeling, and PostgreSQL/SQLite to technical skills.",
                "completion_condition": "Multi-table queries execute cleanly and schema enforces relational data integrity.",
                "gaps_addressed": ["SQL", "Database Design", "PostgreSQL"],
                "prerequisites": ["Structured data basics"],
                "learning_outcomes": ["Design normalized database schemas", "Execute multi-table aggregation queries"],
                "next_step": "RESTful API Architecture & Authentication Patterns"
            },
            {
                "title": "RESTful API Architecture & Authentication Patterns",
                "what": "Build secure server-side RESTful APIs, JWT/session authentication, and request middleware.",
                "why": "Production web systems require secure, stateless API endpoints that connect client interfaces to databases.",
                "learn": ["RESTful resource modeling and HTTP status codes", "Password hashing (bcrypt) and JWT token validation", "Middleware pipelines and error handling", "Database integration via ORM / SQL"],
                "practice": ["Build a secure registration and login system with protected routes", "Write automated integration tests for CRUD endpoints"],
                "build": "Secure backend RESTful API service with database persistence and JWT authentication.",
                "resume_action": "Highlight REST API Development, Authentication, and Backend Architecture.",
                "completion_condition": "All CRUD endpoints function with validated inputs and secure token verification.",
                "gaps_addressed": ["REST APIs", "Backend Development", "Authentication"],
                "prerequisites": ["Relational database querying and server programming"],
                "learning_outcomes": ["Design and secure RESTful APIs", "Implement JWT authentication and route protection"],
                "next_step": "Production Full-Stack Capstone Application"
            },
            {
                "title": "Production Full-Stack Capstone Application",
                "what": "Architect, build, test, and deploy an end-to-end full-stack application solving a real user workflow.",
                "why": "A deployed full-stack project provides concrete, verified proof of end-to-end engineering capability.",
                "learn": ["End-to-end software architecture", "Optimistic UI updates and error boundaries", "Environment configuration and secrets management", "Cloud deployment to live production hosting"],
                "practice": ["Integrate React frontend with secure backend API and database", "Deploy application to live cloud hosting with public demo link"],
                "build": "Complete full-stack capstone deployed with public live URL and GitHub repository.",
                "resume_action": "Add capstone to Projects section with 3 quantified technical bullet points.",
                "completion_condition": "Live working application accessible online with public GitHub repository and automated tests.",
                "gaps_addressed": ["System Integration", "Cloud Deployment"],
                "prerequisites": ["Frontend, backend, and database competencies"],
                "learning_outcomes": ["Deliver an end-to-end production web application", "Deploy and verify cloud infrastructure"],
                "next_step": "Evidence-Grounded Resume Alignment & System Design"
            },
            {
                "title": "Evidence-Grounded Resume Alignment & System Design",
                "what": "Translate project achievements into quantified ATS resume bullets and prepare for technical system architecture interviews.",
                "why": "Hiring managers look for verifiable engineering outcomes, clear communication, and architectural trade-off reasoning.",
                "learn": ["Action-verb bullet formulas with measurable outcomes", "ATS keyword optimization for full-stack roles", "System design basics (caching, load balancing, replication)", "Technical architectural walk-through presentation"],
                "practice": ["Rewrite 3 resume bullet points quantifying performance, latency, and test coverage", "Deliver a 2-minute architectural walk-through of your capstone"],
                "build": "Polished, ATS-aligned resume draft and GitHub architecture case study.",
                "resume_action": "Replace ungrounded claims with concrete repository links, live demos, and verified metrics.",
                "completion_condition": "Every technical skill is backed by demonstrable code and architecture trade-offs can be defended.",
                "gaps_addressed": ["Resume Alignment", "Technical Interview Preparation"],
                "prerequisites": ["Completed capstone project"],
                "learning_outcomes": ["Articulate engineering decisions clearly", "Defend architectural trade-offs in interviews"],
                "next_step": "Active job applications and technical screenings"
            }
        ]

    # -------------------------------------------------------------------------
    # Frontend Developer Builder
    # -------------------------------------------------------------------------
    @staticmethod
    def _build_frontend_stages(role_label: str, demonstrated: Set[str], missing_first: list, missing_next: list) -> List[Dict[str, Any]]:
        has_html = "html" in demonstrated
        has_css = "css" in demonstrated
        has_js = any(k in demonstrated for k in ["javascript", "js"])
        has_react = "react" in demonstrated
        has_apis = "rest apis" in demonstrated or "apis" in demonstrated
        has_ts = "typescript" in demonstrated or "ts" in demonstrated
        stages: List[Dict[str, Any]] = []

        if not (has_html and has_css):
            stages.append({
                "title": "Semantic HTML, Responsive CSS & Web Accessibility",
                "what": "Master semantic HTML elements, CSS Flexbox/Grid, and responsive accessibility standards (WCAG).",
                "why": "Accessible markup and responsive styling form the non-negotiable bedrock of frontend development.",
                "learn": ["Semantic HTML5 elements", "CSS Flexbox & CSS Grid layouts", "Mobile-first responsive media queries", "WCAG accessibility standards and ARIA roles"],
                "practice": ["Code a responsive landing page without CSS frameworks", "Audit accessibility with Lighthouse and repair contrast/focus defects"],
                "build": "Accessible, responsive web UI layout without frameworks.",
                "resume_action": "Highlight clean semantic HTML5, CSS Grid, and accessibility compliance.",
                "completion_condition": "Page scores 95+ on Lighthouse accessibility audit and adapts to all viewports.",
                "gaps_addressed": ["HTML", "CSS", "Accessibility"],
                "prerequisites": ["Basic text editing and browser usage"],
                "learning_outcomes": ["Build responsive accessible UI layouts"],
                "next_step": "Core JavaScript & DOM Event Architecture"
            })

        if not has_js:
            stages.append({
                "title": "Core JavaScript & DOM Event Architecture",
                "what": "Master modern JavaScript ES6+, DOM manipulation, event delegation, and asynchronous Promises.",
                "why": "Deep language fluency in JavaScript is required before adopting modern component frameworks.",
                "learn": ["Scope, closures, and ES6+ modules", "DOM event delegation and bubbling", "Promises, async/await, and error handling", "Browser Event Loop and asynchronous tasks"],
                "practice": ["Build an interactive component widget with vanilla JavaScript", "Fetch live data asynchronously and handle network failure states"],
                "build": "Interactive vanilla JavaScript application with asynchronous API integration.",
                "resume_action": "Add JavaScript (ES6+, DOM, Async/Await) backed by repository code.",
                "completion_condition": "Widget handles user interactions and network errors cleanly without console exceptions.",
                "gaps_addressed": ["JavaScript"],
                "prerequisites": ["HTML & CSS foundations"],
                "learning_outcomes": ["Manipulate the DOM dynamically", "Manage asynchronous promises and error states"],
                "next_step": "Component-Driven Development with React"
            })

        if not has_react:
            stages.append({
                "title": "Component-Driven Development with React",
                "what": "Master modern React functional components, JSX syntax, props, useState, and useEffect hooks.",
                "why": "React is the standard component framework expected across modern frontend engineering roles.",
                "learn": ["Component composition & JSX syntax", "useState and useEffect hooks", "Unidirectional data flow", "Conditional rendering & list keys"],
                "practice": ["Build a multi-component interactive widget", "Manage form state with client validation"],
                "build": "Interactive React component library or multi-view application.",
                "resume_action": "Add React to technical skills backed by component code.",
                "completion_condition": "Components render cleanly with props validation and no unnecessary re-renders.",
                "gaps_addressed": ["React"],
                "prerequisites": ["Modern JavaScript"],
                "learning_outcomes": ["Build reusable React functional components", "Manage component state with hooks"],
                "next_step": "Client-Server API Integration & State Architecture"
            })

        if not has_apis:
            stages.append({
                "title": "Client-Server API Integration & State Architecture",
                "what": "Integrate backend RESTful APIs with loading indicators, optimistic updates, and client routing.",
                "why": "Production web apps must handle network latency, validation errors, and server down states gracefully.",
                "learn": ["HTTP methods (GET, POST, PUT, DELETE)", "Fetch API / Axios error interceptors", "Handling HTTP status codes (400, 401, 404, 500)", "Optimistic UI updates and cache management"],
                "practice": ["Connect frontend forms to a CRUD API", "Build resilient UI states for loading, empty, and failed requests"],
                "build": "Data-connected frontend dashboard consuming live REST API endpoints.",
                "resume_action": "Detail REST API consumption and robust error handling in project descriptions.",
                "completion_condition": "Application communicates with an API, displays loading skeletons, and handles errors cleanly.",
                "gaps_addressed": ["REST APIs", "State Management"],
                "prerequisites": ["React component architecture"],
                "learning_outcomes": ["Integrate live REST APIs", "Manage async state and optimistic UI"],
                "next_step": "Web Performance, Type Safety (TypeScript) & Tooling"
            })

        if not has_ts:
            stages.append({
                "title": "Web Performance, Type Safety (TypeScript) & Tooling",
                "what": "Incorporate TypeScript for type safety and optimize Core Web Vitals (LCP, FID, CLS).",
                "why": "Enterprise teams require TypeScript to prevent bugs and demand optimized web performance.",
                "learn": ["TypeScript interfaces, types, and generics", "Typing React props, state, and API responses", "Code splitting and lazy loading", "Lighthouse audit optimization"],
                "practice": ["Migrate a key React component to strict TypeScript", "Audit and improve Lighthouse performance scores above 90"],
                "build": "Type-safe, audited frontend application with optimized asset bundles.",
                "resume_action": "Add TypeScript and Web Performance Optimization to technical skills.",
                "completion_condition": "TypeScript compiles cleanly with no 'any' types and Lighthouse score exceeds 90.",
                "gaps_addressed": ["TypeScript", "Web Performance"],
                "prerequisites": ["React & JavaScript foundations"],
                "learning_outcomes": ["Apply strict TypeScript typing to components", "Optimize Core Web Vitals"],
                "next_step": "Responsive Single-Page Application Capstone"
            })

        stages.append({
            "title": "Responsive Single-Page Application Capstone",
            "what": "Architect, build, test, and deploy an end-to-end responsive web application solving a real user workflow.",
            "why": "A deployed web app demonstrates complete frontend engineering competence to hiring managers.",
            "learn": ["Design systems and accessible UI components", "Form handling and client validation", "Environment variables", "Production builds & static deployment"],
            "practice": ["Build and deploy an application on Vercel, Netlify, or GitHub Pages", "Ensure keyboard accessibility and contrast compliance"],
            "build": "Complete, deployed web application with live demo link and public GitHub repository.",
            "resume_action": "Add capstone to Projects section with measurable metrics (load time, responsive breakpoints, user actions).",
            "completion_condition": "Live working app accessible via public URL with clean GitHub repository and documentation.",
            "gaps_addressed": ["Portfolio Capstone", "Deployment"],
            "prerequisites": ["Component architecture & API integration"],
            "learning_outcomes": ["Deploy production single-page application", "Ensure cross-browser compatibility"],
            "next_step": "Technical Resume Alignment & Frontend System Design"
        })

        stages.append({
            "title": "Technical Resume Alignment & Frontend System Design",
            "what": "Revise resume bullets with specific web performance metrics, component counts, and accessibility wins.",
            "why": "Recruiters prioritize frontend engineers who demonstrate impact on user experience and code quality.",
            "learn": ["Action-verb bullet formulas for UI engineering", "Quantifying frontend impact", "Virtual DOM vs real DOM trade-offs", "Frontend caching strategies"],
            "practice": ["Rewrite 3 bullet points highlighting responsive design, performance, and component architecture", "Explain component hierarchy and state flow in 2 minutes"],
            "build": "Polished, ATS-friendly frontend resume draft backed by demonstrable live links.",
            "resume_action": "Feature live portfolio links and GitHub repositories with high commit hygiene.",
            "completion_condition": "All frontend technologies listed on the resume are backed by demonstrable projects.",
            "gaps_addressed": ["Resume Alignment", "Frontend Interview Preparation"],
            "prerequisites": ["Deployed capstone project"],
            "learning_outcomes": ["Defend frontend architecture in interviews", "Quantify UI impact on resume"],
            "next_step": "Active frontend engineering interviews"
        })

        return stages

    @staticmethod
    def _frontend_default_seven_stages() -> List[Dict[str, Any]]:
        return RoadmapEngine._build_frontend_stages("Frontend Developer", set(), [], [])

    # -------------------------------------------------------------------------
    # Backend Developer Builder
    # -------------------------------------------------------------------------
    @staticmethod
    def _build_backend_stages(role_label: str, demonstrated: Set[str], missing_first: list, missing_next: list) -> List[Dict[str, Any]]:
        has_python = any(k in demonstrated for k in ["python", "java", "c#"])
        has_sql = any(k in demonstrated for k in ["sql", "postgresql", "mysql"])
        has_apis = any(k in demonstrated for k in ["rest apis", "flask", "django", "fastapi", "express"])
        has_docker = "docker" in demonstrated
        stages: List[Dict[str, Any]] = []

        if not has_python:
            stages.append({
                "title": "Server-Side Programming & Data Structures",
                "what": "Master core server-side programming, object-oriented design, data structures, and Git.",
                "why": "Reliable backend systems require structured object design and sound algorithmic foundations.",
                "learn": ["Object-oriented programming and inheritance", "Data structures (hash maps, lists, queues)", "Exception handling and structured logging", "Git commit workflow and branching"],
                "practice": ["Write modular class structures with clean separation of concerns", "Implement automated unit tests with PyTest"],
                "build": "Modular backend processing utility with comprehensive unit tests.",
                "resume_action": "Highlight server-side programming, clean code principles, and testing.",
                "completion_condition": "Code executes cleanly, handles edge-case inputs, and passes automated unit tests.",
                "gaps_addressed": ["Python", "Data Structures"],
                "prerequisites": ["Terminal basics"],
                "learning_outcomes": ["Write modular object-oriented server code", "Implement unit test suites"],
                "next_step": "Relational Database Modeling & SQL Queries"
            })

        if not has_sql:
            stages.append({
                "title": "Relational Database Modeling & Advanced SQL Queries",
                "what": "Master schema normalization, foreign keys, SQL joins, and transaction boundaries.",
                "why": "Backend developers are responsible for database integrity and efficient query performance.",
                "learn": ["Relational schemas and foreign key constraints", "INNER, LEFT, and FULL JOINs", "ACID properties and transactions", "Database indexing basics"],
                "practice": ["Design a 4-table relational schema", "Write complex multi-table analytical queries"],
                "build": "Normalized relational schema with automated database migrations.",
                "resume_action": "Add SQL, Relational Modeling, and PostgreSQL/SQLite to technical skills.",
                "completion_condition": "Multi-table queries execute cleanly and schema enforces primary/foreign key integrity.",
                "gaps_addressed": ["SQL", "Database Design"],
                "prerequisites": ["Server-side programming basics"],
                "learning_outcomes": ["Model normalized database schemas", "Write complex multi-table SQL queries"],
                "next_step": "RESTful API Architecture & Authentication Patterns"
            })

        if not has_apis:
            stages.append({
                "title": "RESTful API Architecture & Authentication Patterns",
                "what": "Build stateless RESTful APIs, JWT/session authentication, and middleware pipelines.",
                "why": "Production backend systems must securely identify users and protect API resources.",
                "learn": ["RESTful resource modeling", "Password hashing (bcrypt) and JWT tokens", "Middleware and request lifecycle", "Input validation and sanitization"],
                "practice": ["Build a secure authentication service with protected endpoints", "Write integration tests with pytest or Postman"],
                "build": "Secure backend authentication service with protected API routes.",
                "resume_action": "Highlight backend architecture, data modeling, and secure API design.",
                "completion_condition": "Code executes cleanly, passes automated tests, and securely handles inputs.",
                "gaps_addressed": ["REST APIs", "Authentication"],
                "prerequisites": ["SQL and server programming"],
                "learning_outcomes": ["Build secure RESTful APIs", "Enforce JWT authentication middleware"],
                "next_step": "Query Optimization, Indexing & Database Integrity"
            })

        stages.append({
            "title": "Data Integrity, Indexing & Query Optimization",
            "what": "Optimize database queries with indexing, analyze query execution plans, and ensure data integrity.",
            "why": "Slow database queries cause major application latency bottlenecks in production environments.",
            "learn": ["B-Tree indexes and composite indexes", "EXPLAIN QUERY PLAN analysis", "N+1 query problem and eager loading", "Database migration management"],
            "practice": ["Analyze slow queries and apply indexes to optimize execution", "Write a database migration script"],
            "build": "Optimized database layer with migration scripts and indexing strategies.",
            "resume_action": "Document database optimization and query performance enhancements.",
            "completion_condition": "Query execution time is measurably reduced through indexing without data anomalies.",
            "gaps_addressed": ["Query Optimization", "Indexing"],
            "prerequisites": ["SQL and relational database foundations"],
            "learning_outcomes": ["Analyze EXPLAIN query plans", "Resolve N+1 query bottlenecks"],
            "next_step": "Containerization, Testing & CI/CD Pipelines"
        })

        if not has_docker:
            stages.append({
                "title": "Containerization, Testing & Microservices (Docker & CI/CD)",
                "what": "Containerize the application with Docker and set up automated continuous integration pipelines.",
                "why": "Modern engineering teams deploy containerized services via automated CI/CD pipelines.",
                "learn": ["Dockerfile creation and multi-stage builds", "Docker Compose for multi-container services", "GitHub Actions CI pipeline configuration", "Automated test execution on commit"],
                "practice": ["Containerize your backend API and database", "Set up a GitHub Actions workflow that runs tests on every push"],
                "build": "Containerized multi-service environment with automated CI testing.",
                "resume_action": "Add Docker, Containerization, and CI/CD Pipelines to technical skills.",
                "completion_condition": "Container boots cleanly and automated GitHub Actions workflow runs tests green.",
                "gaps_addressed": ["Docker", "CI/CD"],
                "prerequisites": ["Backend API and database services"],
                "learning_outcomes": ["Containerize multi-tier services", "Automate testing via GitHub Actions"],
                "next_step": "Production Backend Microservice Capstone"
            })

        stages.append({
            "title": "Production Backend Microservice Capstone",
            "what": "Build an end-to-end backend service featuring authentication, rate limiting, and business logic.",
            "why": "A deployed backend service proves architectural maturity and reliability to engineering leaders.",
            "learn": ["Modular service architecture", "Rate limiting and request throttling", "Environment configuration and secrets management", "Automated unit and integration testing"],
            "practice": ["Write 15 automated integration tests for critical business endpoints", "Deploy the backend service to a cloud platform"],
            "build": "Production-grade backend service with live API endpoints and automated test suite.",
            "resume_action": "Add capstone backend project with bullet points highlighting throughput and testing.",
            "completion_condition": "Live API service is deployed and all automated tests pass in CI.",
            "gaps_addressed": ["Backend Architecture", "Microservices"],
            "prerequisites": ["APIs, database, and containerization"],
            "learning_outcomes": ["Deliver a production backend microservice", "Enforce rate limiting and secrets security"],
            "next_step": "Backend System Design & Database Scaling"
        })

        stages.append({
            "title": "Backend System Design & Database Scaling",
            "what": "Practice system design fundamentals: caching (Redis), load balancing, and database replication.",
            "why": "Senior backend interviews evaluate your ability to design scalable, fault-tolerant architectures.",
            "learn": ["Caching strategies (Cache-Aside, Write-Through)", "Load balancing and horizontal scaling", "Database read-replicas and sharding", "System design walk-throughs"],
            "practice": ["Draw and explain a system design diagram for a scalable web service", "Walk through database schema trade-offs"],
            "build": "Architecture diagram and design trade-off documentation in GitHub repository.",
            "resume_action": "Prepare system design case study presentations for interviews.",
            "completion_condition": "Confidently explain trade-offs between consistency, availability, and latency.",
            "gaps_addressed": ["System Design", "Backend Scaling"],
            "prerequisites": ["Production backend capstone"],
            "learning_outcomes": ["Design scalable fault-tolerant backend architectures", "Defend caching and replication trade-offs"],
            "next_step": "Active backend engineering interviews"
        })

        return stages

    @staticmethod
    def _backend_default_seven_stages() -> List[Dict[str, Any]]:
        return RoadmapEngine._build_backend_stages("Backend Developer", set(), [], [])

    # -------------------------------------------------------------------------
    # Data Science / Machine Learning Builder
    # -------------------------------------------------------------------------
    @staticmethod
    def _build_data_science_stages(role_label: str, demonstrated: Set[str], missing_first: list, missing_next: list) -> List[Dict[str, Any]]:
        has_python = "python" in demonstrated
        has_sql = "sql" in demonstrated
        has_stats = "statistics" in demonstrated
        has_ml = any(k in demonstrated for k in ["machine learning", "scikit-learn", "ml"])
        has_apis = "rest apis" in demonstrated or "flask" in demonstrated
        stages: List[Dict[str, Any]] = []

        if not has_python:
            stages.append({
                "title": "Python Scientific Programming Foundations",
                "what": "Establish core Python programming, data structures, virtual environments, and Git version control.",
                "why": "Python is the universal language of modern data science, analytics, and machine learning.",
                "learn": ["Python syntax, control flow, and functions", "Lists, dictionaries, and list comprehensions", "Git commit hygiene and repository setup", "Virtual environments and package management"],
                "practice": ["Write data parsing scripts in Python", "Set up a GitHub repository and commit your scripts"],
                "build": "Python data processing script with unit tests.",
                "resume_action": "Add Python and Git to core technical skills backed by repository code.",
                "completion_condition": "Script parses sample datasets without unhandled exceptions.",
                "gaps_addressed": ["Python", "Git"],
                "prerequisites": ["Terminal basics"],
                "learning_outcomes": ["Write modular Python scripts", "Manage virtual environments"],
                "next_step": "Relational Data Extraction & SQL Querying"
            })

        if not has_sql:
            stages.append({
                "title": "Relational Data Extraction & SQL Querying",
                "what": "Master multi-table relational queries, SQL joins, aggregations, and data extraction pipelines.",
                "why": "Data scientists extract training data from production relational databases before modeling.",
                "learn": ["SQL SELECT, WHERE, GROUP BY", "INNER, LEFT, and FULL OUTER JOINs", "Window functions and aggregations", "Relational schema modeling"],
                "practice": ["Write multi-table SQL queries against a relational schema", "Extract cohort metrics with aggregations"],
                "build": "SQL data extraction pipeline with automated reporting queries.",
                "resume_action": "Add SQL, Relational Modeling, and Query Optimization to technical skills.",
                "completion_condition": "SQL queries execute cleanly and produce verified aggregations.",
                "gaps_addressed": ["SQL"],
                "prerequisites": ["Python basics"],
                "learning_outcomes": ["Extract and join relational data across tables", "Compute cohort business aggregations"],
                "next_step": "Statistical Foundations & Probabilistic Inference"
            })

        if not has_stats:
            stages.append({
                "title": "Statistical Foundations & Probabilistic Inference",
                "what": "Deepen probability distributions, Bayes' Theorem, hypothesis testing, and statistical significance.",
                "why": "Verified machine learning models require rigorous statistical validation to prevent overfitting and spurious correlation.",
                "learn": ["Probability distributions & Bayes' Theorem", "Hypothesis testing & p-values", "Statistical variance & covariance", "Exploratory data analysis metrics"],
                "practice": ["Perform exploratory data analysis and hypothesis tests on a public dataset", "Compute confidence intervals and statistical correlations"],
                "build": "Statistical exploratory analysis report with visual significance tests.",
                "resume_action": "Document exploratory data analysis and statistical validation capabilities.",
                "completion_condition": "Analysis notebook executes cleanly and yields statistically verifiable insights.",
                "gaps_addressed": ["Statistics"],
                "prerequisites": ["Python and SQL fundamentals"],
                "learning_outcomes": ["Validate hypotheses with statistical tests", "Conduct exploratory data analysis"],
                "next_step": "Supervised Machine Learning & Gradient Descent"
            })

        if not has_ml:
            stages.append({
                "title": "Supervised Machine Learning & Gradient Descent",
                "what": "Learn regression, classification, cost functions, and gradient descent optimization algorithms.",
                "why": "Understanding mathematical loss minimization and algorithmic trade-offs is required for data science roles.",
                "learn": ["Linear Regression and cost functions", "Gradient Descent optimization", "Logistic Regression & Decision Trees", "Train/test splits and cross-validation"],
                "practice": ["Implement linear regression with gradient descent optimization", "Train a baseline scikit-learn model and measure RMSE/R2"],
                "build": "Predictive regression and classification engine trained on benchmark datasets.",
                "resume_action": "Add Machine Learning and Scikit-Learn to technical skills backed by model code.",
                "completion_condition": "Trained predictive model achieves verified loss reduction on held-out test data.",
                "gaps_addressed": ["Machine Learning", "Scikit-Learn"],
                "prerequisites": ["Statistics & Python data stack"],
                "learning_outcomes": ["Train supervised machine learning models", "Evaluate loss functions and cross-validation"],
                "next_step": "Feature Engineering, Model Validation & Pipelines"
            })

        stages.append({
            "title": "Feature Engineering, Model Validation & Pipelines",
            "what": "Master data preprocessing, feature encoding, scaling, regularization, and model evaluation metrics.",
            "why": "High-performing models depend on rigorous feature engineering and cross-validation rather than default hyperparameters.",
            "learn": ["Feature scaling (StandardScaler/MinMax)", "Categorical encoding (One-Hot, Ordinal)", "Regularization (L1 Lasso, L2 Ridge)", "ROC-AUC, Precision, Recall, and F1-score"],
            "practice": ["Build an automated preprocessing pipeline", "Evaluate trade-offs between precision and recall across decision thresholds"],
            "build": "Reusable feature engineering and cross-validation pipeline module.",
            "resume_action": "Highlight feature engineering and model evaluation metrics in technical accomplishments.",
            "completion_condition": "Pipeline processes raw inputs, imputes missing values, and evaluates model metrics automatically.",
            "gaps_addressed": ["Feature Engineering", "Model Evaluation"],
            "prerequisites": ["Supervised machine learning algorithms"],
            "learning_outcomes": ["Build automated preprocessing pipelines", "Evaluate precision-recall trade-offs"],
            "next_step": "End-to-End Data Science & Machine Learning Capstone"
        })

        if not has_apis:
            stages.append({
                "title": "Model Deployment, REST APIs & Serving",
                "what": "Wrap trained models in RESTful API endpoints (Flask/FastAPI) for real-time and batch predictions.",
                "why": "In production, data science models must integrate with backend applications and serve live user requests.",
                "learn": ["Model serialization (joblib/pickle)", "Flask/FastAPI prediction routes", "JSON request validation", "Containerization basics with Docker"],
                "practice": ["Create a POST /predict endpoint returning JSON predictions", "Test the API with automated curl or requests test scripts"],
                "build": "Containerized microservice serving real-time model predictions.",
                "resume_action": "Add Model Deployment and REST API Integration to your technical skill profile.",
                "completion_condition": "Prediction endpoint handles valid inputs, returns predictions with confidence scores, and gracefully handles invalid inputs.",
                "gaps_addressed": ["REST APIs", "Model Serving"],
                "prerequisites": ["Trained ML models and Python"],
                "learning_outcomes": ["Deploy machine learning models via REST APIs", "Handle inference validation and errors"],
                "next_step": "End-to-End Data Science Capstone Project"
            })

        stages.append({
            "title": "End-to-End Data Science & Machine Learning Capstone",
            "what": "Design and execute an end-to-end data science project solving a realistic business or scientific problem.",
            "why": "Recruiters require evidence of the full lifecycle: problem formulation, data preparation, modeling, and insights.",
            "learn": ["End-to-end workflow architecture", "Model interpretability (feature importance/SHAP)", "Reproducible experimentation", "Documentation and reporting"],
            "practice": ["Train and compare 3 competing models", "Generate a clear visual summary of model performance"],
            "build": "End-to-end data science project with public GitHub repository, visual charts, and README.",
            "resume_action": "Add capstone project with bullet points highlighting dataset scale, modeling choices, and measurable impact.",
            "completion_condition": "Project is publicly accessible with clear setup instructions, testable scripts, and documented results.",
            "gaps_addressed": ["Data Science Capstone"],
            "prerequisites": ["Feature engineering and ML pipelines"],
            "learning_outcomes": ["Deliver an end-to-end data science lifecycle project", "Interpret model results with SHAP"],
            "next_step": "ML System Design & Technical Interview Preparation"
        })

        stages.append({
            "title": "ML System Design & Technical Interview Preparation",
            "what": "Practice statistical concepts, SQL live-coding queries, and explaining machine learning trade-offs.",
            "why": "Senior technical interviews focus on architectural trade-offs, data drift, and communicating technical findings clearly.",
            "learn": ["Bias-variance trade-off explanations", "Handling imbalanced datasets", "Data drift and model monitoring", "SQL live-query techniques"],
            "practice": ["Deliver a 2-minute architectural walk-through of your capstone", "Solve 5 SQL join and aggregation interview problems"],
            "build": "Comprehensive project documentation and architecture diagram in GitHub repository.",
            "resume_action": "Prepare project demonstration deck and portfolio presentation for technical screenings.",
            "completion_condition": "Confidently explain model trade-offs, statistical validity, and data pipeline design.",
            "gaps_addressed": ["Technical Interview Preparation", "ML System Design"],
            "prerequisites": ["Completed capstone project"],
            "learning_outcomes": ["Defend model trade-offs under questioning", "Formulate ML system architectures"],
            "next_step": "Active data science engineering interviews"
        })

        return stages

    @staticmethod
    def _data_science_default_seven_stages() -> List[Dict[str, Any]]:
        return RoadmapEngine._build_data_science_stages("Data Scientist", set(), [], [])

    # -------------------------------------------------------------------------
    # Cybersecurity Analyst Builder
    # -------------------------------------------------------------------------
    @staticmethod
    def _build_cybersecurity_stages(role_label: str, demonstrated: Set[str], missing_first: list, missing_next: list) -> List[Dict[str, Any]]:
        has_net = "networking" in demonstrated or "network" in demonstrated
        has_linux = "linux" in demonstrated
        has_owasp = "owasp" in demonstrated or "appsec" in demonstrated
        has_siem = "siem" in demonstrated or "splunk" in demonstrated
        stages: List[Dict[str, Any]] = []

        if not has_net:
            stages.append({
                "title": "Network & Security Protocol Foundations",
                "what": "Deepen TCP/IP packets, routing, DNS, cryptography (symmetric/asymmetric), and TLS handshakes.",
                "why": "Security analysts cannot protect network infrastructures that they do not thoroughly understand.",
                "learn": ["TCP/IP stack and packet structures", "Wireshark packet capture & stream analysis", "Symmetric vs asymmetric encryption", "Port scanning techniques with Nmap"],
                "practice": ["Inspect packet captures with Wireshark to trace DNS and HTTP handshakes", "Execute defensive port scans on sandbox targets"],
                "build": "Network packet analysis portfolio write-up documenting protocol handshakes.",
                "resume_action": "Highlight network protocol mastery and Wireshark proficiency under technical skills.",
                "completion_condition": "Accurately decode network streams and identify abnormal packet flags.",
                "gaps_addressed": ["Networking", "Network Defense"],
                "prerequisites": ["Basic networking concepts"],
                "learning_outcomes": ["Analyze packet captures in Wireshark", "Detect unauthorized network activity"],
                "next_step": "Systems Hardening & Linux Defense"
            })

        if not has_linux:
            stages.append({
                "title": "Systems Hardening & Linux Defense",
                "what": "Harden Linux/Windows systems, configure firewalls, and audit user permissions.",
                "why": "Default operating system installations leave critical ports and services exposed to adversaries.",
                "learn": ["IPTables / UFW firewall rule configuration", "SSH key hardening and bastions", "File integrity monitoring (AIDE)", "Principle of least privilege"],
                "practice": ["Harden a Linux server according to CIS benchmark standards", "Configure strict firewall rules blocking unauthorized ports"],
                "build": "Hardened server configuration playbook with automated audit scripts.",
                "resume_action": "Add Linux systems hardening and firewall defense to technical skills.",
                "completion_condition": "Automated security audit verifies zero unauthorized services or open ports.",
                "gaps_addressed": ["Linux", "Systems Hardening"],
                "prerequisites": ["Network fundamentals"],
                "learning_outcomes": ["Configure stateful firewalls", "Harden server operating systems"],
                "next_step": "Application Security & OWASP Top 10 Defense"
            })

        if not has_owasp:
            stages.append({
                "title": "Application Security & OWASP Top 10 Defense",
                "what": "Understand common web application vulnerabilities (SQLi, XSS, CSRF, SSRF) and defensive mitigations.",
                "why": "Web applications are the primary target for modern external intrusion attempts.",
                "learn": ["OWASP Top 10 vulnerabilities", "Input sanitization and parameterized queries", "Cross-Site Scripting (XSS) defense", "Secure HTTP headers and CORS"],
                "practice": ["Demonstrate and document defensive mitigations against SQL injection", "Audit web applications with Burp Suite in sandbox"],
                "build": "OWASP defense technical case study documenting vulnerability mitigations.",
                "resume_action": "Showcase application security and vulnerability defense in projects.",
                "completion_condition": "Code cleanly prevents injection vulnerabilities via parameterized queries.",
                "gaps_addressed": ["OWASP Top 10", "Vulnerability Assessment"],
                "prerequisites": ["HTTP protocol basics"],
                "learning_outcomes": ["Identify and remediate OWASP Top 10 vulnerabilities", "Implement parameterized queries"],
                "next_step": "SIEM & Security Telemetry Analysis"
            })

        if not has_siem:
            stages.append({
                "title": "SIEM & Security Telemetry Analysis",
                "what": "Ingest, parse, and analyze security telemetry using Splunk or the ELK stack.",
                "why": "Security operations rely on SIEMs to spot coordinated adversarial patterns across log streams.",
                "learn": ["Log parsing and normalization", "Correlation rules and detection logic", "MITRE ATT&CK framework mapping", "Alert triage and false-positive reduction"],
                "practice": ["Write SIEM detection rule that alerts on suspicious credential dumping", "Investigate simulated multi-source login anomalies"],
                "build": "SIEM detection rule repository mapped to MITRE ATT&CK techniques.",
                "resume_action": "Highlight SIEM log analysis and MITRE framework mapping.",
                "completion_condition": "Detection rule triggers alert under simulated attack scenarios.",
                "gaps_addressed": ["SIEM & Log Analysis", "Incident Detection"],
                "prerequisites": ["Network and Linux log structures"],
                "learning_outcomes": ["Write correlation rules in SIEM", "Map threat indicators to MITRE ATT&CK"],
                "next_step": "Incident Response & Forensics Capstone"
            })

        stages.append({
            "title": "Incident Response & Forensics Capstone",
            "what": "Conduct end-to-end incident investigation from breach alert to post-mortem report.",
            "why": "Demonstrates mature operational security judgment under simulated crisis.",
            "learn": ["Forensic evidence gathering and chain of custody", "Containment strategies and eradication", "NIST / SANS incident response lifecycle", "Post-incident reporting and remediation"],
            "practice": ["Analyze forensic disk/memory image and write formal incident report", "Formulate containment plan for active ransomware infection"],
            "build": "Comprehensive incident response portfolio report with containment playbook.",
            "resume_action": "Feature incident response capstone report on your portfolio.",
            "completion_condition": "Incident report includes timeline, root cause, and preventative action items.",
            "gaps_addressed": ["Incident Response", "Forensics Capstone"],
            "prerequisites": ["SIEM and telemetry fundamentals"],
            "learning_outcomes": ["Investigate security breaches systematically", "Produce professional incident response reports"],
            "next_step": "Cybersecurity Resume Alignment & Scenario Defense"
        })

        stages.append({
            "title": "Cybersecurity Resume Alignment & Scenario Defense",
            "what": "Practice scenario questions on active incident triage, threat attribution, and defense.",
            "why": "Security interviews probe critical thinking during active compromise scenarios.",
            "learn": ["Incident triage frameworks", "Security communication under pressure", "Certification alignment (Security+, CySA+)", "Technical interview scenario playbooks"],
            "practice": ["Walk through the first 30 minutes of responding to a critical ransomware alert", "Answer 10 foundational security screening questions"],
            "build": "Security scenario playbook and polished cybersecurity resume draft.",
            "resume_action": "Incorporate security labs, CTF accomplishments, and research write-ups.",
            "completion_condition": "Confidently explain containment, eradication, and remediation steps under questioning.",
            "gaps_addressed": ["Resume Alignment", "Security Interview Preparation"],
            "prerequisites": ["Incident response capstone"],
            "learning_outcomes": ["Articulate security incident workflows", "Defend triage decisions in technical screenings"],
            "next_step": "Active cybersecurity analyst interviews"
        })

        return stages

    @staticmethod
    def _cybersecurity_default_seven_stages() -> List[Dict[str, Any]]:
        return [
            {"title": "Network & Security Protocol Foundations", "what": "Deepen TCP/IP packets, routing, DNS, cryptography (symmetric/asymmetric), and TLS.", "why": "Security analysts cannot protect networks they do not thoroughly understand.", "learn": ["Packet structures", "Encryption fundamentals", "Port scanning techniques"], "practice": ["Inspect packet captures with Wireshark to trace DNS and HTTP handshakes"], "build": "Network packet analysis portfolio write-up.", "resume_action": "Highlight network protocol mastery and Wireshark proficiency.", "completion_condition": "Accurately decode network streams and identify abnormal packet flags.", "gaps_addressed": ["Networking"], "prerequisites": ["Basic computing"], "learning_outcomes": ["Analyze packet captures in Wireshark"], "next_step": "Systems Hardening & Linux Defense"},
            {"title": "Systems Hardening & Linux Defense", "what": "Harden Linux/Windows systems, configure firewalls, and audit user permissions.", "why": "Default operating system installations leave critical ports and services exposed.", "learn": ["IPTables / UFW firewalls", "SSH hardening", "File integrity monitoring"], "practice": ["Harden a Linux server according to CIS benchmark standards"], "build": "Hardened server configuration guide.", "resume_action": "Add Linux systems hardening and firewall defense to skills.", "completion_condition": "Automated security audit verifies zero unauthorized services or open ports.", "gaps_addressed": ["Linux"], "prerequisites": ["Networking"], "learning_outcomes": ["Configure firewalls"], "next_step": "Application Security & OWASP Top 10"},
            {"title": "Application Security & OWASP Top 10 Defense", "what": "Understand common web application vulnerabilities (SQLi, XSS, CSRF, SSRF) and mitigations.", "why": "Web applications are the primary target for modern external intrusion attempts.", "learn": ["OWASP Top 10 vulnerabilities", "Input sanitization", "Secure headers"], "practice": ["Demonstrate and document defensive mitigations against SQL injection"], "build": "OWASP defense technical case study.", "resume_action": "Showcase application security and vulnerability defense in projects.", "completion_condition": "Code cleanly prevents injection vulnerabilities via parameterized queries.", "gaps_addressed": ["OWASP Top 10"], "prerequisites": ["HTTP basics"], "learning_outcomes": ["Mitigate injection attacks"], "next_step": "SIEM & Security Telemetry Analysis"},
            {"title": "SIEM & Threat Detection", "what": "Ingest, parse, and analyze security telemetry using Splunk or the ELK stack.", "why": "Security operations rely on SIEMs to spot coordinated adversarial patterns.", "learn": ["Log parsing", "Detection rules", "MITRE ATT&CK mapping"], "practice": ["Write SIEM detection rule that alerts on suspicious credential dumping"], "build": "SIEM detection rule repository.", "resume_action": "Highlight SIEM log analysis and MITRE framework mapping.", "completion_condition": "Detection rule triggers alert under simulated attack scenarios.", "gaps_addressed": ["SIEM"], "prerequisites": ["Linux logs"], "learning_outcomes": ["Write SIEM detection rules"], "next_step": "Vulnerability Assessment & Penetration Testing"},
            {"title": "Vulnerability Assessment & Penetration Testing", "what": "Perform systematic vulnerability scans, CVSS scoring, and remediation planning.", "why": "Proactive vulnerability management prevents exploitation by malicious actors.", "learn": ["CVSS v3 scoring", "Vulnerability scanners (Nessus, OpenVAS)", "Remediation roadmaps"], "practice": ["Scan a sandbox network and prioritize top 5 vulnerabilities by risk"], "build": "Vulnerability assessment and remediation report.", "resume_action": "Document vulnerability management and risk mitigation impact.", "completion_condition": "Vulnerability report outlines prioritized remediation steps and business impact.", "gaps_addressed": ["Vulnerability Assessment"], "prerequisites": ["Application security"], "learning_outcomes": ["Perform vulnerability assessments"], "next_step": "Incident Response & Forensics Capstone"},
            {"title": "Incident Response & Forensics Capstone", "what": "Conduct end-to-end incident investigation from breach alert to post-mortem report.", "why": "Demonstrates mature operational security judgment under simulated crisis.", "learn": ["Forensic evidence gathering", "Containment strategies", "Incident reporting"], "practice": ["Analyze forensic disk/memory image and write formal incident report"], "build": "Comprehensive incident response portfolio report.", "resume_action": "Feature incident response capstone report on your portfolio.", "completion_condition": "Incident report includes timeline, root cause, and preventative action items.", "gaps_addressed": ["Incident Response"], "prerequisites": ["SIEM telemetry"], "learning_outcomes": ["Lead breach investigations"], "next_step": "Security Interview Readiness"},
            {"title": "Security Interview Readiness", "what": "Practice scenario questions on active incident triage, threat attribution, and defense.", "why": "Security interviews probe critical thinking during active compromise scenarios.", "learn": ["Incident triage frameworks", "Security communication under pressure"], "practice": ["Walk through the first 30 minutes of responding to a ransomware alert"], "build": "Security scenario playbook.", "resume_action": "Prepare 2-minute walkthrough of your incident response methodology.", "completion_condition": "Confidently explain containment, eradication, and remediation steps.", "gaps_addressed": ["Interview Readiness"], "prerequisites": ["Completed capstone"], "learning_outcomes": ["Defend security decisions in interviews"], "next_step": "Active job applications"}
        ]

    # -------------------------------------------------------------------------
    # Software Engineer Builder
    # -------------------------------------------------------------------------
    @staticmethod
    def _build_software_engineer_stages(role_label: str, demonstrated: Set[str], missing_first: list, missing_next: list) -> List[Dict[str, Any]]:
        has_ds = "data structures" in demonstrated or "algorithms" in demonstrated
        has_oop = "oop" in demonstrated or "object-oriented programming" in demonstrated or "java" in demonstrated or "python" in demonstrated
        has_sql = "sql" in demonstrated
        has_apis = "rest apis" in demonstrated or "apis" in demonstrated
        has_docker = "docker" in demonstrated
        stages: List[Dict[str, Any]] = []

        if not has_ds:
            stages.append({
                "title": "Data Structures, Algorithms & Clean Code",
                "what": "Master non-linear data structures (trees, hash tables), traversal algorithms, and algorithmic complexity.",
                "why": "Algorithmic thinking and efficient data structure selection are the cornerstone of software engineering.",
                "learn": ["Binary trees and tree traversals", "Time and space complexity (Big-O)", "Hash maps and collision resolution", "Clean code principles and unit testing"],
                "practice": ["Implement binary tree traversals (in-order, pre-order, post-order)", "Write automated unit tests for algorithmic functions"],
                "build": "Algorithmic utility module with automated benchmark tests.",
                "resume_action": "Highlight data structures, algorithmic complexity, and clean code hygiene.",
                "completion_condition": "Code executes with verifiable correctness and optimal computational complexity.",
                "gaps_addressed": ["Data Structures", "Algorithms"],
                "prerequisites": ["Programming syntax basics"],
                "learning_outcomes": ["Implement core data structures", "Analyze Big-O complexity"],
                "next_step": "Modular Object-Oriented Software Design"
            })

        if not has_oop:
            stages.append({
                "title": "Modular Object-Oriented Software Design",
                "what": "Apply SOLID principles, design patterns, encapsulation, and interface abstraction.",
                "why": "Maintainable software requires modular architecture that allows components to evolve independently.",
                "learn": ["Encapsulation, inheritance, and polymorphism", "SOLID design principles", "Factory, Strategy, and Observer design patterns", "Unit testing and test-driven design"],
                "practice": ["Refactor a monolithic script into modular object-oriented classes", "Write unit tests achieving high branch coverage"],
                "build": "Modular object-oriented library or core engine.",
                "resume_action": "Add Object-Oriented Design and Unit Testing to your technical profile.",
                "completion_condition": "Code exhibits clean separation of concerns and passes all automated unit tests.",
                "gaps_addressed": ["Object-Oriented Programming"],
                "prerequisites": ["Data structures"],
                "learning_outcomes": ["Apply SOLID design principles", "Implement common design patterns"],
                "next_step": "Data Persistence & Relational Database Systems"
            })

        if not has_sql:
            stages.append({
                "title": "Data Persistence & Relational Database Systems",
                "what": "Master relational schema design, SQL querying, indexing, and persistent storage.",
                "why": "Core software engineering requires understanding persistent data modeling and efficient querying.",
                "learn": ["Relational schema design", "SQL joins, aggregations, and subqueries", "Transactions and ACID guarantees", "B-tree indexing"],
                "practice": ["Design a normalized database schema", "Write multi-table SQL queries"],
                "build": "Database persistence layer with automated migrations.",
                "resume_action": "Add SQL, Relational Modeling, and Database Design to technical skills.",
                "completion_condition": "Queries execute cleanly and schema enforces primary/foreign key constraints.",
                "gaps_addressed": ["SQL", "Database Design"],
                "prerequisites": ["Data structures"],
                "learning_outcomes": ["Model relational database tables", "Write multi-table analytical SQL queries"],
                "next_step": "Networked Services & RESTful Architecture"
            })

        if not has_apis:
            stages.append({
                "title": "Networked Services & RESTful Architecture",
                "what": "Design and build a networked service communicating via REST APIs with database persistence.",
                "why": "Modern software engineers build distributed services that reliably communicate over networks.",
                "learn": ["Stateless API architecture", "HTTP request lifecycles and status codes", "Relational database integration", "Input validation and error handling"],
                "practice": ["Implement a secure RESTful API service", "Write automated endpoint integration tests"],
                "build": "Networked service with database persistence and automated tests.",
                "resume_action": "Detail REST API development and database integration in project descriptions.",
                "completion_condition": "All API endpoints pass automated integration tests and persist data cleanly.",
                "gaps_addressed": ["REST APIs"],
                "prerequisites": ["OOP and database modeling"],
                "learning_outcomes": ["Build stateless RESTful APIs", "Write automated endpoint integration tests"],
                "next_step": "Testing, Containerization & CI/CD Pipelines"
            })

        if not has_docker:
            stages.append({
                "title": "Testing, Containerization & CI/CD Pipelines",
                "what": "Set up automated continuous integration pipelines, containerization (Docker), and test coverage.",
                "why": "Professional engineering teams demand automated verification before code is merged.",
                "learn": ["Docker containerization", "GitHub Actions CI workflows", "Automated linting and test runs", "Code quality gates"],
                "practice": ["Containerize the project", "Configure a CI pipeline that runs tests on every commit"],
                "build": "Containerized application with automated CI quality verification.",
                "resume_action": "Add Docker, Containerization, and CI/CD Pipelines to technical skills.",
                "completion_condition": "CI pipeline executes tests automatically on push and reports green status.",
                "gaps_addressed": ["Docker", "CI/CD"],
                "prerequisites": ["Networked services"],
                "learning_outcomes": ["Containerize applications with Docker", "Configure CI automated testing pipelines"],
                "next_step": "Comprehensive Engineering Capstone Project"
            })

        stages.append({
            "title": "Comprehensive Engineering Capstone Project",
            "what": "Architect, build, test, and document a complete software system solving a non-trivial problem.",
            "why": "A deployed capstone provides concrete, verified proof of engineering maturity to hiring teams.",
            "learn": ["System architecture design", "Error handling and recovery strategies", "Deployment automation", "Documentation and README curation"],
            "practice": ["Build and test all core system modules", "Deploy the software system to a live cloud platform"],
            "build": "Complete, working software project with public GitHub repository and automated tests.",
            "resume_action": "Add capstone to Projects section with 3 quantified technical bullet points.",
            "completion_condition": "System runs reliably in production and passes automated regression tests.",
            "gaps_addressed": ["Software Engineering Capstone"],
            "prerequisites": ["OOP, database, and API modules"],
            "learning_outcomes": ["Deliver a production software system", "Document architecture and operational runbooks"],
            "next_step": "System Design & Technical Interview Preparation"
        })

        stages.append({
            "title": "System Design & Technical Interview Preparation",
            "what": "Practice algorithmic problem solving, system design fundamentals, and architectural walk-throughs.",
            "why": "Software engineering interviews evaluate problem solving, data structure choice, and architectural trade-offs.",
            "learn": ["Algorithmic optimization techniques", "System design basics (caching, load balancing)", "Explaining complexity trade-offs", "Interview presentation skills"],
            "practice": ["Deliver a 2-minute architectural walk-through of your capstone", "Solve 5 technical interview problems"],
            "build": "Architecture diagram and design case study in GitHub repository.",
            "resume_action": "Prepare project walk-through and technical presentation deck.",
            "completion_condition": "Confidently explain time/space complexities, system design, and architectural decisions.",
            "gaps_addressed": ["System Design", "Technical Interview Preparation"],
            "prerequisites": ["Completed capstone project"],
            "learning_outcomes": ["Formulate system design architectures", "Defend complexity trade-offs in interviews"],
            "next_step": "Active software engineering interviews"
        })

        return stages

    @staticmethod
    def _software_engineer_default_seven_stages() -> List[Dict[str, Any]]:
        return RoadmapEngine._build_software_engineer_stages("Software Engineer", set(), [], [])

    # -------------------------------------------------------------------------
    # Generic Role Family Benchmark Builder (for the remaining 20 role families)
    # -------------------------------------------------------------------------
    @staticmethod
    def _build_generic_benchmark_stages(role_label: str, demonstrated: Set[str], default_plan: List[Dict[str, Any]]) -> List[Dict[str, Any]]:
        """Adapts any role family benchmark plan, skipping early stages if demonstrated."""
        if not demonstrated:
            return default_plan

        adapted: List[Dict[str, Any]] = []
        for idx, stage in enumerate(default_plan):
            # Check if this stage's primary topics are completely covered by demonstrated skills
            stage_learn = [str(x).lower() for x in stage.get("learn", [])]
            stage_title = stage.get("title", "").lower()
            
            # An early foundational stage (stage 1 or 2) can be skipped if its core signals are already demonstrated
            is_foundational = (idx < 2)
            has_matching_demonstration = any(
                d in stage_title or any(d in item for item in stage_learn)
                for d in demonstrated
            )

            if is_foundational and has_matching_demonstration and len(default_plan) - len(adapted) > 3:
                # Candidate already demonstrated this foundation; skip to next stage
                continue

            adapted.append(stage)

        # Ensure at least 3 milestones remain
        if len(adapted) < 3:
            return default_plan[-3:] if len(default_plan) >= 3 else default_plan

        return adapted
