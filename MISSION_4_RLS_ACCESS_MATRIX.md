# MASTER ENGINEERING MISSION 4 — ROW LEVEL SECURITY (RLS) ACCESS MATRIX
## POSTGRESQL AUTHORIZATION POLICIES & SECURITY SPECIFICATION

**Project:** ZIM WEB  
**Workspace:** `D:\quang_nguyen_ptit\zimwweb`  
**Mission:** 4 — Supabase Database Architecture, Authentication, RBAC & Row Level Security  
**Auditor:** Senior Backend Architect, PostgreSQL Engineer & Supabase Security Engineer  
**Baseline Git Commit:** `4871d14`  
**Status:** SPECIFICATION VERIFIED  

---

# 1. CORE AUTHORIZATION ARCHITECTURE

PostgreSQL Row Level Security (RLS) is enabled on **100% of user-accessible tables**. 

Authorization is enforced dynamically using PostgreSQL session identity (`auth.uid()`) and security definer helper functions:

```sql
-- Checks if active session user has administrative privileges
create or replace function public.is_admin()
returns boolean language sql stable security definer set search_path = public as $$
  select exists (
    select 1 from public.user_roles
    where user_id = auth.uid() and role = 'admin'
  );
$$;

-- Checks if active session user is a teacher
create or replace function public.is_teacher()
returns boolean language sql stable security definer set search_path = public as $$
  select exists (
    select 1 from public.user_roles
    where user_id = auth.uid() and role = 'teacher'
  );
$$;

-- Checks if active session user is assigned as primary teacher or co-teacher of class
create or replace function public.is_class_teacher(target_class_id uuid)
returns boolean language sql stable security definer set search_path = public as $$
  select exists (
    select 1 from public.classes
    where id = target_class_id and primary_teacher_id = auth.uid()
  ) or exists (
    select 1 from public.class_teachers
    where class_id = target_class_id and teacher_id = auth.uid()
  ) or public.is_admin();
$$;

-- Checks if active session user is an enrolled student in class
create or replace function public.is_enrolled_student(target_class_id uuid)
returns boolean language sql stable security definer set search_path = public as $$
  select exists (
    select 1 from public.class_members
    where class_id = target_class_id and student_id = auth.uid() and enrollment_status = 'ENROLLED'
  );
$$;

-- Checks if teacher teaches any class that the student is currently enrolled in
create or replace function public.teaches_student(target_student_id uuid)
returns boolean language sql stable security definer set search_path = public as $$
  select exists (
    select 1 from public.class_members cm
    join public.classes c on c.id = cm.class_id
    where cm.student_id = target_student_id
      and cm.enrollment_status = 'ENROLLED'
      and (c.primary_teacher_id = auth.uid() or exists (
        select 1 from public.class_teachers ct where ct.class_id = c.id and ct.teacher_id = auth.uid()
      ))
  ) or public.is_admin();
$$;
```

---

# 2. COMPLETE RLS ACCESS MATRIX

Legend:
- **`OWN`**: Permitted only when record belongs directly to active session (`user_id = auth.uid()` or `student_id = auth.uid()`).
- **`CLASS`**: Permitted for teachers assigned to the specific class cohort.
- **`ENROLLED`**: Permitted for students enrolled in the specific class cohort.
- **`PUB`**: Permitted for published records.
- **`ADMIN`**: Permitted for verified administrators.
- **`NO`**: Strictly denied.
- **`SR`**: Supabase Service-Role / administrative backend process only.

