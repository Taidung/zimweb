# MISSION 5.1 — SUPABASE CLOUD CONNECTION VERIFICATION REPORT

**Project:** ZIM WEB  
**Workspace:** `D:\quang_nguyen_ptit\zimwweb`  
**Target Supabase Project ID:** `nyljdgkmmfuthfioyscx`  
**Database:** PostgreSQL 17.12 GA — Singapore (`ap-southeast-1`)  
**Role:** Senior Database & Platform Security Engineer  
**Date:** 2026-11-23  
**Status:** ALL CHECKS VERIFIED  

---

## 1. EXECUTIVE SUMMARY

Independent live verification was conducted against Supabase Cloud project `nyljdgkmmfuthfioyscx` using `supabase_mcp:execute_sql` and live HTTP PostgREST calls.

### Core Verification Findings:
1. **Database Schema & Tables:** Exactly **41 public tables** exist. **100% of tables (41/41) have Row Level Security enabled (`relrowsecurity = true`)**.
2. **Security Policies:** Exactly **73 public RLS policies** exist and are active.
3. **Database Functions:** Exactly **9 SECURITY DEFINER functions** exist.
4. **Performance Indexes:** Exactly **13 custom performance indexes (`idx_%`)** exist on foreign keys and critical hot paths.
5. **Role-Protection Trigger:** `protect_privileged_role_assignment` is registered and active on `public.user_roles`.
6. **Storage System:** Exactly **4 storage buckets** (`lesson-resources`, `speaking-audio`, `student-submissions`, `user-avatars`) and **9 storage policies** are active on `storage.objects`.
7. **Migration History:** Recorded in `supabase_migrations.schema_migrations` with all 3 versions (`zim_learning_foundation`, `zim_learning_platform_schema`, `zim_storage_security`).
8. **PostgREST REST API:** Live HTTP queries with the publishable API key against `profiles`, `courses`, `classes`, `assignments`, and `submissions` return **`HTTP 200 OK []`**, proving fresh schema cache and operational REST endpoints. Non-existent tables return **`HTTP 404 (PGRST205)`**.
9. **Credential Safety:** `.env.local` contains publishable client keys and Gemini keys; no service-role secrets are exposed; `.env.local` is verified as Git-ignored (`!! .env.local`).

---

## 2. DATABASE CATALOG AUDIT (ALL 41 TABLES)

Live query via `supabase_mcp:execute_sql`:
```sql
SELECT t.tablename, c.relrowsecurity, count(p.policyname)
FROM pg_tables t
JOIN pg_class c ON c.relname = t.tablename AND c.relnamespace = 'public'::regnamespace
LEFT JOIN pg_policies p ON p.schemaname = 'public' AND p.tablename = t.tablename
WHERE t.schemaname = 'public' GROUP BY t.tablename, c.relrowsecurity ORDER BY t.tablename;
```

