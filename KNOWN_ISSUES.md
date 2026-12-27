# ZIM WEB — KNOWN ISSUES & DEFECT LOG

**Project:** ZIM WEB  
**Maintained by:** Antigravity Autonomous Engineering Agent  
**Date:** 2026-11-23  

---

## RESOLVED ISSUES

### ISSUE-001: PL/pgSQL Bare `end;` Syntax Error in Migration 1
- **Severity:** High (Blocked database deployment)
- **Symptom:** `apply_migration` failed with `ERROR 42601: syntax error at or near ";"` at line 153.
- **Root Cause:** In PL/pgSQL grammar, conditional blocks require `END IF;`. The author used bare `end;` which prematurely closed the function's `BEGIN` block.
- **Resolution:** In Mission 4.2.1, replaced both bare `end;` tokens on lines 153 and 156 with `end if;`. Migration 1 then deployed cleanly.
- **Verification:** Live PostgreSQL catalog verified; function `prevent_privileged_self_assignment` registered.

### ISSUE-002: Storage Migration Table Ownership Error
- **Severity:** High (Blocked storage bucket creation)
- **Symptom:** `apply_migration` failed with `ERROR 42501: must be owner of table objects` at line 54.
- **Root Cause:** `storage.objects` is owned by system role `supabase_storage_admin`. Migration role (`postgres`) cannot run `ALTER TABLE ... ENABLE ROW LEVEL SECURITY`. Furthermore, RLS was already enabled by default.
- **Resolution:** In Mission 4.2.2, removed line 54 (`alter table storage.objects enable row level security;`). Preserved all 4 buckets and 9 policies.
- **Verification:** Deployed cleanly; 4 buckets and 9 storage policies verified active.

---

## ACTIVE DEFECTS & WORKAROUNDS

### ISSUE-003: Supabase Auth Email Send Rate Limit (RESOLVED VIA CUSTOM GMAIL SMTP)
- **Severity:** Medium (Previously affected automated test user sign-up -> Resolved)
- **Symptom:** Calling `POST /auth/v1/signup` repeatedly previously raised `HTTP 429: over_email_send_rate_limit` on Supabase free-tier mailer.
- **Resolution:** Custom Gmail SMTP (`smtp.gmail.com`) configured and verified on `nyljdgkmmfuthfioyscx` (`TSK-087`, `2026-11-25`). Outbound confirmation email dispatch, 60s resend rate limit, and Admin `email_verified` visibility verified.

### ISSUE-004: In-Memory Academic Catalog in `learning_service.py` (RESOLVED)
- **Severity:** Medium (Technical Debt -> Resolved)
- **Symptom:** Course modules, lessons, and assignments created in `learning_service.py` reset when the server restarts.
- **Root Cause:** Early Mission 5 prototyping used Python dictionaries (`COURSES`, `CLASSES`, `ASSIGNMENTS`) before database migrations were applied.
- **Resolution:** Completed in Mission 5.1 (TSK-004) and Mission ZIM-3R-12W: `learning_service.py`, `hybrid_platform_service.py`, and `scheduling_service.py` seamlessly read and write to live Supabase Cloud PostgreSQL tables with dual-write fallback.
- **Verification:** Verified in `tests/test_mission_5_cloud_persistence.py` (5/5 passed) and `scratch/validate_12w_dataset.py` (100% cloud pass).

### ISSUE-005: 80 Writing Chunks Pending in ChromaDB v2
- **Severity:** Low (Non-blocking)
- **Symptom:** ChromaDB v2 (`zimweb_ielts_knowledge_v2`) contains 981 chunks, whereas the full corpus has 1,061 chunks.
- **Root Cause:** 80 Writing Task chunks were quarantined during Mission 2 recovery to prevent metadata corruption.
- **Mitigation:** The offline fallback collection (`zimweb_ielts_knowledge_local`) contains **100% of all 1,061 chunks** and handles any queries requiring the full corpus.

---

