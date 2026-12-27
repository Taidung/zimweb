# ZIM WEB — AUTOMATED TESTING STANDARD (AUTOMATED_TESTING_STANDARD.md)

**Project:** ZIM WEB  
**Pytest Config:** `pytest.ini` (`pythonpath = .`, `testpaths = tests`, markers: `fast`, `cloud`, `rag`, `slow`)  
**Budget:** **0 VND**

---

## 1. THREE-TIER TESTING PIPELINE

| Tier | Trigger | Command | Measured Duration | Scope |
| :--- | :--- | :--- | :---: | :--- |
| **Tier 1: Fast Preflight** | Every code edit / pre-commit | `powershell -ExecutionPolicy Bypass -File scripts/vibe-preflight.ps1` | **24.19s** (`VERIFIED`) | `npm run typecheck`, `npm test` (Vitest 19/19), `pytest` (guard + educational intelligence 8/8), `gitleaks` (`0 leaks`) |
| **Tier 2: Targeted Domain + Build** | Feature completion | `npm run build` + `pytest tests/test_<domain>.py -q` | ~15–25s | Next.js 20/20 route compile + domain backend tests |
| **Tier 3: Full Release Regression** | Mission handover / Preview | `python -m pytest tests/ -q` + `npx playwright test e2e/portals.spec.ts e2e/smoke.spec.ts e2e/ai-assistant-and-hero.spec.ts` | `125.41s` + `20.0s` (`VERIFIED`) | All 214 backend tests + 60 Playwright tests (44 passed, 16 viewport-skipped) + `axe-core` WCAG 2A/2AA |

## 2. NON-NEGOTIABLE TESTING RULES
- Never weaken assertions merely to obtain a green pass.
- Always report `passed`, `failed`, and `skipped` separately (never count viewport-skipped tests as passed).
- Separate deterministic unit tests, mocked error/timeout tests, and live cloud/Gemini integration tests.
