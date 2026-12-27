# ZIM WEB — ARCHITECTURAL DECISION LOG (ADR)

**Project:** ZIM WEB  
**Format:** Architectural Decision Record (ADR)  
**Date:** 2026-11-23  

---

## ADR-001: Separation of Incompatible Vector Spaces
- **Date:** 2026-11-22
- **Status:** APPROVED & IMPLEMENTED
- **Context:** Both `gemini-embedding-001` (Chroma v1) and `gemini-embedding-2` (Chroma v2) generate 3,072-dimensional embeddings. However, they are trained on different representations and produce geometrically incompatible vector spaces.
- **Decision:** Strictly isolate collections. Prohibit querying `v1` with `v2` query vectors. Enforce collection validation via `validate_embedding_compatibility()`.
- **Consequence:** Eliminates corrupted cosine similarity scores and ensures clean retrieval.

---

## ADR-002: Dual-Tier RAG Architecture (Local ONNX + Cloud Gemini)
- **Date:** 2026-11-22
- **Status:** APPROVED & IMPLEMENTED
- **Context:** Relying solely on cloud embeddings introduces external latency, network fragility, and API rate limit risks.
- **Decision:** Deploy `zimweb_ielts_knowledge_local` using `all-MiniLM-L6-v2` (384 dimensions) with 100% corpus coverage (1,061 chunks) as the local CPU fallback. Use Reciprocal Rank Fusion (RRF) to combine dense candidates with BM25 keywords.
- **Consequence:** High-speed offline retrieval capability with zero network dependency when needed.

---

## ADR-003: Row Level Security (RLS) on 100% of Public Database Tables
- **Date:** 2026-11-22
- **Status:** APPROVED & IMPLEMENTED
- **Context:** Multi-tenant English learning platforms store sensitive student essays, grades, personal audio, and administrative records.
- **Decision:** Mandate `alter table <table> enable row level security;` on all 41 public tables. Create event trigger `auto_enable_rls_trigger` to automatically enable RLS on any future tables.
- **Consequence:** Eliminates accidental exposure of student submissions and guarantees multi-tenant isolation at the database engine level.

---

## ADR-004: PL/pgSQL Trigger Guard for Role Protection
- **Date:** 2026-11-23
- **Status:** APPROVED & IMPLEMENTED
- **Context:** A malicious user could exploit direct REST API access to insert a record into `public.user_roles` granting themselves the `admin` role.
- **Decision:** Implement `protect_privileged_role_assignment` BEFORE INSERT OR UPDATE trigger on `public.user_roles`. Abort transaction if `auth.uid() = user_id and new.role in ('teacher', 'admin')`.
- **Consequence:** Prevents self-escalation at the database engine level, independent of backend or API logic.

---

## ADR-005: Supabase Storage Folder-Path Scoping
- **Date:** 2026-11-23
- **Status:** APPROVED & IMPLEMENTED
- **Context:** Students upload homework files and speaking audio recordings.
- **Decision:** Organize storage objects by user ID in folder paths: `/<assignment_id>/<student_id>/<file>` for submissions, and `/<student_id>/<file>` for audio and avatars. Enforce RLS policies using `(storage.foldername(name))[N]`.
- **Consequence:** Guarantees that students cannot overwrite or tamper with peer student files.

---

## ADR-006: Lean Single-MCP Architecture
- **Date:** 2026-11-23
- **Status:** APPROVED & IMPLEMENTED
- **Context:** Proliferation of community MCP servers (filesystem, terminal, playwright) increases attack surface, token costs, and JSON-RPC latency.
- **Decision:** Retain only `supabase_mcp`. Use native Antigravity primitives for filesystem (`read_file`, `write_file`, `edit_file`), terminal (`run_command`), git, and browser automation.
- **Consequence:** Minimal context window bloat, maximal execution speed, and enhanced credential security.

---