### ISSUE-006: Frontend Portal Decoupling from Cloud API (RESOLVED)
- **Severity:** Medium (Operational Baseline V1.0 Gap -> Resolved)
- **Symptom:** Next.js portal routes (`/portal/student`, `/portal/teacher`, `/portal/admin`) previously rendered client-side React mock state and did not query live Supabase/FastAPI backend records.
- **Root Cause:** Frontend was scaffolded with prototype UI states during Mission ZIM-3R-12W to demonstrate layout and visual workflows.
- **Resolution:** In Mission 6, implemented `lib/data-service.ts` wired directly to live Supabase Cloud catalogs (`profiles`, `classes`, `submissions`, `assessment_results`, `student_mistakes`, `attendance_records`) and FastAPI backend. Implemented 16-student pilot cohort switcher, live essay evaluation, teacher score override audit, and admin proposal reviews.
- **Verification:** Verified via `tests/test_mission_6_e2e_live_verification.py` (4/4 passed) and clean Next.js production build (`npm run build`).

### ISSUE-007: Hardcoded Localhost API URL in AIConsultationModal (RESOLVED)
- **Severity:** Medium (Affects public visitor AI consultation in Vercel preview -> Resolved)
- **Symptom:** AI consultation modal called `http://localhost:8000/api/v1/consultation/chat`, which failed with connection error in cloud preview if the visitor had no local server.
- **Root Cause:** Hardcoded fetch URL in `src/components/AIConsultationModal.tsx` and silent mock fallback.
- **Resolution:** In Mission 6, centralized endpoint resolution in `lib/config.ts` using `NEXT_PUBLIC_API_URL` with relative `/api/v1/*` proxying via Next.js Route Handler `app/api/v1/[...path]/route.ts`. Completely eliminated silent mock fallback; transparent service errors are presented to users.
- **Verification:** Verified via `scratch/test_ai_tutor_rag.py` (6/6 passed) and `tests/test_pilot_e2e_scenarios.py::test_e2e_01_public_visitor_and_grounded_consultation`.

### ISSUE-008: FastAPI Backend Cloud Hosting (RESOLVED)
- **Severity:** Medium (Cloud Deployment Topology -> Resolved)
- **Symptom:** FastAPI backend previously lacked automated containerization and infrastructure-as-code deployment definitions.
- **Root Cause:** Backend had not yet been packaged as a production container runtime with health probes and persistent storage.
- **Resolution:** In Mission 6, authored production multi-stage `Dockerfile` (Python 3.12, non-root user, persistent Chroma volume), `docker-compose.yml`, `render.yaml` (Render Infrastructure-as-Code), and `fly.toml` (Fly.io). Added `/healthz` and `/readyz` probes. Deployed Next.js API Gateway Route Handler (`app/api/v1/[...path]/route.ts`) to bridge Vercel frontend to cloud backend.
- **Verification:** Verified via Docker build compatibility, `/healthz` and `/readyz` live execution, and end-to-end journey tests.

### ISSUE-009: Auth Role Resolution in FastAPI JWT Verification (RESOLVED)
- **Severity:** High (Locked out teachers and admins from backend APIs)
- **Symptom:** Calling endpoints decorated with `require_teacher` or `require_admin` returned HTTP 403 Forbidden when authenticated with valid Supabase Auth JWT.
- **Root Cause:** Remote Supabase Auth does not include application roles in `user_metadata` or `app_metadata` by default. `verify_supabase_jwt` defaulted all users to `["student"]`.
- **Resolution:** Updated `services/ai_knowledge/auth_service.py` to query `public.user_roles` via PostgREST using the authenticated token to dynamically populate user roles.
- **Verification:** Verified in `scratch/test_three_role_data_flow_audit.py` and `tests/test_three_role_e2e_journeys.py`.