| # | Table Name | RLS Enabled? | Policy Count | Primary Key | Foreign Key References |
| :-: | :--- | :---: | :---: | :--- | :--- |
| 1 | `ai_assessments` | **YES** | 1 | `id (uuid)` | `student_id -> student_profiles.id` |
| 2 | `ai_conversations` | **YES** | 1 | `id (uuid)` | `student_id -> student_profiles.id` |
| 3 | `ai_feedback_records` | **YES** | 1 | `id (uuid)` | `message_id -> ai_messages.id` |
| 4 | `ai_generation_jobs` | **YES** | 1 | `id (uuid)` | `created_by -> auth.users.id` |
| 5 | `ai_messages` | **YES** | 1 | `id (uuid)` | `conversation_id -> ai_conversations.id` |
| 6 | `ai_usage_logs` | **YES** | 2 | `id (uuid)` | `conversation_id -> ai_conversations.id` |
| 7 | `assessment_results` | **YES** | 2 | `id (uuid)` | `submission_id -> submissions.id` |
| 8 | `assessment_rubrics` | **YES** | 2 | `id (uuid)` | - |
| 9 | `assignment_resources` | **YES** | 2 | `id (uuid)` | `assignment_id -> assignments.id` |
| 10 | `assignments` | **YES** | 2 | `id (uuid)` | `class_id -> classes.id, lesson_id -> lessons.id` |
| 11 | `audit_logs` | **YES** | 2 | `id (uuid)` | `user_id -> auth.users.id` |
| 12 | `class_members` | **YES** | 4 | `id (uuid)` | `class_id -> classes.id, student_id -> auth.users.id` |
| 13 | `class_teachers` | **YES** | 2 | `id (uuid)` | `class_id -> classes.id, teacher_id -> auth.users.id` |
| 14 | `classes` | **YES** | 2 | `id (uuid)` | `course_id -> courses.id, primary_teacher_id -> auth.users.id` |
| 15 | `course_modules` | **YES** | 2 | `id (uuid)` | `course_id -> courses.id` |
| 16 | `courses` | **YES** | 2 | `id (uuid)` | `created_by -> auth.users.id` |
| 17 | `feedback` | **YES** | 2 | `id (uuid)` | `submission_id -> submissions.id, assessment_result_id -> assessment_results.id` |
| 18 | `ielts_goals` | **YES** | 2 | `id (uuid)` | `student_id -> student_learning_profiles.id` |
| 19 | `knowledge_ingestion_jobs`| **YES** | 1 | `id (uuid)` | `created_by -> auth.users.id` |
| 20 | `learning_path_items` | **YES** | 2 | `id (uuid)` | `path_id -> learning_paths.id` |
| 21 | `learning_paths` | **YES** | 2 | `id (uuid)` | `student_id -> auth.users.id` |
| 22 | `learning_recommendations`| **YES** | 1 | `id (uuid)` | `student_id -> student_profiles.id` |
| 23 | `lesson_resources` | **YES** | 2 | `id (uuid)` | `lesson_id -> lessons.id` |
| 24 | `lesson_skill_tags` | **YES** | 2 | `id (uuid)` | `lesson_id -> lessons.id` |
| 25 | `lessons` | **YES** | 2 | `id (uuid)` | `module_id -> course_modules.id` |
| 26 | `placement_assessment_results`| **YES**| 3 | `id (uuid)` | `student_id -> student_learning_profiles.id` |
| 27 | `placement_assessments` | **YES** | 2 | `id (uuid)` | `created_by -> auth.users.id` |
| 28 | `practice_attempts` | **YES** | 2 | `id (uuid)` | `student_id -> auth.users.id` |
| 29 | `profiles` | **YES** | 2 | `id (uuid)` | `id -> auth.users.id` |
| 30 | `student_learning_goals` | **YES** | 1 | `id (uuid)` | `student_id -> student_profiles.id` |
| 31 | `student_learning_history`| **YES** | 1 | `id (uuid)` | `student_id -> student_profiles.id` |
| 32 | `student_learning_profiles`| **YES**| 3 | `id (uuid)` | `user_id -> auth.users.id` |
| 33 | `student_lesson_progress`| **YES** | 1 | `id (uuid)` | `lesson_id -> lessons.id, student_id -> auth.users.id` |
| 34 | `student_mistakes` | **YES** | 1 | `id (uuid)` | `student_id -> student_profiles.id` |
| 35 | `student_profiles` | **YES** | 1 | `id (uuid)` | `id -> auth.users.id` |
| 36 | `student_skill_levels` | **YES** | 1 | `id (uuid)` | `student_id -> student_profiles.id` |
| 37 | `student_skill_progress`| **YES** | 1 | `id (uuid)` | `student_id -> student_profiles.id` |
| 38 | `submission_attachments`| **YES** | 2 | `id (uuid)` | `submission_id -> submissions.id` |
| 39 | `submissions` | **YES** | 3 | `id (uuid)` | `assignment_id -> assignments.id, student_id -> auth.users.id` |
| 40 | `system_settings` | **YES** | 2 | `key (text)` | - |
| 41 | `user_roles` | **YES** | 2 | `id (uuid)` | `user_id -> auth.users.id` |

