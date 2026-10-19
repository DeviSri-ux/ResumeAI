"""
ResumeAI Live Server Inspection & Route Verification Tool
Complies with Permanent Engineering Rule:
CODE -> DATABASE -> TESTS -> FLASK SERVER -> LIVE HTTP -> BROWSER -> NAVIGATION
"""

import sys
import os
import json
import urllib.request
import urllib.error
import subprocess

def inspect_port_5000():
    """Identify the process listening on port 5000 using PowerShell."""
    try:
        ps_cmd = 'Get-NetTCPConnection -LocalPort 5000 -ErrorAction SilentlyContinue | Select-Object -First 1 OwningProcess | ConvertTo-Json'
        res = subprocess.run(['powershell', '-Command', ps_cmd], capture_output=True, text=True, timeout=10)
        data = res.stdout.strip()
        if not data:
            return None
        parsed = json.loads(data)
        pid = parsed.get('OwningProcess') if isinstance(parsed, dict) else parsed
        return pid
    except Exception as e:
        print(f"[Warning] Port 5000 inspection error: {e}")
        return None

def inspect_process(pid):
    """Retrieve process details for PID via PowerShell WMI."""
    try:
        ps_cmd = f"Get-CimInstance Win32_Process -Filter 'ProcessId = {pid}' | Select-Object ProcessId, Name, ExecutablePath, CommandLine, CreationDate | ConvertTo-Json"
        res = subprocess.run(['powershell', '-Command', ps_cmd], capture_output=True, text=True, timeout=10)
        data = res.stdout.strip()
        if not data:
            return None
        return json.loads(data)
    except Exception as e:
        print(f"[Warning] Process inspection error for PID {pid}: {e}")
        return None

def check_http_endpoint(base_url, path, expected_status=200, checks=None):
    url = f"{base_url}{path}"
    req = urllib.request.Request(url, headers={"User-Agent": "ResumeAILiveVerifier/1.0"})
    try:
        with urllib.request.urlopen(req, timeout=5) as resp:
            status = resp.status
            content = resp.read().decode('utf-8')
            passed_checks = True
            failed_reason = ""
            if checks:
                for label, target in checks.items():
                    if target not in content:
                        passed_checks = False
                        failed_reason = f"Missing '{target}' for [{label}]"
                        break
            return {
                "path": path,
                "status": status,
                "ok": (status == expected_status) and passed_checks,
                "error": failed_reason if not passed_checks else None,
                "content_len": len(content)
            }
    except urllib.error.HTTPError as e:
        return {"path": path, "status": e.code, "ok": False, "error": f"HTTP Error {e.code}"}
    except Exception as e:
        return {"path": path, "status": None, "ok": False, "error": str(e)}

def main():
    print("=" * 60)
    print("ResumeAI — Live Server & Port 5000 Diagnostic")
    print("=" * 60)

    pid = inspect_port_5000()
    if not pid:
        print("[Status] Port 5000 is NOT listening. No active Flask server detected.")
        sys.exit(1)

    print(f"[Port 5000] Active Listener PID: {pid}")
    proc_info = inspect_process(pid)
    if proc_info:
        print(f"  - Executable: {proc_info.get('ExecutablePath')}")
        print(f"  - Command:    {proc_info.get('CommandLine')}")
        print(f"  - Created:    {proc_info.get('CreationDate')}")
        is_resume_ai = "app.py" in str(proc_info.get('CommandLine', ''))
        print(f"  - Matches ResumeAI: {is_resume_ai}")
    else:
        print(f"  [Warning] Could not inspect process details for PID {pid}")

    base_url = "http://127.0.0.1:5000"
    print(f"\n[HTTP Probing] Testing live endpoints at {base_url}...")

    # 1. Health check
    health_res = check_http_endpoint(base_url, "/health")
    if health_res["ok"]:
        try:
            with urllib.request.urlopen(f"{base_url}/health", timeout=5) as r:
                health_data = json.loads(r.read().decode('utf-8'))
                print(f"  [PASS] /health (HTTP 200)")
                print(f"         Application: {health_data.get('application')} v{health_data.get('version')}")
                print(f"         Build:       {health_data.get('build')}")
                print(f"         Environment: {health_data.get('environment')}")
                print(f"         Features:    {', '.join(health_data.get('features', []))}")
        except Exception as e:
            print(f"  [WARN] /health reachable but JSON parse error: {e}")
    else:
        print(f"  [FAIL] /health: {health_res.get('error') or health_res.get('status')} (May be running pre-health-check server)")

    # 2. Core routes
    routes_to_test = [
        ("/", {"brand": "ResumeAI"}),
        ("/dashboard", {"nav": "Resume Analyzer"}),
        ("/analyzer", {"intake": "Resume Analyzer"}),
        ("/career/dashboard", {"career": "Career Intelligence"}),
        ("/study", {"study": "Universal Courses"}),
        ("/practice", {"practice": "Practice Center"}),
        ("/quiz", {"quiz": "Universal Quiz Center"}),
    ]

    all_passed = health_res["ok"]
    for path, checks in routes_to_test:
        r = check_http_endpoint(base_url, path, 200, checks)
        if r["ok"]:
            print(f"  [PASS] {path:22} (HTTP {r['status']}, {r['content_len']} bytes)")
        else:
            all_passed = False
            print(f"  [FAIL] {path:22} Error: {r['error']}")

    print("\n" + "=" * 60)
    if all_passed:
        print("[Result] SUCCESS: Live server is verified and serving current code!")
    else:
        print("[Result] ATTENTION: Server needs synchronization with latest code.")
    print("=" * 60)

if __name__ == '__main__':
    main()
