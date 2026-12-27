# ZIM WEB — FREE-TIER QUOTA & SERVICE CLASSIFICATION MATRIX

**Project:** ZIM WEB  
**Date:** 2026-11-25  
**Principle:** No service is assumed free without empirical inspection of plan, quota, and commercial terms.

---

| Service / Component | Classification | Verified Plan / Evidence | Known Quota / Hard Limits | Commercial / Operational Notes |
| :--- | :---: | :--- | :--- | :--- |
| **Supabase Cloud (`nyljdgkmmfuthfioyscx`)** | **`FREE_WITH_QUOTA`** | `supabase_mcp:get_project` (`ACTIVE_HEALTHY`, PG `17.12`), `execute_sql`: `41 MB` DB, `6` storage objects. | 500 MB DB, 1 GB Storage, 50K MAU, pauses after 7 days inactivity on Free tier. | Zero billing enabled; `61/61` RLS enabled. |
| **Vercel (`zimweb`)** | **`FREE_WITH_QUOTA`** | `vercel teams ls`: Plan = `hobby`. Preview `dpl_Ak9d7zr7D56HhcpZqyohMMUnf8vL` (`READY`). | 100 GB bandwidth/mo, serverless execution limits. | **Non-commercial use only** on Hobby terms; local Next.js required for commercial use on 0 VND budget. |
| **Google Gemini API** | **`FREE_WITH_QUOTA`** | `free_tier_guard.py` enforces `FREE_TIER_GENERATION_MODELS` (`ALLOW_PAID_GEMINI=false`) + `12 RPM` guard. | Free-tier RPM/RPD/TPM limits; `429 RESOURCE_EXHAUSTED` triggers explicit `QUOTA_EXCEEDED` fallback. | Never enable Cloud Billing; never pass real student PII to external free APIs without policy review. |
| **ONNX `all-MiniLM-L6-v2` + ChromaDB** | **`FREE_VERIFIED`** | Local CPU inference (`384d`, `1,061` chunks) in `services/ai_knowledge/`. | Local CPU/disk only (`0 VND`). | Isolated `PersistentClient` + `ALLOWED_COLLECTIONS` allowlist. |
| **Gmail SMTP (`smtp.gmail.com`)** | **`FREE_WITH_QUOTA`** | `TSK-087` verified outbound `sign_up` dispatch + 60s resend rate limit. | ~500 emails/day standard Gmail limit. | App Password isolated in Supabase Dashboard; never logged. |
| **GitHub (`gh 2.105.0`)** | **`FREE_VERIFIED`** | `gh auth status` (`nguyenxuanquang230504-design`). | Standard GitHub Free repo/CLI limits. | `.github/agents/` templates only (no paid CI runners). |
| **OSS QA & Security CLI** | **`FREE_VERIFIED`** | `pytest`, `vitest`, `playwright`, `axe-core`, `ruff`, `uv`, `gitleaks`, `trivy`. | Local execution only (`0 VND`). | Zero paid monitoring/APM plugins installed. |
| **Live Payment Gateway (PayOS/SePay)** | **`UNKNOWN`** *(Not Provisioned)* | `.env.local` & `frontend/.env.local` contain 0 bank keys (`BLOCKED`). | N/A | Sandbox VietQR + HMAC test webhook only; real money `BLOCKED`. |
