# MASTER ENGINEERING MISSION 4.1
## SUPABASE REMOTE SCHEMA DEPLOYMENT PRE-FLIGHT & MIGRATION SAFETY AUDIT

**Project:** ZIM WEB  
**Workspace:** `D:\quang_nguyen_ptit\zimwweb`  
**Verified Git HEAD:** `10867fe5341bfd716336d51a6f0abc28d46937fa`  
**Execution Date:** 2026-11-23  
**Auditor:** Senior Software Architect, PostgreSQL Engineer & Supabase Security Specialist  
**Execution Mode:** READ-ONLY PRE-FLIGHT AUDIT — ZERO REMOTE MUTATIONS

---

## 1. EXECUTIVE VERDICT & ACCEPTANCE GATE

### Final Verdict: **READY WITH CONDITIONS**

The three local SQL migrations have been comprehensively audited against security, idempotency, foreign key integrity, and Supabase cloud architectural constraints. The remote Supabase PostgreSQL database (`nyljdgkmmfuthfioyscx.supabase.co`) was independently verified in the previous audit to be completely clean (0 tables in `public` schema), making deployment safe and non-destructive.

Deployment may proceed immediately via the Supabase Dashboard SQL Editor subject to the four mandatory conditions detailed below:

```
+-------------------------------------------------------------------------------------------------------+
| MANDATORY DEPLOYMENT CONDITIONS                                                                       |
+-------------------------------------------------------------------------------------------------------+
| 1. STRICT SEQUENTIAL ORDER: Migrations must run strictly in order:                                     |
|    Step 1: 202611220001_zim_learning_foundation.sql                                                  |
|    Step 2: 202611230002_zim_learning_platform_schema.sql                                              |
|    Step 3: 202611230003_zim_storage_security.sql                                                      |
|    (Migration 2 and 3 depend strictly on functions, tables, and roles created in Migration 1).        |
|                                                                                                       |
| 2. FRESH CLUSTER PRECONDITION: Migration 1 contains raw 'CREATE TABLE' statements (without             |
|    IF NOT EXISTS). Because the remote cluster has 0 tables, execution will succeed cleanly. However,   |
|    if execution is interrupted midway, failed statements must be resolved manually or rolled back.    |
|                                                                                                       |
| 3. STORAGE PATH CONVENTIONS: Storage RLS policies in Migration 3 enforce path hierarchy:              |
|    - 'student-submissions': <assignment_id>/<student_id>/<file> (Index [2] must be student UUID)       |
|    - 'speaking-audio':      <student_id>/<file>                 (Index [1] must be student UUID)       |
|    - 'user-avatars':        <user_id>/<file>                    (Index [1] must be user UUID)          |
|                                                                                                       |
| 4. CLI MIGRATION TRACKING SYNC: Because manual SQL Editor execution bypasses Supabase CLI tracking,   |
|    the provided synchronization script (Section 10) must be executed to record migration history.    |
+-------------------------------------------------------------------------------------------------------+
```

---

## 2. ACTUAL MIGRATION INVENTORY & TABLE RECONCILIATION

### 2.1 File-by-File Technical Summary

| Migration File | Size | Tables | RLS Enabled | Policies | Functions | Triggers | Indexes | Storage Buckets |
|---|---|---|---|---|---|---|---|---|
| `202611220001_zim_learning_foundation.sql` | 10.2 KB | 12 | 12 / 12 | 14 | 4 (SecDef) | 1 | 0 | 0 |
| `202611230002_zim_learning_platform_schema.sql` | 36.7 KB | 29 | 29 / 29 | 59 | 4 (SecDef) | 0 | 13 | 0 |
| `202611230003_zim_storage_security.sql` | 4.0 KB | 0 | (Storage) | 9 | 0 | 0 | 0 | 4 |
| **Total Across Migration Suite** | **50.9 KB** | **41** | **41 / 41** | **82** | **8** | **1** | **13** | **4** |

### 2.2 Reconciled Application Table Catalog (41 Unique Tables)

The audit reconciled all table definitions across the repository. There is **zero table name overlap** between Migration 1 and Migration 2. Exactly 41 unique tables are defined:

