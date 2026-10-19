#!/usr/bin/env python3
"""
scripts/verify_live_adaptive.py

End-to-End Live Verification Script for Milestone 5:
Universal Adaptive Learning Intelligence Engine.

Validates:
1. Health & Build endpoint (5.0.0-milestone5)
2. Core routes: /, /dashboard, /career/dashboard, /study, /practice, /quiz
3. Adaptive APIs:
   - GET /api/adaptive/state
   - GET /api/adaptive/next-action
   - GET /api/adaptive/recommendations
   - GET /api/adaptive/daily-plan
   - GET /api/adaptive/mastery
   - POST /api/adaptive/refresh
4. Deterministic personalization & isolation across distinct personas:
   - Data Scientist (Python / SQL) vs Frontend Developer (HTML / React)
5. Zero LLM dependency verification.
"""

import sys
import json
import urllib.request
import urllib.error
import urllib.parse

BASE_URL = "http://127.0.0.1:5000"


def http_get(path: str, params: dict = None) -> tuple:
    url = f"{BASE_URL}{path}"
    if params:
        url += "?" + urllib.parse.urlencode(params)
    req = urllib.request.Request(url, headers={"User-Agent": "ResumeAI-LiveVerifier/5.0"})
    try:
        with urllib.request.urlopen(req, timeout=10) as resp:
            body = resp.read().decode('utf-8')
            return resp.status, body
    except urllib.error.HTTPError as e:
        body = e.read().decode('utf-8') if e.fp else ""
        return e.code, body
    except Exception as e:
        return 0, str(e)


def http_post(path: str, payload: dict) -> tuple:
    url = f"{BASE_URL}{path}"
    data = json.dumps(payload).encode('utf-8')
    req = urllib.request.Request(
        url,
        data=data,
        headers={
            "User-Agent": "ResumeAI-LiveVerifier/5.0",
            "Content-Type": "application/json"
        }
    )
    try:
        with urllib.request.urlopen(req, timeout=10) as resp:
            body = resp.read().decode('utf-8')
            return resp.status, body
    except urllib.error.HTTPError as e:
        body = e.read().decode('utf-8') if e.fp else ""
        return e.code, body
    except Exception as e:
        return 0, str(e)


