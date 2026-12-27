# Mission 10 — Test Evidence Inventory (Separated by Environment)

| Suite / Check | Environment | Command | Result | Scope Boundary |
| :--- | :--- | :--- | :--- | :--- |
| Frontend TypeScript | Local | `npx tsc --noEmit` | `0 errors` (`exit 0`) | Static type safety only |
| Frontend Vitest | Local (jsdom) | `npm run test -- --run` | `36 passed` (`8` files) | Component/unit mocks |
| Backend Product Eval & Runtime Security | Local (`TestClient` + SQLite `tmp_path`) | `pytest tests/ai_agent_product_eval/ -q` | `83 passed` (`3.06s`) | Deterministic logic, RBAC, ownership, HITL previews |
| Backend Deep Runtime & Rule 3.7 | Local | `pytest backend/tests/ai/test_deep_runtime_120.py backend/tests/ai/test_four_skill_class_rule.py -q` | `130 passed` | Local deterministic |
| Browser E2E (Local `localhost:3000`) | Local Chromium | Browser subagent (`cbf93c61`) | `7/9 PASS`, `1 FAIL` (subsequently fixed), `1 BLOCKED` | Admin/Teacher/Student login, 4 Agent launchers, headless Speaking |
| Render Cloud Health | Cloud | `GET https://zimweb-oww3.onrender.com/readyz` | `200 OK` (`database_connected: true`, `rag_ready: true`) | Cloud liveness |
| Live Supabase Write/Read-Back E2E | Cloud | `NOT RUN` | `BLOCKED` | Requires isolated test namespace (`CP-03`) |
| External Gemini LLM Judge | Cloud | `NOT RUN` | `BLOCKED` | Quota unavailable (`0 VND` policy) |
