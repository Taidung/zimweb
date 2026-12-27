# COURSE ELIGIBILITY TEST REPORT

**Date:** 2026-11-25  
**Preview Verified:** `https://zimweb-lea9ggiij-nguyenxuanquang230504-2304.vercel.app` (`dpl_3z4bTdy1JowqVqCgUtt1v2dR5YdH`)  

---

## 1. Automated & Live Verification Results

| Test Suite / Check | Result | Scope |
| :--- | :--- | :--- |
| **`python -m pytest tests/ -q` (Full Backend Suite)** | **220 passed, 0 failed, 0 skipped** (`161.02s`, Exit `0`) | Full 220-test suite including `test_consultation_service.py` + `test_zero_cost_guard.py` + `test_13_tutor_chat_grounded_response` (`15/15` post-polish rerun in `7.80s`) |
| **`verify_m14_parity.py` (Preview vs FastAPI Parity)** | **12 / 12 `PARITY=True`** (`dpl_3z4bTdy1JowqVqCgUtt1v2dR5YdH`) | Overall `2.0`, `3.0` (boundary), `3.5`, `4.0`, `4.5`, `5.0`, `6.0`, `unknown`, `L5/R4.5/W3.5/S3`, `S3.0`, `4x4.0`, prompt injection |
| **`npm run typecheck` + `vitest run` + `next build`** | **PASS** (`tsc` Exit `0`, Vitest **19/19** `5.19s`, `next build` **20/20** routes) | Full frontend compile & unit gate |
| **Playwright (`e2e/portals.spec.ts`, `smoke.spec.ts`, `ai-assistant-and-hero.spec.ts`)** | **46 passed, 18 viewport-skipped, 0 failed** (`33.2s`, Exit `0`) | All 18 skips classified `VIEWPORT_NOT_APPLICABLE` (`isMobile` / `!isMobile`), `0` critical/serious `axe-core` violations |
| **`gitleaks git --redact --no-banner`** | **PASS** (`23 commits scanned`, `0` leaks) | Zero exposed secrets |
