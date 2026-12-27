# MASTER ENGINEERING MISSION 4 — BACKEND INTEGRATION & DATA CONTRACT
## FRONTEND, AI SERVICES & SUPABASE DATA ACCESS CONTRACT

**Project:** ZIM WEB  
**Workspace:** `D:\quang_nguyen_ptit\zimwweb`  
**Mission:** 4 — Supabase Database Architecture, Authentication, RBAC & Row Level Security  
**Auditor:** Senior Backend Architect, PostgreSQL Engineer & Supabase Security Engineer  
**Baseline Git Commit:** `4871d14`  
**Status:** SPECIFICATION VERIFIED  

---

# 1. INTEGRATION ARCHITECTURE OVERVIEW

ZIM WEB implements a secure hybrid architecture where the future **Next.js (App Router, TypeScript)** frontend and the **Python FastAPI AI Knowledge Service** interact with PostgreSQL and Supabase Storage through well-defined service contracts.

```mermaid
flowchart LR
    subgraph Client ["Client Tier (Browser)"]
        UI["Next.js SSR & Client Components"]
    end

    subgraph Edge ["App Router Server Tier"]
        SSR["Server Actions & Route Handlers\n(@supabase/ssr, Session Cookies)"]
    end

    subgraph Backend ["Database & Storage Tier"]
        AUTH["Supabase Auth\n(JWT & Identity)"]
        PG[("Supabase PostgreSQL\n(RLS-Protected Schema)")]
        STORAGE[("Supabase Storage\n(Submissions, Audio, Avatars)")]
    end

    subgraph AI ["AI Services Tier"]
        FASTAPI["FastAPI Knowledge Service\n(services/ai_knowledge)"]
        CHROMA[("ChromaDB Vector Store\n(1,061 Chunks, Local / v2)")]
        GEMINI["Google Gemini API\n(gemini-3.5-flash)"]
    end

    UI -->|HTTPS Request| SSR
    SSR -->|Session Context| AUTH
    SSR -->|PostgREST + RLS| PG
    SSR -->|Signed URLs| STORAGE
    SSR -->|Internal API| FASTAPI
    FASTAPI -->|Semantic Search| CHROMA
    FASTAPI -->|Grounded LLM| GEMINI
    FASTAPI -->|Service-Role Logging| PG
```

### Non-Negotiable Integration Rules:
1. **Zero Service-Role Exposure:** The Supabase Service-Role key (`SUPABASE_SECRET_KEY`) is **STRICTLY PROHIBITED** in frontend code, client bundles, or public repository branches. It may only be loaded in server-side API routes or background workers.
2. **PostgreSQL RLS Enforcement:** The Next.js frontend uses the Supabase Browser/SSR client with standard user JWTs. All queries automatically execute under the caller's `auth.uid()`, guaranteeing that students cannot access unauthorized data even if client code is manipulated.
3. **Storage Upload Protocol:** Large files (essay PDFs, audio recordings) are uploaded directly to Supabase Storage via signed URLs or client SDK with RLS path checks, storing only the `storage_path` in PostgreSQL.

---

# 2. AUTHENTICATION & SESSION CONTRACT

### 2.1 User Registration
- **Client Method:** `supabase.auth.signUp({ email, password, options: { data: { full_name } } })`
- **Database Trigger:** Automatic trigger inserts into `public.profiles` (`id = auth.users.id`, `full_name`, `account_status: 'ACTIVE'`).
- **Default Role:** User receives `STUDENT` role in `public.user_roles` upon first registration.

### 2.2 User Login & Session Handling
- **Client Method:** `supabase.auth.signInWithPassword({ email, password })`
- **Cookie Management:** Managed via `@supabase/ssr` cookies handler.
- **Session Introspection (Server Component):**
  ```typescript
  const supabase = createServerClient(...);
  const { data: { user } } = await supabase.auth.getUser();
  ```

### 2.3 Role Fetching
```sql
-- Client executes under active JWT
select role from public.user_roles where user_id = auth.uid();
```
Returns: `['student']`, `['teacher']`, or `['admin']`.

---

# 3. STUDENT PORTAL DATA CONTRACTS

### 3.1 Learning Profile & Goals
- **Get Student Profile:**
  ```sql
  select * from public.student_learning_profiles where user_id = auth.uid();
  ```
- **Update Goals:**
  ```sql
  update public.student_learning_profiles
  set target_overall_band = 7.0, target_writing_band = 6.5, preferred_learning_pace = 'INTENSIVE'
  where user_id = auth.uid();
  ```

### 3.2 Course & Lesson Catalog
- **Browse Published Courses:**
  ```sql
  select id, title, slug, description, target_band_range from public.courses where status = 'PUBLISHED';
  ```