## ADR-007: Product Baseline V1.0 Alignment & Continuous Adaptive Learning Architecture
- **Date:** 2026-11-23
- **Status:** APPROVED PRODUCT DIRECTION (CANONICAL BASELINE V1.0)
- **Context:** The Product Owner approved the definitive ZIM WEB Product Baseline V1.0, mandating an AI + Teacher Hybrid Learning model, an initial 4-skill course for IELTS 5.5–6.5 (Modules A through F), a continuous learning cycle (**Assess → Understand → Consult → Plan → Learn → Practice → Evaluate → Adapt → Reassess**), a 5-level versioned roadmap, and 7 specialized AI engines.
- **Decision:**
  1. Adopt `IELTS 5.5–6.5` as the authoritative initial course covering all four IELTS skills across Modules A to F.
  2. Structure the educational content pipeline to transform the 6 source IELTS PDFs into structured lessons with 15 mandatory metadata attributes.
  3. Decompose AI tutoring capabilities into 7 specialized engines (Assessment, Consultation, Roadmap, Tutor, Test Generation, Adaptive Learning, AI Quality Evaluation).
  4. Enforce mandatory multi-skill placement testing before personalized roadmap activation.
  5. Structure roadmaps across 5 discrete levels (Course, Phase, Week, Day, Lesson) with full version history and evidence traceability.
  6. Enforce strict teacher supervision boundaries where teacher actions never silently overwrite original AI evaluations.
- **Consequence:** Eliminates generic LMS patterns; provides a mathematically and pedagogically grounded adaptive IELTS learning system with auditable provenance.

---

## ADR-007: Academic Integrity in Speaking Pronunciation Assessment
- **Date:** 2026-11-23
- **Status:** APPROVED & IMPLEMENTED
- **Context:** Evaluating pronunciation requires acoustic phoneme alignment; LLM transcript evaluation cannot assess acoustic pronunciation.
- **Decision:** Mark Pronunciation as `NOT_ASSESSED` with an explicit notice to the student. Do not generate a fake or hallucinated pronunciation score.
- **Consequence:** Upholds pedagogical truthfulness and protects the platform from misleading students.

---

## ADR-008: Repository-Backed Autonomous Engineering Operating System
- **Date:** 2026-11-23
- **Status:** APPROVED & IMPLEMENTED (Mission 0)
- **Context:** Chat sessions are ephemeral; context resets between agent invocations.
- **Decision:** Reconstruct the complete project brain in repository markdown documents (`AGENTS.md`, `docs/`, `TASK_QUEUE.md`). Mandate startup ingestion and session handover protocols.
- **Consequence:** Transforms Antigravity from a prompt-by-prompt coding assistant into a persistent, self-directing engineering agent.

---

## ADR-009: Blueprint-Based Randomized Assessment Engine & Zero-Knowledge Question Security
- **Date:** 2026-11-23
- **Status:** APPROVED & IMPLEMENTED
- **Context:** The IELTS Quick Placement Test (30 minutes, 4 skills: Listening 6m, Reading 7m, Writing 9m, Speaking 8m) must not use a single fixed question set for all students, nor unrestricted random selection. Multiple students must receive distinct forms while preserving passage grouping, difficulty balance (1 Easy, 2 Medium, 1 Hard), and IELTS scoring parity. Crucially, answer keys and explanations must never leak to the client prior to final grading.
- **Decision:**
  1. **Blueprint Architecture (`assessment_blueprints`):** Formalize duration (30 mins), timing breakdown (6/7/9/8), content constraints, and scoring rules into versioned blueprints. In-progress student attempts freeze snapshot version and timing to prevent retroactive distortion.
  2. **Content Group Integrity:** Group-dependent questions (Listening audio section + 4 questions; Reading passage + 4 questions; Speaking Part 1, 2, 3 set) are selected and presented as unbreakable units, preserving context and coherence.
  3. **Option Scrambling & Mapping (`option_order_map`):** Multiple-choice options are shuffled deterministically per form seed; the backend records a bidirectional mapping so students see scrambled labels (A, B, C, D) while the engine accurately grades against the secret true key.
  4. **Zero-Knowledge Pre-Submission Sanitization:** Pre-submission API responses and frontend payloads are rigorously stripped of `answer_key`, `explanation`, and `option_order_map`. Explanations and answer comparisons unlock only after final submission.
  5. **Form Immutability:** Repeated requests by the same student during an active attempt return the identical form instance, preventing question dodging via page refresh or network disconnection.
  6. **Exposure Tracking (`student_question_exposures`):** Student attempts record seen questions. Subsequent form generations prioritize unexposed content groups.
  7. **Controlled Error on Insufficient Pool:** If available unexposed or active questions fail to satisfy blueprint rules, the engine raises `InsufficientQuestionPoolError` (status 422, error code `INSUFFICIENT_QUESTION_POOL`). Silent reduction or question fabrication is strictly prohibited.
  8. **Security Auditing (`admin_question_audit_logs`):** Any administrative inspection of secret answer keys or question deactivation writes an immutable audit record with timestamps and admin identity.
