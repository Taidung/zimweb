# MASTER ENGINEERING MISSION 4 — DATABASE ARCHITECTURE & DESIGN
## COMPLETE POSTGRESQL & SUPABASE DATA FOUNDATION FOR ZIM WEB

**Project:** ZIM WEB  
**Workspace:** `D:\quang_nguyen_ptit\zimwweb`  
**Mission:** 4 — Supabase Database Architecture, Authentication, RBAC & Row Level Security  
**Auditor:** Senior Backend Architect, PostgreSQL Engineer & Supabase Security Engineer  
**Baseline Git Commit:** `4871d14`  
**Status:** DESIGN VERIFIED  

---

# 1. ARCHITECTURAL PRINCIPLES & GOALS

ZIM WEB is an AI-personalized IELTS learning platform supporting three distinct personas: **STUDENTS**, **TEACHERS**, and **ADMINISTRATORS**.

The database architecture is designed according to these core engineering tenets:
1. **Third Normal Form (3NF) Normalization:** Entities are cleanly separated to eliminate update anomalies and data duplication. Derived statistics (e.g. course progress, class averages) are computed dynamically from transaction records rather than stored redundantly.
2. **PostgreSQL-Enforced RBAC & Security:** Authorization is enforced at the database layer via PostgreSQL Row Level Security (RLS) and cryptographic identity references (`auth.users(id)`). The client application is never trusted to self-report roles or scopes.
3. **Explicit Provenance & Auditing:** Distinguishes between `SELF_REPORTED`, `PLACEMENT_ASSESSED`, `AI_ESTIMATED`, and `TEACHER_VERIFIED` academic data. AI scores are never treated as official until reviewed and approved by an authorized teacher.
4. **Relational-Vector Separation:** PostgreSQL serves as the authoritative source of truth for user identities, courses, enrollments, submissions, feedback, and audit logs. ChromaDB remains the specialized vector engine; PostgreSQL stores chunk IDs and document hashes as relational references, avoiding redundant vector storage.
5. **Safe Data Lifecycle & Referencing:** Critical educational records (submissions, teacher feedback, assessment rubrics) use `ON DELETE RESTRICT` or soft deletion to prevent accidental loss of student work. Ephemeral data (user tokens, sessions) reside in Supabase Auth.

---

# 2. DOMAIN SCHEMAS & DATA STRUCTURES

The architecture organizes the platform into eight cohesive functional domains:

```mermaid
flowchart TD
    IAM[1. Identity & Access Management\nprofiles, user_roles] --> SLP[2. Student Learning Profile\nstudent_learning_profiles, ielts_goals, placements]
    IAM --> CAM[4. Classroom & Assignments\nclasses, class_members, assignments]
    LCM[3. Learning Content Management\ncourses, modules, lessons, resources] --> CAM
    CAM --> SUB[5. Submissions & Feedback\nsubmissions, attachments, assessments, feedback]
    SLP --> PROG[6. Student Progress Tracking\nlearning_paths, lesson_progress, practice_attempts]
    SUB --> PROG
    IAM --> AI[7. AI Tutor & AI Operations\nai_conversations, ai_messages, ai_usage_logs]
    IAM --> AUDIT[8. Administration & Audit\naudit_logs, system_settings, ingestion_jobs]
```

---

## 2.1 Domain 1: Identity and Access Management (IAM)

Manages user identity metadata, profiles, and role assignments in lockstep with Supabase Auth (`auth.users`).

### Table: `public.profiles`
Stores user profile information referenced 1-to-1 with `auth.users(id)`.

