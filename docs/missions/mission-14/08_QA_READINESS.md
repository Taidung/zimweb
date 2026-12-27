# 08 — QA READINESS

- **Trạng thái QA Database:** **`BLOCKED`** — Workspace chưa có Supabase QA project/branch độc lập khỏi `nyljdgkmmfuthfioyscx`.
- **Migrations sẵn sàng (`PLANNED`, chưa apply lên live DB):**
  1. `supabase/migrations/202611280001_agent_chat_persistence.sql`
  2. `supabase/migrations/202612010001_student_activation_codes.sql`
- **Checklist biến môi trường QA/Preview (không chứa giá trị secret):**
  - `ENVIRONMENT=preview` (hoặc `qa`)
  - `ALLOW_DEV_AUTH_HEADERS=false`
  - `ACTIVATION_STORAGE_BACKEND=supabase`
  - `CHAT_STORAGE_BACKEND=supabase`
  - `NEXT_PUBLIC_SUPABASE_URL`, `NEXT_PUBLIC_SUPABASE_PUBLISHABLE_KEY`, `SUPABASE_SERVICE_ROLE_KEY` (của QA project mới)
  - `BACKEND_API_URL`, `NEXT_PUBLIC_API_URL`, `GEMINI_API_KEY`
