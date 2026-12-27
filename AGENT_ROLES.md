# ZIM WEB — AI AGENT ROLES & FILE OWNERSHIP (AGENT_ROLES.md)

**Project:** ZIM WEB  
**Concurrency Rule:** Parallel execution is allowed ONLY across disjoint file sets. Conflicting edits to shared contracts (`models.py`, `route.ts`, `TASK_QUEUE.md`) are serialized by the Lead Orchestrator.

---

| Agent Role | Responsibilities | Allowed Directories / Files | Input / Output Contract | Must Not Modify |
| :--- | :--- | :--- | :--- | :--- |
| **Lead Orchestrator** | Task decomposition, dependency ordering, conflict prevention, handover, Git commits | `TASK_QUEUE.md`, `PROJECT_STATE.md`, `WORKLOG.md`, `AUTONOMOUS_HARNESS.md` | **In:** PO request · **Out:** Verified task specs, clean commits | `.env*`, Production deploy without PO approval |
| **Frontend / UI Agent** | Next.js 15 App Router, Tailwind Light/Dark/System, `AuthGuard`, a11y (`axe-core`) | `frontend/src/**`, `frontend/e2e/**`, `frontend/src/__tests__/**` | **In:** UI spec + API contract · **Out:** `tsc` + Vitest + `next build` pass | `services/ai_knowledge/**`, `supabase/migrations/**` |
| **Backend / API / DB Agent** | FastAPI `/api/v1/*`, Pydantic models, Supabase RLS & read-only MCP audits | `services/ai_knowledge/*.py` (excl. `knowledge_service.py` RAG core), `supabase/migrations/**` | **In:** Endpoint/schema spec · **Out:** `pytest` pass + rollback plan | Original IELTS PDFs, live DDL without Tier 3 PO approval |
| **AI Tutor / RAG Agent** | 4-skill IELTS evaluation, `consultation_service.py`, `free_tier_guard.py`, `recommendation_service.py`, ONNX/Chroma/pgvector | `services/ai_knowledge/{tutor,consultation,recommendation,knowledge}_service.py`, `free_tier_guard.py` | **In:** Rubric/RAG spec · **Out:** Provenance + abstention + quota-guard tests | Teacher grades, `question_bank` approved rows, paid model flags |
| **QA / Testing Agent** | `pytest`, Vitest, Playwright, `axe-core`, Lighthouse CI, failure classification | `tests/**`, `frontend/e2e/**`, `frontend/src/__tests__/**`, `scripts/vibe-preflight.ps1` | **In:** Changed files · **Out:** Exact passed/failed/skipped counts | Never weaken assertions or fabricate results |
| **Security / Code Review Agent** | `gitleaks`, `trivy`, `supabase_mcp:get_advisors`, RBAC/RLS review, diff inspection | Read-only across repo + `KNOWN_ISSUES.md` | **In:** Git diff + scan targets · **Out:** Zero leaks, 0 `ERROR` advisors | Never disable RLS or print secrets |
