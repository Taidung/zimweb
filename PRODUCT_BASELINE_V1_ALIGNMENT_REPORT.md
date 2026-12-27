# ZIM WEB — PRODUCT BASELINE V1.0 ENGINEERING ALIGNMENT & GAP ANALYSIS REPORT

**Project:** ZIM WEB  
**Workspace:** `D:\quang_nguyen_ptit\zimwweb`  
**Target Database:** Supabase Cloud (`nyljdgkmmfuthfioyscx`, PostgreSQL 17.12 GA, Singapore `ap-southeast-1`)  
**Product Specification:** Product Requirements Baseline V1.0 & Business Workflows V1.0  
**Audit Date:** 2026-11-23  
**Auditor / Engineering Agent:** Antigravity (Google DeepMind)  
**System Architect:** ChatGPT  
**Product Owner:** User  

---

## EXECUTIVE SUMMARY

This report establishes the definitive engineering baseline and gap analysis between the authoritative **Product Requirements Baseline V1.0** (and **Business Workflows V1.0**) and the currently deployed system across source code, database catalogs, AI pipelines, and test suites.

### Key Audit Conclusions:
1. **Core Database Foundation (`VERIFIED`):** All 41 application tables required for the V1.0 product lifecycle are successfully deployed to Supabase Cloud PostgreSQL 17.12, with Row Level Security (RLS) active on 41/41 tables (100%), 73 verified security policies, 9 SECURITY DEFINER functions, 13 performance indexes, and 1 security trigger.
2. **Storage Security Architecture (`VERIFIED`):** All 4 required storage buckets (`lesson-resources`, `speaking-audio`, `student-submissions`, `user-avatars`) are deployed with strict UID folder scoping. Critical academic integrity rule is verified: students cannot delete exam submissions or audio once uploaded.
3. **AI Knowledge Engine (`VERIFIED`):** ChromaDB hybrid RAG is operational with 1,061 chunk vectors (384d ONNX) and Gemini 3.5 Flash generation. Grounded citations with page traceability and adversarial refusal on out-of-corpus queries are 100% verified.
4. **Primary Architectural Gaps Identified:**
   - **Initial Curriculum Realignment (`NOT IMPLEMENTED`):** Current database contains seed fixture for "IELTS Masterclass 6.5–7.5". It must be seeded with the official V1.0 course **IELTS 5.5–6.5** (Modules A to F, 12 weeks, 4 skills).
   - **Diagnostic Placement Engine (`PLANNED`):** End-to-end multi-skill placement test orchestration (WF-02) and initial band diagnostic logic.
   - **Grounded AI Consultation Engine (`PLANNED`):** 5-turn diagnostic consultation session (WF-03) proposing initial learning strategies.
   - **5-Level Dynamic Roadmap Engine (`PLANNED`):** Roadmap generation (Course -> Phase -> Week -> Day -> Lesson) with version tracking and teacher override mechanisms (WF-04).
   - **Longitudinal Mistake Vault Service (`PARTIALLY VERIFIED`):** Table `mistake_vault` exists in PostgreSQL; automated ingestion, recurrence tracking, and targeted remedial drill generation (WF-09) require service layer implementation.
   - **Frontend UI Scaffold (`PLANNED`):** Next.js 15+ App Router application scaffold (Mission 6) awaiting owner authorization.

---

## 1. PRODUCT BASELINE V1.0 ARCHITECTURAL MODEL

The ZIM WEB platform operates on an **AI + Teacher Hybrid Learning Model** organized around a continuous 9-stage adaptive cycle:

```
[1. ASSESS] -> [2. UNDERSTAND] -> [3. CONSULT] -> [4. PLAN] -> [5. LEARN]
      ^                                                             |
      |                                                             v
[9. REASSESS] <- [8. ADAPT] <- [7. EVALUATE] <- [6. PRACTICE] <-----+
```

### The Three Core Product Questions & System Answers:
1. **"Tôi đang ở đâu?" (Where am I right now?):** Answered by Multi-Skill Diagnostic Placement Assessment (WF-02), Longitudinal Mistake Vault (WF-09), and Skill Mastery Matrix.
2. **"Tôi cần đi đâu và đi như thế nào?" (Where should I go and how do I get there?):** Answered by Grounded AI Consultation (WF-03) and the Dynamic 5-Level Roadmap (WF-04).
3. **"Hôm nay tôi cần học gì để tiến bộ nhanh nhất?" (What should I study today for maximum progress?):** Answered by the Daily Adaptive Learning Session (WF-06), AI Tutor (WF-07), and Targeted Mistake Drills.

