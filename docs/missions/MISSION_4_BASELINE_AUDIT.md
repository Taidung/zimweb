# MASTER ENGINEERING MISSION 4 — BASELINE AUDIT REPORT
## SUPABASE, DATABASE SCHEMAS, INFRASTRUCTURE & SECURITY AUDIT

**Project:** ZIM WEB  
**Workspace:** `D:\quang_nguyen_ptit\zimwweb`  
**Mission:** 4 — Supabase Database Architecture, Authentication, RBAC & Row Level Security  
**Auditor:** Senior Backend Architect, PostgreSQL Engineer & Supabase Security Engineer  
**Baseline Git Commit:** `4871d14` (verified clean baseline on `0ad50f1`)  
**Audit Date:** November 23, 2026  
**Status:** COMPLETE  

---

# 1. EXECUTIVE SUMMARY

Prior to implementing Mission 4, an exhaustive baseline audit of the repository, existing Supabase migration files, database-related backend code, and local/cloud PostgreSQL resources was executed.

### Core Audit Verdicts

| Component | Audit Status | Forensic Summary |
| :--- | :---: | :--- |
| **Existing Foundation Migration** | `PARTIALLY VERIFIED` | `202611220001_zim_learning_foundation.sql` exists (12 tables), but has never been applied to any live database. Severe architectural gaps exist (Teacher RLS lockout, missing course/class/submission tables). |
| **Live Supabase Project URL** | `BLOCKED` | `NEXT_PUBLIC_SUPABASE_URL` is completely absent from `.env.local` and `.env.example`. |
| **Supabase Service-Role Secret** | `BLOCKED` | `SUPABASE_SECRET_KEY` is unset. Administrative server operations cannot execute against cloud Supabase. |
| **Supabase Publishable Key** | `PARTIALLY VERIFIED` | `NEXT_PUBLIC_SUPABASE_PUBLISHABLE_KEY` is present in `.env.local` (length 46). |
| **Supabase CLI** | `NOT INSTALLED` | `supabase` CLI is not installed on the system PATH. |
| **PostgreSQL Client (psql)** | `VERIFIED` | PostgreSQL 18 client (`psql.exe` v18.6) is present at `C:\Program Files\PostgreSQL\18\bin\psql.exe`. |
| **Local PostgreSQL Service** | `BLOCKED (PROTECTED)` | Service `postgresql-x64-18` is running on port 5432 with data directory `D:\dataSOCRAG`. Belongs to a separate host project and is password-protected; protected under Non-Negotiable Rules 4 & 13. |
| **Python Database Libraries** | `VERIFIED` | `psycopg` (3.3.8), `sqlalchemy` (2.0.52), and `supabase` Python client are installed and available. |
| **Working Tree & HEAD** | `VERIFIED` | Commit `4871d14` on `main`; clean working tree. |

---

# 2. AUDIT OF EXISTING FOUNDATION MIGRATION

**File:** `supabase/migrations/202611220001_zim_learning_foundation.sql`  
**File Size:** 10,231 bytes  
**SHA-256 Checksum:** `1F3067C463E42FD36BA369C25A5DFDFA3BCDF3382FE84D093037E8286192167C`  
**Application State:** **UNAPPLIED** to any live database.

### 2.1 Defined Entities (12 Tables, 2 Enums)
1. `public.app_role`: enum (`student`, `teacher`, `admin`).
2. `public.ielts_skill`: enum (`listening`, `reading`, `writing`, `speaking`).
3. `public.profiles`: (id references `auth.users(id)`, display_name, locale, timestamps).
4. `public.user_roles`: (id, user_id, role, assigned_by, timestamps, unique constraint).
5. `public.student_profiles`: (id, user_id, current_ielts_band, target_ielts_band, learning_preferences).
6. `public.student_learning_goals`: (id, student_id, skill, target_band, target_date, status).
7. `public.student_skill_levels`: (id, student_id, skill, estimated_band, source, measured_at).
8. `public.student_skill_progress`: (id, student_id, skill, activity_type, score, completion_percent).
9. `public.student_learning_history`: (id, student_id, activity_type, activity_id, metadata, occurred_at).
10. `public.student_mistakes`: (id, student_id, skill, mistake_type, student_response, correction).
11. `public.ai_conversations`: (id, student_id, title, skill).
12. `public.ai_messages`: (id, conversation_id, role, content, referenced_document_ids, referenced_chunk_ids).
13. `public.ai_assessments`: (id, student_id, skill, assessment_type, estimated_scores, overall_estimated_band).
14. `public.learning_recommendations`: (id, student_id, priority_skill, recommendation_type, title, reviewed_by).

### 2.2 Critical Flaws & Technical Debt in the Foundation Migration
An in-depth security and architectural review revealed critical blockers:

