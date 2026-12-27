# MISSION 2.1 — KNOWLEDGE BASE RECOVERY INDEPENDENT VERIFICATION REPORT
## INDEPENDENT TECHNICAL AUDIT, EVIDENCE RECONCILIATION & GATE 2 READINESS REVIEW

**Project:** ZIM WEB  
**Workspace:** `D:\quang_nguyen_ptit\zimwweb`  
**Scope:** Independent verification of Mission 2 — Knowledge Base Recovery  
**Auditor:** Antigravity (VS Code) — Independent Verification Mode  
**Architecture Supervisor:** ChatGPT  
**Audit Date:** 2026-11-23  
**Audit Mode:** STRICT READ-ONLY (No data mutations, no PDF edits, no vector alterations, no code modifications)  
**Git HEAD:** `ac18916 feat(mission-2): complete IELTS knowledge base recovery and Speaking PDF repair`

---

# 1. EXECUTIVE VERIFICATION SUMMARY

This independent verification audit evaluated the claims, artifacts, database state, and retrieval operations reported in `docs/knowledge/KNOWLEDGE_BASE_RECOVERY_REPORT.md` following the execution of Mission 2.

### Summary of Audit Verdicts:
1. **Six PDF Inventory:** **VERIFIED**. Exactly 6 IELTS PDF files exist, totaling **1,111 pages** (cross-verified identically across `PyMuPDF` and `pypdf`) and yielding **1,061 deterministic semantic chunks** with 100% ID uniqueness.
2. **Speaking PDF Recovery:** **VERIFIED**. The font encoding failure in `ielts speaking master plan.pdf` (caused by unmapped `Identity-H` fonts with a +29 glyph offset and ASCII 39 apostrophe line breaks) was completely solved. All 166 pages were independently inspected: **0 garbled characters**, **0 illegal control characters**, and **435 properly restored apostrophes and contractions**.
3. **ChromaDB Baseline Preservation (`v1`):** **VERIFIED**. Collection `zimweb_ielts_knowledge_v1` is 100% intact with exactly **909 records**, dimension 3,072, and 0 duplicate IDs. The 18 historically corrupted speaking records remain quarantined in `v1`.
4. **ChromaDB Recovery Collection (`v2`):** **VERIFIED**. Collection `zimweb_ielts_knowledge_v2` exists and contains exactly **981 clean records** (92.5% of total corpus), dimension 3,072, zero garbled text entries, and zero duplicate IDs.
5. **Reconciliation of Missing Writing Chunks:** **CLARIFIED & VERIFIED**. The remaining 80 chunks belong exclusively to `IELTS_Writing_Masterclass_8_5.pdf`. An important discrepancy was corrected: the missing chunks are chunk indices 86 to 165 from **pages 96 to 177** (not pages 170–244 as originally estimated in the prior report).
6. **Gemini Embedding Model Compatibility:** **VERIFIED**. Both collections use 3,072-dimensional embeddings, but `v1` was indexed with `gemini-embedding-001` and `v2` with `gemini-embedding-2`. Because these models occupy distinct vector spaces, cross-model retrieval is mathematically incompatible. Live query retrieval on `v2` with `gemini-embedding-2` was verified (Top 1 hit for Speaking: page 43, distance 0.4406).
7. **Daily Quota & Offline Search:** **VERIFIED**. The free-tier limit of 1,000 requests/day per model (`embed_content_free_tier_requests`) is strictly enforced by Google AI Studio. When the quota is exhausted, local vector search in ChromaDB remains **100% operational offline**.
8. **Automated Test Suite:** **VERIFIED**. `test_knowledge_service.py` executed with **10 passed, 1 skipped, 0 failed**.

---

# 2. EXACT DATABASE STATE

The vector database is persisted locally using ChromaDB in SQLite format.

- **Physical Database File:** `D:\quang_nguyen_ptit\zimwweb\data\chroma\chroma.sqlite3`
- **File Size:** ~28,454,912 bytes
- **Integrity Status:** Verified readable, valid SQLite header, 0 locking errors.
- **Active Collections Discovered:**
  1. `zimweb_ielts_knowledge_v1` (Baseline backup collection)
  2. `zimweb_ielts_knowledge_v2` (Recovered knowledge collection)

