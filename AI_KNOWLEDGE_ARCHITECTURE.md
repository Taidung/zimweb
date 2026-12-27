# ZIM WEB — AI KNOWLEDGE & HYBRID RAG ARCHITECTURE

**Project:** ZIM WEB  
**Domain:** IELTS Academic Knowledge Intelligence & Grounded AI Tutoring  
**Date:** 2026-11-26  
**Status:** CANONICAL AI & MULTI-AGENT KNOWLEDGE ARCHITECTURE REFERENCE  
**Companion Multi-Agent Spec:** [`docs/architecture/MULTI_AGENT_ARCHITECTURE.md`](file:///D:/quang_nguyen_ptit/zimwweb/docs/architecture/MULTI_AGENT_ARCHITECTURE.md)  
**Machine-Readable Inventory:** [`knowledge/manifests/knowledge_source_inventory.json`](file:///D:/quang_nguyen_ptit/zimwweb/knowledge/manifests/knowledge_source_inventory.json)

---

## 0. FIVE GOVERNED KNOWLEDGE DOMAINS (MISSION 112)

ZIM WEB strictly partitions knowledge access across **5 governed domains** enforced by [`permission_policy.py`](file:///D:/quang_nguyen_ptit/zimwweb/services/ai_knowledge/permission_policy.py) and [`knowledge_registry.py`](file:///D:/quang_nguyen_ptit/zimwweb/services/ai_knowledge/knowledge_registry.py):
1. **`PRODUCT_AND_ADMISSION`:** Authoritative PostgreSQL `public.courses` (`CANONICAL_COURSE_IDS`), `public.vouchers` (`WELCOME10`), `public.classes` (seat counts only), and curated [`admission_faq_and_policies.json`](file:///D:/quang_nguyen_ptit/zimwweb/knowledge/product/admission_faq_and_policies.json).
2. **`IELTS_ACADEMIC`:** 6 local read-only IELTS Masterclass PDFs (`1,061` chunks) + curated [`skill_strategies_and_rubrics.json`](file:///D:/quang_nguyen_ptit/zimwweb/knowledge/ielts/skill_strategies_and_rubrics.json) + [`placement_blueprint_guide.json`](file:///D:/quang_nguyen_ptit/zimwweb/knowledge/assessment/placement_blueprint_guide.json).
3. **`STUDENT_LEARNING`:** Live PostgreSQL RLS student tables (`student_learning_profiles`, `student_lesson_progress`, `submissions`, `student_mistakes`) — **never indexed into public RAG** (`student_id == self` or assigned teacher/admin only).
4. **`TEACHER_PEDAGOGY`:** Assigned cohorts & [`pedagogical_activity_templates.json`](file:///D:/quang_nguyen_ptit/zimwweb/knowledge/teaching/pedagogical_activity_templates.json) — strictly isolated from public IELTS Tutor RAG per ZIM-12.
5. **`OPERATIONAL_ADMIN`:** Admin-only read-only reporting over `course_orders`, `audit_logs`, and data quality diagnostics.

---

## 1. SOURCE CORPUS INVENTORY (6 ACTUAL IELTS PDFs IN `data/document_manifest.json`)

The ZIM WEB IELTS RAG corpus is derived from 6 read-only PDFs in `IELTS 8.5/` (verified via SHA-256 in [`data/document_manifest.json`](file:///D:/quang_nguyen_ptit/zimwweb/data/document_manifest.json)):

| Document ID | Actual Source Filename (`IELTS 8.5/`) | Primary Skill Domain | Pages | Extracted Chunks | Corpus Role |
| :--- | :--- | :---: | :---: | :---: | :--- |
| **`doc_a92fbb2f6e35acb9`** | `ielts speaking master plan.pdf` | Speaking | 166 | 158 | Speaking Parts 1–3, PPF cue-card strategy, FC/LR/GRA descriptors. |
| **`doc_ce1986f1988b1704`** | `IELTS Vocabulary Masterclass 8.5. Book 1. Roche Marc. 2018, 210p.pdf` | Vocabulary / Reading | 211 | 206 | Academic vocabulary in context & reading comprehension drills. |
| **`doc_93fb56111b30a132`** | `IELTS_Collocations_Masterclass.pdf` | Lexical Resource | 128 | 125 | Academic collocations & lexical precision exercises. |
| **`doc_8fef7816bc7064b2`** | `IELTS_Grammar_Masterclass_8.5 (1).pdf` | Grammar | 171 | 157 | Complex sentences, conditionals, clauses, and error correction. |
| **`doc_ef06ca54c5dd3c9e`** | `ielts_vocabulary_masterclass_85_book_ielts_listen.pdf` | Listening / Vocabulary | 191 | 184 | Listening & reading lexical paraphrasing and context clues. |
| **`doc_53733ef5225704ef`** | `IELTS_Writing_Masterclass_8_5.pdf` | Writing Task 1 & 2 | 244 | 231 | Academic Task 1 data reports, Task 2 4-paragraph essays & TR/CC/LR/GRA rubrics. |

**Total Corpus Scale:** 1,061 deterministic chunks; 100% extractable text verified.

---

## 2. EMBEDDING REGISTRY & VECTOR COLLECTIONS

ChromaDB persistent client (`data/chroma`) manages three distinct vector collections:

| Collection Name | Provider | Model Identifier | Dimension | Metric | Status | Chunks | Description |
| :--- | :---: | :--- | :---: | :---: | :---: | :---: | :--- |
| **`zimweb_ielts_knowledge_local`**| Local ONNX | `all-MiniLM-L6-v2` | **384** | Cosine | **Active Default** | **1,061** | Offline CPU-friendly fallback with 100% corpus coverage. |
| **`zimweb_ielts_knowledge_v2`** | Google GenAI | `gemini-embedding-2` | **3,072** | Cosine | **Active Cloud** | **981** | High-capacity cloud collection (80 Writing chunks pending). |
| **`zimweb_ielts_knowledge_v1`** | Google GenAI | `gemini-embedding-001` | **3,072** | L2 | **Preserved Baseline** | **909** | Preserved from early recovery mission. |

> [!CAUTION]
> **Vector Space Isolation:** Even though both `v1` and `v2` produce 3,072-dimensional embeddings, they belong to **incompatible vector spaces** (`gemini-embedding-001` vs `gemini-embedding-2`). The `validate_embedding_compatibility()` function strictly prevents cross-collection contamination.

---

## 3. HYBRID RETRIEVAL PIPELINE & RRF

```
                      [User Query: "How to structure Task 2 conclusion?"]
                                            │
                                            ▼
                             ┌───────────────────────────────┐
                             │   detect_ielts_skill()        │
                             │ (Detected: IELTS_WRITING, 0.9)│
                             └──────────────┬────────────────┘
                                            │
                        ┌───────────────────┴───────────────────┐
                        ▼                                       ▼
        ┌───────────────────────────────┐       ┌───────────────────────────────┐
        │  Local Dense Retrieval (384d) │       │  BM25 Keyword Matching        │
        │  ChromaDB: all-MiniLM-L6-v2   │       │  Inverted Index Search        │
        └───────────────┬───────────────┘       └───────────────┬───────────────┘
                        │                                       │
                        └───────────────────┬───────────────────┘
                                            ▼
                             ┌───────────────────────────────┐
                             │ Reciprocal Rank Fusion (RRF)  │
                             │ RRF Score = 1 / (60 + Rank)   │
                             └──────────────┬────────────────┘
                                            ▼
                             ┌───────────────────────────────┐
                             │ Filter by Similarity (>= 0.65)│
                             │ Top-K Chunks Formatted        │
                             └──────────────┬────────────────┘
                                            ▼
                             [Grounded Evidence References]
```

### 3.1 Reciprocal Rank Fusion (RRF) Formula
Given a set of retrieved documents from multiple retrieval passes:
$$\text{RRF\_Score}(d) = \sum_{m \in M} \frac{1}{k + r_m(d)}$$
where $k = 60$, and $r_m(d)$ is the rank of document $d$ in retrieval method $m$.

---

## 4. GROUNDED GENERATION & CITATION VALIDATION

- **Generation Model:** `gemini-3.5-flash` via `google-genai` SDK.
- **System Instructions:** The tutor is constrained to act strictly as a certified IELTS examiner and pedagogical instructor. It is explicitly prohibited from hallucinating ungrounded facts or inventing scoring rules.
- **Evidence Injection Template:**
  ```
  VERIFIED IELTS KNOWLEDGE EVIDENCE:
  [1] Doc: doc_writing_01 | Page: 42 | Chunk: chunk_wrt_042
  Text: "In the concluding paragraph of an IELTS Task 2 essay, you must restate your thesis..."
  
  QUESTION: How should I conclude my essay?
  ```
- **Post-Generation Citation Verification (`validate_citations`):**
  - Parses cited chunk IDs in the generated text.
  - Verifies cited IDs match the retrieved evidence set.
  - Checks lexical n-gram overlap between generated claims and retrieved source text.
  - If cited evidence is missing or confidence is below threshold, triggers **honest abstention**:
    *"I cannot answer this question based on the verified IELTS knowledge base."*

---

## 5. SPECIALIZED IELTS AI SKILL MODULES

1. **Writing Task 1 & Task 2 Evaluator (`evaluate_writing`):**
   - Assesses 4 criteria: Task Response (TR), Coherence & Cohesion (CC), Lexical Resource (LR), Grammatical Range & Accuracy (GRA).
   - Generates band scores on a 0-9 scale in 0.5 increments.
   - Provides concrete lexical upgrades and model sentence rewrites.
2. **Speaking Evaluator (`evaluate_speaking`):**
   - Assesses 3 text-evaluable criteria: Fluency & Coherence (FC), Lexical Resource (LR), Grammatical Range (GRA).
   - **Pronunciation Notice:** Pronunciation is explicitly marked `NOT_ASSESSED` with a student notice, ensuring academic integrity until acoustic speech analysis is integrated.
3. **Question Explainer (`explain_question`):**
   - Explains the target question and why the correct option is right.
   - Conducts distractor analysis explaining why incorrect options were tempting or misleading.

---

## 6. OPERATIONAL TELEMETRY & COST MONITORING

Every AI invocation records telemetry into `AI_USAGE_LOGS`:
- User ID, operation type (`tutor_chat`, `evaluate_writing`, `explain_question`).
- Provider and model identifier (`gemini-3.5-flash`).
- Input tokens, output tokens, total latency (ms).
- Estimated cost in USD ($0.15/1M input, $0.60/1M output tokens).
- Queryable via `GET /api/v1/admin/usage-logs`.
