# MISSION 5.1 — REPOSITORY & BACKEND BASELINE AUDIT

**Project:** ZIM WEB  
**Workspace:** `D:\quang_nguyen_ptit\zimwweb`  
**Role:** Senior AI Engineering Infrastructure Architect & Backend Security Engineer  
**Date:** 2026-11-23  
**Status:** COMPLETE (Phase A Baseline Audit)  
**Git HEAD:** `10867fe5341bfd716336d51a6f0abc28d46937fa`  
**Target Supabase Project ID:** `nyljdgkmmfuthfioyscx`

---

## 1. EXECUTIVE SUMMARY & ARCHITECTURAL OVERVIEW

An exhaustive baseline audit of the ZIM WEB codebase was conducted prior to executing runtime cloud verification and security tests.

### Current System Topology:
```
                      ┌────────────────────────────────────────────────────────┐
                      │                 Client Layer (Upcoming)                │
                      │          Next.js / Browser Web Components              │
                      └───────────────────────────┬────────────────────────────┘
                                                  │ HTTP (REST + JWT)
                                                  ▼
                      ┌────────────────────────────────────────────────────────┐
                      │           FastAPI Backend API (Port 8000)              │
                      │             services/ai_knowledge/app.py               │
                      └─────┬───────────────────┬───────────────────┬──────────┘
                            │                   │                   │
               Auth Verification                │              IELTS Prompting
             (JWT Bearer Validation)            │             & Grounded Feedback
                            │                   │                   │
                            ▼                   ▼                   ▼
                 ┌──────────────────────┐ ┌───────────┐ ┌──────────────────────┐
                 │    Supabase Auth     │ │ In-Memory │ │  Google Gemini API   │
                 │   (Remote Cloud)     │ │ Academic  │ │  (gemini-3.5-flash)  │
                 │ nyljdgkmmfuthfioyscx │ │  Catalog  │ │   Token Telemetry    │
                 └──────────┬───────────┘ └───────────┘ └──────────┬───────────┘
                            │                                      │
                 PostgreSQL RLS Catalog                            │ Grounding
                   (41 Tables, 73 Policies)                        │ Context
                            │                                      │
                            ▼                                      ▼
                 ┌──────────────────────┐               ┌──────────────────────┐
                 │  Supabase Cloud DB   │               │   ChromaDB Vector    │
                 │  (PostgreSQL 17.12)  │               │   Store (3 Colls)    │
                 │ 4 Buckets, 9 Policies│               │  1,061 Chunks (ONNX) │
                 └──────────────────────┘               └──────────────────────┘
```

---

## 2. REPOSITORY & GIT BASELINE

- **Active Branch:** `main`
- **Current HEAD Commit:** `10867fe5341bfd716336d51a6f0abc28d46937fa`
- **Working Tree State:**
  - `modified: supabase/migrations/202611220001_zim_learning_foundation.sql` (Owner-approved 2-line PL/pgSQL fix: `end;` -> `end if;` in `prevent_privileged_self_assignment()`).
  - `modified: supabase/migrations/202611230003_zim_storage_security.sql` (Owner-approved 1-line removal of redundant `alter table storage.objects enable row level security;`).
  - Untracked audit and deployment reports from Missions 4.1, 4.1.1, 4.2, 4.2.1, 4.2.2.
  - Zero application code modifications prior to Mission 5.1.

---

## 3. BACKEND API ARCHITECTURE & ENDPOINTS

The backend is built with FastAPI (`services/ai_knowledge/app.py`) and exposes **29 distinct API endpoints** across two generations:

### 3.1 Legacy Knowledge Service Endpoints (Mission 3 Backwards Compatibility)
1. `GET /knowledge/health`: Service health, active embedding registry, supported collections.
2. `POST /knowledge/ingest`: PDF document chunking and vector ingestion trigger.
3. `POST /knowledge/retrieve`: Retrieval across IELTS skills with filter parameters.
4. `POST /knowledge/ask`: Single-turn question answering using RAG.
5. `POST /knowledge/search`: Parameterized multi-field knowledge search.
6. `POST /knowledge/tutor`: Grounded answer generation with profile context.
7. `POST /knowledge/validate-citations`: Verifies evidence grounding of an answer.

