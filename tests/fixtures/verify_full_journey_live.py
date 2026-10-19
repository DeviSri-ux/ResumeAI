import urllib.request
import urllib.parse
import json
import re

BASE_URL = "http://127.0.0.1:5000"

def test_journey():
    print("=" * 60)
    print("VERIFYING LIVE RESUMEAI PLATFORM JOURNEY")
    print("=" * 60)

    # -------------------------------------------------------------
    # Step 1 & 2: GET /dashboard
    # -------------------------------------------------------------
    print("\n[Step 1 & 2] Fetching http://127.0.0.1:5000/dashboard...")
    req = urllib.request.Request(f"{BASE_URL}/dashboard")
    with urllib.request.urlopen(req) as resp:
        assert resp.status == 200, f"Expected 200, got {resp.status}"
        html = resp.read().decode('utf-8')
        print("  -> Status 200 OK")
        assert "CAREER" in html and "INTELLIGENCE" in html, "Sidebar brand missing"
        print("  -> Personal Career Hub verified")

    # -------------------------------------------------------------
    # Step 3: Confirm Resume Analyzer is FIRST and PRIMARY process
    # -------------------------------------------------------------
    print("\n[Step 3] Confirming Resume Analyzer is first & primary...")
    assert "FIRST &bull; PRIMARY PROCESS" in html, "Missing PRIMARY PROCESS badge"
    assert "Resume Analyzer" in html, "Missing Resume Analyzer title"
    assert "Upload your resume and unlock your personalized career journey." in html
    assert 'id="dashHeroAnalyzeBtn"' in html, "Missing hero analyze button"
    assert "Analyze My Resume" in html, "Missing Analyze My Resume CTA"
    print("  -> Resume Analyzer primary hero confirmed")

    # Check 10-step flow
    assert "1. Resume Analyzer" in html and "Start Here" in html
    assert "2. Career Intelligence" in html
    assert "3. Career Roadmap" in html
    assert "4. Study Center" in html
    assert "5. Practice Center" in html
    assert "6. Daily Quiz" in html
    assert "7. Resume Improvements" in html
    assert "8. Progress" in html
    assert "9. Streak / XP / Rewards" in html
    assert "10. Notifications" in html
    print("  -> 10-Step Product Flow confirmed")

    # Check Gamification Strip
    assert "0 Day Streak" in html
    assert "0 XP" in html
    assert "Complete your first learning activity today to start your streak!" in html
    print("  -> Gamification status (Streak & XP) confirmed")

    # Check Quote Banner
    assert 'id="dashQuoteContainer"' in html
    assert "DAILY MOTIVATION" in html
    print("  -> Daily Motivational Quote banner confirmed")

    # -------------------------------------------------------------
    # Step 4 & 5: GET /analyzer (The new modern Resume Analyzer UI)
    # -------------------------------------------------------------
    print("\n[Step 4 & 5] Fetching http://127.0.0.1:5000/analyzer...")
    req_analyzer = urllib.request.Request(f"{BASE_URL}/analyzer")
    with urllib.request.urlopen(req_analyzer) as resp:
        assert resp.status == 200, f"Expected 200, got {resp.status}"
        analyzer_html = resp.read().decode('utf-8')
        print("  -> Status 200 OK")
        assert "Resume Analyzer" in analyzer_html
        assert "Turn your resume into a personalized career plan." in analyzer_html
        assert "Upload Your Resume" in analyzer_html
        assert "Drop your PDF or DOCX here" in analyzer_html
        assert "Choose Resume" in analyzer_html
        assert "PDF" in analyzer_html and "DOCX" in analyzer_html
        assert "Target Job Role" in analyzer_html
        assert "Analyze My Resume" in analyzer_html
        assert "Return to Dashboard" in analyzer_html
        assert "href=\"/dashboard\"" in analyzer_html
        print("  -> Modern Resume Analyzer page (/analyzer) verified with Return to Dashboard link")

    # -------------------------------------------------------------
    # Step 6 & 7: Upload real PDF to /analyze
    # -------------------------------------------------------------
    print("\n[Step 6 & 7] Testing resume submission to /analyze...")
    boundary = "----WebKitFormBoundary7MA4YWxkTrZu0gW"
    sample_pdf_bytes = b"%PDF-1.4\n1 0 obj\n<< /Type /Catalog /Pages 2 0 R >>\nendobj\n2 0 obj\n<< /Type /Pages /Kids [3 0 R] /Count 1 >>\nendobj\n3 0 obj\n<< /Type /Page /Parent 2 0 R /MediaBox [0 0 612 792] /Contents 4 0 R >>\nendobj\n4 0 obj\n<< /Length 120 >>\nstream\nBT\n/F1 12 Tf\n100 700 Td\n(Alex Rivera - Senior Python Engineer - Skills: Python, SQL, Docker, FastAPI, AWS) Tj\nET\nendstream\nendobj\nxref\n0 5\n0000000000 65535 f \n0000000010 00000 n \n0000000060 00000 n \n00000000117 00000 n \n00000000212 00000 n \ntrailer\n<< /Size 5 /Root 1 0 R >>\nstartxref\n382\n%%EOF"
    
    parts = []
    # file part
    parts.append(f"--{boundary}\r\nContent-Disposition: form-data; name=\"resume_file\"; filename=\"alex_rivera_resume.pdf\"\r\nContent-Type: application/pdf\r\n\r\n".encode('utf-8'))
    parts.append(sample_pdf_bytes)
    parts.append(b"\r\n")
    # target_role part
    parts.append(f"--{boundary}\r\nContent-Disposition: form-data; name=\"target_role\"\r\n\r\nPython Developer\r\n".encode('utf-8'))
    # job_description part
    parts.append(f"--{boundary}\r\nContent-Disposition: form-data; name=\"job_description\"\r\n\r\nSeeking a Python Developer with Docker and SQL experience.\r\n".encode('utf-8'))
    parts.append(f"--{boundary}--\r\n".encode('utf-8'))
    
    body = b"".join(parts)
    upload_req = urllib.request.Request(
        f"{BASE_URL}/analyze",
        data=body,
        headers={
            "Content-Type": f"multipart/form-data; boundary={boundary}",
            "X-Requested-With": "XMLHttpRequest"
        }
    )
    with urllib.request.urlopen(upload_req) as resp:
        assert resp.status == 200
        res_json = json.loads(resp.read().decode('utf-8'))
        assert res_json.get('success') is True
        sub_id = res_json['submission_id']
        print(f"  -> Upload succeeded! Submission ID: {sub_id}")

    # -------------------------------------------------------------
    # Step 8: Confirm Analysis Report uses the new visual language
    # -------------------------------------------------------------
    print(f"\n[Step 8] Fetching analysis report for {sub_id}...")
    req_report = urllib.request.Request(f"{BASE_URL}/analyze?id={sub_id}")
    with urllib.request.urlopen(req_report) as resp:
        assert resp.status == 200
        report_html = resp.read().decode('utf-8')
        assert "1. Resume Overview" in report_html
        assert "Resume Health" in report_html
        assert "2. Recruiter Review" in report_html
        assert "3. Keyword Analysis" in report_html
        assert "4. Skills Analysis" in report_html
        assert "5. Structure Review" in report_html
        assert "6. Improvement Suggestions" in report_html
        assert "Return to Dashboard" in report_html
        assert 'href="/dashboard"' in report_html
        print("  -> Analysis report verified with modern cards, all sections, and Return to Dashboard link")

    # -------------------------------------------------------------
    # Step 9 & 10: Click Return to Dashboard -> /dashboard
    # -------------------------------------------------------------
    print(f"\n[Step 9 & 10] Returning to /dashboard?id={sub_id}...")
    req_dash_sub = urllib.request.Request(f"{BASE_URL}/dashboard?id={sub_id}")
    with urllib.request.urlopen(req_dash_sub) as resp:
        assert resp.status == 200
        sub_dash_html = resp.read().decode('utf-8')
        assert "Welcome back," in sub_dash_html
        assert "Active Resume:" in sub_dash_html
        assert "Python Developer" in sub_dash_html
        print("  -> Return to Dashboard with active submission verified")

    # -------------------------------------------------------------
    # Step 11: Motivational Quote background image verified in CSS
    # -------------------------------------------------------------
    print("\n[Step 11] Verifying quote background image...")
    req_css = urllib.request.Request(f"{BASE_URL}/static/css/style.css")
    with urllib.request.urlopen(req_css) as resp:
        css_text = resp.read().decode('utf-8')
        assert "quote-bg.jpg" in css_text
        assert ".dash-quote-container" in css_text
        print("  -> CSS contains quote-bg.jpg on .dash-quote-container")

    # Check image file is accessible
    req_img = urllib.request.Request(f"{BASE_URL}/static/images/quote-bg.jpg")
    with urllib.request.urlopen(req_img) as resp:
        assert resp.status == 200
        print(f"  -> Static quote-bg.jpg served successfully (Length: {len(resp.read())} bytes)")

    print("\n" + "=" * 60)
    print("ALL 11 STEPS OF THE USER JOURNEY VERIFIED SUCCESSFULLY!")
    print("=" * 60)

if __name__ == '__main__':
    test_journey()
