# 02 — CHAT STORAGE FAIL-CLOSED REVIEW (`GAP-02`)

## 1. Chính sách Fail-Closed đã triển khai ([`product_agents_suite.py`](file:///D:/quang_nguyen_ptit/zimwweb/services/ai_knowledge/product_agents_suite.py#L504-L530))

- **Single-authoritative (không dual-write):** `BoundedConversationManager` chỉ chạy `supabase` hoặc `sqlite`.
- **Development (`ENVIRONMENT=development`, mặc định local):** Cho phép `sqlite` (`data/agent_conversations.sqlite3`) nếu chưa có bảng Supabase.
- **Production / Staging / Preview / QA (`ENVIRONMENT in ("production", "staging", "preview", "qa")` hoặc `CHAT_STORAGE_BACKEND=supabase`):**
  - Bắt buộc `supabase_client` tồn tại **và** probe `public.agent_chat_sessions` thành công.
  - Nếu thiếu bảng hoặc connection timeout → **raise `RuntimeError("CLOUD_CHAT_PERSISTENCE_UNAVAILABLE: ...")`**, tuyệt đối **không** âm thầm fallback sang SQLite.

## 2. Bằng chứng kiểm thử (`VERIFIED` Local — [`test_mission_13_1_verification.py`](file:///D:/quang_nguyen_ptit/zimwweb/tests/test_mission_13_1_verification.py))

1. `test_01_fail_closed_when_supabase_table_missing_in_production`: `ENVIRONMENT=production` + bảng không tồn tại → raise `RuntimeError` (`PASS`).
2. `test_02_fail_closed_when_supabase_connection_times_out_in_qa`: `ENVIRONMENT=qa`, `CHAT_STORAGE_BACKEND=supabase` + `TimeoutError` → raise `RuntimeError` (`PASS`).
3. `test_03_development_sqlite_persists_across_restart_and_isolates_users`: `ENVIRONMENT=development` + restart instance mới → giữ nguyên lịch sử và chặn cross-user (`ConversationOwnershipError`) (`PASS`).
4. Pagination (`limit`/`offset`), `idempotency_key`, và Supabase mode đã pass trong `test_05_gap02_conversation_manager_supabase_mode_ownership_and_pagination` (`test_mission_13_blocker_closure.py`).