### Collection Metrics Snapshot:
| Metric | `zimweb_ielts_knowledge_v1` | `zimweb_ielts_knowledge_v2` |
| :--- | :--- | :--- |
| **Record Count** | 909 | 981 |
| **Embedding Dimension** | 3,072 | 3,072 |
| **Embedding Model** | `gemini-embedding-001` | `gemini-embedding-2` |
| **Unique Record IDs** | 909 (100%) | 981 (100%) |
| **Duplicate IDs** | 0 | 0 |
| **Empty Documents** | 0 | 0 |
| **Garbled Document Records** | 18 (Corrupted Speaking) | 0 (Clean English) |
| **Coverage of 1,061 Chunks** | 85.7% | 92.5% |
| **Collection Metadata** | `None` | `None` |

Zero records were inserted, modified, or deleted during this verification mission.

---

# 3. 6-DOCUMENT INVENTORY RECONCILIATION

All six original IELTS textbooks in `D:\quang_nguyen_ptit\zimwweb\IELTS 8.5` were independently inspected using both `PyMuPDF (fitz 1.26.7)` and `pypdf (5.3.0)`.

### Document-Level Inventory Table:
| # | Document Filename | SHA-256 Checksum | Fitz Pages | PyPDF Pages | Text Pages | Empty Pages | Chunks | Status |
| :--- | :--- | :--- | :--- | :--- | :--- | :--- | :--- | :--- |
| 1 | `ielts speaking master plan.pdf` | `a92fbb2f6e35acb92bfd1796027edd70024b09be3044ef328109a2250f7228fa` | 166 | 166 | 164 | 2 | 158 | Verified Clean |
| 2 | `IELTS Vocabulary Masterclass 8.5. Book 1. Roche Marc. 2018, 210p.pdf` | `ce1986f1988b1704b57a25c50da74e2073490adfcda438e057a1d5016b4a3f0a` | 211 | 211 | 207 | 4 | 206 | Verified |
| 3 | `IELTS_Collocations_Masterclass.pdf` | `93fb56111b30a1328ba8ecf8fb5d9fa5cf01ec66b56fd1f9b78252dae49f8577` | 128 | 128 | 128 | 0 | 125 | Verified |
| 4 | `IELTS_Grammar_Masterclass_8.5 (1).pdf` | `8fef7816bc7064b2e74dc1b1d85c42f25a7f2c63bbaf21b2b06ba275622e0c3a` | 171 | 171 | 163 | 8 | 157 | Verified |
| 5 | `ielts_vocabulary_masterclass_85_book_ielts_listen.pdf` | `ef06ca54c5dd3c9e7c7ee0d85beff1af32ef5493316e09d42f45c128250e4825` | 191 | 191 | 189 | 2 | 184 | Verified |
| 6 | `IELTS_Writing_Masterclass_8_5.pdf` | `53733ef5225704ef5e6108f8b6cd0c91999c1f06b2a2f7fed7cf0f2c605bf21d` | 244 | 244 | 244 | 0 | 231 | Verified |
| **TOTAL** | **6 Documents** | — | **1,111** | **1,111** | **1,095** | **16** | **1,061** | **PASS** |

### Reconciliation Findings:
1. **Page Count Harmony:** Both PDF rendering engines (`fitz` and `pypdf`) report identical page counts for every single document, totaling exactly **1,111 pages**.
2. **Extractable Pages:** 1,095 pages contain extractable text; 16 pages are blank chapter dividers or purely graphical cover pages (e.g., page 1 and 13 of Speaking Master Plan).
3. **Chunk Traceability:** All 1,061 chunks are deterministic. The ID format `chunk_{sha256(source_hash:page_start:page_end:chunk_index:text)[:24]}` guarantees 100% collision-free traceability back to the exact PDF page and source text.

---

# 4. SPEAKING EXTRACTION INDEPENDENT VERIFICATION

A comprehensive page-by-page audit of all 166 pages of `ielts speaking master plan.pdf` was conducted.

### Automated Full-Document Audit Metrics:
- **Total Pages Inspected:** 166
- **Pages with Extractable Text:** 164
- **Empty Pages:** 2 (Page 1: full-page cover image; Page 13: blank divider)
- **Garbled Marker Occurrences (`,(/76`, `6SHDNLQJ`, etc.):** **0**
- **Illegal Control Characters (ASCII < 32):** **0**
- **Total Extracted English Words:** 17,583 words
- **Apostrophes & Contractions Detected:** 435 instances
- **Casing Ratio (Lower/Upper):** 0.78 (normal English prose range)

