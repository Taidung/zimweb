# ZIM WEB — COST RISK REGISTER

**Project:** ZIM WEB  
**Date:** 2026-11-25  
**Owner:** Antigravity Autonomous Engineering Agent

---

| Risk ID | Component | Cost / Compliance Risk | Likelihood | Mitigation Implemented | Residual Status |
| :---: | :--- | :--- | :---: | :--- | :--- |
| **CR-001** | **Google Gemini API** | Accidental selection of paid/Pro model or runaway RPM loop exhausting Free Tier. | Medium | Added `services/ai_knowledge/free_tier_guard.py` (`FREE_TIER_GENERATION_MODELS` allowlist, `ALLOW_PAID_GEMINI=false`, `12 RPM` sliding-window guard, public-only TTL cache). | **MITIGATED** |
| **CR-002** | **Gemini Embeddings** | Calling remote `gemini-embedding-*` APIs per query instead of local embeddings. | Low | Default RAG collection uses local ONNX `all-MiniLM-L6-v2` (`384d`); `3,072d` Gemini embeddings remain strictly separated for pre-indexed evaluation only. | **MITIGATED** |
| **CR-003** | **Vercel Hobby Terms** | Running commercial student operations on Vercel Hobby violates non-commercial terms. | High (if commercialized) | Restrict Vercel Hobby strictly to Preview/evaluation; document local Next.js execution for 0 VND commercial alternative or PO-approved Pro upgrade. | **DOCUMENTED / GATED** |
| **CR-004** | **Supabase Free Tier Inactivity / Storage** | Free-tier DB pauses after 7 days inactivity or exceeds 500 MB / 1 GB storage. | Low (`41 MB` used) | No duplicate data writes; `PublicConsultationCache` is in-memory; storage holds only 6 objects. | **MONITORED** |
| **CR-005** | **Cross-Account Cache Leak** | Caching personalized AI responses could leak learner context between users. | Medium | `PublicConsultationCache` strictly refuses caching whenever `has_user_context=True`. | **MITIGATED** |
| **CR-006** | **Cloud Backend Hosting** | Deploying FastAPI to paid VPS/cloud or insecure public tunnels. | Medium | FastAPI runs locally for `0 VND` during dev/eval; `Dockerfile` / `render.yaml` / `fly.toml` kept as templates without provisioning paid resources. | **GATED ON PO** |
