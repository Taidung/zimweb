# 03 — RULE 3.7 ENFORCEMENT

- **Severity:** P1
- **Root cause:** `CreateClassRequest` & `AdminClassUpdateRequest` cho phép `max_students <= 50`; `create_class` không kiểm tra 4 kỹ năng/trần 8; `create_class_endpoint` không truyền `skills_taught`; `list_available_classes` không lọc `max_students > 8`; `review_allocation_recommendation` bỏ qua `CLASS_ENROLLMENT_LOCK`.
- **File/Function:** [`models.py`](file:///D:/quang_nguyen_ptit/zimwweb/services/ai_knowledge/models.py#L601-L602), [`scheduling_service.py`](file:///D:/quang_nguyen_ptit/zimwweb/services/ai_knowledge/scheduling_service.py), [`app.py`](file:///D:/quang_nguyen_ptit/zimwweb/services/ai_knowledge/app.py).
- **Change made:** Siết `max_students: ge=1, le=8` ở `CreateClassRequest` & `AdminClassUpdateRequest`; kiểm tra đủ 4 kỹ năng (`Listening`, `Speaking`, `Reading`, `Writing`) và lưu `skills_taught` trong `create_class` + truyền từ `create_class_endpoint`; lọc `max_students > 8` và thiếu kỹ năng ở `list_available_classes`; chuyển `review_allocation_recommendation` sang `enroll_student_in_class_direct`.
- **Test & Evidence:** `test_04_rule37_create_class_request_and_service_enforce_max8_and_4_skills` + 21/21 tests trong `test_class_scheduling_and_allocation.py` PASS (**44/44** batch).
- **Environment:** Local.
- **Remaining limitation:** Legacy `classes` trên Supabase không có cột `skills_taught` hoặc có `max_students = 25` cần migration/kiểm tra dữ liệu nếu áp dụng thực tế.