| Column | Type | Constraints | Description |
| :--- | :--- | :--- | :--- |
| `id` | `uuid` | `PRIMARY KEY REFERENCES auth.users(id) ON DELETE CASCADE` | Auth user identifier |
| `full_name` | `text` | `NOT NULL` | User's legal or display name |
| `avatar_url` | `text` | | Supabase Storage path or CDN URL |
| `phone_number` | `text` | | Contact telephone |
| `preferred_language`| `text` | `NOT NULL DEFAULT 'vi'` | UI locale (`vi`, `en`) |
| `account_status` | `text` | `NOT NULL DEFAULT 'ACTIVE' CHECK in ('ACTIVE', 'SUSPENDED', 'DEACTIVATED')` | Account lifecycle state |
| `created_at` | `timestamptz`| `NOT NULL DEFAULT now()` | Registration timestamp |
| `updated_at` | `timestamptz`| `NOT NULL DEFAULT now()` | Profile update timestamp |

### Table: `public.user_roles`
Authoritative role assignment table. Supports multiple roles per user (e.g. a user can be both `TEACHER` and `STUDENT`), managed strictly by administrators.

| Column | Type | Constraints | Description |
| :--- | :--- | :--- | :--- |
| `id` | `uuid` | `PRIMARY KEY DEFAULT gen_random_uuid()` | Role grant identifier |
| `user_id` | `uuid` | `NOT NULL REFERENCES auth.users(id) ON DELETE CASCADE` | Recipient user |
| `role` | `public.app_role`| `NOT NULL CHECK role in ('student', 'teacher', 'admin')` | Granted role |
| `assigned_by` | `uuid` | `REFERENCES auth.users(id)` | Administrator who granted role |
| `created_at` | `timestamptz`| `NOT NULL DEFAULT now()` | Timestamp of assignment |
| *Constraint* | `UNIQUE` | `(user_id, role)` | Prevents duplicate role assignment |

> [!CAUTION]
> **Privilege Self-Assignment Protection:** Table `public.user_roles` is protected by database trigger `prevent_privileged_self_assignment()`. Users are strictly prohibited from granting themselves `admin` or `teacher` privileges.

---

## 2.2 Domain 2: Student Learning Profile

Captures diagnostic IELTS assessments, target band scores across 4 skills, study availability, and provenance.

### Table: `public.student_learning_profiles`
1-to-1 student profile linked to `auth.users(id)`.

| Column | Type | Constraints | Description |
| :--- | :--- | :--- | :--- |
| `id` | `uuid` | `PRIMARY KEY DEFAULT gen_random_uuid()` | Profile record ID |
| `user_id` | `uuid` | `NOT NULL UNIQUE REFERENCES auth.users(id) ON DELETE CASCADE` | Student auth ID |
| `current_estimated_band` | `numeric(2,1)` | `CHECK (band BETWEEN 0.0 AND 9.0)` | Current baseline band |
| `target_overall_band` | `numeric(2,1)` | `CHECK (band BETWEEN 0.0 AND 9.0)` | Target overall IELTS band |
| `target_listening_band`| `numeric(2,1)` | `CHECK (band BETWEEN 0.0 AND 9.0)` | Target Listening score |
| `target_reading_band` | `numeric(2,1)` | `CHECK (band BETWEEN 0.0 AND 9.0)` | Target Reading score |
| `target_writing_band` | `numeric(2,1)` | `CHECK (band BETWEEN 0.0 AND 9.0)` | Target Writing score |
| `target_speaking_band`| `numeric(2,1)` | `CHECK (band BETWEEN 0.0 AND 9.0)` | Target Speaking score |
| `preferred_learning_pace`| `text` | `DEFAULT 'STANDARD' CHECK in ('INTENSIVE', 'STANDARD', 'RELAXED')` | Target study pace |
| `available_study_time_hours_per_week` | `numeric(4,1)` | `DEFAULT 10.0` | Weekly available hours |
| `target_examination_date` | `date` | | Planned official test date |
| `assessment_provenance`| `text` | `DEFAULT 'SELF_REPORTED' CHECK in ('SELF_REPORTED', 'PLACEMENT_ASSESSED', 'TEACHER_VERIFIED')` | Provenance of current band |
| `learning_preferences`| `jsonb` | `NOT NULL DEFAULT '{}'::jsonb` | Modality & accessibility settings |
| `created_at` | `timestamptz`| `NOT NULL DEFAULT now()` | Creation timestamp |
| `updated_at` | `timestamptz`| `NOT NULL DEFAULT now()` | Last update timestamp |

