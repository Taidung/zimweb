# 04 — FRONTEND & UX ACCEPTANCE

**Trạng thái tổng thể:** `PARTIALLY_VERIFIED` (Build & Unit/Component tests `VERIFIED`; Live Multi-Role Browser E2E `BLOCKED`)

## 1. Kết quả kiểm chứng kỹ thuật

| Kiểm tra | Lệnh | Kết quả | Trạng thái |
| :--- | :--- | :--- | :---: |
| **TypeScript Typecheck** | `npx tsc --noEmit` | Exit code `0` | `VERIFIED` |
| **Vitest Unit & Component** | `npm run test` | **8/8 files, 36/36 tests passed** (`6.63s`) | `VERIFIED` |
| **Next.js Production Build** | `npm run build` | **21/21 routes** compiled cleanly (`0` errors, có ESLint warnings không chặn build) | `VERIFIED` |

## 2. Hoàn thiện giao diện & luồng Student Activation

- [`StudentActivationGate.tsx`](file:///D:/quang_nguyen_ptit/zimwweb/frontend/src/components/StudentActivationGate.tsx) và [`portal/student/page.tsx`](file:///D:/quang_nguyen_ptit/zimwweb/frontend/src/app/portal/student/page.tsx):
  - Loại bỏ prop `authToken` vốn bị truyền `null`, dùng `apiRequest()` gắn JWT thực và `getApiBaseUrl()`.
  - Hiển thị trạng thái loading, lỗi `401`/mạng bằng tiếng Việt kèm nút **Thử lại**.
  - Cung cấp nút chuyển hướng `/courses` (**Khám phá khóa học**) và `/placement` (**Làm bài test đầu vào**) khi chưa kích hoạt, cùng nút **Đóng** cho banner lớp trống.
- **Vấn đề tồn đọng (`GAP-01`):** Review độc lập ghi nhận 13 điểm lệch contract trong `frontend/src/lib/data-service.ts` (ví dụ `createCourse`, `createLesson`, `createAdminQuestion`, `saveLessonPlan`, `createAdminClass` gửi `days_of_week` thay vì `days`, `joinClassWaitlist` thiếu `student_id`) cần đồng bộ trước khi mở vận hành Admin/Teacher CRUD đầy đủ.
