# Live Server Verification & Architecture Rule

This workspace rule enforces the permanent ResumeAI verification standard:

1. **Single Server on 127.0.0.1:5000**:
   - Only one instance of ResumeAI may listen on port 5000.
   - Inspect PID and command line before terminating any process.
   - Never terminate unrelated processes.

2. **Pipeline Invariant**:
   - Verification must pass across:
     `CODE -> DATABASE -> TESTS -> FLASK SERVER -> LIVE HTTP -> BROWSER -> NAVIGATION`

3. **Health & Build Endpoint**:
   - `GET /health` must return HTTP 200 with status, version, build ID, and feature flags.
   - No sensitive tokens or secrets may be exposed.

4. **Stale Server Detection**:
   - If live behavior differs from current source code, halt feature changes and synchronize the active Flask process.
