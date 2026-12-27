# Mission 10.1 — Risk Register & Remediation Roadmap

- **P0 Risks:** `0` confirmed (`VERIFIED` across `83/83` pytest + `11/11` `401` RBAC checks + zero secrets in client bundle).
- **P1 Risks (3):**
  1. `M10-GAP-01` (Teacher A 1-vs-8 roster) → Owner runs `scripts/supabase_readonly_reconciliation.sql` (`CP-01`).
  2. `M10-GAP-02` (Render Free ephemeral disk in `render.yaml`) → Migrate `BoundedConversationManager` to Supabase PostgreSQL `chat_messages` (`CP-02`).
  3. `M10-GAP-03` (Cross-portal write+read-back E2E) → Isolated test namespace (`CP-03`).
- **P2 Risks (4):** `M10-GAP-04` (Admin SQL reconciliation), `M10-GAP-05` (server-side DB context hydration), `M10-GAP-06` (physical mic + acoustic pronunciation), `M10-GAP-07` (live Gemini LLM eval).
- **Release Governance (Non-Defect):** `M10-GAP-09` (7 uncommitted local enhancement files).
