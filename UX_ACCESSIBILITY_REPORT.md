# UX & ACCESSIBILITY REPORT (MISSION 11)

**Verified Preview:** `https://zimweb-r59bpou3h-nguyenxuanquang230504-2304.vercel.app`  

---

## 1. Automated `axe-core` & Responsive Browser Verification

- **Playwright + `axe-core` (`e2e/portals.spec.ts`, `e2e/smoke.spec.ts`, `e2e/ai-assistant-and-hero.spec.ts`):**
  - Result: **`45 passed, 17 viewport-skipped, 0 failed`** in `27.8s` (Exit `0`).
  - Zero `critical` and zero `serious` accessibility violations across all 8 audited routes (`/`, `/courses`, `/lessons`, `/resources`, `/learning-method`, `/placement`, `/auth/login`, `/auth/register`).
- **Mobile (`390x844`), Tablet (`768px`), Desktop (`1440px`):**
  - Zero horizontal overflow across 12 public routes on both `chromium` and `mobile-chrome`.
  - Fixed mobile floating `"Tư vấn lộ trình"` CTA overlap with `"Về đầu trang ↑"` (`overlaps: false` verified on `dpl_E5FLVisJLvus827TNkW8oHw9SpTj`).
  - Fixed AI Consultation Modal chip scrollbar clipping (`flex-wrap`) and long unbroken string overflow (`break-words [overflow-wrap:anywhere]`).
  - Replaced dead `#terms` / `#privacy` anchors on `/auth/register` with accessible `role="dialog"` legal modals.
  - Added branded `not-found.tsx` for `/non-existent-page-xyz`.
