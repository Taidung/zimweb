# 12 — DEPLOYMENT & RUNTIME VERIFICATION

**Trạng thái:** `BLOCKED` cho Preview/Staging QA mới; `NOT_APPLICABLE` cho Production (không deploy Production).

## 1. Cấu hình triển khai hiện tại (0 VND)

- **Frontend:** Vercel Hobby (`frontend/`, build sạch `21/21` routes via `npm run build`).
- **Backend:** Render Free Web Service (`render.yaml`, `plan: free`, ephemeral disk).
- **Database:** Supabase Free (`nyljdgkmmfuthfioyscx`, PostgreSQL 17.12 GA).

## 2. Lý do chưa redeploy Preview trong Master Mission 12

1. `render.yaml` dùng gói `plan: free` không có persistent disk: nếu chưa apply `supabase/migrations/202612010001_student_activation_codes.sql` lên một Supabase QA project cô lập, Render sẽ dùng SQLite ephemeral trong container.
2. Không được phép apply migration chưa có phương án QA cô lập lên `nyljdgkmmfuthfioyscx` chứa cohort/demo dữ liệu thật.
3. Chưa thực hiện `git commit` / `git push` để giữ an toàn và bảo toàn nguyên vẹn toàn bộ working tree chưa commit của Project Owner.
