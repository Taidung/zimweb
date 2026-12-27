# ZIM WEB — RAG API CONTRACT SPECIFICATION
## STRONGLY-TYPED INTERFACES, DATA SCHEMAS & SERVICE PROTOCOLS

**System:** ZIM WEB AI Knowledge Service  
**Module:** RAG Public API & Service Contract  
**Status:** IMPLEMENTED & OPERATIONAL  
**Version:** 3.0  
**Updated:** 2026-11-23  

---

# 1. API DESIGN PRINCIPLES

1. **Strict Type Safety:** All service interfaces and HTTP endpoints use Pydantic v2 schemas with field-level constraints and validation.
2. **Provenance Transparency:** Every response returns full provenance: source filenames, physical page numbers, chunk identifiers, similarity distances, and routing telemetry.
3. **Zero Secret Leakage:** Under no circumstances are API keys, provider credentials, internal paths, or unhandled tracebacks exposed to the client.
4. **Deterministic Abstention:** When knowledge retrieval cannot supply verified facts, the API returns a structured abstention status (`status: "VERIFIED"`, `is_grounded: true`, `abstention: true`) rather than generating ungrounded prose.

---

# 2. CORE SERVICE METHODS (PYTHON INTERFACE)

The core module `services/ai_knowledge/knowledge_service.py` provides the following foundational methods:

### 2.1 `retrieve(query: str, skill: Optional[str] = None, collection: str = "auto", top_k: int = 5, similarity_threshold: float = 0.85) -> RetrievalResponse`
Retrieves semantically relevant IELTS knowledge chunks using the active collection or specified collection.

### 2.2 `ask(question: str, skill: Optional[str] = None, collection: str = "auto", profile_context: Optional[dict] = None) -> AskResponse`
Executes end-to-end RAG: retrieves relevant chunks, constructs prompt context, prompts Gemini 3.5 Flash, programmatically validates citations, and evaluates grounding.

### 2.3 `get_sources(retrieval_response: dict) -> list[SourceItem]`
Extracts deduplicated, formatted source citations and excerpts from a retrieval payload.

### 2.4 `validate_citations(answer: str, sources: list[dict]) -> CitationValidationResult`
Scans text for document and page citations, cross-referencing them against actual retrieved chunks to verify authenticity and identify hallucinations.

### 2.5 `evaluate_answer(question: str, answer: str, sources: list[dict]) -> AnswerEvaluation`
Evaluates answer grounding, citation density, relevance, and factual consistency.

---

# 3. SCHEMA DEFINITIONS (DATA TRANSFER OBJECTS)

### 3.1 Retrieval DTOs
```python
from pydantic import BaseModel, Field
from typing import Optional, List, Dict, Any

class RetrievalFilter(BaseModel):
    skill: Optional[str] = Field(default=None, description="Target IELTS skill filter")
    topic: Optional[str] = Field(default=None, description="Topic or section filter")
    difficulty: Optional[str] = Field(default=None, description="CEFR difficulty (A1-C2)")
    target_band: Optional[str] = Field(default=None, description="Target IELTS band")
    document_id: Optional[str] = Field(default=None, description="Filter by document ID")
    page: Optional[int] = Field(default=None, ge=1, description="Exact physical page filter")

class RetrievalRequest(BaseModel):
    query: str = Field(min_length=1, max_length=4000, description="IELTS inquiry or topic")
    filters: Optional[RetrievalFilter] = Field(default=None)
    collection: str = Field(default="auto", description="'auto' | 'zimweb_ielts_knowledge_v2' | 'zimweb_ielts_knowledge_local'")
    top_k: int = Field(default=5, ge=1, le=20)
    similarity_threshold: float = Field(default=0.85, ge=0.0, le=2.0)

class SourceChunk(BaseModel):
    chunk_id: str
    document_id: str
    filename: str
    page_start: int
    page_end: int
    section_title: str
    skill: str
    skills: List[str]
    distance: float
    source_text: str

class RetrievalResponse(BaseModel):
    status: str = Field(description="'VERIFIED' | 'BLOCKED' | 'EMPTY'")
    query: str
    detected_skill: str
    detected_confidence: float
    collection_used: str
    embedding_provider: str
    embedding_model: str
    total_results: int
    results: List[SourceChunk]
    router_telemetry: Dict[str, Any]
```

### 3.2 Grounded Answer DTOs
```python
class AskRequest(BaseModel):
    question: str = Field(min_length=1, max_length=4000)
    skill: Optional[str] = Field(default=None)
    collection: str = Field(default="auto")
    profile_context: Optional[Dict[str, Any]] = Field(default=None)

class CitationItem(BaseModel):
    filename: str
    page: int
    status: str = Field(description="'VERIFIED' | 'HALLUCINATED'")

class CitationReport(BaseModel):
    verified_citations: List[CitationItem]
    hallucinated_citations: List[Dict[str, Any]]
    uncited_retrievals: List[Dict[str, Any]]
    citation_precision: float
    is_grounded: bool

class AskResponse(BaseModel):
    status: str = Field(description="'VERIFIED' | 'BLOCKED' | 'ERROR'")
    answer: Optional[str]
    detected_skill: str
    detected_confidence: float
    is_grounded: bool
    is_abstention: bool
    citations: CitationReport
    sources: List[SourceChunk]
    model_identifier: str
    collection_used: str
    latency_ms: float
    router_telemetry: Dict[str, Any]
```

---

# 4. HTTP FASTAPI ENDPOINTS

The FastAPI service exposes these contracts over HTTP:

| HTTP Method | Endpoint | Request Body | Response Body | Description |
| :--- | :--- | :--- | :--- | :--- |
| `POST` | `/knowledge/retrieve` | `RetrievalRequest` | `RetrievalResponse` | Semantic search against IELTS corpus |
| `POST` | `/knowledge/ask` | `AskRequest` | `AskResponse` | End-to-end grounded RAG tutoring |
| `POST` | `/knowledge/validate-citations` | `CitationValidationRequest` | `CitationReport` | Programmatic citation authenticity verification |
| `GET` | `/knowledge/health` | None | `HealthStatus` | Vector DB & embedding engines health check |

---

*Authored for Mission 3 — Gemini Integration, Hybrid RAG & IELTS Knowledge Intelligence.*
