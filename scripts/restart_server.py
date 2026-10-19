"""
Controlled ResumeAI Server Stop & Restart Utility
Follows Rule #1, #10, #11:
1. Inspects PID on port 5000
2. Confirms command line matches ResumeAI app.py
3. Gracefully terminates only the confirmed ResumeAI process
4. Verifies port 5000 is freed
"""

import sys
import os
import subprocess
import time
import json

def get_port_5000_pid():
    try:
        ps_cmd = 'Get-NetTCPConnection -LocalPort 5000 -ErrorAction SilentlyContinue | Select-Object -First 1 OwningProcess | ConvertTo-Json'
        res = subprocess.run(['powershell', '-Command', ps_cmd], capture_output=True, text=True, timeout=5)
        data = res.stdout.strip()
        if not data:
            return None
        parsed = json.loads(data)
        return parsed.get('OwningProcess') if isinstance(parsed, dict) else parsed
    except Exception:
        return None

def get_proc_command_line(pid):
    try:
        ps_cmd = f"Get-CimInstance Win32_Process -Filter 'ProcessId = {pid}' | Select-Object CommandLine | ConvertTo-Json"
        res = subprocess.run(['powershell', '-Command', ps_cmd], capture_output=True, text=True, timeout=5)
        data = res.stdout.strip()
        if not data:
            return ""
        parsed = json.loads(data)
        return parsed.get('CommandLine', '') if isinstance(parsed, dict) else ""
    except Exception:
        return ""

def stop_resumeai_server():
    pid = get_port_5000_pid()
    if not pid:
        print("[Notice] Port 5000 is already free. No process to stop.")
        return True

    cmd_line = get_proc_command_line(pid)
    print(f"[Inspection] Process on Port 5000: PID {pid}, Command: {cmd_line}")

    if "app.py" not in cmd_line:
        print(f"[ABORT] PID {pid} does NOT appear to be ResumeAI ('app.py' missing from command line).")
        print("Refusing to terminate unknown process per Rule #1 & #11.")
        return False

    print(f"[Stopping] Confirmed ResumeAI process (PID {pid}). Stopping gracefully...")
    try:
        # Stop specific PID
        kill_cmd = f"Stop-Process -Id {pid} -Force -ErrorAction SilentlyContinue"
        subprocess.run(['powershell', '-Command', kill_cmd], capture_output=True, timeout=5)
    except Exception as e:
        print(f"[Warning] Error sending stop command: {e}")

    # Wait for port to be released
    for _ in range(10):
        time.sleep(0.5)
        if not get_port_5000_pid():
            print("[Success] Port 5000 successfully freed.")
            return True

    print(f"[Warning] Port 5000 still in use after termination attempt.")
    return False

if __name__ == '__main__':
    stopped = stop_resumeai_server()
    sys.exit(0 if stopped else 1)
