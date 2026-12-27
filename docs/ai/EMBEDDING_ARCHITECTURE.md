# ZIM WEB — EMBEDDING ARCHITECTURE & CONFIGURATION REGISTRY
## COMPREHENSIVE VECTOR SPACE GOVERNANCE, GEMINI API SPECS & LOCAL ONNX FALLBACK

**System:** ZIM WEB AI Knowledge Service  
**Module:** Embedding & Vector Indexing Subsystem  
**Status:** IMPLEMENTED & OPERATIONAL  
**Version:** 3.0  
**Updated:** 2026-11-23  

---

# 1. ARCHITECTURAL OVERVIEW

The ZIM WEB IELTS Knowledge Intelligence platform uses an isolated, multi-tiered embedding architecture. To guarantee 100% search availability across all network conditions and quota constraints, the system maintains separate, versioned vector collections with strictly enforced model-collection routing.

```
                  +-----------------------------------+
                  |         User IELTS Query          |
                  +-----------------------------------+
                                    |
                                    v
                  +-----------------------------------+
                  |      Hybrid Collection Router     |
                  +-----------------------------------+
                                    |
                   -----------------------------------
                  |                                   |
           (API Available)                     (API Quota/Offline)
                  |                                   |
                  v                                   v
    +---------------------------+       +---------------------------+
    |   Google Gemini Embedder  |       |     Local ONNX Embedder   |
    |    (gemini-embedding-2)   |       |    (all-MiniLM-L6-v2)     |
    |      Dimension: 3,072     |       |       Dimension: 384      |
    +---------------------------+       +---------------------------+
                  |                                   |
                  v                                   v
    +---------------------------+       +---------------------------+
    |  ChromaDB Collection: v2  |       | ChromaDB Collection: local|
    | zimweb_ielts_knowledge_v2 |       |zimweb_ielts_knowledge_local
    |    (981 Gemini Vectors)   |       |   (1,061 ONNX Vectors)    |
    +---------------------------+       +---------------------------+
```

---

# 2. STRICT VECTOR SPACE ISOLATION & SAFETY RULES

> [!CAUTION]
> **Cardinal Vector Rule:** Dimension equality does NOT indicate vector space compatibility.
> Even when two embedding models produce vectors of identical length (such as `gemini-embedding-001` and `gemini-embedding-2`, both outputting 3,072-dimensional arrays), they inhabit mathematically distinct semantic manifolds.
> Calculating Euclidean (L2) or Cosine distance across disparate embedding spaces produces pseudo-random results and invalidates retrieval quality.

### Mandatory Governance Rules:
1. **Never cross-query incompatible collections.** A query embedded by `all-MiniLM-L6-v2` must NEVER query a Gemini collection. A query embedded by `gemini-embedding-2` must NEVER query the local ONNX collection.
2. **Registry-enforced dispatch.** All retrieval requests pass through the `EmbeddingRegistry`. If an incoming query vector does not match the registered provider and dimension of the target collection, the query is rejected at the interface with a typed `IncompatibleEmbeddingError`.
3. **Preservation of baseline data.** Collection `zimweb_ielts_knowledge_v1` is permanently quarantined as the baseline reference and is never overwritten.

---

# 3. CENTRAL EMBEDDING CONFIGURATION REGISTRY

The central registry defines the operational contract for every ChromaDB collection in the repository:

| Configuration Property | `zimweb_ielts_knowledge_v2` | `zimweb_ielts_knowledge_local` | `zimweb_ielts_knowledge_v1` |
| :--- | :--- | :--- | :--- |
| **Status** | **Active Primary (Cloud)** | **Active Fallback (Local)** | **Quarantined Baseline** |
| **Provider** | `google_genai` | `local_onnx` | `google_genai` |
| **Model Identifier** | `gemini-embedding-2` | `all-MiniLM-L6-v2` | `gemini-embedding-001` |
| **Vector Dimension** | 3,072 | 384 | 3,072 |
| **Similarity Metric** | Cosine (`hnsw:space: cosine`) | Cosine (`hnsw:space: cosine`) | L2 Euclidean (`l2`) |
| **Normalized Vectors** | True | True | True |
| **Corpus Version** | `2.0` | `local-1.0` | `1.0` |
| **Corpus Completeness** | 981 / 1,061 (92.5%) | **1,061 / 1,061 (100.0%)** | 909 / 1,061 (85.7%) |
| **Corrupted Records** | **0** | **0** | 18 (Speaking) |
| **Offline Operation** | Requires Gemini API Key | **100% Offline (Local CPU)** | Requires Gemini API Key |
| **Storage Location** | `data/chroma/chroma.sqlite3`| `data/chroma/chroma.sqlite3`| `data/chroma/chroma.sqlite3`|

---

# 4. GOOGLE GEMINI EMBEDDING VERIFICATION (CLOUD TIER)

