# 02 — ADMIN & TEACHER API CONTRACT (`GAP-01`)

- **Severity:** P1
- **Root cause:** 11+ hàm gọi API trong [`frontend/src/lib/data-service.ts`](file:///D:/quang_nguyen_ptit/zimwweb/frontend/src/lib/data-service.ts) lệch tên trường hoặc gửi JSON body thay vì query params so với `models.py` / `app.py` gây `422 Unprocessable Entity`.
- **File/Function:** `joinClassWaitlist`, `createCourse`, `createLesson`, `createAdminQuestion`, `generateAIQuestionProposal`, `reviewAIQuestionProposal`, `saveLessonPlan`, `generateAILessonPlanDraft`, `returnSubmissionForRevision`, `addTeacherNotes`, `createAdminClass`.
- **Change made:** Đồng bộ 100% tên trường (`slug`, `target_band_range`, `module_id`, `primary_skill`, `target_level`, `question_type`, `prompt_text`, `reviewer_notes`, `learning_objectives`, `guidance_notes`, `student_id`, `timetable.days`, `max_students <= 8`) và chuyển `generateAIQuestionProposal` / `generateAILessonPlanDraft` sang query params.
- **Test & Evidence:** `npx tsc --noEmit` (exit `0`), `npm run test` (**36/36 Vitest PASS**), `npm run build` (**21/21 routes**); Independent Security Reviewer (`5fab134e`) xác nhận **PASS**.
- **Environment:** Local Frontend Build + Typecheck.
- **Remaining limitation:** Chưa chạy round-trip CRUD trực tiếp trên QA Supabase branch cô lập (`BLOCKED`).
