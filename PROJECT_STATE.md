# ZIM WEB — LIVE PROJECT STATE & ENGINEERING SNAPSHOT

**Project:** ZIM WEB  
**Last Updated:** 2026-12-14  
**Active Baseline:** Product Baseline V5.7 — `4-ROLE FULL-PROJECT AUDIT & SELF-HEALING VERIFIED (LOCAL)`  
**Engineering Continuation:** Completed full-project 4-role (Guest, Student, Teacher, Admin) audit & remediation (`reports/FOUR_ROLE_FULL_PROJECT_AUDIT_AND_REMEDIATION.md`). Fixed WCAG 2AA contrast (`--accent-brand: #C41630` in `globals.css`), removed Teacher `5.5` fallback in `portal/teacher/page.tsx`, removed Admin `5.5`/`100%` fabrication and synced `pilotStats` from `opsSummary` in `portal/admin/page.tsx`, hoisted `calculatePrice` in `courses/[slug]/page.tsx`, and aligned E2E selectors/timeouts. Verified **455/455 non-live pytest** (`326.78s`), **57/57 Vitest** (`19.05s`), **`tsc --noEmit` 0 errors**, **`eslint` 0 errors**, **`next build` 22/22 routes**, **`ruff` F821/F601 0 errors**, **`gitleaks` 0 leaks**, and **34/34 executable Chromium Playwright E2E** across the 5 core 4-role suites (`33 passed, 1 mobile-only skipped` in `task-466` + `1/1` `mission-112-chatbot.spec.ts` in `task-472`) plus **4/4 `ai-assistant-and-hero.spec.ts`** (`25.1s`).  
**Active Mission:** Final Product Handover (V5.6) Complete (`78fe2ed` + Cloud Smoke Verified)  
**Overall System Health:** **HEALTHY / RENDER OREGON LIVE (`gemini-3.5-flash-lite`) / SUPABASE CLOUD LIVE / VERCEL PREVIEW READY / 0 GITLEAKS**  

---

## 1. COMPONENT STATUS AT A GLANCE

