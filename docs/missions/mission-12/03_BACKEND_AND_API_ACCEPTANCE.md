# 03 — BACKEND & API ACCEPTANCE

**Trạng thái tổng thể:** `PARTIALLY_VERIFIED`

## 1. Kết quả kiểm thử Backend trong phiên

- **Security Hardening + Activation + Cloud + JWT Pytest (`VERIFIED`):**
  - Lệnh: `python -m pytest tests/test_mission_12_security_hardening.py tests/test_student_activation_flow.py tests/test_activation_cloud_and_jwt.py -q`
  - Kết quả: **18 passed** trong `30.72s` (exit code `0`).
- **Full Legacy Pytest (`PARTIALLY_VERIFIED`):**
  - Lệnh: `python -m pytest tests/ -q`
  - Kết quả: Đạt ~69%, ghi nhận **2 failures (`F...F` quanh ~55%)** và treo >300s ở phần sau (đã hủy background task `task-214`). Nguyên nhân khả dĩ: các test cũ gọi mạng live Gemini/Supabase hoặc timeout.

## 2. Đánh giá các nhóm Endpoint chính

| Nhóm API | Đánh giá | Trạng thái |
| :--- | :--- | :---: |
| `/api/v1/student/activation/{status,unlock}`, `/api/v1/admin/orders/{order_code}/issue-activation-code`, `/api/v1/admin/activation/audit-logs` | Đầy đủ SHA-256 hash, TTL, idempotency, concurrency atomic, kiểm tra `email_verified`, khóa theo từng `course_id`. Đã vá lỗ hổng `contact_email` thiếu `email_verified` ở `_check_existing_student_unlock`. | `VERIFIED` (Local/Stub) |
| `/api/v1/agents/invoke` | Server-derived `CallerIdentity`, kiểm tra `SkillSpec.input_schema` nghiêm ngặt, từ chối tham số lạ (`GAP-05` PASS). | `VERIFIED` |
| `/api/v1/agents/execute` | Đã vá 3 lỗ hổng P0 (`release_answer_key` cho guest, `assigned_class_ids` giả mạo cho teacher, `has_audio` spoof). Vẫn còn nhận `student_ctx`/`skill_records`/`ops_snapshot` cho role hợp lệ (`GAP-05` partial). | `PARTIALLY_VERIFIED` |
| `/api/v1/classes/*` & `/api/v1/admin/*` | Có auth guard nhưng cần vá giới hạn `max_students <= 8` trong `CreateClassRequest`/`AdminClassUpdateRequest` và đồng bộ `data-service.ts` (`GAP-01`). | `PARTIALLY_VERIFIED` |
| `/api/v1/auth/register-sync`, `/api/v1/assessment/placement/guest/claim` | Review độc lập chỉ ra còn nhận `req.user_id`/`req.student_id` khi không auth. | `IMPLEMENTED_NOT_VERIFIED` |