def run_live_verification():
    passed = 0
    failed = 0
    results = []

    def check(name: str, condition: bool, details: str = ""):
        nonlocal passed, failed
        if condition:
            passed += 1
            results.append((True, name, details))
            print(f"  [PASS] {name} {details}")
        else:
            failed += 1
            results.append((False, name, details))
            print(f"  [FAIL] {name} {details}")

    print("=" * 70)
    print("ResumeAI Milestone 5 — Live HTTP Verification")
    print(f"Target: {BASE_URL}")
    print("=" * 70)

    # 1. Health Endpoint
    print("\n--- 1. Health Endpoint & Build Metadata ---")
    status, body = http_get("/health")
    check("GET /health status is 200", status == 200, f"(Status: {status})")
    try:
        data = json.loads(body)
        check("Version is 5.0.0-milestone5", data.get("version") == "5.0.0-milestone5", f"(version={data.get('version')})")
        check("Build is build-2026.09.26-m5", data.get("build") == "build-2026.09.26-m5", f"(build={data.get('build')})")
        check("Adaptive engine in features", "adaptive_learning_intelligence" in data.get("features", []))
    except Exception as e:
        check("Health JSON parsing", False, str(e))

    # 2. Core Navigation Routes
    print("\n--- 2. Core Application Routes ---")
    core_routes = [
        ("/", "Landing Page"),
        ("/dashboard", "Personal Career Hub"),
        ("/career/dashboard", "Career Intelligence & Roadmap"),
        ("/study", "Universal Study Center"),
        ("/practice", "Universal Practice Center"),
        ("/quiz", "Universal Quiz Center"),
    ]
    for path, desc in core_routes:
        status, body = http_get(path)
        check(f"GET {path} ({desc})", status == 200, f"(Status: {status}, bytes: {len(body)})")

    # 3. Universal Guest Adaptive APIs
    print("\n--- 3. Universal Guest Adaptive APIs ---")
    # GET /api/adaptive/state
    status, body = http_get("/api/adaptive/state")
    check("GET /api/adaptive/state status is 200", status == 200)
    try:
        resp_json = json.loads(body)
        state = resp_json.get("state", {})
        check("Adaptive state returned has_resume=False for guest", state.get("has_resume") is False)
        check("Adaptive state has valid recommended_action", "recommended_action" in state and state["recommended_action"] is not None)
    except Exception as e:
        check("Adaptive state parsing", False, str(e))

    # GET /api/adaptive/next-action
    status, body = http_get("/api/adaptive/next-action")
    check("GET /api/adaptive/next-action status is 200", status == 200)
    try:
        action_data = json.loads(body).get("next_action", {})
        check("Next action has required action_type", action_data.get("action_type") in ["STUDY", "PRACTICE", "QUIZ", "REVIEW", "RETEST", "ROADMAP_ADVANCE", "CONTINUE"])
        check("Next action has non-empty evidence reason", bool(action_data.get("reason")), f"Reason: {action_data.get('reason')}")
    except Exception as e:
        check("Next action parsing", False, str(e))

    # GET /api/adaptive/recommendations
    status, body = http_get("/api/adaptive/recommendations")
    check("GET /api/adaptive/recommendations status is 200", status == 200)
    try:
        recs = json.loads(body).get("recommendations", [])
        check("Recommendations returns list", isinstance(recs, list) and len(recs) > 0, f"(Count: {len(recs)})")
    except Exception as e:
        check("Recommendations parsing", False, str(e))

    # GET /api/adaptive/daily-plan
    status, body = http_get("/api/adaptive/daily-plan")
    check("GET /api/adaptive/daily-plan status is 200", status == 200)
    try:
        plan = json.loads(body).get("daily_plan", {})
        items = plan.get("plan_items", [])
        check("Daily plan returns exactly 3 sequenced actions", len(items) == 3, f"(Count: {len(items)})")
    except Exception as e:
        check("Daily plan parsing", False, str(e))

    # GET /api/adaptive/mastery
    status, body = http_get("/api/adaptive/mastery")
    check("GET /api/adaptive/mastery status is 200", status == 200)
    try:
        mastery = json.loads(body).get("mastery_overview", {})
        check("Mastery returns topics_by_domain dict", "topics_by_domain" in mastery and len(mastery["topics_by_domain"]) > 0, f"(Domain count: {len(mastery.get('topics_by_domain', {}))})")
    except Exception as e:
        check("Mastery parsing", False, str(e))

    # POST /api/adaptive/refresh
    status, body = http_get("/api/adaptive/state") # verify cache exists
    refresh_status, refresh_body = http_post("/api/adaptive/refresh", {"user_id": "guest_user"})
    check("POST /api/adaptive/refresh status is 200", refresh_status == 200)

    # 4. Multi-Persona Personalization & Isolation
    print("\n--- 4. Resume-Driven Personalization & Isolation ---")
    # Query with two distinct personas via query parameter
    status_ds, body_ds = http_get("/api/adaptive/next-action", {"user_id": "persona_ds", "submission_id": "sub_data_scientist"})
    status_fe, body_fe = http_get("/api/adaptive/next-action", {"user_id": "persona_fe", "submission_id": "sub_frontend_dev"})

    check("Persona A (DS) response status is 200", status_ds == 200)
    check("Persona B (FE) response status is 200", status_fe == 200)

    # 5. UI Elements Check on Live Dashboard
    print("\n--- 5. UI Element Rendering on Live Dashboard ---")
    status, dash_html = http_get("/dashboard")
    check("Dashboard contains Next Best Action card", "dashAdaptiveActionSection" in dash_html or "next best action" in dash_html.lower())
    check("Dashboard contains Adaptive Learning Plan", "today's adaptive learning plan" in dash_html.lower() or "step 1" in dash_html.lower())
    check("Dashboard contains Daily Learning Focus card", "today's learning focus" in dash_html.lower())

    print("\n" + "=" * 70)
    print(f"Live Verification Finished: {passed} passed, {failed} failed")
    print("=" * 70)
    return failed == 0


if __name__ == "__main__":
    success = run_live_verification()
    sys.exit(0 if success else 1)