### 3.2 Platform REST API v1 Endpoints (Mission 5 Core)
- **System Health:**
  8. `GET /api/v1/health`: System health and active model metadata.
- **Authentication & User Profile:**
  9. `GET /api/v1/auth/me`: Returns current user profile decoded from verified JWT/context.
  10. `GET /api/v1/profile`: Alias for current user profile.
  11. `PATCH /api/v1/profile`: Updates profile fields (name, avatar, language, phone).
  12. `GET /api/v1/profile/learning`: Fetches student IELTS band targets and pace.
  13. `PUT /api/v1/profile/goals`: Updates target overall and skill band scores.
- **Curriculum & Progress:**
  14. `GET /api/v1/courses`: Lists available published IELTS preparation courses.
  15. `GET /api/v1/courses/{course_id}/modules`: Lists modules in a course.
  16. `GET /api/v1/lessons/{lesson_id}`: Retrieves lesson detail, objectives, and content.
  17. `POST /api/v1/lessons/{lesson_id}/progress`: Records completion status and time spent.
- **Classroom & Cohorts:**
  18. `GET /api/v1/classes`: Lists cohorts where the user is enrolled or teaching.
  19. `POST /api/v1/classes/join`: Joins a class cohort via invite code.
  20. `GET /api/v1/classes/{class_id}/assignments`: Lists homework assignments for a class.
  21. `POST /api/v1/assignments`: Teacher-only endpoint to create a homework assignment.
- **Submissions & Feedback:**
  22. `POST /api/v1/assignments/{assignment_id}/submissions`: Student homework submission.
  23. `GET /api/v1/submissions/{submission_id}`: Views submission with strict peer isolation.
  24. `POST /api/v1/submissions/{submission_id}/feedback`: Teacher-only grading and feedback.
- **Specialized IELTS AI Tutor:**
  25. `POST /api/v1/tutor/chat`: Grounded multi-turn conversational tutoring.
  26. `POST /api/v1/tutor/evaluate-writing`: Rubric-based Writing evaluation (TR, CC, LR, GRA).
  27. `POST /api/v1/tutor/evaluate-speaking`: Rubric-based Speaking evaluation (FC, LR, GRA; Pronunciation marked `NOT_ASSESSED`).
  28. `POST /api/v1/tutor/explain-question`: Explains correct answer and analyzes distractors.
- **Recommendations & Administration:**
  29. `GET /api/v1/recommendations`: Generates personalized next steps based on band gap.
  30. `GET /api/v1/admin/usage-logs`: Admin-only endpoint returning AI token usage and latency.

---

## 4. AUTHENTICATION & RBAC FLOW

- **Mechanism:** Implemented in `services/ai_knowledge/auth_service.py` using FastAPI `HTTPBearer` security dependency (`get_current_user`).
- **Validation Precedence:**
  1. **Remote Supabase JWT Verification:** Dispatches `GET /auth/v1/user` to remote Supabase Auth using `NEXT_PUBLIC_SUPABASE_PUBLISHABLE_KEY` and the supplied Bearer token. If valid, extracts `sub` as `user_id` and metadata roles.
  2. **Test Seed Tokens:** Supports test tokens matching `token_{uid}` against `SEED_USERS` dictionary.
  3. **Development/Internal Test Headers:** Supports `X-User-Id` and `X-User-Role` for integration harness execution.
  4. **Rejection:** Raises `HTTP 401 Unauthorized` if no valid credential is provided.
- **Role Enforcement:**
  - `require_student = require_role("student")`
  - `require_teacher = require_role("teacher")`
  - `require_admin = require_role("admin")`
  - Checks if required role is present in `user.roles` or if user has administrative override (`"admin" in user.roles`). Raises `HTTP 403 Forbidden` on role mismatch.

---

## 5. DATABASE ACCESS PATTERNS & STORAGE INTEGRATION

### 5.1 Database Access Patterns
- **Remote Cloud Database:** Project `nyljdgkmmfuthfioyscx` contains 41 PostgreSQL tables deployed in Mission 4.2.1.
- **Current Backend Service Wiring:**
  - `auth_service.py`: Queries Supabase Auth via HTTP REST.
  - `learning_service.py`: Currently operates on **in-memory Python state** (`STUDENT_PROFILES`, `COURSES`, `CLASSES`, `ASSIGNMENTS`, `SUBMISSIONS`) rather than performing direct SQL queries against the 41 PostgreSQL tables.
  - *Technical Debt Identified:* Full persistence bridging between `learning_service.py` and the deployed Supabase PostgreSQL schema is pending implementation.

