# SYSTEM ARCHITECTURE — ZIM WEB

**Project:** ZIM WEB  
**Type:** AI-Powered IELTS Personalized Learning Platform  
**Target:** IELTS Academic & General Training (Listening, Reading, Writing, Speaking)  
**Author:** Lead Software Architect  
**Date:** 2026-11-22  

---

## 1. ARCHITECTURAL OVERVIEW

ZIM WEB is designed as a hybrid SSR/SPA web platform backed by Supabase PostgreSQL for persistent state and a dedicated Python FastAPI service for AI knowledge retrieval and specialized IELTS tutoring agents.

```mermaid
flowchart TD
    subgraph ClientLayer["Frontend Layer (Next.js 14/15 App Router)"]
        SP["Student Portal (/student)"]
        TP["Teacher Portal (/teacher)"]
        AP["Admin Portal (/admin)"]
        PUB["Public Catalog & Preserved Library"]
    end

    subgraph AuthSecurity["Security & Edge"]
        SBA["Supabase Auth (JWT & Session Cookies)"]
        RLS["PostgreSQL Row Level Security (RLS)"]
    end

    subgraph ApplicationServices["Backend & AI Services"]
        direction TB
        F莊["FastAPI AI Service (:8000)"]
        RAG["RAG Retrieval Engine"]
        TUTOR["AI Personal Tutor Engine"]
        AGENTS["Specialized IELTS Skill Agents\n(Listening, Reading, Writing, Speaking)"]
        REC["Personalization & Recommendation Engine"]
    end

    subgraph DataPersistence["Persistence Tier"]
        PG[("Supabase PostgreSQL\n(Profiles, Courses, Submissions, Assessments)")]
        SBS[("Supabase Storage\n(Preserved PDFs & Student Audio/Essay Uploads)")]
        CHROMA[("ChromaDB Persistent Store\n(909+ IELTS Knowledge Vectors)")]
    end

    subgraph ExternalAI["External AI Provider"]
        GEM_GEN["Google Gemini API (gemini-3.8-flash)"]
        GEM_EMB["Gemini Embedding (gemini-embedding-001 / Local Fallback)"]
    end

    ClientLayer --> SBA
    ClientLayer --> PG
    ClientLayer --> F莊
    F莊 --> RAG
    RAG --> CHROMA
    RAG --> GEM_EMB
    F莊 --> TUTOR
    F莊 --> AGENTS
    F莊 --> REC
    TUTOR --> GEM_GEN
    AGENTS --> GEM_GEN
    PG --> RLS
```

---

## 2. TECHNOLOGY STACK

| Component | Selected Technology | Rationale |
|---|---|---|
| **Frontend Framework** | **Next.js (App Router, TypeScript)** | Server Components for public catalog; React client components for interactive exercises & real-time chat; tight Supabase Auth SSR integration. |
| **Styling & UI** | **Tailwind CSS + Headless UI / Lucide Icons** | High-performance, accessible, responsive design aligned with ZIM academic aesthetics. |
| **Primary Database** | **Supabase PostgreSQL 15+** | Robust relational model, built-in Auth, Row Level Security (RLS), real-time updates. |
| **Object Storage** | **Supabase Storage** | Preserves original PDFs and stores student essay PDFs, voice recordings, and attachments. |
| **AI Knowledge Service** | **Python 3.13 + FastAPI** | Native integration with PyMuPDF, ChromaDB, and Google GenAI SDK; fast asynchronous endpoints. |
| **Vector Database** | **ChromaDB 1.5.9 (Embedded SQLite + HNSW)** | Zero-cost, lightweight local vector persistence on NVMe/SSD, high recall for 1,061 IELTS chunks. |
| **AI Models** | **Google Gemini (gemini-3.8-flash & gemini-embedding-001)** | Fast inference, grounded RAG answering, 3072-dimension semantic vectors. |

---

## 3. DOMAIN MODEL & DATABASE ENTITIES

The data model bridges curriculum delivery, student assessment, and AI assistance:

