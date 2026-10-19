"""
Comprehensive Role Families Catalog for ResumeAI Career Intelligence (Milestone 5+).
Provides 20 standardized role families with structured requirement profiles:
1. Software Engineer / Developer
2. Full Stack Developer
3. Frontend Developer
4. Backend Developer
5. Mobile App Developer
6. Data Analyst
7. Data Scientist
8. Machine Learning Engineer
9. AI / Generative AI Engineer
10. Data Engineer
11. DevOps Engineer
12. Cloud Engineer
13. Cybersecurity Analyst
14. QA / Software Test Engineer
15. Database Developer / DBA
16. UI/UX Designer
17. Business Analyst
18. Product / Technical Product Manager
19. Embedded / IoT Engineer
20. Network Engineer
"""

from typing import Dict, Any, List

EXPANDED_ROLE_BENCHMARKS: Dict[str, Dict[str, Any]] = {
    # -------------------------------------------------------------------------
    # 5. Mobile App Developer
    # -------------------------------------------------------------------------
    "mobile app developer": {
        "title": "Mobile App Developer",
        "role_family": "Mobile Development",
        "description": "Architects, develops, and deploys high-performance native or cross-platform mobile applications for iOS and Android.",
        "core_foundations": ["JavaScript", "Dart", "Swift", "Kotlin", "Git"],
        "technical_skills": ["React Native", "Flutter", "iOS Development", "Android Development", "Mobile State Management"],
        "frontend_technologies": ["React Native", "Flutter", "Responsive Mobile Layouts", "Mobile UI Navigation"],
        "backend_technologies": ["REST APIs", "GraphQL", "Firebase", "Offline Sync"],
        "database_technologies": ["SQLite", "Room", "CoreData", "Realm"],
        "tools": ["Xcode", "Android Studio", "Git", "GitHub", "Postman"],
        "knowledge_areas": ["Mobile App Lifecycle", "Offline-first Architecture", "Push Notifications", "App Store Guidelines"],
        "problem_solving": ["Memory Management", "Battery Drain Optimization", "Network Caching"],
        "professional_skills": ["Cross-functional Collaboration", "User-centric Design", "Code Review"],
        "interview_areas": ["Mobile Component Lifecycle", "State Management Patterns", "Async Network Handling"],
        "learning_topics": ["topic-javascript-async", "topic-rest-apis", "topic-react-components"],
        "practice_topics": ["prac-javascript-async", "prac-rest-apis", "prac-react-components"],
        "assessment_topics": ["quiz-javascript-async", "quiz-rest-apis", "quiz-react-components"],
        "skill_details": {
            "React Native": {
                "why": "Enables cross-platform iOS and Android mobile development using familiar React paradigms.",
                "learn": "Native bridges, Flexbox layout, React Navigation, AsyncStorage, and native modules.",
                "practice": "Build an offline-capable mobile task manager with push notification support.",
                "resume_rule": "Add only after deploying a functioning APK/IPA or open-source mobile demo."
            },
            "Flutter": {
                "why": "High-performance multi-platform UI framework with compiled native rendering.",
                "learn": "Dart language, Widget hierarchy, State management (Provider/Bloc), Platform channels.",
                "practice": "Create an interactive mobile tracking dashboard with smooth 60fps animations.",
                "resume_rule": "Add only after publishing a Flutter project repository with screenshots and state architecture."
            },
            "REST APIs": {
                "why": "Mobile clients must reliably communicate with backend servers over unstable cellular connections.",
                "learn": "JSON parsing, caching, retry logic, timeout handling, and token authentication.",
                "practice": "Implement an offline-resilient API client with automatic background retry.",
                "resume_rule": "Add only after connecting a mobile UI to authenticated backend endpoints."
            }
        },
        "default_stage_plan": [
            {"stage_number": 1, "title": "Stage 1: Mobile UI & Language Foundations", "what": "Master Dart or modern JavaScript along with mobile layout principles.", "why": "Solid language foundations prevent architectural defects in mobile code.", "learn": ["Async execution", "Mobile layouts", "Platform design principles"], "practice": ["Build multi-screen mobile UI without third-party libraries"], "build": "Clean mobile portfolio UI.", "resume_action": "Highlight mobile layout and language basics.", "completion_condition": "Responsive layout tested on iOS and Android viewports."},
            {"stage_number": 2, "title": "Stage 2: Cross-Platform Component Architecture", "what": "Learn React Native or Flutter state management and navigation.", "why": "Multi-screen mobile apps require deterministic navigation and state propagation.", "learn": ["Navigation routers", "State containers", "Touch gestures"], "practice": ["Implement multi-screen navigation with deep linking"], "build": "Interactive mobile application.", "resume_action": "Add React Native/Flutter to technical competencies.", "completion_condition": "Seamless screen transitions with persistent local state."},
            {"stage_number": 3, "title": "Stage 3: Offline Storage & Local Persistence", "what": "Implement SQLite, Room, or CoreData storage for zero-connectivity access.", "why": "Production mobile applications must handle packet loss and offline mode.", "learn": ["Local caching", "SQLite schemas", "Background sync"], "practice": ["Implement offline-first data cache with sync queues"], "build": "Offline-ready notes or tasks app.", "resume_action": "Detail offline data persistence in project descriptions.", "completion_condition": "App operates smoothly with airplane mode active."},
            {"stage_number": 4, "title": "Stage 4: Remote API Integration & Auth", "what": "Secure mobile networking via JWT bearer tokens and HTTPS endpoints.", "why": "Connect mobile frontends to enterprise backends securely.", "learn": ["Token refresh flow", "Secure storage", "Error interceptors"], "practice": ["Connect mobile app to secure REST API with authentication"], "build": "Authenticated mobile client for cloud services.", "resume_action": "Showcase mobile API consumption and secure credential storage.", "completion_condition": "Session login and token refresh verified."},
            {"stage_number": 5, "title": "Stage 5: Mobile Capstone Deployment", "what": "Build and bundle a production-ready mobile application.", "why": "Provides indisputable evidence of full-cycle mobile engineering capability.", "learn": ["Code signing", "App bundle generation", "CI build automation"], "practice": ["Generate signed APK or TestFlight build"], "build": "Complete end-to-end mobile capstone project.", "resume_action": "Add capstone link and app store/APK download.", "completion_condition": "Deployable build generated with public source code."},
            {"stage_number": 6, "title": "Stage 6: Mobile Resume Alignment", "what": "Articulate mobile performance metrics and architecture decisions on resume.", "why": "Recruiters look for frame-rate optimization and API resilience.", "learn": ["Impact metric formulas", "Action verbs for mobile"], "practice": ["Rewrite mobile bullet points with measurable outcomes"], "build": "Refined mobile-tailored resume draft.", "resume_action": "Highlight app performance and store deployment.", "completion_condition": "Every mobile claim backed by code or live release."},
            {"stage_number": 7, "title": "Stage 7: Mobile Technical Interview Readiness", "what": "Practice mobile lifecycle questions and live coding scenarios.", "why": "Mobile interviews probe memory leaks, lifecycle bugs, and state management.", "learn": ["Android Activity/iOS ViewController lifecycles", "Memory leaks"], "practice": ["Explain lifecycle state restoration under memory pressure"], "build": "Interview cheat sheet of mobile architecture patterns.", "resume_action": "Prepare project walk-through focusing on technical hurdles.", "completion_condition": "Confidently explain mobile lifecycle and offline sync."}
        ]
    },

    # -------------------------------------------------------------------------
    # 6. Data Analyst
    # -------------------------------------------------------------------------
    "data analyst": {
        "title": "Data Analyst",
        "role_family": "Data & Analytics",
        "description": "Translates complex datasets into actionable business intelligence through SQL, statistical analysis, and dashboard visualization.",
        "core_foundations": ["SQL", "Excel", "Python", "Statistics", "Git"],
        "technical_skills": ["SQL Aggregations", "Pandas", "Data Cleaning", "Data Visualization", "BI Dashboarding"],
        "frontend_technologies": ["Tableau", "PowerBI", "Streamlit"],
        "backend_technologies": ["SQL", "ETL Scripts", "Python Scripts"],
        "data_technologies": ["Pandas", "NumPy", "Matplotlib", "Seaborn", "Cohort Analysis"],
        "database_technologies": ["PostgreSQL", "MySQL", "Snowflake", "BigQuery"],
        "tools": ["Excel", "Tableau", "PowerBI", "Jupyter", "Git"],
        "knowledge_areas": ["Exploratory Data Analysis", "A/B Test Evaluation", "KPI Metric Frameworks", "Dimensional Modeling"],
        "problem_solving": ["Anomaly Detection", "Trend Forecasting", "Data Quality Validation"],
        "professional_skills": ["Executive Storytelling", "Stakeholder Communication", "Business Translation"],
        "interview_areas": ["Complex SQL Joins & Window Functions", "Metric Decomposition", "Business Case Studies"],
        "learning_topics": ["topic-sql-joins", "topic-pandas-dataframes", "topic-bayes-theorem", "topic-percentages"],
        "practice_topics": ["prac-sql-joins", "prac-pandas-dataframes", "prac-percentages"],
        "assessment_topics": ["quiz-sql-joins", "quiz-pandas-dataframes", "quiz-percentages"],
        "skill_details": {
            "SQL": {
                "why": "Primary tool for querying enterprise data warehouses and calculating core business KPIs.",
                "learn": "Window functions (ROW_NUMBER, RANK, LEAD/LAG), CTEs, multi-table joins, aggregations.",
                "practice": "Write complex SQL queries calculating monthly customer retention and churn rates.",
                "resume_rule": "Add to resume only after writing complex multi-CTE queries on realistic business datasets."
            },
            "Pandas": {
                "why": "Standard data wrangling library in Python for automated data cleaning and reshaping.",
                "learn": "Groupby, pivots, handling missing values, datetime manipulation, and merging datasets.",
                "practice": "Clean a messy sales dataset and output structured summary metrics.",
                "resume_rule": "Add to resume only after writing reproducible data transformation notebooks."
            },
            "Data Visualization": {
                "why": "Critical for communicating analytical discoveries clearly to non-technical stakeholders.",
                "learn": "Chart selection principles, dashboard layout, color theory for data, interactive filters.",
                "practice": "Build an interactive sales or retention dashboard in Tableau, PowerBI, or Streamlit.",
                "resume_rule": "Add to resume only after creating interactive dashboards with documented business insights."
            }
        },
        "default_stage_plan": [
            {"stage_number": 1, "title": "Stage 1: Advanced SQL & Relational Modeling", "what": "Master complex SQL joins, aggregations, window functions, and CTEs.", "why": "SQL is the foundational language of business data analysis.", "learn": ["Window functions", "Subqueries & CTEs", "Date/Time math", "Grouping sets"], "practice": ["Solve 15 business SQL query scenarios"], "build": "SQL analytics script repository.", "resume_action": "Highlight SQL mastery and analytical queries.", "completion_condition": "Able to calculate retention and rolling averages with pure SQL."},
            {"stage_number": 2, "title": "Stage 2: Python Data Wrangling with Pandas", "what": "Automate exploratory data analysis, data cleaning, and statistical summarization.", "why": "Python handles complex data reshaping that SQL cannot easily perform.", "learn": ["DataFrames", "Missing data imputation", "Aggregation pivots"], "practice": ["Wrangle raw multi-source CSV/JSON files into a unified dataset"], "build": "Automated data cleaning notebook.", "resume_action": "Add Python (Pandas/NumPy) to technical skills.", "completion_condition": "Reproducible notebook that cleans and validates raw data."},
            {"stage_number": 3, "title": "Stage 3: Business Statistics & Hypothesis Testing", "what": "Apply statistical distributions, confidence intervals, and p-values to metrics.", "why": "Prevents mistaking random noise for genuine business performance shifts.", "learn": ["Normal distribution", "A/B testing", "Statistical significance"], "practice": ["Analyze an A/B test experiment with hypothesis tests"], "build": "A/B test evaluation case study.", "resume_action": "Detail statistical validation in project bullet points.", "completion_condition": "Correctly compute and interpret p-values and effect sizes."},
            {"stage_number": 4, "title": "Stage 4: BI Dashboarding & Data Storytelling", "what": "Design interactive executive dashboards with KPIs, filters, and drill-downs.", "why": "Stakeholders consume insights via intuitive visual dashboards.", "learn": ["Dashboard UX", "KPI hierarchies", "Drill-down design"], "practice": ["Build interactive executive dashboard in Tableau/PowerBI/Streamlit"], "build": "Public interactive portfolio dashboard.", "resume_action": "Include dashboard portfolio URL on resume.", "completion_condition": "Interactive dashboard answering at least 3 business questions."},
            {"stage_number": 5, "title": "Stage 5: Analytics Capstone Project", "what": "Deliver an end-to-end analytical report from raw data to business recommendations.", "why": "Demonstrates independent analytical thinking and commercial acumen.", "learn": ["Executive briefing", "Insight presentation", "Data documentation"], "practice": ["Synthesize multi-dimensional business analysis into a 2-page brief"], "build": "Comprehensive analytical project case study on GitHub.", "resume_action": "Feature capstone project with clear ROI or decision impact.", "completion_condition": "Complete case study with problem statement, charts, and actionable findings."},
            {"stage_number": 6, "title": "Stage 6: Resume Quantification & Impact Alignment", "what": "Quantify resume accomplishments with business impact metrics.", "why": "Analytics recruiters demand candidates who communicate in business outcomes.", "learn": ["Metric framing", "Before-and-after formulas"], "practice": ["Revise resume bullets with quantified impact percentages"], "build": "ATS-optimized data analyst resume draft.", "resume_action": "Incorporate SQL, Pandas, and BI tools with verified evidence.", "completion_condition": "Every bullet demonstrates analytical rigor and quantified outcome."},
            {"stage_number": 7, "title": "Stage 7: Technical & Case Interview Preparation", "what": "Practice live SQL coding, business sense questions, and chart interpretation.", "why": "Analytics interviews heavily emphasize live SQL tests and scenario analysis.", "learn": ["Live SQL query execution", "Business case frameworks"], "practice": ["Complete 5 live timed SQL challenges"], "build": "Interview preparation portfolio.", "resume_action": "Prepare 2-minute walkthrough of your capstone insights.", "completion_condition": "Consistently pass live SQL technical screen prompts."}
        ]
    },

    # -------------------------------------------------------------------------
    # 8. Machine Learning Engineer
    # -------------------------------------------------------------------------
    "machine learning engineer": {
        "title": "Machine Learning Engineer",
        "role_family": "AI & Machine Learning",
        "description": "Designs, trains, optimizes, and productionizes machine learning models and end-to-end inference pipelines.",
        "core_foundations": ["Python", "Linear Algebra", "Calculus", "Data Structures", "Git"],
        "technical_skills": ["Machine Learning", "Deep Learning", "Model Evaluation", "Feature Engineering", "MLOps"],
        "frontend_technologies": ["Streamlit", "Gradio"],
        "backend_technologies": ["FastAPI", "Docker", "Triton", "TorchServe"],
        "data_technologies": ["Scikit-Learn", "PyTorch", "TensorFlow", "Pandas", "NumPy"],
        "database_technologies": ["Vector Databases (Chroma, Pinecone)", "PostgreSQL", "Feature Stores"],
        "tools": ["Git", "Docker", "MLflow", "Weights & Biases", "Jupyter"],
        "knowledge_areas": ["Model Drift", "Hyperparameter Tuning", "Loss Landscapes", "Distributed Training"],
        "problem_solving": ["Overfitting Remediation", "Inference Latency Optimization", "Data Leakage Prevention"],
        "professional_skills": ["Model Governance", "Experiment Tracking", "Technical Documentation"],
        "interview_areas": ["Gradient Descent Mechanics", "Precision vs Recall Tradeoffs", "ML System Design"],
        "learning_topics": ["topic-linear-regression", "topic-logistic-regression", "topic-matrices", "topic-bayes-theorem"],
        "practice_topics": ["prac-linear-regression", "prac-logistic-regression", "prac-matrices"],
        "assessment_topics": ["quiz-linear-regression", "quiz-logistic-regression", "quiz-matrices"],
        "skill_details": {
            "Machine Learning": {
                "why": "Core competence for training predictive classifiers, regressors, and embedding representations.",
                "learn": "Supervised/unsupervised algorithms, cross-validation, regularization (L1/L2), loss functions.",
                "practice": "Train and regularize a predictive pipeline to prevent overfitting on noisy data.",
                "resume_rule": "Add to resume only after documenting baseline vs optimized model performance metrics."
            },
            "Model Evaluation": {
                "why": "Selecting the wrong evaluation metric leads to catastrophic failure in production AI systems.",
                "learn": "ROC-AUC, PR-AUC, F1-Score, Confusion Matrix, Brier score, and calibration curves.",
                "practice": "Evaluate an imbalanced classification problem using Precision-Recall curves.",
                "resume_rule": "Add to resume only after validating model performance against class-imbalanced data."
            },
            "MLOps": {
                "why": "Bridges the gap between research notebooks and reliable, monitored production deployments.",
                "learn": "Containerization (Docker), model serving (FastAPI), artifact registries, model monitoring.",
                "practice": "Deploy a containerized model inference API with latency monitoring.",
                "resume_rule": "Add to resume only after deploying a containerized model inference service."
            }
        },
        "default_stage_plan": [
            {"stage_number": 1, "title": "Stage 1: Mathematical & Algorithmic Foundations", "what": "Solidify matrix algebra, calculus, gradients, and probability.", "why": "Machine learning algorithms optimize mathematical loss functions over vectors.", "learn": ["Matrix transformations", "Partial derivatives", "Conditional probability"], "practice": ["Implement linear regression from scratch with gradient descent"], "build": "Math-from-scratch ML algorithm notebook.", "resume_action": "Highlight foundational ML mathematics and clean implementation.", "completion_condition": "Custom gradient descent converges to analytical solution."},
            {"stage_number": 2, "title": "Stage 2: Core Supervised Learning & Validation", "what": "Master regression, classification, regularization, and robust validation.", "why": "Industry ML requires rigorous cross-validation without data leakage.", "learn": ["Ridge & Lasso", "Logistic Regression", "K-Fold cross validation"], "practice": ["Build classification pipeline with leakage-free feature scaling"], "build": "Benchmarked Scikit-Learn pipeline.", "resume_action": "List Scikit-Learn and validated model evaluation metrics.", "completion_condition": "Pipeline achieves validated ROC-AUC with no data leakage."},
            {"stage_number": 3, "title": "Stage 3: Deep Learning & Neural Architectures", "what": "Train neural networks using PyTorch, backpropagation, and modern optimizers.", "why": "Complex unstructured data requires deep neural representations.", "learn": ["PyTorch tensors", "Autograd", "Adam optimizer", "Dropouts & BatchNorm"], "practice": ["Train a multi-layer neural network on image or text data"], "build": "PyTorch deep learning model.", "resume_action": "Add PyTorch and neural architecture engineering to skills.", "completion_condition": "Model converges with training and validation loss monitored."},
            {"stage_number": 4, "title": "Stage 4: Model Serving & Production API", "what": "Package trained weights into a low-latency REST or gRPC inference service.", "why": "A model has zero business utility until applications can call it.", "learn": ["FastAPI", "Model serialization (ONNX/TorchScript)", "Batching"], "practice": ["Build model inference microservice with response validation"], "build": "Dockerized inference API service.", "resume_action": "Showcase model serving and containerization in project descriptions.", "completion_condition": "API responds to inference requests in under 100ms."},
            {"stage_number": 5, "title": "Stage 5: End-to-End MLOps Capstone", "what": "Deploy an end-to-end pipeline with experiment tracking and automated retraining.", "why": "Demonstrates capability to maintain machine learning systems over time.", "learn": ["MLflow/W&B", "Docker compose", "Model drift monitoring"], "practice": ["Track model metrics and artifacts across multiple training runs"], "build": "Production MLOps pipeline repository.", "resume_action": "Feature capstone highlighting MLOps lifecycle and latency SLA.", "completion_condition": "Live service with automated experiment logging and Docker container."},
            {"stage_number": 6, "title": "Stage 6: Resume Alignment with Engineering Outcomes", "what": "Reflect model latency, throughput, and accuracy metrics on your resume.", "why": "Recruiters seek engineering metrics (latency, memory, F1) over vague claims.", "learn": ["ML engineering bullet formulas", "Technical outcome articulation"], "practice": ["Rewrite 3 ML bullets to highlight measurable improvements"], "build": "Polished ML Engineer resume draft.", "resume_action": "Align skills with verified project repositories.", "completion_condition": "All model claims backed by reproducible GitHub experiments."},
            {"stage_number": 7, "title": "Stage 7: ML System Design & Interview Readiness", "what": "Practice designing large-scale ML systems and explaining architectural tradeoffs.", "why": "Senior ML interviews focus heavily on system design and failure modes.", "learn": ["Offline vs online training", "Feature stores", "Embedding search"], "practice": ["Walk through an end-to-end recommendation or search system design"], "build": "ML system design architecture diagram.", "resume_action": "Prepare technical presentation of capstone architecture.", "completion_condition": "Clearly explain model tradeoffs, drift mitigation, and scaling."}
        ]
    },

    # -------------------------------------------------------------------------
    # 9. AI / Generative AI Engineer
    # -------------------------------------------------------------------------
    "ai engineer": {
        "title": "AI / Generative AI Engineer",
        "role_family": "AI & Machine Learning",
        "description": "Builds intelligent software systems leveraging Large Language Models (LLMs), RAG pipelines, fine-tuning, and agentic workflows.",
        "core_foundations": ["Python", "REST APIs", "Data Structures", "Git"],
        "technical_skills": ["LLM Application Development", "Retrieval-Augmented Generation (RAG)", "Prompt Engineering", "Vector Embeddings", "AI Agents"],
        "frontend_technologies": ["Streamlit", "Gradio", "React"],
        "backend_technologies": ["FastAPI", "Python", "LangChain", "LlamaIndex"],
        "data_technologies": ["Vector Embeddings", "Chunking Strategies", "Semantic Search"],
        "database_technologies": ["Chroma", "Pinecone", "Qdrant", "PostgreSQL (pgvector)"],
        "tools": ["Git", "Docker", "Hugging Face", "OpenAI APIs", "LangSmith"],
        "knowledge_areas": ["Hallucination Mitigation", "Context Window Management", "Evaluation Frameworks (Ragas)"],
        "problem_solving": ["Chunk Retrieval Precision", "Token Cost Optimization", "Latency Reduction"],
        "professional_skills": ["AI Ethics & Safety", "Clear Documentation", "Iterative Experimentation"],
        "interview_areas": ["RAG Architecture", "Embedding Distance Metrics", "Agent Loops & Tool Use"],
        "learning_topics": ["topic-python-oop", "topic-rest-apis", "topic-matrices"],
        "practice_topics": ["prac-python-oop", "prac-rest-apis", "prac-matrices"],
        "assessment_topics": ["quiz-python-oop", "quiz-rest-apis", "quiz-matrices"],
        "skill_details": {
            "RAG Pipelines": {
                "why": "Grounds LLM responses in proprietary enterprise knowledge to eliminate hallucinations.",
                "learn": "Document chunking, dense vector embeddings, vector similarity search, re-ranking, synthesis.",
                "practice": "Build a document Q&A assistant using semantic search over PDF documentation.",
                "resume_rule": "Add to resume only after building and benchmarking a working RAG application."
            },
            "Prompt Engineering": {
                "why": "Directs model reasoning deterministically using few-shot examples, system prompts, and structured output schemas.",
                "learn": "Chain-of-thought, zero-shot/few-shot prompts, JSON schema enforcement, defensive prompting.",
                "practice": "Design structured prompts that reliably return validated Pydantic models from LLMs.",
                "resume_rule": "Add to resume only after implementing structured schema validation over model outputs."
            },
            "Vector Embeddings": {
                "why": "Mathematical representations of text semantics enabling similarity search and clustering.",
                "learn": "Cosine similarity, dot product, embedding models, index indexing (HNSW), pgvector.",
                "practice": "Implement a semantic search engine using local sentence-transformer embeddings.",
                "resume_rule": "Add to resume only after deploying an indexed vector search workflow."
            }
        },
        "default_stage_plan": [
            {"stage_number": 1, "title": "Stage 1: Python & LLM API Foundations", "what": "Master asynchronous Python, tokenization, and structured API interactions.", "why": "AI applications require robust error handling and token rate-limit management.", "learn": ["Async Python", "Token calculations", "API error handling"], "practice": ["Build an automated summarization script with token budgets"], "build": "API client for foundation models.", "resume_action": "Highlight Python and LLM API integration.", "completion_condition": "Reliably parse and validate structured model responses."},
            {"stage_number": 2, "title": "Stage 2: Embeddings & Vector Search", "what": "Learn vector representations, similarity metrics, and vector stores.", "why": "Semantic search forms the retrieval backbone of modern AI systems.", "learn": ["Embedding spaces", "Cosine similarity", "Vector database indices"], "practice": ["Implement semantic similarity search over a document collection"], "build": "Semantic document search engine.", "resume_action": "Add Vector Databases and Semantic Search to competencies.", "completion_condition": "Top-K retrieval returns relevant documents with cosine ranking."},
            {"stage_number": 3, "title": "Stage 3: Advanced RAG Architecture", "what": "Build production RAG pipelines with chunking, metadata filters, and re-ranking.", "why": "Naive RAG fails in production due to irrelevant context and lost needles.", "learn": ["Hierarchical chunking", "Hybrid search (BM25 + Dense)", "Re-ranking"], "practice": ["Build enterprise knowledge retrieval assistant with citations"], "build": "Production RAG assistant application.", "resume_action": "Showcase RAG engineering and hallucination reduction on resume.", "completion_condition": "Assistant answers domain queries with accurate source citations."},
            {"stage_number": 4, "title": "Stage 4: Autonomous Agents & Tool Use", "what": "Implement tool-calling agents with planning, memory, and validation loops.", "why": "Next-generation AI performs multi-step actions across databases and APIs.", "learn": ["Function calling", "ReAct framework", "Guardrails & validators"], "practice": ["Build an agent that queries a database and generates an email summary"], "build": "Multi-tool autonomous agent workflow.", "resume_action": "Detail agentic workflows and tool-calling integration in projects.", "completion_condition": "Agent reliably selects tools and recovers from API errors."},
            {"stage_number": 5, "title": "Stage 5: GenAI Capstone Deployment", "what": "Deploy an end-to-end AI application with streaming responses and user accounts.", "why": "Provides concrete proof of full-stack AI engineering competence.", "learn": ["Server-Sent Events (SSE) streaming", "Dockerization", "Cost monitoring"], "practice": ["Deploy full-stack AI application with real-time streaming"], "build": "Complete deployed GenAI capstone application.", "resume_action": "Add live project demo link and GitHub repository.", "completion_condition": "Application handles live streaming queries with low latency."},
            {"stage_number": 6, "title": "Stage 6: Resume Alignment with AI Outcomes", "what": "Incorporate token latency, cost reduction, and accuracy metrics into resume.", "why": "Demonstrates commercial awareness of LLM operational costs and quality.", "learn": ["AI bullet point formulas", "Quantifying retrieval accuracy"], "practice": ["Rewrite project bullets highlighting precision and cost savings"], "build": "Refined AI Engineer resume draft.", "resume_action": "Highlight RAG, Vector Search, and LLM orchestration with code proof.", "completion_condition": "All claims backed by reproducible GitHub repositories."},
            {"stage_number": 7, "title": "Stage 7: AI Technical Interview Preparation", "what": "Prepare for technical interviews on LLM architectures, fine-tuning vs RAG, and eval.", "why": "AI engineering interviews test understanding of limitations and failure modes.", "learn": ["RAG vs Fine-tuning decision matrix", "Ragas evaluation metrics"], "practice": ["Explain how to troubleshoot low RAG retrieval precision"], "build": "AI architecture cheat sheet and case walk-through.", "resume_action": "Prepare walk-through of your capstone retrieval pipeline.", "completion_condition": "Confidently explain RAG architecture, context limits, and safety."}
        ]
    },

    # -------------------------------------------------------------------------
    # 10. Data Engineer
    # -------------------------------------------------------------------------
    "data engineer": {
        "title": "Data Engineer",
        "role_family": "Data & Analytics",
        "description": "Designs, constructs, and maintains scalable data pipelines, data warehouses, and distributed processing infrastructure.",
        "core_foundations": ["Python", "SQL", "Linux", "Data Structures", "Git"],
        "technical_skills": ["ETL / ELT Pipelines", "Data Warehousing", "Distributed Processing", "Data Modeling", "Workflow Orchestration"],
        "frontend_technologies": [],
        "backend_technologies": ["Python", "Apache Spark", "Airflow", "Kafka"],
        "data_technologies": ["PySpark", "Parquet", "Delta Lake", "dbt"],
        "database_technologies": ["PostgreSQL", "Snowflake", "BigQuery", "Amazon Redshift"],
        "tools": ["Git", "Docker", "Airflow", "Kafka", "Linux"],
        "knowledge_areas": ["Star Schema", "Slowly Changing Dimensions", "Idempotent Pipeline Execution", "Data Partitioning"],
        "problem_solving": ["Pipeline Failure Recovery", "Query Performance Optimization", "Backfilling Data"],
        "professional_skills": ["SLA Management", "Data Quality Assurance", "Cross-team Support"],
        "interview_areas": ["Distributed Joins (Broadcast vs Shuffle)", "Schema Design", "Pipeline Idempotency"],
        "learning_topics": ["topic-sql-joins", "topic-acid-transactions", "topic-python-oop"],
        "practice_topics": ["prac-sql-joins", "prac-acid-transactions", "prac-python-oop"],
        "assessment_topics": ["quiz-sql-joins", "quiz-acid-transactions", "quiz-python-oop"],
        "skill_details": {
            "ETL Pipelines": {
                "why": "Extracts, transforms, and loads high-volume raw data into analytical repositories reliably.",
                "learn": "Batch vs streaming, idempotent updates, data validation, schema evolution, and retry policies.",
                "practice": "Build an automated Python ETL script extracting API data and loading clean warehouse tables.",
                "resume_rule": "Add to resume only after writing automated, tested pipeline code with error handling."
            },
            "Data Modeling": {
                "why": "Ensures warehouse tables are structured for high query performance and reporting clarity.",
                "learn": "Fact and dimension tables, star schema, snowflake schema, surrogate keys, indexing.",
                "practice": "Design a dimensional star schema for an e-commerce order and fulfillment system.",
                "resume_rule": "Add to resume only after designing normalized or dimensional database schemas."
            },
            "Apache Spark": {
                "why": "Industry standard distributed compute engine for big data transformations.",
                "learn": "RDDs, DataFrames, transformations vs actions, partitioning, shuffle operations, and caching.",
                "practice": "Process a multi-gigabyte dataset using PySpark with optimal partitioning.",
                "resume_rule": "Add to resume only after writing distributed PySpark transformation jobs."
            }
        },
        "default_stage_plan": [
            {"stage_number": 1, "title": "Stage 1: Advanced SQL & Data Modeling", "what": "Master analytical SQL, window functions, and dimensional modeling (Star Schema).", "why": "Reliable data engineering starts with solid relational modeling and query design.", "learn": ["Star schema", "Fact vs dimension tables", "Complex joins & aggregations"], "practice": ["Design warehouse schema and write transformation queries"], "build": "Analytical data warehouse schema design.", "resume_action": "Highlight SQL and dimensional modeling on resume.", "completion_condition": "Schema correctly implements surrogate keys and clean dimensions."},
            {"stage_number": 2, "title": "Stage 2: Python ETL Pipeline Engineering", "what": "Build automated, modular, and idempotent Python ETL extraction pipelines.", "why": "Pipelines must handle unexpected schema changes and network interruptions.", "learn": ["Idempotent batching", "Data validation", "Logging & error alerts"], "practice": ["Build an automated API extraction and clean load pipeline"], "build": "Automated data ingestion pipeline.", "resume_action": "Add Python ETL pipeline development to skills.", "completion_condition": "Pipeline re-runs safely without duplicate row insertion."},
            {"stage_number": 3, "title": "Stage 3: Workflow Orchestration with Airflow", "what": "Orchestrate multi-step dependent data tasks using Apache Airflow DAGs.", "why": "Enterprise data warehouses require scheduled, monitored task execution.", "learn": ["DAG definition", "Task operators", "Backfills & retries"], "practice": ["Create a multi-task Airflow DAG with failure alerts"], "build": "Production Airflow DAG orchestration repository.", "resume_action": "Feature workflow orchestration and DAG design in projects.", "completion_condition": "DAG successfully triggers, executes dependencies, and alerts on failure."},
            {"stage_number": 4, "title": "Stage 4: Distributed Processing with Spark", "what": "Process large-scale datasets using PySpark and optimized columnar formats.", "why": "Big data volumes exceed single-machine memory capacities.", "learn": ["PySpark DataFrames", "Parquet/Delta formats", "Partitioning & shuffles"], "practice": ["Optimize PySpark job to eliminate unnecessary data shuffles"], "build": "Distributed data transformation job.", "resume_action": "Highlight big data processing and PySpark optimization.", "completion_condition": "PySpark script runs with optimal partition distribution."},
            {"stage_number": 5, "title": "Stage 5: Data Engineering Capstone Pipeline", "what": "Build an end-to-end data pipeline from raw ingestion to reporting warehouse.", "why": "Proves complete end-to-end architectural capability to hiring teams.", "learn": ["dbt data modeling", "Data quality testing", "Cloud data warehouse"], "practice": ["Implement automated data quality tests over warehouse tables"], "build": "Complete end-to-end data pipeline capstone.", "resume_action": "Feature capstone project with architecture diagram on GitHub.", "completion_condition": "Raw data automatically transforms into clean analytical tables."},
            {"stage_number": 6, "title": "Stage 6: Resume Alignment with Data Outcomes", "what": "Quantify pipeline throughput, execution time reduction, and data volume.", "why": "Data engineering recruiters focus on scale, reliability, and uptime.", "learn": ["Throughput metrics", "Before-and-after latency impact"], "practice": ["Rewrite resume bullets focusing on pipeline scale and data quality"], "build": "Polished Data Engineer resume draft.", "resume_action": "Highlight pipeline robustness and zero-loss guarantees.", "completion_condition": "Every bullet point supported by verified pipeline code."},
            {"stage_number": 7, "title": "Stage 7: Data Engineering Interview Readiness", "what": "Practice data modeling whiteboarding, SQL coding, and distributed computing questions.", "why": "Interviews heavily test distributed data joins, skew, and failure modes.", "learn": ["Broadcast vs shuffle joins", "Slowly changing dimensions"], "practice": ["Solve 5 scenario questions on backfilling and pipeline failures"], "build": "Data architecture interview preparation notes.", "resume_action": "Prepare 2-minute walkthrough of capstone pipeline architecture.", "completion_condition": "Clearly explain partition pruning, idempotency, and DAG design."}
        ]
    },

    # -------------------------------------------------------------------------
    # 11. DevOps Engineer
    # -------------------------------------------------------------------------
    "devops engineer": {
        "title": "DevOps Engineer",
        "role_family": "DevOps & Cloud Infrastructure",
        "description": "Automates software delivery, provisions infrastructure as code, and maintains CI/CD pipelines, container orchestration, and system reliability.",
        "core_foundations": ["Linux", "Bash", "Git", "Python", "Networking"],
        "technical_skills": ["Docker", "Kubernetes", "CI/CD Pipelines", "Infrastructure as Code (Terraform)", "Monitoring & Observability"],
        "frontend_technologies": [],
        "backend_technologies": ["Bash", "Python", "Go", "YAML"],
        "database_technologies": ["PostgreSQL management", "Redis clustering"],
        "tools": ["Docker", "Kubernetes", "Terraform", "GitHub Actions", "Prometheus", "Grafana"],
        "knowledge_areas": ["Container Orchestration", "GitOps", "Zero-downtime Deployments", "Secret Management"],
        "problem_solving": ["Build Bottleneck Removal", "Crashloop Debugging", "Automated Failover"],
        "professional_skills": ["Post-mortem Analysis", "Production Incident Response", "Developer Enablement"],
        "interview_areas": ["Docker Multi-stage Builds", "Kubernetes Pod Scheduling", "CI/CD Pipeline Security"],
        "learning_topics": ["topic-osi-tcpip", "topic-git-branching", "topic-deadlocks"],
        "practice_topics": ["prac-osi-tcpip", "prac-git-branching"],
        "assessment_topics": ["quiz-osi-tcpip", "quiz-git-branching"],
        "skill_details": {
            "Docker": {
                "why": "Standard containerization technology packaging code and dependencies into immutable images.",
                "learn": "Dockerfile syntax, multi-stage builds, layer caching, volume mounting, and network bridging.",
                "practice": "Write an optimized multi-stage Dockerfile that reduces image size by 70%.",
                "resume_rule": "Add to resume only after building secure, minimal multi-stage container images."
            },
            "Kubernetes": {
                "why": "De facto industry container orchestration platform for automated scaling and self-healing.",
                "learn": "Pods, Deployments, Services, Ingress, ConfigMaps, Secrets, and rolling updates.",
                "practice": "Deploy a high-availability multi-replica web service with health probes.",
                "resume_rule": "Add to resume only after writing and testing Kubernetes manifests."
            },
            "CI/CD": {
                "why": "Automates testing, linting, building, and deployment of software changes without human error.",
                "learn": "GitHub Actions workflows, build matrices, artifact caching, security scanning, deployment gates.",
                "practice": "Build an automated CI/CD pipeline that tests, builds, and deploys on git push.",
                "resume_rule": "Add to resume only after maintaining working CI/CD pipeline configurations."
            }
        },
        "default_stage_plan": [
            {"stage_number": 1, "title": "Stage 1: Linux Systems & Networking", "what": "Master Linux CLI, process inspection, systemd, SSH, and TCP/IP networking.", "why": "Production servers run on Linux and communicate via layered network protocols.", "learn": ["Bash scripting", "File permissions", "Network diagnostic tools (curl, netstat, dig)"], "practice": ["Write automated Bash administrative and cleanup scripts"], "build": "System automation script library.", "resume_action": "Highlight Linux shell automation and networking proficiency.", "completion_condition": "Bash scripts run reliably with error checking and logging."},
            {"stage_number": 2, "title": "Stage 2: Containerization with Docker", "what": "Containerize backend and frontend applications with minimal, secure Dockerfiles.", "why": "Containers guarantee environment consistency from development to production.", "learn": ["Multi-stage builds", "Layer optimization", "Security best practices"], "practice": ["Create minimal Docker images with non-root user permissions"], "build": "Optimized container build configurations.", "resume_action": "Add Docker containerization to core skills.", "completion_condition": "Docker image builds cleanly with minimal footprint and zero root execution."},
            {"stage_number": 3, "title": "Stage 3: Automated CI/CD Pipelines", "what": "Implement continuous integration and delivery using GitHub Actions.", "why": "Automated pipelines catch bugs early and eliminate manual deployment errors.", "learn": ["Workflow YAML", "Automated testing", "Secret management"], "practice": ["Build pipeline that tests, lints, and builds container images automatically"], "build": "Production CI/CD workflow repository.", "resume_action": "Feature automated CI/CD pipelines in project highlights.", "completion_condition": "Pipeline passes on pull requests and tags images on merge."},
            {"stage_number": 4, "title": "Stage 4: Container Orchestration with Kubernetes", "what": "Deploy and manage resilient services on Kubernetes with self-healing.", "why": "Enterprises run microservices across distributed Kubernetes clusters.", "learn": ["Deployments & Services", "Liveness/Readiness probes", "Rolling updates"], "practice": ["Deploy microservices application with zero-downtime rolling update"], "build": "Kubernetes manifest repository.", "resume_action": "Add Kubernetes orchestration to technical competencies.", "completion_condition": "Service recovers automatically when pods are terminated."},
            {"stage_number": 5, "title": "Stage 5: Infrastructure as Code & Monitoring Capstone", "what": "Provision cloud infrastructure using Terraform and monitor with Prometheus/Grafana.", "why": "Reproducible infrastructure and observability are non-negotiable DevOps benchmarks.", "learn": ["Terraform modules", "Metrics scraping", "Alerting rules"], "practice": ["Provision infrastructure via code and configure dashboard alerts"], "build": "Complete IaC and observability capstone project.", "resume_action": "Highlight Terraform and monitoring in capstone project.", "completion_condition": "Live infrastructure provisioned via Terraform with active monitoring."},
            {"stage_number": 6, "title": "Stage 6: Resume Alignment with Reliability Outcomes", "what": "Quantify deployment frequency, rollback reduction, and build time savings.", "why": "DevOps hiring managers look for velocity improvement and uptime stats.", "learn": ["DORA metrics (Deployment Frequency, Lead Time, MTTR, Change Failure)"], "practice": ["Rewrite resume bullets using DORA metric principles"], "build": "Polished DevOps Engineer resume draft.", "resume_action": "Showcase infrastructure code and CI/CD configs.", "completion_condition": "Every bullet demonstrates measurable operational reliability."},
            {"stage_number": 7, "title": "Stage 7: DevOps & SRE Interview Preparation", "what": "Practice troubleshooting scenarios, Kubernetes debugging, and incident response.", "why": "Interviews simulate live production outages and architectural decisions.", "learn": ["CrashLoopBackOff debugging", "Zero-downtime strategies"], "practice": ["Diagnose a simulated failing pod and fix networking configuration"], "build": "Incident response cheat sheet.", "resume_action": "Prepare 2-minute walkthrough of your CI/CD and cluster architecture.", "completion_condition": "Confidently debug container, DNS, and pipeline failures."}
        ]
    },

    # -------------------------------------------------------------------------
    # 12. Cloud Engineer
    # -------------------------------------------------------------------------
    "cloud engineer": {
        "title": "Cloud Engineer / Solutions Architect",
        "role_family": "DevOps & Cloud Infrastructure",
        "description": "Architects, migrates, and manages scalable, secure, and fault-tolerant cloud infrastructure on AWS, Azure, or GCP.",
        "core_foundations": ["Linux", "Networking", "Git", "Python", "Security"],
        "technical_skills": ["Cloud Architecture (AWS / Azure)", "Compute Services (EC2, Lambda)", "Cloud Networking (VPC, Subnets)", "Cloud Storage (S3, Blob)", "IAM Security"],
        "frontend_technologies": ["CloudFront", "CDN"],
        "backend_technologies": ["Serverless", "Python", "Node.js"],
        "database_technologies": ["Amazon RDS", "DynamoDB", "Aurora"],
        "tools": ["AWS CLI", "Terraform", "CloudFormation", "Docker", "Git"],
        "knowledge_areas": ["Well-Architected Framework", "High Availability & Multi-AZ", "Least Privilege IAM", "Cost Optimization"],
        "problem_solving": ["VPC Routing Configuration", "Cost Anomalies Remediation", "Disaster Recovery"],
        "professional_skills": ["Architecture Documentation", "Cloud Cost Governance", "Compliance Assurance"],
        "interview_areas": ["VPC Subnetting & Gateways", "Stateless vs Stateful Cloud Services", "IAM Policy Structure"],
        "learning_topics": ["topic-osi-tcpip", "topic-rest-apis", "topic-acid-transactions"],
        "practice_topics": ["prac-osi-tcpip", "prac-rest-apis"],
        "assessment_topics": ["quiz-osi-tcpip", "quiz-rest-apis"],
        "skill_details": {
            "Cloud Networking (VPC)": {
                "why": "Isolated virtual networks safeguard enterprise cloud workloads from public internet exposure.",
                "learn": "VPC CIDR blocks, public/private subnets, Internet Gateways, NAT Gateways, Route Tables, Security Groups.",
                "practice": "Architect a dual-tier VPC with private database subnets and a public bastion host.",
                "resume_rule": "Add to resume only after configuring and securing custom VPC architectures."
            },
            "IAM Security": {
                "why": "Governs authentication and authorization for all cloud resources under least-privilege principles.",
                "learn": "Users, groups, roles, policy JSON documents, condition keys, and cross-account access.",
                "practice": "Write strict least-privilege IAM policies restricting S3 bucket access to specific VPC endpoints.",
                "resume_rule": "Add to resume only after writing verified least-privilege IAM policies."
            },
            "Infrastructure as Code": {
                "why": "Enables automated, version-controlled, and reproducible cloud infrastructure provisioning.",
                "learn": "Terraform providers, state files, variables, outputs, modules, and plan/apply workflows.",
                "practice": "Write Terraform modules provisioning a resilient auto-scaling compute cluster.",
                "resume_rule": "Add to resume only after managing cloud resources using version-controlled IaC."
            }
        },
        "default_stage_plan": [
            {"stage_number": 1, "title": "Stage 1: Cloud & Network Fundamentals", "what": "Master IP addressing, CIDR notation, subnets, DNS, and cloud computing models.", "why": "Every secure cloud architecture relies on proper network segmentation.", "learn": ["CIDR calculation", "Public vs Private subnets", "DNS routing"], "practice": ["Design a multi-tier network topology diagram with secure subnets"], "build": "Cloud networking architecture document.", "resume_action": "Highlight network design and cloud architecture fundamentals.", "completion_condition": "Network diagram accurately isolates public and private resources."},
            {"stage_number": 2, "title": "Stage 2: Core Compute, Storage & IAM", "what": "Configure virtual machines, object storage, and strict least-privilege IAM policies.", "why": "Compute, storage, and identity form the three pillars of all cloud solutions.", "learn": ["Virtual server configuration", "Object storage lifecycle", "IAM JSON policies"], "practice": ["Deploy a secure web server backed by private cloud storage"], "build": "Configured cloud compute and storage setup.", "resume_action": "Add AWS/Azure compute, storage, and IAM to skills.", "completion_condition": "Resources communicate using IAM roles with zero hardcoded credentials."},
            {"stage_number": 3, "title": "Stage 3: High Availability & Load Balancing", "what": "Implement multi-AZ load balancers and auto-scaling groups to ensure fault tolerance.", "why": "Cloud services must survive hardware failures without downtime.", "learn": ["Application Load Balancers", "Auto Scaling policies", "Health checks"], "practice": ["Configure an auto-scaling cluster that scales under synthetic CPU load"], "build": "High-availability auto-scaling architecture.", "resume_action": "Showcase high availability and auto-scaling design on resume.", "completion_condition": "Cluster scales out under load and recovers from terminated instances."},
            {"stage_number": 4, "title": "Stage 4: Serverless & Managed Databases", "what": "Build event-driven applications using cloud functions and managed databases.", "why": "Serverless architectures minimize operational overhead and scale automatically.", "learn": ["Function-as-a-Service", "Managed SQL/NoSQL", "Event triggers"], "practice": ["Deploy an event-driven serverless pipeline processing uploaded files"], "build": "Serverless cloud automation workflow.", "resume_action": "Highlight serverless engineering and managed cloud databases.", "completion_condition": "Function triggers automatically on storage upload and writes to database."},
            {"stage_number": 5, "title": "Stage 5: Infrastructure as Code Capstone", "what": "Provision the entire multi-tier cloud environment reproducibly using Terraform.", "why": "Manual console clicks are unacceptable in enterprise cloud operations.", "learn": ["Terraform modules", "Remote state management", "Drift detection"], "practice": ["Provision and destroy complete multi-tier cloud architecture with Terraform"], "build": "Complete Terraform cloud infrastructure repository.", "resume_action": "Feature Terraform capstone project on GitHub with clear documentation.", "completion_condition": "Complete environment provisions cleanly with a single terraform apply."},
            {"stage_number": 6, "title": "Stage 6: Cloud Resume Optimization", "what": "Incorporate cloud certifications, security policies, and cost savings on resume.", "why": "Cloud recruiters look for Well-Architected Framework knowledge and security.", "learn": ["Cloud outcome framing", "Security and cost metrics"], "practice": ["Revise bullet points to highlight security controls and cost reductions"], "build": "ATS-friendly Cloud Engineer resume draft.", "resume_action": "Incorporate IaC repositories and architecture diagrams.", "completion_condition": "Every cloud claim backed by reproducible Terraform code."},
            {"stage_number": 7, "title": "Stage 7: Cloud Architectural Interview Preparation", "what": "Practice whiteboard architecture design, disaster recovery planning, and troubleshooting.", "why": "Interviews focus on trade-offs between cost, performance, and resilience.", "learn": ["Disaster recovery (RPO/RTO)", "Well-Architected pillars"], "practice": ["Design a disaster recovery plan for a high-transaction business"], "build": "Cloud architecture design portfolio.", "resume_action": "Prepare 2-minute walkthrough of your cloud capstone topology.", "completion_condition": "Confidently justify VPC routing, security groups, and scaling choices."}
        ]
    },

    # -------------------------------------------------------------------------
    # 13. Cybersecurity Analyst
    # -------------------------------------------------------------------------
    "cybersecurity analyst": {
        "title": "Cybersecurity Analyst",
        "role_family": "Cybersecurity & Information Protection",
        "description": "Protects organizational information systems by identifying vulnerabilities, analyzing threats, and enforcing defensive security controls.",
        "core_foundations": ["Networking", "Linux", "Python", "Operating Systems", "Git"],
        "technical_skills": ["Threat Analysis", "Vulnerability Assessment", "Network Defense", "SIEM & Log Analysis", "Incident Response"],
        "frontend_technologies": [],
        "backend_technologies": ["Python scripting", "Bash", "PowerShell"],
        "database_technologies": ["Log queries", "Elasticsearch / OpenSearch"],
        "tools": ["Wireshark", "Nmap", "Metasploit", "Snort / Suricata", "Splunk / ELK", "Burp Suite"],
        "knowledge_areas": ["OWASP Top 10", "MITRE ATT&CK Framework", "Zero Trust Architecture", "Cryptographic Protocols (TLS, PKI)"],
        "problem_solving": ["Root Cause Analysis of Breaches", "Malicious Traffic Attribution", "Vulnerability Prioritization"],
        "professional_skills": ["Security Awareness Communication", "Incident Reporting", "Ethical Discretion"],
        "interview_areas": ["Three-way Handshake Attacks", "SQL Injection / XSS Defense", "Incident Response Phases"],
        "learning_topics": ["topic-osi-tcpip", "topic-rest-apis", "topic-deadlocks"],
        "practice_topics": ["prac-osi-tcpip", "prac-rest-apis"],
        "assessment_topics": ["quiz-osi-tcpip", "quiz-rest-apis"],
        "skill_details": {
            "Network Defense": {
                "why": "Network traffic analysis detects intrusions, data exfiltration, and unauthorized access in real time.",
                "learn": "Packet analysis (Wireshark), firewall rule design, IDS/IPS signatures, port scanning with Nmap.",
                "practice": "Analyze a PCAP packet capture file to identify suspicious port scans and brute-force attempts.",
                "resume_rule": "Add to resume only after documenting packet analysis and firewall defense methodologies."
            },
            "Vulnerability Assessment": {
                "why": "Proactively identifies security weaknesses before malicious adversaries can exploit them.",
                "learn": "CVSS scoring, vulnerability scanning, OWASP Top 10 web vulnerabilities, patch management.",
                "practice": "Perform a vulnerability scan on a local testing sandbox and write a remediation report.",
                "resume_rule": "Add to resume only after authoring vulnerability assessment and remediation reports."
            },
            "SIEM & Incident Response": {
                "why": "Centralizes security event telemetry to detect anomalies and coordinate incident containment.",
                "learn": "Log aggregation, correlation rules, alert triage, incident response lifecycle (NIST / SANS).",
                "practice": "Configure log parsing rules to trigger an alert when multiple failed logins occur.",
                "resume_rule": "Add to resume only after writing log correlation rules or incident analysis reports."
            }
        },
        "default_stage_plan": [
            {"stage_number": 1, "title": "Stage 1: Network & Security Foundations", "what": "Deepen TCP/IP packets, routing, DNS, cryptography (symmetric/asymmetric), and TLS.", "why": "Security analysts cannot protect networks they do not thoroughly understand.", "learn": ["Packet structures", "Encryption fundamentals", "Port scanning techniques"], "practice": ["Inspect packet captures with Wireshark to trace DNS and HTTP handshakes"], "build": "Network packet analysis portfolio write-up.", "resume_action": "Highlight network protocol mastery and Wireshark proficiency.", "completion_condition": "Accurately decode network streams and identify abnormal packet flags."},
            {"stage_number": 2, "title": "Stage 2: Systems Hardening & Linux Defense", "what": "Harden Linux/Windows systems, configure firewalls, and audit user permissions.", "why": "Default operating system installations leave critical ports and services exposed.", "learn": ["IPTables / UFW firewalls", "SSH hardening", "File integrity monitoring"], "practice": ["Harden a Linux server according to CIS benchmark standards"], "build": "Hardened server configuration guide.", "resume_action": "Add Linux systems hardening and firewall defense to skills.", "completion_condition": "Automated security audit verifies zero unauthorized services or open ports."},
            {"stage_number": 3, "title": "Stage 3: Application Security & OWASP Top 10", "what": "Understand common web application vulnerabilities (SQLi, XSS, CSRF, SSRF) and mitigations.", "why": "Web applications are the primary target for modern external intrusion attempts.", "learn": ["OWASP Top 10 vulnerabilities", "Input sanitization", "Secure headers"], "practice": ["Demonstrate and document defensive mitigations against SQL injection"], "build": "OWASP defense technical case study.", "resume_action": "Showcase application security and vulnerability defense in projects.", "completion_condition": "Code cleanly prevents injection vulnerabilities via parameterized queries."},
            {"stage_number": 4, "title": "Stage 4: SIEM & Threat Detection", "what": "Ingest, parse, and analyze security telemetry using Splunk or the ELK stack.", "why": "Security operations rely on SIEMs to spot coordinated adversarial patterns.", "learn": ["Log parsing", "Detection rules", "MITRE ATT&CK mapping"], "practice": ["Write SIEM detection rule that alerts on suspicious credential dumping"], "build": "SIEM detection rule repository.", "resume_action": "Highlight SIEM log analysis and MITRE framework mapping.", "completion_condition": "Detection rule triggers alert under simulated attack scenarios."},
            {"stage_number": 5, "title": "Stage 5: Incident Response & Forensics Capstone", "what": "Conduct end-to-end incident investigation from breach alert to post-mortem report.", "why": "Demonstrates mature operational security judgment under simulated crisis.", "learn": ["Forensic evidence gathering", "Containment strategies", "Incident reporting"], "practice": ["Analyze forensic disk/memory image and write formal incident report"], "build": "Comprehensive incident response portfolio report.", "resume_action": "Feature incident response capstone report on your portfolio.", "completion_condition": "Incident report includes timeline, root cause, and preventative action items."},
            {"stage_number": 6, "title": "Stage 6: Cybersecurity Resume Alignment", "what": "Align resume with industry security certifications (Security+, CySA+) and standards.", "why": "Security recruiters evaluate strict adherence to compliance and technical frameworks.", "learn": ["Security outcome articulation", "Framing remediation impact"], "practice": ["Revise bullet points with NIST/MITRE terminology and quantifiable improvements"], "build": "Polished Cybersecurity Analyst resume draft.", "resume_action": "Incorporate security labs, CTF accomplishments, and research write-ups.", "completion_condition": "All claims supported by documented security labs or reports."},
            {"stage_number": 7, "title": "Stage 7: Security Interview Readiness", "what": "Practice scenario questions on active incident triage, threat attribution, and defense.", "why": "Security interviews probe critical thinking during active compromise scenarios.", "learn": ["Incident triage frameworks", "Security communication under pressure"], "practice": ["Walk through the first 30 minutes of responding to a ransomware alert"], "build": "Security scenario playbook.", "resume_action": "Prepare 2-minute walkthrough of your incident response methodology.", "completion_condition": "Confidently explain containment, eradication, and remediation steps."}
        ]
    },

    # -------------------------------------------------------------------------
    # 14. QA / Software Test Engineer
    # -------------------------------------------------------------------------
    "qa engineer": {
        "title": "QA / Software Test Engineer",
        "role_family": "Quality Assurance & Testing",
        "description": "Ensures software quality, reliability, and standards through automated test frameworks, API validation, and systematic regression testing.",
        "core_foundations": ["Python", "JavaScript", "Java", "Git", "SQL"],
        "technical_skills": ["Test Automation", "API Testing", "End-to-End Testing (Selenium, Playwright)", "Unit & Integration Testing (PyTest, Jest)", "Performance Testing"],
        "frontend_technologies": ["Selenium", "Playwright", "Cypress"],
        "backend_technologies": ["PyTest", "Postman / Newman", "RestAssured"],
        "database_technologies": ["SQL test validation", "Mock data seeding"],
        "tools": ["Git", "GitHub Actions", "Postman", "Jira", "Docker"],
        "knowledge_areas": ["Test Pyramid", "Boundary Value Analysis", "Equivalence Partitioning", "Flaky Test Elimination"],
        "problem_solving": ["Race Condition Detection in UI Tests", "Test Execution Speed Optimization", "Root Cause Triaging"],
        "professional_skills": ["Bug Reporting Precision", "Cross-team Quality Advocating", "Test Strategy Planning"],
        "interview_areas": ["Page Object Model Architecture", "API Status Code Assertions", "Writing Test Cases from Specs"],
        "learning_topics": ["topic-python-oop", "topic-rest-apis", "topic-sql-joins"],
        "practice_topics": ["prac-python-oop", "prac-rest-apis", "prac-sql-joins"],
        "assessment_topics": ["quiz-python-oop", "quiz-rest-apis", "quiz-sql-joins"],
        "skill_details": {
            "Test Automation Frameworks": {
                "why": "Replaces slow, error-prone manual testing with fast, reproducible automated regression suites.",
                "learn": "Page Object Model (POM), selector strategies, explicit waits, assertion libraries, test fixtures.",
                "practice": "Build an automated end-to-end test suite using Playwright or Selenium with the POM pattern.",
                "resume_rule": "Add to resume only after building working automated test suites on public repositories."
            },
            "API Testing": {
                "why": "Validates server business logic, contracts, and error responses without UI dependency.",
                "learn": "HTTP assertions, payload validation, schema validation, authentication mocking, Postman collections.",
                "practice": "Create an automated test suite verifying CRUD API endpoints with negative edge cases.",
                "resume_rule": "Add to resume only after writing automated API test collections with assertions."
            },
            "Continuous Testing in CI/CD": {
                "why": "Executes automated tests on every code change to prevent regressions before merge.",
                "learn": "Headless browser execution, parallel test runners, test reporting artifacts, failure screenshots.",
                "practice": "Integrate an automated test suite into GitHub Actions to run on every pull request.",
                "resume_rule": "Add to resume only after configuring automated test runs in a CI pipeline."
            }
        },
        "default_stage_plan": [
            {"stage_number": 1, "title": "Stage 1: Testing Theory & Manual Test Design", "what": "Master black-box testing methodologies: Boundary Value Analysis and Equivalence Partitioning.", "why": "Great automated tests require rigorous test case design principles.", "learn": ["Test case structure", "Defect lifecycles", "Boundary testing"], "practice": ["Write comprehensive manual test cases and edge cases for an authentication system"], "build": "Structured test plan and bug report portfolio.", "resume_action": "Highlight test plan design and defect reporting precision.", "completion_condition": "Test cases cover all happy paths, boundary values, and negative edge cases."},
            {"stage_number": 2, "title": "Stage 2: Automated API Testing", "what": "Automate REST API testing using PyTest, Requests, or Postman/Newman.", "why": "API tests are faster and more reliable than UI tests, forming the core of the test pyramid.", "learn": ["Status assertions", "JSON schema validation", "Authentication testing"], "practice": ["Build an automated API test suite covering full CRUD flows and edge cases"], "build": "Automated API testing repository.", "resume_action": "Add API test automation to technical skills.", "completion_condition": "Suite validates HTTP status codes, schema integrity, and negative inputs."},
            {"stage_number": 3, "title": "Stage 3: UI Automation with Page Object Model", "what": "Build resilient browser automation suites using Playwright or Selenium with the POM pattern.", "why": "Page Object Model prevents test fragility when UI structures evolve.", "learn": ["Page Object Model", "Explicit wait strategies", "Dynamic locators"], "practice": ["Automate a multi-step user journey with screenshots on failure"], "build": "Playwright/Selenium test automation project.", "resume_action": "Feature Page Object Model and UI automation in project bullet points.", "completion_condition": "Tests execute reliably without flaky sleep delays or timing failures."},
            {"stage_number": 4, "title": "Stage 4: CI/CD Pipeline Integration", "what": "Integrate automated test runs into GitHub Actions with HTML reporting.", "why": "Automated regression testing must block broken builds automatically.", "learn": ["Headless browser execution", "Parallel execution", "HTML test reports"], "practice": ["Configure GitHub Actions workflow to run tests and publish report artifacts"], "build": "Continuous testing workflow repository.", "resume_action": "Highlight CI/CD test integration and automated quality gating.", "completion_condition": "Tests run automatically on pull request and generate summary report."},
            {"stage_number": 5, "title": "Stage 5: Full QA Automation Capstone", "what": "Build an integrated test automation framework covering APIs, UI, and database verification.", "why": "Proves complete end-to-end quality engineering capability.", "learn": ["Database assertion hooks", "Mocking external services", "Test metrics"], "practice": ["Combine API setup, UI execution, and DB verification in one test flow"], "build": "Complete end-to-end test framework capstone.", "resume_action": "Feature QA automation capstone repository with clear setup guide.", "completion_condition": "Framework executes full test suite with clean logs and visual reports."},
            {"stage_number": 6, "title": "Stage 6: Resume Alignment with Quality Metrics", "what": "Quantify test coverage, regression time reduction, and defect escape rates on resume.", "why": "Engineering leaders look for QA engineers who accelerate release cycles.", "learn": ["Quality metric framing", "Defect detection percentage"], "practice": ["Rewrite resume bullets highlighting automated coverage and cycle time reduction"], "build": "ATS-friendly QA / SDET resume draft.", "resume_action": "Incorporate automation repositories and framework architecture.", "completion_condition": "Every claim backed by demonstrable test automation code."},
            {"stage_number": 7, "title": "Stage 7: QA Technical Interview Preparation", "what": "Practice live test automation coding, test scenario design, and bug triage questions.", "why": "Interviews test how quickly you can identify edge cases and write automated tests.", "learn": ["Live coding test scripts", "System test strategy whiteboarding"], "practice": ["Write complete test scenarios for a payment checkout flow in 15 minutes"], "build": "Test design interview cheat sheet.", "resume_action": "Prepare 2-minute walkthrough of your automation framework architecture.", "completion_condition": "Confidently explain selector strategies, wait mechanisms, and CI execution."}
        ]
    },

    # -------------------------------------------------------------------------
    # 15. Database Developer / Administrator (DBA)
    # -------------------------------------------------------------------------
    "database administrator": {
        "title": "Database Developer / Administrator (DBA)",
        "role_family": "Databases & Storage Infrastructure",
        "description": "Architects, tunes, secures, and maintains high-performance relational and distributed database management systems.",
        "core_foundations": ["SQL", "Linux", "Data Modeling", "Operating Systems", "Git"],
        "technical_skills": ["Database Architecture", "Query Optimization & Indexing", "ACID & Transactions", "Backup & Disaster Recovery", "Replication & High Availability"],
        "frontend_technologies": [],
        "backend_technologies": ["SQL", "PL/pgSQL", "Python", "Bash"],
        "database_technologies": ["PostgreSQL", "MySQL", "Oracle", "Redis", "MongoDB"],
        "tools": ["pgAdmin", "Explain Analyze", "Docker", "Linux CLI", "Git"],
        "knowledge_areas": ["B-Tree & Hash Indexes", "Write-Ahead Logging (WAL)", "Locking & Deadlock Avoidance", "Database Sharding"],
        "problem_solving": ["Slow Query Plan Optimization", "Deadlock Resolution", "Point-in-Time Recovery"],
        "professional_skills": ["Zero Data-Loss Discipline", "Change Management", "Capacity Planning"],
        "interview_areas": ["EXPLAIN Plan Analysis", "Isolation Levels & Anomalies", "Index Selection Strategies"],
        "learning_topics": ["topic-sql-joins", "topic-acid-transactions", "topic-deadlocks"],
        "practice_topics": ["prac-sql-joins", "prac-acid-transactions"],
        "assessment_topics": ["quiz-sql-joins", "quiz-acid-transactions"],
        "skill_details": {
            "Query Optimization & Indexing": {
                "why": "Eliminates full table scans and optimizes execution plans for high-throughput production workloads.",
                "learn": "EXPLAIN ANALYZE, B-Tree indexes, composite indexes, index selectivity, covering indexes.",
                "practice": "Analyze a slow query execution plan and optimize runtime by 90% using strategic indexes.",
                "resume_rule": "Add to resume only after demonstrating measurable query latency reductions via indexing."
            },
            "ACID & Concurrency Control": {
                "why": "Guarantees financial-grade data integrity and safe concurrent transactions without data corruption.",
                "learn": "Isolation levels (Read Committed, Repeatable Read, Serializable), WAL, MVCC, row locks.",
                "practice": "Simulate concurrent transactions to verify isolation behavior and prevent race anomalies.",
                "resume_rule": "Add to resume only after designing schemas with strict foreign keys and transactional boundaries."
            },
            "Backup & High Availability": {
                "why": "Protects organizational data assets from hardware failure, human error, and catastrophic disaster.",
                "learn": "Physical vs logical backups, Point-in-Time Recovery (PITR), primary-replica streaming replication, failover.",
                "practice": "Configure automated database backups and execute a simulated point-in-time restoration.",
                "resume_rule": "Add to resume only after successfully testing database disaster recovery procedures."
            }
        },
        "default_stage_plan": [
            {"stage_number": 1, "title": "Stage 1: Relational Schema Design & Normalization", "what": "Master ER diagrams, 1NF through 3NF normalization, constraint design, and foreign keys.", "why": "Proper schema design prevents data anomalies and redundant storage.", "learn": ["Normalization rules", "Primary & Foreign keys", "Data integrity constraints"], "practice": ["Design a fully normalized schema for a multi-tenant enterprise application"], "build": "Comprehensive relational schema DDL repository.", "resume_action": "Highlight relational schema modeling and normalization on resume.", "completion_condition": "Schema enforces data integrity with proper cascade and check constraints."},
            {"stage_number": 2, "title": "Stage 2: Advanced SQL Query Composition", "what": "Write complex analytical SQL queries using window functions, CTEs, and recursive queries.", "why": "Database specialists must compose queries that are both expressive and performant.", "learn": ["Recursive CTEs", "Window functions", "Set operations"], "practice": ["Write recursive SQL queries to traverse organizational hierarchies"], "build": "Advanced SQL query portfolio script.", "resume_action": "Add Advanced SQL querying to technical skills.", "completion_condition": "Queries execute accurately across multi-level hierarchical records."},
            {"stage_number": 3, "title": "Stage 3: Query Plan Analysis & Indexing", "what": "Read EXPLAIN ANALYZE outputs, identify sequential scans, and design optimal indexes.", "why": "Slow database queries are the #1 cause of web application latency.", "learn": ["B-Tree & GIN indexes", "Execution plans", "Cost calculations"], "practice": ["Tune a query plan by introducing composite and partial indexes"], "build": "Query optimization case study with before/after metrics.", "resume_action": "Showcase query tuning and latency reduction on resume.", "completion_condition": "Query plan shifts from Seq Scan to Index Scan with measurable speedup."},
            {"stage_number": 4, "title": "Stage 4: Transactions, Concurrency & MVCC", "what": "Master transaction isolation levels, row locks, deadlocks, and MVCC garbage collection (VACUUM).", "why": "High-concurrency systems must prevent race conditions and transaction stalls.", "learn": ["Isolation levels", "Deadlock detection", "MVCC & autovacuum"], "practice": ["Reproduce and resolve a simulated transaction deadlock"], "build": "Concurrency analysis and transaction tuning guide.", "resume_action": "Detail concurrency control and transaction isolation in project descriptions.", "completion_condition": "Deadlock condition successfully resolved through lock reordering."},
            {"stage_number": 5, "title": "Stage 5: High Availability & Replication Capstone", "what": "Configure streaming replication, automated failover, and disaster recovery procedures.", "why": "Enterprise databases cannot afford unplanned downtime or data loss.", "learn": ["Streaming replication", "Point-in-time recovery", "Connection pooling (PgBouncer)"], "practice": ["Set up primary-replica replication with simulated failover"], "build": "Complete database HA and disaster recovery setup.", "resume_action": "Feature replication and backup recovery in capstone project.", "completion_condition": "Replica catches up to primary and successfully promotes on primary failure."},
            {"stage_number": 6, "title": "Stage 6: DBA Resume Alignment & Metrics", "what": "Articulate query performance gains, database size managed, and uptime metrics on resume.", "why": "DBA hiring teams prioritize reliability track records and optimization stats.", "learn": ["DBA outcome formulas", "Framing latency reductions"], "practice": ["Revise resume bullets highlighting query speedups and uptime records"], "build": "Polished Database Administrator resume draft.", "resume_action": "Incorporate schema designs and optimization case studies.", "completion_condition": "All claims backed by reproducible SQL scripts and EXPLAIN outputs."},
            {"stage_number": 7, "title": "Stage 7: Database Architecture Interview Preparation", "what": "Practice scenario questions on live deadlock triaging, indexing tradeoffs, and recovery.", "why": "DBA interviews simulate production database emergencies under pressure.", "learn": ["Emergency recovery playbooks", "Sharding vs replication tradeoffs"], "practice": ["Walk through restoring a corrupted database to a specific second in time"], "build": "DBA technical interview cheat sheet.", "resume_action": "Prepare 2-minute walkthrough of your query tuning methodology.", "completion_condition": "Confidently explain B-Tree internals, isolation levels, and replication lag."}
        ]
    },

    # -------------------------------------------------------------------------
    # 16. UI/UX Designer
    # -------------------------------------------------------------------------
    "ui ux designer": {
        "title": "UI/UX Designer",
        "role_family": "Design & User Experience",
        "description": "Designs intuitive, accessible, and aesthetically engaging user interfaces grounded in user research, wireframing, and design systems.",
        "core_foundations": ["Figma", "User Research", "Wireframing", "Prototyping", "Design Systems"],
        "technical_skills": ["Visual Design", "Information Architecture", "Interaction Design", "Usability Testing", "Accessibility (WCAG)"],
        "frontend_technologies": ["HTML", "CSS", "Design Tokens", "Tailwind CSS"],
        "backend_technologies": [],
        "database_technologies": [],
        "tools": ["Figma", "FigJam", "Miro", "Adobe Creative Suite"],
        "knowledge_areas": ["Design Systems & Tokens", "WCAG 2.1 Contrast Standards", "User Journey Mapping", "Micro-interactions"],
        "problem_solving": ["Cognitive Overload Reduction", "Navigation Hierarchy Clarification", "Form Friction Reduction"],
        "professional_skills": ["Stakeholder Presentation", "Design Critique", "Empathy & User Advocacy"],
        "interview_areas": ["Design System Architecture", "User Research Synthesis", "Portfolio Case Study Walkthrough"],
        "learning_topics": ["topic-react-components", "topic-active-voice"],
        "practice_topics": ["prac-react-components", "prac-active-voice"],
        "assessment_topics": ["quiz-react-components", "quiz-active-voice"],
        "skill_details": {
            "Design Systems & Figma": {
                "why": "Enables consistent, scalable design components and rapid developer handoff across teams.",
                "learn": "Auto-layout, component variants, design tokens (colors, typography, spacing), interactive prototyping.",
                "practice": "Build an accessible component library in Figma with light and dark themes.",
                "resume_rule": "Add to resume only after creating working design systems with interactive components."
            },
            "User Research & Journey Mapping": {
                "why": "Ensures digital products solve genuine user problems based on empirical observations.",
                "learn": "User interviews, persona creation, user journey maps, usability testing, heuristic evaluation.",
                "practice": "Conduct a heuristic usability evaluation of an existing application and propose redesigns.",
                "resume_rule": "Add to resume only after documenting user research findings and design iterations."
            },
            "Accessibility (WCAG)": {
                "why": "Guarantees digital products are usable by individuals with visual, auditory, or motor impairments.",
                "learn": "WCAG contrast ratios (AA/AAA), screen reader navigation, focus states, keyboard accessibility.",
                "practice": "Audit an application's color palette and typography for WCAG 2.1 AA compliance.",
                "resume_rule": "Add to resume only after auditing and documenting accessible design standards."
            }
        },
        "default_stage_plan": [
            {"stage_number": 1, "title": "Stage 1: Design Fundamentals & Visual Hierarchy", "what": "Master typography scales, spacing units, color theory, and visual contrast.", "why": "Clean visual foundations create immediate credibility and reduce cognitive load.", "learn": ["Typography pairings", "8pt grid system", "Color contrast standards"], "practice": ["Design a responsive landing page layout applying strict spacing rules"], "build": "Visual design showcase page.", "resume_action": "Highlight visual hierarchy and design fundamentals.", "completion_condition": "Layout strictly adheres to the 8pt grid with accessible contrast."},
            {"stage_number": 2, "title": "Stage 2: Advanced Figma Mastery & Auto-Layout", "what": "Master Auto-Layout 5.0, responsive components, variant properties, and interactive states.", "why": "Professional design workflows require modular, responsive Figma components.", "learn": ["Figma Auto-Layout", "Component variants", "Interactive prototyping"], "practice": ["Build an interactive multi-step checkout prototype with micro-animations"], "build": "Interactive Figma prototype.", "resume_action": "Add Figma (Auto-Layout, Variants) to core skills.", "completion_condition": "Prototype demonstrates smooth transitions and responsive resizing."},
            {"stage_number": 3, "title": "Stage 3: Design Systems & Developer Handoff", "what": "Architect a scalable design system with tokens for colors, typography, and elevation.", "why": "Design systems bridge the gap between designers and frontend developers.", "learn": ["Design tokens", "Component documentation", "Handoff specifications"], "practice": ["Create a reusable design system in Figma with documentation"], "build": "Comprehensive Figma design system.", "resume_action": "Showcase design system architecture on resume.", "completion_condition": "All components use predefined tokens with clear state specifications."},
            {"stage_number": 4, "title": "Stage 4: User Research & Usability Testing", "what": "Conduct user interviews, map user journeys, and validate prototypes via usability tests.", "why": "User-centric design requires validating assumptions with real feedback.", "learn": ["Heuristic evaluation", "Usability test protocols", "Affinity mapping"], "practice": ["Conduct usability testing on 3 users and synthesize actionable changes"], "build": "Usability test evaluation report.", "resume_action": "Detail user research methodologies and iterative improvements.", "completion_condition": "Report clearly links user feedback to specific UI redesign choices."},
            {"stage_number": 5, "title": "Stage 5: UX Portfolio Case Study Capstone", "what": "Publish a comprehensive end-to-end UX case study from problem statement to prototype.", "why": "Design hiring is 100% driven by the depth and rigor of portfolio case studies.", "learn": ["Case study storytelling", "Wireframing iterations", "Impact metrics"], "practice": ["Write and publish an in-depth case study detailing design decisions"], "build": "Complete UX case study on portfolio.", "resume_action": "Feature portfolio link prominently at the top of resume.", "completion_condition": "Case study details user problem, research, iterations, and final prototype."},
            {"stage_number": 6, "title": "Stage 6: Resume Alignment with Design Impact", "what": "Articulate user task completion rates, accessibility scores, and conversion improvements.", "why": "Recruiters look for designers who measure the business impact of their work.", "learn": ["UX metric articulation (SUS scores, task completion time)"], "practice": ["Revise resume bullets highlighting measurable user experience gains"], "build": "Polished UI/UX Designer resume draft.", "resume_action": "Align skills with verified portfolio case studies.", "completion_condition": "Every bullet demonstrates user advocacy and quantified outcome."},
            {"stage_number": 7, "title": "Stage 7: Design Portfolio Presentation Readiness", "what": "Practice walking through case studies and presenting design rationale to stakeholders.", "why": "Design interviews evaluate how well you explain trade-offs and defend decisions.", "learn": ["Design presentation frameworks", "Handling stakeholder feedback"], "practice": ["Present your capstone case study in 10 minutes with clear rationale"], "build": "Case study presentation slide deck.", "resume_action": "Prepare 2-minute elevator pitch of your design philosophy.", "completion_condition": "Confidently explain user insights, discarded alternatives, and trade-offs."}
        ]
    },

    # -------------------------------------------------------------------------
    # 17. Business Analyst
    # -------------------------------------------------------------------------
    "business analyst": {
        "title": "Business Analyst / Systems Analyst",
        "role_family": "Product & Business Strategy",
        "description": "Bridges business stakeholders and technical engineering teams by analyzing processes, gathering requirements, and defining technical specifications.",
        "core_foundations": ["SQL", "Agile / Scrum", "Business Process Modeling", "Excel", "Data Analysis"],
        "technical_skills": ["Requirement Gathering", "User Story Writing", "Process Mapping (BPMN)", "Gap Analysis", "Acceptance Criteria Definition"],
        "frontend_technologies": [],
        "backend_technologies": ["SQL", "API Documentation"],
        "database_technologies": ["SQL query analysis"],
        "tools": ["Jira", "Confluence", "Visio / Lucidchart", "Excel", "Postman"],
        "knowledge_areas": ["BABOK Framework", "Agile User Stories", "UML Diagrams (Use Case, Sequence)", "Functional vs Non-functional Requirements"],
        "problem_solving": ["Scope Creep Management", "Bottleneck Identification", "Ambiguity Resolution"],
        "professional_skills": ["Stakeholder Facilitation", "Workshop Leadership", "Active Listening"],
        "interview_areas": ["Requirement Elicitation Techniques", "Writing INVEST-compliant User Stories", "Process Optimization"],
        "learning_topics": ["topic-sql-joins", "topic-active-voice", "topic-percentages"],
        "practice_topics": ["prac-sql-joins", "prac-active-voice", "prac-percentages"],
        "assessment_topics": ["quiz-sql-joins", "quiz-active-voice", "quiz-percentages"],
        "skill_details": {
            "Requirement Engineering": {
                "why": "Translates ambiguous business needs into clear, unambiguous technical specifications for developers.",
                "learn": "INVEST criteria, Acceptance Criteria (Gherkin/BDD), functional vs non-functional requirements.",
                "practice": "Write 5 detailed user stories with Gherkin acceptance criteria for an e-commerce feature.",
                "resume_rule": "Add to resume only after writing verified user stories with clear acceptance criteria."
            },
            "Process Modeling (BPMN)": {
                "why": "Visually maps operational workflows to uncover redundancies, bottlenecks, and manual inefficiencies.",
                "learn": "BPMN 2.0 standards, swimlane diagrams, decision gateways, state transitions.",
                "practice": "Map the current-state and optimized future-state workflow for a customer refund process.",
                "resume_rule": "Add to resume only after authoring BPMN process workflows."
            },
            "SQL for Business Analysis": {
                "why": "Allows business analysts to validate requirements and examine operational data independently.",
                "learn": "SELECT, multi-table JOINs, GROUP BY aggregations, filtering, and data profiling.",
                "practice": "Query an enterprise database to identify operational drop-off points in an onboarding funnel.",
                "resume_rule": "Add to resume only after writing SQL queries to validate business requirements."
            }
        },
        "default_stage_plan": [
            {"stage_number": 1, "title": "Stage 1: Business Analysis Foundations & BABOK", "what": "Master core elicitation techniques, stakeholder mapping, and requirement lifecycles.", "why": "Standardized analysis frameworks prevent missed requirements and scope drift.", "learn": ["Stakeholder analysis", "Elicitation techniques", "Scope definitions"], "practice": ["Conduct stakeholder interview simulation and draft project charter"], "build": "Project scope charter and stakeholder matrix.", "resume_action": "Highlight requirement gathering and stakeholder alignment.", "completion_condition": "Charter clearly defines scope boundaries and key deliverables."},
            {"stage_number": 2, "title": "Stage 2: Agile User Stories & Acceptance Criteria", "what": "Write INVEST-compliant user stories with Given-When-Then (Gherkin) acceptance criteria.", "why": "Engineers build directly from user stories; clarity prevents costly rework.", "learn": ["INVEST criteria", "Gherkin syntax", "Edge-case specification"], "practice": ["Write a product backlog of 10 stories with detailed acceptance criteria"], "build": "Structured product backlog in Jira/Confluence format.", "resume_action": "Add Agile User Stories and Acceptance Criteria to skills.", "completion_condition": "Stories meet INVEST standards with unambiguous testable criteria."},
            {"stage_number": 3, "title": "Stage 3: Business Process Modeling (BPMN)", "what": "Model current-state (As-Is) and future-state (To-Be) workflows using BPMN 2.0.", "why": "Visual process maps expose bottlenecks and align technical solutions with operations.", "learn": ["BPMN swimlanes", "Gateway logic", "Process optimization"], "practice": ["Map end-to-end customer journey workflow highlighting pain points"], "build": "BPMN process workflow documentation.", "resume_action": "Feature process mapping and workflow optimization on resume.", "completion_condition": "Workflow diagram identifies bottlenecks and automated improvements."},
            {"stage_number": 4, "title": "Stage 4: Data-Driven Business Analysis with SQL", "what": "Use SQL queries to analyze operational metrics, validate requirements, and profile data.", "why": "Modern BAs must substantiate requirements with empirical data evidence.", "learn": ["SQL queries & joins", "Data profiling", "KPI tracking"], "practice": ["Analyze transaction data to quantify an operational defect rate"], "build": "Data analysis and validation report.", "resume_action": "Showcase SQL data profiling and evidence-based analysis.", "completion_condition": "Report substantiates business problem with validated query data."},
            {"stage_number": 5, "title": "Stage 5: Business Requirements Document Capstone", "what": "Produce an end-to-end Business Requirements Document (BRD) or Functional Spec.", "why": "Proves complete end-to-end business analysis capability to hiring managers.", "learn": ["BRD structure", "Non-functional requirements", "Traceability matrix"], "practice": ["Compile full functional specification for an enterprise digital initiative"], "build": "Complete Business Requirements Document portfolio artifact.", "resume_action": "Highlight functional specification capstone on portfolio.", "completion_condition": "BRD includes scope, process maps, user stories, and acceptance tests."},
            {"stage_number": 6, "title": "Stage 6: Resume Alignment with Business Outcomes", "what": "Quantify cost reductions, process cycle time improvements, and project scope delivery.", "why": "Recruiters evaluate BAs based on business efficiency and stakeholder satisfaction.", "learn": ["Business impact metrics", "Quantifying process savings"], "practice": ["Revise resume bullets highlighting efficiency gains and delivery speed"], "build": "Polished Business Analyst resume draft.", "resume_action": "Incorporate BRD artifacts and process optimization examples.", "completion_condition": "Every bullet demonstrates clear business impact and cross-team delivery."},
            {"stage_number": 7, "title": "Stage 7: Business Analyst Interview Readiness", "what": "Practice scenario questions on handling difficult stakeholders, scope creep, and ambiguity.", "why": "BA interviews probe negotiation, communication, and problem-solving under ambiguity.", "learn": ["Scope negotiation frameworks", "Requirement conflict resolution"], "practice": ["Walk through resolving conflicting requirements between two senior leaders"], "build": "BA scenario response playbook.", "resume_action": "Prepare 2-minute walkthrough of your requirements discovery process.", "completion_condition": "Confidently explain elicitation, prioritization, and technical translation."}
        ]
    },

    # -------------------------------------------------------------------------
    # 18. Product / Technical Product Manager
    # -------------------------------------------------------------------------
    "product manager": {
        "title": "Product / Technical Product Manager",
        "role_family": "Product & Business Strategy",
        "description": "Drives product strategy, roadmap execution, and feature prioritization by aligning user needs, business goals, and engineering feasibility.",
        "core_foundations": ["Product Strategy", "Agile / Scrum", "Data Analytics", "User Research", "Market Analysis"],
        "technical_skills": ["Product Roadmapping", "Feature Prioritization (RICE)", "Metrics & KPIs (North Star)", "PRD Writing", "Competitive Analysis"],
        "frontend_technologies": [],
        "backend_technologies": ["API understanding", "System architecture basics"],
        "database_technologies": ["SQL metric queries"],
        "tools": ["Jira", "Confluence", "Mixpanel / Amplitude", "Figma", "Notion"],
        "knowledge_areas": ["Product Lifecycle Management", "RICE Prioritization Framework", "Cohort Retention", "Go-To-Market Strategy"],
        "problem_solving": ["Feature Trade-off Decisions", "User Retention Drop-off Remediation", "Resource Allocation"],
        "professional_skills": ["Executive Leadership", "Cross-functional Influence Without Authority", "Strategic Vision"],
        "interview_areas": ["Product Sense Questions", "Metric Failure Diagnosis", "Roadmap Trade-offs"],
        "learning_topics": ["topic-rest-apis", "topic-sql-joins", "topic-active-voice"],
        "practice_topics": ["prac-rest-apis", "prac-sql-joins", "prac-active-voice"],
        "assessment_topics": ["quiz-rest-apis", "quiz-sql-joins", "quiz-active-voice"],
        "skill_details": {
            "Product Requirements Documents (PRD)": {
                "why": "Defines the product vision, customer problems, success metrics, and functional scope for engineering.",
                "learn": "Problem definition, customer personas, user journeys, success metrics, launch milestones.",
                "practice": "Author a comprehensive PRD for a new collaborative feature in a SaaS application.",
                "resume_rule": "Add to resume only after authoring structured PRDs with defined success metrics."
            },
            "Feature Prioritization Frameworks": {
                "why": "Ensures engineering bandwidth is invested in high-impact features rather than low-value requests.",
                "learn": "RICE (Reach, Impact, Confidence, Effort), Kano model, MoSCoW, Opportunity Solution Trees.",
                "practice": "Score and prioritize 8 competing feature requests using the RICE framework.",
                "resume_rule": "Add to resume only after applying structured prioritization frameworks to backlogs."
            },
            "Product Analytics & North Star Metrics": {
                "why": "Enables data-driven decision making and objective evaluation of feature success post-launch.",
                "learn": "North Star metric definition, funnel conversion, cohort retention, leading vs lagging indicators.",
                "practice": "Define a North Star metric hierarchy and telemetry events for a mobile banking app.",
                "resume_rule": "Add to resume only after defining product KPI frameworks and analyzing user cohorts."
            }
        },
        "default_stage_plan": [
            {"stage_number": 1, "title": "Stage 1: Product Strategy & Problem Discovery", "what": "Master customer problem discovery, competitive analysis, and value proposition design.", "why": "Building the right product requires deeply understanding the underlying customer problem.", "learn": ["Problem discovery", "Competitive landscapes", "Value propositions"], "practice": ["Perform competitive tear-down of two competing digital products"], "build": "Competitive analysis and market opportunity report.", "resume_action": "Highlight product strategy and market discovery.", "completion_condition": "Report identifies clear market differentiation and unmet user needs."},
            {"stage_number": 2, "title": "Stage 2: Metrics Frameworks & Analytics", "what": "Define North Star metrics, input metrics, conversion funnels, and cohort retention.", "why": "Product managers must measure whether features genuinely move business needles.", "learn": ["North Star framework", "Retention curves", "A/B testing basics"], "practice": ["Map metric hierarchy and instrumentation plan for a feature launch"], "build": "Product metrics framework document.", "resume_action": "Add Product Analytics and KPI definition to core skills.", "completion_condition": "Framework links daily user actions directly to company revenue goals."},
            {"stage_number": 3, "title": "Stage 3: Feature Prioritization & Roadmapping", "what": "Prioritize backlogs using RICE and construct outcome-oriented product roadmaps.", "why": "Saying 'no' strategically is the primary responsibility of product leadership.", "learn": ["RICE framework", "Now-Next-Later roadmaps", "Engineering effort estimation"], "practice": ["Prioritize a feature backlog and justify trade-offs with RICE scoring"], "build": "Strategic outcome-based product roadmap.", "resume_action": "Feature product roadmapping and RICE prioritization on resume.", "completion_condition": "Roadmap is organized by strategic outcomes rather than release dates."},
            {"stage_number": 4, "title": "Stage 4: Product Requirements Document (PRD) Mastery", "what": "Author comprehensive PRDs with user stories, acceptance criteria, and launch plans.", "why": "Engineers and designers depend on the PRD for direction and clarity.", "learn": ["PRD structure", "Technical constraints", "Edge-case definition"], "practice": ["Write an end-to-end PRD for an innovative mobile feature"], "build": "Comprehensive PRD portfolio document.", "resume_action": "Highlight PRD authorship and engineering collaboration.", "completion_condition": "PRD clearly specifies user problem, requirements, and telemetry events."},
            {"stage_number": 5, "title": "Stage 5: Product Launch & Go-to-Market Capstone", "what": "Deliver an end-to-end product concept from discovery to Go-To-Market launch plan.", "why": "Proves holistic product management capability from zero to one.", "learn": ["Go-To-Market strategy", "Beta rollout phases", "Post-launch retrospectives"], "practice": ["Develop complete launch plan with rollout gates and feedback loops"], "build": "Complete product launch portfolio case study.", "resume_action": "Feature product case study on portfolio with measurable success metrics.", "completion_condition": "Case study details problem, roadmap, PRD, and GTM execution plan."},
            {"stage_number": 6, "title": "Stage 6: Product Resume Alignment & Impact", "what": "Quantify user adoption, retention lifts, revenue growth, and team velocity on resume.", "why": "PM hiring teams look for measurable business outcomes and leadership impact.", "learn": ["PM outcome formulas", "Framing cross-functional leadership"], "practice": ["Revise resume bullets highlighting measurable product growth"], "build": "Polished Product Manager resume draft.", "resume_action": "Incorporate PRD artifacts and roadmap case studies.", "completion_condition": "Every bullet demonstrates strategic leadership and quantified impact."},
            {"stage_number": 7, "title": "Stage 7: Product Sense & Case Interview Preparation", "what": "Practice product design questions, metric diagnosis cases, and executive storytelling.", "why": "PM interviews rigorously test product intuition, analytical reasoning, and poise.", "learn": ["Product sense frameworks (CIRCLES)", "Metric diagnosis trees"], "practice": ["Solve: 'How would you improve Google Maps for visually impaired users?' in 20 min"], "build": "Product interview response framework.", "resume_action": "Prepare 2-minute walkthrough of your product vision and capstone.", "completion_condition": "Confidently break down ambiguous problems into structured product solutions."}
        ]
    },

    # -------------------------------------------------------------------------
    # 19. Embedded / IoT Engineer
    # -------------------------------------------------------------------------
    "embedded engineer": {
        "title": "Embedded / IoT Engineer",
        "role_family": "Embedded Systems & IoT",
        "description": "Programs resource-constrained microcontrollers and IoT hardware using low-level C/C++, communication protocols, and real-time operating systems.",
        "core_foundations": ["C", "C++", "Digital Logic", "Microcontrollers", "Git"],
        "technical_skills": ["Embedded C/C++", "RTOS (FreeRTOS)", "Communication Protocols (I2C, SPI, UART)", "Hardware Interfacing", "Firmware Debugging"],
        "frontend_technologies": [],
        "backend_technologies": ["MQTT", "C/C++", "Python (Testing)"],
        "database_technologies": ["Flash memory storage", "EEPROM"],
        "tools": ["Oscilloscope", "Logic Analyzer", "GDB", "GCC Embedded", "PlatformIO / Keil"],
        "knowledge_areas": ["Memory Layout (Stack/Heap/BSS)", "Interrupt Service Routines (ISRs)", "Watchdog Timers", "Power Optimization"],
        "problem_solving": ["Race Conditions in ISRs", "Memory Leaks in Restricted RAM", "Hardware Signal Integrity"],
        "professional_skills": ["Hardware-Software Co-design", "Safety-critical Discipline", "Datasheet Interpretation"],
        "interview_areas": ["Pointer Arithmetic in C", "Volatile Keyword in Embedded Systems", "Interrupt Handling Mechanisms"],
        "learning_topics": ["topic-flip-flops", "topic-deadlocks", "topic-osi-tcpip"],
        "practice_topics": ["prac-flip-flops", "prac-osi-tcpip"],
        "assessment_topics": ["quiz-flip-flops", "quiz-osi-tcpip"],
        "skill_details": {
            "Embedded C & Microcontrollers": {
                "why": "Directly manipulates hardware registers and memory with zero runtime overhead on microcontrollers.",
                "learn": "Bitwise operations, pointers, volatile qualifier, register mapping, memory segments.",
                "practice": "Write a bare-metal GPIO and timer driver without using vendor HAL libraries.",
                "resume_rule": "Add to resume only after writing verified firmware that runs on physical hardware."
            },
            "Communication Protocols": {
                "why": "Connects microcontrollers to sensors, actuators, and external communications chips.",
                "learn": "I2C (clock stretching, addresses), SPI (clock polarity/phase), UART (baud rates, parity).",
                "practice": "Write an SPI sensor driver that reads temperature telemetry via interrupts.",
                "resume_rule": "Add to resume only after interfacing sensors via SPI, I2C, or UART."
            },
            "Real-Time Operating Systems (RTOS)": {
                "why": "Schedules concurrent tasks deterministically in safety-critical and time-sensitive devices.",
                "learn": "Task scheduling, semaphores, mutexes, message queues, priority inversion.",
                "practice": "Design a FreeRTOS application with separate sensor reading and network transmission tasks.",
                "resume_rule": "Add to resume only after developing multi-task RTOS firmware."
            }
        },
        "default_stage_plan": [
            {"stage_number": 1, "title": "Stage 1: C Programming & Computer Architecture", "what": "Master pointers, bitwise manipulation, memory layout, and processor architectures.", "why": "Embedded firmware operates directly on raw memory and hardware registers.", "learn": ["Bit masking & shifting", "Pointer arithmetic", "Memory layout (Stack vs Heap)"], "practice": ["Implement a circular ring buffer in standard C with zero memory leaks"], "build": "C data structures for embedded systems.", "resume_action": "Highlight C programming and memory management fundamentals.", "completion_condition": "Ring buffer handles head/tail overflow cleanly in C."},
            {"stage_number": 2, "title": "Stage 2: Bare-Metal Microcontroller Programming", "what": "Configure microcontrollers (ARM Cortex-M / ESP32) using register-level programming.", "why": "Understanding registers allows engineers to troubleshoot low-level hardware bugs.", "learn": ["GPIO registers", "Hardware timers", "Interrupt vectors"], "practice": ["Write a bare-metal timer interrupt that toggles an LED with microsecond precision"], "build": "Bare-metal peripheral driver repository.", "resume_action": "Add microcontroller firmware development to technical skills.", "completion_condition": "Timer interrupt operates accurately without CPU blocking."},
            {"stage_number": 3, "title": "Stage 3: Hardware Communication Protocols", "what": "Master I2C, SPI, and UART protocols to interface sensors, displays, and radios.", "why": "Connected IoT devices rely on serial protocols to collect sensor telemetry.", "learn": ["I2C master/slave", "SPI clock modes", "UART buffering"], "practice": ["Write an I2C sensor driver reading accelerometer data into memory"], "build": "Hardware sensor interface driver repository.", "resume_action": "Feature serial communication protocols (I2C, SPI, UART) on resume.", "completion_condition": "Sensor driver reliably initializes and reads data over serial lines."},
            {"stage_number": 4, "title": "Stage 4: Real-Time Operating Systems (FreeRTOS)", "what": "Implement preemptive multitasking, inter-task queues, and mutexes with FreeRTOS.", "why": "Complex devices require deterministic task execution without priority inversion.", "learn": ["Preemptive scheduling", "Task queues", "Mutexes & Semaphores"], "practice": ["Build multi-task firmware with producer-consumer queue architecture"], "build": "FreeRTOS multi-tasking application.", "resume_action": "Highlight RTOS multitasking and inter-task synchronization.", "completion_condition": "Tasks run concurrently without deadlocks or priority inversion."},
            {"stage_number": 5, "title": "Stage 5: Connected IoT Capstone Project", "what": "Build an IoT device that reads sensors, processes data, and securely publishes via MQTT.", "why": "Proves full-cycle embedded engineering from silicon to cloud connectivity.", "learn": ["MQTT protocol", "TLS on microcontrollers", "Deep sleep power optimization"], "practice": ["Implement battery-optimized IoT sensor node with deep sleep modes"], "build": "Complete end-to-end IoT sensor capstone project.", "resume_action": "Feature embedded IoT capstone repository with circuit schematic on GitHub.", "completion_condition": "Device collects sensor data, connects to WiFi/MQTT, and conserves power in sleep."},
            {"stage_number": 6, "title": "Stage 6: Embedded Resume Alignment & Metrics", "what": "Articulate memory footprint, power consumption, and hardware platforms on resume.", "why": "Embedded hiring teams look for specific silicon families (STM32, ESP32) and C proficiency.", "learn": ["Embedded outcome framing", "Hardware-software metric articulation"], "practice": ["Revise resume bullets highlighting RAM optimization and power savings"], "build": "Polished Embedded / IoT Engineer resume draft.", "resume_action": "Incorporate firmware repositories and hardware project write-ups.", "completion_condition": "Every claim supported by verifiable firmware code and hardware platforms."},
            {"stage_number": 7, "title": "Stage 7: Embedded Technical Interview Preparation", "what": "Practice live C pointer coding, interrupt debugging, and concurrency questions.", "why": "Embedded interviews heavily test C memory gotchas and hardware timing behavior.", "learn": ["Volatile and static in embedded C", "Interrupt latency optimization"], "practice": ["Explain the purpose of volatile keyword when reading hardware registers"], "build": "Embedded C interview preparation cheat sheet.", "resume_action": "Prepare 2-minute walkthrough of your firmware architecture.", "completion_condition": "Confidently explain register mapping, ISR constraints, and RTOS queues."}
        ]
    },

    # -------------------------------------------------------------------------
    # 20. Network Engineer
    # -------------------------------------------------------------------------
    "network engineer": {
        "title": "Network Engineer / Systems Administrator",
        "role_family": "Networking & Infrastructure Systems",
        "description": "Designs, implements, and maintains robust computer networks, routing protocols, firewalls, and enterprise telecommunications infrastructure.",
        "core_foundations": ["Networking", "OSI Model", "Linux", "Python", "Git"],
        "technical_skills": ["Routing & Switching (BGP, OSPF)", "Network Security & Firewalls", "VLANs & Subnetting", "DNS / DHCP Management", "Network Automation (Ansible, Netmiko)"],
        "frontend_technologies": [],
        "backend_technologies": ["Python (Network Automation)", "Bash"],
        "database_technologies": [],
        "tools": ["Wireshark", "Cisco Packet Tracer / GNS3", "Nmap", "Ansible", "Linux"],
        "knowledge_areas": ["OSI 7-Layer Architecture", "Subnet Calculations (VLSM)", "Spanning Tree Protocol (STP)", "VPN Protocols (IPsec, WireGuard)"],
        "problem_solving": ["Packet Drop Diagnosis", "Routing Loop Elimination", "High-latency Triage"],
        "professional_skills": ["Network Diagramming", "Maintenance Window Planning", "Vendor Communication"],
        "interview_areas": ["Subnet Masking Scenarios", "TCP 3-Way Handshake Flags", "BGP Path Selection"],
        "learning_topics": ["topic-osi-tcpip", "topic-deadlocks", "topic-rest-apis"],
        "practice_topics": ["prac-osi-tcpip", "prac-rest-apis"],
        "assessment_topics": ["quiz-osi-tcpip", "quiz-rest-apis"],
        "skill_details": {
            "Routing & Switching": {
                "why": "Enables reliable data packet forwarding across local networks and the global internet.",
                "learn": "OSPF, BGP, static routing, VLAN segmentation, trunking (802.1Q), Spanning Tree Protocol.",
                "practice": "Configure a multi-VLAN routed network with OSPF dynamic routing in Packet Tracer or GNS3.",
                "resume_rule": "Add to resume only after configuring and validating multi-switch, multi-router network topologies."
            },
            "Network Subnetting (VLSM)": {
                "why": "Efficiently allocates IP address space without wasting scarce network capacity.",
                "learn": "IPv4/IPv6 addressing, subnet masks, CIDR, Variable Length Subnet Masking (VLSM).",
                "practice": "Subnet a /24 network into 4 distinct department subnets with minimal address waste.",
                "resume_rule": "Add to resume only after calculating and implementing VLSM subnetting schemes."
            },
            "Network Automation": {
                "why": "Replaces manual CLI device configuration with fast, reproducible automated network scripts.",
                "learn": "Python Netmiko/NAPALM, Ansible playbooks, YAML, RESTCONF/NETCONF, device backup automation.",
                "practice": "Write an Ansible playbook that pushes VLAN configurations across 5 simulated switches simultaneously.",
                "resume_rule": "Add to resume only after writing automated network configuration scripts."
            }
        },
        "default_stage_plan": [
            {"stage_number": 1, "title": "Stage 1: OSI Architecture & TCP/IP Fundamentals", "what": "Master the 7-layer OSI model, encapsulation, packet headers, and the TCP 3-way handshake.", "why": "All network troubleshooting relies on understanding which protocol layer is failing.", "learn": ["Encapsulation", "TCP vs UDP", "Packet header structures"], "practice": ["Capture and decode a TCP 3-way handshake using Wireshark"], "build": "Packet analysis and protocol documentation portfolio.", "resume_action": "Highlight OSI model and TCP/IP protocol stack proficiency.", "completion_condition": "Accurately explain header transformations across Layers 1 through 7."},
            {"stage_number": 2, "title": "Stage 2: IP Addressing & VLSM Subnetting", "what": "Master binary math, CIDR notation, and Variable Length Subnet Masking (VLSM).", "why": "Subnetting is required to partition enterprise networks securely and efficiently.", "learn": ["Binary subnetting", "VLSM calculation", "IPv6 addressing"], "practice": ["Calculate and configure an enterprise subnetting plan for 5 departments"], "build": "Enterprise IP addressing plan.", "resume_action": "Add IP Subnetting (VLSM/CIDR) to technical skills.", "completion_condition": "Subnet scheme satisfies all host requirements with zero address overlap."},
            {"stage_number": 3, "title": "Stage 3: Switching, VLANs & Trunking", "what": "Configure managed switches, VLAN segmentation, 802.1Q trunking, and Spanning Tree (STP).", "why": "VLANs isolate broadcast domains and prevent malicious snooping across departments.", "learn": ["VLANs & Trunks", "Spanning Tree Protocol", "Inter-VLAN routing"], "practice": ["Configure multi-switch topology with redundant links and STP loop prevention"], "build": "Switched network topology design.", "resume_action": "Feature VLAN design and Spanning Tree Protocol in projects.", "completion_condition": "STP prevents loops while maintaining inter-VLAN communication."},
            {"stage_number": 4, "title": "Stage 4: Dynamic Routing Protocols (OSPF & BGP)", "what": "Configure and troubleshoot dynamic routing protocols across autonomous systems.", "why": "Dynamic routing enables packets to navigate around fiber cuts and router failures.", "learn": ["Link-state routing (OSPF)", "Path-vector routing (BGP)", "Route redistribution"], "practice": ["Configure multi-area OSPF routing across a distributed enterprise topology"], "build": "Dynamic routing configuration portfolio.", "resume_action": "Showcase OSPF and BGP routing expertise on resume.", "completion_condition": "Network converges automatically when primary links are severed."},
            {"stage_number": 5, "title": "Stage 5: Network Security & Automation Capstone", "what": "Deploy stateful firewalls, VPN tunnels, and automate configuration via Python/Ansible.", "why": "Modern network engineering combines perimeter defense with programmatic automation.", "learn": ["Site-to-site IPsec VPNs", "Ansible network modules", "Access Control Lists (ACLs)"], "practice": ["Write Ansible playbook that deploys ACL security rules across multiple routers"], "build": "Complete automated and secure network capstone project.", "resume_action": "Feature network automation capstone and topology diagrams on GitHub.", "completion_condition": "Ansible playbook pushes verified security policies and establishes VPN connectivity."},
            {"stage_number": 6, "title": "Stage 6: Network Resume Alignment & Certifications", "what": "Align resume with Cisco (CCNA/CCNP), CompTIA Network+, and automation standards.", "why": "Network hiring managers heavily filter resumes on certification standards and topology scale.", "learn": ["Network metric articulation", "Uptime and latency framing"], "practice": ["Revise resume bullets highlighting network uptime and latency reduction"], "build": "Polished Network Engineer resume draft.", "resume_action": "Incorporate topology diagrams and automation repositories.", "completion_condition": "Every bullet demonstrates measurable uptime and network reliability."},
            {"stage_number": 7, "title": "Stage 7: Network Engineering Interview Readiness", "what": "Practice scenario questions on packet loss diagnosis, routing loops, and live troubleshooting.", "why": "Interviews simulate live network outages and require fast, structured elimination.", "learn": ["Structured troubleshooting (top-down vs bottom-up)", "BGP path selection criteria"], "practice": ["Diagnose a simulated network outage where two subnets cannot communicate"], "build": "Network troubleshooting playbook.", "resume_action": "Prepare 2-minute walkthrough of your network topology design.", "completion_condition": "Confidently isolate failures to the correct layer and propose immediate fixes."}
        ]
    }
}


