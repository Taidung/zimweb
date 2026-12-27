# END-TO-END USER JOURNEY REPORT (MISSION 10)

**Target Preview:** `https://zimweb-ge3i5vrzk-nguyenxuanquang230504-2304.vercel.app`  
**Verification Date:** 2026-11-25  

---

## 1. User Journey Verification Matrix

| Role | Journey / Step | Evidence Source | Status |
| :--- | :--- | :--- | :--- |
| **Guest** | Homepage Hero & CTAs across `1440px` / `768px` / `390px` | `e2e/ai-assistant-and-hero.spec.ts` | `VERIFIED` |
| **Guest** | Public Navigation consistency (no unauthenticated Student/Teacher portal links) | `e2e/smoke.spec.ts` | `VERIFIED` |
| **Guest** | AI Learning Assistant 8-case Q&A + `/learning-method` modal | `e2e/ai-assistant-and-hero.spec.ts` | `VERIFIED` |
| **Guest** | Course Catalog (`/courses`) -> Course Detail (`/courses/[slug]`) -> `WELCOME10` 10% voucher display | `e2e/portals.spec.ts` + `guestConversion.test.tsx` | `VERIFIED` |
| **Guest** | Placement Test (`/placement` -> `/placement/results`) & 4-Skill Lessons (`/lessons/*`) | `e2e/smoke.spec.ts` + `test_mission_11_placement_and_catalog.py` | `VERIFIED` |
| **Student** | Login (`/auth/login`) -> `/portal/student` -> Orders tab (`Đơn Hàng`) | `e2e/portals.spec.ts` (live Preview) | `VERIFIED` |
| **Student** | Personalized Learning Plan, Speaking/Writing/Reading/Listening AI Tutor, Citations | `test_pilot_e2e_scenarios.py` + `tests/` (`214/214`) | `VERIFIED` (Backend API) |
| **Student** | Unauthorized access guard on `/portal/teacher` & `/portal/admin` (`403 Forbidden`) | `e2e/portals.spec.ts` (live Preview) | `VERIFIED` |
| **Teacher** | Login -> `/portal/teacher` (`Thầy Trần Gia Huy`), ZIM-12 separation verified | `e2e/portals.spec.ts` + `test_mission_12_teacher_ai_separation.py` | `VERIFIED` |
| **Teacher** | Unauthorized access guard on `/portal/student` & `/portal/admin` (`403 Forbidden`) | `e2e/portals.spec.ts` (live Preview) | `VERIFIED` |
| **Admin** | Login -> `/portal/admin` (`Đối Soát Thanh Toán QR`, `Xác Minh Email & SMTP`) | `e2e/portals.spec.ts` (live Preview) | `VERIFIED` |
| **Admin** | Unauthorized access guard on `/portal/student` & `/portal/teacher` (`403 Forbidden`) | `e2e/portals.spec.ts` (live Preview) | `VERIFIED` |
| **Commerce** | Real-money VNPay / SePay live bank settlement | Blocked by 0 VND Zero-Cost Policy | `BLOCKED` |

---

## 2. Regression Test Evidence

- **Playwright Live Preview Run:**
  - Command: `npx playwright test e2e/portals.spec.ts e2e/smoke.spec.ts e2e/ai-assistant-and-hero.spec.ts --reporter=list`
  - Result: **`45 passed, 17 skipped (viewport-specific), 0 failed`** in `30.2s` (Exit `0`).
- **Backend Full Pytest Suite:**
  - Command: `python -m pytest tests/ -q`
  - Result: **`214 passed, 0 failed, 0 skipped`** in `153.41s` (Exit `0`).
- **Frontend Unit Tests & Typecheck:**
  - `tsc --noEmit`: Exit `0`
  - `vitest run`: **`19 passed, 0 failed`** in `4.12s`