```mermaid
erDiagram
    PROFILES ||--o{ USER_ROLES : has
    PROFILES ||--o| STUDENT_PROFILES : defines
    PROFILES ||--o{ TEACHER_CLASSES : teaches
    STUDENT_PROFILES ||--o{ ENROLLMENTS : takes
    COURSES ||--o{ LESSONS : contains
    CLASSES ||--o{ ENROLLMENTS : includes
    CLASSES ||--o{ ASSIGNMENTS : assigns
    ASSIGNMENTS ||--o{ SUBMISSIONS : receives
    SUBMISSIONS ||--o{ AI_ASSESSMENTS : evaluates
    SUBMISSIONS ||--o{ TEACHER_FEEDBACK : grades
    STUDENT_PROFILES ||--o{ STUDENT_SKILL_PROGRESS : tracks
    STUDENT_PROFILES ||--o{ STUDENT_MISTAKES : logs
    STUDENT_PROFILES ||--o{ AI_CONVERSATIONS : chats
    AI_CONVERSATIONS ||--o{ AI_MESSAGES : sends
```

### Core Entity Definitions
1. **User Identity & Roles:** `profiles`, `user_roles` (`student`, `teacher`, `admin`).
2. **Academic Structure:** `courses`, `lessons`, `classes`, `class_members`, `enrollments`.
3. **Assessment & Workflows:** `assignments`, `submissions`, `teacher_feedback`, `ai_assessments`.
4. **Learning Intelligence:** `student_skill_levels`, `student_skill_progress`, `student_mistakes`, `learning_recommendations`.
5. **AI Interaction:** `ai_conversations`, `ai_messages`, `knowledge_documents`, `knowledge_ingestion_jobs`.

---

## 4. SPECIALIZED IELTS AGENT TOPOLOGY

```mermaid
flowchart LR
    subgraph Input["Learner Input & Context"]
        Prompt["Student Question / Essay / Audio Transcript"]
        Profile["Student Current Band & Historical Mistakes"]
    end

    subgraph Orchestrator["AI Orchestration Router"]
        Route{"Skill Classifier"}
    end

    subgraph SkillAgents["Specialized Skill Agents"]
        LA["Listening Agent\n(Distractor analysis, keyword paraphrasing)"]
        RA["Reading Agent\n(Passage evidence, True/False/Not Given)"]
        WA["Writing Agent\n(Task 1 & 2 4-criteria assessment & rubric breakdown)"]
        SA["Speaking Agent\n(Part 1-3 interactive simulation & fluency scoring)"]
        Tutor["Personal Tutor\n(General grounded Q&A with strict citations)"]
    end

    subgraph Grounding["RAG Retrieval Layer"]
        Chroma["ChromaDB Vector Retrieval\n(IELTS 8.5 Library Chunks)"]
    end

    subgraph Generation["Gemini Generation"]
        LLM["Gemini 3.8 Flash (temperature 0.2)"]
    end

    Prompt --> Route
    Profile --> Route
    Route --> LA
    Route --> RA
    Route --> WA
    Route --> SA
    Route --> Tutor
    SkillAgents <--> Chroma
    SkillAgents --> LLM
```

---

## 5. SECURITY & ROW LEVEL SECURITY (RLS) MATRIX

| Resource | Student Access | Teacher Access | Admin Access |
|---|---|---|---|
| `profiles` | Read own, Update own | Read assigned students, Update own | Full CRUD |
| `courses` & `lessons` | Read published courses | Read all, manage assigned lessons | Full CRUD |
| `classes` | Read enrolled classes | Manage assigned classes & rosters | Full CRUD |
| `submissions` | Create own, Read own | Read & grade assigned student submissions | Full CRUD |
| `ai_assessments` | Read own estimates (with disclaimer) | Read & override AI scores for assigned students | Full CRUD |
| `ai_conversations` | Read/Write own conversations | Read assigned student learning chats | Full CRUD |
| `knowledge_base` | Read-only search via RAG API | Read-only | Full CRUD, trigger ingestion |

---

*Architecture blueprint verified by Lead Software Architect. Mode: EVIDENCE-DRIVEN & DATA-PRESERVING.*
