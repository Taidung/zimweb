# MISSION 11.1 — ACTIVATION CLOUD DURABILITY & CROSS-ROLE ACCEPTANCE

**Date:** 2026-12-01  
**Workspace:** `D:\quang_nguyen_ptit\zimwweb`  
**Acceptance Classification Summary:**
- `LOCAL_VERIFIED` (**PASS** — `15/15` activation/cloud/JWT pytest + `36/36` Vitest + `tsc=0` + `0` gitleaks)
- `QA_DATABASE_VERIFIED`: **`BLOCKED`** (No isolated QA Supabase project/branch provisioned separate from `nyljdgkmmfuthfioyscx`)
- `PREVIEW_VERIFIED`: **`BLOCKED`** (No isolated QA database; Render Free has ephemeral disk and `202612010001_student_activation_codes.sql` is unapplied to avoid mutating live DB)
- `BROWSER_E2E_VERIFIED`: **`BLOCKED`** (Blocked on isolated QA Supabase namespace so real cohort/orders are never polluted)
- `PRODUCTION_NOT_TESTED` (Zero Production deployments or live schema/data mutations)

**Final Verdict:** **`B — ACCEPTED WITH CONDITIONS`**

---

## 1. Baseline & Git State

- **Git `HEAD`:** `7b4d0c3279383a54bf263954f283dbf3c04be7cf` (`7b4d0c3 fix: unconditionally map non-existent gemini-3.5-flash to gemini-2.5-flash`)
- **Working Tree State:** `UNCOMMITTED` (all pre-existing uncommitted files preserved; zero `git commit`, `git push`, or deploy executed):
  - Modified: `AGENTS.md`, `TASK_QUEUE.md`, `frontend/src/app/courses/page.tsx`, `frontend/src/app/portal/student/page.tsx`, `services/ai_knowledge/agent_core.py`, `services/ai_knowledge/app.py`, `services/ai_knowledge/auth_service.py`, `services/ai_knowledge/models.py`, `services/ai_knowledge/skill_registry.py`
  - Untracked: `.agent/harness/logs/`, `data/activation_codes.sqlite3`, `data/agent_conversations.sqlite3`, `docs/audits/`, `docs/missions/mission-11/15_ACTIVATION_FLOW_HARDENING.md`, `docs/missions/mission-11/16_ACTIVATION_CLOUD_DURABILITY_AND_E2E.md`, `frontend/src/components/StudentActivationGate.tsx`, `services/ai_knowledge/activation_service.py`, `supabase/.temp/`, `supabase/migrations/202612010001_student_activation_codes.sql`, `tests/test_activation_cloud_and_jwt.py`, `tests/test_student_activation_flow.py`

---

## 2. Storage Architecture (Before vs. After)

| Aspect | Before (Mission 11 Initial) | After (Mission 11.1) |
| :--- | :--- | :--- |
| **Authoritative Mode** | Local SQLite only (`data/activation_codes.sqlite3`) | **Single-Authoritative** `supabase` (PostgreSQL + RPC) when `public.activation_codes` is deployed and probed, or controlled local `sqlite` fallback (`ACTIVATION_STORAGE_BACKEND=auto\|supabase\|sqlite`). **Zero dual-write split-brain.** |
| **Cloud Durability** | Ephemeral on Render Free (`plan: free`, no persistent disk) | `supabase` mode persists `activation_codes`, `student_course_unlocks`, and `activation_audit_logs` in Supabase PostgreSQL across Render restarts/replacements. |
| **Concurrency Atomicity** | Local SQLite `BEGIN IMMEDIATE` + `RLock` | PostgreSQL `SELECT ... FOR UPDATE` row-level lock inside `public.redeem_student_activation_code(...)` (`SECURITY DEFINER`) for multi-instance cloud deployments, plus `BEGIN IMMEDIATE` for local SQLite. |
| **Observability** | No mode indicator on status endpoint | `GET /api/v1/student/activation/status` includes `"storage_mode": "supabase" | "sqlite"`. |

---

## 3. PostgreSQL Schema & RLS ([`202612010001_student_activation_codes.sql`](file:///D:/quang_nguyen_ptit/zimwweb/supabase/migrations/202612010001_student_activation_codes.sql))

- **Tables Defined:**
  - `public.activation_codes`: `id` (`UUID` PK), `code_hash` (`TEXT UNIQUE`, SHA-256), `code_hint`, `order_code`, `course_id` (FK `public.courses(id)`), `student_email`, `student_user_id` (FK `auth.users(id)`), `issued_by` (FK `auth.users(id)`), `issued_at`, `expires_at`, `status` (`ISSUED`, `USED`, `EXPIRED`, `REVOKED`), `used_by_user_id`, `used_by_email`, `used_at`, `idempotency_key` (`UNIQUE`).
  - `public.student_course_unlocks`: PK `(user_id, course_id)`, `activation_code_id`, `order_code`, `unlocked_at`.
  - `public.activation_audit_logs`: `id`, `event_type`, `actor_user_id`, `actor_email`, `course_id`, `order_code`, `code_hint`, `detail`, `created_at`.
