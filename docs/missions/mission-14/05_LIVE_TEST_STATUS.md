# 05 — LIVE TEST STATUS

- **Các file test đã gắn `pytestmark = pytest.mark.live` (không xóa test, không giảm assertion):**
  - [`tests/test_mission_5_cloud_persistence.py`](file:///D:/quang_nguyen_ptit/zimwweb/tests/test_mission_5_cloud_persistence.py) (5 tests ghi/đọc Supabase Cloud).
  - [`tests/test_mission_6_e2e_live_verification.py`](file:///D:/quang_nguyen_ptit/zimwweb/tests/test_mission_6_e2e_live_verification.py) (live Supabase E2E journeys).
  - [`tests/test_mission_83_84_pgvector_parity_and_rollback.py`](file:///D:/quang_nguyen_ptit/zimwweb/tests/test_mission_83_84_pgvector_parity_and_rollback.py) (live Supabase `pgvector` RPC).
- **Trạng thái chạy `pytest -m live`:** **`BLOCKED`** — Chưa có QA Supabase project cô lập khỏi `nyljdgkmmfuthfioyscx`, nên không chạy live write tests lên hệ thống chứa dữ liệu thật.