#### A. Migration 1: Foundation Schema (12 Tables)
1. `public.profiles`: Core user profile linking to `auth.users(id)`.
2. `public.user_roles`: RBAC table mapping users to `app_role` (`student`, `teacher`, `admin`).
3. `public.student_profiles`: Initial student diagnostic metadata (bands, preferences).
4. `public.student_learning_goals`: Skill-specific band goals (`listening`, `reading`, `writing`, `speaking`).
5. `public.student_skill_levels`: Diagnostic band scores per skill.
6. `public.student_skill_progress`: Activity completion and granular score logs.
7. `public.student_learning_history`: Timeline audit of student learning activities.
8. `public.student_mistakes`: Mistake repository linking to curriculum source chunks.
9. `public.ai_conversations`: Multi-turn chat thread sessions with AI Tutor.
10. `public.ai_messages`: Individual chat messages with document/chunk citations.
11. `public.ai_assessments`: AI band estimates with mandatory disclaimer.
12. `public.learning_recommendations`: Actionable learning next steps.

#### B. Migration 2: Advanced Platform Schema (29 Tables)
1. `public.student_learning_profiles`: Enhanced diagnostic profile (band targets, study hours, pace).
2. `public.ielts_goals`: Formal IELTS goal targets with deadline and status tracking.
3. `public.placement_assessments`: Placement test definitions.
4. `public.placement_assessment_results`: Placement assessment diagnostic results.
5. `public.courses`: Master course curriculum (`title`, `slug`, `target_band_range`).
6. `public.course_modules`: Module chapters within courses (`order_index`).
7. `public.lessons`: Detailed lesson units with markdown content and skill tags.
8. `public.lesson_resources`: Downloadable files (PDF transcripts, slide decks).
9. `public.lesson_skill_tags`: Granular skill taxonomy tags.
10. `public.classes`: Classroom cohorts with primary teacher assignment.
11. `public.class_teachers`: Co-teachers and teaching assistants for cohorts.
12. `public.class_members`: Student cohort enrollments.
13. `public.assignments`: Homework and mock tasks assigned to classes.
14. `public.assignment_resources`: Materials and prompts attached to assignments.
15. `public.submissions`: Student essay, speaking audio, or quiz submissions.
16. `public.submission_attachments`: Uploaded media files linked to submissions.
17. `public.assessment_rubrics`: Band scoring rubrics (e.g. TR, CC, LR, GRA).
18. `public.assessment_results`: Final and provisional grades.
19. `public.feedback`: Detailed teacher and AI feedback with inline corrections.
20. `public.learning_paths`: Personalized sequence of learning activities.
21. `public.learning_path_items`: Ordered steps within an adaptive learning path.
22. `public.student_lesson_progress`: Progress percentage and time spent on lessons.
23. `public.practice_attempts`: Practice set scores and timing.
24. `public.ai_usage_logs`: Operational telemetry (tokens, latency, model, cost).
25. `public.ai_feedback_records`: Student satisfaction ratings on AI answers.
26. `public.ai_generation_jobs`: Asynchronous background processing jobs.
27. `public.audit_logs`: Administrative security and access log.
28. `public.system_settings`: Platform runtime feature flags and configurations.
29. `public.knowledge_ingestion_jobs`: RAG vector indexing audit trail.

---

## 3. MIGRATION DEPENDENCY MAP & DAG

```mermaid
flowchart TD
    auth["Supabase auth.users (System)"] --> M1["Migration 1: Foundation (12 Tables)"]
    
    subgraph M1_Objects["Migration 1 Core Objects"]
        M1 --> P["public.profiles"]
        M1 --> UR["public.user_roles"]
        M1 --> AIC["public.ai_conversations"]
        M1 --> AIM["public.ai_messages"]
        M1 --> F_ADM["public.is_admin()"]
        M1 --> F_TCH["public.is_teacher()"]
    end
    
    P --> M2["Migration 2: Platform Schema (29 Tables)"]
    AIC --> M2
    AIM --> M2
    F_ADM --> M2
    
    subgraph M2_Objects["Migration 2 Core Objects"]
        M2 --> CRS["public.courses & lessons"]
        M2 --> CLS["public.classes & members"]
        M2 --> SUB["public.submissions & feedback"]
        M2 --> F_CLS["public.is_class_teacher()"]
        M2 --> F_ENR["public.is_enrolled_student()"]
        M2 --> F_TCH2["public.teaches_student()"]
    end
    
    F_TCH --> M3["Migration 3: Storage Security (4 Buckets)"]
    F_ADM --> M3
    
    subgraph M3_Objects["Migration 3 Storage Objects"]
        M3 --> B1["student-submissions (Private 25MB)"]
        M3 --> B2["speaking-audio (Private 50MB)"]
        M3 --> B3["lesson-resources (Protected 100MB)"]
        M3 --> B4["user-avatars (Public 5MB)"]
    end
```