- **Deny-by-Default RLS:**
  - All 3 tables have `ENABLE ROW LEVEL SECURITY`.
  - `public.student_course_unlocks`: `Students read own course unlocks` (`FOR SELECT`, `auth.uid() = user_id`).
  - `public.activation_codes`: `Admins read activation codes` (`FOR SELECT`, `user_roles.role = 'admin'`).
  - `public.activation_audit_logs`: `Admins read activation audit logs` (`FOR SELECT`, `user_roles.role = 'admin'`).
  - Zero client `INSERT`/`UPDATE`/`DELETE` policies exist; all mutations execute exclusively via `service_role` or `public.redeem_student_activation_code(...)` (`REVOKE ALL ... FROM PUBLIC; GRANT EXECUTE ... TO service_role`).
- **Deployment Status of Migration:** `PLANNED` (not applied to live `nyljdgkmmfuthfioyscx` to protect live cohort/data).

---

## 4. JWT Verification Evidence ([`auth_service.py`](file:///D:/quang_nguyen_ptit/zimwweb/services/ai_knowledge/auth_service.py), [`test_activation_cloud_and_jwt.py`](file:///D:/quang_nguyen_ptit/zimwweb/tests/test_activation_cloud_and_jwt.py))

- `verify_supabase_jwt()` extracts `email_verified = bool(user_data.get("email_confirmed_at") or user_data.get("confirmed_at"))` directly from Supabase `/auth/v1/user` and attaches it to `UserProfile`.
- Verified via `test_03_jwt_email_verified_and_spoof_resistance` (`LOCAL_VERIFIED` using `httpx.Client` stub for `/auth/v1/user`):
  1. **Expired / invalid JWT** (`401` from `/auth/v1/user`) → `POST /api/v1/student/activation/unlock` returns **`401`**.
  2. **Unverified Supabase JWT** (`email_confirmed_at=None`, `confirmed_at=None`) with spoofed `email_verified: True` in JSON body → returns **`403`**.
  3. **Email/user spoofing** (`attacker@zimweb.vn` JWT sending `student_email` / `user_id` of target student in JSON body) → returns **`403`**.
  4. **Matching verified JWT** (`email_confirmed_at` present, matching email) → returns **`200`** (`unlocked: True`).
- **Live QA JWT Gap:** Real live Supabase Auth JWT issuance/redemption in an isolated QA environment remains `BLOCKED` (no isolated QA Supabase project).

---

## 5. Migration & Rollback Strategy

