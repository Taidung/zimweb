# MASTER ENGINEERING MISSION 4 — DATABASE ENTITY-RELATIONSHIP DIAGRAM (ERD)
## DATA INTEGRITY, CARDINALITY & RELATIONSHIPS SPECIFICATION

**Project:** ZIM WEB  
**Workspace:** `D:\quang_nguyen_ptit\zimwweb`  
**Mission:** 4 — Supabase Database Architecture, Authentication, RBAC & Row Level Security  
**Auditor:** Senior Backend Architect, PostgreSQL Engineer & Supabase Security Engineer  
**Baseline Git Commit:** `4871d14`  
**Status:** SPECIFICATION VERIFIED  

---

# 1. COMPLETE ENTITY-RELATIONSHIP DIAGRAM

```mermaid
erDiagram
    %% IAM DOMAIN
    auth_users ||--|| profiles : "has profile (1:1)"
    auth_users ||--o{ user_roles : "assigned roles (1:N)"
    auth_users ||--o| student_learning_profiles : "has learning profile (1:1)"

    %% ACADEMIC CONTENT DOMAIN
    courses ||--o{ course_modules : "contains modules (1:N)"
    course_modules ||--o{ lessons : "contains lessons (1:N)"
    lessons ||--o{ lesson_resources : "has resources (1:N)"
    lessons ||--o{ lesson_skill_tags : "tagged with (1:N)"

    %% COHORT & CLASSROOM DOMAIN
    courses ||--o{ classes : "syllabi used by (1:N)"
    auth_users ||--o{ classes : "primary teacher (1:N)"
    classes ||--o{ class_teachers : "has co-teachers (1:N)"
    classes ||--o{ class_members : "enrolled students (1:N)"
    auth_users ||--o{ class_members : "student enrollments (1:N)"

    %% ASSIGNMENTS & HOMEWORK DOMAIN
    classes ||--o{ assignments : "class assignments (1:N)"
    lessons ||--o{ assignments : "optional parent lesson (1:N)"
    assignments ||--o{ assignment_resources : "resources (1:N)"

    %% SUBMISSIONS & ASSESSMENT DOMAIN
    assignments ||--o{ submissions : "receives (1:N)"
    auth_users ||--o{ submissions : "submitted by student (1:N)"
    submissions ||--o{ submission_attachments : "has binary files (1:N)"
    submissions ||--o{ assessment_results : "evaluated by (1:N)"
    submissions ||--o{ feedback : "receives feedback (1:N)"
    assessment_results ||--o| feedback : "linked to (1:1)"

    %% PROGRESS & ADAPTIVE LEARNING DOMAIN
    student_learning_profiles ||--o{ ielts_goals : "has goals (1:N)"
    student_learning_profiles ||--o{ placement_assessment_results : "diagnostic tests (1:N)"
    placement_assessments ||--o{ placement_assessment_results : "results (1:N)"
    auth_users ||--o{ learning_paths : "assigned path (1:N)"
    learning_paths ||--o{ learning_path_items : "path sequence (1:N)"
    auth_users ||--o{ student_lesson_progress : "lesson progress (1:N)"
    lessons ||--o{ student_lesson_progress : "tracked on (1:N)"
    auth_users ||--o{ practice_attempts : "practice history (1:N)"

    %% AI OPERATIONS DOMAIN
    student_learning_profiles ||--o{ ai_conversations : "starts tutor chat (1:N)"
    ai_conversations ||--o{ ai_messages : "contains messages (1:N)"
    ai_messages ||--o{ ai_feedback_records : "student feedback (1:N)"
    auth_users ||--o{ ai_usage_logs : "usage attributed to (1:N)"
    auth_users ||--o{ ai_generation_jobs : "queued jobs (1:N)"

    %% AUDIT & SYSTEM DOMAIN
    auth_users ||--o{ audit_logs : "action executed by (1:N)"

    %% ENTITY DEFINITIONS WITH DATA TYPES
    profiles {
        uuid id PK "references auth.users(id)"
        text full_name "User legal name"
        text avatar_url "Storage path"
        text phone_number "Contact phone"
        text preferred_language "Locale vi or en"
        text account_status "ACTIVE, SUSPENDED"
        timestamptz created_at
        timestamptz updated_at
    }

    user_roles {
        uuid id PK
        uuid user_id FK "references auth.users(id)"
        app_role role "student, teacher, admin"
        uuid assigned_by FK "admin user"
        timestamptz created_at
    }

    student_learning_profiles {
        uuid id PK
        uuid user_id FK "unique auth user"
        numeric current_estimated_band "0.0 - 9.0"
        numeric target_overall_band "0.0 - 9.0"
        numeric target_listening_band "0.0 - 9.0"
        numeric target_reading_band "0.0 - 9.0"
        numeric target_writing_band "0.0 - 9.0"
        numeric target_speaking_band "0.0 - 9.0"
        text preferred_learning_pace "INTENSIVE, STANDARD"
        text assessment_provenance "SELF_REPORTED, PLACEMENT, TEACHER"
        jsonb learning_preferences
    }

    courses {
        uuid id PK
        text title
        text slug UK
        text target_band_range
        text status "DRAFT, PUBLISHED"
        uuid created_by FK
        timestamptz created_at
    }

    classes {
        uuid id PK
        text name
        text code UK "Join code"
        uuid course_id FK
        uuid primary_teacher_id FK "references auth.users(id)"
        date start_date
        date end_date
        text status "ACTIVE, COMPLETED"
        integer max_students
    }

    class_members {
        uuid id PK
        uuid class_id FK
        uuid student_id FK "references auth.users(id)"
        text enrollment_status "ENROLLED, DROPPED"
        timestamptz enrolled_at
    }

    assignments {
        uuid id PK
        uuid class_id FK
        uuid lesson_id FK
        text title
        text skill "writing, speaking, etc."
        text task_type "ESSAY_TASK_2, etc."
        timestamptz due_date
        text publication_status "PUBLISHED"
        uuid created_by FK
    }

    submissions {
        uuid id PK
        uuid assignment_id FK
        uuid student_id FK "references auth.users(id)"
        integer submission_number "Version 1, 2, ..."
        text text_content
        text status "SUBMITTED, GRADED"
        timestamptz submitted_at
    }

    assessment_results {
        uuid id PK
        uuid submission_id FK
        text assessor_role "AI, TEACHER, SYSTEM"
        uuid assessor_id FK "teacher or NULL"
        numeric overall_band "0.0 - 9.0"
        jsonb criteria_scores "TR, CC, LR, GRA"
        text status "PROVISIONAL_AI, FINAL"
        timestamptz assessed_at
    }

    feedback {
        uuid id PK
        uuid submission_id FK
        uuid assessment_result_id FK
        uuid author_id FK
        text author_role "AI, TEACHER"
        text general_comments
        jsonb inline_corrections
        text_array strengths
        text_array areas_for_improvement
    }

    ai_usage_logs {
        uuid id PK
        uuid user_id FK
        uuid conversation_id FK
        text service_name
        text operation "GENERATION, RETRIEVAL"
        text provider "GOOGLE_GEMINI, LOCAL_ONNX"
        text model_identifier
        integer input_tokens
        integer output_tokens
        numeric latency_ms
        numeric estimated_cost_usd
        text status "SUCCESS, 429"
        timestamptz created_at
    }

    audit_logs {
        uuid id PK
        uuid actor_id FK "ON DELETE SET NULL"
        text action
        text target_entity
        text target_id
        jsonb metadata
        text ip_address
        timestamptz created_at
    }
```

