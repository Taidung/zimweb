# PLAYWRIGHT SKIP AUDIT (MISSION 13 — PART 3)

**Playwright Run:** `npx playwright test e2e/ai-assistant-and-hero.spec.ts e2e/smoke.spec.ts e2e/portals.spec.ts --reporter=list` -> **46 passed, 18 skipped, 0 failed** in `36.4s` (Exit `0`).

| Test Group | Count | Project Skipped On | Classification | User Impact | Resolution |
| :--- | :---: | :--- | :--- | :--- | :--- |
| `e2e/ai-assistant-and-hero.spec.ts` (Hero viewport matrix, 8-case AI Assistant, `/learning-method` modal, Mission 12 6-viewport & discovery) | 4 | `mobile-chrome` (`isMobile`) | `VIEWPORT_NOT_APPLICABLE` | None — tests already resize across `320px`–`1440px` on `chromium` | Accepted; full coverage verified on `chromium` |
| `e2e/portals.spec.ts` (Student/Teacher/Admin 3-portal RBAC + `403` + Course→Voucher) | 4 | `mobile-chrome` (`isMobile`) | `VIEWPORT_NOT_APPLICABLE` | Low — mobile portal layouts separately checked in smoke/responsive tests | Accepted; 3-portal RBAC runs on `chromium` |
| `e2e/smoke.spec.ts:49` (Mobile 390px navigation drawer) | 1 | `chromium` (`!isMobile`) | `VIEWPORT_NOT_APPLICABLE` | None — mobile-only drawer test runs on `mobile-chrome` | Accepted; verified on `mobile-chrome` |
| `e2e/smoke.spec.ts:66` (Desktop public header consistency) | 1 | `mobile-chrome` (`isMobile`) | `VIEWPORT_NOT_APPLICABLE` | None — desktop header flow | Accepted; mobile drawer tested separately |
| `e2e/smoke.spec.ts:97` (`axe-core` critical accessibility audit across 8 routes) | 8 | `mobile-chrome` (`isMobile`) | `VIEWPORT_NOT_APPLICABLE` | None — DOM/WCAG structure audited on all 8 routes in `chromium` | Accepted; 0 critical/serious violations |

**Total:** `4 + 4 + 1 + 1 + 8 = 18` skips — **0 `UNJUSTIFIED_SKIP`**.
