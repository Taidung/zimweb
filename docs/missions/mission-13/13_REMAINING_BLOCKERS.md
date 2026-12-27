# 13 — REMAINING BLOCKERS

| Blocker | Mức độ | Nguyên nhân | Cần làm để đóng |
| :--- | :---: | :--- | :--- |
| **Isolated QA Supabase Project/Branch** | P1 | Hiện chỉ có `nyljdgkmmfuthfioyscx` chứa cohort/demo thật | PO tạo Supabase QA branch/project riêng, apply `202611280001` & `202612010001`, sau đó chạy Preview + Playwright E2E |
| **Teacher A 1-vs-8 Roster (`GAP-01` DB)** | P1 | `INCONCLUSIVE` trên live DB (`DATA_NOT_PRESENT` vs `RLS_POLICY_FILTERING`) | PO chạy `scripts/supabase_readonly_reconciliation.sql` trong SQL Editor |
| **Full Legacy Pytest Timeout (`GAP-07`)** | P1 | Test cũ gọi mạng live Gemini/Supabase gây treo >300s & 2 failures (~55%) | Tách `@pytest.mark.live` và sửa 2 legacy failures |
| **Client `user_id`/`student_id` trên endpoint phụ** | P2 | `register-sync`, `guest/claim`, `classes/{reserve,confirm-reservation,waitlist}` | Siết ownership từ `current_user.id` và kiểm tra `reservation` ownership |
| **Legacy RLS `USING (true)` (`202611240007`)** | P2 | Policy cũ trên `guest_assessment_sessions` / `course_orders` | Chuyển sang RPC hoặc `service_role` trong migration hardening |
