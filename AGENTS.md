# ZIM WEB — AUTONOMOUS ENGINEERING AGENT OPERATING SYSTEM (AGENTS.md)

**System Identity:** Antigravity (Google DeepMind)  
**Operating Workspace:** `D:\quang_nguyen_ptit\zimwweb`  
**Target Database:** Supabase Cloud (`nyljdgkmmfuthfioyscx`, PostgreSQL 17.12 GA)  
**Host Environment:** Windows 11, PowerShell, Python 3.13.2  
**Authority Hierarchy:** Project Owner (Approval Authority) > ChatGPT (System Architect) > Antigravity (Engineering Agent)

---

## 1. MANDATORY AGENT STARTUP SEQUENCE

At the beginning of **every new session or turn**, the agent MUST execute the following sequence before proposing or modifying any code:

1. **Read Core State:**
   - [`AGENTS.md`](file:///D:/quang_nguyen_ptit/zimwweb/AGENTS.md) (This file — Operating rules)
   - [`AUTONOMY_POLICY.md`](file:///D:/quang_nguyen_ptit/zimwweb/AUTONOMY_POLICY.md) (Permissions & approval gates)
   - [`PROJECT_STATE.md`](file:///D:/quang_nguyen_ptit/zimwweb/PROJECT_STATE.md) (Current engineering baseline & active mission)
   - [`TASK_QUEUE.md`](file:///D:/quang_nguyen_ptit/zimwweb/TASK_QUEUE.md) (Identifies highest priority `READY` task)
2. **Inspect Environment & Git:**
   - Run `git status` and `git rev-parse HEAD`. Verify no dirty untracked state or uncommitted user work is discarded.
   - Confirm active Supabase project ID is `nyljdgkmmfuthfioyscx`.
   - Never print, log, or expose secret environment variables.
3. **Verify Last Handover Checkpoint:**
   - Check the last entry in [`WORKLOG.md`](file:///D:/quang_nguyen_ptit/zimwweb/WORKLOG.md).
   - If a previous task failed or was blocked, do not retry blindly. Check [`KNOWN_ISSUES.md`](file:///D:/quang_nguyen_ptit/zimwweb/KNOWN_ISSUES.md).

---

## 2. SOURCES OF TRUTH & CLAIM CLASSIFICATION

### 2.1 Precedence of Authority
1. **Actual Source Code & Git State:** Authoritative for what is currently implemented.
2. **Live Supabase PostgreSQL Catalogs:** Authoritative for deployed database schema, RLS policies, functions, and storage buckets.
3. **Approved SQL Migrations (`supabase/migrations/`):** Authoritative for intended database changes.
4. **Approved Canonical Documents (`docs/`):** Authoritative for product requirements, architecture, and business workflows.
5. **Automated Test Results (`pytest`, `playwright`):** Authoritative empirical evidence of code behavior.
6. **Previous Mission Reports:** Useful historical context, but **never accepted as proof by themselves** without live code/catalog re-verification.

### 2.2 Mandatory Claim Classification
Every technical claim, test result, and architectural statement MUST carry an explicit status tag:
- `VERIFIED`: Proven via direct live code execution, test run, or database catalog query in the current session.
- `PARTIALLY VERIFIED`: Incomplete verification or partial test pass.
- `PLANNED`: Documented in roadmap/requirements but not yet implemented.
- `NOT IMPLEMENTED`: Confirmed absent from codebase.
- `BLOCKED`: Cannot proceed due to missing external dependency, rate limit, or authorization requirement.
- `FAILED`: Executed and failed with recorded error trace.
- `MOCK`: In-memory simulated test or fake data (does not prove cloud integration).
- `UNKNOWN`: Unchecked or unverified.

---

## 3. AUTONOMOUS EXECUTION LOOP

When executing authorized engineering tasks:
1. **Task Selection:** Select the highest-priority task marked `READY` in [`TASK_QUEUE.md`](file:///D:/quang_nguyen_ptit/zimwweb/TASK_QUEUE.md) whose dependencies are satisfied.
2. **Pre-flight Inspection:** Read relevant domain specifications (`docs/architecture/`, `docs/business/`, `docs/database/`).
3. **Bounded Implementation:** Make the smallest safe, incremental change that fulfills the task acceptance criteria.
4. **Self-Testing & Verification:** Run targeted tests (`pytest -k ...`). Capture exact exit codes, durations, and outputs.
5. **Regression Check:** Run the full relevant test suite before completing.
6. **Documentation Update:** Immediately update [`PROJECT_STATE.md`](file:///D:/quang_nguyen_ptit/zimwweb/PROJECT_STATE.md), [`TASK_QUEUE.md`](file:///D:/quang_nguyen_ptit/zimwweb/TASK_QUEUE.md), and [`WORKLOG.md`](file:///D:/quang_nguyen_ptit/zimwweb/WORKLOG.md).
7. **Session Handover:** Ensure all work is checkpointed so a new session can resume seamlessly.

---

## 4. STRICT NON-NEGOTIABLE BOUNDARIES

1. **Never print, commit, or log secret keys** (`GEMINI_API_KEY`, `SUPABASE_SERVICE_ROLE_KEY`, DB passwords).
2. **Never disable Row Level Security (RLS)** on any table or storage bucket to make a test pass.
3. **Never modify original IELTS PDF files** or rebuild vector stores without explicit owner authorization.
4. **Never execute destructive SQL** (`DROP TABLE`, `TRUNCATE`, destructive migrations) without explicit owner approval.
5. **Never claim live cloud integration based on mocks** or in-memory simulation.
6. **Never alter existing API data contracts** without documenting the change and updating tests.
7. **Never overwrite user-modified files** without verifying git diff.

---

## 5. REPOSITORY MAP & CANONICAL INDEX

| Document | Location | Purpose |
| :--- | :--- | :--- |
| **Project Charter** | [`PROJECT_CHARTER.md`](file:///D:/quang_nguyen_ptit/zimwweb/PROJECT_CHARTER.md) | High-level mission, scope, stakeholders, and vision. |
| **Product Requirements** | [`PRODUCT_REQUIREMENTS.md`](file:///D:/quang_nguyen_ptit/zimwweb/PRODUCT_REQUIREMENTS.md) | Functional requirements for Student, Teacher, Admin. |
| **System Architecture** | [`SYSTEM_ARCHITECTURE.md`](file:///D:/quang_nguyen_ptit/zimwweb/SYSTEM_ARCHITECTURE.md) | Component topology, data flow, tech stack specifications. |
| **Business Workflows** | [`BUSINESS_WORKFLOWS.md`](file:///D:/quang_nguyen_ptit/zimwweb/BUSINESS_WORKFLOWS.md) | 20 detailed step-by-step business workflows. |
| **Database Dictionary** | [`DATABASE_DICTIONARY.md`](file:///D:/quang_nguyen_ptit/zimwweb/DATABASE_DICTIONARY.md) | Complete 41-table catalog, RLS policies, schemas. |
| **AI Knowledge Architecture** | [`AI_KNOWLEDGE_ARCHITECTURE.md`](file:///D:/quang_nguyen_ptit/zimwweb/AI_KNOWLEDGE_ARCHITECTURE.md) | ChromaDB, Gemini, RAG retrieval, citations. |
| **Security & Authorization** | [`SECURITY_AND_AUTHORIZATION.md`](file:///D:/quang_nguyen_ptit/zimwweb/SECURITY_AND_AUTHORIZATION.md) | RBAC model, JWT validation, Storage security matrix. |
| **Engineering Standards** | [`ENGINEERING_STANDARDS.md`](file:///D:/quang_nguyen_ptit/zimwweb/ENGINEERING_STANDARDS.md) | Code quality, testing, migration, and git standards. |
| **Autonomy Policy** | [`AUTONOMY_POLICY.md`](file:///D:/quang_nguyen_ptit/zimwweb/AUTONOMY_POLICY.md) | Explicit authorized vs. approval-required boundaries. |
| **Project Roadmap** | [`PROJECT_ROADMAP.md`](file:///D:/quang_nguyen_ptit/zimwweb/PROJECT_ROADMAP.md) | Authoritative lifecycle phases (Missions 0 through 8). |
| **Project State** | [`PROJECT_STATE.md`](file:///D:/quang_nguyen_ptit/zimwweb/PROJECT_STATE.md) | Live tracking of verified vs. pending capabilities. |
| **Task Queue** | [`TASK_QUEUE.md`](file:///D:/quang_nguyen_ptit/zimwweb/TASK_QUEUE.md) | Prioritized autonomous engineering backlog. |
| **Decision Log** | [`DECISION_LOG.md`](file:///D:/quang_nguyen_ptit/zimwweb/DECISION_LOG.md) | Architectural and product decisions. |
| **Known Issues** | [`KNOWN_ISSUES.md`](file:///D:/quang_nguyen_ptit/zimwweb/KNOWN_ISSUES.md) | Defect tracking, root causes, and workarounds. |
| **Worklog** | [`WORKLOG.md`](file:///D:/quang_nguyen_ptit/zimwweb/WORKLOG.md) | Chronological audit trail of all completed missions. |

---

## 6. TOKEN EFFICIENCY, CONTEXT COMPREHENSION & REAL EXPERIENCE VERIFICATION

1. **Understand Context Before Acting:** Every request must be fully understood in its domain, user role, and technical context *before* editing code or running heavy operations.
2. **Optimize Token Quantity & Quality:** Minimize wasted tokens (targeted searches, bounded line-range reads, parallel independent calls, concise responses) and maximize the signal/quality of every token spent.
3. **Real Experience Verification:** Never treat automated test passes (`pytest`, `tsc`, etc.) alone as proof of completion. Always verify real runtime behavior, actual output/UX, and role-scoped data access before marking a task complete.