- **Consequence:** Ensures examination security, pedagogical parity, and anti-leak guarantees across all placement and diagnostic test cycles.

---

## ADR-010: Hybrid Learning Operations & Academic Intelligence Architecture
- **Date:** 2026-11-23
- **Status:** APPROVED & IMPLEMENTED (Product Baseline V1.2)
- **Context:** ZIM WEB requires evolution from disconnected dashboards into an integrated hybrid education platform connecting three systems: Teacher-Led Classroom (scheduled online classes, max 8 students, Zoom, attendance, resource center, post-lesson quizzes), Personal AI Classroom (24/7 on-demand 4-skill practice, exam-aware study plan with days remaining countdown), and Academic Intelligence (centralized learning analytics, AI preliminary rubric evaluations, and teacher instructional authority).
- **Decision:**
  1. **Strict Small-Class Cohort Capacity:** Capped at strictly max 8 active students per class. Roster limit is 9 total (8 students + 1 teacher). Attempted enrollments beyond 8 students are rejected server-side with `CLASS_CAPACITY_EXCEEDED` (status 400).
  2. **Timetable & Meeting Security:** Recurring class schedules are anchored in `Asia/Ho_Chi_Minh` (e.g. Mon, Wed, Fri 19:00–21:00). Zoom meeting credentials (ID, password, join URL) are strictly protected; unentitled users receive 403 Forbidden (`UNAUTHORIZED_MEETING_ACCESS`).
  3. **Welcome Voucher Issuance:** Every registered user automatically receives a 10% voucher valid for 7 days (`WELCOME10-XXXXXX`). Voucher issuance does NOT depend on completing the placement test.
  4. **Server-Side Verified Idempotent Checkout:** Checkout transactions require an `idempotency_key`. Duplicate requests return existing transactions without duplicate entitlement rows or double charging. Applying welcome voucher accurately discounts course tuition (6.9M VND $\to$ 6.21M VND).
  5. **Cryptographic Activation Credentials:** Generated activation credentials store a SHA-256 hash (`credential_code_hash`). Codes cannot be reused improperly. Entitlement activation automatically creates active dual permissions (`ai_classroom_enabled`, `teacher_classroom_enabled`).
  6. **Granular 19-Attribute Learning Pipeline:** Student learning activity (practice drills, essay submissions, speaking recordings, quizzes) is recorded with all 19 pipeline attributes in `public.student_learning_events`.
  7. **Exam-Aware Adaptive Planning & Balanced Skill Retention:** Adaptive study planning calculates exact remaining days until declared exam date. Primary risk skills (Writing & Speaking) receive focused allocation (65%), while stronger skills (Reading & Listening) are guaranteed retention time (35%) to prevent skill deterioration.
  8. **Teacher Instructional Primacy & Audited Overrides:** AI band scores remain provisional until reviewed by the teacher. When a teacher overrides an AI recommendation, a mandatory audited reason is recorded in `public.teacher_interventions` without erasing the original AI evidence.
  9. **Weekly Teacher Summaries:** Systems automatically generate weekly reports in `public.weekly_teacher_reports` segmenting students into 4 performance groups, summarizing class-wide recurring error patterns with exact ZIM textbook page citations, and suggesting lesson interventions.