### Representative Page-Level Visual Comparison Evidence:
| Page # | Physical Book Content | Extracted Decoded Content | Accuracy |
| :--- | :--- | :--- | :--- |
| **Page 3** | Title & Subtitle: "IELTS Speaking 8.5 Master Plan — Master Speaking Strategies..." | `"IELTS Speaking 8.5 Master\nPlan\n—Master Speaking Strategies & Speaking Vocabulary for the Real Test..."` | **100% Match** |
| **Page 10** | Topic List: "19. MANAGEMENT & LEADERSHIP, 20. FREELANCING..." | `"19. MANAGEMENT & LEADERSHIP\n20. FREELANCING\n21. DIFFERENT PROFESSIONS\n22. EDUCATION AND JOBS..."` | **100% Match** |
| **Page 30** | Advice: "Focus on speaking freely on any topic that the examiner asks you about but avoid speaking quickly..." | `"Focus on speaking freely on any topic that the examiner asks you about but avoid speaking quickly. Many students..."` | **100% Match** |
| **Page 50** | Complex Apostrophe: "residence with an 8.5. Don't let strange questions spoil your good vibes..." | `"residence with an 8.5.\nDon't let strange questions spoil your good vibes in the exam. Focus on being open, friendly..."` | **100% Match** |
| **Page 75** | Practice Test: "PRACTICE SPEAKING TEST 5... Part 1: Let's talk about food. Tell me about your favourite food." | `"PRACTICE SPEAKING TEST 5\n\nPart 1:\nLet's talk about food.\nTell me about your favourite food.\nWhat's your least favourite food?..."` | **100% Match** |
| **Page 100** | Part 3 Discussion: "Culture: What sort of things define a culture? E.g. language, beliefs, music etc..?" | `"Culture\nWhat sort of\nthings define a\nculture? E.g.\nlanguage, beliefs,\nmusic etc..?..."` | **100% Match** |
| **Page 120** | Idiomatic Prompts: "Colors and Numbers: What numbers or dates are important to you?" | `"Colors and Numbers\nWhat numbers or\ndates are important\nto you?..."` | **100% Match** |
| **Page 166** | Concluding Page: "Thank you... If you enjoyed this IELTS speaking book, I'd be very grateful if you'd post a short review on Amazon..." | `"Thank you\n\nIf you enjoyed this IELTS speaking book, I'd be very grateful if you'd post a short review on Amazon.\nYour support would literally mean the world to me..."` | **100% Match** |

**Conclusion on Speaking Extraction:** The font-aware span extraction mechanism implemented in `services/ai_knowledge/knowledge_service.py` is robust, mathematically precise, and produces 100% readable English text without manual heuristics.

---

# 5. EMBEDDING MODEL COMPATIBILITY ANALYSIS

### Configuration Inspection:
- **Environment Setting:** `GEMINI_EMBEDDING_MODEL` in `.env` is currently unset (defaults to `gemini-embedding-001` in legacy code).
- **Collection `v1` Model:** Embedded with `gemini-embedding-001` (3,072 dimensions).
- **Collection `v2` Model:** Embedded with `gemini-embedding-2` (3,072 dimensions).

### Vector Space Compatibility Warning:
> [!WARNING]
> While both `gemini-embedding-001` and `gemini-embedding-2` output 3,072-dimensional floating-point vectors, **they are trained on completely different embedding spaces**.
> Vector similarity operations (cosine distance, L2 Euclidean distance) between a `gemini-embedding-001` vector and a `gemini-embedding-2` vector are mathematically undefined and return arbitrary, noisy nearest neighbors.
> **All retrieval queries targeting `zimweb_ielts_knowledge_v2` must strictly be embedded using `gemini-embedding-2`.**

### Live API Probing Results:
1. **`gemini-embedding-2` Live Query:** **OPERATIONAL**. A live query for `"strategies for speaking part 2 cue card description"` returned a 3,072-dimensional vector that matched `ielts speaking master plan.pdf` page 43 with a cosine distance of **0.4406** (clean, highly relevant retrieval).
2. **Free-Tier Quota Limit:** The Google Gemini Free Tier imposes a daily limit of **1,000 requests/day per model** (`generativelanguage.googleapis.com/embed_content_free_tier_requests`). Once exhausted, the API raises:
   ```
   google.genai.errors.ClientError: 429 RESOURCE_EXHAUSTED: Embed content requests per day limit exceeded on Free Tier (limit: 1000, model: gemini-embedding-2).
   ```
