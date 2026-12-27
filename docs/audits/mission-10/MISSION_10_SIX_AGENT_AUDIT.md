# Mission 10 — Six Product AI Agents Individual Audit

| Agent | Product Contract | Distinct Runtime Logic | Distinct UI (`AGENT_UI_PROFILES`) | Server-Side RBAC | Persistence | Individual Verdict |
| :--- | :---: | :---: | :---: | :---: | :---: | :---: |
| 1. `admission_agent` | `VERIFIED` | `VERIFIED` (min/max price, `WELCOME10`, guarantee abstention) | `VERIFIED` | Public read-only | SQLite local | `VERIFIED` (local) / `PARTIALLY_IMPLEMENTED` (cloud persistence) |
| 2. `ielts_tutor_agent` | `VERIFIED` | `VERIFIED` (`ielts_tutor_engine.py` + ChromaDB `1,061` chunks) | `VERIFIED` | Student/Teacher/Admin | SQLite local | `PARTIALLY_IMPLEMENTED` (no live LLM eval) |
| 3. `learning_coach_agent` | `VERIFIED` | `VERIFIED` (provenance tags, `INSUFFICIENT_EVIDENCE` when empty) | `VERIFIED` | Self-only for Student (`403`) | SQLite local | `PARTIALLY_IMPLEMENTED` (needs live DB hydration) |
| 4. `teacher_assistant_agent` | `VERIFIED` | `VERIFIED` (`LESSON_PLAN_DRAFT`, `HOMEWORK_DRAFT`, `COHORT_WEAKNESS_ANALYSIS`, `requires_teacher_approval=True`) | `VERIFIED` | Assigned cohort only (`403`) | SQLite local | `PARTIALLY_IMPLEMENTED` (`GAP-01` cohort roster) |
| 5. `assessment_agent` | `VERIFIED` | `VERIFIED` (answer-key & audio gating, `overwrites_teacher_grade=False`) | `VERIFIED` | Owner/Teacher/Admin (`403`) | SQLite local | `PARTIALLY_IMPLEMENTED` (no acoustic scorer) |
| 6. `admin_assistant_agent` | `VERIFIED` | `VERIFIED` (`CREATE_CLASS_PREVIEW`, `TEACHER_AVAILABILITY_LOOKUP`, `ENROLLMENT_PREVIEW`, `read_only=True`) | `VERIFIED` | Admin only (`403`) | SQLite local | `PARTIALLY_IMPLEMENTED` (read-only previews; no live SQL tool) |