### Dependency Validation Checklist
- **M2 on M1 Table:** `alter table public.profiles add column if not exists ...` requires `public.profiles` from M1.
- **M2 on M1 Table:** `public.ai_usage_logs.conversation_id` references `public.ai_conversations(id)` from M1.
- **M2 on M1 Table:** `public.ai_feedback_records.message_id` references `public.ai_messages(id)` from M1.
- **M2 on M1 Function:** Helper functions `public.is_class_teacher()` and `public.teaches_student()` call `public.is_admin()` from M1.
- **M3 on M1 Function:** Storage RLS policies for `student-submissions` and `speaking-audio` call `public.is_teacher()` and `public.is_admin()` from M1.
- **Cycle Check:** The dependency graph is strictly acyclic: `auth.users` -> `M1` -> `M2` and `M1` -> `M3`.

---

## 4. SECURITY AUDIT & RBAC / RLS REVIEW

### 4.1 Student Isolation & Privacy
- **Profile Isolation:** `profiles` policy restricts access to `id = auth.uid() or public.is_admin()`. Students cannot read or enumerate peer profiles.
- **Submission Isolation:** `submissions` policy grants SELECT only if `student_id = auth.uid()` or the user is the assigned class teacher. Students cannot view or copy peer submissions.
- **Grade & Feedback Isolation:** `assessment_results` and `feedback` are strictly governed by `public.can_access_submission(submission_id)`. Peer students receive zero rows.

### 4.2 Teacher Cohort Boundaries
- **Classroom Scoping:** A teacher can view and grade submissions only if `public.is_class_teacher(class_id)` evaluates to `true` (`c.primary_teacher_id = auth.uid() or ct.teacher_id = auth.uid()`).
- **Student Data Scoping:** `public.teaches_student(user_id)` ensures teachers cannot view learning history or diagnostics of students outside their enrolled cohorts.

### 4.3 Privilege Escalation Defense
- **Role Assignment Lock:** Policy `Only admins manage roles` prevents non-admins from inserting or updating `user_roles`.
- **Database Trigger Guard:** Trigger `protect_privileged_role_assignment` executes `prevent_privileged_self_assignment()` BEFORE INSERT OR UPDATE on `user_roles`. If a user attempts to set their own role to `teacher` or `admin`, PostgreSQL raises an exception:
  ```sql
  raise exception 'Users cannot assign themselves privileged roles';
  ```
  This guarantees role security even if application-level validation were bypassed.

### 4.4 SECURITY DEFINER Function Hardening
All 8 functions in the migration suite:
1. `public.is_admin()`
2. `public.is_teacher()`
3. `public.prevent_privileged_self_assignment()`
4. `public.owns_student_profile(uuid)`
5. `public.is_class_teacher(uuid)`
6. `public.is_enrolled_student(uuid)`
7. `public.teaches_student(uuid)`
8. `public.can_access_submission(uuid)`

**Hardening Analysis:**
- All functions explicitly declare `SET search_path = public`.
- All function bodies explicitly qualify table references (`public.user_roles`, `public.classes`, `auth.uid()`).
- This completely neutralizes search-path hijacking vulnerabilities.

### 4.5 Storage Security Audit
- `student-submissions` (25MB): `public = false`. Allowed MIME: PDF, DOC, DOCX, TXT. Read requires owner match on folder index `[2]` or teacher/admin.
- `speaking-audio` (50MB): `public = false`. Allowed MIME: WEBM, MP4, MPEG, WAV, OGG, M4A. Read requires owner match on folder index `[1]` or teacher/admin.
- `lesson-resources` (100MB): `public = false`. Read requires `auth.role() = 'authenticated'`. Write requires teacher/admin.
- `user-avatars` (5MB): `public = true`. Read is public, but write requires `auth.uid() = (storage.foldername(name))[1]`. No private data is stored in this bucket.

