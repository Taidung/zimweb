# 01 — GAP-05 SECURITY CLOSURE

- **Severity:** P0 / P1
- **Root cause:** `POST /api/v1/agents/execute` (`services/ai_knowledge/app.py`) tin tưởng `catalog_courses`, `retrieved_chunks`, `target_student_id` (với teacher), `assigned_class_ids`, `release_answer_key`, `has_audio` từ client.
- **File/Function:** [`services/ai_knowledge/app.py`](file:///D:/quang_nguyen_ptit/zimwweb/services/ai_knowledge/app.py#L770-L925) (`execute_product_agent_runtime`).
- **Change made:**
  - `admission_agent`: bỏ qua `payload.get("catalog_courses")` (`catalog_courses=None`).
  - `ielts_tutor_agent`: bỏ qua `payload.get("retrieved_chunks")` (chỉ lấy từ `retrieve_course_knowledge`), `has_audio` dựa trên `audio_url`/`audio_storage_path`.
  - `learning_coach_agent`: chặn `student` xem `target_student_id` khác (`403 CROSS_USER_ACCESS_DENIED`), chặn `teacher` xem học viên ngoài lớp phân công (`403 UNASSIGNED_COHORT_DENIED`).
  - `teacher_assistant_agent`: bỏ qua `assigned_class_ids` giả mạo của non-admin.
  - `assessment_agent`: chặn `release_answer_key=True` cho `guest`/`student`.
- **Test & Evidence:** [`tests/test_mission_12_security_hardening.py`](file:///D:/quang_nguyen_ptit/zimwweb/tests/test_mission_12_security_hardening.py) (3/3 PASS) + [`tests/test_mission_13_blocker_closure.py`](file:///D:/quang_nguyen_ptit/zimwweb/tests/test_mission_13_blocker_closure.py) (`test_01`..`test_03` PASS trong batch **44/44**).
- **Environment:** Local FastAPI TestClient.
- **Remaining limitation:** `student_ctx` / `skill_records` / `ops_snapshot` vẫn có thể truyền bởi role hợp lệ cho chính phạm vi của họ nếu chưa hydrate 100% từ DB; `teacher_assistant_agent` vẫn giữ fallback demo khi DB rỗng.
