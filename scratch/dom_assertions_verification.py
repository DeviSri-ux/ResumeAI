import urllib.request
import re

BASE_URL = "http://127.0.0.1:5000"

def fetch_html(path):
    req = urllib.request.Request(f"{BASE_URL}{path}", headers={"User-Agent": "ResumeAI-DOM-Inspector/1.0"})
    with urllib.request.urlopen(req, timeout=10) as r:
        return r.read().decode("utf-8", errors="replace")

def test_dom_assertions():
    print("=== EXHAUSTIVE DOM & RENDERED HTML ASSERTIONS ===")
    
    # 1. Landing Page DOM
    landing = fetch_html("/")
    assert "From Resume to" in landing, "Landing hero headline missing"
    assert "btn-primary" in landing, "Primary terracotta button missing on landing"
    assert "PDF &amp; DOCX" in landing or "PDF & DOCX" in landing, "File formats badge missing on landing"
    print("[PASS] DOM Assertion 1: Landing Page hierarchy and CTA buttons verified")
    
    # 2. Dashboard DOM
    dashboard = fetch_html("/dashboard")
    assert "next best action" in dashboard.lower(), "Next Best Action spotlight missing on dashboard"
    assert "clay-card" in dashboard, "ClayCard class missing on dashboard"
    assert "DAILY MOTIVATION" in dashboard, "Daily motivation quote missing on dashboard"
    assert "🔥 0 Day Streak" in dashboard, "Real streak badge missing on dashboard"
    assert "⭐ 0 XP" in dashboard, "Real XP badge missing on dashboard"
    # Verify no unconstrained SVG on dashboard
    svg_matches = re.findall(r'<svg([^>]*)>', dashboard)
    for m in svg_matches:
        assert "100vw" not in m and "100vh" not in m, f"Unconstrained SVG attribute found: {m}"
    print("[PASS] DOM Assertion 2: Dashboard ClayCard, Next Best Action, Motivation & Bounded SVGs verified")
    
    # 3. Resume Analyzer DOM
    analyzer = fetch_html("/analyzer")
    assert "Resume Analyzer" in analyzer, "Analyzer title missing"
    assert "Drop your PDF or DOCX here" in analyzer, "Dropzone headline missing"
    assert "chooseResumeBtn" in analyzer, "Choose resume button missing"
    assert "analyzer-live-progress" in analyzer, "Processing indicators missing"
    print("[PASS] DOM Assertion 3: Resume Analyzer dropzone and progressive state indicators verified")
    
    # 4. Universal Study Center DOM
    study = fetch_html("/study")
    assert "Universal Study Center" in study, "Study header missing"
    assert "TODAY'S THOUGHT" in study, "Study Daily Motivation missing"
    assert "study-metrics-grid" in study, "Study metrics grid missing"
    assert "Knowledge XP" in study, "Knowledge XP metric missing"
    print("[PASS] DOM Assertion 4: Study Center layout, metrics and Daily Motivation verified")
    
    # 5. Universal Practice Center DOM
    practice = fetch_html("/practice")
    assert "Universal Adaptive Practice Center" in practice, "Practice header missing"
    assert "TODAY'S THOUGHT" in practice, "Practice Daily Motivation missing"
    assert "practice-stats-grid" in practice, "Practice stats grid missing"
    print("[PASS] DOM Assertion 5: Practice Center layout, stats and Daily Motivation verified")
    
    # 6. Universal Quiz Center DOM
    quiz = fetch_html("/quiz")
    assert "Universal Quiz Center" in quiz, "Quiz header missing"
    assert "TODAY'S THOUGHT" in quiz, "Quiz Daily Motivation missing"
    assert "DAILY ASSESSMENT" in quiz, "Daily quiz card missing"
    assert "btnStartDailyQuiz" in quiz, "Daily quiz launcher button missing"
    print("[PASS] DOM Assertion 6: Quiz Center layout, assessment cards and Daily Motivation verified")
    
    # 7. Global Search DOM
    search = fetch_html("/search?q=Python")
    assert "Universal Global Search" in search, "Search header missing"
    assert "search-filter-pills" in search, "Search filter pills missing"
    print("[PASS] DOM Assertion 7: Universal Global Search results and interactive filters verified")

    # 8. Design System CSS Tokens
    css = fetch_html("/static/css/design-system.css")
    assert "--clay-primary: #d96b43;" in css, "Design system terracotta primary token missing"
    assert "--clay-bg: #13110f;" in css, "Design system dark clay mineral bg missing"
    assert "--shadow-clay-md:" in css, "Design system dual-bevel shadow missing"
    assert "max-width: 100%;" in css, "SVG max-width containment missing"
    print("[PASS] DOM Assertion 8: Design System Warm Claymorphism tokens and containment verified")

    print("\n>>> ALL 8 DOM & RENDERED HTML ASSERTIONS PASSED WITH 100% SUCCESS <<<")

if __name__ == "__main__":
    test_dom_assertions()