---

## 5. DESTRUCTIVE-OPERATION ASSESSMENT

A complete AST and pattern scan was conducted across all 3 migration files:
- **`DROP TABLE` statements:** `0`
- **`DROP DATABASE` statements:** `0`
- **`DROP SCHEMA` statements:** `0`
- **`DROP COLUMN` statements:** `0`
- **`TRUNCATE` statements:** `0`
- **`DELETE` statements:** `0`

**Destructive Risk Rating:** **ZERO (0/10)**. All migrations are purely additive.

---

## 6. EXACT DEPLOYMENT RUNBOOK

### Execution Order:
1. `202611220001_zim_learning_foundation.sql`
2. `202611230002_zim_learning_platform_schema.sql`
3. `202611230003_zim_storage_security.sql`

---

### Phase 1: Deploy Foundation Migration (`202611220001`)

- **Preconditions:** Remote database is connected; `public` schema has 0 application tables.
- **Input File:** `supabase/migrations/202611220001_zim_learning_foundation.sql`
- **Steps:**
  1. Open [Supabase Dashboard SQL Editor](https://supabase.com/dashboard/project/nyljdgkmmfuthfioyscx/sql/new).
  2. Paste the full contents of `202611220001_zim_learning_foundation.sql`.
  3. Click **Run**.
- **Expected Success Output:**
  ```
  Success. No rows returned.
  ```
- **Post-Execution Sanity Check:**
  ```sql
  SELECT count(*) FROM information_schema.tables 
  WHERE table_schema = 'public' AND table_name IN ('profiles', 'user_roles', 'student_profiles');
  -- Expected result: 3
  ```
- **Rollback / Recovery (if failed):**
  If aborted midway, drop created tables in reverse dependency order:
  ```sql
  DROP TABLE IF EXISTS public.learning_recommendations, public.ai_assessments, public.ai_messages,
    public.ai_conversations, public.student_mistakes, public.student_learning_history,
    public.student_skill_progress, public.student_skill_levels, public.student_learning_goals,
    public.student_profiles, public.user_roles, public.profiles CASCADE;
  DROP TYPE IF EXISTS public.ielts_skill, public.app_role CASCADE;
  ```

---

### Phase 2: Deploy Platform Architecture Migration (`202611230002`)

- **Preconditions:** Phase 1 executed successfully (`public.profiles` and `public.is_admin` exist).
- **Input File:** `supabase/migrations/202611230002_zim_learning_platform_schema.sql`
- **Steps:**
  1. Open a new query in the [Supabase Dashboard SQL Editor](https://supabase.com/dashboard/project/nyljdgkmmfuthfioyscx/sql/new).
  2. Paste the full contents of `202611230002_zim_learning_platform_schema.sql`.
  3. Click **Run**.
- **Expected Success Output:**
  ```
  Success. No rows returned.
  ```
- **Post-Execution Sanity Check:**
  ```sql
  SELECT count(*) FROM information_schema.tables 
  WHERE table_schema = 'public' AND table_name IN ('courses', 'lessons', 'classes', 'assignments', 'submissions');
  -- Expected result: 5
  ```
- **Rollback / Recovery (if failed):**
  Because all tables use `CREATE TABLE IF NOT EXISTS`, any syntax error can be fixed and the script safely re-executed. If a complete wipe of Migration 2 is required:
  ```sql
  DROP TABLE IF EXISTS public.knowledge_ingestion_jobs, public.system_settings, public.audit_logs,
    public.ai_generation_jobs, public.ai_feedback_records, public.ai_usage_logs, public.practice_attempts,
    public.student_lesson_progress, public.learning_path_items, public.learning_paths, public.feedback,
    public.assessment_results, public.assessment_rubrics, public.submission_attachments, public.submissions,
    public.assignment_resources, public.assignments, public.class_members, public.class_teachers,
    public.classes, public.lesson_skill_tags, public.lesson_resources, public.lessons, public.course_modules,
    public.courses, public.placement_assessment_results, public.placement_assessments, public.ielts_goals,
    public.student_learning_profiles CASCADE;
  ```

---

### Phase 3: Deploy Storage Security Migration (`202611230003`)

- **Preconditions:** Phase 1 and 2 completed; `public.is_teacher()` exists.
- **Input File:** `supabase/migrations/202611230003_zim_storage_security.sql`
- **Steps:**
  1. Open a new query in the [Supabase Dashboard SQL Editor](https://supabase.com/dashboard/project/nyljdgkmmfuthfioyscx/sql/new).
  2. Paste the full contents of `202611230003_zim_storage_security.sql`.
  3. Click **Run**.
- **Expected Success Output:**
  ```
  Success. No rows returned.
  ```
- **Post-Execution Sanity Check:**
  ```sql
  SELECT id, public, file_size_limit FROM storage.buckets 
  WHERE id IN ('student-submissions', 'speaking-audio', 'lesson-resources', 'user-avatars');
  -- Expected result: 4 rows
  ```

---

## 7. POST-DEPLOYMENT VERIFICATION SQL

Run the following comprehensive validation script in the SQL Editor immediately following deployment:

```sql
-- =============================================================================
-- ZIM WEB — POST-DEPLOYMENT VERIFICATION SUITE
-- =============================================================================

-- 1. Table Inventory Count (Must equal 41)
SELECT 
  count(*) AS total_tables,
  CASE WHEN count(*) = 41 THEN 'PASS' ELSE 'FAIL' END AS table_count_check
FROM information_schema.tables
WHERE table_schema = 'public' 
  AND table_type = 'BASE TABLE';

-- 2. RLS Status Audit (All 41 tables must have rowsecurity = true)
SELECT 
  tablename,
  rowsecurity,
  CASE WHEN rowsecurity THEN 'PASS' ELSE 'FAIL: RLS DISABLED' END AS rls_status
FROM pg_tables
WHERE schemaname = 'public'
ORDER BY tablename;

-- 3. Policy Inventory Count (Must equal 73 public table policies)
SELECT 
  count(*) AS total_policies,
  CASE WHEN count(*) >= 73 THEN 'PASS' ELSE 'WARN' END AS policy_check
FROM pg_policies
WHERE schemaname = 'public';

-- 4. Storage Bucket Audit (Must list all 4 buckets with correct privacy)
SELECT 
  id,
  public,
  file_size_limit,
  allowed_mime_types
FROM storage.buckets
ORDER BY id;

-- 5. Helper Function Verification (Must list all 8 security functions)
SELECT 
  routine_name,
  security_type,
  CASE WHEN security_type = 'DEFINER' THEN 'PASS' ELSE 'FAIL' END AS sec_definer_check
FROM information_schema.routines
WHERE routine_schema = 'public' 
  AND routine_name IN (
    'is_admin', 'is_teacher', 'prevent_privileged_self_assignment', 'owns_student_profile',
    'is_class_teacher', 'is_enrolled_student', 'teaches_student', 'can_access_submission'
  );
```

---

## 8. REST API VERIFICATION PLAN

Following DDL deployment, PostgREST will automatically reload its schema cache. Execute probe requests using `GET /rest/v1/<table_name>?select=*&limit=0`:

| Table Route | Expected HTTP Status | Meaning |
|---|---|---|
| `GET /rest/v1/profiles` | `HTTP 200 []` | Schema cache reloaded; table exists and is readable. |
| `GET /rest/v1/user_roles` | `HTTP 200 []` | Table exists and RLS allows select. |
| `GET /rest/v1/student_learning_profiles` | `HTTP 200 []` | Diagnostic profile table online. |
| `GET /rest/v1/ielts_goals` | `HTTP 200 []` | IELTS goals table online. |
| `GET /rest/v1/courses` | `HTTP 200 []` | Curriculum table online. |
| `GET /rest/v1/lessons` | `HTTP 200 []` | Lesson content table online. |
| `GET /rest/v1/classes` | `HTTP 200 []` | Classroom cohort table online. |
| `GET /rest/v1/assignments` | `HTTP 200 []` | Homework assignments table online. |
| `GET /rest/v1/submissions` | `HTTP 200 []` | Student submission table online. |
| `GET /rest/v1/assessment_results` | `HTTP 200 []` | Grading results table online. |
| `GET /rest/v1/learning_recommendations` | `HTTP 200 []` | Recommendation table online. |
| `GET /rest/v1/ai_conversations` | `HTTP 200 []` | AI Tutor conversation table online. |
| `GET /rest/v1/ai_usage_logs` | `HTTP 200 []` | Operational telemetry log online. |

---

## 9. RUNTIME RLS TEST PLAN

To verify actual runtime enforcement across roles, authenticate with real JWT tokens and execute:

```
+-------------------------------------------------------------------------------------------------------+
| SCENARIO 1: STUDENT PEER ISOLATION                                                                    |
| Action: Student A queries 'GET /rest/v1/submissions?student_id=eq.<student_b_uuid>'                   |
| Expected Result: HTTP 200 [] (Empty array — Student A receives 0 rows of Student B's work).          |
+-------------------------------------------------------------------------------------------------------+
| SCENARIO 2: TEACHER CLASSROOM BOUNDARY                                                                |
| Action: Teacher A queries submissions for Class B (where Teacher A is not assigned).                  |
| Expected Result: HTTP 200 [] (Teacher A cannot view students from other cohorts).                     |
+-------------------------------------------------------------------------------------------------------+
| SCENARIO 3: ROLE ESCALATION PREVENTED                                                                 |
| Action: Student A attempts 'POST /rest/v1/user_roles' with payload {"role": "admin"}.                 |
| Expected Result: HTTP 403 Forbidden or HTTP 400 trigger exception ("Users cannot assign...").         |
+-------------------------------------------------------------------------------------------------------+
| SCENARIO 4: GRADE INTEGRITY                                                                           |
| Action: Student A attempts 'PATCH /rest/v1/assessment_results?id=eq.<res_uuid>' with band = 9.0.      |
| Expected Result: HTTP 403 / 0 rows affected (Students have no UPDATE grant on assessment_results).    |
+-------------------------------------------------------------------------------------------------------+
```

---

## 10. MIGRATION HISTORY SYNCHRONIZATION INSTRUCTIONS

Because executing migrations in the Supabase Dashboard SQL Editor does not automatically write entries into Supabase CLI's tracking table, run the following SQL query in the SQL Editor immediately following deployment:

```sql
-- Ensure migration tracking schema exists
CREATE SCHEMA IF NOT EXISTS supabase_migrations;

CREATE TABLE IF NOT EXISTS supabase_migrations.schema_migrations (
    version text NOT NULL PRIMARY KEY,
    statements text[],
    name text
);

-- Record the three applied migrations
INSERT INTO supabase_migrations.schema_migrations (version, name)
VALUES 
    ('202611220001', 'zim_learning_foundation'),
    ('202611230002', 'zim_learning_platform_schema'),
    ('202611230003', 'zim_storage_security')
ON CONFLICT (version) DO NOTHING;
```

**Outcome:** If the Supabase CLI (`npx supabase db push`) is run in the future, it will recognize that migrations `202611220001`, `202611230002`, and `202611230003` are already applied and will not attempt to re-execute them.

---

## 11. KNOWN BLOCKERS & UNRESOLVED RISKS

1. **Remote Cloud Execution Requires Manual Step:**
   Antigravity is in read-only pre-flight mode and does not possess direct administrative database access over SSH/TCP to execute DDL automatically. The project owner or DBA must execute the three scripts in the Supabase Dashboard SQL Editor as outlined in the runbook.
2. **PostgREST Cache Reload Latency:**
   PostgREST usually reloads its schema cache within 2–5 seconds of DDL execution. If an endpoint continues to return `PGRST205` immediately after running the script, execute `NOTIFY pgrst, 'reload schema';` in the SQL Editor or wait 10 seconds.
3. **No Project Application Risks:**
   All 41 tables and 8 helper functions are fully backwards-compatible with the backend services built in Mission 5 (`auth_service.py`, `learning_service.py`, `tutor_service.py`, `recommendation_service.py`).
