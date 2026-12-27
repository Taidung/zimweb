# ZIM WEB — ENGINEERING STANDARDS & BEST PRACTICES

**Project:** ZIM WEB  
**Version:** 1.0  
**Date:** 2026-11-23  
**Status:** CANONICAL ENGINEERING STANDARDS  

---

## 1. PYTHON & BACKEND CODING STANDARDS

1. **Python Version:** Python 3.13.2+ strictly enforced.
2. **Type Annotations:** All functions and methods must declare explicit parameter and return type hints (`from typing import Optional, List, Dict, Any`).
3. **Data Modeling:** Use Pydantic V2 (`BaseModel`, `Field`) for all request/response schemas. Never pass raw untyped dictionaries across architectural boundaries.
4. **Error Handling:** Use FastAPI `HTTPException` with explicit status codes and informative, sanitized error details. Never leak raw database stack traces or SQLSTATE errors to client responses.
5. **Logging:** Use Python standard `logging` with structured formats. Never log passwords, API keys, JWT access tokens, or sensitive user PII.

---

## 2. POSTGRESQL & SUPABASE MIGRATION STANDARDS

1. **Idempotence & Safety:**
   - DDL statements must be safe for repeated execution where possible (`IF NOT EXISTS`, `ON CONFLICT DO UPDATE`).
   - Every migration must execute cleanly within a single atomic PostgreSQL transaction.
2. **Naming Conventions:**
   - Tables and columns: `snake_case` (e.g. `student_lesson_progress`, `primary_teacher_id`).
   - Indexes: `idx_<table>_<column>` (e.g. `idx_submissions_student_assignment`).
   - Custom enums: lowercase singular (e.g. `app_role`, `ielts_skill`).
3. **Primary & Foreign Keys:**
   - Primary keys must use `uuid primary key default gen_random_uuid()`.
   - Foreign keys must declare explicit `on delete` behavior (`cascade` for dependent child items, `restrict` or `set null` for structural references).
4. **Row Level Security (RLS):**
   - **Mandatory on 100% of tables.** Never create a table without `alter table <table> enable row level security;`.
   - Every `SECURITY DEFINER` function must include `set search_path = public` to prevent malicious schema search-path exploitation.
5. **System Table Restrictions:**
   - Never run `ALTER TABLE` on tables owned by Supabase internal service roles (e.g. `storage.objects`, `auth.users`).

---

## 3. TESTING & QA STANDARDS

1. **Test Categorization:**
   - Unit Tests: Pure logic, mock-supported, fast execution.
   - Integration Tests: Multi-service contracts within FastAPI.
   - Live Cloud Tests: Real HTTP and database execution against Supabase Cloud project `nyljdgkmmfuthfioyscx`.
2. **Honesty in Verification:**
   - Passing mock tests must NEVER be cited as proof of live cloud integration.
   - Never skip or delete failing tests to achieve a "green" report.
   - Every skipped test must carry an explicit reason (`@pytest.mark.skip(reason=...)`).
3. **Regression Requirement:**
   - Every bug fix must include an accompanying regression test verifying the defect is permanently resolved.

---

## 4. GIT & VERSION CONTROL DISCIPLINE

1. **Commit Hygiene:**
   - Commits must be small, focused, and surgical.
   - Follow Conventional Commits: `feat:`, `fix:`, `refactor:`, `test:`, `docs:`, `chore:`.
2. **Working Tree Safety:**
   - Always run `git status` before and after modifications.
   - Never discard uncommitted user changes with `git checkout -- .` or `git reset --hard` without explicit authorization.
3. **Secret Cleanliness:**
   - Never stage `.env` or `.env.local` files.
   - Verify `git status --ignored` to confirm secret files remain untracked.
