# ZIM WEB — MISSION 6 IMPLEMENTATION PLAN
## CLOUD BACKEND DEPLOYMENT, LIVE PORTAL INTEGRATION & THREE-ROLE OPERATIONAL VERIFICATION

**Project:** ZIM WEB  
**Mission:** MASTER ENGINEERING MISSION ZIM-6  
**Workspace:** `D:\quang_nguyen_ptit\zimwweb`  
**Target Database:** Supabase Cloud (`nyljdgkmmfuthfioyscx`, PostgreSQL 17.12 GA, Singapore)  
**Target Vercel Project:** `prj_Q0fgMRV0H2YwdN9qvIwpBJGiShk7` (`zimweb`)  
**Auditor / Engineer:** Antigravity  
**Date:** 2026-11-23  

---

## 1. BASELINE INSPECTION & CORE ISSUES RECONCILIATION

### 1.1 The Three Defect Backlog Items
1. **`ISS-006`:** Student (`/portal/student`), Teacher (`/portal/teacher`), and Admin (`/portal/admin`) portal pages render client-side React prototype state (`useState` with mock data) and are decoupled from live Supabase and FastAPI data.
2. **`ISS-007`:** `src/components/AIConsultationModal.tsx` contains a hardcoded fetch to `http://localhost:8000/api/v1/consultation/chat` and falls back silently to mock responses if the connection fails.
3. **`ISS-008`:** FastAPI backend (`services/ai_knowledge/app.py`) runs locally on developer machines and has not yet been deployed to a persistent HTTPS cloud runtime.

### 1.2 RAG Corpus Reconciliation (1,061 vs 981 vs 6,088 Chunks)
Inspection of the actual persistent directory `data/chroma/chroma.sqlite3` revealed:
- `zimweb_ielts_knowledge_local`: **1,061 chunks** (`all-MiniLM-L6-v2`, 384 dimensions, cosine). Contains 100% of the 6 IELTS masterclass textbooks.
- `zimweb_ielts_knowledge_v2`: **981 chunks** (`gemini-embedding-2`, 3072 dimensions, cosine). 80 chunks quarantined during Mission 2 recovery.
- `zimweb_ielts_knowledge_v1`: **909 chunks** (legacy baseline).
- **Origin of "6,088 chunks":** Historical documentation in `ZIM_WEB_PILOT_LAUNCH_READINESS_REPORT.md` and `PROJECT_STATE.md` recorded a theoretical page/sentence tokenization projection of 6,088 sub-passages. The actual verified vector index consists of **1,061 semantically bounded chunks** in `zimweb_ielts_knowledge_local` and **981 chunks** in `zimweb_ielts_knowledge_v2`. These must never be mixed or claimed as equivalent due to dimension incompatibility (384d vs 3072d).

---

## 2. PHASED ARCHITECTURAL IMPLEMENTATION PLAN

```mermaid
flowchart TD
    subgraph Frontend["Next.js 15+ Frontend (Vercel Preview / Local)"]
        UI["Student / Teacher / Admin Portals"]
        APIClient["Centralized API Client (src/lib/api-client.ts)"]
        SupaClient["Supabase Client (src/lib/supabase.ts)"]
    end

    subgraph BackendGateway["Backend API Gateway"]
        ProxyRoutes["Next.js Route Handlers (/api/v1/*)"]
        FastAPIService["FastAPI Backend (Cloud Container / Local Uvicorn)"]
    end

    subgraph Data["Supabase Cloud (ap-southeast-1)"]
        Auth["Supabase Auth (JWT Provider)"]
        PG["PostgreSQL 17.12 (59 Tables, 107 RLS)"]
        Storage["Storage Buckets (4 Buckets, 9 RLS)"]
    end

    subgraph AI["AI Services"]
        Gemini["Google Gemini 2.5 Flash API"]
        Chroma["ChromaDB Hybrid Knowledge (1,061 Chunks)"]
    end

    UI --> APIClient
    UI --> SupaClient
    SupaClient --> Auth
    APIClient --> ProxyRoutes
    ProxyRoutes --> FastAPIService
    ProxyRoutes -- Direct Fallback --> PG
    FastAPIService --> Auth
    FastAPIService --> PG
    FastAPIService --> Gemini
    FastAPIService --> Chroma
```

### Phase 1: Cloud FastAPI Backend Architecture & Deployment
- Provide deployment configuration for persistent cloud container platforms (Dockerfile, `docker-compose.yml`, `render.yaml`, `fly.toml`).
- Provide serverless entrypoint for Vercel Python runtime (`api/index.py` / `vercel.json`).
- Ensure health (`/api/v1/health`), readiness (`/readyz`), CORS allowlists, and structured logging.

### Phase 2: RAG Corpus Preservation & Persistence
- Preserve `data/chroma` index.
- Configure durable storage path via `CHROMA_PERSIST_DIR`.
- Enforce strict separation between 384d local ONNX and 3072d Gemini embeddings.

### Phase 3: Centralize Frontend API Client & Auth Handling
- Create `frontend/src/lib/api-client.ts` with support for `NEXT_PUBLIC_API_URL`.
- Create `frontend/src/lib/supabase.ts` for browser and server client initialization.
- Update `AIConsultationModal.tsx` to remove hardcoded localhost URL and eliminate silent mock fallback.

### Phase 4: Wire Student Portal (`/portal/student`)
- Fetch real student profile, enrolled class, roadmap, and 12-week submissions from Supabase/FastAPI.
- Add Loading, Empty, and Error states.

### Phase 5: Wire Teacher Portal (`/portal/teacher`)
- Fetch real assigned class rosters (Class A & B), submissions queue, and attendance from Supabase/FastAPI.
- Wire score overrides to `/api/v1/academic-intelligence/intervention`.

### Phase 6: Wire Admin Portal (`/portal/admin`)
- Fetch real institutional class capacity (8/8 max), enrollments, and AI scheduling proposals.
- Wire AI allocation review to `/api/v1/classes/ai-allocation/review`.

### Phase 7: End-to-End Live Verification (Journeys A–D)
- Verify real student submission, teacher review/override, student reflection, and admin capacity monitoring.

### Phase 8: Full Regression & Canonical Documentation
- Run full 137-test Python suite, Next.js build, and TypeScript checks.
- Update `PROJECT_STATE.md`, `TASK_QUEUE.md`, `WORKLOG.md`, `KNOWN_ISSUES.md`, and `DEPLOYMENT_STATUS.md`.
