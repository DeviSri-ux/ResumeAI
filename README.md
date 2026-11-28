# ResumeAI &bull; Production Resume Intelligence Platform

> **Enterprise-Grade Multi-Agent Resume Analysis & Job Description Matching**  
> *Turn Your Resume Into a Stronger Career Profile*

ResumeAI is a production-hardened web application engineered to ingest candidate resumes (PDF, DOCX), perform deterministic document intelligence, run a staged 5-agent LLM analysis pipeline, enforce strict document evidence & safety gating, and match requirements against employer job descriptions without hallucinations.

---

## 🏗️ Architecture Pipeline (Phases 1–8)

The system implements a staged, deterministic pipeline across 8 verified phases:

```text
Uploaded Candidate Resume (PDF / DOCX)
                  ↓
Phase 2: Document Intelligence (PyMuPDF / python-docx → Cleaning → Section Detection)
                  ↓
Structured Candidate Resume Object
        + Target Job Role
        + Optional Job Description
                  ↓
Phase 6: Input Sanitization (Delimiter collisions neutralized)
                  ↓
Phase 7: Deterministic JD Parser (Requirements, Priorities, Minimum Years, stable IDs)
                  ↓
Phase 4/5 Stage 1: Specialized Multi-Agent Evaluation (Isolated failure domains)
   ├─ Recruiter Agent (Career trajectory, strengths, positioning)
   ├─ ATS/Keyword Agent (Relevance, keyword grounding)
   ├─ Skills Agent (Categorized taxonomy, proficiency signals)
   ├─ Structure Agent (Section completeness, layout hygiene)
   └─ Improvement Agent (Actionable, evidence-backed advice)
                  ↓
Phase 6: Document Evidence & Safety Quality Gate
   ├─ EvidenceGrounder (Factual verification against clean_text)
   ├─ SkillVerifier (Anti-hallucination + safe canonical aliases)
   ├─ MetricGuard (Numerical claim grounding)
   └─ SafetyGuard (Output size bounding, quarantine of ungrounded claims)
                  ↓
Phase 7: Deterministic JD Matcher (Level 1 Exact, Level 2 Aliases, Level 3 Potential)
   └─ Enforces: Candidate evidence comes ONLY from the resume; JD text is never candidate evidence.
                  ↓
Phase 5 Stage 2: Result Aggregation (Cross-agent entity indexing)
                  ↓
Phase 5 Stage 3: Consistency & Contradiction Detection
                  ↓
Phase 5 Stage 4: Deterministic Conflict Resolution (Evidence hierarchy)
                  ↓
Phase 5 Stage 5: Unified Analysis Synthesis
                  ↓
Phase 5 Stage 6: Quality Validation & Invariant Checking
                  ↓
Phase 8: Production Hardening (Security headers, secret redaction, connection safety, error handling)
                  ↓
Executive Report UI (Interactive 6-pillar findings, JD requirement table, safe evidence citations)
```

---

## 🛡️ Security & Reliability Hardening (Phase 8)