### 5.2 Storage Integration
- **Deployed Remote Buckets (4):** `lesson-resources` (100MB), `speaking-audio` (50MB), `student-submissions` (25MB), `user-avatars` (5MB).
- **Deployed Storage Policies (9):** All 9 policies deployed on `storage.objects`.
- **Backend Service State:** Backend endpoints currently accept storage asset URLs or text contents. Direct binary stream proxying or signed URL issuance is not yet implemented in FastAPI.

---

## 6. AI TUTOR & HYBRID RAG ARCHITECTURE

### 6.1 Vector Collections & Embedding Spaces
Inspected directly from `data/chroma`:

| Collection Name | Record Count | Embedding Provider & Model | Dimension | Distance Metric | Description |
| :--- | :---: | :--- | :---: | :---: | :--- |
| **`zimweb_ielts_knowledge_local`** | **1,061** | Local ONNX (`all-MiniLM-L6-v2`) | **384** | Cosine | 100% full corpus coverage, CPU-friendly offline retrieval. |
| **`zimweb_ielts_knowledge_v2`** | **981** | Google GenAI (`gemini-embedding-2`) | **3,072** | Cosine | Cloud embedding collection with clean metadata. |
| **`zimweb_ielts_knowledge_v1`** | **909** | Google GenAI (`gemini-embedding-001`) | **3,072** | L2 | Baseline collection preserved from Mission 1. |

> [!CAUTION]
> **Vector Space Incompatibility:** `gemini-embedding-001` and `gemini-embedding-2` are separate vector spaces despite both being 3,072 dimensions. The code enforces collection boundary isolation via `validate_embedding_compatibility()`.

### 6.2 Generation & Grounding Engine
- **Configured Model:** `gemini-3.5-flash` (Active and verified responsive via live test).
- **Grounding Mechanism:**
  - Top-k retrieved chunks are formatted into numbered evidence references `[Doc: ... Page: ...]`.
  - Generation prompt enforces: "Answer ONLY based on the provided evidence. If the evidence does not contain sufficient information, explicitly state that you cannot answer from the verified knowledge base."
  - Post-generation citation validation checks evidence overlap and flags ungrounded claims.

---

## 7. EXISTING TEST SUITE INVENTORY

A total of **59 tests** are currently collected by `pytest`:
1. `services/ai_knowledge/test_knowledge_service.py` (21 tests): PDF extraction, chunk stability, Chroma persistence, embedding registry, RRF hybrid retrieval, citation validation.
2. `tests/test_mission_5_backend_and_tutor.py` (19 tests): API health, auth boundaries, course/lesson access, submissions, peer isolation, teacher grading, tutor chat, writing/speaking evaluators.
3. `tests/test_supabase_database_schema.py` (11 tests): Schema file audit, table definitions, RLS definitions, constraints, indexes.
4. `tests/test_supabase_rbac_simulation.py` (8 tests): RBAC policy simulation tests.

---

## 8. KNOWN TECHNICAL DEBT & RISK REGISTER

1. **In-Memory Academic Catalog:** `learning_service.py` stores courses, lessons, classes, and submissions in memory. While functional for isolated testing, updates do not persist to Supabase PostgreSQL tables.
2. **Missing Real Auth Users in Cloud Database:** Supabase Auth currently has zero registered users in `auth.users` on `nyljdgkmmfuthfioyscx`. Real-JWT testing requires provisioning temporary test users.
3. **Pending 80 Writing Chunks in v2:** `zimweb_ielts_knowledge_v2` has 981 chunks vs 1,061 in `local` (80 Writing chunks from Cambridge IELTS were previously held for v2 verification).

---

## 9. CONCLUSION & TRANSITION TO PHASE B

Phase A baseline audit is **COMPLETE**. The architecture, contracts, dependencies, and test suites are mapped without modifying any source code.

Proceeding to **Phase B: Supabase Cloud Connection Verification**.