Documented directly in [`supabase/migrations/202612010001_student_activation_codes.sql`](file:///D:/quang_nguyen_ptit/zimwweb/supabase/migrations/202612010001_student_activation_codes.sql):
- **Preconditions:** `public.courses`, `public.user_roles`, and `auth.users` present.
- **Backup/Recovery:** Take logical `pg_dump --schema=public` before applying; migration is strictly additive (`IF NOT EXISTS`, `CREATE OR REPLACE`).
- **Idempotency:** Safe to re-run without side effects (`IF NOT EXISTS`, `DO $$ ... IF NOT EXISTS`, `ON CONFLICT (user_id, course_id) DO NOTHING`).
- **Rollback SQL:** `DROP FUNCTION IF EXISTS public.redeem_student_activation_code(TEXT, UUID, TEXT, UUID); DROP TABLE IF EXISTS public.activation_audit_logs; DROP TABLE IF EXISTS public.student_course_unlocks; DROP TABLE IF EXISTS public.activation_codes;`
- **Post-Migration Verification:** Query `pg_tables.rowsecurity` (`true` on all 3 tables) and `pg_proc.prosecdef` (`true` on `redeem_student_activation_code`).

---

## 6. QA Namespace

- **Status:** **`BLOCKED`** for live cloud QA (`nyljdgkmmfuthfioyscx` hosts real demo/pilot cohort `IELTS-5565-A/B` and `course_orders`).
- **Local Isolated Test Namespace (`LOCAL_VERIFIED`):** `tests/test_student_activation_flow.py` and `tests/test_activation_cloud_and_jwt.py` isolate every test case via `tmp_path` SQLite DBs and in-process `FakeSupabaseClient` / `httpx` stubs so zero live DB rows are touched.

---

## 7. Cross-Role E2E Evidence

| Scenario | Evidence Source | Classification |
| :--- | :--- | :---: |
| Admin issues code (hashed SHA-256 + audit + idempotency) | `test_03_admin_issues_hashed_code_with_audit_and_idempotency`, `test_02_supabase_mode_issue_idempotency_and_atomic_rpc_redemption` | `LOCAL_VERIFIED` |
| Student unlocks course & sees 4-skill `open_classes` (`<=8` seats, excludes `TEST_ONLY`/full) | `test_08_unlock_filters_open_classes_strictly` | `LOCAL_VERIFIED` |
| Student B rejected (`403`), reuse rejected (`409`), expired rejected (`410`), course A/B isolated | `test_05`, `test_06`, `test_07`, `test_09`, `test_11` | `LOCAL_VERIFIED` |
| Restart persistence across new `ActivationService` instance | `test_09_persists_across_backend_restart_and_prevents_reuse` | `LOCAL_VERIFIED` |
| DB fallback (`class_members` / `course_orders` `PAID` vs `PENDING`/`REFUNDED`) | `test_12_db_fallback_distinguishes_paid_vs_pending_and_enrolled_vs_dropped` | `LOCAL_VERIFIED` |
| Live Browser + Live QA Supabase + Preview end-to-end | Not executed without isolated QA Supabase branch | `BLOCKED` |

---

## 8. Concurrent Redemption Test

- **`test_10_concurrent_redemption_only_allows_one_winner` (`LOCAL_VERIFIED`):**
  - Executed `ThreadPoolExecutor(max_workers=6)` attempting simultaneous `redeem_code()` on the same activation code.
  - Result: **1 `SUCCESS`**, **5 `ALREADY_USED` (`FileExistsError` -> HTTP `409`)**.
- **Cloud Concurrency Design:** `public.redeem_student_activation_code` locks the `activation_codes` row via `SELECT ... FOR UPDATE` and updates atomically with `WHERE id = v_code.id AND status = 'ISSUED'`. (Runtime execution on live PostgreSQL awaits migration application in an isolated QA/Staging database.)

---

## 9. Preview Deployment Evidence

- **Status:** **`BLOCKED`** (`PREVIEW_VERIFIED: BLOCKED`).
- **Rationale:** Deploying uncommitted changes to Preview before applying `202612010001_student_activation_codes.sql` on an isolated QA Supabase project would leave Render Free using ephemeral SQLite on `/api/v1/student/activation/*`, which cannot pass cloud durability verification (`render.yaml` `plan: free` has no persistent disk). Per Mission 11.1 safety rules, no commit, push, or Preview deployment was executed.

---

## 10. Security Scan

- **`gitleaks dir` (`VERIFIED`):** Scanned `services/ai_knowledge/activation_service.py` (26.42 KB), `tests/test_activation_cloud_and_jwt.py` (10.42 KB), `supabase/migrations/202612010001_student_activation_codes.sql` (10.53 KB), `tests/test_student_activation_flow.py`, and `frontend/src/components/StudentActivationGate.tsx` → **`0` leaks found** (exit `0`).
- **Verification Suites (`VERIFIED`):**
  - `python -m pytest tests/test_student_activation_flow.py tests/test_activation_cloud_and_jwt.py -q` → **15 passed** in `37.07s` (exit `0`).
  - `npx tsc --noEmit` → exit `0`.
  - `npm run test` (Vitest) → **8/8 files, 36/36 tests passed** in `19.25s` (exit `0`).

---

## 11. Remaining Gaps

1. **Apply `202612010001_student_activation_codes.sql` in an isolated QA/Staging Supabase project** (Tier 3 owner approval required) and verify `storage_mode == "supabase"` end-to-end against real PostgreSQL + `FOR UPDATE` RPC concurrency.
2. **Execute live cross-role Playwright E2E** (Admin → Student A → Student B → Reload → Backend Restart) against the isolated QA environment and Preview deployment.
3. **Commit & Preview Deploy** once the isolated QA Supabase migration is approved and applied.

---

## 12. Final Acceptance Verdict

**`B — ACCEPTED WITH CONDITIONS`**

- **Satisfied (`LOCAL_VERIFIED`):** Single-authoritative `ActivationService` (`supabase` RPC / `sqlite` fallback), SHA-256 hashing, atomic concurrency & idempotency, real `email_verified` extraction from Supabase `/auth/v1/user`, deny-by-default PostgreSQL migration + RLS + `FOR UPDATE` RPC blueprint, `15/15` activation/cloud/JWT pytest, `36/36` Vitest, `tsc=0`, `0` gitleaks.
- **Blocking Conditions for `A` (`BLOCKED` / `PRODUCTION_NOT_TESTED`):** Live Supabase QA migration application (`QA_DATABASE_VERIFIED`), isolated QA Preview deployment (`PREVIEW_VERIFIED`), and live cross-role browser E2E (`BROWSER_E2E_VERIFIED`) require an isolated QA Supabase branch/project approved by the Project Owner.
