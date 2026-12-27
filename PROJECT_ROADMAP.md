# ZIM WEB — AUTHORITATIVE PROJECT ROADMAP

**Project:** ZIM WEB  
**Version:** 2.0 (Post-Mission 4.2.2 Baseline)  
**Date:** 2026-11-23  
**Status:** CANONICAL PROJECT LIFECYCLE ROADMAP  

---

## 1. MISSION LIFECYCLE OVERVIEW

```
  Mission 1-3.1                  Mission 4-4.2.2                 Mission 0 (Now)
┌──────────────────────┐       ┌──────────────────────┐       ┌──────────────────────┐
│  IELTS Knowledge &   │──────>│  Supabase Database   │──────>│ Autonomous Framework │
│  Hybrid RAG Core     │       │  & Storage Deploy    │       │  Project Brain Setup │
│  [VERIFIED / PASS]   │       │  [VERIFIED / PASS]   │       │  [IN PROGRESS]       │
└──────────────────────┘       └──────────────────────┘       └──────────┬───────────┘
                                                                         │
                                                                         ▼
  Mission 6-7                    Mission 5.1                    Mission 5.1 (Next)
┌──────────────────────┐       ┌──────────────────────┐       ┌──────────────────────┐
│  Next.js Frontend    │<──────│  Backend Persistence │<──────│ Cloud Integration,   │
│  & Teacher Dashboards│       │  & Cloud Bridging    │       │ Runtime RBAC & Tutor │
│  [PLANNED]           │       │  [READY]             │       │ [READY TO RESUME]    │
└──────────────────────┘       └──────────────────────┘       └──────────────────────┘
```

---

## 2. DETAILED PHASE BREAKDOWN & STATUS

### Phase 1: Knowledge Intelligence & RAG Core (Missions 1.0 — 3.1)
- **Status:** **COMPLETED & VERIFIED**
- **Milestones Achieved:**
  - Ingestion of 6 IELTS reference books into 1,061 deterministic text chunks.
  - Setup of ChromaDB vector collections (`local` ONNX 384d, `v2` Gemini 3072d, `v1` Gemini baseline 3072d).
  - Hybrid retrieval algorithm with Reciprocal Rank Fusion (RRF) and BM25 re-ranking.
  - Gemini generation (`gemini-3.5-flash`) with automated citation verification and honest abstention.
- **Reference Reports:** `MISSION_3_1_INDEPENDENT_RAG_QUALITY_AUDIT.md`, `MISSION_3_1_BENCHMARK_RESULTS.json`.

---

### Phase 2: Relational Schema & Storage Security (Missions 4.0 — 4.2.2)
- **Status:** **COMPLETED & VERIFIED**
- **Milestones Achieved:**
  - Database architecture design supporting Student, Teacher, Admin roles.
  - Live deployment of 3 SQL migrations via `supabase_mcp` to project `nyljdgkmmfuthfioyscx`:
    1. `202611220001_zim_learning_foundation.sql` (12 tables, 14 policies, 4 functions, 1 trigger)
    2. `202611230002_zim_learning_platform_schema.sql` (Cumulative 41 tables, 73 policies, 9 functions, 13 indexes)
    3. `202611230003_zim_storage_security.sql` (4 storage buckets, 9 storage RLS policies)
  - PostgREST live REST endpoint operational (`HTTP 200 OK []` on `/rest/v1/profiles`).
- **Reference Reports:** `MISSION_4_2_1_SUPABASE_DEPLOYMENT_RECOVERY_REPORT.md`, `MISSION_4_2_2_STORAGE_DEPLOYMENT_REPORT.md`.

---

### Phase 3: Autonomous Operating Framework (Mission 0)
- **Status:** **CURRENT MISSION (IN PROGRESS)**
- **Milestones:**
  - Build persistent Project Brain (`AGENTS.md`, 16 canonical documents, `docs/` structure).
  - Establish native Agent Skills framework (13 skills in `.agent/skills/`).
  - Deploy autonomous task engine with persistent queue and handover protocol.
  - Document all 20 business workflows and complete database data dictionary.

---

### Phase 4: Cloud-Backend Integration & Runtime Security (Mission 5.1)
- **Status:** **READY TO EXECUTE (NEXT)**
- **Milestones:**
  - Bridge FastAPI `learning_service.py` to persist data directly to Supabase Cloud PostgreSQL tables.
  - Complete live runtime RBAC verification with real authenticated JWT tokens.
  - Complete live storage runtime verification (authenticated upload/download testing).
  - Complete AI Tutor skill evaluation tests (Listening, Reading, Writing, Speaking, Vocab/Grammar).
  - Final regression test run across all 59+ automated tests.

---

### Phase 5: Student Learning Portal Frontend (Mission 6.0)
- **Status:** **PLANNED**
- **Milestones:**
  - Initialize Next.js 15+ App Router application with Tailwind CSS and shadcn/ui.
  - Build Student Dashboard, Course Catalog, and Interactive Lesson Viewer.
  - Build AI Tutor chat pane with real-time streaming and citation preview.
  - Build Essay Submission & Writing Rubric Feedback viewer.
  - Build Voice Recording widget for Speaking practice with audio playback.

---

### Phase 6: Teacher & Admin Management Consoles (Mission 7.0)
- **Status:** **PLANNED**
- **Milestones:**
  - Teacher Classroom Cohort management and enrollment code generation.
  - Assignment creation and submission grading interface with AI score override.
  - Admin Curriculum authoring console and knowledge ingestion dashboard.
  - Real-time AI token consumption, latency, and cost telemetry dashboard.

---

### Phase 7: Production Staging, Security Hardening & Launch (Mission 8.0)
- **Status:** **PLANNED**
- **Milestones:**
  - Automated CI/CD pipeline via GitHub Actions.
  - End-to-end automated testing with Playwright.
  - Production SSL, custom domains, and Cloudflare DDoS/WAF protection.
  - Operational runbooks, backup schedules, and monitoring alerts.
