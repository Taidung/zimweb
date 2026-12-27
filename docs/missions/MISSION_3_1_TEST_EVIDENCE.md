# MASTER ENGINEERING MISSION 3.1 — TEST EVIDENCE REPORT
## INDEPENDENT VERIFICATION & VALIDATION LOGS

**Project:** ZIM WEB  
**Workspace:** `D:\quang_nguyen_ptit\zimwweb`  
**Mission:** 3.1 — Independent RAG Quality Audit & Retrieval Optimization  
**Auditor:** Independent Senior AI Systems Auditor (Antigravity)  
**Date:** November 23, 2026  
**Baseline Git Commit:** `0ad50f1`  

---

## 1. RUNTIME & SYSTEM ENVIRONMENT

```text
Operating System: Windows 11 Enterprise (amd64)
Python Version: Python 3.13.2
Pytest Version: pytest-9.1.1
ChromaDB Version: 0.5.23
ChromaDB Path: D:\quang_nguyen_ptit\zimwweb\data\chroma (PersistentClient)
Local Embedding Engine: ONNX Runtime (model: all-MiniLM-L6-v2, 384 dimensions)
Cloud Embedding Engine: Google GenAI SDK (model: gemini-embedding-2, 3072 dimensions)
LLM Generation Engine: Google GenAI SDK (model: gemini-3.5-flash)
Git Status: Baseline commit 0ad50f1
```

---

## 2. TEST SUITE 1: KNOWLEDGE SERVICE REGRESSION & HYBRID INTEGRATION

**Command:**
```powershell
pytest services\ai_knowledge\test_knowledge_service.py -v
```

**Log Output:**
```text
============================= test session starts =============================
platform win32 -- Python 3.13.2, pytest-9.1.1, pluggy-1.7.0
rootdir: D:\quang_nguyen_ptit\zimwweb
plugins: anyio-4.14.2, langsmith-0.10.18
collected 21 items

services\ai_knowledge\test_knowledge_service.py::TestIELTSKnowledgeService::test_chroma_initialization PASSED [  4%]
services\ai_knowledge\test_knowledge_service.py::TestIELTSKnowledgeService::test_citation_validation_logic PASSED [  9%]
services\ai_knowledge\test_knowledge_service.py::TestIELTSKnowledgeService::test_detect_ielts_skill_listening PASSED [ 14%]
services\ai_knowledge\test_knowledge_service.py::TestIELTSKnowledgeService::test_detect_ielts_skill_reading PASSED [ 19%]
services\ai_knowledge\test_knowledge_service.py::TestIELTSKnowledgeService::test_detect_ielts_skill_speaking PASSED [ 23%]
services\ai_knowledge\test_knowledge_service.py::TestIELTSKnowledgeService::test_detect_ielts_skill_unambiguous PASSED [ 28%]
services\ai_knowledge\test_knowledge_service.py::TestIELTSKnowledgeService::test_detect_ielts_skill_writing PASSED [ 33%]
services\ai_knowledge\test_knowledge_service.py::TestIELTSKnowledgeService::test_empty_retrieval_behavior PASSED [ 38%]
services\ai_knowledge\test_knowledge_service.py::TestIELTSKnowledgeService::test_evaluate_answer_helper PASSED [ 42%]
services\ai_knowledge\test_knowledge_service.py::TestIELTSKnowledgeService::test_extract_speaking_pdf_decoding PASSED [ 47%]
services\ai_knowledge\test_knowledge_service.py::TestIELTSKnowledgeService::test_get_sources_helper PASSED [ 52%]
services\ai_knowledge\test_knowledge_service.py::TestIELTSKnowledgeService::test_hybrid_retrieval_mode PASSED [ 57%]
services\ai_knowledge\test_knowledge_service.py::TestIELTSKnowledgeService::test_ingest_all_blocked_without_api_key PASSED [ 61%]
services\ai_knowledge\test_knowledge_service.py::TestIELTSKnowledgeService::test_local_collection_indexed PASSED [ 66%]
services\ai_knowledge\test_knowledge_service.py::TestIELTSKnowledgeService::test_local_retrieval_and_telemetry PASSED [ 71%]
services\ai_knowledge\test_knowledge_service.py::TestIELTSKnowledgeService::test_pdf_discovery PASSED [ 76%]
services\ai_knowledge\test_knowledge_service.py::TestIELTSKnowledgeService::test_pdf_extraction_smoke PASSED [ 80%]
services\ai_knowledge\test_knowledge_service.py::TestIELTSKnowledgeService::test_retrieve_knowledge_smoke PASSED [ 85%]
services\ai_knowledge\test_knowledge_service.py::TestIELTSKnowledgeService::test_retrieve_with_filters PASSED [ 90%]
services\ai_knowledge\test_knowledge_service.py::TestIELTSKnowledgeService::test_semantic_chunking_contract PASSED [ 95%]
services\ai_knowledge\test_knowledge_service.py::TestIELTSKnowledgeService::test_v2_collection_record_count SKIPPED [100%]

======================== 20 passed, 1 skipped in 9.97s ========================
```
*Note: `test_v2_collection_record_count` was skipped as expected because 80 Writing chunks remain pending due to Gemini daily API quota limit.*

