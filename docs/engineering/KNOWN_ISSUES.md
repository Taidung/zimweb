# ZIM WEB — KNOWN ISSUES & DEFECT LOG

**Project:** ZIM WEB (IELTS Hybrid Learning Platform)  
**Maintained by:** Antigravity Autonomous Engineering Agent (Google DeepMind)  
**Workspace:** `D:\quang_nguyen_ptit\zimwweb`  
**Active Baseline:** Product Baseline V1.7 — Master Autonomous Missions ZIM-13 → ZIM-17  

---

## 1. RESOLVED ISSUES & DEFECT REPAIR HISTORY

### ISSUE-001: PL/pgSQL Bare `end;` Syntax Error in Migration 1
- **Severity:** Critical (Blocked initial database deployment)
- **Symptom:** `apply_migration` failed with `ERROR 42601: syntax error at or near ";"` at line 153.
- **Root Cause:** In PL/pgSQL grammar, conditional blocks require `END IF;`. Bare `end;` was used, closing the function's `BEGIN` block prematurely.
- **Resolution:** Replaced bare `end;` tokens on lines 153 and 156 with `end if;`.
- **Status:** **`RESOLVED`** (Verified active in Supabase Cloud).

### ISSUE-002: Storage Migration Table Ownership Error
- **Severity:** High (Blocked storage bucket creation)
- **Symptom:** `apply_migration` failed with `ERROR 42501: must be owner of table objects` at line 54.
- **Root Cause:** `storage.objects` is owned by system role `supabase_storage_admin`. Migration role cannot execute `ALTER TABLE ... ENABLE ROW LEVEL SECURITY`.
- **Resolution:** Removed redundant `alter table storage.objects enable row level security;`.
- **Status:** **`RESOLVED`** (4 buckets and 9 policies deployed cleanly).

### ISSUE-003: In-Memory Academic Catalog Persistence Gap
- **Severity:** Medium (Technical Debt)
- **Symptom:** Course modules, lessons, and assignments in `learning_service.py` reset on server restart.
- **Root Cause:** Early prototyping used in-memory Python dictionaries prior to database migration.
- **Resolution:** Updated `learning_service.py`, `hybrid_platform_service.py`, and `scheduling_service.py` to persist to Supabase Cloud PostgreSQL tables with dual-write fallback.
- **Status:** **`RESOLVED`** (Verified in `test_mission_5_cloud_persistence.py`).

### ISSUE-004: Recommendations Service Pydantic Model vs. Dictionary Typing
- **Severity:** Medium (Caused regression in `test_18_personalized_recommendations`)
- **Symptom:** `AttributeError: 'UserProfile' object has no attribute 'get'`.
- **Root Cause:** `generate_recommendations` expected a Python `dict`, but FastAPI dependency injection injects a Pydantic `UserProfile` model.
- **Resolution:** Updated `recommendation_service.py` to inspect `hasattr(user, "__dict__")` or `isinstance(user, dict)`, seamlessly supporting both models and dicts.
- **Status:** **`RESOLVED`** (Verified in `pytest tests/`).

### ISSUE-005: Outdated Pilot Course Slug Assertion in E2E Scenarios
- **Severity:** Low (Test assertion failure)
- **Symptom:** `assert len(course.data) == 1` failed in `test_e2e_05_admin_pilot_operations_and_rls`.
- **Root Cause:** Migration 7 standardized commercial course slugs, updating the pilot course slug to `ielts-upper-intermediate-65`.
- **Resolution:** Updated `tests/test_pilot_e2e_scenarios.py` to filter using `.in_(["ielts-upper-intermediate-65", "ielts-intermediate-upper-intermediate-55-65"])`.
- **Status:** **`RESOLVED`** (Verified in full regression suite).

---

## 2. ACTIVE DEFECTS, EDGE CASES & MONITORED CONDITIONS

### ISSUE-006: Supabase Auth Email Send Rate Limit on Free Tier
- **Severity:** Medium (Affects rapid programmatic signup in automated tests)
- **Symptom:** Repeated signups can trigger `HTTP 429: over_email_send_rate_limit`.
- **Root Cause:** Supabase Cloud enforces an hourly rate limit on outbound verification emails.
- **Workaround:** In automated test provisioning, set `email_confirmed_at = now()` directly via Supabase SQL/Admin API to bypass verification email dispatch.
- **Status:** **`MONITORED`** (Handled via synthetic accounts and test fixtures).

### ISSUE-007: 80 Writing Task Chunks Quarantined in ChromaDB
- **Severity:** Low (Non-blocking)
- **Symptom:** ChromaDB collection `zimweb_ielts_knowledge_v2` contains 981 chunks, whereas the full corpus has 1,061 chunks.
- **Root Cause:** 80 Writing Task chunks were quarantined during Mission 2 recovery to prevent metadata schema mismatch.
- **Workaround:** Fallback collection `zimweb_ielts_knowledge_local` retains all 1,061 chunks and serves requests when full corpus retrieval is requested.
- **Status:** **`MONITORED`** (Zero impact on live practice drills).

### ISSUE-008: Global Vercel CLI Path on Windows Host
- **Severity:** Low (CLI tool execution)
- **Symptom:** Running bare `vercel` in PowerShell returns command not found.
- **Resolution:** Use `npx --yes vercel` or project git remote integration.
- **Status:** **`WORKAROUND ACTIVE`**.
