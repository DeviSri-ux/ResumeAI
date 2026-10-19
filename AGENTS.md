# ResumeAI — Permanent Engineering Rules & Architecture Standards

## Core Engineering Rule: End-to-End Verification Pipeline
NEVER consider a feature complete merely because the source code was edited or automated tests passed.
Every feature must be synchronized and verified across the complete pipeline:
**CODE → DATABASE → TESTS → FLASK SERVER → LIVE HTTP → BROWSER → NAVIGATION**

---

### 1. Single Active ResumeAI Server
* ResumeAI must have only **ONE** active Flask development server serving port: `127.0.0.1:5000`.
* Never allow multiple ResumeAI Flask processes to serve simultaneously.
* Before starting or modifying the server:
  1. Identify any existing process using port 5000.
  2. Inspect its PID, executable path, creation date, and command line.
  3. Verify that it belongs to this ResumeAI project (`C:\Users\S Devi Sri\New folder (3)\llm`).
  4. Only then decide whether it needs to be stopped.
  5. **Never blindly terminate an unknown process** or use broad `Stop-Process -Force` commands against unknown processes.

---

### 2. Live Server Must Serve Current Code
* After every backend, frontend, route, database, or feature change:
  - Determine whether the running Flask process contains the latest code.
  - If necessary, safely restart the ResumeAI server.
  - Verify the new server process PID.
  - Verify port 5000.
  - Perform actual HTTP requests against `http://127.0.0.1:5000`.
  - Do NOT rely only on Flask `test_client()`.

---

### 3. Application Version / Build Identifier & Health Check
* The application exposes its current build and version via:
  `GET /health`
* The endpoint returns safe metadata (HTTP 200):
  ```json
  {
    "status": "ok",
    "application": "ResumeAI",
    "version": "2.5.0-milestone2.5",
    "build": "build-2026.09.26-m2.5",
    "environment": "development",
    "server_time": "2026-09-26T...",
    "features": [...]
  }
  ```
* **Security Invariant**: Never expose API keys, Hugging Face tokens, passwords, database secrets, or private resume contents in `/health` or error responses.

---

### 4. Live Route Verification
After every feature update, verify the live server for all affected routes, including at minimum:
* `/` (Landing page)
* `/dashboard` (Personal Career Hub)
* `/analyzer` (Resume Analyzer intake)
* `/career/dashboard` (Career Intelligence & Roadmap)
* `/study` (Universal Study Center)
* `/health` (Health & Build Identifier)
For each route, verify:
* HTTP status 200
* Expected page content and dynamic data binding
* No stale "Coming Next" modals for active features
* No unexpected 404s or server exceptions
* Valid navigation links and action buttons

---

### 5. Source vs. Live Discrepancy Protocol (Stale Server Detection)
If source code says a feature exists but the live browser/HTTP does not show it:
1. **STOP immediately**.
2. Do not redesign the feature or assume the implementation is broken.
3. Investigate:
   - Active Flask PID
   - Process command line and working directory
   - Port 5000 listener
   - `/health` build version
   - Potential stale server process or duplicate processes
   - Browser / template caching
4. Synchronize the live server before continuing development.

---

### 6. Database Synchronization
* Apply migrations/initializations safely without destroying user data.
* Verify schema integrity with `PRAGMA table_info`.
* Verify required seed data using non-destructive queries (`INSERT OR IGNORE`).
* Run relevant database tests.
* Never silently reset, recreate, or delete production/user data to make tests pass.

---

### 7. Testing Requirements
Every feature requires:
* Focused feature unit tests
* Full regression test pass
* Live HTTP endpoint verification
* Browser-visible rendering verification

---

### 8. Final Report Checklist (Mandatory for Every Feature)
Never report "Feature complete" unless all conditions are met and documented:
1. Files created
2. Files modified
3. Database changes
4. Backend changes
5. Frontend changes
6. Tests passed / failed / skipped
7. Active Flask PID
8. Port verification
9. Health endpoint result
10. Application / build version
11. Live HTTP verification
12. Browser verification
13. Navigation verification
14. Remaining limitations