1. **Teacher Role Completely Locked Out by RLS (Tech Debt P1):**
   - The migration defines helper function `is_teacher()`, but **zero RLS policies grant teachers access to any student table**.
   - Policies on `student_profiles`, `student_learning_goals`, `student_skill_progress`, `student_mistakes`, and `ai_conversations` exclusively permit:
     `using (public.owns_student_profile(student_id) or public.is_admin())`.
   - A teacher attempting to view assigned students, review homework, or assess essays is blocked by PostgreSQL RLS.
2. **Missing Core Academic & LMS Domain (Tech Debt P1):**
   - No `courses`, `course_modules`, `lessons`, `lesson_resources`, or `lesson_skill_tags`.
   - No `classes`, `class_members`, or `class_teachers`.
   - No `assignments` or `assignment_resources`.
   - No `submissions`, `submission_attachments`, `assessment_results`, or `feedback`.
   - No `learning_paths` or `practice_attempts`.
3. **Incomplete Profile Schema:**
   - Table `profiles` lacks `full_name`, `avatar_url`, `phone_number`, `account_status`, and `preferred_language`.
4. **Missing Operational & Auditing Domain:**
   - No `audit_logs`, `system_settings`, `ai_usage_logs`, `ai_feedback_records`, or `knowledge_ingestion_jobs`.

---

# 3. ENVIRONMENT & CREDENTIAL STATUS AUDIT

### 3.1 Variable Configuration Breakdown

```text
Environment File: .env.local (present in workspace root)
--------------------------------------------------------------------------------
NEXT_PUBLIC_SUPABASE_URL              : MISSING / UNSET (P0 Blocker)
NEXT_PUBLIC_SUPABASE_PUBLISHABLE_KEY  : CONFIGURED (length: 46)
SUPABASE_SECRET_KEY / SERVICE_ROLE    : MISSING / UNSET (P0 Blocker)
SUPABASE_DB_URL                       : MISSING / UNSET
GEMINI_API_KEY                        : CONFIGURED (length: 53)
CHROMA_PERSIST_DIR                    : CONFIGURED (data/chroma)
CHROMA_COLLECTION                     : CONFIGURED (zimweb_ielts_knowledge_v2)
```

### 3.2 Security Risk Evaluation
- No secret keys are exposed in client-facing code or Git history.
- Missing `NEXT_PUBLIC_SUPABASE_URL` and `SUPABASE_SECRET_KEY` prevents live network connection to cloud Supabase.
- Under Section 9 of Mission 4 prompt (*"If no database connection is available, complete static SQL validation and mark live integration as BLOCKED"*), the execution will perform static SQL validation and automated offline schema verification.

---

# 4. INFRASTRUCTURE & TOOLING AUDIT

1. **Supabase CLI:** `NOT INSTALLED`. Command `supabase` returns `CommandNotFoundException`.
2. **PostgreSQL Client (psql):** `VERIFIED`. Located at `C:\Program Files\PostgreSQL\18\bin\psql.exe`.
3. **Local PostgreSQL Service:**
   - Process `postgresql-x64-18` is running on port 5432.
   - Command line: `"C:\Program Files\PostgreSQL\18\bin\pg_ctl.exe" runservice -N "postgresql-x64-18" -D "D:\dataSOCRAG" -w`.
   - Data directory `D:\dataSOCRAG` belongs to an external host project and is password-protected with `scram-sha-256`.
   - **Protection Protocol:** In strict accordance with Non-Negotiable Rules 4 & 13 (*"Do not delete or overwrite existing database records"*, *"Never run destructive SQL"*), `D:\dataSOCRAG` is treated as a protected resource and will NOT be modified or used as a scratch database.

---

# 5. MIGRATION STRATEGY FOR MISSION 4

To ensure strict reproducibility and preserve audit history:

1. **Preserve Foundation Migration:**
   - The existing migration `supabase/migrations/202611220001_zim_learning_foundation.sql` will be preserved unchanged (recorded SHA-256: `1F3067C463E42FD36BA369C25A5DFDFA3BCDF3382FE84D093037E8286192167C`).
2. **Author Forward Migration:**
   - Create forward timestamped migration `supabase/migrations/202611230002_zim_learning_platform_schema.sql`.
   - Implement the complete normalized schema (Profiles, Roles, Courses, Lessons, Classes, Assignments, Submissions, Feedback, Progress, AI Logs, Audit Logs).
   - Author secure PostgreSQL helper functions (`is_admin`, `is_teacher`, `is_student`, `is_enrolled_student`, `can_access_submission`).
   - Enable RLS on 100% of tables and implement the complete access matrix for STUDENT, TEACHER, and ADMIN.
   - Enforce Supabase Storage bucket security policies.
3. **Static SQL Validation:**
   - Build automated Python test suite to statically validate the complete schema DDL, constraint validity, foreign key relationships, RLS coverage, and trigger mechanics.