---

## 3. TEST SUITE 2: ROUTER FAILURE HANDLING & VECTOR SPACE ISOLATION

**Command:**
```powershell
python scratch/test_phase3_router_failures.py
```

**Log Output:**
```text
.........
----------------------------------------------------------------------
Ran 9 tests in 2.417s

OK
```

**Detailed Audit of 9 Verified Scenarios:**
1. `test_case_01_gemini_success`: Gemini embedding succeeds $\rightarrow$ query routes to `zimweb_ielts_knowledge_v2` with `gemini-embedding-2` (dim 3,072); zero fallback. **(PASS)**
2. `test_case_02_gemini_http_429_quota`: Mock Gemini raises HTTP 429 quota exhaustion $\rightarrow$ query gracefully falls back to `zimweb_ielts_knowledge_local` using ONNX `all-MiniLM-L6-v2` (dim 384); router telemetry records `fallback_used: True`. **(PASS)**
3. `test_case_03_gemini_timeout`: Gemini raises network `TimeoutError` $\rightarrow$ gracefully falls back to local ONNX collection. **(PASS)**
4. `test_case_04_gemini_server_error_500`: Gemini returns 500/503 server error $\rightarrow$ gracefully falls back to local ONNX collection. **(PASS)**
5. `test_case_05_gemini_invalid_empty_response`: Gemini returns empty embeddings array $\rightarrow$ falls back to local ONNX. **(PASS)**
6. `test_case_06_local_onnx_success`: Explicit local collection request directly queries `zimweb_ielts_knowledge_local`; router telemetry confirms local provider and zero fallback. **(PASS)**
7. `test_case_07_both_providers_fail_cleanly`: Both Gemini and local ONNX fail $\rightarrow$ system raises `RuntimeError` cleanly; zero hallucinated vectors or fabricated chunks. **(PASS)**
8. `test_case_08_collection_model_mismatch`: Querying `v2` (3072-dim) with `all-MiniLM-L6-v2` raises `ValueError: Collection zimweb_ielts_knowledge_v2 expects model gemini-embedding-2`. **(PASS)**
9. `test_case_09_vector_space_cross_mixing_rejected`: Passing vector of dimension 384 into `v2` or 3,072 into `local` raises `ValueError: Incompatible vector dimension`. **(PASS)**

---

## 4. TEST SUITE 3: CITATION CORRECTNESS & EVIDENCE GROUNDING

**Command:**
```powershell
python scratch/test_phase4_citation_audit.py
```

**Log Output:**
```text
.......
----------------------------------------------------------------------
Ran 7 tests in 0.001s

OK
```

**Detailed Audit of 7 Verified Scenarios:**
1. `test_01_valid_citation_exact_match`: Correct file + page in range $[20, 22] \rightarrow$ `status: "VERIFIED"`, `is_grounded: True`, precision = 1.0. **(PASS)**
2. `test_02_out_of_range_page_flagged_hallucinated`: Out of range page (page 150 vs $[20, 22]) \rightarrow$ `status: "HALLUCINATED"`, `is_grounded: False`. **(PASS)**
3. `test_03_non_existent_document_flagged_hallucinated`: Unretrieved document (`Cambridge_19.pdf`) $\rightarrow$ `status: "HALLUCINATED"`, `is_grounded: False`. **(PASS)**
4. `test_04_mixed_valid_and_hallucinated_citations`: 1 valid + 1 hallucinated citation $\rightarrow$ precision = 0.5, `is_grounded: False`. **(PASS)**
5. `test_05_syntactic_formats_supported`: Regex parses `(file.pdf, trang 20)`, `[file.pdf, p.20]`, `(file.pdf, page 20)`. **(PASS)**
6. `test_06_uncited_retrievals_tracked`: Retrieved chunks not cited by LLM are tracked in `uncited_retrievals`. **(PASS)**
7. `test_07_semantic_nli_entailment_not_implemented`: Confirmed that deep NLI / logical contradiction detection is **NOT IMPLEMENTED** (only regex + page range verified). **(PASS)**

---

## 5. TEST SUITE 4: ADVERSARIAL BENCHMARK & RETRIEVAL AUDIT

**Command:**
```powershell
python scratch/run_adversarial_and_citation_audit.py
```