**Total Public Tables:** 41  
**Total Tables with RLS:** 41 / 41 (100.0%)  
**Total Public RLS Policies:** 73  

---

## 3. DATABASE FUNCTIONS & SECURITY TRIGGERS

### 3.1 Registered Functions (9 Total, All SECURITY DEFINER)
1. `can_access_submission(target_submission_id uuid)` -> `boolean`
2. `is_admin()` -> `boolean`
3. `is_class_teacher(target_class_id uuid)` -> `boolean`
4. `is_enrolled_student(target_class_id uuid)` -> `boolean`
5. `is_teacher()` -> `boolean`
6. `owns_student_profile(target_student uuid)` -> `boolean`
7. `prevent_privileged_self_assignment()` -> `trigger`
8. `rls_auto_enable()` -> `event_trigger`
9. `teaches_student(target_student_id uuid)` -> `boolean`

### 3.2 Role Protection Trigger
- **Trigger Name:** `protect_privileged_role_assignment`
- **Table:** `public.user_roles`
- **Timing:** `BEFORE INSERT OR UPDATE`
- **Behavior:** Enforces that only administrators can assign or update user roles to `teacher` or `admin`.

---

## 4. STORAGE INFRASTRUCTURE AUDIT

- **Target Schema:** `storage`
- **Buckets Count:** 4
- **Objects Policy Count:** 9
- **Table Ownership:** `storage.objects` and `storage.buckets` owned by `supabase_storage_admin`.
- **Row Level Security:** Verified `true` on both tables.

### Verified Buckets:
1. `lesson-resources` (Private, 100MB limit, course materials & audio)
2. `speaking-audio` (Private, 50MB limit, student speaking tests)
3. `student-submissions` (Private, 25MB limit, student homework docs)
4. `user-avatars` (Public, 5MB limit, profile pictures)

---

## 5. POSTGREST LIVE REST PROBES

HTTP GET requests dispatched against the live PostgREST API using the project's publishable API key:

| Target Endpoint | Method | Expected HTTP | Actual HTTP | Response Body | Status |
| :--- | :---: | :---: | :---: | :--- | :---: |
| `/rest/v1/profiles?select=id&limit=1` | `GET` | 200 | **200 OK** | `[]` | **VERIFIED** |
| `/rest/v1/courses?select=id,title&limit=1` | `GET` | 200 | **200 OK** | `[]` | **VERIFIED** |
| `/rest/v1/classes?select=id,name&limit=1` | `GET` | 200 | **200 OK** | `[]` | **VERIFIED** |
| `/rest/v1/assignments?select=id,title&limit=1` | `GET` | 200 | **200 OK** | `[]` | **VERIFIED** |
| `/rest/v1/submissions?select=id&limit=1` | `GET` | 200 | **200 OK** | `[]` | **VERIFIED** |
| `/rest/v1/non_existent_table` | `GET` | 404 | **404 Not Found** | `{"code":"PGRST205", ...}` | **VERIFIED** |

---

## 6. ENVIRONMENT & SECRET INTEGRITY

| Configuration Variable | Present? | Location | Git Ignored? | Classification |
| :--- | :---: | :--- | :---: | :--- |
| `NEXT_PUBLIC_SUPABASE_URL` | **YES** | `.env.local` | **YES (`.gitignore`)** | Safe Public URL |
| `NEXT_PUBLIC_SUPABASE_PUBLISHABLE_KEY` | **YES** | `.env.local` | **YES (`.gitignore`)** | Safe Public Key |
| `GEMINI_API_KEY` | **YES** | `.env.local` | **YES (`.gitignore`)** | Server Secret |
| `SUPABASE_SERVICE_ROLE_KEY` | **NO** | Not configured in local env | **N/A** | Server Secret (Omitted) |

- No secrets or keys committed in Git.
- Git working tree verified clean of secret files.

---

## 7. CONCLUSION

Phase B Supabase Cloud Connection Verification is **100% COMPLETE AND VERIFIED**.

Proceeding to **Phase C: Runtime Authentication & RBAC Testing**.
