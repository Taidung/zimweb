# 07 — ACTIVATION & ENROLLMENT ACCEPTANCE

**Trạng thái tổng thể:** `PARTIALLY_VERIFIED` (`LOCAL_VERIFIED` PASS; `QA_DATABASE_VERIFIED` & `BROWSER_E2E_VERIFIED` BLOCKED)

## 1. Activation Flow (`ActivationService` + Endpoints)

- **Lưu trữ một nguồn duy nhất (`storage_mode`):** `supabase` (khi `public.activation_codes` tồn tại) hoặc `sqlite` (`data/activation_codes.sqlite3`). Không dual-write.
- **Bảo mật mã kích hoạt:** Chỉ lưu hash `SHA-256(code.strip().upper())` + `code_hint`; có `expires_at` (`410`), `idempotency_key`, audit logs (`activation_audit_logs`), từ chối email chưa xác thực (`403`), từ chối sai email/user/course (`403`), từ chối dùng lại (`409`).
- **Concurrency & Persistence (`VERIFIED` Local):**
  - 6 luồng đồng thời (`ThreadPoolExecutor`) → 1 thắng / 5 lỗi `409`.
  - Restart instance (`ActivationService(db_path=...)` mới) → giữ nguyên trạng thái đã mở khóa và chặn dùng lại.

## 2. Rule 3.7 & Class Enrollment

- `_filter_eligible_open_classes` (`app.py:2623-2652`) kiểm tra bắt buộc: `course_id`, `is_published=True`, `status in ("ACTIVE", "OPEN", "PUBLISHED")` (loại `TEST_ONLY`), `1 <= max_students <= 8`, `available_seats > 0`, đủ 4 kỹ năng (`Listening`, `Speaking`, `Reading`, `Writing`), và không tự động enroll khi kích hoạt.
- **Tồn đọng phát hiện từ Review độc lập (`scheduling_service.py`):**
  - `list_available_classes()` (`line 346`) đang gán cứng `skills_taught = CANONICAL_FOUR_SKILLS` và chưa lọc `max_students <= 8`.
  - `CreateClassRequest` / `AdminClassUpdateRequest` cho phép `max_students` tới `50`.
  - `review_allocation_recommendation` (`line 1533-1535`) gọi `_add_student_to_class` trực tiếp thay vì qua `CLASS_ENROLLMENT_LOCK`.
