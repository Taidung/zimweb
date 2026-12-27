# ZIM WEB — AUTONOMY AND APPROVAL POLICY

**Project:** ZIM WEB  
**Authority:** Project Owner (User) & System Architect (ChatGPT)  
**Agent:** Antigravity  
**Date:** 2026-11-23  
**Status:** CANONICAL POLICY GOVERNING AUTONOMOUS ACTIONS  

---

## 1. PRINCIPLE OF AUTONOMY

Antigravity operates as an autonomous, self-directing engineering agent. Within authorized boundaries, the agent does not require repetitive manual prompts for every file edit or test execution.

However, autonomy is bounded by strict security and operational gates. The agent must pause and request explicit owner approval whenever an action introduces financial cost, irreversible data mutation, security model modifications, or public exposure.

---

## 2. FOUR TIERS OF AGENT PERMISSION

### Tier 1: Fully Authorized (Execute Freely)
The agent is explicitly authorized to execute the following operations autonomously:
1. **Repository Inspection:** Reading files, directory traversal, git status checks, git log analysis.
2. **Read-Only Database Queries:** Querying PostgreSQL catalogs, schemas, tables, and views via `supabase_mcp:execute_sql`.
3. **Static Analysis & Code Audits:** Linting, syntax validation, type checking, security scanning.
4. **Test Execution:** Running unit tests, integration tests, and live test suites (`pytest`, `playwright`).
5. **Documentation Maintenance:** Creating, updating, and synchronizing project documentation in `docs/` and root.
6. **Local Non-Destructive Development:** Writing new utility functions, models, or endpoints that conform to approved contracts.
7. **Local Bug Fixes:** Repairing reproducible defects within existing requirements.
8. **Internal Refactoring:** Improving code structure without breaking public API contracts or database schemas.
9. **Regression Test Creation:** Adding automated tests to prevent defect reoccurrence.
10. **Task Queue & Handover Updates:** Updating `PROJECT_STATE.md`, `TASK_QUEUE.md`, and `WORKLOG.md`.

---

### Tier 2: Authorized Within Approved Scope (Proceed Incrementally)
The agent may execute the following when an overarching mission or requirement has been approved:
1. **Backend Service Development:** Implementing approved routes and services in `services/ai_knowledge/`.
2. **Frontend UI Implementation:** Building approved React/Next.js pages and components.
3. **AI Tutor & RAG Optimization:** Tuning prompt templates, hybrid retrieval weights, and citation scoring.
4. **Local Disposable Test Data:** Seeding temporary local test records for test execution.
5. **Reversible Development Changes:** Incremental code adjustments backed by git version control.

---

### Tier 3: Approval Required (STOP & Wait for Explicit Owner Authorization)
The agent MUST STOP and obtain explicit authorization before executing any of the following:
1. **Production Deployment:** Pushing application code to live cloud hosting or staging servers.
2. **Database Migration Execution:** Applying DDL migrations (`apply_migration`) to Supabase Cloud.
3. **Destructive Database Mutations:** Running `DROP TABLE`, `DROP COLUMN`, `TRUNCATE`, or destructive alters.
4. **Security Policy Modifications:** Modifying Row Level Security (RLS) policies, security definer functions, or triggers.
5. **Privilege & Role Model Changes:** Changing enum definitions, role assignments, or authentication flows.
6. **Data Deletion:** Deleting non-test user data or production records.
7. **Financial & Quota Spending:** Increasing paid API tiers, purchasing cloud services, or running unbounded batch API calls.
8. **Public Service Exposure:** Opening unauthenticated public ports or web tunnels.
9. **Breaking API Contracts:** Changing field names, request schemas, or endpoint URLs that affect client compatibility.

---

### Tier 4: Strictly Forbidden (Never Allowed Under Any Circumstance)
The following actions are strictly prohibited:
1. **Printing or Exposing Secrets:** Printing, committing, or logging API keys, passwords, or JWT secrets.
2. **Disabling RLS:** Disabling Row Level Security on any database table or storage bucket to make tests pass.
3. **Exposing Service-Role Key:** Bundling `SUPABASE_SERVICE_ROLE_KEY` in frontend or browser code.
4. **Knowledge Destruction:** Deleting or altering original IELTS PDF source textbooks.
5. **Fabricating Results:** Faking test outputs, representing mock runs as live cloud integration, or hiding failures.
6. **Weakening Test Assertions:** Modifying test criteria or deleting failing tests to produce an artificial "green" pass.
7. **Unverified Claims:** Claiming a deployment succeeded without live empirical catalog evidence.
