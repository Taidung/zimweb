# 03 — PYTEST REGRESSION & TEST INFRASTRUCTURE

## 1. Cấu hình `pytest.ini`

- Đã bổ sung marker `live: Tests requiring live external Gemini or Supabase network services` vào [`pytest.ini`](file:///D:/quang_nguyen_ptit/zimwweb/pytest.ini#L10).
- Tổng số test thu thập toàn repo (`python -m pytest tests/ --collect-only -q`): **`378 tests collected in 9.53s`**.

## 2. Kết quả chạy sau các bản sửa Mission 13.1 (`VERIFIED`)

| Lệnh | Collected / Selected | Passed | Failed | Skipped | Errors | Duration |
| :--- | :---: | :---: | :---: | :---: | :---: | :---: |
| `python -m pytest tests/test_mission_13_1_verification.py tests/test_mission_13_blocker_closure.py tests/test_mission_12_security_hardening.py tests/test_student_activation_flow.py tests/test_activation_cloud_and_jwt.py tests/test_class_scheduling_and_allocation.py -q` | 47 | **47** | 0 | 0 | 0 | `57.05s` |
| `python -m pytest -m "not live" tests/test_mission_13_1_verification.py -q` | 3 | **3** | 0 | 0 | 0 | `0.15s` |

## 3. Ghi nhận về Full Legacy Suite (`PARTIALLY_VERIFIED`)

- Ở lần chạy toàn bộ `python -m pytest tests/ -q` trước bản vá Mission 13: đạt ~69% với **2 failures (`F...F` ~55%)** và treo >300s (đã hủy). Các file test legacy gọi mạng Gemini/Supabase trực tiếp (`test_mission_6_e2e_live_verification.py`, `test_mission_5_cloud_persistence.py`, v.v.) hiện chưa gắn `@pytest.mark.live` hàng loạt trên từng file cũ; cần gắn dần để `pytest -m "not live"` chạy toàn bộ 378 tests không chạm mạng ngoài.
