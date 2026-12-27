# 05 — ACTIVATION CLOUD READINESS

- **Severity:** P1
- **Root cause:** `ActivationService` cần xác minh `storage_mode`, atomic `redeem_student_activation_code` RPC, hash SHA-256, TTL, idempotency, verified email, và database gate an toàn.
- **File/Function:** [`activation_service.py`](file:///D:/quang_nguyen_ptit/zimwweb/services/ai_knowledge/activation_service.py), [`202612010001_student_activation_codes.sql`](file:///D:/quang_nguyen_ptit/zimwweb/supabase/migrations/202612010001_student_activation_codes.sql), [`app.py`](file:///D:/quang_nguyen_ptit/zimwweb/services/ai_knowledge/app.py).
- **Change made:** Hoàn thiện từ Mission 11/11.1 + giữ nguyên cơ chế single-authoritative `supabase`/`sqlite`, không tự động enroll khi kích hoạt.
- **Test & Evidence:** `test_student_activation_flow.py` (12/12 PASS) + `test_activation_cloud_and_jwt.py` (3/3 PASS) trong batch **44/44**.
- **Environment:** Local SQLite + Stub Supabase/JWT.
- **Remaining limitation:** Database Environment Gate xác nhận `nyljdgkmmfuthfioyscx` là live project chứa dữ liệu thật và chưa có QA project/branch độc lập, nên Cloud Verification của `202612010001` là **`BLOCKED`**.
