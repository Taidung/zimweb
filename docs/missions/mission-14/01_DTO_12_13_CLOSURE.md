# 01 — DTO-12 & DTO-13 CLOSURE

## 1. DTO-12 (`updateAdminStudent` & `updateAdminTeacher`) — **`VERIFIED` (Local/In-Memory + DB Payload Path)**

- **`updateAdminStudent` (`app.py:1921-1937`, `business_operations_service.py:554-613`):**
  - `update_admin_student_endpoint` đã truyền đủ `current_band=req.current_band` và `phone_number=req.phone_number or req.phone` xuống `business_ops_service.update_student`.
  - `update_student` cập nhật `profiles` (`full_name`, `display_name`, `phone_number`, `account_status`), `student_learning_profiles` (`current_estimated_band`, `target_overall_band`, `target_examination_date`), `MEM_ADMIN_STUDENTS`, và ghi `STUDENT_UPDATED` vào `audit_logs`.
- **`updateAdminTeacher` (`app.py:2047-2061`, `business_operations_service.py:637-646, 742-784`):**
  - `update_teacher` lưu `credentials` vào `profiles.bio`, cập nhật `MEM_ADMIN_TEACHERS` (gồm `ielts_overall` và `credentials`), và ghi `TEACHER_UPDATED` vào `audit_logs`.
  - `list_teachers` đọc `p.get("bio") or "ZIM IELTS Faculty"` thay vì gán cứng `"IELTS 8.5 Verified · ZIM Senior Faculty"`.
  - *Lưu ý minh bạch từ Independent Reviewer (`a81e7d1f`):* Bảng `profiles` trên Supabase chưa có cột `ielts_overall`, nên ở live DB `bio` (`credentials`) được đọc lại chính xác còn `ielts_overall` fallback `8.5` nếu chưa có cột.
- **Bằng chứng test:** [`tests/test_mission_14_admin_crud_closure.py`](file:///D:/quang_nguyen_ptit/zimwweb/tests/test_mission_14_admin_crud_closure.py) (`3/3 PASS` trong `4.57s`: non-admin `403`, student update+read-back, teacher update+read-back).

## 2. DTO-13 (Static Pilot Data Fallbacks) — **`PARTIALLY_VERIFIED`**

- Đã loại bỏ chuỗi gán cứng `"IELTS 8.5 Verified · ZIM Senior Faculty"` trong `list_teachers` khi có `bio` thực tế; giữ nguyên các fixture test cô lập và fallback an toàn khi `self.client is None`.
