# 04 — FULL NON-LIVE BACKEND REGRESSION

- **Lệnh thực thi:** `python -m pytest -m "not live" tests/ -q`
- **Kết quả đầy đủ (chạy tới kết thúc, 0 treo):**
  - **Collected:** `381`
  - **Deselected (`live`):** `13` (`test_mission_5_cloud_persistence.py`, `test_mission_6_e2e_live_verification.py`, `test_mission_83_84_pgvector_parity_and_rollback.py`)
  - **Passed:** **`365`**
  - **Failed:** **`3`**
  - **Skipped:** `0`
  - **Errors:** `0`
  - **Duration:** **`262.51s`** (`0:04:22`)
  - **Timeout:** Không có test nào bị timeout.

## Chi tiết 3 Test Failures (Tồn đọng sẵn từ thay đổi `agent_core.py` / `skill_registry.py` trước Mission 11)

1. `tests/test_mission_112_multi_agent_platform.py::TestMission112NineMandatoryScenarios::test_scenarios_02_to_08_public_admission_placement_and_ielts_skills` — `AssertionError`: câu trả lời `PLACEMENT_TEST` từ `assessment_agent` không còn chứa chuỗi `"NOT_ASSESSED"` trong `reply`.
2. `tests/test_mission_112_multi_agent_platform.py::TestMission112QuantitativeEvaluationHarness::test_run_benchmark_and_record_quantitative_metrics` — cùng nguyên nhân trên (`PLACEMENT_TEST` thiếu `"NOT_ASSESSED"`).
3. `tests/test_zero_cost_guard.py::test_4_to_7_14_quota_429_resource_exhausted_timeout_network_and_rag_fallback` — `AssertionError`: `res.used_rag` trả `False` thay vì `True` khi `QUOTA_EXCEEDED` với `sample_rag` được monkeypatch.
