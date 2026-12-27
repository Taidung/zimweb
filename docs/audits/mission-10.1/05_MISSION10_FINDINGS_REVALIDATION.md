# Mission 10.1 — Revalidation of Mission 10 Findings (9 GAPs)

| ID | Mission 10 Claim | Mission 10.1 Verdict | Deep Evidence |
| :--- | :--- | :---: | :--- |
| **M10-GAP-01** | Teacher A sees 1 QA student (`IELTSA`) | **`CONFIRMED`** (`INCONCLUSIVE` root cause) | Both `business_operations_service.py` (L413, L1817) and `data-service.ts` (L268) query `class_members`; live SQL needed to distinguish missing rows vs RLS filtering. |
| **M10-GAP-02** | SQLite persistence is ephemeral on Render/Vercel | **`CONFIRMED`** | `render.yaml` declares `plan: free` with **zero `disk:` mount** → `/app/data/agent_conversations.sqlite3` is wiped on container sleep/redeploy. |
| **M10-GAP-03** | No full cross-portal write/read-back E2E | **`CONFIRMED`** | Prohibited against live user tables without isolated namespace (`CP-03`). |
| **M10-GAP-04** | Admin Analytics not SQL-reconciled | **`CONFIRMED` / `BLOCKED`** | Local `.env` intentionally omits `SUPABASE_SERVICE_ROLE_KEY`. |
| **M10-GAP-05** | `/api/v1/agents/execute` accepts optional payload context | **`CONFIRMED`** | Verified in `services/ai_knowledge/app.py` L750, L752, L778, L818 (`verified.user_id` is server-enforced, but `student_ctx`/`skill_records`/`ops_snapshot` remain optional payload fields). |
| **M10-GAP-06** | Speaking has no real acoustic pronunciation scorer | **`CONFIRMED`** | Returns honest `Pronunciation: NOT_ASSESSED` (`VERIFIED` in headless browser trace). |
| **M10-GAP-07** | Live Gemini eval blocked by quota | **`CONFIRMED`** | Zero external LLM calls executed (`0 VND`). |
| **M10-GAP-08** | Teacher `/intelligence` 503 on local | **`CONFIRMED`** | Observed `HTTP 503` in local browser trace (`cbf93c61`) when service key absent locally. |
| **M10-GAP-09** | 7 uncommitted files | **`CORRECTED`** | Reclassified from product defect to **Release Governance** item (safe local enhancements awaiting Owner commit approval). |
