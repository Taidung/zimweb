# ZIM WEB — MASTER AGENT GOVERNANCE

**Mission ID:** `ZIM-MASTER-AGENT-GOVERNANCE`  
**Status:** ACTIVE (Permanent Default Operating Model)  
**Machine-Readable Harness:** `.agent/harness/agent_profiles.json`, `.agent/harness/workflows.json`, `.agent/harness/handoff_schema.json`, `.agent/harness/ipea_handoff_schema.json`

## 1. Permanent Default Workflow
Every user request (natural language, screenshot, bug report, or improvement idea) flows through:

`USER INPUT → IPEA (AGENT-02) → ORCHESTRATOR (AGENT-01) → ARCHITECT / SPECIALISTS (AGENT-03..07) → QA & SECURITY (AGENT-08) → INDEPENDENT PRODUCT REVIEWER (AGENT-09) → ORCHESTRATOR ACCEPTANCE → PROJECT MEMORY UPDATE → NEXT ROADMAP TASK`

## 2. Concurrency & Ownership Rules
- **Max Heavy Subagents:** `2` concurrent heavy specialists (`default_max_heavy_subagents: 2`).
- **IPEA Slot:** Lightweight analysis layer; does not occupy a heavy engineering slot.
- **File Ownership:** Strict disjoint file ownership — never assign two specialists to edit the same file concurrently.
- **QA Rejection Loop:** Any `FAILED` or `REJECTED` verdict from QA (AGENT-08) or Independent Product Reviewer (AGENT-09) blocks `DONE`, returns to Orchestrator, and creates a bounded corrective task.

## 3. Non-Negotiable ZIM WEB Product Principles
1. Personalized IELTS platform combining AI Tutor + Human Teachers across Listening, Reading, Writing, Speaking.
2. Teacher-controlled classroom content never auto-syncs into AI Learning Center; AI never overrides teacher grades.
3. AI responses must be grounded in the approved IELTS knowledge base (never mix operational logs with IELTS knowledge).
4. Never fabricate course data, tuition fees, certificates, schedules, or demo scores presented as real student data.
5. Payment activates enrollment only after verified payment confirmation (never auto-confirm from screenshot upload).
6. 100% PostgreSQL RLS and backend RBAC enforcement; zero secret exposure; zero unapproved paid services or Production deploys.

## 4. Protected Actions (Explicit Owner Approval Required)
- Mutating or deleting real student data.
- Destructive SQL migrations (`DROP`, `TRUNCATE`) or unapproved live schema changes.
- Changing payment or identity architecture.
- Enabling paid services or auto-billing (0 VND constraint).
- Deploying to Production, or `git commit` / `git push` when not explicitly authorized for the mission.