---

## 2. THE 7 SPECIALIZED AI ENGINES — READINESS AUDIT

| Engine ID | Name | Core Responsibilities | Current Implementation State | Classification | Next Engineering Steps |
| :--- | :--- | :--- | :--- | :---: | :--- |
| **ENG-01** | **Assessment Engine** | 4-skill diagnostic scoring, Writing 4 rubrics, Speaking band prediction, Reading/Listening distractor analysis. | Writing evaluator (4 criteria) & Speaking evaluator implemented in `tutor_service.py`. Question explainer with distractor analysis verified. | **`PARTIALLY VERIFIED`** | Add Reading/Listening automatic score calculation and multi-skill diagnostic placement test aggregator. |
| **ENG-02** | **Consultation Engine** | Synthesizes diagnostic test data, identifies root weaknesses, conducts 5-turn student dialogue, proposes strategy. | Basic skill gap calculation in `recommendation_service.py`. Standalone consultation conversational state machine not yet built. | **`PLANNED`** | Implement `consultation_service.py` orchestrating multi-turn diagnostic interview and strategy proposal. |
| **ENG-03** | **Roadmap Engine** | Generates dynamic 5-level roadmap (Course -> Phase -> Week -> Day -> Lesson); maintains version history. | Linear lesson progression in `learning_service.py`; basic recommendation heuristic in `recommendation_service.py`. | **`PLANNED`** | Build versioned 5-level roadmap generator with teacher review and override hooks (`roadmap_service.py`). |
| **ENG-04** | **AI Tutor Engine** | Real-time multi-turn pedagogical chat grounded in 6 ZIM PDFs, Socratic questioning, explicit citations. | Fully implemented in `tutor_service.py` and `knowledge_service.py`. 1,061 ChromaDB chunks, 100% citation precision. | **`VERIFIED`** | Expand prompt guidelines for IELTS 5.5–6.5 foundation recovery and scaffolded hints. |
| **ENG-05** | **Test Generation Engine** | Generates personalized practice drills, adaptive quizzes, and diagnostic test forms matching CEFR/Band. | Schema tables (`question_banks`, `questions`, `question_options`) deployed in PostgreSQL. Automated test assembly logic pending. | **`PLANNED`** | Implement dynamic test assembly matching difficulty levels and mistake vault weak points. |
| **ENG-06** | **Adaptive Learning Engine** | Continuously evaluates progress, triggers roadmap micro-adjustments, schedules spaced repetition reviews. | Progress tracking in `learning_service.py`. Dynamic roadmap restructuring rules pending. | **`PLANNED`** | Implement rule engine triggering roadmap adaptation on consecutive low scores or milestone mastery. |
| **ENG-07** | **AI Quality Evaluation Engine** | Benchmarks AI scoring against human IELTS examiners, monitors citation hallucination, tracks drift. | Automated test suite with 64 pytest items; citation validation function in `knowledge_service.py`; `ai_evaluations` table. | **`PARTIALLY VERIFIED`** | Build periodic automated golden-dataset benchmark runner and hallucination metric reporter. |

---

## 3. 20 BUSINESS WORKFLOWS (WF-01 TO WF-20) IMPLEMENTATION MATRIX