---

# 2. INTEGRITY RULES & CASCADING POLICIES

### 2.1 Referential Integrity Strategy

| Foreign Key Relationship | Cascade Action | Integrity Rationale |
| :--- | :---: | :--- |
| `profiles.id -> auth.users.id` | `ON DELETE CASCADE` | Profile cannot exist without an active authentication account. |
| `user_roles.user_id -> auth.users.id` | `ON DELETE CASCADE` | Roles are deleted if user account is permanently deleted. |
| `classes.primary_teacher_id -> auth.users.id` | `ON DELETE RESTRICT` | Prevents deleting a teacher account while active class cohorts are assigned to them. |
| `class_members.class_id -> classes.id` | `ON DELETE CASCADE` | Class dissolution clears class membership records. |
| `assignments.class_id -> classes.id` | `ON DELETE CASCADE` | Deleting a class removes its class assignments. |
| `submissions.assignment_id -> assignments.id` | `ON DELETE CASCADE` | Deleting an assignment removes associated homework submissions. |
| `submissions.student_id -> auth.users.id` | `ON DELETE CASCADE` | Student submissions purged upon student account deletion. |
| `assessment_results.submission_id -> submissions.id` | `ON DELETE CASCADE` | Assessment scores belong to a specific submission. |
| `feedback.submission_id -> submissions.id` | `ON DELETE CASCADE` | Feedback text is permanently tied to the submission record. |
| `audit_logs.actor_id -> auth.users.id` | `ON DELETE SET NULL` | Audit history is immutable; actor user ID is preserved as text/null if user account is removed. |
| `ai_usage_logs.user_id -> auth.users.id` | `ON DELETE SET NULL` | Cost and quota accounting records survive user account deletions. |

---

# 3. INDEXING STRATEGY

To maintain high query performance at scale, explicit indexes are created for:

### 3.1 Foreign Key Lookups
- `idx_user_roles_user_id` on `public.user_roles(user_id)`
- `idx_student_learning_profiles_user_id` on `public.student_learning_profiles(user_id)`
- `idx_classes_primary_teacher` on `public.classes(primary_teacher_id)`
- `idx_class_members_class_id` on `public.class_members(class_id)`
- `idx_class_members_student_id` on `public.class_members(student_id)`
- `idx_assignments_class_id` on `public.assignments(class_id)`
- `idx_submissions_assignment_id` on `public.submissions(assignment_id)`
- `idx_submissions_student_id` on `public.submissions(student_id)`
- `idx_assessment_results_submission` on `public.assessment_results(submission_id)`
- `idx_feedback_submission` on `public.feedback(submission_id)`
- `idx_ai_messages_conversation` on `public.ai_messages(conversation_id)`

### 3.2 Composite & Filtering Indexes
- `idx_submissions_student_assignment` on `public.submissions(student_id, assignment_id)`
- `idx_class_members_lookup` on `public.class_members(class_id, student_id)`
- `idx_audit_logs_actor_created` on `public.audit_logs(actor_id, created_at DESC)`
- `idx_ai_usage_logs_created` on `public.ai_usage_logs(created_at DESC)`
- `idx_lessons_module_order` on `public.lessons(module_id, order_index)`
