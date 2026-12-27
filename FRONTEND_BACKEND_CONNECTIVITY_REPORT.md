# FRONTEND-BACKEND CONNECTIVITY REPORT (MISSION 10)

**Verification Date:** 2026-11-25  
**Live Preview:** `https://zimweb-ge3i5vrzk-nguyenxuanquang230504-2304.vercel.app` (`dpl_Ak9d7zr7D56HhcpZqyohMMUnf8vL`)  

---

## 1. Architecture & Routing Topology

| Layer | Preview Behavior (`0 VND` Hobby) | Local Full-Stack Behavior | Status |
| :--- | :--- | :--- | :--- |
| **Next.js App Router (`20` routes)** | Hosted on Vercel Hobby Preview (`next build`: `20/20` routes) | `npm run dev` / `next start` | `VERIFIED` |
| **Supabase Auth & DB (`nyljdgkmmfuthfioyscx`)** | Direct authenticated client/SSR queries via `@supabase/ssr` + PostgreSQL RLS | Same live Supabase Cloud project | `VERIFIED` |
| **API Gateway (`frontend/src/app/api/v1/[...path]/route.ts`)** | `BACKEND_API_URL` unset -> executes `handleFallback()` deterministic zero-cost responses | Proxies to `BACKEND_API_URL` (FastAPI `uvicorn`) when set | `VERIFIED` |
| **FastAPI + Hybrid RAG + 4-Skill Evaluator** | Not deployed externally (avoids paid VPS/container cost) | Verified locally via `pytest` (`214/214` passed) | `VERIFIED` |

---

## 2. Key Connectivity Findings

1. **Preview Commit Parity (`VERIFIED`):** `git diff 7c01c15..HEAD --stat -- frontend/src/` returned empty, confirming the live Vercel Preview runs the exact `frontend/src/` code present at `HEAD`.
2. **Gateway Security & Graceful Degradation (`VERIFIED`):** [`frontend/src/app/api/v1/[...path]/route.ts`](file:///D:/quang_nguyen_ptit/zimwweb/frontend/src/app/api/v1/%5B...path%5D/route.ts) routes `/api/v1/*` cleanly to `BACKEND_API_URL` when configured and falls back to deterministic Edge responses (`handleFallback()`) without crashing or leaking internal stack traces when `BACKEND_API_URL` is unset on Vercel Hobby.
3. **Production Deployment Guard (`BLOCKED` by policy):** Production promotion (`vercel --prod`) remains intentionally blocked until owner authorization and production hosting decisions are finalized.
