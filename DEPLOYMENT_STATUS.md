# ZIM WEB — PRODUCTION & PREVIEW DEPLOYMENT STATUS REPORT

**Project:** ZIM WEB  
**Deployment Strategy:** Continuous Integration + Vercel Preview Deployment  
**Supabase Cloud Project:** `nyljdgkmmfuthfioyscx` (PostgreSQL 17.12 GA, Singapore `ap-southeast-1`)  
**Vercel Project:** `prj_Q0fgMRV0H2YwdN9qvIwpBJGiShk7` (`zimweb`, Team `team_qytRAvDMo63GECvA48HCdf86`)  
**Live Preview URL:** [https://zimweb-b5rsvqkcv-nguyenxuanquang230504-2304.vercel.app](https://zimweb-b5rsvqkcv-nguyenxuanquang230504-2304.vercel.app)  
**Date:** 2026-11-23  
**Audit Baseline:** Master Engineering Mission ZIM-3R-12W.1  
**Master Audit Reference:** [`PREVIEW_E2E_VERIFICATION_REPORT.md`](file:///D:/quang_nguyen_ptit/zimwweb/PREVIEW_E2E_VERIFICATION_REPORT.md)  

---

## 1. COMPONENT DEPLOYMENT TOPOLOGY

```
+---------------------------------------------------------------------------------------------------+
|                                     DEPLOYED ARCHITECTURE                                         |
|                                                                                                   |
|   +---------------------------------------+       +-------------------------------------------+   |
|   |         Next.js 15+ Frontend          |       |            FastAPI Backend Core           |   |
|   |          (Vercel Preview)             | ----> |         (Local Workstation / Cloud API)   |   |
|   |                                       |       |                                           |   |
|   | - Responsive Landing Page             |       | - 69 Registered REST Endpoints            |   |
|   | - Student Learning Portal (7 tabs)    |       | - Class Scheduling & AI Allocation Engine |   |
|   | - Teacher Grading Center (3 tabs)     |       | - Hybrid Platform & Entitlement Engine    |   |
|   | - Admin Operations Center (6 tabs)    |       | - Assessment Engine & Option Scrambler    |   |
|   +---------------------------------------+       +-------------------------------------------+   |
|                       |                                                 |                         |
|                       v                                                 v                         |
|   +-------------------------------------------------------------------------------------------+   |
|   |                    Supabase Cloud Infrastructure (nyljdgkmmfuthfioyscx)                   |   |
|   |                                                                                           |   |
|   |  - PostgreSQL 17.12 GA (59 Public Tables, 100% RLS Enabled, 107 Policies, 21 Indexes)     |   |
|   |  - Supabase Auth (16 Seeded Pilot Students + 2 Seeded Teachers with JWTs)                 |   |
|   |  - Supabase Storage (4 Buckets, 9 Policies in storage.objects, Immutable Submissions)     |   |
|   +-------------------------------------------------------------------------------------------+   |
+---------------------------------------------------------------------------------------------------+
```

---

## 2. DEPLOYMENT STATUS AUDIT

| Subsystem | Deployed Target | Environment / Version | Operational Status | Evidence / Verification |
| :--- | :--- | :--- | :---: | :--- |
| **Frontend Web App** | Vercel Edge Network | Next.js 15.5.29, React 19, Tailwind CSS | **`VERIFIED / LIVE`** | Live preview URL responds HTTP 200 on `/`, `/portal/student`, `/portal/teacher`, `/portal/admin`. Clean local static build in 3.0s. |
| **Database Engine** | Supabase Cloud | PostgreSQL 17.12 GA, Singapore | **`VERIFIED / LIVE`** | 59 public tables, 59/59 RLS enabled (100%), 107 policies, 21 indexes. Deployed migrations: `202611220001` through `202611230006`. Longitudinal 12-week dataset intact. |
| **Storage Buckets** | Supabase Storage | 4 Storage Buckets | **`VERIFIED / LIVE`** | `course-assets`, `speaking-audio`, `student-submissions`, `public-avatars`. 9 active storage RLS policies in `storage.objects`. |
| **Backend REST API** | FastAPI Containerized | Python 3.12 / 3.13.2 | **`VERIFIED / READY`** | Authoritative production Dockerfile, docker-compose.yml, render.yaml, fly.toml, and `/healthz`/`/readyz` probes. 141/141 automated regression tests passing. |
| **Frontend Data Wiring**| Live Data Service | Next.js API Gateway & Supabase SDK | **`VERIFIED / LIVE`** | Student, Teacher, and Admin portals wired to live Supabase Cloud catalogs and FastAPI backend via `lib/data-service.ts` and Next.js Route Handler `/api/v1/[...path]`. 16-student pilot cohort switcher, live evaluations, and score overrides verified. |
| **Knowledge Engine** | ChromaDB Dual-Store | 384d Local ONNX & 3072d Gemini v2 | **`VERIFIED / READY`** | 1,061 physical text chunks in local store (100% complete) + 981 chunks in v2. Validated with 6/6 RAG verification tests and zero hallucinations. |
| **AI Models Provider**| Google Gemini | `gemini-2.5-flash` / `text-embedding-004` | **`VERIFIED / READY`** | Verified generation and embedding pipeline with rate limiter, fallback telemetry logging, and adversarial refusal defenses. |

---

## 3. RESOLUTION OF PREVIOUS GAPS (MISSION 6 COMPLETION)

1. **Frontend Mock Decoupling (ISS-006): RESOLVED**
   - Replaced static client-side React mock state across all three portals with live data querying from Supabase Cloud (`profiles`, `classes`, `submissions`, `assessment_results`, `student_mistakes`, `attendance_records`) and FastAPI backend.
2. **Localhost API Endpoint (ISS-007): RESOLVED**
   - Centralized endpoint resolution in `lib/config.ts` using `NEXT_PUBLIC_API_URL` and relative `/api/v1/*` proxying through Next.js Route Handler `app/api/v1/[...path]/route.ts`. Completely eliminated silent mock fallback.
3. **Backend Cloud Serverless & Container Deployment (ISS-008): RESOLVED**
   - Produced multi-stage production container setup (`Dockerfile`), `docker-compose.yml`, `render.yaml`, and `fly.toml` with persistent Chroma volume mounting and health checks.
4. **End-to-End Operational Verification: VERIFIED**
   - Executed full 4-journey verification test suite (`tests/test_mission_6_e2e_live_verification.py` - 4/4 passing) validating Student, Teacher, Admin, and Security RBAC boundaries. Clean Next.js production build (`npm run build`). Full project regression: 141/141 passed.
