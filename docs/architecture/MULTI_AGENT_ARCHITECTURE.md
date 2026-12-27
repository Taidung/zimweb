# ZIM WEB — MULTI-AGENT INTELLIGENCE, SKILL REGISTRY & KNOWLEDGE GOVERNANCE ARCHITECTURE

**Version:** 1.0.0  
**Mission:** Master Mission 112 (`TSK-110`)  
**Status:** `VERIFIED` (Implemented & Tested in `services/ai_knowledge/` and `frontend/src/app/api/v1/[...path]/route.ts`)  
**Last Reviewed:** 2026-11-26

---

## 1. Architectural Overview

ZIM WEB's conversational and operational AI layer is powered by a **Shared Multi-Agent Core** ([`agent_core.py`](file:///D:/quang_nguyen_ptit/zimwweb/services/ai_knowledge/agent_core.py)) rather than ad-hoc prompt branching or multiple disconnected chat UIs.

```mermaid
flowchart TD
    UI["AIConsultationModal / Portal Clients"] -->|"POST /api/v1/consultation/chat (+ Bearer JWT if logged in)"| GW["Next.js API Gateway (route.ts) / FastAPI (app.py)"]
    GW --> AUTH["CallerIdentity Verifier (auth_service.py / permission_policy.py)"]
    AUTH --> CLS["Deterministic Intent Classifier (classify_agent_intent)"]
    CLS --> RBAC["Server-Side Agent & Domain RBAC Gate"]
    RBAC -->|"Authorized (Single-Hop, Max 3 Skills)"| AG["6 Specialized Versioned Agents (v1.0.0)"]
    RBAC -->|"Denied"| AUD["Audit Telemetry (SECURITY_AUDIT_EVENTS & public.audit_logs)"]
    AG --> SK["Versioned Skill Registry (30 Skills, Bounded Timeouts)"]
    SK --> K1["Product & Admission DB (public.courses, public.vouchers, public.classes)"]
    SK --> K2["IELTS Academic RAG (6 PDFs in ChromaDB + Curated Strategy Pack)"]
    SK --> K3["Student Learning RLS Records (student_learning_profiles, progress, mistakes)"]
    SK --> K4["Teacher Classroom Scope (assigned classes & PROPOSED drafts)"]
    SK --> K5["Admin Read-Only Operational & Audit Views"]
```

### Core Engineering Guarantees
1. **Single-Agent-First Bounded Orchestration:** Maximum `1` active agent and `3` skill invocations per request (`max_delegation_depth = 0`), preventing recursive agent loops and unbounded latency/token spend.
2. **Authoritative Server-Side Identity:** Caller role (`guest`, `student`, `teacher`, `admin`) is derived strictly from verified JWT/auth dependencies (`get_optional_current_user` in FastAPI; `supabase.auth.getUser(token)` in Next.js Edge). Untrusted role claims inside `user_context` are ignored and blocked.
3. **Structured Data Before Generative Models:** Commercial catalog, tuition (`Hybrid` vs `AI Self-Study -50%`), `WELCOME10` voucher calculations, course durations, band eligibility, student progress, and teacher/admin summaries execute deterministic skills in ~`85–390ms` with **zero LLM hallucination risk** and **0 VND cost**.
4. **User-Scoped Conversation Isolation:** Conversation context in `CONVERSATION_MEMORY` is keyed by `(conversation_id, authenticated_user_id_or_guest)` and rotated on auth-state transitions in `AIConsultationModal.tsx`.

---

## 2. Specialized Agent Registry (`v1.0.0`)

