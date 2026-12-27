# 08 — SIX AI AGENTS REGRESSION

| Agent ID | Kiểm chứng sau `GAP-05` & `GAP-02` | Trạng thái |
| :--- | :--- | :---: |
| `admission_agent` | Bỏ qua `catalog_courses` giả mạo (`test_03` PASS); không tự xác nhận thanh toán | `VERIFIED` (Local) |
| `ielts_tutor_agent` | Bỏ qua `retrieved_chunks` giả mạo (`test_03` PASS); `has_audio` dựa trên `audio_url`/`audio_storage_path` | `VERIFIED` (Local) |
| `learning_coach_agent` | Chặn `student` xem `target_student_id` khác (`403`); chặn `teacher` xem học viên ngoài lớp (`403`) | `VERIFIED` (Local) |
| `teacher_assistant_agent` | Bỏ qua `assigned_class_ids` giả mạo; `auto_sync_to_ai_center=False`, `requires_teacher_approval=True` | `VERIFIED` (Local) |
| `assessment_agent` | Chặn `release_answer_key=True` cho `guest`/`student` (`test_01` Mission 12 PASS); speaking không có audio giữ `NOT_ASSESSED` | `VERIFIED` (Local) |
| `admin_assistant_agent` | Chặn non-admin (`403`); `/api/v1/agents/invoke` kiểm tra schema nghiêm ngặt | `VERIFIED` (Local) |

- Lưu ý: Toàn bộ 6 Agent giữ nguyên mission, permission matrix và workflow riêng biệt, không bị gộp thành một chatbot chung.