EXPANDED_ROLE_ALIAS_MAP: Dict[str, str] = {
    # 1. Software Engineer
    "software engineer": "software engineer",
    "software developer": "software engineer",
    "application developer": "software engineer",
    "sde": "software engineer",
    "sde 1": "software engineer",
    "sde 2": "software engineer",
    "swe": "software engineer",

    # 2. Full Stack Developer
    "full stack developer": "full stack developer",
    "fullstack developer": "full stack developer",
    "full stack engineer": "full stack developer",
    "fullstack engineer": "full stack developer",
    "web developer": "full stack developer",

    # 3. Frontend Developer
    "frontend developer": "frontend developer",
    "front end developer": "frontend developer",
    "frontend engineer": "frontend developer",
    "front-end developer": "frontend developer",
    "front-end engineer": "frontend developer",
    "react developer": "frontend developer",
    "ui developer": "frontend developer",

    # 4. Backend Developer
    "backend developer": "backend developer",
    "backend engineer": "backend developer",
    "back end developer": "backend developer",
    "back-end developer": "backend developer",
    "back-end engineer": "backend developer",
    "python developer": "backend developer",
    "python backend developer": "backend developer",
    "node developer": "backend developer",
    "java developer": "backend developer",

    # 5. Mobile App Developer
    "mobile app developer": "mobile app developer",
    "mobile developer": "mobile app developer",
    "mobile engineer": "mobile app developer",
    "ios developer": "mobile app developer",
    "android developer": "mobile app developer",
    "flutter developer": "mobile app developer",
    "react native developer": "mobile app developer",

    # 6. Data Analyst
    "data analyst": "data analyst",
    "bi analyst": "data analyst",
    "business intelligence analyst": "data analyst",
    "bi developer": "data analyst",
    "sql analyst": "data analyst",
    "analytics engineer": "data analyst",

    # 7. Data Scientist
    "data science": "data scientist",
    "data scientist": "data scientist",
    "quantitative analyst": "data scientist",

    # 8. Machine Learning Engineer
    "machine learning engineer": "machine learning engineer",
    "machine learning": "machine learning engineer",
    "ml engineer": "machine learning engineer",
    "mlops engineer": "machine learning engineer",
    "deep learning engineer": "machine learning engineer",

    # 9. AI / Generative AI Engineer
    "ai engineer": "ai engineer",
    "ai / generative ai engineer": "ai engineer",
    "generative ai engineer": "ai engineer",
    "genai engineer": "ai engineer",
    "llm engineer": "ai engineer",
    "prompt engineer": "ai engineer",
    "ai/ml engineer": "ai engineer",

    # 10. Data Engineer
    "data engineer": "data engineer",
    "big data engineer": "data engineer",
    "etl developer": "data engineer",
    "data platform engineer": "data engineer",

    # 11. DevOps Engineer
    "devops engineer": "devops engineer",
    "devops": "devops engineer",
    "platform engineer": "devops engineer",
    "site reliability engineer": "devops engineer",
    "sre": "devops engineer",

    # 12. Cloud Engineer
    "cloud engineer": "cloud engineer",
    "cloud architect": "cloud engineer",
    "cloud solutions architect": "cloud engineer",
    "aws engineer": "cloud engineer",
    "azure engineer": "cloud engineer",
    "gcp engineer": "cloud engineer",

    # 13. Cybersecurity Analyst
    "cybersecurity analyst": "cybersecurity analyst",
    "cyber security analyst": "cybersecurity analyst",
    "security analyst": "cybersecurity analyst",
    "security engineer": "cybersecurity analyst",
    "infosec analyst": "cybersecurity analyst",
    "soc analyst": "cybersecurity analyst",

    # 14. QA / Software Test Engineer
    "qa engineer": "qa engineer",
    "qa / software test engineer": "qa engineer",
    "software test engineer": "qa engineer",
    "test automation engineer": "qa engineer",
    "qa automation engineer": "qa engineer",
    "sdet": "qa engineer",
    "software development engineer in test": "qa engineer",

    # 15. Database Developer / DBA
    "database administrator": "database administrator",
    "database developer": "database administrator",
    "dba": "database administrator",
    "database engineer": "database administrator",
    "postgres dba": "database administrator",
    "sql dba": "database administrator",

    # 16. UI/UX Designer
    "ui ux designer": "ui ux designer",
    "ui/ux designer": "ui ux designer",
    "ux designer": "ui ux designer",
    "ui designer": "ui ux designer",
    "product designer": "ui ux designer",
    "user experience designer": "ui ux designer",

    # 17. Business Analyst
    "business analyst": "business analyst",
    "systems analyst": "business analyst",
    "functional consultant": "business analyst",
    "it business analyst": "business analyst",

    # 18. Product Manager
    "product manager": "product manager",
    "technical product manager": "product manager",
    "product owner": "product manager",
    "associate product manager": "product manager",

    # 19. Embedded / IoT Engineer
    "embedded engineer": "embedded engineer",
    "embedded software engineer": "embedded engineer",
    "firmware engineer": "embedded engineer",
    "iot engineer": "embedded engineer",
    "embedded systems engineer": "embedded engineer",

    # 20. Network Engineer
    "network engineer": "network engineer",
    "network administrator": "network engineer",
    "systems and network administrator": "network engineer",
    "network security engineer": "network engineer",
    "telecom engineer": "network engineer"
}