### 4.1 Specification & Authentication
- **SDK:** `google-genai` (v2.18.0)
- **API Endpoint:** `https://generativelanguage.googleapis.com/v1beta`
- **Authentication:** `api_key` loaded securely via environment variable `GEMINI_API_KEY` or `GOOGLE_API_KEY`.
- **Model String:** `gemini-embedding-2`

### 4.2 Request Schema & Multi-Content Batching
The Google GenAI SDK requires wrapping each input text into an explicit `types.Content` object:
```python
contents = [
    types.Content(parts=[types.Part.from_text(text=t)])
    for t in batch_texts
]
response = client.models.embed_content(
    model="gemini-embedding-2",
    contents=contents,
    config=types.EmbedContentConfig(task_type="RETRIEVAL_DOCUMENT") # or RETRIEVAL_QUERY
)
```
- **Batch Return Guarantee:** Verified that passing $N$ `Content` objects returns exactly $N$ 3,072-dimensional vectors in one HTTP request.
- **Task Types Supported:**
  - `RETRIEVAL_DOCUMENT`: Used during corpus chunk ingestion to optimize doc representations.
  - `RETRIEVAL_QUERY`: Used during runtime retrieval to align query vectors with document embeddings.

### 4.3 Free-Tier Quota & Error Handling
- **Rate Limit:** 15 requests per minute (RPM).
- **Daily Quota Limit:** 1,000 requests per project per day across all embedding calls (`generativelanguage.googleapis.com/embed_content_free_tier_requests`).
- **Quota Error Behavior:** Returns HTTP 429 `ClientError` with `RESOURCE_EXHAUSTED` and a `RetryInfo.retryDelay` parameter.
- **Resilience Strategy:** The system detects 429 quota exhaustion immediately without retrying indefinitely, and gracefully transitions queries to the local ONNX fallback collection.

---

# 5. LOCAL ONNX EMBEDDING ARCHITECTURE (OFFLINE FALLBACK TIER)

To completely eliminate dependence on third-party cloud quotas and enable 100% offline development and air-gapped deployment, a local embedding pipeline was implemented using the ONNX-optimized `all-MiniLM-L6-v2` model.

### 5.1 Model Specifications
- **Model Name:** `all-MiniLM-L6-v2` (ONNX Runtime)
- **Model Size:** 79.3 MB compressed (~120 MB uncompressed)
- **RAM Overhead:** ~180 MB during inference
- **Inference Hardware:** CPU execution (optimized with SIMD / AVX2 instructions)
- **Throughput:** ~22.7 chunks/second on standard multi-core CPU
- **Licensing:** Apache 2.0 (commercial use permitted)

### 5.2 Local Corpus Completeness
The local collection `zimweb_ielts_knowledge_local` was fully ingested in 46.7 seconds:
- **Total Chunks:** 1,061 / 1,061 (100.0% complete)
- **Documents Included:** All 6 IELTS textbooks
  - `ielts speaking master plan.pdf`: 158 clean chunks (100%)
  - `IELTS_Writing_Masterclass_8_5.pdf`: 231 chunks (100%)
  - `IELTS Vocabulary Masterclass 8.5. Book 1`: 206 chunks (100%)
  - `ielts_vocabulary_masterclass_85_book_ielts_listen`: 184 chunks (100%)
  - `IELTS_Grammar_Masterclass_8.5 (1)`: 157 chunks (100%)
  - `IELTS_Collocations_Masterclass`: 125 chunks (100%)
- **Corrupted Records:** 0

### 5.3 Local Semantic Retrieval Evaluation
Local vector similarity on `zimweb_ielts_knowledge_local` was independently tested:
- **Query:** `"strategies for IELTS speaking part 2 cue card description"`
- **Rank 1 Retrieval:** `ielts speaking master plan.pdf`, Page 3
- **Cosine Distance:** `0.3477` (High semantic relevance)
- **Execution Time:** ~45 milliseconds locally on CPU

---

# 6. HYBRID ROUTING & FALLBACK POLICY

The `HybridCollectionRouter` coordinates retrieval based on availability:

1. **Auto Mode (`collection="auto"`):**
   - Attempt query embedding via `gemini-embedding-2`.
   - If successful, search `zimweb_ielts_knowledge_v2` (high-capacity 3,072-dim space).
   - If `ClientError 429` (Quota Exhausted) or connection error occurs, automatically route query to `zimweb_ielts_knowledge_local` using local ONNX embeddings.
   - Return response annotated with `"router_action": "LOCAL_FALLBACK"` and `"fallback_reason": "Gemini API daily quota reached"`.
2. **Explicit Cloud Mode (`collection="zimweb_ielts_knowledge_v2"`):**
   - Strictly uses Gemini embeddings. Fails cleanly with status `BLOCKED` if quota is unavailable.
3. **Explicit Local Mode (`collection="zimweb_ielts_knowledge_local"`):**
   - Strictly uses local ONNX embeddings with zero network calls.

---

*Authored for Mission 3 — Gemini Integration, Hybrid RAG & IELTS Knowledge Intelligence.*