| Workflow ID | Workflow Name | DB Schema Support | API Service Support | Frontend UI Support | Status |
| :--- | :--- | :---: | :---: | :---: | :---: |
| **WF-01** | Student Onboarding & Goal Setting | `VERIFIED` (`profiles`, `student_profiles`) | `VERIFIED` (`/api/v1/auth`, `/api/v1/learning/profile/goals`) | `PLANNED` | **`PARTIALLY VERIFIED`** |
| **WF-02** | Multi-Skill Diagnostic Placement | `VERIFIED` (`diagnostic_tests`, `test_sessions`) | `PLANNED` (Needs 4-skill test runner) | `PLANNED` | **`PLANNED`** |
| **WF-03** | Grounded AI Learning Consultation | `VERIFIED` (`ai_conversations`, `ai_usage_logs`) | `PLANNED` (Needs consultation flow) | `PLANNED` | **`PLANNED`** |
| **WF-04** | Dynamic 5-Level Roadmap Generation | `VERIFIED` (`learning_paths`, `learning_path_items`) | `PLANNED` (Needs versioned generator) | `PLANNED` | **`PLANNED`** |
| **WF-05** | Teacher Roadmap Review & Approval | `VERIFIED` (`learning_paths.teacher_approval_status`) | `PARTIALLY VERIFIED` (`learning_service.py`) | `PLANNED` | **`PARTIALLY VERIFIED`** |
| **WF-06** | Daily Adaptive Learning Session | `VERIFIED` (`lessons`, `lesson_progress`) | `VERIFIED` (`/api/v1/learning/lessons/{id}/progress`) | `PLANNED` | **`PARTIALLY VERIFIED`** |
| **WF-07** | Grounded In-Lesson AI Tutoring | `VERIFIED` (`ai_conversations`, `ai_usage_logs`) | `VERIFIED` (`/api/v1/tutor/chat`) | `PLANNED` | **`VERIFIED` (API)** |
| **WF-08** | Writing & Speaking Homework Submission | `VERIFIED` (`assignments`, `submissions`, Storage) | `VERIFIED` (`/api/v1/learning/submissions`) | `PLANNED` | **`PARTIALLY VERIFIED`** |
| **WF-09** | Longitudinal Mistake Vault & Drills | `VERIFIED` (`mistake_vault`) | `PLANNED` (Needs vault ingestion & drill gen) | `PLANNED` | **`PLANNED`** |
| **WF-10** | Periodic Mock Test & Full Simulation | `VERIFIED` (`test_sessions`, `test_submissions`) | `PLANNED` (Needs timed exam controller) | `PLANNED` | **`PLANNED`** |
| **WF-11** | Teacher Cohort Monitoring & Early Warning | `VERIFIED` (`classes`, `class_enrollments`) | `PARTIALLY VERIFIED` (`/api/v1/learning/classes`) | `PLANNED` | **`PARTIALLY VERIFIED`** |
| **WF-12** | Teacher Assignment Grading & Human Override | `VERIFIED` (`teacher_feedback`, `submissions`) | `VERIFIED` (`/api/v1/learning/submissions/{id}/feedback`)| `PLANNED` | **`PARTIALLY VERIFIED`** |
| **WF-13** | Teacher In-Class Activity Orchestration | `VERIFIED` (`class_schedules`, `announcements`) | `PARTIALLY VERIFIED` (`learning_service.py`) | `PLANNED` | **`PARTIALLY VERIFIED`** |
| **WF-14** | Admin Curriculum Authoring & Management | `VERIFIED` (`courses`, `course_modules`, `lessons`) | `PARTIALLY VERIFIED` (CRUD endpoints) | `PLANNED` | **`PARTIALLY VERIFIED`** |
| **WF-15** | Admin AI Prompt & Evaluation Governance | `VERIFIED` (`ai_prompt_templates`, `ai_evaluations`) | `PARTIALLY VERIFIED` (`models.py`, `tutor_service.py`)| `PLANNED` | **`PARTIALLY VERIFIED`** |
| **WF-16** | Admin User, Role & Access Administration | `VERIFIED` (`profiles`, `audit_logs`, DB trigger) | `VERIFIED` (`auth_service.py`, trigger) | `PLANNED` | **`VERIFIED` (Backend)** |
| **WF-17** | System Telemetry, Cost & Audit Monitoring | `VERIFIED` (`ai_usage_logs`, `audit_logs`) | `VERIFIED` (`log_ai_operation` to PostgreSQL) | `PLANNED` | **`VERIFIED` (Backend)** |
| **WF-18** | Automated Roadmap Re-planning & Adaptation | `VERIFIED` (`learning_paths`, `study_milestones`) | `PLANNED` (Needs adaptive recalculation) | `PLANNED` | **`PLANNED`** |
| **WF-19** | Student Self-Reflection & Study Log | `VERIFIED` (`student_analytics_snapshots`) | `PLANNED` (Needs reflection endpoint) | `PLANNED` | **`PLANNED`** |
| **WF-20** | Parent / Sponsor Progress Reporting | `VERIFIED` (`profiles` role 'parent') | `PLANNED` (Needs read-only digest) | `PLANNED` | **`PLANNED`** |

---

## 4. DATABASE SCHEMA MAPPING (41 DEPLOYED TABLES)

All 41 tables deployed on Supabase Cloud PostgreSQL 17.12 (`nyljdgkmmfuthfioyscx`) map directly to the domain entities defined in Product Baseline V1.0:

