"""
Deterministic Role Benchmarks for ResumeAI Career Track.
Provides standard technical competencies, learning expectations, and
practice milestones across common technical careers without requiring
external API calls.
"""

from typing import Dict, Any, List

ROLE_BENCHMARKS: Dict[str, Dict[str, Any]] = {
    "full stack developer": {
        "title": "Full Stack Developer",
        "description": "Builds both the user interface (client-side) and server/database logic (server-side).",
        "core_foundations": ["HTML", "CSS", "JavaScript", "Git"],
        "frontend_technologies": ["React", "JavaScript", "TypeScript", "Responsive Design", "State Management"],
        "backend_technologies": ["Node.js", "Python", "Flask", "REST APIs", "Authentication", "Express"],
        "database_technologies": ["SQL", "PostgreSQL", "Database Design", "ORM"],
        "tools": ["Git", "GitHub", "VS Code", "Postman", "Docker"],
        "skill_details": {
            "JavaScript": {
                "why": "JavaScript is the core programming language of the modern web and essential for both front-end and back-end logic.",
                "learn": "Variables, data types, arrow functions, DOM manipulation, promises, async/await, and fetch API.",
                "practice": "Build an interactive task list with localStorage persistence and dynamic filtering.",
                "resume_rule": "Add to resume only after building and deploying an interactive JavaScript application you can explain."
            },
            "React": {
                "why": "React is the standard modern frontend library used by tech teams to build scalable user interfaces.",
                "learn": "JSX syntax, components, props, useState, useEffect, custom hooks, and client-side routing.",
                "practice": "Build a responsive dashboard that fetches live data from a REST API and handles loading/error states.",
                "resume_rule": "Add to resume only after writing functional components with hooks and connecting them to a working backend."
            },
            "SQL": {
                "why": "Database queries are required to store, organize, and retrieve relational data in production web applications.",
                "learn": "SELECT, WHERE, JOINs (INNER, LEFT), GROUP BY, indexes, foreign keys, and database normalization.",
                "practice": "Write complex multi-table JOIN queries and aggregation reports against a realistic e-commerce schema.",
                "resume_rule": "Add to resume only after designing schema tables with primary/foreign keys and executing multi-table queries."
            },
            "REST APIs": {
                "why": "REST APIs connect frontend interfaces with backend servers and external services.",
                "learn": "HTTP methods (GET, POST, PUT, DELETE), status codes, request/response headers, JSON serialization, and error handling.",
                "practice": "Implement a complete CRUD API with input validation, error handling, and structured JSON responses.",
                "resume_rule": "Add to resume only after creating, documenting, and testing endpoints with tools like Postman or curl."
            },
            "Git": {
                "why": "Version control is universally required on engineering teams to track code changes and collaborate.",
                "learn": "git init, commit, branching, merging, merge conflicts, pull requests, and remote repositories.",
                "practice": "Create a multi-branch repository, open a pull request, resolve a simulated merge conflict, and merge cleanly.",
                "resume_rule": "Add to resume only after maintaining public GitHub repositories demonstrating regular, well-documented commits."
            },
            "Backend Development": {
                "why": "Server-side logic handles business rules, secure data persistence, and communication with databases.",
                "learn": "Server architecture, routing, middleware, request parsing, session management, and environment variables.",
                "practice": "Build a backend service in Python (Flask) or Node.js that securely handles user data and communicates with a database.",
                "resume_rule": "Add to resume only after deploying a backend service with working routes and database connectivity."
            },
            "Authentication": {
                "why": "Production applications must securely identify users and protect sensitive user resources.",
                "learn": "Password hashing (bcrypt), session tokens, JWTs, protected routes, and security best practices.",
                "practice": "Build a registration and login system with password hashing and protected API endpoints.",
                "resume_rule": "Add to resume only after successfully securing endpoints with hashed passwords and token verification."
            }
        },
        "default_stage_plan": [
            {
                "stage_number": 1,
                "title": "Stage 1: Strengthen Fundamentals",
                "what": "Master semantic HTML, modern CSS layouts (Flexbox/Grid), and basic terminal/Git commands.",
                "why": "Clean layout and version control form the foundation of every professional software project.",
                "learn": ["Semantic HTML tags", "CSS Flexbox and CSS Grid", "Responsive mobile design", "Git version control basics"],
                "practice": ["Build a responsive landing page without frameworks", "Commit your progress using Git branches"],
                "build": "Responsive portfolio shell with clean typography and mobile navigation.",
                "resume_action": "Highlight clean semantic HTML/CSS and Git repository hygiene.",
                "completion_condition": "Responsive page renders cleanly on mobile/desktop and code is committed to GitHub."
            },
            {
                "stage_number": 2,
                "title": "Stage 2: Master Core JavaScript",
                "what": "Deepen JavaScript language fundamentals and asynchronous programming.",
                "why": "Understanding async execution, promises, and the DOM is required before learning modern frameworks.",
                "learn": ["Scope, closures, and ES6+ syntax", "DOM events and manipulation", "Promises and async/await", "Fetch API and JSON"],
                "practice": ["Build a dynamic search filter", "Fetch and render external API data asynchronously"],
                "build": "Weather or currency dashboard fetching live external API data.",
                "resume_action": "List JavaScript (ES6+, Async/Await, DOM) under technical skills with supporting project link.",
                "completion_condition": "Successfully fetch, display, and handle error states from an external REST API."
            },
            {
                "stage_number": 3,
                "title": "Stage 3: Data & Backend Fundamentals",
                "what": "Learn relational database concepts, SQL queries, and server-side REST API creation.",
                "why": "Full-stack developers must be able to design relational schemas and write reliable database queries.",
                "learn": ["Relational modeling", "SQL SELECT, JOIN, GROUP BY", "Flask or Express routing", "HTTP request lifecycles"],
                "practice": ["Write multi-table SQL JOIN queries", "Create a CRUD API endpoint with database persistence"],
                "build": "RESTful API service connected to a SQLite or PostgreSQL database.",
                "resume_action": "Add SQL, Relational Modeling, and REST API development to your technical skills.",
                "completion_condition": "All 4 CRUD operations function correctly and persist data into a relational database."
            },
            {
                "stage_number": 4,
                "title": "Stage 4: Modern Frontend Frameworks",
                "what": "Build component-driven single-page applications using React.",
                "why": "Component reusability and declarative state management are industry standards for client-side applications.",
                "learn": ["React components & JSX", "useState and useEffect hooks", "Custom hooks", "Client-side routing"],
                "practice": ["Build an interactive multi-step form", "Manage application state across multiple views"],
                "build": "Interactive React application connected to your backend API.",
                "resume_action": "Add React to your skills and detail your component architecture in your project description.",
                "completion_condition": "React app handles user state, form validation, and displays backend data seamlessly."
            },
            {
                "stage_number": 5,
                "title": "Stage 5: Full-Stack Capstone Project",
                "what": "Design and build an end-to-end full-stack application with authentication and persistent storage.",
                "why": "A deployed full-stack project provides concrete evidence of engineering ability to recruiters.",
                "learn": ["Authentication patterns (JWT/sessions)", "Input validation and error handling", "Environment configuration", "Deployment basics"],
                "practice": ["Implement password hashing and secure login", "Deploy backend and frontend to a cloud platform"],
                "build": "Full-stack productivity or workflow tool with user accounts and database persistence.",
                "resume_action": "Add the capstone project with bullet points highlighting technical decisions and architecture.",
                "completion_condition": "Live working application deployed with public GitHub repository and clear README."
            },
            {
                "stage_number": 6,
                "title": "Stage 6: Resume Improvement & Evidence Alignment",
                "what": "Update your resume with concrete evidence, action verbs, and verified technical outcomes.",
                "why": "Recruiters evaluate specific technical contributions rather than generic skill lists.",
                "learn": ["Action-verb bullet formulas", "Technical outcome articulation", "ATS keyword alignment", "GitHub portfolio curation"],
                "practice": ["Rewrite 3 bullet points using the Action-Task-Result structure", "Add your live project links"],
                "build": "Polished, ATS-friendly resume draft reflecting your verified full-stack capabilities.",
                "resume_action": "Incorporate newly mastered skills (React, SQL, REST APIs) with direct project evidence.",
                "completion_condition": "All newly added skills on the resume are backed by demonstrable project evidence."
            },
            {
                "stage_number": 7,
                "title": "Stage 7: Practice & Interview Readiness",
                "what": "Practice core technical concepts, database queries, and explaining engineering architecture.",
                "why": "Passing technical interviews requires clear communication of how your code and architecture work.",
                "learn": ["Common JavaScript questions", "SQL query walk-throughs", "System design basics for web apps", "Code explanation techniques"],
                "practice": ["Answer 10 foundational technical questions", "Explain your capstone architecture in 2 minutes"],
                "build": "Comprehensive project case study or architecture diagram in your GitHub README.",
                "resume_action": "Prepare your resume walk-through and portfolio presentation for technical interviews.",
                "completion_condition": "Able to walk through the architecture, database schema, and challenges of your capstone project."
            }
        ]
    },
    "data scientist": {
        "title": "Data Scientist / AI Engineer",
        "description": "Extracts insights from structured and unstructured data, and develops statistical models, machine learning algorithms, and data pipelines.",
        "core_foundations": ["Python", "SQL", "Statistics", "Data Structures", "Git"],
        "frontend_technologies": [],
        "backend_technologies": ["REST APIs", "Flask"],
        "data_technologies": ["Pandas", "NumPy", "Scikit-Learn", "Machine Learning", "Linear Regression", "Model Evaluation"],
        "database_technologies": ["SQL", "PostgreSQL", "Data Modeling"],
        "tools": ["Git", "GitHub", "Jupyter", "VS Code", "Docker"],
        "skill_details": {
            "Statistics": {
                "why": "Statistical inference and probability are essential for validating hypotheses and evaluating machine learning model significance.",
                "learn": "Probability distributions, Bayes' Theorem, hypothesis testing, p-values, confidence intervals, and variance.",
                "practice": "Perform exploratory data analysis and compute statistical significance tests across real-world datasets.",
                "resume_rule": "Add to resume only after validating hypotheses and quantifying statistical insights in project descriptions."
            },
            "Machine Learning": {
                "why": "Core discipline for developing predictive systems, regression models, classification pipelines, and clustering solutions.",
                "learn": "Supervised learning (Linear Regression, Logistic Regression, Decision Trees), unsupervised learning, and loss minimization.",
                "practice": "Train and optimize a predictive regression model with train/test cross-validation and feature scaling.",
                "resume_rule": "Add to resume only after training, evaluating, and documenting baseline versus optimized model performance."
            },
            "Pandas": {
                "why": "Standard data manipulation and analysis library in the Python scientific data stack.",
                "learn": "DataFrames, Series, filtering, grouping, aggregation, missing data imputation, and time series analysis.",
                "practice": "Clean and preprocess a raw, messy dataset with missing values and transform it for ML pipelines.",
                "resume_rule": "Add to resume only after writing complex data transformation pipelines with Pandas."
            },
            "SQL": {
                "why": "Required to extract, aggregate, and join relational data from enterprise production databases.",
                "learn": "SELECT, WHERE, JOINs (INNER, LEFT, FULL), GROUP BY, aggregations, subqueries, and window functions.",
                "practice": "Write multi-table SQL queries to extract cohort analysis data and calculate business metrics.",
                "resume_rule": "Add to resume only after writing multi-table aggregations against production-scale schemas."
            },
            "REST APIs": {
                "why": "Allows trained machine learning models to be served and integrated into production applications.",
                "learn": "HTTP request/response lifecycles, JSON serialization, input validation, and model inference serving.",
                "practice": "Deploy a model inference endpoint using Flask or FastAPI that accepts JSON inputs and returns predictions.",
                "resume_rule": "Add to resume only after deploying a functioning model inference API."
            }
        },
        "default_stage_plan": []
    },
    "frontend developer": {
        "title": "Frontend Developer",
        "description": "Specializes in building responsive, accessible, component-driven, and performant user interfaces.",
        "core_foundations": ["HTML", "CSS", "JavaScript", "Git"],
        "frontend_technologies": ["React", "TypeScript", "Responsive Design", "State Management", "Web Performance"],
        "backend_technologies": ["REST APIs", "JSON"],
        "database_technologies": [],
        "tools": ["Git", "GitHub", "VS Code", "Browser DevTools", "Figma"],
        "skill_details": {
            "JavaScript": {
                "why": "JavaScript is the fundamental language of the web, governing all client-side logic, events, and asynchronous execution.",
                "learn": "ES6+ syntax, scope, closures, event loop, Promises, async/await, and DOM manipulation.",
                "practice": "Build an asynchronous data dashboard that fetches, parses, and dynamically renders REST API responses.",
                "resume_rule": "Add to resume only after building client-side applications utilizing modern asynchronous JavaScript."
            },
            "React": {
                "why": "Industry-standard UI library for building scalable, component-based single-page web applications.",
                "learn": "Component architecture, JSX, props, useState, useEffect, custom hooks, and state management.",
                "practice": "Build a responsive web application featuring component hierarchy, interactive state, and API integration.",
                "resume_rule": "Add to resume only after writing modular functional components with hooks and deploying the live app."
            },
            "REST APIs": {
                "why": "Frontend applications must communicate seamlessly with backend services to fetch and persist data.",
                "learn": "HTTP methods (GET, POST, PUT, DELETE), response codes, headers, JSON data formatting, and error boundary handling.",
                "practice": "Integrate external RESTful APIs with comprehensive loading, error, and pagination states.",
                "resume_rule": "Add to resume only after demonstrating reliable API consumption and robust error handling in a project."
            },
            "TypeScript": {
                "why": "TypeScript provides compile-time type safety, preventing common runtime errors in scalable frontend codebases.",
                "learn": "Type annotations, interfaces, generics, union types, and typing React component props and states.",
                "practice": "Migrate a JavaScript React project to strict TypeScript without using 'any'.",
                "resume_rule": "Add to resume only after typing complex components and API response payloads cleanly."
            }
        },
        "default_stage_plan": []
    },
    "backend developer": {
        "title": "Backend Developer",
        "description": "Focuses on server architecture, database systems, APIs, authentication, and data integrity.",
        "core_foundations": ["Python", "Java", "Data Structures", "Git"],
        "frontend_technologies": ["HTML", "REST APIs"],
        "backend_technologies": ["Python", "Flask", "Django", "Node.js", "REST APIs", "Authentication", "Microservices"],
        "database_technologies": ["SQL", "PostgreSQL", "Database Design", "Indexing", "Redis"],
        "tools": ["Git", "GitHub", "Postman", "Docker", "Linux basics"],
        "skill_details": {
            "SQL": {
                "why": "Fundamental to storing, indexing, and querying structured application data efficiently.",
                "learn": "Complex queries, joins, indexes, transactions, ACID properties, and query optimization.",
                "practice": "Design a relational schema with proper primary/foreign keys and write aggregation queries.",
                "resume_rule": "Add to resume only after writing schemas and complex queries for a working backend."
            },
            "REST APIs": {
                "why": "The industry standard communication protocol for web services and backend architectures.",
                "learn": "HTTP specification, pagination, rate limiting, error responses, and authentication.",
                "practice": "Build a secure RESTful API with automated integration tests.",
                "resume_rule": "Add to resume only after designing, testing, and documenting endpoints."
            },
            "Python": {
                "why": "High-level programming language ideal for rapid, reliable backend service and API development.",
                "learn": "Object-oriented programming, data structures, exception handling, virtual environments, and Flask.",
                "practice": "Build a multi-route backend application with clean class structures and database persistence.",
                "resume_rule": "Add to resume only after deploying a backend Python service with unit tests."
            }
        },
        "default_stage_plan": []
    },
    "software engineer": {
        "title": "Software Engineer",
        "description": "Applies computer science principles, data structures, algorithms, and modular design to build reliable software.",
        "core_foundations": ["Python", "Java", "Data Structures", "Algorithms", "Git"],
        "frontend_technologies": ["HTML", "CSS", "JavaScript"],
        "backend_technologies": ["REST APIs", "Object-Oriented Programming", "System Design"],
        "database_technologies": ["SQL", "Database Design"],
        "tools": ["Git", "GitHub", "VS Code", "Testing frameworks"],
        "skill_details": {
            "Data Structures": {
                "why": "Essential for writing efficient algorithms and solving computational performance bottlenecks.",
                "learn": "Arrays, linked lists, trees, binary search trees, hash tables, stacks, and queues.",
                "practice": "Implement binary tree traversals and logarithmic search algorithms.",
                "resume_rule": "Add to resume only after solving non-trivial algorithmic problems and explaining time/space complexities."
            },
            "SQL": {
                "why": "Required across software systems to model relationships and reliably persist application data.",
                "learn": "Relational schema design, normalization, multi-table joins, and transaction boundaries.",
                "practice": "Write complex join queries and schema migrations for an enterprise application.",
                "resume_rule": "Add to resume only after designing database schemas and multi-table queries."
            }
        },
        "default_stage_plan": []
    }
}

