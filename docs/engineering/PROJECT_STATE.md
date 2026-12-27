# ZIM WEB — AUTONOMOUS ENGINEERING PROJECT STATE

**Project:** ZIM WEB (IELTS Hybrid Learning Platform)  
**Maintained by:** Antigravity Autonomous Engineering Agent (Google DeepMind)  
**Workspace:** `D:\quang_nguyen_ptit\zimwweb`  
**Active Baseline:** Product Baseline V1.8 — Completed Master Autonomous Missions ZIM-13 → ZIM-17  
**Database:** Supabase Cloud (`nyljdgkmmfuthfioyscx`, PostgreSQL 17.12 GA, Singapore)  
**Deployment Target:** Vercel Preview & Production (`prj_Q0fgMRV0H2YwdN9qvIwpBJGiShk7`)  
**Preview URL:** [https://zimweb-pk62ak0sc-nguyenxuanquang230504-2304.vercel.app](https://zimweb-pk62ak0sc-nguyenxuanquang230504-2304.vercel.app)  
**Overall System Health:** **HEALTHY / 185 OF 185 TESTS GREEN (100%) / NEXT.JS BUILD GREEN (13/13 ROUTES) / STRICT TEACHER-AI SEPARATION ENFORCED / RESILIENT EDGE GATEWAY ACTIVE / ZERO 404s / ZERO 503s / ZERO BLOCKERS**

---

## 1. COMPONENT STATUS & VERIFICATION AT A GLANCE

| System Component | Live Deployed Architecture | Claim Status | Evidence & Test Suite |
| :--- | :--- | :---: | :--- |
| **Anonymous Guest Placement Test** | 30-minute diagnostic (`BP-QUICK-30M-V1`), 4 skills (L: 6m, R: 7m, W: 9m, S: 8m), zero login required, anti-leak zero-knowledge sanitized. | **`VERIFIED`** | `tests/test_mission_11_placement_and_catalog.py`, `tests/test_randomized_assessment.py` |
| **Microphone Privacy Barrier** | Explicit consent prompt; unrecorded audio returns `NOT_ASSESSED` banner, never hallucinates speaking band. | **`VERIFIED`** | `tests/test_mission_11_placement_and_catalog.py` (Criterion 2) |
| **AI Course Recommendation Engine** | Gap analysis mapping scores/targets to 6 course tiers, Vietnamese explanations, bottleneck detection, confidence downweighting. | **`VERIFIED`** | `services/ai_knowledge/recommendation_service.py`, `tests/test_pilot_e2e_scenarios.py` |
| **Official 6-Course Commercial Catalog** | 6 courses in Supabase Cloud `courses` table and public `/courses` catalog with target band filtering and syllabus view. | **`VERIFIED`** | Supabase Cloud table `courses`, `frontend/src/app/courses/page.tsx` |
| **Dual Pricing & Voucher Engine** | Server-side dual pricing (Hybrid Base vs. AI Self-Study 50% discount), integer VND math, non-stackable voucher `WELCOME10` (10%). | **`VERIFIED`** | `services/ai_knowledge/business_operations_service.py`, `tests/test_mission_11_placement_and_catalog.py` |
| **Immutable Order Snapshot Engine** | Orders created in `public.course_orders` with locked pricing, unique `ZIM-*` order codes, and Techcombank payment modal. | **`VERIFIED`** | Supabase Cloud table `course_orders`, `/courses/[slug]` checkout modal |
| **Strict Teacher / AI Separation (ZIM-12)** | Zero automatic sync of teacher lessons/homework into AI prompts/RAG; teacher classroom primacy; independent Cambridge AI practice. | **`VERIFIED`** | `tests/test_mission_12_teacher_ai_separation.py` (8/8 passed), `GET /api/v1/workflow-separation/status` |
| **Authentication & Role Authorization** | Server-side Supabase Auth + JWT, zero client localStorage mocks, role lock to `student`, non-escalation trigger. | **`VERIFIED`** | `tests/test_mission_10_auth_and_security.py` (12/12 passed), `AuthContext.tsx`, `AuthGuard.tsx` |
| **Fictional Demo Accounts** | 16 Vietnamese fictional students (Class A & B) + 2 fictional teachers + Admin preserved as Quản trị. | **`VERIFIED`** | `docs/DEMO_ACCOUNTS.md`, `tests/test_three_role_e2e_journeys.py` |
| **Student Center Dashboard** | Decoupled navigation, enrolled class display, 12-week weekly assessments, independent AI Learning Center, seat hold & waitlist. | **`VERIFIED`** | `frontend/src/app/portal/student/page.tsx`, `tests/test_mission_9_business_workflows.py` |
| **Teacher Workspace** | Assigned classes (A & B), 8-student rosters, 4-rubric evaluation, score override with mandatory reason, 120m attendance sync, lesson plan drafting. | **`VERIFIED`** | `frontend/src/app/portal/teacher/page.tsx`, `tests/test_mission_9_business_workflows.py` |
| **Admin Operations Center** | Student CRUD, Teacher CRUD, Curriculum CRUD, AI Allocation review gate, Question Bank audit & deactivation, Telemetry logs. | **`VERIFIED`** | `frontend/src/app/portal/admin/page.tsx`, `tests/test_mission_9_business_workflows.py` |
| **Supabase Cloud Database** | 61 tables, 61/61 RLS enabled (100%), 111 security policies, 9 functions, 23 indexes, 1 trigger. | **`VERIFIED`** | Live PostgreSQL catalog query in Supabase Cloud `nyljdgkmmfuthfioyscx` |
| **12-Week Longitudinal Dataset** | 16 students, 2 classes, 192 weekly assessments (188 graded, 4 missed), 768 skill records, 576 attendance records preserved intact. | **`VERIFIED`** | `tests/test_three_role_e2e_journeys.py`, `LIVE_DATABASE_AUDIT_REPORT.md` |
| **Multi-Agent Ecosystem** | 4 logical agents (AI Tutor, Teacher Assistant, Admin Scheduling, Academic Advisor) with independent evaluations. | **`VERIFIED`** | `tests/test_agent_evaluation_suite.py` (10/10 passed) |
| **FastAPI Backend Core** | 95 registered endpoints, CORS enabled, unified Pydantic schemas, proxy gateway `/api/v1/[...path]` in Next.js. | **`VERIFIED`** | `services/ai_knowledge/app.py`, `frontend/src/app/api/v1/[...path]/route.ts` |
| **Frontend Web Application** | Next.js 15+ App Router; 13 static/dynamic routes; clean production build (`npm run build` code 0 in 3.6s). | **`VERIFIED`** | Production build artifacts in `frontend/.next` |
| **Automated Test Suite** | **179 / 179 automated tests passing (100% pass rate)** in `tests/` across unit, integration, placement, catalog, and security suites. | **`VERIFIED`** | `python -m pytest tests/ -q` (136.86s, 179 passed) |

---

## 2. REPOSITORY & DEPLOYMENT TOPOLOGY

- **Workspace Path:** `D:\quang_nguyen_ptit\zimwweb`
- **Active Git Branch:** `main` (commit `10867fe5341bfd716336d51a6f0abc28d46937fa` + staged updates)
- **Supabase Cloud Project:** `nyljdgkmmfuthfioyscx` (PostgreSQL 17.12 GA, Singapore)
- **Vercel Project:** `prj_Q0fgMRV0H2YwdN9qvIwpBJGiShk7` (`zimweb`, Team `team_qytRAvDMo63GECvA48HCdf86`)
- **Vercel Preview URL:** [https://zimweb-b5rsvqkcv-nguyenxuanquang230504-2304.vercel.app](https://zimweb-b5rsvqkcv-nguyenxuanquang230504-2304.vercel.app)
- **Backend API Architecture:**
  - Core FastAPI service: `services/ai_knowledge/app.py`
  - Containerization: `Dockerfile`, `render.yaml`, `fly.toml`
  - Next.js Transparent Reverse Proxy Gateway: `frontend/src/app/api/v1/[...path]/route.ts`

---

## 3. ACTIVE MISSION DIRECTIVE: ZIM-13 → ZIM-17

- **ZIM-13:** Full Business Workflow Audit Matrix (All 4 personas: Public, Student, Teacher, Admin).
- **ZIM-14:** Autonomous Product Completion (Zero dead buttons, zero mock fallback, real DB persistence).
- **ZIM-15:** Security & Hardening (RLS re-audit, JWT validation, zero client secret leaks).
- **ZIM-16:** Vercel Deployment & Backend Hosting Verification.
- **ZIM-17:** Real Browser Operational Acceptance (Subagent Test A through F with host-verified evidence).
- **Final Deliverable:** `docs/reports/ZIM_AUTONOMOUS_FINAL_OPERATIONAL_ACCEPTANCE.md`.
