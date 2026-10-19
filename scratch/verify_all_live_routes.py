import urllib.request
import json
import re

BASE_URL = "http://127.0.0.1:5000"

ROUTES = [
    ("/", "Landing Page", ["ResumeAI", "From Resume to"]),
    ("/dashboard", "Personal Dashboard", ["Dashboard", "Next Best Action", "Resume Analyzer"]),
    ("/analyzer", "Resume Analyzer", ["Resume Analyzer", "Upload Your Resume"]),
    ("/career/dashboard", "Career Intelligence", ["Career Intelligence"]),
    ("/study", "Universal Study Center", ["Universal Study Center", "TODAY'S THOUGHT"]),
    ("/practice", "Universal Practice Center", ["Universal Adaptive Practice Center", "TODAY'S THOUGHT"]),
    ("/quiz", "Universal Quiz Center", ["Universal Quiz Center", "TODAY'S THOUGHT"]),
    ("/search?q=Python", "Universal Search", ["Universal Global Search", "Results"]),
    ("/health", "Health Endpoint", ["ResumeAI", "5.0.0-milestone5"])
]

print("=== LIVE ROUTE VERIFICATION (WARM CLAYMORPHISM UI 2.0) ===")
all_passed = True

for path, name, expected_snippets in ROUTES:
    url = BASE_URL + path
    try:
        req = urllib.request.Request(url, headers={"User-Agent": "ResumeAI-Verifier/2.0"})
        with urllib.request.urlopen(req, timeout=10) as resp:
            code = resp.status
            content = resp.read().decode("utf-8", errors="replace")
            
            missing = [s for s in expected_snippets if s.lower() not in content.lower()]
            if code == 200 and not missing:
                print(f"[PASS] {name} ({path}): HTTP {code} - Found all expected markers")
            else:
                print(f"[FAIL] {name} ({path}): HTTP {code} - Missing: {missing}")
                all_passed = False
    except Exception as e:
        print(f"[ERROR] {name} ({path}): {e}")
        all_passed = False

# API endpoints
APIS = [
    ("/health", "Health API"),
    ("/api/adaptive/state", "Adaptive State API"),
    ("/api/adaptive/next-action", "Adaptive Next Action API"),
    ("/api/adaptive/daily-plan", "Adaptive Daily Plan API"),
    ("/api/search?q=python", "Search API"),
    ("/api/quiz/topics", "Quiz Topics Catalog API")
]

print("\n=== API ENDPOINTS VERIFICATION ===")
for path, name in APIS:
    url = BASE_URL + path
    try:
        req = urllib.request.Request(url, headers={"User-Agent": "ResumeAI-Verifier/2.0"})
        with urllib.request.urlopen(req, timeout=10) as resp:
            code = resp.status
            data = json.loads(resp.read().decode("utf-8"))
            print(f"[PASS] {name} ({path}): HTTP {code} - Valid JSON response")
    except Exception as e:
        print(f"[ERROR] {name} ({path}): {e}")
        all_passed = False

if all_passed:
    print("\n>>> ALL LIVE ROUTES AND APIS VERIFIED PERFECTLY (100% PASS) <<<")
else:
    print("\n>>> SOME VERIFICATIONS FAILED <<<")
