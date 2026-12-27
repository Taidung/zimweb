# ZIM WEB — RAG MIGRATION & ROLLBACK RUNBOOK

**Last Updated:** 2026-11-25

## 1. ORIGINAL CHROMADB LOCATION & BACKUP
- **Path:** `D:\quang_nguyen_ptit\zimwweb\data\chroma` (`zimweb_ielts_knowledge_local`: 1,061 chunks; `zimweb_ielts_knowledge_v2`: 981 chunks).
- **Pre-Migration Backup:** Copy `data/chroma` directory to `backups/chroma_<YYYYMMDD>/` before any cutover.

## 2. PGVECTOR TEST SCHEMA (`rag_eval`)
- Migration: `zim_pgvector_rag_eval_prototype` (`vector` `0.8.2` extension, `rag_eval.chunks_local_384`, `rag_eval.chunks_gemini_3072`, `rag_eval.match_local_384`).

## 3. ROLLBACK PROCEDURE
1. Keep `data/chroma` untouched during shadow/canary pgvector rollout.
2. If pgvector retrieval degrades or fails, switch backend `RAG_BACKEND=chroma` (default) and verify `/readyz` returns `rag_ready: true`.
3. Drop test schema only when explicitly approved: `DROP SCHEMA IF EXISTS rag_eval CASCADE;` (never run against active production tables).