- **Get Lesson Syllabus with Completion Status:**
  ```sql
  select l.id, l.title, l.slug, l.primary_skill, l.difficulty_level, l.estimated_duration_minutes,
         coalesce(p.status, 'NOT_STARTED') as completion_status,
         coalesce(p.progress_percent, 0.0) as progress_percent
  from public.lessons l
  join public.course_modules m on m.id = l.module_id
  left join public.student_lesson_progress p on p.lesson_id = l.id and p.student_id = auth.uid()
  where m.course_id = :course_id and l.publication_status = 'PUBLISHED'
  order by m.order_index, l.order_index;
  ```

### 3.3 Classroom & Homework Workflow
- **Join Class via Join Code:**
  ```sql
  insert into public.class_members (class_id, student_id, enrollment_status)
  select id, auth.uid(), 'ENROLLED' from public.classes where code = :join_code;
  ```
- **Get Pending Assignments:**
  ```sql
  select a.id, a.title, a.skill, a.task_type, a.due_date, c.name as class_name,
         s.status as submission_status, r.overall_band as final_band
  from public.assignments a
  join public.classes c on c.id = a.class_id
  join public.class_members cm on cm.class_id = c.id and cm.student_id = auth.uid()
  left join public.submissions s on s.assignment_id = a.id and s.student_id = auth.uid()
  left join public.assessment_results r on r.submission_id = s.id and r.status = 'FINAL'
  where a.publication_status = 'PUBLISHED'
  order by a.due_date asc;
  ```
- **Submit Homework:**
  ```sql
  insert into public.submissions (assignment_id, student_id, text_content, status)
  values (:assignment_id, auth.uid(), :essay_text, 'SUBMITTED')
  returning id, submitted_at;
  ```

---

# 4. TEACHER PORTAL DATA CONTRACTS

### 4.1 Cohort Supervision
- **Get Assigned Classes:**
  ```sql
  select id, name, code, status, max_students,
         (select count(*) from public.class_members where class_id = c.id and enrollment_status = 'ENROLLED') as student_count
  from public.classes c
  where primary_teacher_id = auth.uid()
     or exists (select 1 from public.class_teachers ct where ct.class_id = c.id and ct.teacher_id = auth.uid());
  ```
- **Get Class Submissions Queue:**
  ```sql
  select s.id as submission_id, s.student_id, prof.full_name as student_name,
         a.title as assignment_title, a.skill, s.status, s.submitted_at,
         ar.overall_band as ai_band, ar.status as assessment_status
  from public.submissions s
  join public.assignments a on a.id = s.assignment_id
  join public.classes c on c.id = a.class_id
  join public.profiles prof on prof.id = s.student_id
  left join public.assessment_results ar on ar.submission_id = s.id and ar.assessor_role = 'AI'
  where c.id = :class_id
  order by s.submitted_at desc;
  ```

### 4.2 Grading & Feedback Approval
- **Record Official Teacher Assessment:**
  ```sql
  insert into public.assessment_results (submission_id, assessor_role, assessor_id, overall_band, criteria_scores, status)
  values (:submission_id, 'TEACHER', auth.uid(), :overall_band, :criteria_scores, 'FINAL');
  ```
- **Provide Actionable Student Feedback:**
  ```sql
  insert into public.feedback (submission_id, assessment_result_id, author_id, author_role, general_comments, strengths, areas_for_improvement, actionable_recommendations)
  values (:submission_id, :result_id, auth.uid(), 'TEACHER', :comments, :strengths, :improvements, :actions);
  ```

---

# 5. AI TUTOR SERVICE INTEGRATION CONTRACT

### 5.1 Turn-by-Turn Dialogue Persistence
When a student chats with the AI Personal Tutor:
1. **Frontend calls FastAPI:** `POST /knowledge/tutor`
   ```json
   {
     "student_id": "usr_uuid",
     "conversation_id": "conv_uuid",
     "question": "How do I structure a Task 2 problem and solution essay?"
   }
   ```
2. **FastAPI performs Grounded Retrieval & Generation:**
   - Retrieves top chunks from `zimweb_ielts_knowledge_local` (search_mode="hybrid").
   - Generates grounded answer via `gemini-3.5-flash`.
   - Validates citations via `validate_citations()`.
3. **Database Records Logged:**
   - `ai_messages` record created with student question and AI response.
   - `ai_usage_logs` created with telemetry:
     ```json
     {
       "operation": "GENERATION",
       "provider": "GOOGLE_GEMINI",
       "model_identifier": "gemini-3.5-flash",
       "input_tokens": 1240,
       "output_tokens": 310,
       "latency_ms": 1150.0,
       "estimated_cost_usd": 0.00032
     }
     ```