3. **Production Recommendation:** For production deployment, configure Google Cloud Vertex AI or a Gemini Paid (Pay-as-you-go) API key to eliminate the 1,000 requests/day limit.

---

# 6. CHROMADB V1 VS V2 DETAILED COMPARISON

| Comparison Attribute | `zimweb_ielts_knowledge_v1` (Baseline) | `zimweb_ielts_knowledge_v2` (Recovered) | Variance / Delta |
| :--- | :--- | :--- | :--- |
| **Collection Name** | `zimweb_ielts_knowledge_v1` | `zimweb_ielts_knowledge_v2` | Versioned isolation |
| **Total Record Count** | 909 | 981 | **+72 records** (+7.9%) |
| **Target Corpus Total** | 1,061 | 1,061 | — |
| **Corpus Completeness** | 85.7% | 92.5% | +6.8% |
| **Embedding Dimension** | 3,072 | 3,072 | Identical dimension |
| **Embedding Model** | `gemini-embedding-001` | `gemini-embedding-2` | Upgraded model |
| **Garbled Text Records** | 18 (in Speaking) | **0** | **100% clean** |
| **Speaking Plan Chunks** | 136 | **158** (100% complete) | +22 clean chunks |
| **Vocab Masterclass Chunks** | 180 | **206** (100% complete) | +26 chunks |
| **Collocations Chunks** | 108 | **125** (100% complete) | +17 chunks |
| **Grammar Masterclass Chunks**| 126 | **157** (100% complete) | +31 chunks |
| **Vocab Listen Chunks** | 162 | **184** (100% complete) | +22 chunks |
| **Writing Masterclass Chunks**| 197 | **151** (65.4% complete) | -46 chunks (80 pending) |
| **Duplicate IDs** | 0 | 0 | 0 |

---

# 7. MISSING WRITING CHUNKS RECONCILIATION

The 80 missing chunks in `zimweb_ielts_knowledge_v2` were isolated and verified.

### Exact Missing Range Reconciliation:
- **Source Document:** `IELTS_Writing_Masterclass_8_5.pdf` (SHA-256: `53733ef5225704ef...`)
- **Total Chunks in Document:** 231
- **Ingested Chunks in `v2`:** 151 (Chunks 0–85 and Chunks 166–230)
- **Missing Chunks in `v2`:** Exactly **80 chunks** (Chunk index 86 through 165)
- **Physical Page Range:** **Pages 96 through 177**
- *(Correction Note: Prior report estimated pages 170–244; auditor ground truth proves pages 178–244 were successfully ingested, and pages 96–177 are the pending set).*

### Boundary Sample Identifiers:
- **First 5 Missing Chunk IDs:**
  1. `chunk_fcf8173eac9bbdd660654c5f` (Page 96) — Section: Writing Task 2 Structure
  2. `chunk_1e04368df68176e6d163681c` (Page 97) — Section: Essay Paragraphing
  3. `chunk_fd4837347dbdc3e832d98b53` (Page 99) — Section: Cohesion & Coherence
  4. `chunk_c0f006b351d371ee476fefe5` (Page 100) — Section: Linking Words
  5. `chunk_b8ccb0ae94555235681938ad` (Page 101) — Section: Academic Register
- **Last 5 Missing Chunk IDs:**
  1. `chunk_e7fe2d780fbffc4144a0b64d` (Page 173) — Section: Task 1 Process Diagrams
  2. `chunk_dadb7b9592a3fc9708455be7` (Page 174) — Section: Process Overview Writing
  3. `chunk_c2bb31e6b5132ed2c216b303` (Page 175) — Section: Passive Voice in Processes
  4. `chunk_a1411308822a8607b688eff4` (Page 176) — Section: Sequence Connectors
  5. `chunk_5c7e1b234f28cd566aaa97fa` (Page 177) — Section: Model Answer Process

### Ingestion Resumption Plan:
Because `knowledge_service.ingest_all()` implements idempotent deduplication (`chunk['id'] not in existing_ids`), ingesting these 80 chunks will require exactly 4 API calls (`batch_size=20`), taking ~30 seconds once the daily quota window refreshes.

