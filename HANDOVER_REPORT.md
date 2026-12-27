# ZIM WEB — PROJECT HANDOVER REPORT

**Date:** 2026-12-09  
**Product Baseline:** V5.6 — `MULTI-ROLE QA, UX AUDIT & 4-SKILL AI LEARNING OPTIMIZATION (CLOUD VERIFIED)`  
**Status:** `READY FOR FINAL PRODUCT HANDOVER & CONTROLLED PILOT` (0 VND Free-Tier Infrastructure)  
**Repository:** `https://github.com/nguyenxuanquang230504-design/zimweb` (`origin/main`, V5.6 feature commit `78fe2ed`)

---

## 1. Live Cloud Infrastructure & Access

| Component | Provider / Region | Live Endpoint / ID | Status |
| :--- | :--- | :--- | :---: |
| **Frontend (Next.js 15+)** | Vercel Preview | https://zimweb-fh408eoyl-nguyenxuanquang230504-2304.vercel.app (`dpl_FdRBj84MB88QB3jDwUrr2SGiCHmP`) | **`READY`** |
| **Backend API (FastAPI)** | Render Free (Oregon, US) | https://zimweb-us.onrender.com (`srv-dc7u66uc6qcc73dllf9g`, `gemini-3.5-flash-lite`) | **`LIVE`** |
| **Database & Auth** | Supabase Cloud (Singapore) | Project `nyljdgkmmfuthfioyscx` (PostgreSQL 17.12 GA, 61/61 tables RLS, 111 policies, 4 buckets; existing dataset preserved untouched per Owner decision) | **`LIVE`** |
| **Demo Accounts** | Fictional Seeded Directory | See [`docs/DEMO_ACCOUNTS.md`](file:///D:/quang_nguyen_ptit/zimwweb/docs/DEMO_ACCOUNTS.md) | **`VERIFIED`** |

---

## 2. Core Implemented Capabilities (`VERIFIED`)

1. **Public Site, Courses & 30-Minute Guest Placement (`/`, `/courses`, `/placement`):**
   - Unified **Lớp Hybrid (Giảng viên tối đa 8 HV/lớp + Luyện tập AI 24/7)** across 6 official IELTS courses (`"AI Self-Study"` removed from UI/agents) and single non-stackable `WELCOME10` voucher.
   - 30-minute Placement Test (`BP-QUICK-30M-V1`) across 4 skills with reload-persistent `section_results`, spam/blank calibration, and honest `NOT_ASSESSED` when Speaking mic is unused.
   - Tablet `1100px` navigation drawer, desktop/mobile responsive layout (`0` horizontal overflow), and consistent `/auth/reset-password` flow.
2. **4-Skill AI Learning Center & Personalized Student Portal (`/portal/student`):**
   - Full 4 IELTS skills inside `Phòng Học AI (24/7)`: **Writing** (`WritingPracticeStudio.tsx` Task 1 with data tables + Task 2), **Speaking** (`SpeakingPracticeStudio.tsx` Part 1–3, VU meter, WPM, Gemini STT, `Pronunciation = NOT_ASSESSED`), **Listening** (`ListeningPracticeStudio.tsx` Web Speech Audio + self-correction distractor feedback + locked transcript before submit), and **Reading** (`ReadingPracticeStudio.tsx` Academic TFNG + post-submit evidence reveal) backed by [`practice_studio_service.py`](file:///D:/quang_nguyen_ptit/zimwweb/services/ai_knowledge/practice_studio_service.py).
   - **AI Personalized Study Focus** dashboard card with 1-click skill jump & `zim:open-portal-agent` context launchers, `StudentSkillProgressGrid` with transparent provenance (`Đáp án chuẩn`, `Giảng viên chấm`, `AI ước tính`, `Chưa đánh giá`), dynamic 5-level roadmap, mistake resolution `PATCH`, inline IELTS goal editor, and controlled class transfer requests.
   - Strict Activation Gate (`403 COURSE_ACTIVATION_REQUIRED`) for unactivated students until enrolled, paid, or unlocked via `ZIM-ACT-XXXXXX`.
3. **Teacher Workspace & Strict ZIM-12 Separation (`/portal/teacher`):**
   - Zero hardcoded mock rosters/submissions or fake-success `catch` blocks; strictly cohort-scoped (`fetchTeacherClassesData`, `_enforce_teacher_cohort_scope` + `permission_policy.py` HTTP `403` cross-cohort isolation).
   - Official `4.0–9.0` IELTS grading (`submitTeacherOfficialGrade`), multi-session attendance with `EXCUSED`, `<TeacherQuadrantSummary />` academic intelligence, and strict Teacher–AI separation (`ZIM-12`).
4. **Admin Operations Center (`/portal/admin`):**
   - Brand-aligned `#9E1428` Topbar (`Ban Quản trị ZIM WEB`), `Ngoại tuyến` badge, `<ModalDialog>` ARIA accessibility, synced Optimization Engine KPIs (`anomalies_detected`/`safe_actions_executed`), live Class/Student/Question Bank CRUD, real `transferStudentClass` manual scheduler, `PAID`-gated `Cấp mã kích hoạt` 1-click copy card, sandboxed `<iframe sandbox="">` email HTML preview, and live `61/61 RLS` operations summary.
5. **6 Role-Scoped AI Agents with Zero Citation Leaks:**
   - `admission_agent`, `assessment_agent`, `ielts_tutor_agent`, `learning_coach_agent`, `teacher_assistant_agent`, `admin_assistant_agent` running on `gemini-3.5-flash-lite` with [`citation_sanitizer.py`](file:///D:/quang_nguyen_ptit/zimwweb/services/ai_knowledge/citation_sanitizer.py) and `chat_storage_mode: "supabase"`.

---

## 3. Empirical Verification Summary (2026-12-09)

### 3.1 Local Full-Suite & QA Remediation Gates (`VERIFIED`)

| Verification Check | Result | Status |
| :--- | :--- | :---: |
| **Backend Non-Live `pytest`** | `python -m pytest tests/ -m "not live" -q`: **`445 passed, 13 deselected, 62 warnings`** (`304.92s`, exit `0`; `13` `-m "live"` excluded) | **`VERIFIED`** |
| **Backend Static Lint (`ruff`)** | `ruff check services/ai_knowledge --select F821,F601`: **`All checks passed!`** (exit `0`) | **`VERIFIED`** |
| **Frontend Vitest & TypeScript** | `vitest run`: **`52/52 passed`** (`15` files, `11.55s`); `npx tsc --noEmit`: **`0` errors** | **`VERIFIED`** |
| **Frontend ESLint & Build** | `npm run lint`: **`0` errors** (`57` warnings); `npm run build`: **`22/22 routes`** (exit `0`) | **`VERIFIED`** |
| **Playwright E2E (`:8000` + `:3000`)** | `three-role-handover-uat.spec.ts` + `portals.spec.ts`: **`7 passed (20.2s)`** | **`VERIFIED`** |
| **Deployment Readiness Validator** | `python scripts/validate_deployment_readiness.py`: **`pass: true`** (`6` agents, `30` skills, `/healthz` & `/readyz` `200`) | **`VERIFIED`** |
| **Secret Hygiene (`gitleaks`)** | `gitleaks protect --staged --redact` (`263.20 KB`) & `gitleaks dir --redact`: **`0 leaks`** | **`VERIFIED`** |

### 3.2 Live Cloud Smoke Test (`VERIFIED` — Read-Only, Zero DB Mutations)

| Live Cloud Check (`Preview` + `Render` + `Supabase`) | Observed Result | Status |
| :--- | :--- | :---: |
| **10 Vercel Preview Routes** (`/`, `/courses`, `/courses/ielts-upper-intermediate-65`, `/placement`, `/lessons`, `/auth/login`, `/auth/register`, `/portal/{student,teacher,admin}`) | All **10/10 returned HTTP `200`** | **`VERIFIED`** |
| **Render `/healthz` & Proxy Mode** | Render `/healthz` **`200`** (`HEALTHY`, `gemini-3.5-flash-lite`, `chat_storage_mode: "supabase"`); Preview `/api/v1/courses` **`X-ZIM-Gateway-Mode: proxy`** (`63` rows incl. 6 official courses) | **`VERIFIED`** |
| **Unauthenticated RBAC Guards via Proxy** | `/api/v1/practice/listening/sets` -> **`401`**; `/api/v1/admin/students` -> **`401`** | **`VERIFIED`** |
| **Guest `admission_agent` via Proxy** | HTTP **`200`** (`has_pricing: true`, `has_legacy_ai_self_study: false`, `has_pdf_leak: false`) | **`VERIFIED`** |
| **Authenticated Student 4-Skill Practice (`student_a1@zimweb.vn`)** | Listening **`200`** (`2` sets, `answer_leak: false`); Reading **`200`** (`2` sets, `answer_leak: false`) | **`VERIFIED`** |
| **Authenticated Teacher Cohort Isolation (`teacher_a@zimweb.vn`)** | HTTP **`200`**, `proxy`, `class_codes: ["IELTS-5565-A", "IELTSA"]`, `cohort_b_leak: false` | **`VERIFIED`** |
| **Authenticated Admin Ops Summary (`admin@zimweb.vn`)** | HTTP **`200`**, `rls_tables_enabled: 61`, `rls_tables_total: 61`, `rls_policies_total: 111`, `storage_buckets_total: 4` | **`VERIFIED`** |

*Detailed 4-role QA audit & remediation report:* [`reports/MULTI_ROLE_QA_UX_OPTIMIZATION_REPORT.md`](file:///D:/quang_nguyen_ptit/zimwweb/reports/MULTI_ROLE_QA_UX_OPTIMIZATION_REPORT.md)

---

## 4. Operations & Redeployment Runbook

- **Local Development:**
  - Backend: `uvicorn services.ai_knowledge.app:app --reload --port 8000`
  - Frontend: `cd frontend && npm run dev`
- **Automated Tests:**
  - Backend: `python -m pytest tests/ -m "not live" -q`
  - Frontend: `cd frontend && npx tsc --noEmit && npm test && npm run build`
- **Cloud Deployment:**
  - **Render Backend (`zimweb-us`):** Auto-deploys on every `git push origin main` (`Dockerfile` + `render.yaml`, `region: oregon`).
  - **Vercel Preview Frontend:** `cd frontend && npx vercel --yes` (local git `user.email` matches `nguyenxuanquang230504@gmail.com`).
- **Project Owner Optional Post-Handover Items:**
  1. Set a real 16-char Gmail App Password in Render env var `SMTP_PASS` on `zimweb-us` for automatic email delivery of `ZIM-ACT-XXXXXX` codes (`ISSUE-018`).
  2. Update `admin_email` (`2230504` -> `230504`) in Supabase Dashboard → Authentication → SMTP Settings (`ISSUE-019`).
  3. Add live Techcombank / PayOS / SePay credentials when transitioning out of Sandbox/Manual QR Reconciliation (`ISSUE-020`).
  4. Optional owner-approved cleanup for historical seed text (`"Bui My Linh"` in legacy `submissions.text_content` and old book string in legacy `student_learning_profiles` rows — preserved untouched per Owner instruction, `ISSUE-021`).
  5. Optional cleanup of 57 non-blocking ESLint warnings (`ISSUE-022`).
