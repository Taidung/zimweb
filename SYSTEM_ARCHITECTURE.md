# ZIM WEB — SYSTEM ARCHITECTURE SPECIFICATION

**Project:** ZIM WEB  
**Target Environment:** Cloud Hybrid (FastAPI Host + Supabase Cloud + Google Gemini + Local ChromaDB)  
**Date:** 2026-11-23  
**Status:** CANONICAL ARCHITECTURAL REFERENCE  

---

## 1. COMPONENT TOPOLOGY

```
+-----------------------------------------------------------------------------------+
|                                 CLIENT LAYER                                      |
|                Next.js 15+ Web Application (React, Tailwind, TypeScript)          |
|      Student Learning Portal  |  Teacher Dashboard  |  Admin Management Console   |
+------------------------------------------+----------------------------------------+
                                           | HTTPS / REST + Bearer JWT
                                           v
+-----------------------------------------------------------------------------------+
|                              BACKEND SERVICE LAYER                                |
|                        FastAPI Python 3.13 (Uvicorn ASGI)                         |
|                                                                                   |
|  +-------------------+  +--------------------+  +------------------------------+  |
|  |   auth_service    |  |  learning_service  |  |        tutor_service         |  |
|  |  JWT Verification |  |  Courses, Lessons, |  |  Multi-turn Chat, Writing &  |  |
|  |  RBAC Enforcement |  |  Class Cohorts,    |  |  Speaking Rubric Evaluators, |  |
|  |  Session Context  |  |  Submissions       |  |  Question Explainer          |  |
|  +---------+---------+  +---------+----------+  +--------------+---------------+  |
|            |                      |                            |                  |
|            |                      |                            | Grounded Context |
|  +---------+----------------------+----------------------------+---------------+  |
|  |                           assessment_engine                                 |  |
|  |  Blueprint Manager • Content Group Preserver • Option Scrambler & Mapper    |  |
|  |  Zero-Knowledge Sanitizer • Exposure Tracker • IELTS 0.5 Rounding Engine    |  |
|  +--------------------------------+--------------------------------------------+  |
|                                   |                                               |
|                                   v                                               |
|                    +------------------------------+                               |
|                    |      knowledge_service       |                               |
|                    |  Hybrid RAG Retrieval Engine |                               |
|                    |  Citation Verification       |                               |
|                    |  Abstention Guardrails       |                               |
|                    +--------------+---------------+                               |
+-----------------------------------|-----------------------------------------------+
                                    |
+------------------------+ +--------+---------------+ +-----------------------------+
|     Supabase Auth      | |     Supabase Cloud     | |       ChromaDB Engine       |
|    JWT Verification    | |    Database Storage    | |                             |
|  GET /auth/v1/user     | |  46 Relational Tables  | |  • zimweb_ielts_local       |
|  Role Claim Decoding   | |  100% RLS Enforced     | |    (ONNX 384d, 1061 chunks) |
+------------------------+ |  4 Storage Buckets     | |  • zimweb_ielts_v2          |
                           |  PostgREST API Gateway | |    (Gemini 3072d, 981 chunks|
                           +------------------------+ +-----------------------------+
                                                                 |
                                                                 | External Prompt
                                                                 v
                                                      +---------------------+
                                                      |  Google Gemini API  |
                                                      |  gemini-3.5-flash   |
                                                      |  Generation Model   |
                                                      +---------------------+
```

---

## 2. DATA FLOW ARCHITECTURES

### 2.1 Authentication & RBAC Verification Flow
```mermaid
sequenceDiagram
    autonumber
    actor Client as Web Browser / Client
    participant API as FastAPI Backend
    participant Auth as Supabase Auth Service
    participant DB as PostgreSQL Database

    Client->>API: HTTP Request with Bearer JWT
    API->>API: Extract Authorization header
    alt Bearer Token Present
        API->>Auth: GET /auth/v1/user (Validate JWT)
        Auth-->>API: 200 OK (User ID, Email, Metadata)
        API->>DB: Query user_roles (WHERE user_id = auth.uid())
        DB-->>API: Active Roles (['student'], ['teacher'], or ['admin'])
        API->>API: Construct authenticated UserProfile
    else No Token or Invalid
        API-->>Client: 401 Unauthorized
    end
    API->>API: Execute require_role() check
    alt Role Authorized
        API->>DB: Execute authorized data query
        DB-->>API: Result data
        API-->>Client: 200 OK (Response Payload)
    else Role Unauthorized
        API-->>Client: 403 Forbidden
    end
```

