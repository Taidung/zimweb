# 04 — RULE 3.7 FINAL ENTRY-POINT AUDIT

Truy vết tất cả entry-points của lớp học IELTS:

| Entry-Point / Flow | Cơ chế kiểm tra | Trạng thái |
| :--- | :--- | :---: |
| `CreateClassRequest` (`models.py:601-602`) | `max_students: Field(default=8, ge=1, le=8)`, `skills_taught` | `VERIFIED` |
| `AdminClassUpdateRequest` (`app.py:2359`) | `max_students: Field(default=None, ge=1, le=8)` | `VERIFIED` |
| `create_class_endpoint` -> `scheduling_service.create_class` | Truyền & kiểm tra `1 <= max_students <= 8` + đủ 4 kỹ năng (`Listening`, `Speaking`, `Reading`, `Writing`), lưu `skills_taught` | `VERIFIED` |
| `list_available_classes` (`scheduling_service.py:341-350`) | Bỏ qua lớp `max_students > 8` hoặc thiếu kỹ năng khi có `skills_taught` | `VERIFIED` |
| `_filter_eligible_open_classes` (`app.py:2623-2652`) | Bắt buộc `is_published=True`, `status in (ACTIVE,OPEN,PUBLISHED)`, `max_students <= 8`, `available_seats > 0`, đủ 4 kỹ năng, không tự động enroll | `VERIFIED` |
| `enroll_student_in_class_direct` & `review_allocation_recommendation` | Dùng `CLASS_ENROLLMENT_LOCK` chống vượt trần 8 học viên khi đồng thời | `VERIFIED` |
| Legacy DB `classes` (`supabase/migrations/202611230002`) | Bảng DB cũ mặc định `max_students default 25` và chưa có cột `skills_taught` | `PARTIALLY_VERIFIED` (cần migration/audit nếu có lớp legacy) |