### ISSUE-010: Check Constraint Mapping on Teacher Interventions (RESOLVED)
- **Severity:** Medium (Database insert exception on score overrides)
- **Symptom:** `record_teacher_intervention` with type `SCORE_OVERRIDE` failed with check constraint `teacher_interventions_intervention_type_check`.
- **Root Cause:** API used `SCORE_OVERRIDE` while PostgreSQL check constraint allowed `AI_OVERRIDE`.
- **Resolution:** Added mapping in `services/ai_knowledge/hybrid_platform_service.py` to persist `AI_OVERRIDE` while preserving `SCORE_OVERRIDE` in the API response.
- **Verification:** Verified in `tests/test_hybrid_learning_platform.py::test_15_teacher_override_audited_record`.

### ISSUE-011: UserProfile Object Dict Access in Recommendation Endpoint (RESOLVED)
- **Severity:** Medium (Caused HTTP 500 on `GET /api/v1/recommendations`)
- **Symptom:** `test_18_personalized_recommendations` failed with `AttributeError: 'UserProfile' object has no attribute 'get'`.
- **Root Cause:** When adding `CourseRecommendationEngine` during Mission ZIM-11, `generate_recommendations` was modified to treat `profile` as a dict with `.get("skills")`, whereas `UserProfile` injected by FastAPI dependency injection is a Pydantic model.
- **Resolution:** Restored and enhanced `generate_recommendations(user: Any)` in `services/ai_knowledge/recommendation_service.py` to support both Pydantic models (via `getattr` / attributes) and dict objects, properly returning `StudentRecommendationsResponse`.
- **Verification:** Verified in `tests/test_mission_5_backend_and_tutor.py::test_18_personalized_recommendations`.

### ISSUE-012: Inconsistent Courses Header & Light Mode WCAG AA Contrast (RESOLVED)
- **Severity:** Medium (Navigation loss on `/courses` & Light Mode contrast violations -> Resolved)
- **Symptom:** Clicking `Khóa học` replaced the shared `Header` with a compact local header; unauthenticated header exposed portal links; `axe-core` flagged `serious` `color-contrast` violations in Light Mode on 6 public routes.
- **Resolution:** Unified `<Header />` and `<Footer />` across `/courses` and `/courses/[slug]`, removed portal links from unauthenticated header, and upgraded Light Mode contrast tokens across `ThemeToggle`, `Footer`, `CourseIntro`, `FourSkillsCurriculum`, `courses`, `lessons`, `resources`, `learning-method`, and `placement`.
- **Verification:** Verified on `zimweb-jq0bvzwhb` (`41 passed, 13 skipped, 0 failed`; 0 critical / 0 serious `axe-core` violations across all 8 routes).

### ISSUE-013: Vercel Preview Uses Next.js Edge Fallback Because `BACKEND_API_URL` Is Unset (`RESOLVED`)
- **Severity:** High (Architectural decoupling between Vercel Preview and FastAPI RAG/Python services -> Resolved)
- **Symptom:** Previously `BACKEND_API_URL` was unset on Vercel Preview, causing `/api/v1/*` to route to `handleFallback()`.
- **Resolution:** Provisioned FastAPI backend on Render Free Oregon (`srv-dc7u66uc6qcc73dllf9g`, `https://zimweb-us.onrender.com`) and configured `BACKEND_API_URL` + `NEXT_PUBLIC_API_URL` in Vercel Preview.
- **Verification:** Verified live via `HANDOVER_LIVE_AUDIT_PASSED` (2026-12-04): all 8 Vercel routes HTTP `200`, 6/6 Gemini agents `used_llm=True`, `chat_storage_mode="supabase"`.

