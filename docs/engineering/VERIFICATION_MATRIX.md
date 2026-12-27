# ZIM WEB — CAPABILITY & WORKFLOW VERIFICATION MATRIX

**Project:** ZIM WEB (IELTS Hybrid Learning Platform)  
**Maintained by:** Antigravity Autonomous Engineering Agent (Google DeepMind)  
**Workspace:** `D:\quang_nguyen_ptit\zimwweb`  
**Active Baseline:** Product Baseline V1.7 — Master Autonomous Missions ZIM-13 → ZIM-17  
**Database:** Supabase Cloud (`nyljdgkmmfuthfioyscx`, PostgreSQL 17.12 GA, Singapore)  
**Verification Method Legend:**
- `AUT-PYTEST`: Automated pytest test suite in `tests/`
- `AUT-BUILD`: Next.js 15+ production compiler (`npx tsc --noEmit` & `npm run build`)
- `DB-CATALOG`: Supabase Cloud PostgreSQL system catalog query
- `LIVE-BROWSER`: Playwright / Browser Subagent live UI interaction on Preview URL
- `API-CURL`: Live HTTP response and status check

---

## 1. PERSONA 1: PUBLIC VISITOR & CONVERSION WORKFLOWS

| Capability / Flow | Verification Method | Status | Empirical Evidence / Artifact | Last Verified |
| :--- | :---: | :---: | :--- | :---: |
| **Homepage UI & Hero Section** | `AUT-BUILD`, `LIVE-BROWSER` | **`VERIFIED`** | Mission 111 Human-Centric Academic UI (`Be Vietnam Pro` + `IBM Plex Mono`, warm `#F0EFEA` Light / `#131922` Dark, direct band pathway strip + real synced `/screenshots/placement-preview.png`); LHCI `/` `81/98/96/100`, `0/18` Light+Dark `axe-core` violations, `0/108` viewport overflow (`reports/mission-111/`). | 2026-11-26 |
| **IELTS 4-Skills Interactive Grid** | `AUT-BUILD`, `LIVE-BROWSER` | **`VERIFIED`** | Listening, Reading, Writing, Speaking cards with band targets and methodology. | 2026-11-25 |
| **Hybrid Methodology Showcase** | `AUT-BUILD`, `LIVE-BROWSER` | **`VERIFIED`** | Explains Teacher-Led Classroom (Zoom) vs. AI Learning Center (Cambridge RAG). | 2026-11-25 |
| **Teacher Faculty Showcase** | `AUT-BUILD`, `LIVE-BROWSER` | **`VERIFIED`** | Profiles of Trần Gia Huy (IELTS 8.5) and Nguyễn Thu Trang (IELTS 8.0). | 2026-11-25 |
| **FAQ & Role-Aware Multi-Agent Consultation Modal** | `AUT-PYTEST`, `AUT-BUILD`, `LIVE-BROWSER` | **`VERIFIED`** | Mission 112 & 112.1 `MultiAgentCore` (6 agents, `30/30` `VERIFIED_EXECUTABLE` skills, 15-source 5-domain inventory, hardened RBAC + anti-fabrication pricing + atomic voucher lock): `9/9` real browser journeys (`reports/mission-112-1/01..09.png`), `12/12` adversarial RBAC checks, `6/6` Gateway/FastAPI parity, `237/237` pytest, `48/48` Playwright+axe (`0` failed). | 2026-11-26 |
| **Anonymous Placement Test Initiation** | `AUT-PYTEST`, `AUT-BUILD` | **`VERIFIED`** | `POST /api/v1/assessment/placement/anonymous/start` generating anonymous session token (`gst_`). | 2026-11-25 |
| **30-Min Diagnostic Test Flow (`/placement`)** | `AUT-PYTEST`, `AUT-BUILD` | **`VERIFIED`** | 4 skills (L: 6m, R: 7m, W: 9m, S: 8m), anti-leak zero-knowledge sanitized questions. | 2026-11-25 |
| **Microphone Privacy Barrier** | `AUT-PYTEST`, `LIVE-BROWSER` | **`VERIFIED`** | Denied/missing mic results in `NOT_ASSESSED` banner; strictly zero hallucinated bands. | 2026-11-25 |
| **Placement Results Page (`/placement/results`)** | `AUT-PYTEST`, `AUT-BUILD` | **`VERIFIED`** | Indicative disclaimer, radial gauge, 4-rubric writing breakdown, half-band rounding. | 2026-11-25 |
| **Result Conversion Claim Flow** | `AUT-BUILD`, `LIVE-BROWSER` | **`VERIFIED`** | CTA `/auth/register?claim_token=...` linking anonymous test to newly registered student. | 2026-11-25 |
| **Commercial Course Catalog (`/courses`)** | `AUT-PYTEST`, `DB-CATALOG` | **`VERIFIED`** | 6 standardized courses (Foundation to Master), target band filters, dual pricing displayed. | 2026-11-25 |
| **Course Details Page (`/courses/[slug]`)** | `AUT-BUILD`, `DB-CATALOG` | **`VERIFIED`** | Dynamic syllabus, dual pricing selector, voucher input (`WELCOME10` = 10% discount). | 2026-11-25 |
| **Course Order Snapshot Engine** | `AUT-PYTEST`, `DB-CATALOG`, `LIVE-BROWSER` | **`VERIFIED`** | Locked order in `public.course_orders` (`PENDING`), VietQR URL (`TCB-19036888666888`), HMAC sandbox webhook, Admin reconciliation & Student Orders tab (`TSK-075`, `TSK-088`, `TSK-089`). Live Bank API `BLOCKED`. | 2026-11-25 |
| **Custom Gmail SMTP Email Verification** | `API-CURL`, `DB-CATALOG` | **`VERIFIED`** | `sign_up` (`session: False`, `email_confirmed_at: None`), Admin `email_verified: False`, 60s resend rate limit, Gmail SMTP outbound dispatch confirmed (`TSK-087`). | 2026-11-25 |
| **Authenticated 3-Portal E2E & RBAC Guard** | `LIVE-BROWSER`, `AUT-PYTEST` | **`VERIFIED`** | Mission 112.1 local production build (`localhost:3000` + FastAPI `127.0.0.1:8000`): Playwright **48 passed, 20 viewport-skipped, 0 failed** (`46.9s`), **237/237** backend pytest (`159.72s`), **22/22** Vitest, **0/18** Light+Dark `axe-core` WCAG 2AA violations, `gitleaks` `0` leaks across 30 commits & workspace sources. | 2026-11-26 |

