# Mission 10 — Prioritized Remediation Roadmap (Read-Only Proposal — Not Executed)

1. **Step 1 (P1 — Owner SQL Run, `CP-01`):** Run `scripts/supabase_readonly_reconciliation.sql` in Supabase SQL Editor (`nyljdgkmmfuthfioyscx`) to resolve `M10-GAP-01` (Teacher A 8-student roster) and `M10-GAP-04` (Admin KPI-to-SQL reconciliation).
2. **Step 2 (P1 — Cloud Persistence, `CP-02`):** Migrate `BoundedConversationManager` from SQLite to Supabase PostgreSQL `chat_sessions` / `chat_messages` with RLS ownership (`M10-GAP-02`).
3. **Step 3 (P2 — Server-Side Context, `M10-GAP-05`):** Replace optional client payload context in `POST /api/v1/agents/execute` with mandatory server-side DB hydration.
4. **Step 4 (P1 — Isolated E2E, `CP-03`):** Execute full Admin → Teacher → Student write+read-back Browser E2E on an isolated test namespace (`M10-GAP-03`) + physical mic Speaking test (`M10-GAP-06`).
5. **Step 5 (P3 — Preview Release, `M10-GAP-09`):** Commit & deploy the Light Mode + Admin/Teacher Assistant upgrades to Vercel Preview upon Owner approval.
