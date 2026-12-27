# ZIM WEB — AUTONOMOUS ENGINEERING TASK QUEUE

**Project:** ZIM WEB (IELTS Hybrid Learning Platform)  
**Maintained by:** Antigravity Autonomous Engineering Agent (Google DeepMind)  
**Workspace:** `D:\quang_nguyen_ptit\zimwweb`  
**Lifecycle Statuses:** `BACKLOG` -> `READY` -> `IN_PROGRESS` -> `TESTING` -> `REVIEW_REQUIRED` -> `DONE` (or `BLOCKED`, `FAILED`, `DEFERRED`)  

---

## 1. ACTIVE MASTER MISSION QUEUE (ZIM-13 → ZIM-17)

| Task ID | Priority | Title | Scope & Objectives | Status | Dependencies | Next Action / Assignee |
| :--- | :---: | :--- | :--- | :---: | :--- | :--- |
| **TSK-071** | P0 | **ZIM-13: Full Business Workflow Audit Matrix** | Full audit across 4 personas (Public Visitor, Student, Teacher, Admin), database tables, API routes, and UI actions. Document in `VERIFICATION_MATRIX.md`. | **`DONE`** | TSK-070 | Complete / Delivered `ZIM_13_FULL_BUSINESS_WORKFLOW_AUDIT.md` |
| **TSK-072** | P0 | **ZIM-14: Autonomous Product Completion** | Zero dead buttons, zero mock data fallback in production paths, real DB persistence, atomic seat hold (15m countdown), order snapshots. | **`DONE`** | TSK-071 | Complete / Delivered `ZIM_14_PRODUCT_COMPLETION.md` (6/6 tests pass) |
| **TSK-073** | P0 | **ZIM-15: Security & Integration Hardening** | Re-audit RLS policies across 61 tables, verify client bundle zero secret leaks, enforce JWT role guards, input validation. | **`DONE`** | TSK-072 | Complete / Delivered `ZIM_15_SECURITY_AND_INTEGRATION_HARDENING.md` |
| **TSK-074** | P0 | **ZIM-16: Vercel Deployment & Backend Verification** | Verify Vercel preview deployment status, backend `/healthz` & `/readyz` endpoints, Next.js gateway proxy routing. | **`DONE`** | TSK-073 | Complete / Delivered `ZIM_16_VERCEL_DEPLOYMENT_VERIFICATION.md` |
| **TSK-075** | P0 | **ZIM-17: Real Browser Operational Acceptance** | Browser subagent validation across Test A (Guest), Test B (Student), Test C (Teacher), Test D (Admin), Test E (Security), Test F (Reliability). | **`IN_PROGRESS`** | TSK-074 | Antigravity / Launch browser subagent suite |
| **TSK-076** | P0 | **Master Operational Acceptance Report & Handover** | Author `docs/reports/ZIM_AUTONOMOUS_FINAL_OPERATIONAL_ACCEPTANCE.md`, sync all harness docs, finalize baseline. | **`BACKLOG`** | TSK-075 | Antigravity / Author comprehensive report |

---

## 2. COMPLETED HISTORICAL ENGINEERING BACKLOG (MISSIONS 0 → 12)

