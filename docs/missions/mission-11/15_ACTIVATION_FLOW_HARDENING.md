# MISSION 11 — ACTIVATION FLOW HARDENING & CROSS-ROLE E2E

**Date:** 2026-12-01  
**Workspace:** `D:\quang_nguyen_ptit\zimwweb`  
**Scope:** Student Activation Code Persistence, Identity & Email Verification, DB Fallback Isolation, Open-Classes Filtering, Concurrency/Idempotency, and Cross-Role Verification  

---

## 1. Source Files Changed

| File | Change Summary | Status |
| :--- | :--- | :---: |
| [`services/ai_knowledge/activation_service.py`](file:///D:/quang_nguyen_ptit/zimwweb/services/ai_knowledge/activation_service.py) | Created durable SQLite-backed `ActivationService` (`activation_codes`, `student_course_unlocks`, `activation_audit_logs`), SHA-256 code hashing, `BEGIN IMMEDIATE` atomic redemption, TTL expiry, idempotency keys, and audit trail. | `VERIFIED` |
| [`services/ai_knowledge/models.py`](file:///D:/quang_nguyen_ptit/zimwweb/services/ai_knowledge/models.py) | Added `email_verified: bool = True` field to `UserProfile`. | `VERIFIED` |
| [`services/ai_knowledge/auth_service.py`](file:///D:/quang_nguyen_ptit/zimwweb/services/ai_knowledge/auth_service.py) | Propagated Supabase `email_confirmed_at` / `confirmed_at` into `verify_supabase_jwt()` and `get_current_user()` (`UserProfile.email_verified`). | `VERIFIED` |
| [`services/ai_knowledge/app.py`](file:///D:/quang_nguyen_ptit/zimwweb/services/ai_knowledge/app.py) | Replaced RAM dicts `_ACTIVATION_CODES` / `_STUDENT_UNLOCKS` with `activation_service`; fixed `admin_reconcile_order_endpoint` to read `contact_email`; added `_filter_eligible_open_classes()`; hardened `student_unlock_course_endpoint`, `_check_existing_student_unlock()`, and course-scoped `GET /api/v1/student/activation/status`; added `GET /api/v1/admin/activation/audit-logs`. | `VERIFIED` |
| [`frontend/src/components/StudentActivationGate.tsx`](file:///D:/quang_nguyen_ptit/zimwweb/frontend/src/components/StudentActivationGate.tsx) | Switched from raw `fetch` + `authToken` prop to `apiRequest` (live JWT via `getAuthToken()` + `getApiBaseUrl()`); added Vietnamese error/retry state, `/courses` & `/placement` links, and dismiss button on `openClasses` banner. | `VERIFIED` |
| [`frontend/src/app/portal/student/page.tsx`](file:///D:/quang_nguyen_ptit/zimwweb/frontend/src/app/portal/student/page.tsx) | Updated `<StudentActivationGate>` invocation without `null` `authToken` prop. | `VERIFIED` |
| [`supabase/migrations/202612010001_student_activation_codes.sql`](file:///D:/quang_nguyen_ptit/zimwweb/supabase/migrations/202612010001_student_activation_codes.sql) | Authored additive Supabase PostgreSQL migration blueprint with RLS enabled for `activation_codes`, `student_course_unlocks`, and `activation_audit_logs`. | `PLANNED` (Not applied to live Cloud) |
| [`tests/test_student_activation_flow.py`](file:///D:/quang_nguyen_ptit/zimwweb/tests/test_student_activation_flow.py) | Expanded to 12 isolated tests covering RBAC, SHA-256 storage, idempotency, email verification, wrong email/course, expiry (`410`), `open_classes` filtering, restart persistence, 6-thread concurrency race, course isolation, and DB fallback semantics. | `VERIFIED` |

---

## 2. Database Changes

- **Local Durable Store (`VERIFIED`):** `ActivationService` persists state in `data/activation_codes.sqlite3` (WAL mode) across 3 tables:
  1. `activation_codes`: `id`, `code_hash` (`UNIQUE`), `code_hint`, `order_code`, `course_id`, `student_email`, `student_user_id`, `issued_by`, `issued_at`, `expires_at`, `status` (`ISSUED`, `USED`, `EXPIRED`, `REVOKED`), `used_by_user_id`, `used_by_email`, `used_at`, `idempotency_key` (`UNIQUE`).
  2. `student_course_unlocks`: composite primary key `(user_id, course_id)`, `activation_code_id`, `order_code`, `unlocked_at`.
  3. `activation_audit_logs`: `id`, `event_type`, `actor_user_id`, `actor_email`, `course_id`, `order_code`, `code_hint`, `detail`, `created_at`.
- **Supabase Migration Blueprint (`PLANNED`):** [`supabase/migrations/202612010001_student_activation_codes.sql`](file:///D:/quang_nguyen_ptit/zimwweb/supabase/migrations/202612010001_student_activation_codes.sql) defines the corresponding PostgreSQL tables and RLS policies (`Students read own course unlocks`, `Admins manage activation codes`, `Admins read activation audit logs`). **Not executed** against live Supabase `nyljdgkmmfuthfioyscx` to protect production/live data and respect Tier 3 migration approval rules.

---

## 3. Activation Code Lifecycle

1. **Issuance (`POST /api/v1/admin/orders/{order_code}/issue-activation-code` or auto on `APPROVE_PAID`):**
   - Admin-only (`require_admin`).
   - Generates `ZIM-ACT-<8 hex>` (`secrets.token_hex(4).upper()`), stores **only** `SHA-256(code.strip().upper())` in `code_hash` plus masked `code_hint` (`ZIM-ACT-****XX`), sets default `72h` TTL (`expires_at`), records `issued_by`, normalized `student_email`, optional `student_user_id`, and logs `ISSUE`.
   - Returns plaintext `activation_code` once in the issuance response (and Gmail SMTP dispatch if configured); idempotent replays (`idempotency_key`) return metadata without regenerating or leaking plaintext.
2. **Redemption (`POST /api/v1/student/activation/unlock`):**
   - Student-only (`require_student`), inside `BEGIN IMMEDIATE` SQLite transaction under `RLock`:
   - Rejects unknown hash (`404`), already `USED` (`409`), `REVOKED` (`403`), expired (`410`, transitions to `EXPIRED`), unverified email (`403`), email mismatch (`403`), `student_user_id` mismatch (`403`), or wrong `requested_course_id` (`403`).
   - Executes atomic `UPDATE activation_codes SET status='USED', used_by_user_id=?, used_by_email=?, used_at=? WHERE id=? AND status='ISSUED'` (`rowcount == 1`), inserts `(user_id, course_id)` into `student_course_unlocks`, and logs `UNLOCK_SUCCESS`.
   - Returns eligible `open_classes` for `course_id` **without** auto-enrolling the student.
3. **Status Check (`GET /api/v1/student/activation/status?course_id=...`):**
   - Reads durable `student_course_unlocks` + `_check_existing_student_unlock()`, returning `unlocked_course_ids` and strict per-course `unlocked` boolean when `course_id` is supplied.

---

## 4. Authentication and Email Validation

- **Server-Side Identity Only:** `student_unlock_course_endpoint` reads `current_user.id`, `current_user.email`, and `current_user.email_verified` exclusively from server-verified `UserProfile` (`Depends(require_student)`). Frontend never supplies or overrides identity email.
- **Email Verification Enforcement:** `verify_supabase_jwt()` computes `email_verified = bool(user_data.get("email_confirmed_at") or user_data.get("confirmed_at"))`. Unverified accounts (`email_verified=False`) are rejected with HTTP `403` during activation redemption (`test_04_unverified_email_student_rejected`).
- **Canonical Normalization:** `ActivationService.normalize_email()` applies `.strip().lower()` on issuance, redemption, and audit logging.
- **Multi-Account / Email Change Guard:** `course_orders` fallback matches `user_id` first; `contact_email` fallback only matches orders where `user_id IS NULL OR user_id == current_user.id` so a different account sharing or changing an email cannot hijack another user's paid order.

---

## 5. DB Fallback Evidence

- **Code Inspection & Unit Simulation (`PARTIALLY VERIFIED`):**
  - `_check_existing_student_unlock(user_id, email, course_id=None)` inspects:
    1. `public.class_members` (`enrollment_status` in `("ENROLLED", "ACTIVE")`) -> resolves `classes.course_id` -> grants unlock **only** for those enrolled `course_id`(s). `DROPPED` / inactive rows do not unlock.
    2. `public.course_orders` (`payment_status` in `("PAID", "COMPLETED", "ACTIVATED")`) -> grants unlock **only** for paid `course_id`(s). `PENDING`, `CANCELLED`, `REFUNDED`, `PAYMENT_FAILED`, and `EXPIRED` orders are strictly ignored.
  - Verified in `test_11_course_scoped_isolation_course_a_does_not_unlock_course_b` and `test_12_db_fallback_distinguishes_paid_vs_pending_and_enrolled_vs_dropped` using fake Supabase query objects (`FakeClient`).
  - **Open-Classes Filter (`_filter_eligible_open_classes`):** Verified in `test_08_unlock_filters_open_classes_strictly` to require `course_id == unlocked_course`, `is_published == True`, `status in ("ACTIVE", "OPEN", "PUBLISHED")` (excludes `TEST_ONLY`), `1 <= max_students <= 8`, `available_seats > 0`, `not is_full`, and all 4 skills (`Listening`, `Speaking`, `Reading`, `Writing`).
  - **Honesty Note:** Live Supabase catalog rows were **not** mutated or queried in an isolated write test during this session.

---

## 6. Concurrency & Idempotency Tests

- **Issuance Idempotency (`VERIFIED`):** `test_03_admin_issues_hashed_code_with_audit_and_idempotency` confirmed repeated POST with the same `idempotency_key` (`idem-order-001`) returns `idempotent_replay: True`, keeps 1 DB row, and does not expose plaintext on replay.
- **Concurrent Redemption Race (`VERIFIED`):** `test_10_concurrent_redemption_only_allows_one_winner` executed 6 simultaneous threads via `ThreadPoolExecutor(max_workers=6)` redeeming the same code; **1** succeeded and **5** failed with `FileExistsError` (`409`).
- **Backend Restart Persistence (`VERIFIED`):** `test_09_persists_across_backend_restart_and_prevents_reuse` instantiated a fresh `ActivationService(db_path=db_file)` after unlock and confirmed `GET /api/v1/student/activation/status` remained `unlocked: True` and code reuse returned `409`.

---

## 7. Browser E2E Results

- **Status:** `BLOCKED` (Environment / Governance Isolation Constraint).
- **Reason:** No isolated staging/QA Supabase database branch is provisioned separate from `nyljdgkmmfuthfioyscx` (`IELTS-5565-A/B` real demo cohort), and Render Free uses ephemeral local storage without persistent disk (`render.yaml` `plan: free`). To strictly obey *"Không sửa hoặc xóa dữ liệu học viên thật"* and *"Nếu không có môi trường QA cô lập, không ghi vào dữ liệu thật"*, no live cross-role browser mutations were executed against Supabase Auth / `course_orders`.
- **Frontend Build & Component Compilation (`VERIFIED`):** `StudentActivationGate.tsx` and `/portal/student` compiled cleanly in `next build` (`21/21` routes) and passed `tsc --noEmit`.

---

## 8. Regression Results

| Check | Command | Result | Status |
| :--- | :--- | :--- | :---: |
| Activation & Business Acceptance Pytest | `python -m pytest tests/test_student_activation_flow.py tests/test_mission_120b_persistence_safety.py tests/test_mission_121_e2e_business_acceptance.py -q` | **21 passed** in `75.65s` (`12` activation + `5` persistence + `4` business E2E), exit `0` | `VERIFIED` |
| Frontend TypeScript Check | `npx tsc --noEmit` (in `frontend/`) | Exit `0` | `VERIFIED` |
| Frontend Vitest Suite | `npm run test` (in `frontend/`) | **8/8 files, 36/36 tests passed** in `43.00s`, exit `0` | `VERIFIED` |
| Frontend Production Build | `npm run build` (in `frontend/`) | **21/21 routes** compiled cleanly, exit `0` | `VERIFIED` |

---

## 9. Known Limitations

1. **Render Free Ephemeral SQLite:** `ActivationService` currently persists locally in `data/activation_codes.sqlite3`. On Render Free (`plan: free`, no persistent disk), container restarts reset local SQLite files unless migrated to Supabase PostgreSQL using `supabase/migrations/202612010001_student_activation_codes.sql` (`PLANNED`).
2. **DB Fallback Tested Against Fake Client:** `_check_existing_student_unlock()` and `_filter_eligible_open_classes()` were verified against fake Supabase/scheduling responses in `pytest`, not live write/read-back on Supabase Cloud (`PARTIALLY VERIFIED`).
3. **Full Backend Pytest & Live Browser E2E:** Only the targeted 21-test pytest subset (`test_student_activation_flow.py`, `test_mission_120b_persistence_safety.py`, `test_mission_121_e2e_business_acceptance.py`) ran in this turn; full 249+ `pytest tests/` and live multi-role browser E2E with isolated QA accounts remain pending until an isolated QA Supabase project/branch is authorized.

---

## 10. Exact Commit & Deployment Status

- **Git Commit Status:** `UNCOMMITTED` (working tree changes preserved locally; zero `git commit` or `git push` executed).
- **Deployment Status:** `NOT DEPLOYED` (zero Vercel/Render/Supabase Cloud deployments or migrations applied; `0 VND` spent).