| System Component | Live Deployed State | Verification Classification |
| :--- | :--- | :---: |
| **Anonymous Guest Placement Test** | 30-minute diagnostic test (`BP-QUICK-30M-V1`) covering 4 skills: Listening (6m), Reading (7m), Writing (9m), Speaking (8m). Zero login required. Zero-knowledge anti-leak protected, reload-persistent `section_results`. | **`VERIFIED`** |
| **Speaking Studio & Assessment Integrity** | Full Part 1 (45s) / Part 2 (120s + 60s prep timer) / Part 3 (90s) studio (`SpeakingPracticeStudio.tsx`) with live Web Audio VU meter, Examiner & Sample TTS, verbatim Gemini audio STT (`Nội Dung Agent Đã Nghe Được`), WPM pace, grammar/vocab coaching, and strict `Pronunciation = NOT_ASSESSED` transparency. | **`VERIFIED`** |
| **AI Course Recommendation Engine** | Deterministic gap analysis mapping indicative scores and student targets to 6 course tiers. Detects bottleneck skills, downweights confidence when unassessed, generates Vietnamese explanations. | **`VERIFIED`** |
| **Official 6-Course Commercial Catalog** | 6 standardized IELTS courses (Foundation to Master) deployed in Supabase Cloud `courses` table and public `/courses` catalog with target band filtering. | **`VERIFIED`** |
| **Unified Hybrid Pricing & Voucher Engine** | Unified **Lớp Hybrid (Giảng viên tối đa 8 HV/lớp + Luyện tập AI 24/7)** across UI/Agents/Edge (`AI Self-Study -50%` removed from UI/chat; legacy DB column `price_ai_self_study` kept backward-compatible). Single non-stackable voucher code (`WELCOME10` for 10% discount) evaluated in integer VND. | **`VERIFIED`** |
| **Immutable Order & Activation Gate** | Orders recorded in `public.course_orders`. Newly registered students have `null` initial bands and remain locked (`unlocked: False`, `403 COURSE_ACTIVATION_REQUIRED` on paid agents/tutor) until enrolled in `class_members`, paid in `course_orders`, or unlocked via Admin-issued `ZIM-ACT-XXXXXX` code (`activation_codes`). | **`VERIFIED`** |
| **Authentication & Authorization** | 100% server-side Supabase Auth + JWT (`auth/callback` + idempotent `register-sync` for any email domain), zero client localStorage mocks, role lock to `student`, non-escalation trigger, automatic 10% Welcome Voucher. | **`VERIFIED`** |
| **Fictional Demo Accounts** | 16 Vietnamese fictional students (8 in Class A, 8 in Class B) + 2 fictional teachers (Trần Gia Huy, Nguyễn Thu Trang) + Admin preserved as **Quản trị** (`docs/DEMO_ACCOUNTS.md`). | **`VERIFIED`** |
| **Admin Operations Center** | Full interactive Student/Teacher/Curriculum CRUD, AI Question Proposal Gate, synced Operations Optimization Engine KPIs (`anomalies_detected`/`safe_actions_executed`), Class & Student live progress modals, real `transferStudentClass` manual scheduler, `PAID`-gated 1-click `Cấp mã kích hoạt`, sandboxed email preview, live `61/61 RLS` ops summary & Telemetry. | **`VERIFIED`** |
| **Teacher Workspace** | Zero-mock cohort-isolated workspace (`fetchTeacherClassesData` + `_enforce_teacher_cohort_scope`), official band `4.0–9.0` grading queue (`submitTeacherOfficialGrade`), multi-session attendance (`PRESENT`/`LATE`/`ABSENT`/`EXCUSED`), `<TeacherQuadrantSummary />`, live interventions & AI lesson plan drafting strictly separated under ZIM-12. | **`VERIFIED`** |
| **Student Learning Workspace** | Full **4-skill AI Learning Center** (`Writing` Task 1–2 + tables, `Speaking` Part 1–3, `Listening` Web Speech + Section traps, `Reading` Academic TFNG + evidence) with `zim:open-portal-agent`, AI Personalized Study Focus dashboard card, adaptive 5-level roadmap, mistake resolution `PATCH`, inline goal editor, `StudentSkillProgressGrid`, & controlled class transfer requests. | **`VERIFIED`** |
| **Operations Optimization Engine** | Autonomous scanning for capacity breaches (>8), declining attendance (<80%), overdue grading (>48h), executing automated actions and surfacing approval-required actions. | **`VERIFIED`** |
| **Supabase Cloud Database** | 61 tables, 61/61 RLS enabled (100%), 111 policies, 9 functions, 23 indexes, 1 trigger (`nyljdgkmmfuthfioyscx`, Singapore). | **`VERIFIED`** |
| **12-Week Longitudinal Dataset** | 16 students, 2 classes, 192 weekly assessments (188 graded, 4 missed), 768 skill records, 576 attendance logs preserved without disruption. | **`VERIFIED`** |
| **Multi-Agent Ecosystem** | Shared `MultiAgentCore` (`agent_core.py`) orchestrating 6 versioned agents (`admission_agent`, `ielts_tutor_agent`, `learning_coach_agent`, `teacher_assistant_agent`, `assessment_agent`, `admin_assistant_agent`), 30 executable skills (`skill_registry.py`), zero user-facing citation leaks (`citation_sanitizer.py`), and server-side RBAC (`permission_policy.py`). | **`VERIFIED`** |
| **FastAPI Backend Core** | Deployed on Render Free Oregon (`https://zimweb-us.onrender.com`, `gemini-3.5-flash-lite`, `chat_storage_mode: "supabase"`), 98+ endpoints, CORS enabled, `/healthz` & `/readyz` live. | **`VERIFIED`** |
| **Frontend Web Application** | Next.js 15+ App Router deployed on Vercel Preview (`https://zimweb-84agtuz9d-nguyenxuanquang230504-2304.vercel.app`); Light/Dark/System theme, 3 Portals, 3 Auth Pages, Course Catalog + Detail, Guest Placement + Results, `/lessons` + 4 skill subpages, `/resources`, `/learning-method`; `next build` **22/22 routes**. | **`VERIFIED`** |
| **Automated Test Suite & Cloud Audit** | **450/450 non-live pytest** (`320.60s`, V5.7) + **33/33 cross-layer consistency & agent/handover pytest** (`29.95s`) + `ruff` F821/F601 (`0`) + **57/57 frontend Vitest** (`47.30s`) + `eslint .` (`0` errors) + `next build` (**22/22 routes**) + **Playwright Handover E2E 3/3** on `:8000` & `:3000` (`51.1s`) + **`gitleaks` 0 leaks**. | **`VERIFIED`** |

