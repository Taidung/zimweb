# 07 — BACKEND REGRESSION

## 1. Kết quả chạy kiểm thử sau các bản vá Mission 13

- **Targeted Blocker Closure + Security + Activation + Cloud/JWT + Scheduling Suite (`VERIFIED`):**
  - Lệnh: `python -m pytest tests/test_mission_13_blocker_closure.py tests/test_mission_12_security_hardening.py tests/test_student_activation_flow.py tests/test_activation_cloud_and_jwt.py tests/test_class_scheduling_and_allocation.py -q`
  - Kết quả: **44 passed, 0 failed, 0 skipped** trong **`48.80s`** (exit code `0`).
  - Phân bổ: `5` (Mission 13 blocker closure) + `3` (Mission 12 security) + `12` (Activation flow) + `3` (Cloud & JWT) + `21` (Class scheduling & Rule 3.7).

## 2. Ghi nhận về Full Legacy Suite (`PARTIALLY_VERIFIED`)

- Ở lần chạy `python -m pytest tests/ -q` trước bản vá Mission 13 (Mission 12 baseline), suite chạy tới ~69% với **2 failures (`F...F` ~55%)** rồi treo >300s (đã hủy task).
- **Trạng thái:** Không giả định full legacy suite PASS; các test không chạy hết do test cũ gọi mạng live Gemini/Supabase cần tách marker `@pytest.mark.live` ở đợt dọn dẹp tiếp theo.