```mermaid
erDiagram
    PROFILES ||--o{ STUDENT_PROFILES : "1-to-1 extension"
    PROFILES ||--o{ TEACHER_PROFILES : "1-to-1 extension"
    PROFILES ||--o{ CLASS_ENROLLMENTS : "enrolls in"
    CLASSES ||--o{ CLASS_ENROLLMENTS : "contains"
    COURSES ||--o{ COURSE_MODULES : "divided into"
    COURSE_MODULES ||--o{ LESSONS : "contains"
    LESSONS ||--o{ LESSON_PROGRESS : "tracked by"
    STUDENT_PROFILES ||--o{ LEARNING_PATHS : "owns"
    LEARNING_PATHS ||--o{ LEARNING_PATH_ITEMS : "composed of"
    STUDENT_PROFILES ||--o{ MISTAKE_VAULT : "records errors"
    ASSIGNMENTS ||--o{ SUBMISSIONS : "submitted to"
    SUBMISSIONS ||--o{ SUBMISSION_EVALUATIONS : "AI evaluated"
    SUBMISSIONS ||--o{ TEACHER_FEEDBACK : "teacher graded"
    PROFILES ||--o{ AI_USAGE_LOGS : "telemetry tracked"
```

### Table Domain Classification:
1. **Identity, Auth & Access Control (4 tables):** `profiles`, `student_profiles`, `teacher_profiles`, `audit_logs`.
2. **Curriculum, Courseware & Content Structure (6 tables):** `courses`, `course_modules`, `lessons`, `curriculum_nodes`, `lesson_resources`, `learning_paths`.
3. **Personalized Learning Paths & Tracking (4 tables):** `learning_path_items`, `lesson_progress`, `student_study_plans`, `study_milestones`.
4. **Assessment & Question Bank Management (7 tables):** `question_banks`, `questions`, `question_options`, `diagnostic_tests`, `test_sessions`, `test_submissions`, `test_item_responses`.
5. **Classroom, Assignments & Evaluation (4 tables):** `assignments`, `submissions`, `submission_evaluations`, `teacher_feedback`.
6. **Adaptive Error Tracking & Analytics (3 tables):** `mistake_vault`, `student_analytics_snapshots`, `skill_mastery_matrix`.
7. **AI Tutoring, Governance & Telemetry (6 tables):** `ai_usage_logs`, `ai_conversations`, `ai_conversation_messages`, `ai_evaluations`, `ai_prompt_templates`, `ai_audit_logs`.
8. **Class Cohort & Community (4 tables):** `classes`, `class_enrollments`, `class_schedules`, `announcements`.
9. **Storage Tracking & Media Asset Registry (3 tables):** `storage_tracking`, `media_assets`, `document_chunks`.

---

## 5. INITIAL COURSE: IELTS 5.5–6.5 SPECIFICATION & MIGRATION PLAN

Product Baseline V1.0 mandates the initial launch curriculum to be **IELTS 5.5–6.5** (Comprehensive 4 Skills, 12 Weeks).

### Course Structure:
- **Course Code:** `CRS-IELTS-55-65`
- **Target Band Progression:** 5.5 -> 6.5 (Listening: 6.5, Reading: 6.5, Writing: 6.0, Speaking: 6.0)
- **Module Structure:**
  - **Module A: Foundation & Diagnostic Recovery** (Grammar accuracy, complex sentences, pronunciation diagnostics).
  - **Module B: Listening Development** (Section 1–4 strategies, distraction trap recognition, number/spelling precision).
  - **Module C: Reading Development** (Skimming/scanning, True/False/Not Given, Heading Matching, academic vocabulary).
  - **Module D: Writing Development** (Task 1 data trend reporting, Task 2 four-paragraph essay architecture, coherence & cohesion).
  - **Module E: Speaking Development** (Part 1 fluency, Part 2 cue-card storytelling, Part 3 analytical discussion).
  - **Module F: Integrated IELTS Practice** (Full mock tests, time management, mistake vault remediation).

### Curriculum Seed Migration Plan (`TSK-007`):
A new migration / seeding script will register `CRS-IELTS-55-65` and its 6 modules in Supabase PostgreSQL while maintaining existing test fixtures.

---

## 6. 15-STEP EDUCATIONAL PDF TRANSFORMATION PIPELINE AUDIT