### Table: `public.ielts_goals`
Skill-specific learning targets with milestones.

| Column | Type | Constraints | Description |
| :--- | :--- | :--- | :--- |
| `id` | `uuid` | `PRIMARY KEY DEFAULT gen_random_uuid()` | Goal identifier |
| `student_id` | `uuid` | `NOT NULL REFERENCES public.student_learning_profiles(id) ON DELETE CASCADE` | Associated student |
| `skill` | `public.ielts_skill`| `NOT NULL` | IELTS skill target |
| `target_band` | `numeric(2,1)` | `NOT NULL CHECK (band BETWEEN 0.0 AND 9.0)` | Target score |
| `target_date` | `date` | | Deadline for target |
| `status` | `text` | `NOT NULL DEFAULT 'ACTIVE' CHECK in ('ACTIVE', 'ACHIEVED', 'ABANDONED', 'SUPERSEDED')` | Goal status |
| `created_at` | `timestamptz`| `NOT NULL DEFAULT now()` | Timestamp |

### Tables: `public.placement_assessments` & `public.placement_assessment_results`
Manages formal diagnostic tests administered during student onboarding. Results distinguish `AI` evaluations from `TEACHER` overrides.

---

## 2.3 Domain 3: Learning Content Management

Models course curriculum, hierarchical modules, granular lessons, digital assets, and skill taxonomies.

### Table: `public.courses`
Curriculum containers representing full preparation programs (e.g., *"IELTS Masterclass 6.5 to 7.5"*).

| Column | Type | Constraints | Description |
| :--- | :--- | :--- | :--- |
| `id` | `uuid` | `PRIMARY KEY DEFAULT gen_random_uuid()` | Course identifier |
| `title` | `text` | `NOT NULL` | Course title |
| `slug` | `text` | `NOT NULL UNIQUE` | URL-friendly identifier |
| `description` | `text` | | Full course syllabus |
| `target_band_range` | `text` | `NOT NULL DEFAULT '5.5-6.5'` | Target band tier |
| `status` | `text` | `NOT NULL DEFAULT 'DRAFT' CHECK in ('DRAFT', 'PUBLISHED', 'ARCHIVED')` | Publication status |
| `created_by` | `uuid` | `REFERENCES auth.users(id)` | Author or curriculum designer |
| `created_at` | `timestamptz`| `NOT NULL DEFAULT now()` | Created timestamp |
| `updated_at` | `timestamptz`| `NOT NULL DEFAULT now()` | Last update timestamp |

### Tables: `public.course_modules`, `public.lessons`, `public.lesson_resources`, `public.lesson_skill_tags`
- `course_modules`: Organizes courses into chronological units with `order_index`.
- `lessons`: Stores lesson metadata, objectives, duration, content format, and publication status.
- `lesson_resources`: Holds references to Supabase Storage objects (PDF transcripts, audio tracks, slide decks) rather than storing large binary blobs in PostgreSQL.
- `lesson_skill_tags`: Maps lessons to fine-grained IELTS competencies (`listening_distractors`, `writing_task2_discussion`, `speaking_idiomatic_vocabulary`).

---

## 2.4 Domain 4: Classroom and Assignment Management

Enables institutional cohort workflows where teachers supervise assigned classes and distribute homework.

### Table: `public.classes`
Represents an active learning cohort supervised by teachers.