---

## 2. REPOSITORY & DEPLOYMENT INTEGRITY

- **Workspace:** `D:\quang_nguyen_ptit\zimwweb`
- **Handover Report:** [`HANDOVER_REPORT.md`](file:///D:/quang_nguyen_ptit/zimwweb/HANDOVER_REPORT.md)
- **Target Supabase Project:** `nyljdgkmmfuthfioyscx` (PostgreSQL 17.12 GA, Singapore)
- **Target Render Backend (Oregon — Active):** `srv-dc7u66uc6qcc73dllf9g` (`https://zimweb-us.onrender.com`, Free Tier)
- **Target Vercel Project:** `prj_Q0fgMRV0H2YwdN9qvIwpBJGiShk7` (`zimweb`, Team `team_qytRAvDMo63GECvA48HCdf86`)
- **Latest Vercel Preview URL:** [https://zimweb-fh408eoyl-nguyenxuanquang230504-2304.vercel.app](https://zimweb-fh408eoyl-nguyenxuanquang230504-2304.vercel.app) (`dpl_FdRBj84MB88QB3jDwUrr2SGiCHmP`, `READY`, `target: preview`)
- **Latest Verified Feature Commit:** `78fe2ed` on `origin/main` (`all_passed: true` Live Cloud Smoke Test across Render `zimweb-us`, Vercel Preview proxy, and Supabase `nyljdgkmmfuthfioyscx`)
- **GitHub Private Repository:** [https://github.com/nguyenxuanquang230504-design/zimweb](https://github.com/nguyenxuanquang230504-design/zimweb) (`origin/main`)
- **Authorized Audit & Architecture Reports:**
  - [`HANDOVER_REPORT.md`](file:///D:/quang_nguyen_ptit/zimwweb/HANDOVER_REPORT.md)
  - [`reports/MULTI_ROLE_QA_UX_OPTIMIZATION_REPORT.md`](file:///D:/quang_nguyen_ptit/zimwweb/reports/MULTI_ROLE_QA_UX_OPTIMIZATION_REPORT.md)
  - [`docs/DEMO_ACCOUNTS.md`](file:///D:/quang_nguyen_ptit/zimwweb/docs/DEMO_ACCOUNTS.md)
  - [`docs/reports/ZIM_10_FINAL_ACCEPTANCE_REPORT.md`](file:///D:/quang_nguyen_ptit/zimwweb/docs/reports/ZIM_10_FINAL_ACCEPTANCE_REPORT.md)
  - [`docs/reports/ZIM_11_FINAL_ACCEPTANCE_REPORT.md`](file:///D:/quang_nguyen_ptit/zimwweb/docs/reports/ZIM_11_FINAL_ACCEPTANCE_REPORT.md)
  - [`docs/reports/ZIM_12_TEACHER_AI_WORKFLOW_SEPARATION.md`](file:///D:/quang_nguyen_ptit/zimwweb/docs/reports/ZIM_12_TEACHER_AI_WORKFLOW_SEPARATION.md)
- **Secret Cleanliness:** Zero secrets committed across all 104 commits (`gitleaks detect -v`); all secrets isolated in `.env.local` and cloud provider env vars.