Product Baseline V1.0 defines a 15-step pipeline for transforming raw IELTS PDF textbooks into structured vector knowledge.

| Step | Pipeline Stage | Current Implementation | Status |
| :--- | :--- | :--- | :---: |
| 1 | Ingestion & Integrity Verification | `ingest_pdf.py` with SHA-256 integrity checksums. | **`VERIFIED`** |
| 2 | Text & Layout Extraction | PyMuPDF extraction with table and multi-column awareness. | **`VERIFIED`** |
| 3 | Structural Hierarchy Extraction | Title, Chapter, Section, Sub-section detection. | **`VERIFIED`** |
| 4 | Pedagogical Cleaning | Header/footer removal, OCR ligature cleanup. | **`VERIFIED`** |
| 5 | Semantic IELTS Chunking | Chunking by pedagogical unit (200–500 tokens). | **`VERIFIED`** |
| 6 | IELTS Metadata Tagging | 10 of 15 mandatory tags implemented. | **`PARTIALLY VERIFIED`** |
| 7 | Dense Vector Embedding | ONNX `all-MiniLM-L6-v2` (384d) + Gemini (3072d). | **`VERIFIED`** |
| 8 | Sparse Inverted Indexing | BM25 tokenized index for keyword retrieval. | **`VERIFIED`** |
| 9 | ChromaDB Ingestion | 1,061 chunks stored in persistent ChromaDB. | **`VERIFIED`** |
| 10 | Hybrid RRF Search | Reciprocal Rank Fusion ($k=60$) combining dense + sparse. | **`VERIFIED`** |
| 11 | Multi-Tier Cache | In-memory query hash cache with TTL. | **`VERIFIED`** |
| 12 | Retrieval Benchmarking | Precision@K, Recall@K, MRR evaluated in Mission 3.1. | **`VERIFIED`** |
| 13 | Citation Verification | Strict regex `[Book, Section, Page]` matching against retrieved context. | **`VERIFIED`** |
| 14 | Pedagogical Anomaly Detection | Automated audit for truncated exercises or orphan answers. | **`PARTIALLY VERIFIED`** |
| 15 | Vector Index Versioning | Version metadata attached to collection manifest. | **`VERIFIED`** |

---

## 7. PRIORITIZED ENGINEERING IMPLEMENTATION ROADMAP

Based on the gap analysis, the remaining engineering backlog is organized into sequential phases:

```mermaid
flowchart TD
    subgraph Phase 1: Completed Baseline
        M0[Mission 0: Project Brain] --> M51[Mission 5.1: Cloud Backend & RAG]
        M51 --> M52[Product Baseline V1.0 Alignment]
    end

    subgraph Phase 2: Core Academic & Adaptive Engines
        M52 --> TSK07[TSK-007: IELTS 5.5-6.5 Curriculum Seeding]
        TSK07 --> TSK08[TSK-008: 15-Tag PDF Metadata Enrichment]
        TSK07 --> TSK09[TSK-009: Diagnostic Placement Engine WF-02]
        TSK09 --> TSK10[TSK-010: AI Consultation Engine WF-03]
        TSK10 --> TSK11[TSK-011: Dynamic 5-Level Roadmap Engine WF-04]
        TSK11 --> TSK12[TSK-012: Longitudinal Mistake Vault Service WF-09]
    end

    subgraph Phase 3: Frontend UI Portal
        TSK11 --> TSK14[TSK-014: Next.js 15+ App Router Project Scaffold]
        TSK14 --> TSK15[TSK-015: Student Portal Core Views]
        TSK14 --> TSK16[TSK-016: Teacher Cohort & Grading Console]
        TSK14 --> TSK17[TSK-017: Admin Curriculum & AI Telemetry Dashboard]
    end
```

---

## 8. SAFETY & AUTONOMY COMPLIANCE CHECK

All planned actions strictly adhere to [`AUTONOMY_POLICY.md`](file:///d:/quang_nguyen_ptit/zimwweb/AUTONOMY_POLICY.md):
- **Database Migrations:** No destructive SQL (`DROP TABLE`, `TRUNCATE`). All new migrations will be non-destructive schema additions or idempotent seeds.
- **RLS Policies:** 41/41 RLS policies remain strictly active. No policy will be disabled.
- **Secrets:** Zero API keys, passwords, or secrets are exposed or logged.
- **Approval Gates:** Frontend scaffolding (`TSK-014`) and subsequent major architectural phases remain gated on Product Owner review.