1. **Upload Pipeline Security**:
   - **Filename Sanitization**: Uploaded filenames are stripped of directory traversal sequences (`..`, `/`, `\`) and prepended with a UUID and UTC timestamp.
   - **Magic Byte Validation**: File headers are inspected for true format signatures (`%PDF-` for PDF, `PK\x03\x04` for DOCX) to block disguised executables or scripts.
   - **Quota Bounds**: Uploads are restricted to 10MB (`MAX_CONTENT_LENGTH`) with zero-byte files safely rejected.
   - **Filesystem Isolation**: File paths are validated with `os.path.commonpath` to prevent path traversal outside the designated upload directory.
2. **Secret Redaction & Privacy**:
   - Centralized secret scrubber (`utils/logger.py`) automatically intercepts and redacts API keys (Google AI `AIzaSy...`, OpenAI `sk-...`, Bearer tokens) from all server logs and error messages.
   - Full resume content and job description texts are never written to production logs. Structured events log only document metadata (file type, size, page count, word count).
3. **Database Reliability**:
   - SQLite connections are protected with a 5000ms busy timeout (`PRAGMA busy_timeout = 5000`) and safe transaction rollbacks on constraint failures.
   - All database queries use parameterized SQL (`?`) to prevent SQL injection.
   - Malformed stored JSON in database records is caught gracefully without crashing the UI.
4. **HTTP Security Headers**:
   - Automatic injection of `X-Content-Type-Options: nosniff`, `X-Frame-Options: SAMEORIGIN`, `X-XSS-Protection: 1; mode=block`, and `Referrer-Policy: strict-origin-when-cross-origin`.
5. **Robust Error Handling**:
   - Comprehensive handlers for HTTP 400, 404, 405, 413, and 500.
   - Dual-mode responses: Returns structured JSON for AJAX requests and clean, user-friendly HTML error pages for standard navigation, with zero stack traces or internal paths exposed.

---

## ⚙️ Environment Configuration

Configuration is managed via environment variables. See [`.env.example`](file:///.env.example) for reference.

### Supported Variables

| Variable | Description | Default / Example |
| :--- | :--- | :--- |
| `SECRET_KEY` | Flask session signing secret (required in production) | Random 32+ char secret |
| `FLASK_DEBUG` | Enable/disable Flask debug mode | `False` |
| `SESSION_COOKIE_SECURE` | Enforce HTTPS-only session cookies | `True` on Vercel |
| `DEMO_USER_EMAIL` | Demo account email seeded on startup | `demo@resumeai.app` |
| `DEMO_USER_NAME` | Display name for the seeded demo user | `Alex Morgan` |
| `DEMO_USER_PASSWORD` | Server-side password for the seeded demo user | Set in Vercel env vars |
| `DATABASE_PATH` | Optional SQLite path override | `./database/resumes.db` (or `/tmp/resumeai.db` on Vercel) |
| `UPLOAD_FOLDER` | Optional upload folder override | `./uploads` (or `/tmp/resumeai_uploads` on Vercel) |
| `LLM_PROVIDER` | Provider adapter (`huggingface`, `gemini`, `openai`, or `mock`) | `huggingface` |
| `HF_API_KEY` | Hugging Face API key for router inference | `hf_...` |
| `HF_MODEL` | Hugging Face active model | `Qwen/Qwen2.5-Coder-32B-Instruct` |
| `HF_BASE_URL` | Hugging Face router base URL | `https://router.huggingface.co/v1` |
| `GEMINI_API_KEY` | Alternative Google Gemini API key | `AIzaSy...` |
| `GEMINI_MODEL` | Google Gemini model identifier | `gemini-3-flash-preview` |
| `OPENAI_API_KEY` | Alternative OpenAI API key | `sk-...` |
| `LLM_TIMEOUT` | Request timeout in seconds | `30` |
| `LLM_MAX_RETRIES` | Controlled retry attempts | `2` |

---

## 🚀 Running the Application

### 1. Installation

```bash
# Create and activate virtual environment
python -m venv venv
venv\Scripts\activate   # Windows

# Install dependencies
pip install -r requirements.txt
```

### 2. Configure Environment

Copy `.env.example` to `.env` and configure your credentials:

```bash
cp .env.example .env
```

### 3. Launch Development Server

```bash
python app.py
```

Visit `http://127.0.0.1:5000` in your web browser.

### 4. Demo Login (Local & Deployed)
ResumeAI automatically seeds a non-privileged Demo Account (`role="demo"`) on startup and via `POST /auth/demo`:
- Click **Try Live Demo** on `/`, **Try Demo Account** on `/login` or `/signup`, or open the account modal from any page header.
- The demo user (`Alex Morgan`, `Full Stack Developer` track) comes pre-seeded with a sample analyzed resume, verified skills, prioritized skill gaps, 7-stage career roadmap, and sample study/quiz progress.
- Demo credentials stay strictly server-side (configured via `DEMO_USER_EMAIL` / `DEMO_USER_PASSWORD`) and demo data is isolated from regular user accounts.

### 5. Deploying to Vercel
ResumeAI includes root-level `app.py`, `public/static/` (Edge CDN static assets), `vercel.json` (`framework: "flask"`), and `.vercelignore` for Vercel Python serverless deployment:
1. Push the repository to GitHub/GitLab/Bitbucket and import it into Vercel (Root Directory: `.`).
2. In **Vercel Project Settings -> Environment Variables**, add:
   - `SECRET_KEY` (strong random secret — required so session cookies remain valid across serverless invocations)
   - `FLASK_DEBUG=False`
   - `SESSION_COOKIE_SECURE=True`
   - `DEMO_USER_PASSWORD` (custom server-side demo password)
   - `LLM_PROVIDER` and your provider key (`HF_API_KEY` or `GEMINI_API_KEY` or `OPENAI_API_KEY`, or `LLM_PROVIDER=mock`)
3. Deploy. On Vercel (`VERCEL=1`), ResumeAI automatically configures `ProxyFix`, HTTPS secure cookies, `/tmp/resumeai.db`, `/tmp/resumeai_uploads`, and idempotent startup seeding of catalogs and the demo account.
4. **Important Persistence Note**: Vercel Serverless `/tmp` storage is ephemeral across cold starts. The demo workspace re-seeds automatically on every cold start, whereas user-created accounts and uploads saved only to `/tmp` will not persist across cold-start instances unless an external persistent database/storage backend is attached.

### 6. Production Deployment Notes (Self-Hosted WSGI)
- Use a production WSGI server such as **Waitress** (Windows) or **Gunicorn** (Linux).
- Ensure `FLASK_DEBUG=False` in production environments.
- Set a strong, randomly generated `SECRET_KEY`.
- Serve behind a reverse proxy (e.g. Nginx, Cloudflare) configured with TLS/SSL.

---

## 🧪 Automated Testing

ResumeAI features a comprehensive, 100% deterministic test suite:

- **Total Tests**: 737+ verified tests
- **Failures**: 0
- **Errors**: 0
- **External API Calls during Tests**: 0
- **External Network Calls during Tests**: 0

### Running Tests

Run with pytest:
```bash
python -m pytest -v
```

Run with unittest:
```bash
python -m unittest discover tests
```

---

## 📋 Supported File Formats & Known Limitations

- **Supported Formats**: Native PDF (`.pdf`) and Microsoft Word (`.docx`).
- **Scanned / Image-Only PDFs**: Resumes that consist purely of scanned images without selectable text streams will report: *"Document contains no selectable text (may be image/scanned)"*. Optical Character Recognition (OCR) is reserved for future extensions.
- **Provider Quota Limits**: When using external LLM providers (e.g. Gemini Free Tier), quota exhaustion (HTTP 429) triggers graceful error isolation; the application preserves all document intelligence and marks analysis status accordingly without crashing.
- **Offline / Mock Mode**: Fully supported via `LLM_PROVIDER=mock`, enabling zero-cost, fully deterministic evaluation and continuous integration without API keys.
