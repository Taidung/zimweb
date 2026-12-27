# ZIM WEB — VIBE ENGINEERING WORKFLOW (VIBE_ENGINEERING_WORKFLOW.md)

**Project:** ZIM WEB  
**Budget:** **0 VND** (Strict Free-Tier & Local Runtime)  
**Pipeline:** `DISCOVER → SPECIFY → PLAN → IMPLEMENT → TEST → BROWSER VERIFY → REVIEW → INTEGRATE → COMMIT → PREVIEW VERIFY`

---

## 1. END-TO-END WORKFLOW STAGES

1. **DISCOVER:** Read `AUTONOMOUS_HARNESS.md`, `PROJECT_STATE.md`, `TASK_QUEUE.md`, inspect `git status -s` & `git rev-parse HEAD`, and verify CLI/MCP via `scripts/verify-toolchain.ps1` + `supabase_mcp:get_project`.
2. **SPECIFY:** Define user/business requirement, current vs. expected behavior, affected files, dependencies, and acceptance criteria.
3. **PLAN:** Partition work into non-overlapping file ownership (parallelize only independent read/write work; serialize conflicting edits).
4. **IMPLEMENT:**
   - **Frontend (`frontend/src/`):** Reuse existing Tailwind tokens, `Header`, `Footer`, `RoleSidebar`, `Topbar`, `AuthGuard`, `ThemeProvider`, `apiClient`; maintain WCAG AA contrast (`>= 4.5:1` normal, `>= 3:1` large) and Light/Dark/System parity.
   - **Backend (`services/ai_knowledge/`):** Maintain `/api/v1/*` contracts, `free_tier_guard.py` (`12 RPM`, allowlist, public-only cache), ZIM-12 Teacher-AI separation, and `NOT_ASSESSED` honesty.
   - **Database (`supabase/migrations/`):** Non-destructive SQL only; **Tier 3 PO approval required** before any DDL (`apply_migration`), RLS, or `GRANT`/`REVOKE`.
5. **TEST (Tiered):**
   - **Tier 1 — Fast Preflight (`scripts/vibe-preflight.ps1`, `< 25s`):** `npm run typecheck`, `npm test` (Vitest), `pytest tests/test_zero_cost_guard.py tests/test_mission_09_educational_intelligence.py -q`, `gitleaks git --redact --no-banner`.
   - **Tier 2 — Full Regression (before major release/handover):** `python -m pytest tests/ -q`, `npm run build`.
6. **BROWSER VERIFY:** `npx playwright test e2e/portals.spec.ts e2e/smoke.spec.ts e2e/ai-assistant-and-hero.spec.ts` (Desktop + Mobile `390px` + `axe-core` WCAG 2A/2AA `0 critical / 0 serious`).
7. **REVIEW:** Inspect `git diff`, check for duplicated logic, secret leaks, or ungrounded AI claims.
8. **INTEGRATE & COMMIT:** Update `PROJECT_STATE.md`, `TASK_QUEUE.md`, `WORKLOG.md`; commit cleanly excluding `.env*` and `supabase/.temp/*`.
9. **PREVIEW VERIFY:** Deploy **Preview only** (`vercel deploy ./frontend --yes`, NEVER `--prod` without PO approval) and verify live endpoints + Playwright.