### 2.2 Hybrid RAG Grounded Retrieval & Generation Flow
```mermaid
sequenceDiagram
    autonumber
    actor User as Student / Teacher
    participant Tutor as tutor_service
    participant RAG as knowledge_service
    participant LocalV as ChromaDB (Local ONNX)
    participant CloudV as ChromaDB (Gemini v2)
    participant LLM as Google Gemini 3.5 Flash

    User->>Tutor: POST /api/v1/tutor/chat (Question)
    Tutor->>RAG: retrieve_ielts_knowledge(query, skill)
    RAG->>RAG: detect_ielts_skill(query)
    par Parallel Search
        RAG->>LocalV: Query 384d Dense Vector (Top-k)
        LocalV-->>RAG: Local Candidates
    and Cloud / Fallback
        RAG->>CloudV: Query 3072d Dense Vector (Top-k)
        CloudV-->>RAG: Cloud Candidates
    end
    RAG->>RAG: Reciprocal Rank Fusion (RRF) & BM25 Keyword Filter
    RAG-->>Tutor: Top Re-ranked Chunks with Citations
    alt Chunks Contain Sufficient Grounding Evidence
        Tutor->>LLM: generate_content(Grounded Prompt + Evidence Chunks)
        LLM-->>Tutor: Raw Generated Answer with Citations
        Tutor->>RAG: validate_citations(answer, retrieved_chunks)
        alt Citations Grounded in Evidence
            Tutor-->>User: 200 OK (Verified Grounded Response)
        else Hallucinated Citations Detected
            Tutor-->>User: 200 OK (Sanitized Grounded Response with Warning)
        end
    else Zero or Low-Confidence Evidence
        Tutor-->>User: 200 OK (Honest Abstention: Insufficient Knowledge)
    end
```

---

## 3. COMPONENT SPECIFICATIONS

### 3.1 Backend Application (`services/ai_knowledge/`)
- **Runtime:** Python 3.13.2 ASGI application.
- **Framework:** FastAPI 0.115.12 with Uvicorn 0.52.2 server.
- **Data Validation:** Pydantic 2.13.4 (`models.py`) enforcing schema contracts, boundary checks, and field validation.
- **State Management:** Layered separation between authentication (`auth_service.py`), domain business logic (`learning_service.py`), AI orchestration (`tutor_service.py`), and RAG knowledge retrieval (`knowledge_service.py`).

### 3.2 Relational Database Layer (`supabase/`)
- **Engine:** PostgreSQL 17.12 GA hosted on Supabase Cloud (`ap-southeast-1`).
- **Isolation:** Row Level Security (RLS) enabled on **100% of public tables (41/41)** and **storage objects (2/2)**.
- **Security Functions:** 9 `SECURITY DEFINER` functions with fixed `search_path = public` to prevent schema hijack attacks.
- **Role Guard:** `protect_privileged_role_assignment` trigger prevents unprivileged users from assigning `teacher` or `admin` roles to themselves.

### 3.3 Storage Layer (`storage/`)
- 4 Isolated Buckets:
  - `student-submissions`: Private; max 25MB; PDF, DOCX, DOC, TXT.
  - `speaking-audio`: Private; max 50MB; WEBM, MP4, MP3, WAV, OGG, M4A.
  - `lesson-resources`: Private; max 100MB; PDF, MP3, MP4, WAV, PPTX, PNG, JPEG.
  - `user-avatars`: Public; max 5MB; JPEG, PNG, WEBP.
- 9 Security Policies enforcing student subfolder path isolation (`/<assignment_id>/<student_id>/...` and `/<student_id>/...`).

### 3.4 Vector & Embedding Subsystem (`data/chroma`)
- **ChromaDB:** Persistent client storing vector collections.
- **Offline Fallback Collection (`zimweb_ielts_knowledge_local`):** 1,061 chunks, 384 dimensions (`all-MiniLM-L6-v2`), cosine similarity. 100% corpus coverage.
- **Cloud Embedding Collection (`zimweb_ielts_knowledge_v2`):** 981 chunks, 3,072 dimensions (`gemini-embedding-2`), cosine similarity.
- **Strict Isolation:** Compatibility validator strictly prevents cross-collection vector queries across incompatible spaces.

---

## 4. ARCHITECTURAL DECISIONS & STANDARDS

- **Stateless Backend Design:** FastAPI instances maintain no session state in memory; all persistent state resides in PostgreSQL, ChromaDB, or client JWTs.
- **Defense-in-Depth:**
  1. API Gateway / Route layer: FastAPI `HTTPBearer` token validation.
  2. Service layer: Role requirement dependencies (`require_student`, `require_teacher`, `require_admin`).
  3. Database layer: PostgreSQL RLS policies evaluate `auth.uid()` independently.
- **No Service-Role Key on Client:** The `SUPABASE_SERVICE_ROLE_KEY` is strictly reserved for administrative backend automation; it is never provided to client web code.