# Merge Expanded Role Families (Milestone 5+)
try:
    from services.career_track.role_families_catalog import (
        EXPANDED_ROLE_BENCHMARKS,
        EXPANDED_ROLE_ALIAS_MAP
    )
    for _rk, _rb in EXPANDED_ROLE_BENCHMARKS.items():
        if _rk not in ROLE_BENCHMARKS:
            ROLE_BENCHMARKS[_rk] = _rb
    for _ak, _ck in EXPANDED_ROLE_ALIAS_MAP.items():
        if _ak not in ROLE_ALIAS_MAP:
            ROLE_ALIAS_MAP[_ak] = _ck
except Exception:
    pass


ROLE_ALIAS_MAP: Dict[str, str] = {
    "data science": "data scientist",
    "data scientist": "data scientist",
    "machine learning engineer": "machine learning engineer",
    "machine learning": "machine learning engineer",
    "ml engineer": "machine learning engineer",
    "mlops engineer": "machine learning engineer",
    "ai/ml engineer": "ai engineer",
    "ai engineer": "ai engineer",
    "generative ai engineer": "ai engineer",
    "genai engineer": "ai engineer",
    "data analyst": "data analyst",
    "bi analyst": "data analyst",
    "data engineer": "data engineer",
    "big data engineer": "data engineer",
    "frontend developer": "frontend developer",
    "front end developer": "frontend developer",
    "frontend engineer": "frontend developer",
    "front-end developer": "frontend developer",
    "react developer": "frontend developer",
    "web developer": "frontend developer",
    "backend developer": "backend developer",
    "backend engineer": "backend developer",
    "back end developer": "backend developer",
    "back-end developer": "backend developer",
    "python developer": "backend developer",
    "python backend developer": "backend developer",
    "mobile app developer": "mobile app developer",
    "mobile developer": "mobile app developer",
    "ios developer": "mobile app developer",
    "android developer": "mobile app developer",
    "devops engineer": "devops engineer",
    "devops": "devops engineer",
    "cloud engineer": "cloud engineer",
    "cloud architect": "cloud engineer",
    "cybersecurity analyst": "cybersecurity analyst",
    "security analyst": "cybersecurity analyst",
    "security engineer": "cybersecurity analyst",
    "qa engineer": "qa engineer",
    "software test engineer": "qa engineer",
    "sdet": "qa engineer",
    "database administrator": "database administrator",
    "dba": "database administrator",
    "database developer": "database administrator",
    "ui ux designer": "ui ux designer",
    "ui/ux designer": "ui ux designer",
    "ux designer": "ui ux designer",
    "business analyst": "business analyst",
    "systems analyst": "business analyst",
    "product manager": "product manager",
    "technical product manager": "product manager",
    "embedded engineer": "embedded engineer",
    "firmware engineer": "embedded engineer",
    "iot engineer": "embedded engineer",
    "network engineer": "network engineer",
    "network administrator": "network engineer",
    "full stack developer": "full stack developer",
    "fullstack developer": "full stack developer",
    "full stack engineer": "full stack developer",
    "fullstack engineer": "full stack developer",
    "software engineer": "software engineer",
    "software developer": "software engineer"
}

