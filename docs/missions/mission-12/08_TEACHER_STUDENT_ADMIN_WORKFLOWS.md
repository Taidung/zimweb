# 08 — TEACHER, STUDENT & ADMIN WORKFLOWS

| Vai trò | Luồng cốt lõi | Bằng chứng thực tế | Trạng thái | Ghi chú / Tồn đọng |
| :--- | :--- | :--- | :---: | :--- |
| **Student** | Placement 30m, xem khóa học, đăng ký/xác thực email, nhập mã kích hoạt, xem `open_classes`, dùng AI Tutor/Coach | `18/18` pytest + `36/36` Vitest + `21/21` Next build | `PARTIALLY_VERIFIED` | Live Supabase activation + Playwright QA branch `BLOCKED` |
| **Teacher** | Xem lớp/roster, điểm danh, lesson plan draft (`PROPOSED`), trả bài, ghi chú, tách biệt AI (`auto_sync_to_ai_center=False`) | Review độc lập xác nhận ZIM-12 **PASS**; đã vá `assigned_class_ids` bypass | `PARTIALLY_VERIFIED` | `GAP-01`: sai lệch contract `saveLessonPlan`, `returnSubmissionForRevision`, `addTeacherNotes` trong `data-service.ts` |
| **Admin** | Quản lý học viên/giáo viên/lớp/đơn hàng, cấp mã kích hoạt, audit logs, Admin Assistant | `POST /issue-activation-code` + `GET /admin/activation/audit-logs` PASS (`pytest`) | `PARTIALLY_VERIFIED` | `GAP-01`: sai lệch contract `createCourse`, `createLesson`, `createAdminQuestion`, `createAdminClass` (`days_of_week` vs `days`) |
