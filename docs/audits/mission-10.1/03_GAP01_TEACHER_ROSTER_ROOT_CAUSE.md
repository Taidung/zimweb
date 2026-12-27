# Mission 10.1 — GAP-01 Teacher A Roster Root Cause Investigation

## 1. Source of Truth Comparison (Code-Verified)
- **Backend (`services/ai_knowledge/business_operations_service.py` L413, L1817):** Reads/writes **`public.class_members`**.
- **Teacher Frontend (`frontend/src/lib/data-service.ts` L268):** Reads **`public.class_members`** (`select("class_id, student_id")`) joined with `public.classes` (`select("id, name, code, max_students, primary_teacher_id")`).
- **Finding:** Both Admin backend and Teacher frontend use the **same canonical table (`class_members`)** — this is **NOT** a frontend-vs-backend table mismatch.

## 2. Root Cause Classification
- **Classification:** **`INCONCLUSIVE` (`DATA_NOT_PRESENT` or `RLS_POLICY_FILTERING` on live Supabase `nyljdgkmmfuthfioyscx`)**
- **Evidence:** Live browser trace (`cbf93c61`) proved `teacher_a@zimweb.vn` received 1 row (`Học viên QA1` in `IELTSA`), whereas `IELTS-5565-A` is expected to have 8 students (`student_a1..a8`). Without live SQL Editor read access, we cannot distinguish whether `student_a1..a8` rows are missing from `class_members` or filtered by `"Class members view"` RLS policy.

## 3. Recommended Remediation Options (Not Executed)
1. **Option 1 (Owner Read-Only SQL Check):** Run `scripts/supabase_readonly_reconciliation.sql` in Supabase SQL Editor to verify actual rows in `classes` and `class_members`.
2. **Option 2 (RLS/Data Alignment — Requires Approval):** If `student_a1..a8` exist in `class_enrollments` or under another `class_id`, approve `CP-01` to align `primary_teacher_id` / `class_members`.