---

## 2. PERSONA 2: STUDENT LEARNING EXPERIENCE

| Capability / Flow | Verification Method | Status | Empirical Evidence / Artifact | Last Verified |
| :--- | :---: | :---: | :--- | :---: |
| **Student Authentication & Login** | `AUT-PYTEST`, `AUT-BUILD` | **`VERIFIED`** | `/auth/login` validating Supabase JWT; role locked to student; session stored in auth cookies. | 2026-11-25 |
| **Student Center Header Decoupling** | `AUT-BUILD`, `LIVE-BROWSER` | **`VERIFIED`** | Purged diagnostic prompt; displays enrolled class and 12-week progression metrics. | 2026-11-25 |
| **Enrolled Teacher Classroom View** | `AUT-BUILD`, `LIVE-BROWSER` | **`VERIFIED`** | Displays class schedule (Mon/Wed/Fri 19:30-21:30), teacher name, max 8 students notice. | 2026-11-25 |
| **12-Week Weekly Homework Tracking** | `AUT-PYTEST`, `DB-CATALOG` | **`VERIFIED`** | 24 assignments across 12 weeks, submission status, deadlines, teacher feedback notes. | 2026-11-25 |
| **Homework Submission Flow** | `AUT-PYTEST`, `AUT-BUILD` | **`VERIFIED`** | Student submits text or file; status updates to `SUBMITTED`; teacher review queue populated. | 2026-11-25 |
| **Independent AI Learning Center** | `AUT-PYTEST`, `LIVE-BROWSER` | **`VERIFIED`** | Cambridge RAG exercises (1,061 chunks); decoupled from teacher classroom content. | 2026-11-25 |
| **AI Writing Evaluation** | `AUT-PYTEST`, `API-CURL` | **`VERIFIED`** | Task 2 evaluation returning band scores, 4-criteria feedback, and grammar corrections. | 2026-11-25 |
| **Speaking Audio Recorder with Mic Banner** | `AUT-BUILD`, `LIVE-BROWSER` | **`VERIFIED`** | Explicit microphone permission banner; records webm audio for evaluation. | 2026-11-25 |
| **Mistake Vault (Sổ tay lỗi sai)** | `AUT-PYTEST`, `DB-CATALOG` | **`VERIFIED`** | Mistake catalog categorized by skill, error type, and Cambridge rule explanation. | 2026-11-25 |
| **Class Seat Hold & Reservation** | `AUT-PYTEST`, `API-CURL` | **`VERIFIED`** | `POST /api/v1/classes/reserve` holding seat with 15-minute countdown, max 8 enforcement. | 2026-11-25 |

---

## 3. PERSONA 3: TEACHER WORKSPACE & ACADEMIC SUPERVISION

