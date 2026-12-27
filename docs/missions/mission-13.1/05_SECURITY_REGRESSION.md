# 05 — SECURITY REGRESSION

- **Bộ test bảo mật chạy lại sau Mission 13.1 (`VERIFIED`):**
  - `test_mission_12_security_hardening.py` (3/3 PASS): chặn guest lấy `answer_key`, chặn teacher giả mạo `assigned_class_ids`, chặn unverified student mở khóa guest order qua `contact_email`.
  - `test_mission_13_blocker_closure.py` (5/5 PASS): chặn student cross-user & teacher unassigned student trên `learning_coach_agent`, chặn forged `retrieved_chunks` & `catalog_courses`.
  - `test_activation_cloud_and_jwt.py` (3/3 PASS): `verify_supabase_jwt()` từ chối JWT hết hạn (`401`), từ chối JWT chưa verify email (`403` kể cả khi payload giả mạo), từ chối spoofing email/user.
  - `test_mission_13_1_verification.py` (3/3 PASS): fail-closed cloud chat storage trong `production`/`qa`.
- **Secret Scan (`gitleaks`):** `0` leaks trên `product_agents_suite.py`, `test_mission_13_1_verification.py`, và toàn bộ `docs/missions/mission-13.1/`.
- **Independent Review:** Đã được thực hiện trong Mission 12 (`75d94890`) và Mission 13 (`5fab134e`); toàn bộ P0/P1 mà reviewer chỉ ra trong phạm vi `GAP-05`, `Rule 3.7`, `GAP-02` đã được vá và test lại PASS.
