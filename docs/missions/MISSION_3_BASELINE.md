# MISSION 3 BASELINE VERIFICATION REPORT
## BASELINE ARCHITECTURE, COMPONENT INSPECTION & PRE-IMPLEMENTATION AUDIT

**Project:** ZIM WEB  
**Workspace:** `D:\quang_nguyen_ptit\zimwweb`  
**Mission:** 3 — Gemini Integration, Hybrid RAG & IELTS Knowledge Intelligence  
**Execution:** Antigravity (VS Code)  
**Supervisor:** ChatGPT  
**Phase:** Phase 0 — Baseline Verification  
**Mode:** READ-ONLY INSPECTION & AUDIT  
**Date:** 2026-11-23  

---

# 1. EXECUTIVE BASELINE SUMMARY

Before designing and implementing the IELTS RAG Core, an exhaustive baseline inspection of all AI, knowledge, vector database, and generation components was executed.

### Core Baseline Findings:
1. **Source Documents:** Exactly 6 original IELTS textbook PDFs in `D:\quang_nguyen_ptit\zimwweb\IELTS 8.5`, totaling 1,111 physical pages and 1,061 deterministic chunks.
2. **ChromaDB Collections:**
   - `zimweb_ielts_knowledge_v1`: 909 records, 3,072-dimensional vectors embedded with `gemini-embedding-001` (preserves historical baseline with 18 corrupted speaking records).
   - `zimweb_ielts_knowledge_v2`: 981 clean records, 3,072-dimensional vectors embedded with `gemini-embedding-2` (zero corrupted records, 100% clean Speaking recovery).
3. **Pending Chunks:** Exactly 80 chunks remain un-indexed in `v2`, all belonging to `IELTS_Writing_Masterclass_8_5.pdf` (chunk indices 86–165, pages 96–177).
4. **Embedding Models & Vector Spaces:**
   - `gemini-embedding-001` (v1) and `gemini-embedding-2` (v2) share a 3,072-dimensional shape but reside in **incompatible vector spaces**.
   - Querying `v2` with `gemini-embedding-001` produces mathematically invalid distances. Explicit collection routing and registry enforcement are required.
5. **Generation Models:**
   - Active & Operational: `gemini-3.5-flash` (verified working with low latency and valid responses).
   - Deprecated: `gemini-2.5-flash` returns `404 NOT_FOUND` ("This model models/gemini-2.5-flash is no longer available to new users").
   - Overloaded: `gemini-3.8-flash` returns `503 UNAVAILABLE` ("Spikes in demand are usually temporary").
6. **API Quota Constraints:** Free-tier Gemini enforces a strict cap of 1,000 requests/day per model (`embed_content_free_tier_requests`). Once exhausted, live API query embedding fails with `429 RESOURCE_EXHAUSTED`. A local embedding fallback or quota-resilient architecture is mandatory.

---

# 2. SOURCE CODE & SERVICE INSPECTION

### Inspected Files:
- `services/ai_knowledge/app.py`: FastAPI application exposing endpoints `/knowledge/ingest`, `/knowledge/retrieve`, `/knowledge/ask`, `/knowledge/search`, and `/knowledge/tutor`.
- `services/ai_knowledge/knowledge_service.py`: Core knowledge retrieval, PDF extraction, span decoding, chunking, ChromaDB client management, and Gemini generation wrapper.
- `services/ai_knowledge/test_knowledge_service.py`: Automated test suite containing 11 unit and integration tests (10 passed, 1 skipped).
- `services/ai_knowledge/requirements.txt`: Dependencies (`chromadb`, `google-genai`, `pymupdf`, `pypdf`, `python-dotenv`, `fastapi`, `uvicorn`).
- `.env` & `.env.local`: Configuration variables for API keys, model selections, temperature, and collection names.

### Existing Architecture Flaws & Vulnerabilities Identified:
1. **Hardcoded Collection Discrepancy:**
   - `.env.local` sets `CHROMA_COLLECTION=zimweb_ielts_knowledge_v1` and `GEMINI_EMBEDDING_MODEL=gemini-embedding-001`.
   - `knowledge_service.py` defaults to `zimweb_ielts_knowledge_v1` on line 25.
   - Consequently, default queries hit the old `v1` collection containing corrupted speaking records rather than the recovered `v2` collection!
2. **Hardcoded Deprecated Fallback:**
   - `knowledge_service.py` lines 622 and 672 fall back to `"gemini-2.5-flash"`, which returns HTTP 404 from the Google GenAI API.
3. **Fragile Citation Matching:**
   - `verify_citations()` uses naive substring matching: `filename in answer and str(page) in answer`.
   - This allows false positives (mentioning a filename by coincidence) and false negatives (if the model cites "Roche 2018, p. 42" instead of the literal filename).
4. **Single-Collection Assumption:**
   - Functions like `retrieve_ielts_knowledge()` query a single collection (`DEFAULT_COLLECTION`) without verifying whether the query vector model matches the collection's indexed model.

---

# 3. DATABASE & COLLECTION STATE

