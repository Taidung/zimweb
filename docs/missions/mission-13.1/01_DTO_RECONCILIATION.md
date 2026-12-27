# 01 — DTO RECONCILIATION (13 FINDINGS)

Đối chiếu trực tiếp 13 phát hiện từ Independent Review Mission 12 (`75d94890`) với 11 hàm đã sửa ở Mission 13 trong [`frontend/src/lib/data-service.ts`](file:///D:/quang_nguyen_ptit/zimwweb/frontend/src/lib/data-service.ts):

| # | Original Finding | Function | Root Cause | Fix | Test | Final Status |
| :---: | :--- | :--- | :--- | :--- | :--- | :---: |
| 1 | Thiếu `slug`, `target_band_range` (`422`) | `createCourse` | Gửi `course_code`, `target_band` | Tạo `slug`, gửi `target_band_range` | `tsc`, `next build`, Review `5fab134e` | `FIXED_IN_M13` |
| 2 | Thiếu `module_id`, `slug` (`422`) | `createLesson` | Gửi `course_id`, `order_index`, `skill` | Gửi `module_id`, `slug`, `primary_skill` (fallback `courseId` nếu thiếu `moduleId`) | `tsc`, `next build`, Review `5fab134e` | `FIXED_WITH_WARNING` |
| 3 | Thiếu `target_level`, `question_type`, `prompt_text` (`422`) | `createAdminQuestion` | Gửi `question_id`, `prompt` | Chuẩn hóa `difficulty`, gửi đủ `target_level`, `question_type`, `prompt_text`, `answer_key` | `tsc`, `next build`, Review `5fab134e` | `FIXED_IN_M13` |
| 4 | Gửi JSON body thay query params (`422`) | `generateAIQuestionProposal` | Endpoint nhận query params `skill`, `topic` | Chuyển sang `URLSearchParams` trên URL | `tsc`, `next build`, Review `5fab134e` | `FIXED_IN_M13` |
| 5 | Gửi `edited_question` bị bỏ qua | `reviewAIQuestionProposal` | Backend nhận `reviewer_notes` | Map `editedQuestion` sang `reviewer_notes` | `tsc`, `next build`, Review `5fab134e` | `FIXED_IN_M13` |
| 6 | Thiếu `learning_objectives` (`422`) | `saveLessonPlan` | Gửi `title`, `outline`, `materials` | Map sang `learning_objectives` & `teaching_materials` | `tsc`, `next build`, Review `5fab134e` | `FIXED_IN_M13` |
| 7 | Gửi JSON body thay query param `topic` (`422`) | `generateAILessonPlanDraft` | Backend nhận query param `topic` | Chuyển sang `?topic=...` trên URL | `tsc`, `next build`, Review `5fab134e` | `FIXED_IN_M13` |
| 8 | Thiếu `guidance_notes` (`422`) | `returnSubmissionForRevision` | Gửi `reason`, `criteria_feedback` | Gửi `reason` & `guidance_notes` | `tsc`, `next build`, Review `5fab134e` | `FIXED_IN_M13` |
| 9 | Thiếu `student_id` trong body (`422`) | `addTeacherNotes` | Chỉ đặt `studentId` ở path | Bổ sung `student_id` vào JSON body | `tsc`, `next build`, Review `5fab134e` | `FIXED_IN_M13` |
| 10 | Gửi `timetable.days_of_week` thay `days` | `createAdminClass` | Backend `TimetableSchedule` dùng `days` | Đổi sang `timetable.days` & giới hạn `max_students <= 8` | `tsc`, `next build`, Review `5fab134e` | `FIXED_IN_M13` |
| 11 | Thiếu `student_id` (`422`) | `joinClassWaitlist` | `JoinWaitlistRequest` yêu cầu `student_id` | Thêm tham số `studentId` và gửi `student_id` | `tsc`, `next build`, Review `5fab134e` | `FIXED_IN_M13` |
| 12 | `updateAdminStudent` / `updateAdminTeacher` mất trường khi lưu DB | `updateAdminStudent`, `updateAdminTeacher` | Backend `app.py:1842` / `business_operations_service.py` chưa lưu `current_band`, `phone`, `credentials`, `ielts_overall` | Chưa sửa trong M13 | Chưa test round-trip DB | **`OPEN`** |
| 13 | Hardcoded pilot fallback (`5.5`/`6.5`, `durationWeeks: 12`, `ielts_overall: 8.5`) | `fetchTeacherClassesData`, `fetchAdminPilotStats`, `list_teachers` | Dữ liệu fallback pilot tĩnh khi DB thiếu/lỗi | Chưa xóa để giữ tương thích demo | Audit mã nguồn | **`OPEN`** |

**Kết luận:** **11/13** DTO findings đã được đồng bộ tại `data-service.ts` (không đánh dấu 13/13 vì 2 finding backend/fallback #12 và #13 vẫn `OPEN`).