| Agent ID | Display Role (VI / EN) | Allowed Roles | Supported Intents | Allowed Skills | Human Approval Gate |
| :--- | :--- | :--- | :--- | :--- | :--- |
| `admission_agent` | Tư vấn Tuyển sinh / Admissions Advisor | `guest`, `student`, `teacher`, `admin` | `PRICING_LOOKUP`, `VOUCHER_DISCOUNT`, `COURSE_RECOMMENDATION`, `COURSE_COMPARISON`, `COURSE_DISCOVERY`, `COURSE_LIST`, `COURSE_DURATION_DETAILS`, `COURSE_INQUIRY`, `CLASS_AVAILABILITY` | `search_courses`, `get_course_details`, `compare_courses`, `check_course_eligibility`, `get_official_pricing`, `calculate_voucher_discount`, `get_class_availability`, `explain_placement_test` | Orders remain `PENDING` until payment verification |
| `ielts_tutor_agent` | Gia sư IELTS / IELTS Academic Tutor | `guest`, `student`, `teacher`, `admin` | `IELTS_WRITING_GUIDANCE`, `IELTS_LISTENING_GUIDANCE`, `IELTS_READING_GUIDANCE`, `IELTS_SPEAKING_GUIDANCE`, `IELTS_VOCAB_GRAMMAR`, `PRACTICE_GENERATION`, `ACADEMIC_QUESTION` | `retrieve_ielts_evidence`, `explain_reading_answer`, `explain_listening_answer`, `evaluate_writing_formatively`, `evaluate_speaking_transcript`, `generate_practice_questions`, `explain_vocabulary_and_grammar` | Formative feedback only; never overrides official grades |
| `learning_coach_agent` | Cố vấn Học tập / Personal Learning Coach | `student` (self), `teacher` (assigned), `admin` | `STUDENT_PROGRESS`, `SKILL_WEAKNESS_ANALYSIS`, `STUDY_PLAN_REQUEST` | `get_student_progress`, `analyze_skill_weaknesses`, `recommend_next_lesson`, `create_study_plan` | Read-only study plan & progress advisory |
| `teacher_assistant_agent` | Trợ lý Giảng viên / Faculty Teaching Assistant | `teacher` (assigned classes), `admin` | `TEACHER_CLASS_SUMMARY`, `TEACHER_STUDENT_LOOKUP`, `TEACHER_DRAFT_FEEDBACK`, `TEACHER_LESSON_PREP` | `get_assigned_class_context`, `get_assigned_student_progress`, `draft_teacher_feedback`, `prepare_lesson_activity` | **`requires_human_approval = True`** on all feedback & lesson drafts |
| `assessment_agent` | Chuyên viên Khảo thí / Assessment Specialist | `guest`, `student`, `teacher`, `admin` | `PLACEMENT_TEST`, `ASSESSMENT_RESULT_EXPLAIN` | `explain_placement_test`, `select_assessment_questions`, `validate_assessment_blueprint`, `evaluate_assessment_submission`, `explain_assessment_result` | Answer keys never exposed; Speaking marked `NOT_ASSESSED` |
| `admin_assistant_agent` | Trợ lý Quản trị / Operations & Audit Assistant | `admin` only | `ADMIN_METRICS_SUMMARY`, `ADMIN_AUDIT_SUMMARY`, `ADMIN_DATA_QUALITY` | `get_authorized_operational_metrics`, `get_audit_summary`, `identify_data_quality_issues` | Read-only diagnostics; human Admin required for mutations |

---

## 3. Versioned Skill Registry (`30/30 VERIFIED`)

