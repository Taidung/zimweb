# 10 — SECURITY & PRIVACY REVIEW

**Trạng thái:** `PARTIALLY_VERIFIED` (`gitleaks` 0 leaks; 4 lỗi P0 đã vá trong phiên; vẫn còn các điểm cần hardening ở backlog)

## 1. Các lỗ hổng P0 đã vá trong Master Mission 12

1. **`assessment_agent` Answer-Key Leak (`app.py`):** Chặn `release_answer_key=True` đối với `guest` và `student`; chỉ cho phép `teacher`/`admin` (`test_mission_12_security_hardening.py::test_01` PASS).
2. **`teacher_assistant_agent` Cohort RBAC Bypass (`app.py`):** Bỏ qua `assigned_class_ids` do client gửi cho non-admin; tra cứu server-side từ `classes.primary_teacher_id` (`test_02` PASS).
3. **`ielts_tutor_agent` / `assessment_agent` `has_audio` Spoof (`app.py`):** Chỉ `has_audio=True` khi có `audio_url` hoặc `audio_storage_path`, giữ guard `NOT_ASSESSED` (`GAP-06`).
4. **Unverified Email Guest-Order Fallback (`app.py`):** `_check_existing_student_unlock` chỉ khớp `contact_email` khi `current_user.email_verified is True` (`test_03` PASS).

## 2. Quét Secrets (`gitleaks`)

- `gitleaks dir` trên `services/ai_knowledge`, `frontend/src`, `tests`, `supabase/migrations`, `docs/missions/mission-11/*`: **`0` leaks**.

## 3. Các điểm tồn đọng bảo mật từ Review độc lập

1. `POST /api/v1/auth/register-sync`, `POST /api/v1/assessment/placement/guest/claim`, `POST /api/v1/classes/{reserve,confirm-reservation,waitlist}` còn nhận `user_id`/`student_id` từ body hoặc thiếu kiểm tra sở hữu `reservation_id`.
2. `get_current_user` (`auth_service.py`) mặc định `ENVIRONMENT="development"` nên nếu quên set `ENVIRONMENT=production` trên cloud sẽ mở `ALLOW_DEV_AUTH_HEADERS` trên `testclient`.
3. `202611240007_zim_course_catalog_and_pricing.sql` có policy `USING (true)` trên `guest_assessment_sessions` và `WITH CHECK (true)` trên `course_orders`.