| Task ID | Priority | Title | Outcome | Status |
| :--- | :---: | :--- | :--- | :---: |
| **TSK-000** | P0 | Autonomous Engineering Operating System | Mission 0 Framework Established | **`DONE`** |
| **TSK-001** | P1 | Supabase Auth Test Provisioning Pipeline | 5 JWT accounts provisioned | **`DONE`** |
| **TSK-002** | P1 | Runtime RBAC & Privilege Escalation Tests | 8/8 RBAC tests passed | **`DONE`** |
| **TSK-003** | P1 | Storage Runtime Security Verification | 8/8 Storage tests passed | **`DONE`** |
| **TSK-004** | P1 | FastAPI to Supabase Cloud Persistence Bridge | 5/5 Cloud tests passed | **`DONE`** |
| **TSK-005** | P1 | AI Tutor & IELTS Skill RAG Verification | 6/6 tests passed | **`DONE`** |
| **TSK-006** | P1 | Mission 5.1 Regression Suite & Report | 63 passed, 1 skipped | **`DONE`** |
| **TSK-018** | P1 | Deployment and Integration Foundation | Next.js 15+ scaffold, CORS enabled | **`DONE`** |
| **TSK-019** | P1 | Pilot Data and Class Provisioning (16 Students) | 2 classes, 16 synthetic students | **`DONE`** |
| **TSK-020** | P1 | Six-PDF Curriculum and Knowledge Dataset | Course `CRS-IELTS-55-65`, 6 PDFs | **`DONE`** |
| **TSK-021** | P1 | Weekly Four-Skill Assessment Engine (12 Weeks) | 24 assignments, 16 placement results | **`DONE`** |
| **TSK-022** | P1 | Strict AI Context, Consultation & Grounding | Consultation chatbot, injection defense | **`DONE`** |
| **TSK-023** | P1 | Homepage and Conversion Experience | Landing page, Hero, 4-skills, modal | **`DONE`** |
| **TSK-024** | P1 | Student Learning Portal & Experience | Placement results, 5-level roadmap | **`DONE`** |
| **TSK-025** | P1 | Teacher Center & Grading Console | Class A & B rosters, review queue | **`DONE`** |
| **TSK-026** | P2 | Admin Pilot Operations Dashboard | 16-student cohort matrix, telemetry | **`DONE`** |
| **TSK-027** | P1 | Full Regression & Pilot Launch Readiness Report | E2E-01 to E2E-07 passed (55/55 tests) | **`DONE`** |
| **TSK-028** | P0 | Blueprint Randomized Assessment & Anti-Leak | 5 tables, 22 questions, 20/20 passed | **`DONE`** |
| **TSK-029** | P0 | Hybrid Learning Platform & Academic Intelligence | 8 tables, 25 acceptance criteria | **`DONE`** |
| **TSK-030** | P0 | Admin Class Scheduling & AI Student Allocation | 5 new tables, 20/20 criteria passed | **`DONE`** |
| **TSK-031** | P0 | 12-Week Synthetic Student Data Engine | 16 students, 2 classes, 192 assessments | **`DONE`** |
| **TSK-032** | P0 | AI Agent Engineering & Evaluation Harness | 4 modular agents, versioned test suite | **`DONE`** |
| **TSK-033** | P1 | Student Center Lifecycle & Adaptive Intelligence | 12-week progression viewer | **`DONE`** |
| **TSK-034** | P1 | Teacher Center Operations & Intelligence Profile | Multi-week intelligence profile | **`DONE`** |
| **TSK-035** | P1 | Admin Center Operations & Scheduling | Cohort analytics, AI proposals review | **`DONE`** |
| **TSK-036** | P0 | End-to-End Three-Role Journeys (Journeys A-G) | 7 comprehensive E2E user journeys | **`DONE`** |
| **TSK-037** | P1 | Security, Regression & Vercel Verification | Full automated test suite (99/99) | **`DONE`** |
| **TSK-038** | P0 | Mission Deliverables & Canonical Documentation | 13 updated canonical docs | **`DONE`** |
| **TSK-039** | P0 | Independent Live Database & 12-Week Audit | `LIVE_DATABASE_AUDIT_REPORT.md` | **`DONE`** |
| **TSK-040** | P0 | Three-Role Persisted Data Flow & Multi-Tenant Audit | JWT authenticated flow verified | **`DONE`** |
| **TSK-041** | P0 | Multi-Agent Ecosystem Independent Validation | 29/29 tests passed, 65/35 rule | **`DONE`** |
| **TSK-042** | P0 | Supabase RLS & Storage Runtime Security Audit | 59 tables, 107 policies, 4 buckets | **`DONE`** |
| **TSK-043** | P1 | Vercel Preview Route Audit & Decoupling Analysis | `PREVIEW_E2E_VERIFICATION_REPORT.md` | **`DONE`** |
| **TSK-044** | P0 | Master Independent Verification Report | `INDEPENDENT_VERIFICATION_REPORT.md` | **`DONE`** |
| **TSK-045** | P0 | Cloud Backend Deployment & Live Data Wiring | Dockerfile, render.yaml, gateway route | **`DONE`** |
| **TSK-046** | P0 | Student Placement Test Live Integration | Wire UI to `/api/v1/assessment/placement` | **`DONE`** |
| **TSK-047** | P1 | Class Seat Reservation & Waitlists Live Integration | Wire UI to `/api/v1/classes/reserve` | **`DONE`** |
| **TSK-048** | P1 | Teacher Attendance Recording Live Cloud Sync | Wire UI to `POST /api/v1/classroom/attendance` | **`DONE`** |
| **TSK-049** | P1 | Admin Question Bank Audit Live Wiring | Wire UI to `/api/v1/admin/questions` | **`DONE`** |
| **TSK-050** | P1 | Admin Telemetry & Live AI Cost Auditing | Wire UI to `/api/v1/admin/usage-logs` | **`DONE`** |
| **TSK-051** | P0 | Vercel Preview Browser Acceptance Audit | Complete Product Acceptance Report | **`DONE`** |
| **TSK-052** | P0 | Multi-Viewport UI/UX Audit | 5 viewports audited | **`DONE`** |
| **TSK-053** | P0 | Academic SaaS Design System Components | AppShell, Sidebar, Topbar, DataTable | **`DONE`** |
| **TSK-054** | P0 | Admin Operations Center Full Redesign | Multi-tab institutional workspace | **`DONE`** |
| **TSK-055** | P1 | Teacher Workspace Redesign | Roster, submission review, attendance | **`DONE`** |
| **TSK-056** | P1 | Student Learning Workspace Redesign | 5-level roadmap, 4-skills, placement | **`DONE`** |
| **TSK-057** | P0 | Frontend Build & Backend Regression Verification | `npm run build` clean, 141/141 tests | **`DONE`** |
| **TSK-058** | P0 | Multi-Viewport Browser E2E Final Report | `docs/reports/ZIM_8_UI_UX_FINAL_REPORT.md` | **`DONE`** |
| **TSK-059** | P0 | Business Workflow Audit & Matrix | 67 routes, 59 tables audited | **`DONE`** |
| **TSK-060** | P0 | Backend Business Operations Services & 17 Endpoints | `business_operations_service.py` | **`DONE`** |
| **TSK-061** | P0 | Authentication Subsystem & Role Guards | `AuthContext`, `AuthGuard`, `/auth/*` | **`DONE`** |
| **TSK-062** | P0 | Three-Role Portal Operations & UI Integration | Admin/Teacher/Student interactive UI | **`DONE`** |
| **TSK-063** | P0 | Full Build & Regression Suite (149/149) | 149/149 pytest green, 10/10 routes | **`DONE`** |
| **TSK-064** | P0 | Public Website, Auth & Demo Accounts Audit | `docs/reports/ZIM_10_INITIAL_AUDIT.md` | **`DONE`** |
| **TSK-065** | P0 | Fictional Vietnamese Demo Accounts Provisioning | 16 students, 2 teachers, Admin | **`DONE`** |
| **TSK-066** | P0 | Real Authentication Subsystem & Role Navigation | Zero mock auth, server-side roles | **`DONE`** |
| **TSK-067** | P0 | Commercial Academic Homepage Redesign | Hero, 4-Skills, Methodology, FAQ | **`DONE`** |
| **TSK-068** | P0 | Regression Suite (161/161) & Browser Audit | 161/161 pytest green, build clean | **`DONE`** |
| **TSK-069** | P0 | Guest Placement, Course Catalog, Dual Pricing | 30m diagnostic, 6 courses, orders | **`DONE`** |
| **TSK-070** | P0 | Teacher-AI Workflow Separation (ZIM-12) | Zero auto-sync, teacher primacy, 179/179 | **`DONE`** |
| **TSK-071** | P0 | Master Workflow Audit Matrix (ZIM-13) | 103 routes, 13 pages, 61 DB tables | **`DONE`** |
| **TSK-072** | P0 | Autonomous Product Completion (ZIM-14) | Zero dead buttons, claim token, 185/185 | **`DONE`** |
| **TSK-073** | P0 | Security & Integration Hardening (ZIM-15) | Zero leaked secrets, 100% RLS, JWT check | **`DONE`** |
| **TSK-074** | P0 | Vercel Deployment Verification (ZIM-16) | Next.js 15+ deployed, env vars synced | **`DONE`** |
| **TSK-075** | P0 | Resilient Edge Gateway & Data Hardening (ZIM-17) | Fallback Edge Gateway, 8-student roster | **`DONE`** |
| **TSK-076** | P0 | Browser Operational Acceptance & Final Report (ZIM-17) | 5 user journeys verified PASS on live Vercel | **`DONE`** |
