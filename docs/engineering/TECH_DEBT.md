# TECHNICAL DEBT REGISTER — ZIM WEB

**Project:** ZIM WEB  
**Maintained by:** Lead Software Engineer  
**Last Updated:** 2026-11-22  

---

## 1. TECHNICAL DEBT MATRIX SUMMARY

| Priority | Description | Component | Target Mission | Status |
|---|---|---|---|---|
| **P0** | Standalone Git repo missing & zero commit history | Version Control | **Mission 1** | **RESOLVED (In Progress)** |
| **P0** | No functional frontend application (only mock HTML) | Web Frontend | **Mission 6** | Identified / Backlogged |
| **P0** | Supabase connection broken & migration unapplied | Database Tier | **Mission 4** | Identified / Backlogged |
| **P0** | Gemini embedding quota exhausted (`429 RESOURCE_EXHAUSTED`) | RAG Service | **Mission 3** | Identified / Backlogged |
| **P0** | `ielts speaking master plan.pdf` corrupted font extraction | Knowledge Base | **Mission 2** | Identified / Backlogged |
| **P1** | FastAPI endpoints lack authentication & rate limiting | API Security | **Mission 5** | Identified / Backlogged |
| **P1** | Deprecated model `gemini-2.5-flash` in config templates | AI Configuration | **Mission 3** | Identified / Backlogged |
| **P1** | Teacher role completely locked out by Supabase RLS | Database Security | **Mission 4** | Identified / Backlogged |
| **P1** | Missing course/class/submission domain tables in migration | Database Schema | **Mission 4** | Identified / Backlogged |
| **P1** | Raw character-based chunking without structural awareness | Knowledge Pipeline | **Mission 2** | Identified / Backlogged |
| **P2** | 5 specialized IELTS skill agents missing from backend | AI Orchestration | **Mission 5** | Identified / Backlogged |
| **P2** | Incomplete test suite (0 frontend, 0 API, 0 DB, 0 E2E) | QA Engineering | **Missions 5–7** | Identified / Backlogged |
| **P2** | Substring citation verification is brittle | RAG Grounding | **Mission 3** | Identified / Backlogged |
| **P2** | Supabase Storage buckets & policies not defined in SQL | Object Storage | **Mission 4** | Identified / Backlogged |
| **P3** | Orphaned Azure scaffolding files in `.azure/` and `.github/` | Repository Hygiene | **Mission 8** | Identified / Backlogged |
| **P3** | Missing token consumption & latency telemetry | Observability | **Mission 8** | Identified / Backlogged |

---

## 2. DETAILED REGISTER & REMEDIATION PLANS

### P0-01: Standalone Git Repository Missing & Untracked
- **Impact:** Any file loss or accidental modification is irreversible.
- **Root Cause:** Directory `zimwweb` was created as an untracked subdirectory within parent repository `D:\quang_nguyen_ptit`.
- **Remediation Plan:** Initialize dedicated Git repository, configure `.gitignore` against secrets and caches, stage clean files, and create initial baseline commit. (Executed in Mission 1).

### P0-02: Absence of Functional Web Frontend
- **Impact:** Platform cannot be operated by users. Only static HTML previews exist.
- **Root Cause:** Azure preview agent generated static mockup HTML files rather than a functional Next.js application.
- **Remediation Plan:** Scaffold Next.js 14/15 App Router with TypeScript and Tailwind CSS; implement Student, Teacher, and Admin portals connecting to Supabase and FastAPI backend (Mission 6).

### P0-03: Supabase URL Unset & Migration Unapplied
- **Impact:** Application has zero persistent storage for user profiles, courses, or learning progress.
- **Root Cause:** Environment variable `NEXT_PUBLIC_SUPABASE_URL` was never provided in `.env.local`; local Supabase CLI is not installed.
- **Remediation Plan:** Connect active Supabase project, patch schema to add missing academic tables, and apply migration (Mission 4).

### P0-04: Gemini Embedding Quota Depletion (429 RESOURCE_EXHAUSTED)
- **Impact:** Complete failure of live query retrieval (`/knowledge/retrieve`, `/knowledge/search`, `/knowledge/tutor`); 152 chunks left unindexed in ChromaDB.
- **Root Cause:** Ingestion consumed all 1,000 free-tier daily requests for `gemini-embedding-001`.
- **Remediation Plan:** Switch to a paid API key or introduce local embedding model fallback (e.g. HuggingFace / ONNX `bge-small-en-v1.5`), maintaining versioned collections (Mission 3).

### P0-05: Corrupted Speaking Knowledge Ingestion
- **Impact:** Speaking recommendations and tutor explanations retrieve unreadable glyphs (`,(/76 6SHDNLQJ`), misleading the LLM.
- **Root Cause:** `ielts speaking master plan.pdf` embedded fonts lack a ToUnicode CMap, using raw `Identity-H` glyph codes.
- **Remediation Plan:** Apply custom font translation or OCR fallback to extract clean English text; re-index the 158 speaking chunks under skill `IELTS_SPEAKING` (Mission 2).

---

*Technical debt register updated continuously. Remediation tracked at each Mission gate.*