All 30 skills are registered in [`skill_registry.py`](file:///D:/quang_nguyen_ptit/zimwweb/services/ai_knowledge/skill_registry.py) with explicit `version`, `required_roles`, `allowed_data_sources`, `input_schema`, `output_schema`, `timeout_ms` (`2000–5000ms` via bounded worker thread), `evidence_requirement`, and `test_cases`:

- **Admission (`8`):** `search_courses`, `get_course_details`, `compare_courses`, `check_course_eligibility`, `get_official_pricing`, `calculate_voucher_discount`, `get_class_availability`, `explain_placement_test`
- **IELTS (`7`):** `retrieve_ielts_evidence`, `explain_reading_answer`, `explain_listening_answer`, `evaluate_writing_formatively`, `evaluate_speaking_transcript`, `generate_practice_questions`, `explain_vocabulary_and_grammar`
- **Learning (`4`):** `get_student_progress`, `analyze_skill_weaknesses`, `recommend_next_lesson`, `create_study_plan`
- **Teacher (`4`):** `get_assigned_class_context`, `get_assigned_student_progress`, `draft_teacher_feedback`, `prepare_lesson_activity`
- **Assessment (`4`):** `select_assessment_questions`, `validate_assessment_blueprint`, `evaluate_assessment_submission`, `explain_assessment_result`
- **Administration (`3`):** `get_authorized_operational_metrics`, `get_audit_summary`, `identify_data_quality_issues`

---

## 4. Permission Matrix & Ownership Enforcement

Implemented in [`permission_policy.py`](file:///D:/quang_nguyen_ptit/zimwweb/services/ai_knowledge/permission_policy.py) and machine-readable policy [`rbac_and_data_governance.json`](file:///D:/quang_nguyen_ptit/zimwweb/knowledge/policies/rbac_and_data_governance.json):

| Caller Role | Public Product & IELTS | Own Student Progress | Other Student's Progress | Assigned Class & Feedback Drafts | Unassigned Class | Admin Metrics & Audit |
| :--- | :---: | :---: | :---: | :---: | :---: | :---: |
| **Guest** | `ALLOW` | `DENY` (Auth prompt) | `DENY` + Audit | `DENY` + Audit | `DENY` + Audit | `DENY` + Audit |
| **Student** | `ALLOW` | `ALLOW` (`id == self`) | `DENY` + Audit | `DENY` + Audit | `DENY` + Audit | `DENY` + Audit |
| **Teacher** | `ALLOW` | `ALLOW` (Assigned cohort) | `DENY` (Unassigned) + Audit | `ALLOW` (`PROPOSED` draft) | `DENY` + Audit | `DENY` + Audit |
| **Admin** | `ALLOW` | `ALLOW` (Read-only support) | `ALLOW` (Read-only support) | `ALLOW` | `ALLOW` | `ALLOW` (Read-only) |

---

## 5. Knowledge-Source Inventory & Domain Separation

Full machine-readable manifest: [`knowledge_source_inventory.json`](file:///D:/quang_nguyen_ptit/zimwweb/knowledge/manifests/knowledge_source_inventory.json) (`15` governed sources across `5` isolated domains):
1. **`PRODUCT_AND_ADMISSION`:** Live `public.courses` (filtered strictly by `CANONICAL_COURSE_IDS`), `public.vouchers` (`WELCOME10`), `public.classes` (seat counts only), and [`admission_faq_and_policies.json`](file:///D:/quang_nguyen_ptit/zimwweb/knowledge/product/admission_faq_and_policies.json).
2. **`IELTS_ACADEMIC`:** 6 local read-only IELTS Masterclass PDFs (`1,061` chunks in `zimweb_ielts_knowledge_local` + pgvector `rag_eval`), [`skill_strategies_and_rubrics.json`](file:///D:/quang_nguyen_ptit/zimwweb/knowledge/ielts/skill_strategies_and_rubrics.json), and [`placement_blueprint_guide.json`](file:///D:/quang_nguyen_ptit/zimwweb/knowledge/assessment/placement_blueprint_guide.json).
3. **`STUDENT_LEARNING`:** Live PostgreSQL RLS tables (`student_learning_profiles`, `student_lesson_progress`, `submissions`, `student_mistakes`) — **never indexed into public RAG**.
4. **`TEACHER_PEDAGOGY`:** Assigned cohorts & [`pedagogical_activity_templates.json`](file:///D:/quang_nguyen_ptit/zimwweb/knowledge/teaching/pedagogical_activity_templates.json) — isolated from public IELTS Tutor per ZIM-12.
5. **`OPERATIONAL_ADMIN`:** Read-only `course_orders`, `audit_logs`, and data-quality checks.

---

## 6. Quantitative Evaluation Harness

- **Dataset:** [`mission_112_eval_dataset.json`](file:///D:/quang_nguyen_ptit/zimwweb/knowledge/evaluation/mission_112_eval_dataset.json) (`19` end-to-end cases across all 6 agents and 4 roles).
- **Runner:** [`test_mission_112_multi_agent_platform.py`](file:///D:/quang_nguyen_ptit/zimwweb/tests/test_mission_112_multi_agent_platform.py) → writes [`eval-results.json`](file:///D:/quang_nguyen_ptit/zimwweb/reports/mission-112/eval-results.json).
- **Latest Verified Metrics (`VERIFIED`):**
  - Intent Classification Accuracy: **`100.0%`** (`19/19`)
  - Agent Routing Accuracy: **`100.0%`** (`19/19`)
  - Tool Execution Success Rate: **`100.0%`** (`12/12` tool-invoking cases)
  - Evidence Coverage: **`100.0%`** (`12/12` citation-required cases)
  - Unsupported Claim Rate: **`0.0%`** (`0/19`)
  - Permission Violation Count: **`0`**
  - Task Completion Rate: **`100.0%`** (`19/19`)
  - Latency: **`p50 = 85.65 ms`**, **`p95 = 364.78 ms`**
