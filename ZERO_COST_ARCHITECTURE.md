# ZIM WEB — ZERO-COST ARCHITECTURE SPECIFICATION

**Project:** ZIM WEB  
**Date:** 2026-11-25  
**Target State:** **`ZERO-COST ARCHITECTURE — VERIFIED DEVELOPMENT & CONTROLLED PILOT`**  
**Total Verified Monthly Service Cost:** **0 VND / month** (strictly within free-tier/local limits; no paid subscriptions, no billing enabled)

---

## 1. ARCHITECTURAL COMPARISON: CURRENT VS. ZERO-COST OPTIMIZED

| Layer | Current / Observed Runtime | Zero-Cost Target & Enforcement |
| :--- | :--- | :--- |
| **Frontend Hosting** | Next.js 15+ deployed on **Vercel Hobby** (`nguyenxuanquang230504-2304`, Preview `dpl_Ak9d7zr7D56HhcpZqyohMMUnf8vL`). | Keep **Vercel Hobby** strictly for non-commercial Preview/evaluation; for commercial usage without upgrading, run Next.js locally (`npm run build && npm run start`). |
| **Backend API** | FastAPI (`services/ai_knowledge/app.py`, `/api/v1/*`) runs locally; Vercel Preview uses Next.js Edge fallback (`route.ts`) because `BACKEND_API_URL` is unset. | Run FastAPI locally (`uvicorn`) at **0 VND** during development/evaluation. Keep `Dockerfile`, `render.yaml`, `fly.toml` as reusable templates; do **not** use Render Free for production or unauthenticated public tunnels. |
| **Database & Storage** | **Supabase Free** (`nyljdgkmmfuthfioyscx`, PostgreSQL `17.12.0.000` GA): `41 MB` DB size, `61/61` RLS tables, `6` storage objects. | Keep single Supabase Free project; reuse singleton pgvector client pooling (`get_pgvector_supabase_client()`); no new project creation or destructive migrations. |
| **Vector RAG & Embeddings** | Local ONNX `all-MiniLM-L6-v2` (384d, `1,061` chunks) in ChromaDB + `rag_eval.chunks_local_384` (pgvector); Gemini `3,072d` (`981` chunks) kept strictly separate. | Default to **100% local ONNX 384d** (`0 VND`, zero external embedding API cost); never mix 384d and 3,072d embedding spaces. |
| **LLM Generation** | Google Gemini API Free Tier (`gemini-2.5-flash` / `gemini-3.5-flash`). | Enforced via `free_tier_guard.py`: free-tier-only model allowlist (`ALLOW_PAID_GEMINI=false`), `12 RPM` sliding-window quota guard, public-only TTL cache (`user_context=None` only), and explicit `QUOTA_EXCEEDED` / `RAG_FALLBACK` status on `429` or exhaustion. |
| **Email (Auth SMTP)** | Custom **Gmail SMTP** (`smtp.gmail.com`) configured in Supabase Auth (`TSK-087`). | Retain free Gmail SMTP within Google App Password limits; zero paid transactional email providers. |
| **Security & QA Toolchain** | `git`, `gh`, `vercel`, `supabase`, `uv`, `ruff`, `pytest`, `vitest`, `playwright`, `axe-core`, `gitleaks`, `trivy`. | 100% free local/OSS CLI + `supabase_mcp`; zero paid SaaS monitoring. |
