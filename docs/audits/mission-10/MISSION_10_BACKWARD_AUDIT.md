# Mission 10 — Backward Audit (Requirements → Implementation)

| Domain | Scope Audited | Verdict Distribution | Key Evidence |
| :--- | :--- | :--- | :--- |
| **A. Public Website** | Homepage, Courses, Pricing, Consultation | `4 VERIFIED` | Approved Homepage preserved; `"giá thấp nhất"` returns `IELTS Foundation (3.490.000đ)` (`3faef0d`). |
| **B. Auth & Roles** | Guest, Student, Teacher, Admin, JWT, RBAC | `3 VERIFIED`, `1 BLOCKED` | `11/11` Admin/Teacher/Student endpoints return `401` unauth; live 19-account password login blocked by zero-reset policy. |
| **C. Student Lifecycle** | Discover → Enroll → Learn → Progress | `2 VERIFIED`, `2 IMPLEMENTED_BUT_NOT_VERIFIED` | UI + API exist across full lifecycle; live DB write E2E not yet run in isolated namespace. |
| **D. Placement Test** | 30m 4-skill structure, indicative only | `2 VERIFIED`, `1 IMPLEMENTED_BUT_NOT_VERIFIED` | 30m structure enforced; live DB persistence E2E pending. |
| **E. Rule 3.7 (4-Skill Class)** | 1 class = 4 skills, max 8 students, no skill-pair split | `3 VERIFIED`, `1 BLOCKED` | Enforced in `class_curriculum_policy.py` & `app.py`; live Supabase `class_members` vs `class_enrollments` blocked (`GAP-01`). |
| **F. Payment & Voucher** | `WELCOME10` (10%, 7d, 1x), no screenshot activation | `2 VERIFIED`, `2 IMPLEMENTED_BUT_NOT_VERIFIED` | Backend validation & webhook endpoints exist; live payment E2E not run. |
| **G. Admin Portal** | 14 manual modules + 12-week analytics | `2 VERIFIED`, `2 PARTIALLY_IMPLEMENTED`, `1 BLOCKED` | 36+ Admin APIs wired; live SQL-to-chart reconciliation blocked locally (`GAP-04`). |
| **H. Teacher Portal** | Roster, Attendance (`Buổi 1..12` + `Có Phép`), Lessons, Grading | `1 VERIFIED`, `2 PARTIALLY_IMPLEMENTED`, `1 BLOCKED` | `GAP-01`: `teacher_a` sees 1 QA row (`Học viên QA1` in `IELTSA`) under live RLS. |
| **I. Student Portal** | 4 skills, Speaking MediaRecorder, Progress | `2 VERIFIED`, `2 PARTIALLY_IMPLEMENTED` | Listening WAV (`64,044`B) & headless Speaking (`Pronunciation: NOT_ASSESSED`) verified; real mic E2E pending. |
| **J. Six Product AI Agents** | Distinct contracts, UI, RBAC, HITL | `3 VERIFIED`, `3 PARTIALLY_IMPLEMENTED` | `83/83` deterministic pytest PASS; external Gemini LLM eval `NOT RUN` (quota unavailable). |
| **K. Knowledge & Grounding** | `1,061` ChromaDB chunks, abstention | `2 VERIFIED`, `1 PARTIALLY_IMPLEMENTED` | Local ChromaDB + `token_optimizer.py` verified; live semantic eval not run. |
| **L. Data, Security & Observability** | `61/61` RLS, SQLite vs Cloud persistence, secrets | `2 VERIFIED`, `2 PARTIALLY_IMPLEMENTED`, `1 BLOCKED` | Zero secrets leaked; SQLite `RC-04` is ephemeral on Render/Vercel (`GAP-02`). |
