# ZIM WEB — ENGINEERING & ARCHITECTURE DOCUMENTATION

Welcome to the central documentation index for **ZIM WEB**, a modern, AI-powered English learning platform focused on personalized IELTS preparation across Listening, Reading, Writing, and Speaking.

---

## 1. MISSION PROGRESS TRACKER

| Mission | Name | Scope / Focus | Status | Gate Status | Report / Deliverables |
|---|---|---|---|---|---|
| **Mission 1** | **Project Baseline & Git** | Repository initialization, safe backups, baseline audit & architecture docs | **COMPLETED** | **GATE 1 APPROVED** | [`docs/missions/MISSION_1_REPORT.md`](file:///D:/quang_nguyen_ptit/zimwweb/docs/missions/MISSION_1_REPORT.md) |
| **Mission 2** | **Knowledge Base Recovery** | Repair Speaking PDF (`Identity-H` CMap/OCR), recover missing chunks, provenance validation | **COMPLETED** | **AWAITING GATE 2 APPROVAL** | [`docs/knowledge/KNOWLEDGE_BASE_RECOVERY_REPORT.md`](file:///D:/quang_nguyen_ptit/zimwweb/docs/knowledge/KNOWLEDGE_BASE_RECOVERY_REPORT.md) |
| **Mission 3** | **Gemini & RAG** | Quota recovery, embedding fallback/upgrade, grounded 4-skill RAG, 40-question benchmark | PLANNED | Gate 3 Pending | `docs/ai/RAG_EVALUATION_REPORT.md` |
| **Mission 4** | **Supabase & Database** | Supabase connection, schema completion, teacher RLS policy, auth flows | PLANNED | Gate 4 Pending | `docs/database/SUPABASE_SCHEMA.md` |
| **Mission 5** | **Backend & AI Agents** | FastAPI service, 4 specialized IELTS skill agents, personalization engine, scoring | PLANNED | Gate 5 Pending | `docs/backend/API_SPECIFICATION.md` |
| **Mission 6** | **Frontend Portals** | Next.js 14/15 App Router, Student/Teacher/Admin responsive web applications | PLANNED | Gate 6 Pending | `docs/frontend/FRONTEND_IMPLEMENTATION_REPORT.md` |
| **Mission 7** | **Integration & E2E Testing**| End-to-end user journeys, security testing, performance profiling, RBAC validation | PLANNED | Gate 7 Pending | `docs/testing/E2E_TEST_REPORT.md` |
| **Mission 8** | **Production Readiness** | Deployment runbooks, containerization, monitoring, disaster recovery | PLANNED | Gate 8 Pending | `docs/release/PRODUCTION_READINESS_REPORT.md` |

---

## 2. CENTRAL DOCUMENTATION DIRECTORY

### Architecture & System Design
- [`docs/architecture/PROJECT_BASELINE.md`](file:///D:/quang_nguyen_ptit/zimwweb/docs/architecture/PROJECT_BASELINE.md): Comprehensive baseline assessment, physical file inventory, and current capabilities.
- [`docs/architecture/SYSTEM_ARCHITECTURE.md`](file:///D:/quang_nguyen_ptit/zimwweb/docs/architecture/SYSTEM_ARCHITECTURE.md): Target system architecture, component topologies, data models, and role boundaries.
- [`docs/audit/ZIM_WEB_CURRENT_STATE_AUDIT.md`](file:///D:/quang_nguyen_ptit/zimwweb/docs/audit/ZIM_WEB_CURRENT_STATE_AUDIT.md): Master read-only engineering audit report.

### Operations, Backup & Recovery
- [`docs/operations/BACKUP_AND_RECOVERY.md`](file:///D:/quang_nguyen_ptit/zimwweb/docs/operations/BACKUP_AND_RECOVERY.md): Backup procedures, SHA-256 verification, and disaster recovery runbooks.

### Technical Debt & Maintenance
- [`docs/engineering/TECH_DEBT.md`](file:///D:/quang_nguyen_ptit/zimwweb/docs/engineering/TECH_DEBT.md): Prioritized P0–P3 technical debt register with remediation roadmap.

---

## 3. PROJECT ROLES & ACCESS OVERVIEW

- **Student:** Target setting, placement testing, personalized roadmap, 4-skill lesson consumption, submission review, AI explanation.
- **Teacher:** Cohort management, assignment distribution, human scoring, AI assessment review & override.
- **Admin:** User/role management, knowledge base ingestion monitoring, AI model configuration, platform telemetry.

---

*Index maintained by the Lead Software & DevOps Engineer. Last updated: 2026-11-22.*
