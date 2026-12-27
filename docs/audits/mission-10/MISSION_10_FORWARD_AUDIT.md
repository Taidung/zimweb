# Mission 10 — Forward Audit (Implementation → User Outcome)

| # | Traced Workflow | UI Entry | Backend API | Auth/RBAC | DB Path | Forward Verdict |
| :---: | :--- | :--- | :--- | :---: | :--- | :---: |
| 1 | Guest discovers & consults course | `page.tsx` → `AIConsultationModal` | `POST /api/v1/consultation/chat` | Public | Official catalog | `VERIFIED` |
| 2 | Student registers & verifies email | `/auth/register` | Supabase Auth | JWT | `auth.users` | `IMPLEMENTED_BUT_NOT_VERIFIED` |
| 3 | Student completes Placement Test | `/placement` | `POST /api/v1/assessment/placement/*` | JWT/Guest | Supabase | `IMPLEMENTED_BUT_NOT_VERIFIED` |
| 4 | Student selects course & `WELCOME10` | `/courses` | `POST /api/v1/enrollment/voucher/claim` | JWT | Supabase | `IMPLEMENTED_BUT_NOT_VERIFIED` |
| 5 | Payment verification & activation | `/portal/admin` | `POST /api/v1/payments/webhook`, `/admin/orders/{id}/reconcile` | Admin JWT | Supabase | `IMPLEMENTED_BUT_NOT_VERIFIED` |
| 6 | Student enrollment (Rule 3.7, max 8) | `/portal/admin` | `POST /api/v1/admin/students/{id}/class` | Admin JWT | Supabase | `IMPLEMENTED_BUT_NOT_VERIFIED` |
| 7 | Admin creates compliant 4-skill class | `/portal/admin` | `POST /api/v1/classes` | Admin JWT (`401` unauth) | Supabase | `IMPLEMENTED_BUT_NOT_VERIFIED` |
| 8 | Teacher accesses authorized cohort | `/portal/teacher` | `fetchTeacherClassesData()` | Teacher JWT + RLS | `class_members` | `PARTIALLY_IMPLEMENTED` (`GAP-01`: 1 QA row vs 8) |
| 9 | Teacher attendance & lessons | `/portal/teacher` | `POST /api/v1/classroom/attendance`, `/teacher/lessons/*` | Teacher JWT (`401` unauth) | Supabase | `IMPLEMENTED_BUT_NOT_VERIFIED` |
| 10 | Teacher grades & gives feedback | `/portal/teacher` | `POST /api/v1/submissions/{id}/feedback` | Teacher JWT | Supabase | `IMPLEMENTED_BUT_NOT_VERIFIED` |
| 11 | Student 4-skill learning & Speaking | `/portal/student` | `POST /api/v1/tutor/evaluate-speaking` | Student JWT | Supabase / Local | `PARTIALLY_IMPLEMENTED` (headless PASS; mic pending) |
| 12 | Student sees feedback & progress | `/portal/student` | `GET /api/v1/analytics/student` | Student JWT (`401` unauth) | Supabase | `IMPLEMENTED_BUT_NOT_VERIFIED` |
| 13 | Six Product AI Agents execute | `PortalAgentLauncher` → `AIConsultationModal` | `POST /api/v1/agents/execute` | `CallerIdentity` + `verify_agent_access` | SQLite local (`RC-04`) | `PARTIALLY_IMPLEMENTED` (`GAP-02` cloud persistence) |
| 14 | Cross-role / cross-user / injection | Direct API + UI | `verify_agent_access` + `INJECTION_PATTERNS` | `401` / `403` / `BLOCKED` | `CONVERSATION_OWNERSHIP_DENIED` | `VERIFIED` (`83/83` pytest) |
