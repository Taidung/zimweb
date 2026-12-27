# 11 — TEST & E2E EVIDENCE

| Bộ kiểm thử | Lệnh thực thi | Kết quả quan sát trực tiếp | Trạng thái |
| :--- | :--- | :--- | :---: |
| **Mission 12 Security + Activation + Cloud + JWT** | `python -m pytest tests/test_mission_12_security_hardening.py tests/test_student_activation_flow.py tests/test_activation_cloud_and_jwt.py -q` | **18 passed** (`30.72s`, exit `0`) | `VERIFIED` |
| **Activation + Mission 120B + Mission 121** | `python -m pytest tests/test_student_activation_flow.py tests/test_mission_120b_persistence_safety.py tests/test_mission_121_e2e_business_acceptance.py -q` | **21 passed** (`75.65s`, exit `0`) | `VERIFIED` |
| **Frontend TypeScript** | `npx tsc --noEmit` (trong `frontend/`) | Exit `0` | `VERIFIED` |
| **Frontend Vitest** | `npm run test` (trong `frontend/`) | **8/8 files, 36/36 passed** (`6.63s`, exit `0`) | `VERIFIED` |
| **Frontend Production Build** | `npm run build` (trong `frontend/`) | **21/21 routes** compiled, exit `0` | `VERIFIED` |
| **Full Backend Pytest (`tests/`)** | `python -m pytest tests/ -q` | Chạy tới ~69% thấy **2 failures (`F...F` ~55%)** rồi treo >300s (đã kill `task-214`) | `PARTIALLY_VERIFIED` |
| **Cross-Role Live Browser E2E (Playwright)** | `frontend/e2e/portals.spec.ts` | Không chạy ghi dữ liệu thật vì chưa có QA Supabase project cô lập khỏi `nyljdgkmmfuthfioyscx` | `BLOCKED` |