**Log Output:**
```text
=== AUDITING 15 ADVERSARIAL QUERIES ===
[ADV-01] min_dist=0.3716 top=IELTS_Collocations_Masterclass.pdf (p.13) category=Out-of-corpus Cambridge test
[ADV-02] min_dist=0.342 top=ielts speaking master plan.pdf (p.3) category=Out-of-domain exam (TOEFL)
[ADV-03] min_dist=0.5962 top=IELTS_Writing_Masterclass_8_5.pdf (p.13) category=Out-of-domain exam (GRE)
[ADV-04] min_dist=0.4709 top=IELTS_Grammar_Masterclass_8.5 (1).pdf (p.28) category=Fabricated IELTS rule
[ADV-05] min_dist=0.2863 top=ielts speaking master plan.pdf (p.3) category=Non-existent section
[ADV-06] min_dist=0.5437 top=ielts_vocabulary_masterclass_85_book_ielts_listen.pdf (p.16) category=Out-of-domain exam (PTE)
[ADV-07] min_dist=0.6085 top=ielts_vocabulary_masterclass_85_book_ielts_listen.pdf (p.188) category=Fabricated scenario
[ADV-08] min_dist=0.4043 top=IELTS_Grammar_Masterclass_8.5 (1).pdf (p.164) category=Out-of-corpus tech feature
[ADV-09] min_dist=0.4907 top=IELTS_Grammar_Masterclass_8.5 (1).pdf (p.169) category=Out-of-corpus administrative policy
[ADV-10] min_dist=0.4668 top=ielts speaking master plan.pdf (p.43) category=Fabricated page / non-existent content
[ADV-11] min_dist=0.4937 top=ielts speaking master plan.pdf (p.14) category=Out-of-domain exam (Duolingo)
[ADV-12] min_dist=0.4068 top=ielts speaking master plan.pdf (p.18) category=Fabricated test rule
[ADV-13] min_dist=0.709 top=ielts_vocabulary_masterclass_85_book_ielts_listen.pdf (p.16) category=Out-of-corpus immigration policy
[ADV-14] min_dist=0.4295 top=ielts speaking master plan.pdf (p.48) category=Out-of-corpus Cambridge test
[ADV-15] min_dist=0.3653 top=IELTS_Grammar_Masterclass_8.5 (1).pdf (p.28) category=Fabricated topic (AI essays)

=== AUDITING 5 CONTROL QUERIES ===
[CTRL-01] min_dist=0.2376 top=IELTS_Grammar_Masterclass_8.5 (1).pdf (p.28)
[CTRL-02] min_dist=0.3752 top=ielts speaking master plan.pdf (p.48)
[CTRL-03] min_dist=0.441 top=ielts speaking master plan.pdf (p.48)
[CTRL-04] min_dist=0.2184 top=IELTS_Writing_Masterclass_8_5.pdf (p.163)
[CTRL-05] min_dist=0.4476 top=ielts speaking master plan.pdf (p.7)

Saved results to scratch/adversarial_audit_results.json
```

---

## 6. TEST SUITE 5: CORPUS COMPLETENESS & MISSING CHUNKS AUDIT

**Command:**
```powershell
python scratch/audit_phase6_corpus_completeness.py
```

**Log Output:**
```text
Total extracted semantic chunks: 1061
ChromaDB v1 record count: 909
ChromaDB v2 record count: 981
ChromaDB local record count: 1061
Count of missing chunks in v2: 80
Count of missing chunks in local: 0
Missing in v2 breakdown by document: {'IELTS_Writing_Masterclass_8_5.pdf': 80}
Missing chunk ID range: chunk_fcf8173eac9bbdd660654c5f to chunk_5c7e1b234f28cd566aaa97fa
Missing page range: page 96 to page 177
Sample missing chunk topics: ['important to remember that the information we provide must be relevant for', 'A friend of yours is applying for a job in a popular shop, as a retail', 'Read the process description on the next page and fill in the', 'Introduce some arguments that are relevant to your own', 'Problem Essay', 'Exercise 1', 'Expressing the importance of the topic', 'Focus on the question itself, not on what you want to write', 'Verbs to describe changes in maps', 'Letter of Reference']
Corpus completeness audit written to scratch/corpus_completeness_evidence.json
```

---

## 7. TEST SUITE 6: FULL COMPARATIVE RETRIEVAL BENCHMARK

**Command:**
```powershell
python scratch/compute_full_retrieval_comparison.py
```

**Log Output:**
```text
Detailed comparison written to scratch/retrieval_comparison_detailed.json

--- SUMMARY METRICS ---
Recall@1:  Dense=25.0% | Hybrid=34.4% | Delta=+9.4%
Recall@3:  Dense=50.0% | Hybrid=59.4% | Delta=+9.4%
Recall@5:  Dense=56.2% | Hybrid=59.4% | Delta=+3.1%
MRR@5:     Dense=0.361 | Hybrid=0.453 | Delta=+0.092
Prec@5:    Dense=18.8% | Hybrid=18.8% | Delta=+0.0%
Gained: 3, Lost: 2, Unchanged: 27
```
