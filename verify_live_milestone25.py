"""
Live HTTP Verification Script for Milestone 2.5
Tests live endpoints running on http://127.0.0.1:5001
"""

import urllib.request
import json
import re

BASE_URL = "http://127.0.0.1:5001"

def check_endpoint(path, expected_status=200, checks=None):
    url = f"{BASE_URL}{path}"
    req = urllib.request.Request(url, headers={"User-Agent": "Milestone25Verifier/1.0"})
    try:
        with urllib.request.urlopen(req) as resp:
            status = resp.status
            content = resp.read().decode('utf-8')
            assert status == expected_status, f"Expected {expected_status} but got {status} for {path}"
            if checks:
                for label, pattern in checks.items():
                    if isinstance(pattern, str):
                        assert pattern in content, f"Check failed on {path}: '{pattern}' not in response for '{label}'"
                    elif callable(pattern):
                        assert pattern(content), f"Check failed on {path}: custom check failed for '{label}'"
            print(f"  [PASS] {path} (HTTP {status})")
            return content
    except Exception as e:
        print(f"  [FAIL] {path}: {e}")
        raise

print("\n--- Verifying Core Web Application Endpoints ---")
check_endpoint("/", 200, {"title": "ResumeAI", "hero": "Turn Your Resume Into a Stronger Career Profile"})
check_endpoint("/dashboard", 200, {"brand": "CAREER", "subbrand": "INTELLIGENCE", "steps": "Step 1: Resume Analyzer"})
check_endpoint("/analyzer", 200, {"intake": "Resume Analyzer", "upload": "Upload Your Resume"})
check_endpoint("/career/dashboard", 200, {"career": "Career Intelligence"})

print("\n--- Verifying Universal Study Center Hub (Fallback State) ---")
check_endpoint("/study", 200, {
    "title": "Universal Study Center",
    "fallback_banner": "Complete your Resume Analysis to unlock personalized learning recommendations",
    "catalog": "Universal Courses & Disciplines",
    "programming": "Programming &amp; Software Engineering",
    "btech": "B.Tech Computer Science Core",
    "math": "Mathematics &amp; Statistics",
    "electronics": "Electronics &amp; Hardware Systems",
    "aptitude": "Aptitude &amp; Logical Reasoning",
    "skills": "Professional Skills &amp; Infrastructure"
})

print("\n--- Verifying Personalized Study Center (Data Scientist: sub_test_data_science_001) ---")
ds_content = check_endpoint("/study?id=sub_test_data_science_001", 200, {
    "personalized_badge": "Personalized For You",
    "role_badge": "Data Scientist",
    "why_recommended": "Why this is recommended:",
    "career_roadmap_link": "/career/dashboard#sectionRoadmap"
})

print("\n--- Verifying Personalized Study Center (Frontend Developer: sub_test_frontend_002) ---")
fe_content = check_endpoint("/study?id=sub_test_frontend_002", 200, {
    "personalized_badge": "Personalized For You",
    "role_badge": "Frontend Developer",
    "why_recommended": "Why this is recommended:",
    "career_roadmap_link": "/career/dashboard#sectionRoadmap"
})

print("\n--- Verifying Progressive 10-Step Educational Learning Pages ---")
check_endpoint("/study/topic/topic-react-components", 200, {
    "title": "React Components, Props &amp; Hooks",
    "what": "What is this?",
    "why": "Why does it matter?"
})

check_endpoint("/study/topic/topic-javascript-async", 200, {
    "title": "Asynchronous JavaScript: Promises &amp; Async/Await",
    "what": "What is this?",
    "why": "Why does it matter?"
})

check_endpoint("/study/topic/topic-rest-apis", 200, {
    "title": "RESTful APIs: HTTP Methods &amp; Status Codes",
    "what": "What is this?",
    "why": "Why does it matter?"
})

print("\n=== ALL LIVE HTTP ENDPOINTS VERIFIED SUCCESSFULLY! ===")