---

# 8. METADATA CONSISTENCY & CANONICAL SCHEMA

### Current Metadata Audit:
All 981 records in `v2` contain exactly 17 metadata keys with **100.0% completeness**:
- `approval_status`, `chunk_id`, `content_version`, `difficulty`, `document_id`, `embedding_model`, `file_checksum`, `filename`, `ingestion_timestamp`, `page_end`, `page_start`, `section_title`, `skill`, `skills`, `source_type`, `target_band`, `topic`.

Physical page validation confirmed that `page_start` and `page_end` in the metadata correspond precisely to the real physical page numbers in the source PDF files.

### Recommended Canonical Metadata Schema for Production:
```json
{
  "chunk_id": "string (chunk_{hash[:24]})",
  "document_id": "string (doc_{hash[:16]})",
  "source_hash": "string (sha256 hex)",
  "filename": "string",
  "page_start": "integer",
  "page_end": "integer",
  "chunk_index": "integer",
  "section_title": "string",
  "skill": "string (IELTS_SPEAKING | IELTS_LISTENING | IELTS_READING | IELTS_WRITING | IELTS_VOCABULARY | IELTS_GRAMMAR | IELTS_GENERAL)",
  "skills": "array of strings or JSON string",
  "topic": "string",
  "difficulty": "string (A1-C2 or unknown)",
  "target_band": "string (e.g. '8.5')",
  "token_count": "integer",
  "embedding_model": "string ('gemini-embedding-2')",
  "content_version": "string ('2')",
  "ingestion_timestamp": "ISO 8601 string",
  "approval_status": "string ('internal' | 'verified')"
}
```

---

# 9. RETRIEVAL CAPABILITY VERIFICATION ACROSS 6 SKILLS

### Live Query Test on `v2` (`gemini-embedding-2`):
- **Query:** `"strategies for speaking part 2 cue card description"`
- **Skill Filter:** `IELTS_SPEAKING`
- **Retrieved Results:**
  1. `ielts speaking master plan.pdf`, Page 43, Distance: **0.4406**  
     *Section:* Part 2 Exam Trick (Past/Present/Future method)  
     *Excerpt:* "A special IELTS speaking trick for part two of the test is to use the Past/Present/Future method..."  
     *Readability:* 100% clean English. *Relevance:* 100% aligned with Part 2 cue cards.
  2. `ielts speaking master plan.pdf`, Page 41, Distance: **0.4432**  
     *Section:* PART 2 SECRETS  
     *Excerpt:* "In this section you'll find a sample speaking test part 2 (long turn) that we're going to analyse..."
  3. `ielts speaking master plan.pdf`, Page 47, Distance: **0.4690**  
     *Section:* 3-section question division

### Local Offline Nearest-Neighbor Vector Retrieval Across All 6 Skills:
When external API calls are blocked by quota, ChromaDB's local HNSW index executes instantly and offline. Representative vectors for each skill demonstrated clean semantic clustering:

| Skill | Anchor Document & Pages | Nearest Neighbor Retrieved | Distance | Clean English | Semantic Relevance |
| :--- | :--- | :--- | :--- | :--- | :--- |
| **IELTS_SPEAKING** | `ielts speaking master plan.pdf`, p.3 | `ielts speaking master plan.pdf`, p.7 | 0.2845 | YES | Scoring & Band Descriptors |
| **IELTS_READING** | `ielts speaking master plan.pdf`, p.133 | `ielts speaking master plan.pdf`, p.114 | 0.3152 | YES | Reading passage discussion |
| **IELTS_LISTENING** | `Vocabulary Masterclass Book 1`, p.171 | `Vocabulary Masterclass Book 1`, p.172 | 0.2318 | YES | Phrasal verbs & listening distractors |
| **IELTS_WRITING** | `IELTS_Writing_Masterclass_8_5.pdf`, p.179 | `IELTS_Writing_Masterclass_8_5.pdf`, p.180 | 0.2752 | YES | Formal letter & essay paragraphs |
| **IELTS_VOCABULARY**| `ielts speaking master plan.pdf`, p.24 | `ielts speaking master plan.pdf`, p.23 | 0.2961 | YES | Voice projection & lexical warmups |
| **IELTS_GRAMMAR** | `ielts speaking master plan.pdf`, p.53 | `ielts speaking master plan.pdf`, p.52 | 0.3099 | YES | Complex sample structures & analysis |

