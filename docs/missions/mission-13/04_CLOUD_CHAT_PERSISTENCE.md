# 04 — CLOUD CHAT PERSISTENCE (`GAP-02`)

- **Severity:** P1
- **Root cause:** `BoundedConversationManager` chỉ ghi SQLite local (`data/agent_conversations.sqlite3`), chưa hỗ trợ `public.agent_chat_sessions` / `agent_chat_messages` (`202611280001_agent_chat_persistence.sql`), chưa truyền `idempotency_key` từ `app.py`, và chưa nhận `supabase_client` tại runtime.
- **File/Function:** [`product_agents_suite.py`](file:///D:/quang_nguyen_ptit/zimwweb/services/ai_knowledge/product_agents_suite.py#L486-L708), [`app.py`](file:///D:/quang_nguyen_ptit/zimwweb/services/ai_knowledge/app.py).
- **Change made:** Nâng cấp `BoundedConversationManager` thành single-authoritative (`storage_mode`: `"supabase"` khi probe `agent_chat_sessions` thành công, ngược lại `"sqlite"` — không dual-write); bổ sung `limit`/`offset` pagination, `caller_role`, `idempotency_key`, kiểm tra sở hữu `owner_user_id`, và bind `supabase_client` trong `app.py`.
- **Test & Evidence:** `test_05_gap02_conversation_manager_supabase_mode_ownership_and_pagination` PASS (trong batch **44/44**).
- **Environment:** Local + Fake Supabase Stub.
- **Remaining limitation:** Live Supabase `agent_chat_sessions` / `agent_chat_messages` chưa được kiểm chứng trực tiếp vì `202611280001` chưa apply lên QA Supabase cô lập (`BLOCKED`).
