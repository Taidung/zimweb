# ZIM WEB — RAG VECTOR STORAGE ARCHITECTURE

**Last Updated:** 2026-11-25

## 1. DUAL EMBEDDING SPACE INVARIANT
- **Local ONNX Space (`384` dims):** `all-MiniLM-L6-v2` (`zimweb_ielts_knowledge_local` / `rag_eval.chunks_local_384` `vector(384)`).
- **Gemini Cloud Space (`3072` dims):** `gemini-embedding-2` (`zimweb_ielts_knowledge_v2` / `rag_eval.chunks_gemini_3072` `halfvec(3072)`).
- **Strict Rule:** Vectors from incompatible spaces MUST NEVER be stored in the same table/collection or compared.

## 2. PROVENANCE & SECURITY CONTROLS
- Every chunk preserves `chunk_id`, `document_id`, `source_file`, `page_number`, `skill_tag`, `embedding_model`, and `ingestion_version`.
- `knowledge_service.py` enforces `ALLOWED_COLLECTIONS` allowlist, local `PersistentClient` only, and `top_k` bounds (`1..20`).
