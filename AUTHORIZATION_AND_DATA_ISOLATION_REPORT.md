# AUTHORIZATION & DATA ISOLATION REPORT (MISSION 13 — PART 4)

**Supabase Cloud Project:** `nyljdgkmmfuthfioyscx` (PostgreSQL 17.12 GA)  
**Verification Sources:** Live `pg_tables` / `pg_policies` catalog queries, `tests/test_mission_10_auth_and_security.py` + `tests/test_mission_12_teacher_ai_separation.py` (`34/34` pass), Playwright `e2e/portals.spec.ts`.

| Isolation Control | Evidence | Status |
| :--- | :--- | :---: |
| **Student A vs Student B private data & submissions** | `submissions` (`Submissions select/insert/update`), `student_learning_profiles` (`SELECT`/`INSERT`/`UPDATE` scoped to `user_id`), `profiles` (`(id = auth.uid()) OR is_admin()`) | `VERIFIED` |
| **Student cannot update payment state** | `course_orders` has `orders_admin_all` (`ALL`), `orders_public_insert` (`INSERT`), `orders_user_select` (`SELECT`) — **zero student `UPDATE` policy**; payment never activates from screenshot upload | `VERIFIED` |
| **Teacher A cohort scope & ZIM-12 separation** | `teacher_a@zimweb.vn` locked to `Lớp A` in `/portal/teacher`; `test_mission_12_teacher_ai_separation.py` passed | `VERIFIED` |
| **Admin-only enforcement & 3-Portal `403` isolation** | Playwright `e2e/portals.spec.ts` + `AuthGuard` component isolation (`0/29` pre-auth REST queries) | `VERIFIED` |
| **Storage Bucket Access Control** | `lesson-resources`, `speaking-audio`, `student-submissions` (`public: false` + 7 RLS policies); `user-avatars` (`public: true` + self-upload/update policies) | `VERIFIED` |
| **Audit Logging** | `public.audit_logs` has **335 rows** protected by `Audit logs admin view` & `Audit logs append` | `VERIFIED` |