# Re-merge expanded aliases to ensure comprehensive coverage
try:
    for _ak, _ck in EXPANDED_ROLE_ALIAS_MAP.items():
        ROLE_ALIAS_MAP[_ak] = _ck
except Exception:
    pass


def get_role_benchmark(role_name: str) -> Dict[str, Any]:
    """
    Retrieve benchmark definition for target role with intelligent alias matching and safe fallback.
    Normalizes case and whitespace.
    """
    cleaned = (role_name or "").strip().lower()

    # 1. Direct match in role benchmarks
    if cleaned in ROLE_BENCHMARKS:
        return ROLE_BENCHMARKS[cleaned]

    # 2. Match via alias map
    if cleaned in ROLE_ALIAS_MAP:
        target_key = ROLE_ALIAS_MAP[cleaned]
        if target_key in ROLE_BENCHMARKS:
            return ROLE_BENCHMARKS[target_key]

    # 3. Partial keyword matching against alias map
    for alias_key, canon_key in ROLE_ALIAS_MAP.items():
        if alias_key in cleaned or cleaned in alias_key:
            if canon_key in ROLE_BENCHMARKS:
                return ROLE_BENCHMARKS[canon_key]

    # 4. Keyword tokens for major role families
    token_role_map = [
        (["mobile", "ios", "android", "flutter", "react native"], "mobile app developer"),
        (["cyber", "security", "infosec", "soc"], "cybersecurity analyst"),
        (["devops", "sre", "reliability"], "devops engineer"),
        (["cloud", "aws", "azure", "gcp"], "cloud engineer"),
        (["qa", "test", "sdet", "quality assurance"], "qa engineer"),
        (["dba", "database admin", "database dev"], "database administrator"),
        (["data engineer", "big data", "etl", "data platform"], "data engineer"),
        (["data analyst", "bi analyst", "business intelligence"], "data analyst"),
        (["mlops", "machine learning", "ml engineer"], "machine learning engineer"),
        (["generative ai", "genai", "prompt engineer", "llm", "ai engineer"], "ai engineer"),
        (["designer", "ui/ux", "ux", "ui designer"], "ui ux designer"),
        (["business analyst", "systems analyst"], "business analyst"),
        (["product manager", "product owner"], "product manager"),
        (["embedded", "firmware", "iot", "microcontroller"], "embedded engineer"),
        (["network", "telecom", "cisco"], "network engineer"),
        (["data", "deep learning"], "data scientist"),
        (["frontend", "front-end", "react", "ui", "web"], "frontend developer"),
        (["backend", "back-end", "server", "api"], "backend developer"),
        (["full stack", "fullstack"], "full stack developer"),
    ]

    for tokens, target_key in token_role_map:
        if any(tok in cleaned for tok in tokens) and target_key in ROLE_BENCHMARKS:
            return ROLE_BENCHMARKS[target_key]

    # 5. Default fallback: Software Engineer
    return ROLE_BENCHMARKS.get("software engineer", ROLE_BENCHMARKS["full stack developer"])