- **Consequence:** Delivers an operationally complete hybrid learning platform with strict capacity control, cryptographic entitlement security, shared educational evidence, and teacher primacy.

---

## ADR-012: Multi-Agent Architecture, Versioned Benchmark Suite & 12-Week Longitudinal Simulation Engine
- **Date:** 2026-11-23
- **Status:** APPROVED & IMPLEMENTED (Mission ZIM-3R-12W)
- **Context:** The platform requires an integrated Student–Teacher–Admin intelligent learning ecosystem where AI agents operate with controlled, audited autonomy, and the entire learning lifecycle can be empirically validated before real student onboarding. A realistic 12-week longitudinal dataset is required to prove that learning stagnation, repeated mistakes, exam countdown rebalancing, teacher interventions, and class allocation operate seamlessly over time.
- **Decision:**
  1. **Four Modular Logical Agents (`agent_ecosystem.py`):**
     - **AI Tutor Agent:** Specializes in 4-rubric Writing evaluation, Speaking Part 2 PPF storytelling, question explanations with exact book citations, and automated detection of prompt injection and out-of-scope commercial queries.
     - **Teacher Assistant Agent:** Analyzes 4-week progression trends (identifying improving, plateau, or declining students), drafts lesson plans and homework with mandatory `PROPOSED` human-gate status.
     - **Admin Operations & Scheduling Agent:** Monitors class capacity (8/8 cap), detects teacher and student timetable conflicts in `Asia/Ho_Chi_Minh`, and recommends optimal allocations awaiting explicit Admin review (`APPROVE`, `OVERRIDE`, `REJECT`).
     - **AI Academic Advisor Agent:** Calculates exam-aware study plans based on declared exam date (e.g. 25-day countdown), applying the Balanced Retention Rule (allocating 65% of study time to high-weakness skills like Writing while preserving 35% retention time for stronger skills like Reading).
  2. **Versioned Multi-Agent Evaluation Benchmark (`agent_evaluation_dataset.json`):**
     - Established a versioned benchmark covering normal, edge, missing data, conflict, adversarial injection, and unanswerable commercial scenarios.
     - Each case defines explicit inputs, required evidence, forbidden behaviors, and structured output assertions verified in `tests/test_agent_evaluation_suite.py` (10/10 passed).
  3. **12-Week Longitudinal Simulation Engine (`generate_12w_simulation.py`):**
     - Models 16 diverse learner archetypes across 2 classes over 12 weeks with fixed random seed `20261123`.
     - Exactly 192 weekly student assessment slots: 188 completed and graded, 4 explicitly marked missing/excused with recorded rationale (no silent fabrication).
     - Exactly 768 skill-level records (192 slots × 4 skills) with criteria breakdown.
     - Exactly 576 attendance session logs (PRESENT, ABSENT, LATE, EXCUSED).
     - Exactly 24 weekly teacher reports and 5 audited teacher interventions.
  4. **Dataset Verification & Safe Reset Architecture:**
     - Created `validate_12w_dataset.py` for automated data audit and `reset_12w_simulation.py` for safe, isolated reset targeting only synthetic pilot data.
  5. **Three-Role End-to-End User Journeys (Journeys A through G):**
     - Formally implemented and verified in `tests/test_three_role_e2e_journeys.py` (7/7 passed), validating complete cross-role data flow between Student, Teacher, and Admin.
- **Consequence:** Establishes a complete, empirically tested, multi-agent learning platform with realistic multi-month synthetic histories and zero model hallucination or unreviewed autonomous execution risks.



