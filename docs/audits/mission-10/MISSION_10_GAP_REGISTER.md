# Mission 10 — Consolidated GAP Register (Ranked by Impact)

| ID | Priority | Module | Observed Behavior | Expected Behavior | Approval Required? |
| :--- | :---: | :--- | :--- | :--- | :---: |
| **M10-GAP-01** | **P1** | Teacher Portal / Supabase (`class_members`) | `teacher_a@zimweb.vn` sees 1 QA row (`Học viên QA1` in `IELTSA`) under live RLS. | Teacher A sees all 8 Cohort A students (`student_a1..a8`) in `IELTS-5565-A`. | YES (`CP-01`) |
| **M10-GAP-02** | **P1** | Cloud Chat Persistence (`RC-04`) | `BoundedConversationManager` uses local SQLite (`data/agent_conversations.sqlite3`), which is wiped on Render/Vercel sleep/redeploy. | Durable Supabase PostgreSQL `chat_sessions` / `chat_messages` with RLS ownership. | YES (`CP-02`) |
| **M10-GAP-03** | **P1** | Cross-Portal Write+Read-Back E2E | Admin→Teacher→Student write E2E not yet executed against live DB. | Full write+read-back E2E verified in isolated test namespace. | YES (`CP-03`) |
| **M10-GAP-04** | **P2** | Admin Analytics SQL Reconciliation | Live SQL-to-chart reconciliation blocked locally by absent `SUPABASE_SERVICE_ROLE_KEY`. | Independent SELECT reconciliation run in Supabase SQL Editor. | Owner SQL run |
| **M10-GAP-05** | **P2** | Server-Side DB Context Hydration (`RC-02`) | `/api/v1/agents/execute` accepts optional payload context fields. | Mandatory server-side DB context hydration for authenticated callers. | No (backend) |
| **M10-GAP-06** | **P2** | Speaking Physical Mic & Acoustic Scorer | Headless Speaking tested (`Pronunciation: NOT_ASSESSED`). | Physical mic browser upload + acoustic pronunciation pipeline. | Owner mic test |
| **M10-GAP-07** | **P2** | External Gemini LLM Quality Eval | `83/83` deterministic tests PASS; live LLM judge `NOT RUN`. | Live model evaluation when quota is available. | Quota/budget |
| **M10-GAP-08** | **P3** | Teacher `/intelligence` 503 on Local | `GET /api/v1/teacher/classes/.../intelligence` returned `503` locally without service key. | Graceful degraded state or authenticated Supabase client fallback. | No |
| **M10-GAP-09** | **P3** | Uncommitted Local Enhancements | 7 modified files (`AppShell`, `RoleSidebar`, `Topbar`, `product_agents_suite.py`, tests) not yet committed/deployed to Preview. | Commit, push, and deploy Vercel Preview after Owner review. | Owner approval |