| Column | Type | Constraints | Description |
| :--- | :--- | :--- | :--- |
| `id` | `uuid` | `PRIMARY KEY DEFAULT gen_random_uuid()` | Class identifier |
| `name` | `text` | `NOT NULL` | Class name (e.g. *IELTS Intensive A26*) |
| `code` | `text` | `NOT NULL UNIQUE` | Unique student join code |
| `course_id` | `uuid` | `REFERENCES public.courses(id) ON DELETE SET NULL` | Underlying curriculum |
| `primary_teacher_id` | `uuid` | `NOT NULL REFERENCES auth.users(id) ON DELETE RESTRICT` | Lead instructor |
| `start_date` | `date` | | Course start date |
| `end_date` | `date` | | Expected graduation |
| `status` | `text` | `NOT NULL DEFAULT 'ACTIVE' CHECK in ('UPCOMING', 'ACTIVE', 'COMPLETED', 'ARCHIVED')` | Cohort status |
| `max_students` | `integer`| `DEFAULT 25 CHECK (max_students > 0)` | Maximum class capacity |
| `created_at` | `timestamptz`| `NOT NULL DEFAULT now()` | Creation timestamp |

### Tables: `public.class_teachers` & `public.class_members`
- `class_teachers`: Supports co-teachers and teaching assistants with explicit role types (`PRIMARY`, `CO_TEACHER`, `ASSISTANT`).
- `class_members`: Maps enrolled students to classes, preventing duplicate enrollment via `UNIQUE (class_id, student_id)`.

### Table: `public.assignments`
Teacher-created homework tasks linked to classes and optional course lessons.

| Column | Type | Constraints | Description |
| :--- | :--- | :--- | :--- |
| `id` | `uuid` | `PRIMARY KEY DEFAULT gen_random_uuid()` | Assignment identifier |
| `class_id` | `uuid` | `NOT NULL REFERENCES public.classes(id) ON DELETE CASCADE` | Cohort scope |
| `lesson_id` | `uuid` | `REFERENCES public.lessons(id) ON DELETE SET NULL` | Optional parent lesson |
| `title` | `text` | `NOT NULL` | Task title |
| `description` | `text` | | Instructions / prompt |
| `skill` | `text` | `NOT NULL CHECK in ('listening', 'reading', 'writing', 'speaking', 'general')` | Core skill tested |
| `task_type` | `text` | `NOT NULL CHECK in ('ESSAY_TASK_1', 'ESSAY_TASK_2', 'SPEAKING_PART_1', 'SPEAKING_PART_2', 'SPEAKING_PART_3', 'READING_PASSAGE', 'LISTENING_SECTION', 'CUSTOM')` | Format |
| `rubric_template` | `jsonb` | `NOT NULL DEFAULT '{}'::jsonb` | Official IELTS criteria |
| `due_date` | `timestamptz`| `NOT NULL` | Submission deadline |
| `publication_status`| `text` | `NOT NULL DEFAULT 'PUBLISHED' CHECK in ('DRAFT', 'PUBLISHED', 'ARCHIVED')` | Visibility |
| `created_by` | `uuid` | `NOT NULL REFERENCES auth.users(id)` | Authoring teacher |

---

## 2.5 Domain 5: Submissions, Assessment and Feedback

Manages student essay texts, audio recording uploads, multi-source assessments, and teacher reviews.

### Table: `public.submissions`
Student work submitted against assignments. Tracks revisions with `submission_number`.

| Column | Type | Constraints | Description |
| :--- | :--- | :--- | :--- |
| `id` | `uuid` | `PRIMARY KEY DEFAULT gen_random_uuid()` | Submission ID |
| `assignment_id` | `uuid` | `NOT NULL REFERENCES public.assignments(id) ON DELETE CASCADE` | Associated assignment |
| `student_id` | `uuid` | `NOT NULL REFERENCES auth.users(id) ON DELETE CASCADE` | Submitting student |
| `submission_number`| `integer`| `NOT NULL DEFAULT 1` | Revision number |
| `text_content` | `text` | | Essay or response body |
| `status` | `text` | `NOT NULL DEFAULT 'SUBMITTED' CHECK in ('DRAFT', 'SUBMITTED', 'UNDER_REVIEW', 'GRADED', 'RETURNED')` | Review status |
| `submitted_at` | `timestamptz`| `DEFAULT now()` | Hand-in timestamp |
| *Constraint* | `UNIQUE` | `(assignment_id, student_id, submission_number)` | Unique submission version |