| Table Name | SELECT | INSERT | UPDATE | DELETE | Security & Isolation Notes |
| :--- | :---: | :---: | :---: | :---: | :--- |
| `public.profiles` | OWN, CLASS, ADMIN | OWN (Trigger) | OWN | ADMIN | Students can view profile of classmates/teachers; cannot update others. |
| `public.user_roles` | OWN, ADMIN | ADMIN | ADMIN | ADMIN | Self-assignment trigger raises exception on unauthorized role grant. |
| `public.student_learning_profiles` | OWN, CLASS, ADMIN | OWN, ADMIN | OWN, ADMIN | ADMIN | Class teachers can monitor target IELTS bands; students manage own goals. |
| `public.ielts_goals` | OWN, CLASS, ADMIN | OWN, ADMIN | OWN, ADMIN | OWN, ADMIN | Skill-specific goals visible to enrolled class teacher. |
| `public.placement_assessments` | PUB, ADMIN | ADMIN | ADMIN | ADMIN | Students see published diagnostic tests; draft tests admin-only. |
| `public.placement_assessment_results`| OWN, CLASS, ADMIN| OWN, ADMIN | CLASS, ADMIN | ADMIN | Students submit answers; teachers review & verify band scores. |
| `public.courses` | PUB, TEACHER, ADMIN| TEACHER, ADMIN | TEACHER, ADMIN | ADMIN | Draft courses visible only to curriculum creators and admins. |
| `public.course_modules` | PUB, TEACHER, ADMIN| TEACHER, ADMIN | TEACHER, ADMIN | ADMIN | Follows course access hierarchy. |
| `public.lessons` | PUB, TEACHER, ADMIN| TEACHER, ADMIN | TEACHER, ADMIN | ADMIN | Content body protected until published. |
| `public.lesson_resources` | PUB, TEACHER, ADMIN| TEACHER, ADMIN | TEACHER, ADMIN | ADMIN | Download paths scoped to published lessons. |
| `public.lesson_skill_tags` | ALL | TEACHER, ADMIN | TEACHER, ADMIN | ADMIN | Public taxonomy tags. |
| `public.classes` | ENROLLED, CLASS, ADMIN| TEACHER, ADMIN | CLASS, ADMIN | ADMIN | Teachers manage only their assigned class cohorts. |
| `public.class_teachers` | ENROLLED, CLASS, ADMIN| CLASS, ADMIN | CLASS, ADMIN | ADMIN | Co-teachers managed by primary teacher or admin. |
| `public.class_members` | ENROLLED, CLASS, ADMIN| OWN (join code) | CLASS, ADMIN | CLASS, ADMIN | Students join via class code; teachers manage roster. |
| `public.assignments` | ENROLLED, CLASS, ADMIN| CLASS, ADMIN | CLASS, ADMIN | CLASS, ADMIN | Homework published to enrolled students; draft assignments hidden. |
| `public.assignment_resources` | ENROLLED, CLASS, ADMIN| CLASS, ADMIN | CLASS, ADMIN | CLASS, ADMIN | Follows assignment access scope. |
| `public.submissions` | OWN, CLASS, ADMIN | OWN (Enrolled) | OWN (Draft) | ADMIN | **Student isolation:** Students CANNOT read another student's submission. |
| `public.submission_attachments` | OWN, CLASS, ADMIN | OWN (Enrolled) | OWN (Draft) | ADMIN | Tied 1:1 with submission authorization. |
| `public.assessment_results` | OWN, CLASS, ADMIN | CLASS, SR, ADMIN | CLASS, ADMIN | ADMIN | Stores AI and teacher scores; teachers can override AI grades. |
| `public.feedback` | OWN, CLASS, ADMIN | CLASS, SR, ADMIN | CLASS (Author) | ADMIN | **Integrity:** Students CANNOT alter teacher feedback or rubric notes. |
| `public.learning_paths` | OWN, CLASS, ADMIN | OWN, SR, ADMIN | OWN, ADMIN | ADMIN | Adaptive learning path scoped to student. |
| `public.learning_path_items` | OWN, CLASS, ADMIN | OWN, SR, ADMIN | OWN, ADMIN | ADMIN | Scoped to learning path owner. |
| `public.student_lesson_progress` | OWN, CLASS, ADMIN | OWN, ADMIN | OWN, ADMIN | ADMIN | Tracks completion percentage and time spent. |
| `public.practice_attempts` | OWN, CLASS, ADMIN | OWN, ADMIN | NO | ADMIN | Practice quiz history is append-only for students. |
| `public.student_mistakes` | OWN, CLASS, ADMIN | OWN, SR, ADMIN | OWN, ADMIN | ADMIN | Catalog of recurring weaknesses and errors. |
| `public.ai_conversations` | OWN, ADMIN | OWN, ADMIN | OWN, ADMIN | OWN, ADMIN | Private dialogue with AI Personal Tutor. |
| `public.ai_messages` | OWN, ADMIN | OWN, ADMIN | NO | OWN, ADMIN | Turn-by-turn chat history; immutable once sent. |
| `public.ai_usage_logs` | ADMIN | SR, ADMIN | NO | NO | System token telemetry; immutable cost tracking. |
| `public.ai_feedback_records` | OWN, ADMIN | OWN, ADMIN | OWN, ADMIN | ADMIN | Student quality ratings on AI tutor responses. |
| `public.ai_generation_jobs` | OWN, ADMIN | OWN, SR, ADMIN | SR, ADMIN | ADMIN | Async job processing status for long evaluations. |
| `public.audit_logs` | ADMIN | SR, ADMIN | NO | NO | Platform governance; strictly immutable audit trail. |
| `public.system_settings` | PUB (public keys), ADMIN| ADMIN | ADMIN | ADMIN | System flags and operational defaults. |
| `public.knowledge_ingestion_jobs` | ADMIN | ADMIN, SR | ADMIN, SR | ADMIN | PDF chunking and ingestion monitoring. |

---

# 3. CRITICAL SECURITY REMEDIATIONS OVER BASELINE

### Remediation 1: Resolution of Tech Debt P1 (Teacher Locked Out)
- **Baseline Flaw:** Migration `202611220001_zim_learning_foundation.sql` defined `is_teacher()` but omitted teacher policies on all student tables. Teachers could not read assigned students, review homework, or record feedback.
- **Remediation:** Implemented `teaches_student(target_student_id)` and `is_class_teacher(target_class_id)` helper functions. Teachers are granted class-scoped read/write permissions on enrolled students, assignments, submissions, and feedback, while remaining strictly isolated from classes taught by other teachers.

### Remediation 2: Peer Student Isolation
- **Security Rule:** A student must never access another student's private essays, speaking audio recordings, assessment scores, or diagnostic placement tests.
- **Implementation:** Submissions enforce `USING (student_id = auth.uid() OR public.is_class_teacher(assignment.class_id))`. Queries by other students return 0 records at the database engine level.

### Remediation 3: Feedback Immutability
- **Security Rule:** A student must not modify teacher feedback, alter assigned band scores, or forge teacher verification status.
- **Implementation:** RLS `UPDATE` on `public.feedback` requires `author_id = auth.uid() AND public.is_teacher()`, rejecting student modification attempts.

### Remediation 4: Privilege Escalation Guard
- **Security Rule:** Client sessions cannot assign themselves `ADMIN` or `TEACHER` roles via Supabase client SDK calls.
- **Implementation:** Trigger `protect_privileged_role_assignment` executes before `INSERT` or `UPDATE` on `public.user_roles`, blocking any transaction where `auth.uid() = NEW.user_id AND NEW.role IN ('admin', 'teacher')`.
