# 16 — HANDOVER & OPERATIONS GUIDE

## 1. Khởi chạy môi trường phát triển Local

### Backend (FastAPI)
```powershell
cd D:\quang_nguyen_ptit\zimwweb
python -m uvicorn services.ai_knowledge.app:app --host 127.0.0.1 --port 8000 --reload
```
- Kiểm tra health: `GET http://127.0.0.1:8000/healthz` và `/readyz`.
- Biến môi trường khuyến nghị trên Cloud/Production:
  - `ENVIRONMENT=production`
  - `ALLOW_DEV_AUTH_HEADERS=false`
  - `ACTIVATION_STORAGE_BACKEND=supabase` (sau khi apply migration `202612010001`).

### Frontend (Next.js 15+)
```powershell
cd D:\quang_nguyen_ptit\zimwweb\frontend
npm run dev
```
- Chạy kiểm tra chất lượng trước khi commit:
  - `npx tsc --noEmit`
  - `npm run test`
  - `npm run build`
  - `python -m pytest tests/test_mission_12_security_hardening.py tests/test_student_activation_flow.py tests/test_activation_cloud_and_jwt.py -q`

## 2. Quy trình kích hoạt Production / Staging an toàn (Dành cho Project Owner)

1. Tạo một **Supabase QA/Staging branch** tách biệt hoàn toàn khỏi dữ liệu pilot thật.
2. Sao lưu logical dump trước khi apply migration:
   - `202611280001_agent_chat_persistence.sql`
   - `202612010001_student_activation_codes.sql`
3. Chạy kiểm tra hậu migration (`pg_tables.rowsecurity = true`, `pg_proc.prosecdef = true`).
4. Review git diff hiện tại, commit theo nhóm logic, push và chạy Playwright E2E trên Preview trước khi cân nhắc Production.
