# 06 — QA ENVIRONMENT STATUS

- **Kiểm tra thực tế:**
  - `supabase/.temp/project-ref`: rỗng / không có project QA riêng được link.
  - Project Supabase duy nhất đang cấu hình trong workspace là `nyljdgkmmfuthfioyscx` (chứa dữ liệu pilot/demo `IELTS-5565-A/B` và `course_orders`).
- **Quyết định Governance:**
  - **KHÔNG** apply `202611280001_agent_chat_persistence.sql` hay `202612010001_student_activation_codes.sql` lên `nyljdgkmmfuthfioyscx`.
  - **KHÔNG** chạy Browser E2E ghi dữ liệu thử nghiệm lên `nyljdgkmmfuthfioyscx`.
  - Đánh dấu **Cloud Verification & Live Browser E2E = `BLOCKED`** cho tới khi Project Owner tạo một Supabase QA project/branch độc lập.
