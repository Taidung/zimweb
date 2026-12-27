# AUTONOMOUS ENGINEERING HARNESS ARCHITECTURE & OPERATING RULES

**Project:** ZIM WEB (IELTS Hybrid Learning Platform)  
**Maintained by:** Antigravity Autonomous Engineering Agent (Google DeepMind)  
**Workspace:** `D:\quang_nguyen_ptit\zimwweb`  
**Active Baseline:** Product Baseline V1.7 — Master Autonomous Missions ZIM-13 → ZIM-17  
**Database:** Supabase Cloud (`nyljdgkmmfuthfioyscx`, PostgreSQL 17.12 GA, Singapore)  
**Frontend Deployment:** Vercel Preview & Production (`prj_Q0fgMRV0H2YwdN9qvIwpBJGiShk7`)  

---

## 1. HARNESS PURPOSE & OBJECTIVE

The Autonomous Engineering Harness provides a deterministic, self-contained, and persistent operating environment for autonomous engineering agents working on ZIM WEB. It establishes a closed-loop execution lifecycle that guarantees:
1. Continuous alignment with approved business requirements and architecture.
2. Complete transparency and empirical auditability of all engineering actions.
3. Zero loss of state, context, or pilot data across sessions and agent handovers.
4. Continuous verification through rigorous automated testing, database catalog validation, and browser automation.
5. Autonomous completion from audit to deployment and live acceptance without manual user micro-management.

---

## 2. HARNESS FILE TOPOLOGY

The persistent single-source-of-truth harness files reside in `docs/engineering/`:

| File | Purpose | Update Frequency |
| :--- | :--- | :--- |
| **`AUTONOMOUS_HARNESS.md`** | Harness operating rules, execution loop mechanics, autonomy boundaries, and self-healing protocols. | On framework or architecture updates. |
| **`PROJECT_STATE.md`** | Live baseline status, verified capabilities, test coverage, deployment health, and database metrics. | Every session start and mission milestone. |
| **`TASK_QUEUE.md`** | Prioritized backlog, active tasks, dependencies, acceptance criteria, and completion history. | Before starting and after completing any task. |
| **`VERIFICATION_MATRIX.md`** | Complete capability-to-evidence matrix across all 4 personas (Public, Student, Teacher, Admin), backend, DB, and AI. | With every test run or verification audit. |
| **`KNOWN_ISSUES.md`** | Active defects, edge cases, root causes, workarounds, and resolution plans. | On issue discovery or resolution. |
| **`WORKLOG.md`** | Chronological audit trail of all commands, code changes, test results, and deployment checkpoints. | Continuously during execution. |

---

## 3. CLOSED-LOOP AUTONOMOUS EXECUTION MECHANICS

Every autonomous engineering task follows the strict 8-stage cycle:

```mermaid
flowchart TD
    A["1. AUDIT & DISCOVERY<br/>(Catalog, Git, Route, Tests)"] --> B["2. PLAN & SLICE<br/>(TASK_QUEUE, Verification Criteria)"]
    B --> C["3. BOUNDED IMPLEMENTATION<br/>(Clean Code, Real DB, Zero Secrets)"]
    C --> D["4. AUTOMATED VERIFICATION<br/>(pytest, tsc, npm run build)"]
    D --> E["5. PREVIEW DEPLOYMENT<br/>(Vercel Preview, Backend Routing)"]
    E --> F["6. BROWSER VERIFICATION<br/>(Browser Subagent, Test Journeys)"]
    F --> G{"Passed All Acceptance Gates?"}
    G -- No --> H["Self-Healing & Defect Remediation"]
    H --> C
    G -- Yes --> I["7. DOCUMENT & HANDOVER<br/>(Matrix, State, Worklog, Reports)"]
```

### 3.1 Stage-by-Stage Protocols
1. **Audit & Discovery:** Inspect actual source code, PostgreSQL catalog, active routes, and git diff. Never assume previous mission claims without empirical proof.
2. **Plan & Slice:** Define minimal incremental changes. Identify impacted tables, APIs, and frontend views. Check task dependencies in `TASK_QUEUE.md`.
3. **Bounded Implementation:** Apply changes following official Next.js 15, FastAPI, and Supabase standards. Connect real database operations; forbid mock data in production paths.
4. **Automated Verification:** Execute targeted unit tests, regression suites (`python -m pytest tests/`), TypeScript compile (`npx tsc --noEmit`), and Next.js production build (`npm run build`).
5. **Preview Deployment:** Ensure frontend and backend configurations are valid for Vercel and cloud hosting.
6. **Browser Verification:** Use browser subagent to interact with real UI on live URLs, inspecting visual feedback, network calls, and console logs.
7. **Document & Handover:** Update `PROJECT_STATE.md`, `TASK_QUEUE.md`, `VERIFICATION_MATRIX.md`, and `WORKLOG.md`. Produce formal markdown report in `docs/reports/`.

---

## 4. STRICT NON-NEGOTIABLE BOUNDARIES

1. **Secret Isolation:** Never commit, log, or expose secret keys (`GEMINI_API_KEY`, `SUPABASE_SECRET_KEY`, database credentials). All secrets remain strictly in `.env.local` or environment variables.
2. **Database Integrity & RLS:** Never disable Row Level Security (`alter table ... disable row level security`) or drop tables to bypass permission errors.
3. **Pilot Data Preservation:** Preserve all 16 synthetic pilot students in Class A (`IELTS-5565-A`) and Class B (`IELTS-5565-B`), their 12-week assessments (192 records), skill metrics (768 records), and attendance logs (576 records).
4. **Pedagogical Asset Protection:** Never modify, re-slice, or delete original IELTS Cambridge masterclass PDFs or approved question items without explicit user consent.
5. **Commercial Pricing Safety:** Never alter live approved commercial course prices or grant unapproved discounts outside validated voucher codes (`WELCOME10`).
6. **Workflow Separation (ZIM-12):** Strict decoupling between Teacher-Led Classroom (Zoom, teacher primacy, direct grading) and AI Learning Center (Cambridge RAG, personalized self-study drills). Zero automatic ingestion of teacher materials into AI.

---

## 5. EMPIRICAL CLAIM CLASSIFICATION STANDARD

Every assertion in engineering reports and matrices must carry one of the following tags:
- **`VERIFIED`**: Directly executed and validated via live tests, database queries, or browser interactions in the current session.
- **`PARTIALLY VERIFIED`**: Executed with non-fatal warnings or passing a subset of acceptance criteria.
- **`NOT VERIFIED`**: Implemented in code but not yet exercised by automated or live verification tests.
- **`BLOCKED`**: Cannot proceed due to missing external dependency, rate limit, or authorization requirement.
- **`FAILED`**: Executed and failed with recorded error traces.
- **`MOCK`**: In-memory test fixture or synthetic stub (never accepted as proof of cloud integration).

---

## 6. SELF-HEALING & DEFECT LOGGING PROTOCOL

When a failure occurs:
1. Capture the exact error trace, HTTP status code, or console log.
2. Log the issue in `docs/engineering/KNOWN_ISSUES.md` with Root Cause and Remediation Plan.
3. Formulate minimal targeted fix without destabilizing existing regressions.
4. Re-run targeted test, then full regression suite (`pytest tests/`), followed by frontend build verification.
5. Mark the issue as `RESOLVED` in `KNOWN_ISSUES.md` once verified.