| Attribute | `zimweb_ielts_knowledge_v1` | `zimweb_ielts_knowledge_v2` |
| :--- | :--- | :--- |
| **Status** | Preserved Baseline | Active Recovery Collection |
| **Record Count** | 909 | 981 |
| **Embedding Dimension** | 3,072 | 3,072 |
| **Embedding Model** | `gemini-embedding-001` | `gemini-embedding-2` |
| **Corpus Coverage** | 85.7% (909 / 1,061) | 92.5% (981 / 1,061) |
| **Unique IDs** | 909 (100%) | 981 (100%) |
| **Garbled Text Records** | 18 (Speaking unrecovered) | 0 (100% clean English) |
| **Physical File** | `data/chroma/chroma.sqlite3` | `data/chroma/chroma.sqlite3` |
| **Metadata Schema Keys** | 17 fields | 17 fields (100% population) |

### Metadata Fields Present in `v2`:
`approval_status`, `chunk_id`, `content_version`, `difficulty`, `document_id`, `embedding_model`, `file_checksum`, `filename`, `ingestion_timestamp`, `page_end`, `page_start`, `section_title`, `skill`, `skills`, `source_type`, `target_band`, `topic`.

---

# 4. PENDING WRITING CHUNKS INVENTORY

The 80 un-indexed chunks in `v2` were verified against the source text of `IELTS_Writing_Masterclass_8_5.pdf`:
- **Document Total Chunks:** 231
- **Ingested in `v2`:** 151 chunks (Chunk index 0–85 and 166–230)
- **Pending in `v2`:** 80 chunks (Chunk index 86 through 165)
- **Physical Page Range:** Pages 96 to 177

### Key Boundary Chunks:
- `chunk_fcf8173eac9bbdd660654c5f` (Index 86, Page 96) — Task 2 Essay Organization
- `chunk_1e04368df68176e6d163681c` (Index 87, Page 97) — Academic Tables Description
- `chunk_fd4837347dbdc3e832d98b53` (Index 88, Page 99) — Describing Sequences
- `chunk_e7fe2d780fbffc4144a0b64d` (Index 161, Page 173) — Formal Letters
- `chunk_5c7e1b234f28cd566aaa97fa` (Index 165, Page 177) — Application & Reference Letters

---

# 5. ENVIRONMENT & RUNTIME CONFIGURATION

| Variable | Configured Value in `.env.local` | Audit Status & Recommendation |
| :--- | :--- | :--- |
| `GEMINI_API_KEY` | `AQ.A...` (present) | Valid key authenticated with Google GenAI SDK |
| `GEMINI_EMBEDDING_MODEL` | `gemini-embedding-001` | **MISMATCH:** `v2` requires `gemini-embedding-2` |
| `GEMINI_GENERATION_MODEL`| `gemini-3.5-flash` | **VERIFIED:** Operational and responsive |
| `GEMINI_TEMPERATURE` | `0.2` | Appropriate for grounded factual generation |
| `GEMINI_MAX_OUTPUT_TOKENS`| `2048` | Standard token window |
| `CHROMA_PERSIST_DIR` | `data/chroma` | Persistent local SQLite directory |
| `CHROMA_COLLECTION` | `zimweb_ielts_knowledge_v1` | **MISMATCH:** Points to `v1` instead of `v2` |

---

# 6. ARCHITECTURAL REQUIREMENTS FOR PHASES 1–7

1. **Phase 1 (Knowledge Corpus Completion):** Attempt quota-safe ingestion of the 80 missing Writing chunks to reach 1,061/1,061 in `v2`. If quota-exhausted, implement clear BLOCKED reporting without corrupting data.
2. **Phase 2 (Embedding Architecture & Registry):**
   - Create central `EmbeddingRegistry` tracking collection name, provider, model, dimension, and metric.
   - Enforce query-collection model compatibility check before dispatching retrieval.
   - Evaluate and design a local embedding fallback architecture (e.g., `all-MiniLM-L6-v2` or `paraphrase-multilingual`) in a dedicated collection `zimweb_ielts_knowledge_local` to guarantee 100% offline query capability when Gemini API quota is depleted.
3. **Phase 3 (RAG Core Pipeline):**
   - Implement rule-based/hybrid IELTS skill detection (Listening, Reading, Writing, Speaking, Vocabulary, Grammar, General).
   - Structured context builder with source attribution, page references, and deduplication.
   - Bounded generation with citation enforcement and explicit abstention when evidence is insufficient.
4. **Phase 4 (RAG Quality Evaluation Benchmark):**
   - Construct a reproducible 40-question benchmark across 4 skills (10 per skill).
   - Include adversarial, out-of-scope, and multi-page questions to test hallucination resistance.
5. **Phase 5 (Reliability & Generation Robustness):**
   - Exponential backoff retry, timeout handling, quota exhaustion detection, and safe fallback responses.
6. **Phase 6 (Typed Service API Contract):**
   - Strongly-typed Pydantic request/response interfaces for `/ask`, `/retrieve`, `/validate_citations`.
7. **Phase 7 (Comprehensive Test Suite):**
   - Automated tests separating unit/mock tests from live API tests.

---

*Report authored during Phase 0 Baseline Verification of Mission 3. Zero implementation files were modified.*
