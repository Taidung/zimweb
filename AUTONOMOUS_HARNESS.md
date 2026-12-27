# ZIM WEB — AUTONOMOUS ENGINEERING HARNESS (AUTONOMOUS_HARNESS.md)

**Project:** ZIM WEB  
**Workspace:** `D:\quang_nguyen_ptit\zimwweb`  
**Budget Policy:** **STRICTLY 0 VND** (Free-Tier & Local Runtime Only)  
**Target State:** `ZERO-COST ARCHITECTURE — CONTROLLED PILOT READY (NOT PRODUCTION READY)`

---

## 1. MANDATORY SESSION STARTUP SEQUENCE
At the start of any new Antigravity session:
1. Read `AUTONOMOUS_HARNESS.md`, `PROJECT_STATE.md`, `TASK_QUEUE.md`, `VERIFICATION_MATRIX.md`, `KNOWN_ISSUES.md`, `WORKLOG.md`, `ZERO_COST_ARCHITECTURE.md`, `FREE_TIER_QUOTA_MATRIX.md`, and `COST_RISK_REGISTER.md`.
2. Inspect Git state (`git branch --show-current; git rev-parse HEAD; git status -s`).
3. Verify CLI + MCP availability (`vercel --version`, `gh auth status`, `supabase --version`, `supabase_mcp:get_project` on `nyljdgkmmfuthfioyscx`).
4. Select the highest-priority unblocked task in `TASK_QUEUE.md`.

## 2. ONE-LINE RESUME COMMAND
```powershell
cd D:\quang_nguyen_ptit\zimwweb; git status -s; git rev-parse HEAD; python -m pytest tests/test_zero_cost_guard.py tests/test_mission_12_teacher_ai_separation.py -q
```

## 3. STRICT APPROVAL GATES (STOP & ASK PO)
- Any paid service, billing activation, or plan upgrade (> 0 VND).
- Production deployment (`vercel --prod`).
- Destructive SQL or Supabase DDL / RLS / `GRANT` / `REVOKE` migrations.
- Live payment gateway credentials or real-money transactions.
- Inviting real external students or sharing PII externally.
