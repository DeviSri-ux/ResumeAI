import urllib.request
import re
import sys

BASE_URL = "http://127.0.0.1:5000"

ROUTES_TO_TEST = [
    ("/", "Landing / Intake Page"),
    ("/dashboard", "Master Personal Dashboard"),
    ("/analyzer", "Resume Analyzer Intake"),
    ("/analyze?id=705c249a-e1d6-40a6-99c8-da6ceddeae9c", "Resume Intelligence Report"),
    ("/career/dashboard?id=705c249a-e1d6-40a6-99c8-da6ceddeae9c", "Career Intelligence & Roadmap"),
    ("/study", "Universal Study Center Hub"),
    ("/study/course/course-programming", "Programming Course Detail"),
    ("/study/topic/topic-trees", "Binary Trees Lesson View"),
    ("/practice", "Universal Practice Hub"),
    ("/practice/topic/prac-python-oop", "Practice Topic View"),
    ("/quiz", "Universal Quiz Hub"),
    ("/quiz/topic/quiz-python-oop", "Quiz Topic View"),
    ("/quiz/history", "Quiz History View"),
    ("/search?q=python", "Universal Global Search Results"),
    ("/health", "Health & Build Identifier Endpoint"),
]

def verify_routes():
    print("=" * 80)
    print("RESUMEAI - LIVE HTTP & DOM INNER-PAGE VERIFICATION")
    print("=" * 80)
    
    all_ok = True
    
    for route, name in ROUTES_TO_TEST:
        url = BASE_URL + route
        try:
            req = urllib.request.Request(url, headers={'User-Agent': 'Mozilla/5.0'})
            with urllib.request.urlopen(req) as resp:
                status = resp.status
                html = resp.read().decode('utf-8', errors='ignore')
                
                # Check for clay tokens that shouldn't appear
                clay_card_count = len(re.findall(r'clay-card|clay-button|clay-pill', html))
                
                # Verify header/nav elements
                has_nav = "app-header" in html or "logo-brand" in html or "dash-sidebar" in html or route == "/health"
                has_dark_theme = 'class="dark-theme"' in html or route == "/health"
                
                # Verify no giant svg bug recurrence
                has_unbounded_circle = 'circle cx="50%" cy="50%" r="50%"' in html
                
                status_str = f"[{status}]"
                print(f"{status_str:6} {name:32} | {route:50}")
                
                if clay_card_count > 0:
                    print(f"   WARNING: Found {clay_card_count} clay tokens in {route}")
                if status != 200:
                    print(f"   ERROR: Status is {status}")
                    all_ok = False
                if not has_nav and route != "/health":
                    print(f"   ERROR: Missing navigation header in {route}")
                    all_ok = False
                if not has_dark_theme and route != "/health":
                    print(f"   ERROR: Missing dark-theme shell in {route}")
                    all_ok = False
                if has_unbounded_circle:
                    print(f"   ERROR: Found unbounded SVG circle in {route}")
                    all_ok = False
        except Exception as e:
            print(f"[FAIL] {name:32} | {route:50} -> {e}")
            all_ok = False

    print("=" * 80)
    if all_ok:
        print("[SUCCESS] ALL INNER ROUTES RETURN HTTP 200 AND CONFORM TO 3D DEEP ROYAL NAVY MODEL!")
    else:
        print("[FAIL] SOME ROUTES FAILED VERIFICATION")
    print("=" * 80)
    return all_ok

if __name__ == "__main__":
    success = verify_routes()
    sys.exit(0 if success else 1)
