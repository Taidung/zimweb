# ZIM MASTER MISSION 08 — POST-GUARD FULL REGRESSION, AI INTEGRITY & ZERO-COST PILOT HARDENING AUDIT

**Project:** ZIM WEB  
**Date:** 2026-11-25  
**Target State:** **`ZERO-COST — VERIFIED CONTROLLED PILOT, NOT PRODUCTION`**  
**Budget:** **0 VND / month** (strict free-tier & local runtime)  
**Preview URL:** [`https://zimweb-ge3i5vrzk-nguyenxuanquang230504-2304.vercel.app`](https://zimweb-ge3i5vrzk-nguyenxuanquang230504-2304.vercel.app) (`dpl_Ak9d7zr7D56HhcpZqyohMMUnf8vL`, `READY`)  
**Supabase Project:** `nyljdgkmmfuthfioyscx` (`ACTIVE_HEALTHY`, PostgreSQL `17.12.0.000` GA)

---

## 1. POST-GUARD FULL REGRESSION EVIDENCE

| Check | Command | Environment | Result | Duration / Exit Code | Status |
| :--- | :--- | :--- | :--- | :--- | :---: |
| **Full Backend Suite (Post-Guard)** | `python -m pytest tests/ -q` | Local Python 3.13.2 + Supabase Cloud | **210 passed, 0 failed, 0 skipped** | `149.28s` / Exit `0` | **`VERIFIED`** |
| **Frontend TypeScript** | `npx tsc --noEmit` | Local Node v20.20.2 | **0 errors** | Exit `0` | **`VERIFIED`** |
| **Frontend Unit Tests** | `npm test` (Vitest) | Local Node v20.20.2 | **19 passed, 0 failed, 0 skipped** | `5.42s` / Exit `0` | **`VERIFIED`** |
| **Frontend Production Build** | `npm run build` | Next.js 15.5.29 | **20 / 20 routes compiled** | `5.1s` / Exit `0` | **`VERIFIED`** |
| **Playwright E2E + axe-core** | `npx playwright test e2e/portals.spec.ts e2e/smoke.spec.ts e2e/ai-assistant-and-hero.spec.ts` | Preview `zimweb-ge3i5vrzk` | **44 passed, 16 skipped (viewport-specific), 0 failed**; **0 critical / 0 serious** `axe-core` | `20.0s` / Exit `0` | **`VERIFIED`** |
| **Secret & Container Scans** | `gitleaks git --no-banner`; `trivy config Dockerfile` | Local CLI (`8.30.1` / `0.76.2`) | **0 leaks** (13 commits, 5.25 MB); **0 misconfigurations** | Exit `0` | **`VERIFIED`** |

---

## 2. FREE-TIER GUARD DEEP AUDIT (`services/ai_knowledge/free_tier_guard.py` + `tests/test_zero_cost_guard.py`)
All 15 required scenarios are **`VERIFIED`** in `tests/test_zero_cost_guard.py`:
1. **RPM Limit (`12 RPM` default):** Verified exact enforcement (`SlidingWindowQuotaGuard`).
2. **Concurrency (`ThreadPoolExecutor`, 12 workers x 20 calls):** Thread-safe lock guarantees `<= max_rpm` acquisitions with zero race conditions.
3. **Sliding-Window Reset:** Verified reset after `window_seconds=60`.
4–7. **429 / `RESOURCE_EXHAUSTED` / Timeout / Network Error:** Explicitly mapped to `QUOTA_EXCEEDED` (for `429`/`RESOURCE_EXHAUSTED`) or `RAG_FALLBACK` (for timeout/network errors) with `used_llm=False`, `used_rag=True`, `model_used=None`.
8–9, 15. **Model Allowlist & `ALLOW_PAID_GEMINI=false`:** Any non-free-tier model (`gemini-2.5-pro`, `gemini-1.5-pro`, `gpt-4o`) is coerced to `gemini-2.5-flash`; zero silent paid fallback.
10–13. **Cache TTL (`600s`), Eviction (`>128` entries), & Zero `user_context` Leakage:** Verified LRU eviction above 128 entries, 600s TTL expiry, and strict refusal to cache or serve entries when `has_user_context=True`.
14. **RAG Fallback Honesty:** Responses explicitly prefix `[Hạn mức AI miễn phí...]` or `[Phản hồi trực tiếp từ kho học liệu chuẩn]` and report `used_llm=False`.
- **Scope Limitation (Documented):** `GEMINI_RPM_GUARD` and `PUBLIC_CONSULTATION_CACHE` are **single-process in-memory** guards (valid for single-process local FastAPI). Distributed multi-worker global rate limiting is `NOT IMPLEMENTED` (would require Redis/external coordination).

---

## 3. AI RESPONSE INTEGRITY & PROVENANCE
- `ConsultationChatResponse` now returns explicit provenance fields: `execution_mode` (`LLM_RAG`, `RAG_FALLBACK`, `QUOTA_EXCEEDED`, `POLICY_DETERMINISTIC`, `CACHE_HIT`), `used_llm`, `used_rag`, `model_used`, `cited_sources`, and `status`.
- All 4 skills (Writing, Speaking with `NOT_ASSESSED` pronunciation integrity without audio, Reading/Listening question explanation), out-of-domain abstention, prompt injection defense (`INJECTION_BLOCKED`), missing evidence abstention, and ZIM-12 Teacher-AI separation remain **`VERIFIED`**.

---

## 4. FASTAPI VS. VERCEL PREVIEW ARCHITECTURE (`PARTIALLY VERIFIED`)
- **Local FastAPI (`services/ai_knowledge/app.py`):** Executes full Python services (ONNX 384d + ChromaDB/pgvector RAG, Gemini Free Tier with `free_tier_guard.py`, `tutor_service.py`, `assessment_engine.py`, `business_operations_service.py`, `scheduling_service.py`, JWT + `user_roles` verification).
- **Vercel Preview (`frontend/src/app/api/v1/[...path]/route.ts`):** Because `BACKEND_API_URL` is intentionally unset on 0-VND Vercel Hobby Preview, `/api/v1/*` executes `handleFallback()` (Edge Gateway deterministic responses). Direct Supabase queries (`data-service.ts`) still hit live Supabase Cloud with user JWT + PostgreSQL RLS.
- **No fake `BACKEND_API_URL` created.** Unifying both requires deploying FastAPI to an approved host when budget/PO permits.

---

## 5. SUPABASE SECURITY AUDIT — READ-ONLY (`VERIFIED`, ZERO DDL EXECUTED)
Confirmed via `supabase_mcp:get_advisors` & `execute_sql`: **0 `ERROR`s**, **4 `WARN`s** (`extension_in_public` for `vector`, `anon_security_definer_function_executable`, `authenticated_security_definer_function_executable`, `auth_leaked_password_protection`). Zero migrations, revokes, or policy changes were executed; remediation & rollback plans remain documented in `ZIM_MASTER_MISSION_06_INTEGRATION_AUDIT.md` awaiting Tier 3 PO approval.

---

## 6. ZERO-COST PILOT HARDENING SUMMARY
- **Storage & DB Growth:** `41 MB` / `500 MB` DB, `6` objects / `1 GB` Storage, `61/61` RLS enabled (`VERIFIED`).
- **Privacy & Separation:** ZIM-12 Teacher-AI separation (`8/8` tests), `AuthGuard` 1-1 role isolation + `403` barrier, zero secrets in git (`gitleaks`: `0`), zero real-money transactions (`Live Bank`: `BLOCKED`).