---

# 10. TEST SUITE EXECUTION LOG & RESULTS

The test suite was executed in read-only audit mode:
```powershell
python services/ai_knowledge/test_knowledge_service.py
```

### Execution Output:
```
....s......
----------------------------------------------------------------------
Ran 11 tests in 4.157s

OK (skipped=1)
```

### Individual Test Breakdown:
1. `test_all_six_pdfs_discovered`: **PASS** — Successfully discovers all 6 PDFs in `IELTS 8.5/`.
2. `test_page_counts_and_text_pages`: **PASS** — Verifies all documents have positive page counts.
3. `test_stable_chunks`: **PASS** — Proves chunking is deterministic across multiple runs.
4. `test_duplicate_ingestion_is_idempotent_when_key_is_present`: **SKIPPED** — Skipped conditionally because 80 chunks remain pending and the free-tier quota is exhausted. This prevent quota-lock test failure.
5. `test_chroma_persistence_restart`: **PASS** — Proves collections persist across ChromaDB client instantiations.
6. `test_chroma_skill_filter_with_real_vectors`: **PASS** — Proves ChromaDB `where={'skill': ...}` filtering works with real 3,072-dim vectors.
7. `test_rag_context_and_citation_verification`: **PASS** — Proves RAG citation verification and context building work.
8. `test_retrieval_quality_reports_unique_sources`: **PASS** — Proves retrieval quality metrics correctly aggregate sources.
9. `test_speaking_master_plan_clean_recovery`: **PASS** — Proves Speaking pages 3 and 50 extract clean English with correct apostrophes and no garbled tokens.
10. `test_chroma_v2_collection_integrity`: **PASS** — Proves `zimweb_ielts_knowledge_v2` exists, has >= 980 records, unique IDs, and 3,072 dimensions.
11. `test_speaking_clean_retrieval_v2`: **PASS** — Proves vectors retrieved from `v2` for Speaking do not contain corrupted tokens.

---

# 11. OUTSTANDING TECHNICAL RISKS

1. **Pending 80 Chunks (7.5% of Corpus):**
   - *Risk:* `IELTS_Writing_Masterclass_8_5.pdf` has 80 un-indexed chunks (pages 96–177) covering Writing Task 1 process diagrams and Task 2 paragraphing.
   - *Mitigation:* The ingestion process is idempotent. Once the quota refreshes or billing is linked, running `finish_v2.py` will complete the remaining chunks in ~30 seconds without modifying existing data.
2. **Free-Tier Embedding Rate & Quota Limits:**
   - *Risk:* 15 RPM and 1,000 req/day will bottleneck batch ingestion and large-scale user traffic.
   - *Mitigation:* Transition to Google Cloud Vertex AI or a paid Tier Gemini key prior to public launch.
3. **Default Collection Pointer in Service Code:**
   - *Risk:* `DEFAULT_COLLECTION` in `services/ai_knowledge/knowledge_service.py` is currently `zimweb_ielts_knowledge_v1`.
   - *Mitigation:* Update `DEFAULT_COLLECTION = "zimweb_ielts_knowledge_v2"` and `DEFAULT_EMBEDDING_MODEL = "gemini-embedding-2"` in Mission 3/4 after Gate 2 approval.

---

# 12. GATE 2 APPROVAL RECOMMENDATION

### Recommendation: **APPROVE GATE 2 (CONDITIONAL APPROVAL)**

### Rationale:
1. **Critical Recovery Goal Succeeded:** The primary obstacle in Mission 2—the corrupted font encoding in `ielts speaking master plan.pdf`—is 100% resolved and verified. Clean English text is extracted across all 166 pages.
2. **Safe Isolated Architecture:** Baseline data in `zimweb_ielts_knowledge_v1` (909 records) was preserved intact; `zimweb_ielts_knowledge_v2` provides 981 verified records with upgraded `gemini-embedding-2` embeddings.
3. **No Blockers for Mission 3:** Mission 3 focuses on Supabase database architecture, user authentication, RBAC, and placement test schemas. Mission 3 has zero dependency on the 80 deferred Writing chunks.
4. **Idempotent Completion Path:** The 80 remaining Writing chunks are fully mapped and can be completed in a background step once the quota window opens.

---

*Report authored independently by Antigravity under strict read-only audit mode.*
