# 06 — TEACHER ROSTER RECONCILIATION (`GAP-01` Legacy)

- **Severity:** P1
- **Root cause:** Cả `business_operations_service.py` và `frontend/src/lib/data-service.ts` đều đọc/ghi cùng bảng canonical `public.class_members` + `public.classes` (không lệch bảng). Trong live trace lịch sử (`cbf93c61`), `teacher_a@zimweb.vn` nhận 1 row (`Học viên QA1` ở `IELTSA`) thay vì 8 học viên `IELTS-5565-A`.
- **Phân loại nguyên nhân:** `INCONCLUSIVE` (`DATA_NOT_PRESENT` hoặc `RLS_POLICY_FILTERING` trên live `nyljdgkmmfuthfioyscx`).
- **Evidence:** [`docs/audits/mission-10.1/03_GAP01_TEACHER_ROSTER_ROOT_CAUSE.md`](file:///D:/quang_nguyen_ptit/zimwweb/docs/audits/mission-10.1/03_GAP01_TEACHER_ROSTER_ROOT_CAUSE.md) và audit trực tiếp `data-service.ts` + `business_operations_service.py`.
- **Governance:** Không tự INSERT học viên thật và không sửa RLS trên Production.
- **Remaining limitation:** Cần Project Owner chạy `scripts/supabase_readonly_reconciliation.sql` trên Supabase SQL Editor để chốt `DATA_NOT_PRESENT` vs `RLS_POLICY_FILTERING`.