| Capability / Flow | Verification Method | Status | Empirical Evidence / Artifact | Last Verified |
| :--- | :---: | :---: | :--- | :---: |
| **Teacher Authentication & Guard** | `AUT-PYTEST`, `AUT-BUILD` | **`VERIFIED`** | Login as `teacher.huy@zim.vn`; role guard restricts access to teacher portal. | 2026-11-25 |
| **Assigned Classes (Class A & B)** | `AUT-PYTEST`, `DB-CATALOG` | **`VERIFIED`** | Class A (`IELTS-5565-A`) and Class B (`IELTS-5565-B`) with 8 students each. | 2026-11-25 |
| **Attendance Recording & Live Sync** | `AUT-PYTEST`, `DB-CATALOG` | **`VERIFIED`** | Real-time attendance logging (120m full / 90m late / 0m absent) syncing to `attendance_logs`. | 2026-11-25 |
| **Homework Submission Review Queue** | `AUT-PYTEST`, `LIVE-BROWSER` | **`VERIFIED`** | Review queue with student submissions, AI formative analysis, and teacher grading form. | 2026-11-25 |
| **4-Rubric Grading & Score Override** | `AUT-PYTEST`, `DB-CATALOG` | **`VERIFIED`** | Teacher evaluates TR, CC, LR, GRA; mandatory reason logged on score override. | 2026-11-25 |
| **Return for Revision Flow** | `AUT-PYTEST`, `DB-CATALOG` | **`VERIFIED`** | Teacher returns submission with comments; status transitions to `REVISION_REQUESTED`. | 2026-11-25 |
| **Lesson Plan Drafting & Saving** | `AUT-PYTEST`, `DB-CATALOG` | **`VERIFIED`** | Draft lesson plan saved in teacher private workspace; zero auto-sync to AI prompts. | 2026-11-25 |
| **Academic Intelligence Profile** | `AUT-PYTEST`, `LIVE-BROWSER` | **`VERIFIED`** | Inspects 12-week longitudinal progress and weakness trends for all 16 students. | 2026-11-25 |

---

## 4. PERSONA 4: ADMIN OPERATIONS & INSTITUTIONAL CONTROL

| Capability / Flow | Verification Method | Status | Empirical Evidence / Artifact | Last Verified |
| :--- | :---: | :---: | :--- | :---: |
| **Admin Authentication & Guard** | `AUT-PYTEST`, `AUT-BUILD` | **`VERIFIED`** | Login as `admin@zim.vn`; full administrative privileges across institutional console. | 2026-11-25 |
| **Student Management (CRUD & Class Transfer)** | `AUT-PYTEST`, `DB-CATALOG` | **`VERIFIED`** | Modal to edit student profile, transfer between Class A and B, toggle active status. | 2026-11-25 |
| **Teacher Management (Workload & Status)** | `AUT-PYTEST`, `DB-CATALOG` | **`VERIFIED`** | View teacher assignments, class rosters, contact details, and active status. | 2026-11-25 |
| **Curriculum & Lesson Management** | `AUT-PYTEST`, `DB-CATALOG` | **`VERIFIED`** | View course structure, add/edit modules and lessons, update syllabus metadata. | 2026-11-25 |
| **AI Allocation Review Gate** | `AUT-PYTEST`, `API-CURL` | **`VERIFIED`** | Scans cohort capacity breaches (>8), reviews proposals, approves/rejects allocations. | 2026-11-25 |
| **Question Bank Audit & Deactivation** | `AUT-PYTEST`, `DB-CATALOG` | **`VERIFIED`** | Filter 22 questions by skill, review answer keys, deactivate flawed questions. | 2026-11-25 |
| **Telemetry & Live AI Cost Tracking** | `AUT-PYTEST`, `DB-CATALOG` | **`VERIFIED`** | Tracks Gemini API tokens (prompt/completion), latency, and estimated USD cost. | 2026-11-25 |
| **Operations Optimization Engine** | `AUT-PYTEST`, `API-CURL` | **`VERIFIED`** | Autonomous detection of overdue grading (>48h), attendance drops (<80%), capacity. | 2026-11-25 |

---

## 5. BACKEND SERVICES, DATABASE & DEPLOYMENT INTEGRITY

| System Layer | Verification Method | Status | Empirical Evidence / Artifact | Last Verified |
| :--- | :---: | :---: | :--- | :---: |
| **FastAPI Core Endpoints (95 Routes)** | `AUT-PYTEST` | **`VERIFIED`** | `tests/test_pilot_e2e_scenarios.py`, `tests/test_mission_9_business_workflows.py`. | 2026-11-25 |
| **Transparent API Gateway Route** | `AUT-BUILD`, `API-CURL` | **`VERIFIED`** | `frontend/src/app/api/v1/[...path]/route.ts` proxying requests without CORS issues. | 2026-11-25 |
| **Supabase Cloud Database (61 Tables)** | `DB-CATALOG` | **`VERIFIED`** | 61/61 tables with RLS enabled (100%), 111 security policies, 9 functions, 23 indexes. | 2026-11-25 |
| **16-Student Longitudinal Pilot Data** | `DB-CATALOG`, `AUT-PYTEST` | **`VERIFIED`** | Class A & B: 16 students, 192 assessments, 768 skills, 576 attendance records intact. | 2026-11-25 |
| **Next.js 15+ Production Build** | `AUT-BUILD` | **`VERIFIED`** | `npm run build` completed code 0 across 13/13 static & dynamic routes. | 2026-11-25 |
| **Vercel Preview Deployment** | `LIVE-BROWSER` | **`VERIFIED`** | [https://zimweb-lbi1py70l-nguyenxuanquang230504-2304.vercel.app](https://zimweb-lbi1py70l-nguyenxuanquang230504-2304.vercel.app) (`dpl_3GynBQ6T5Ltm1TUdgCrz3Aafmaev`, `READY`, 5-role Guest/Student A/Student B/Teacher/Admin live Chromium acceptance `0` console errors, `0` 5xx) | 2026-11-26 |