### ISSUE-014: Duplicate `prompt_text` Entries Across 45 Approved Question Bank Rows (`PARTIALLY VERIFIED` / Deferred to PO)
- **Severity:** Low (Non-blocking — 45 unique `question_code`s, 23 unique `prompt_text` hashes)
- **Symptom:** Read-only audit of `public.question_bank` found 45 `APPROVED` rows sharing 23 unique prompt texts.
- **Mitigation:** Preserved all approved production records untouched per Mission 09 policy; documented in [`QUESTION_BANK_QUALITY_REPORT.md`](file:///D:/quang_nguyen_ptit/zimwweb/QUESTION_BANK_QUALITY_REPORT.md) for optional PO curation.

### ISSUE-012: Course Slug Incompatibility in E2E-05 Scenario (RESOLVED)
- **Severity:** Low (Test suite assertion failure on standardized catalog)
- **Symptom:** `test_e2e_05_admin_pilot_operations_and_rls` failed asserting course slug `ielts-intermediate-upper-intermediate-55-65`.
- **Root Cause:** Migration `202611240007_zim_course_catalog_and_pricing.sql` standardized the course catalog and updated Course 4's slug to `ielts-upper-intermediate-65`.
- **Resolution:** Updated `tests/test_pilot_e2e_scenarios.py` to query course slug with `.in_(["ielts-upper-intermediate-65", "ielts-intermediate-upper-intermediate-55-65"])`.
- **Verification:** Verified in `tests/test_pilot_e2e_scenarios.py` (7/7 passed).

### ISSUE-015: Placement Listening Stimulus Lacks MP3 Audio Asset (`ENVIRONMENT BLOCKER`)
- **Severity:** Medium (Non-blocking on Pilot; honest text-mode notice enforced in Mission 110.1)
- **Symptom:** `/placement` Listening section provides a reference conversation transcript without an attached `.mp3` audio file.
- **Mitigation:** In Mission 110.1 & Mission 111 (`frontend/src/app/placement/page.tsx`), explicitly labeled the Listening section `"Chế độ văn bản (Chưa đính kèm tệp âm thanh MP3)"` on both the Welcome disclaimer and active Testing stimulus (zero fake audio controls). Static `.mp3` asset addition remains deferred under 0 VND asset policy.

### ISSUE-016: Gemini Free-Tier Quota Exhaustion During Live Local Consultation E2E (`ENVIRONMENT BLOCKER` — Narrowed in Mission 112)
- **Severity:** Low (External free-tier quota limit under 0 VND policy)
- **Symptom:** Open-ended LLM synthesis calls when Google Gemini Free Tier quota is exhausted return `status: "QUOTA_EXCEEDED"` via `free_tier_guard.py`.
- **Mitigation:** In Mission 112 (`TSK-110`), all structured Admission, Pricing (`"tham khảo giá"`), Voucher (`WELCOME10`), Course Duration, Band Eligibility, Placement Explanation, Student Progress, Teacher/Admin workflows, AND core 4-skill IELTS study prompts (`Writing`, `Listening`, `Reading`, `Speaking`) are served deterministically through `MultiAgentCore` + curated reference packs + ChromaDB/pgvector citations with **zero Gemini LLM quota dependency**. `free_tier_guard.py` remains active for open-ended generative RAG queries (`test_zero_cost_guard.py` `4/4` PASS).

### ISSUE-017: Consultation Chatbot Abstaining on `"tham khảo giá"` & Official Tuition Queries (`RESOLVED` in Mission 112 / `TSK-110` & Hardened in Mission 112.1 / `TSK-111`)
- **Severity:** High (Blocked prospective learners from viewing published course prices in chat)
- **Root Cause:** Dual defect: (1) Next.js Edge `route.ts` omitted `giá`/`tham khảo` from `inDomain` and hardcoded `ABSTAINED` on `học phí`/`voucher`; (2) FastAPI `consultation_service.py` missed `"tham khảo giá"` in `RESTRICTED_TOPIC_PATTERNS` (routing it to English grammar PDF chunks), hit a legacy Mission 3 hardcoded `ABSTAINED` block on `"học phí"`, and had `ORDER BY target_band` failing on `public.courses.target_band_range` in `business_operations_service.list_courses()`.
- **Resolution:** Implemented `MultiAgentCore` (`agent_core.py`), `get_official_pricing` & `calculate_voucher_discount` skills (`skill_registry.py`), canonical course query fix + `validate_course_pricing_integrity()` anti-fabrication guard (`DEF-112.1-02`) + atomic `VOUCHER_REDEMPTION_LOCK` (`DEF-112.1-03`) in `business_operations_service.py`, and full parity + `x-user-*` header stripping (`DEF-112.1-01`) in `route.ts`.
- **Verification:** Verified in `tests/test_mission_112_multi_agent_platform.py`, `tests/test_mission_112_1_independent_audit.py` (`237/237` full pytest), and Playwright `frontend/e2e/mission-112-1-acceptance.spec.ts` (`48/48` passed, `9/9` real browser journeys).

### ISSUE-018: Render Direct App SMTP Missing `SMTP_PASS` Secret (`BLOCKED` — PO Action)
- **Severity:** Low (Non-blocking for Pilot; 1-click copy UI provided)
- **Symptom:** `SMTP_HOST=smtp.gmail.com`, `SMTP_PORT=587`, and `SMTP_USER=nguyenxuanquang230504@gmail.com` are now pre-configured on Render `zimweb-us` (`srv-dc7u66uc6qcc73dllf9g`, `replace: false`). Only `SMTP_PASS` (real 16-char Gmail App Password) is not stored locally (`.env.local` has a placeholder) and cannot be read from Supabase Vault.
- **Mitigation:** Admin Portal (`Đối Soát Thanh Toán QR & Đơn Hàng`) immediately displays the issued `ZIM-ACT-XXXXXX` code in a green card with a 1-click **Sao chép mã** button. Adding `SMTP_PASS` on Render Dashboard enables automatic Gmail SMTP delivery.

### ISSUE-019: Supabase Remote SMTP `admin_email` Typo (`BLOCKED` — Dashboard-Only Setting)
- **Severity:** Low (Dashboard config item; `smtp.user` & `smtp.enabled=true` are already healthy)
- **Symptom:** Supabase Auth SMTP Settings has `admin_email = nguyenxuanquang2230504@gmail.com` (extra `2`). `supabase config push` explicitly classifies `auth.email.smtp.admin_email` as `unmanaged` (cannot be pushed via CLI), though `site_url` & `additional_redirect_urls` were synced live to `https://zimweb-84agtuz9d-nguyenxuanquang230504-2304.vercel.app`.
- **Remediation:** Project Owner updates `Sender email` (`admin_email`) in Supabase Dashboard → Authentication → SMTP Settings (`2230504` → `230504`).

### ISSUE-020: Live Bank Webhook Credentials (`BLOCKED` — PO Action)
- **Severity:** Medium (Operating in Sandbox + Admin Reconciliation Mode)
- **Symptom:** Real-time Techcombank OpenAPI / PayOS / SePay merchant credentials are not yet provisioned (`0 VND` policy).
- **Mitigation:** Full VietQR generation, HMAC webhook, `Sim PAID` simulation, and manual Admin QR Reconciliation + `ZIM-ACT-XXXXXX` issuance are operational with full audit logging.

### ISSUE-021: Seeded Historical Text in Legacy Supabase `submissions` & `student_learning_profiles` Rows (`DEFERRED` — PO Approval Required)
- **Severity:** Low (Non-blocking — historical seed content only)
- **Symptom:** Live visual QA on Pilot Class A observed a seeded row in `submissions.text_content` containing `"Week 12 Writing & Assessment Submission by Bui My Linh."` under Student `A1`, and legacy pre-seeded `student_learning_profiles` / `actionable_recommendations` text containing historical `"(IELTS Grammar Masterclass 8.5, p. 18)"` strings.
- **Mitigation:** Left PostgreSQL data untouched per non-destructive data boundaries (`AUTONOMY_POLICY.md`); documented in `reports/MULTI_ROLE_QA_UX_OPTIMIZATION_REPORT.md` for controlled Owner-approved data hygiene cleanup.

### ISSUE-022: 57 Non-Blocking ESLint Warnings in Frontend Components (`LOW`)
- **Severity:** Low (Exit code `0`, `0` ESLint errors)
- **Symptom:** `npm run lint` (`eslint .`) reports 57 warnings (`react-hooks/set-state-in-effect`, `@next/next/no-img-element`, etc.) across pre-existing React components.
- **Mitigation:** Zero compile/type/runtime errors (`tsc` `0`, `next build` `22/22`, Playwright `7/7`); cleanup queued for a future frontend optimization sprint.
