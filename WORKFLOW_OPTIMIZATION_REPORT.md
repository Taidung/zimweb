# ZIM WEB — WORKFLOW OPTIMIZATION REPORT (WORKFLOW_OPTIMIZATION_REPORT.md)

**Project:** ZIM WEB  
**Date:** 2026-11-25  
**Budget:** **0 VND**  
**Status:** **`VERIFIED`**

---

## 1. EXISTING WORKFLOW BOTTLENECKS IDENTIFIED
1. **Bare `pytest` Invocation Failure:** Running `pytest` directly without `python -m pytest` failed with `ModuleNotFoundError: No module named 'services'` because no `pytest.ini` configured `pythonpath = .`.
2. **Slow Inner Feedback Loop:** Every small edit required manually chaining `tsc --noEmit`, `npm test`, `python -m pytest` (`125.41s`), and `gitleaks`, encouraging either slow cycles or skipped checks.
3. **Undocumented Agent Boundaries:** Parallel edits risked conflicting changes across shared contracts (`models.py`, `route.ts`, `TASK_QUEUE.md`).

## 2. IMPROVEMENTS IMPLEMENTED
- Created [`pytest.ini`](file:///D:/quang_nguyen_ptit/zimwweb/pytest.ini) with `pythonpath = .`, `testpaths = tests`, and tiered markers (`fast`, `cloud`, `rag`, `slow`).
- Created [`scripts/vibe-preflight.ps1`](file:///D:/quang_nguyen_ptit/zimwweb/scripts/vibe-preflight.ps1) combining `npm run typecheck`, `npm test` (Vitest), fast deterministic `pytest`, and `gitleaks` into a single `0 VND` gate.
- Authored [`VIBE_ENGINEERING_WORKFLOW.md`](file:///D:/quang_nguyen_ptit/zimwweb/VIBE_ENGINEERING_WORKFLOW.md), [`AGENT_ROLES.md`](file:///D:/quang_nguyen_ptit/zimwweb/AGENT_ROLES.md), [`TASK_EXECUTION_STANDARD.md`](file:///D:/quang_nguyen_ptit/zimwweb/TASK_EXECUTION_STANDARD.md), [`AUTOMATED_TESTING_STANDARD.md`](file:///D:/quang_nguyen_ptit/zimwweb/AUTOMATED_TESTING_STANDARD.md), and [`CLI_MCP_INVENTORY.md`](file:///D:/quang_nguyen_ptit/zimwweb/CLI_MCP_INVENTORY.md).

## 3. BEFORE / AFTER MEASURABLE METRICS
- **Bare `pytest` invocation:** Before = `FAILED` (`ModuleNotFoundError`) → After = `PASS` (`8 passed in 8.82s` directly via `pytest`).
- **Inner-loop verification time:** Before = `~150s+` (full cloud pytest + Playwright) → After = **`24.19s`** (`vibe-preflight.ps1`: `tsc` + Vitest `19/19` + fast `pytest` `8/8` + `gitleaks` `0 leaks`).

## 4. REMAINING BOTTLENECKS
- Full cloud regression (`tests/`, `125.41s`) still depends on live Supabase Cloud & Gemini Free Tier latency/quota.
- Vercel Preview still uses Next.js Edge fallback (`BACKEND_API_URL` unset on 0-VND Hobby tier).
