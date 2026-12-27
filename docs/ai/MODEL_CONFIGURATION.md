# ZIM WEB — MODEL CONFIGURATION SPECIFICATION
## LLM GENERATION PARAMETERS, EMBEDDING ENGINES & RESILIENCE SETTINGS

**System:** ZIM WEB AI Knowledge Service  
**Module:** AI Model Configuration  
**Status:** IMPLEMENTED & OPERATIONAL  
**Version:** 3.0  
**Updated:** 2026-11-23  

---

# 1. GENERATION MODEL SPECIFICATIONS

### 1.1 Primary Generation Model: `gemini-3.5-flash`
- **Identifier:** `gemini-3.5-flash`
- **Provider:** Google DeepMind / Google AI Studio
- **API Endpoint:** `v1beta`
- **Status:** **ACTIVE & OPERATIONAL** (Independently verified in runtime)
- **Primary Use Case:** Grounded RAG tutoring, contextual explanations, citation synthesis, and placement feedback.
- **Context Window:** Up to 1,000,000 tokens
- **Output Limits:** Default 2,048 tokens (configurable up to 8,192)

### 1.2 Deprecated & Problematic Models (Audited Findings)
- **`gemini-2.5-flash`:** **DEPRECATED / 404 NOT FOUND**. Google AI Studio returns:
  ```json
  {"error": {"code": 404, "message": "This model models/gemini-2.5-flash is no longer available to new users."}}
  ```
  *Remediation:* Hardcoded defaults in `knowledge_service.py` referencing `gemini-2.5-flash` are replaced with `gemini-3.5-flash`.
- **`gemini-3.8-flash`:** **503 SERVICE UNAVAILABLE** (Transient High Demand). Google AI Studio currently reports temporary spikes in demand. Kept as secondary fallback only after `gemini-3.5-flash`.

---

# 2. RUNTIME HYPERPARAMETERS

| Parameter | Default Value | Environment Variable | Purpose / Justification |
| :--- | :--- | :--- | :--- |
| **Temperature** | `0.2` | `GEMINI_TEMPERATURE` | Low temperature ensures deterministic, factual, evidence-grounded answers and minimizes hallucinations. |
| **Max Output Tokens** | `2048` | `GEMINI_MAX_OUTPUT_TOKENS` | Sufficient for detailed pedagogical explanations while bounding API compute cost. |
| **Top P** | `0.95` | `GEMINI_TOP_P` | Nucleus sampling for diverse yet coherent lexical phrasing. |
| **Top K** | `40` | `GEMINI_TOP_K` | Standard token filtering window. |
| **Request Timeout** | `30.0s` | `GEMINI_TIMEOUT_SECONDS` | Prevents hanging client connections during network stalls. |
| **Max Retry Attempts** | `4` | `GEMINI_MAX_RETRIES` | Bounded retries with exponential backoff. |
| **Initial Retry Delay**| `2.0s` | `GEMINI_RETRY_DELAY` | Base backoff multiplier. |
| **Backoff Multiplier** | `2.0` | `GEMINI_BACKOFF_FACTOR` | Doubles delay on each retry (2s → 4s → 8s → 16s). |

---

# 3. EMBEDDING ENGINES SPECIFICATIONS

### 3.1 Cloud Embedding Engine: `gemini-embedding-2`
- **Model String:** `gemini-embedding-2`
- **Provider:** Google DeepMind / Google GenAI SDK (`google.genai`)
- **Dimension:** 3,072
- **Task Types:** `RETRIEVAL_DOCUMENT` (for indexing), `RETRIEVAL_QUERY` (for runtime questions)
- **Free-Tier Limits:** 15 RPM, 1,000 requests/day per project

### 3.2 Local Offline Embedding Engine: `all-MiniLM-L6-v2`
- **Model String:** `all-MiniLM-L6-v2`
- **Runtime:** ONNX Runtime (CPU)
- **Dimension:** 384
- **Memory Footprint:** ~79.3 MB ONNX model file, ~180 MB active RAM
- **Hardware Acceleration:** Native AVX2/AVX-512 SIMD CPU vectorization
- **Rate & Quota Limits:** **NONE (Unlimited offline usage)**

---

# 4. ENVIRONMENT VARIABLE SCHEMA (`.env` / `.env.local`)

```bash
# -------------------------------------------------------------
# ZIM WEB AI & MODEL CONFIGURATION
# -------------------------------------------------------------

# Google Gemini API Authentication
GEMINI_API_KEY="AIzaSy..."          # Primary API Key
GOOGLE_API_KEY=""                   # Secondary / Fallback API Key

# Gemini Generation Configuration
GEMINI_GENERATION_MODEL="gemini-3.5-flash"
GEMINI_TEMPERATURE=0.2
GEMINI_MAX_OUTPUT_TOKENS=2048
GEMINI_TIMEOUT_SECONDS=30.0
GEMINI_MAX_RETRIES=4

# ChromaDB Vector Database Configuration
CHROMA_PERSIST_DIR="data/chroma"
CHROMA_COLLECTION="auto"            # "auto" | "zimweb_ielts_knowledge_v2" | "zimweb_ielts_knowledge_local"

# Embedding Models
GEMINI_EMBEDDING_MODEL="gemini-embedding-2"
LOCAL_EMBEDDING_MODEL="all-MiniLM-L6-v2"
```

---

# 5. ERROR CLASSIFICATION & RESILIENCE RULES

| Error Code / Type | Trigger Scenario | System Reaction |
| :--- | :--- | :--- |
| **429 RESOURCE_EXHAUSTED** | Daily embedding limit (1,000 req/day) reached | **Seamless Local Fallback:** Redirects query embedding to ONNX `all-MiniLM-L6-v2` against `zimweb_ielts_knowledge_local`. |
| **429 RATE_LIMIT_EXCEEDED** | Burst rate exceeds 15 RPM | **Exponential Backoff:** Sleeps with jittered backoff ($2.0s \times 2^n$) up to 4 attempts. |
| **404 NOT_FOUND** | Deprecated model requested | **Model Fallback:** Automatically switches to registered active model (`gemini-3.5-flash`). |
| **503 SERVICE_UNAVAILABLE**| Google server load spike | Retries with backoff; if persistent, returns safe grounded error message without crashing. |
| **NO_RELEVANT_CONTEXT** | Query distance > threshold | **Explicit Abstention:** Returns `"Không có đủ bằng chứng trong tài liệu để trả lời câu hỏi này."` |

---

*Authored for Mission 3 — Gemini Integration, Hybrid RAG & IELTS Knowledge Intelligence.*