### Table: `public.submission_attachments`
References binary assets stored in Supabase Storage (e.g. `speaking-audio` or `student-submissions` buckets).

### Table: `public.assessment_results`
Stores formal band scores. Explicitly tags assessor identity as `AI`, `TEACHER`, or `SYSTEM` to ensure AI estimates cannot be misrepresented as teacher certifications.

| Column | Type | Constraints | Description |
| :--- | :--- | :--- | :--- |
| `id` | `uuid` | `PRIMARY KEY DEFAULT gen_random_uuid()` | Assessment record ID |
| `submission_id` | `uuid` | `NOT NULL REFERENCES public.submissions(id) ON DELETE CASCADE` | Evaluated work |
| `assessor_role` | `text` | `NOT NULL CHECK in ('AI', 'TEACHER', 'SYSTEM')` | Origin of evaluation |
| `assessor_id` | `uuid` | `REFERENCES auth.users(id)` | Teacher user ID (or NULL if AI) |
| `overall_band` | `numeric(2,1)`| `CHECK (overall_band BETWEEN 0.0 AND 9.0)` | Band score |
| `criteria_scores` | `jsonb` | `NOT NULL DEFAULT '{}'::jsonb` | Breakdown (TR, CC, LR, GRA) |
| `status` | `text` | `NOT NULL DEFAULT 'FINAL' CHECK in ('PROVISIONAL_AI', 'TEACHER_REVIEWED', 'TEACHER_OVERRIDDEN', 'FINAL')` | Score authority |
| `assessed_at` | `timestamptz`| `NOT NULL DEFAULT now()` | Assessment date |

### Table: `public.feedback`
Detailed qualitative feedback with structured praise, inline corrections, and actionable study recommendations.

---

## 2.6 Domain 6: Student Progress Tracking

Tracks granular lesson completions, adaptive learning paths, practice histories, and recurring error logs.

- `learning_paths`: Adaptive sequences of lessons and exercises recommended to students.
- `learning_path_items`: Ordered activities within a learning path with status progression.
- `student_lesson_progress`: Tracks completion percentage and time spent on lessons.
- `practice_attempts`: Logs scores, question breakdowns, and elapsed time on self-study practice quizzes.
- `student_mistakes`: Catalog of recurring grammatical, lexical, and pronunciation errors linked to RAG source chunks for targeted remediation.

---

## 2.7 Domain 7: AI Tutor and AI Operations

Tracks AI conversation threads, messages, and operational telemetry.

- `ai_conversations`: Student dialogue sessions with the AI Personal Tutor.
- `ai_messages`: Turn-by-turn messages storing role (`system`, `student`, `assistant`), content, and referenced knowledge chunk IDs.
- `ai_usage_logs`: Operational telemetry capturing token counts, provider latency, estimated API costs, and quota failure codes (e.g. `QUOTA_EXHAUSTED_429`).
- `ai_feedback_records`: Student upvotes/downvotes and hallucination flags for continuous AI prompt quality evaluation.
- `ai_generation_jobs`: Asynchronous queue for long-running AI tasks (e.g. multi-page essay grading, speaking audio transcription).

---

## 2.8 Domain 8: Administration, System Configuration and Audit

Provides governance, change tracking, and platform configuration.

- `audit_logs`: Immutable audit trail recording administrative actions (`actor_id`, `action`, `target_entity`, `metadata`, `ip_address`). Standard users have zero INSERT/UPDATE/DELETE access to audit logs.
- `system_settings`: Key-value configuration parameters governing platform defaults (e.g. `ai_tutor_model_default`, `max_upload_size_mb`).
- `knowledge_ingestion_jobs`: Traceability records for PDF ingestion runs, logging checksums, chunk totals, and ingestion statuses.
