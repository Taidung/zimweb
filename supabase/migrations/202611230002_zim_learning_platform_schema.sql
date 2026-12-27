-- =============================================================================
-- ZIM WEB — FORWARD PLATFORM SCHEMA MIGRATION
-- Migration ID: 202611230002_zim_learning_platform_schema
-- Mission: 4 — Supabase Database Architecture, Authentication, RBAC & RLS
-- Target: PostgreSQL 15+ / Supabase
-- =============================================================================

-- Ensure cryptographic extensions
create extension if not exists "pgcrypto";

-- -----------------------------------------------------------------------------
-- 1. IAM & PROFILE ENHANCEMENTS
-- -----------------------------------------------------------------------------
alter table public.profiles
  add column if not exists full_name text,
  add column if not exists avatar_url text,
  add column if not exists phone_number text,
  add column if not exists preferred_language text not null default 'vi',
  add column if not exists account_status text not null default 'ACTIVE'
    check (account_status in ('ACTIVE', 'SUSPENDED', 'DEACTIVATED'));

-- Ensure display_name falls back to full_name if empty
update public.profiles
set full_name = coalesce(full_name, display_name, 'Học viên ZIM')
where full_name is null;

-- -----------------------------------------------------------------------------
-- 2. STUDENT LEARNING PROFILE & DIAGNOSTICS DOMAIN
-- -----------------------------------------------------------------------------
create table if not exists public.student_learning_profiles (
  id uuid primary key default gen_random_uuid(),
  user_id uuid not null unique references auth.users(id) on delete cascade,
  current_estimated_band numeric(2,1) check (current_estimated_band between 0.0 and 9.0),
  target_overall_band numeric(2,1) check (target_overall_band between 0.0 and 9.0),
  target_listening_band numeric(2,1) check (target_listening_band between 0.0 and 9.0),
  target_reading_band numeric(2,1) check (target_reading_band between 0.0 and 9.0),
  target_writing_band numeric(2,1) check (target_writing_band between 0.0 and 9.0),
  target_speaking_band numeric(2,1) check (target_speaking_band between 0.0 and 9.0),
  preferred_learning_pace text not null default 'STANDARD'
    check (preferred_learning_pace in ('INTENSIVE', 'STANDARD', 'RELAXED')),
  available_study_time_hours_per_week numeric(4,1) default 10.0,
  target_examination_date date,
  assessment_provenance text not null default 'SELF_REPORTED'
    check (assessment_provenance in ('SELF_REPORTED', 'PLACEMENT_ASSESSED', 'TEACHER_VERIFIED')),
  learning_preferences jsonb not null default '{}'::jsonb,
  created_at timestamptz not null default now(),
  updated_at timestamptz not null default now()
);

create table if not exists public.ielts_goals (
  id uuid primary key default gen_random_uuid(),
  student_id uuid not null references public.student_learning_profiles(id) on delete cascade,
  skill text not null check (skill in ('listening', 'reading', 'writing', 'speaking', 'overall')),
  target_band numeric(2,1) not null check (target_band between 0.0 and 9.0),
  target_date date,
  status text not null default 'ACTIVE'
    check (status in ('ACTIVE', 'ACHIEVED', 'ABANDONED', 'SUPERSEDED')),
  created_at timestamptz not null default now(),
  updated_at timestamptz not null default now()
);

create table if not exists public.placement_assessments (
  id uuid primary key default gen_random_uuid(),
  title text not null,
  description text,
  skills_assessed jsonb not null default '["listening", "reading", "writing", "speaking"]'::jsonb,
  duration_minutes integer not null default 60,
  status text not null default 'PUBLISHED'
    check (status in ('DRAFT', 'PUBLISHED', 'ARCHIVED')),
  created_at timestamptz not null default now()
);

create table if not exists public.placement_assessment_results (
  id uuid primary key default gen_random_uuid(),
  student_id uuid not null references public.student_learning_profiles(id) on delete cascade,
  assessment_id uuid not null references public.placement_assessments(id) on delete cascade,
  overall_band numeric(2,1) check (overall_band between 0.0 and 9.0),
  listening_band numeric(2,1) check (listening_band between 0.0 and 9.0),
  reading_band numeric(2,1) check (reading_band between 0.0 and 9.0),
  writing_band numeric(2,1) check (writing_band between 0.0 and 9.0),
  speaking_band numeric(2,1) check (speaking_band between 0.0 and 9.0),
  assessed_by text not null default 'AI' check (assessed_by in ('AI', 'TEACHER', 'SYSTEM')),
  verified_by uuid references auth.users(id),
  verification_status text not null default 'PENDING'
    check (verification_status in ('PENDING', 'VERIFIED', 'OVERRIDDEN')),
  details jsonb not null default '{}'::jsonb,
  completed_at timestamptz not null default now()
);

-- -----------------------------------------------------------------------------
-- 3. LEARNING CONTENT MANAGEMENT DOMAIN
-- -----------------------------------------------------------------------------
create table if not exists public.courses (
  id uuid primary key default gen_random_uuid(),
  title text not null,
  slug text not null unique,
  description text,
  target_band_range text not null default '5.5-6.5',
  status text not null default 'DRAFT'
    check (status in ('DRAFT', 'PUBLISHED', 'ARCHIVED')),
  created_by uuid references auth.users(id),
  created_at timestamptz not null default now(),
  updated_at timestamptz not null default now()
);

create table if not exists public.course_modules (
  id uuid primary key default gen_random_uuid(),
  course_id uuid not null references public.courses(id) on delete cascade,
  title text not null,
  order_index integer not null default 0,
  description text,
  created_at timestamptz not null default now()
);

create table if not exists public.lessons (
  id uuid primary key default gen_random_uuid(),
  module_id uuid not null references public.course_modules(id) on delete cascade,
  title text not null,
  slug text not null,
  description text,
  learning_objectives text[] not null default '{}',
  primary_skill text not null default 'general'
    check (primary_skill in ('listening', 'reading', 'writing', 'speaking', 'vocabulary', 'grammar', 'general')),
  difficulty_level text not null default 'INTERMEDIATE'
    check (difficulty_level in ('BEGINNER', 'INTERMEDIATE', 'ADVANCED', 'EXPERT')),
  estimated_duration_minutes integer not null default 45,
  content_type text not null default 'TEXT'
    check (content_type in ('TEXT', 'VIDEO', 'AUDIO', 'INTERACTIVE_QUIZ', 'HYBRID')),
  content_body text,
  publication_status text not null default 'DRAFT'
    check (publication_status in ('DRAFT', 'PUBLISHED', 'ARCHIVED')),
  order_index integer not null default 0,
  created_by uuid references auth.users(id),
  created_at timestamptz not null default now(),
  updated_at timestamptz not null default now(),
  unique (module_id, slug)
);

create table if not exists public.lesson_resources (
  id uuid primary key default gen_random_uuid(),
  lesson_id uuid not null references public.lessons(id) on delete cascade,
  resource_type text not null
    check (resource_type in ('PDF_TRANSCRIPT', 'AUDIO_TRACK', 'SLIDE_DECK', 'EXERCISE_SHEET', 'EXTERNAL_LINK')),
  title text not null,
  storage_path text,
  external_url text,
  file_size_bytes bigint,
  mime_type text,
  created_at timestamptz not null default now()
);

create table if not exists public.lesson_skill_tags (
  id uuid primary key default gen_random_uuid(),
  lesson_id uuid not null references public.lessons(id) on delete cascade,
  skill text not null
    check (skill in ('listening', 'reading', 'writing', 'speaking', 'vocabulary', 'grammar', 'pronunciation')),
  sub_topic text,
  unique (lesson_id, skill, sub_topic)
);

-- -----------------------------------------------------------------------------
-- 4. CLASSROOM & ASSIGNMENT MANAGEMENT DOMAIN
-- -----------------------------------------------------------------------------
create table if not exists public.classes (
  id uuid primary key default gen_random_uuid(),
  name text not null,
  code text not null unique,
  course_id uuid references public.courses(id) on delete set null,
  primary_teacher_id uuid not null references auth.users(id) on delete restrict,
  start_date date,
  end_date date,
  status text not null default 'ACTIVE'
    check (status in ('UPCOMING', 'ACTIVE', 'COMPLETED', 'ARCHIVED')),
  max_students integer default 25 check (max_students > 0),
  created_at timestamptz not null default now(),
  updated_at timestamptz not null default now()
);

create table if not exists public.class_teachers (
  id uuid primary key default gen_random_uuid(),
  class_id uuid not null references public.classes(id) on delete cascade,
  teacher_id uuid not null references auth.users(id) on delete cascade,
  role_in_class text not null default 'CO_TEACHER'
    check (role_in_class in ('PRIMARY', 'CO_TEACHER', 'ASSISTANT')),
  assigned_at timestamptz not null default now(),
  unique (class_id, teacher_id)
);

create table if not exists public.class_members (
  id uuid primary key default gen_random_uuid(),
  class_id uuid not null references public.classes(id) on delete cascade,
  student_id uuid not null references auth.users(id) on delete cascade,
  enrollment_status text not null default 'ENROLLED'
    check (enrollment_status in ('ENROLLED', 'DROPPED', 'COMPLETED')),
  enrolled_at timestamptz not null default now(),
  unique (class_id, student_id)
);

create table if not exists public.assignments (
  id uuid primary key default gen_random_uuid(),
  class_id uuid not null references public.classes(id) on delete cascade,
  lesson_id uuid references public.lessons(id) on delete set null,
  title text not null,
  description text,
  skill text not null
    check (skill in ('listening', 'reading', 'writing', 'speaking', 'general')),
  task_type text not null
    check (task_type in ('ESSAY_TASK_1', 'ESSAY_TASK_2', 'SPEAKING_PART_1', 'SPEAKING_PART_2', 'SPEAKING_PART_3', 'READING_PASSAGE', 'LISTENING_SECTION', 'CUSTOM')),
  rubric_template jsonb not null default '{}'::jsonb,
  due_date timestamptz not null,
  publication_status text not null default 'PUBLISHED'
    check (publication_status in ('DRAFT', 'PUBLISHED', 'ARCHIVED')),
  created_by uuid not null references auth.users(id),
  created_at timestamptz not null default now(),
  updated_at timestamptz not null default now()
);

create table if not exists public.assignment_resources (
  id uuid primary key default gen_random_uuid(),
  assignment_id uuid not null references public.assignments(id) on delete cascade,
  title text not null,
  storage_path text,
  external_url text,
  file_type text,
  created_at timestamptz not null default now()
);

-- -----------------------------------------------------------------------------
-- 5. SUBMISSIONS, ASSESSMENTS & FEEDBACK DOMAIN
-- -----------------------------------------------------------------------------
create table if not exists public.submissions (
  id uuid primary key default gen_random_uuid(),
  assignment_id uuid not null references public.assignments(id) on delete cascade,
  student_id uuid not null references auth.users(id) on delete cascade,
  submission_number integer not null default 1,
  text_content text,
  status text not null default 'SUBMITTED'
    check (status in ('DRAFT', 'SUBMITTED', 'UNDER_REVIEW', 'GRADED', 'RETURNED')),
  submitted_at timestamptz not null default now(),
  created_at timestamptz not null default now(),
  updated_at timestamptz not null default now(),
  unique (assignment_id, student_id, submission_number)
);

create table if not exists public.submission_attachments (
  id uuid primary key default gen_random_uuid(),
  submission_id uuid not null references public.submissions(id) on delete cascade,
  attachment_type text not null
    check (attachment_type in ('ESSAY_PDF', 'ESSAY_DOCX', 'SPEAKING_AUDIO', 'IMAGE_DIAGRAM', 'OTHER')),
  storage_path text not null,
  file_size_bytes bigint not null,
  duration_seconds integer,
  uploaded_at timestamptz not null default now()
);

create table if not exists public.assessment_rubrics (
  id uuid primary key default gen_random_uuid(),
  skill text not null
    check (skill in ('writing_task_1', 'writing_task_2', 'speaking', 'reading', 'listening')),
  criteria_name text not null,
  description text,
  max_band numeric(2,1) default 9.0,
  unique (skill, criteria_name)
);

create table if not exists public.assessment_results (
  id uuid primary key default gen_random_uuid(),
  submission_id uuid not null references public.submissions(id) on delete cascade,
  assessor_role text not null check (assessor_role in ('AI', 'TEACHER', 'SYSTEM')),
  assessor_id uuid references auth.users(id),
  overall_band numeric(2,1) check (overall_band between 0.0 and 9.0),
  criteria_scores jsonb not null default '{}'::jsonb,
  status text not null default 'FINAL'
    check (status in ('PROVISIONAL_AI', 'TEACHER_REVIEWED', 'TEACHER_OVERRIDDEN', 'FINAL')),
  assessed_at timestamptz not null default now()
);

create table if not exists public.feedback (
  id uuid primary key default gen_random_uuid(),
  submission_id uuid not null references public.submissions(id) on delete cascade,
  assessment_result_id uuid references public.assessment_results(id) on delete set null,
  author_id uuid references auth.users(id),
  author_role text not null check (author_role in ('AI', 'TEACHER')),
  general_comments text not null,
  inline_corrections jsonb not null default '[]'::jsonb,
  strengths text[] not null default '{}',
  areas_for_improvement text[] not null default '{}',
  actionable_recommendations text[] not null default '{}',
  created_at timestamptz not null default now(),
  updated_at timestamptz not null default now()
);

-- -----------------------------------------------------------------------------
-- 6. PROGRESS TRACKING & ADAPTIVE LEARNING DOMAIN
-- -----------------------------------------------------------------------------
create table if not exists public.learning_paths (
  id uuid primary key default gen_random_uuid(),
  student_id uuid not null references auth.users(id) on delete cascade,
  title text not null,
  description text,
  generated_by text not null default 'AI' check (generated_by in ('AI', 'TEACHER', 'CURRICULUM')),
  status text not null default 'ACTIVE'
    check (status in ('ACTIVE', 'COMPLETED', 'SUPERSEDED')),
  target_completion_date date,
  created_at timestamptz not null default now(),
  updated_at timestamptz not null default now()
);

create table if not exists public.learning_path_items (
  id uuid primary key default gen_random_uuid(),
  path_id uuid not null references public.learning_paths(id) on delete cascade,
  item_type text not null
    check (item_type in ('LESSON', 'ASSIGNMENT', 'PRACTICE_SET', 'MOCK_TEST')),
  reference_id uuid not null,
  sequence_order integer not null default 0,
  status text not null default 'PENDING'
    check (status in ('PENDING', 'IN_PROGRESS', 'COMPLETED', 'SKIPPED')),
  completed_at timestamptz,
  unique (path_id, sequence_order)
);

create table if not exists public.student_lesson_progress (
  id uuid primary key default gen_random_uuid(),
  student_id uuid not null references auth.users(id) on delete cascade,
  lesson_id uuid not null references public.lessons(id) on delete cascade,
  status text not null default 'STARTED'
    check (status in ('NOT_STARTED', 'STARTED', 'COMPLETED')),
  progress_percent numeric(5,2) not null default 0.0
    check (progress_percent between 0.0 and 100.0),
  time_spent_seconds integer not null default 0,
  completed_at timestamptz,
  updated_at timestamptz not null default now(),
  unique (student_id, lesson_id)
);

create table if not exists public.practice_attempts (
  id uuid primary key default gen_random_uuid(),
  student_id uuid not null references auth.users(id) on delete cascade,
  skill text not null
    check (skill in ('listening', 'reading', 'writing', 'speaking')),
  practice_type text not null,
  score numeric(5,2),
  total_questions integer,
  correct_answers integer,
  time_taken_seconds integer,
  attempt_details jsonb not null default '{}'::jsonb,
  attempted_at timestamptz not null default now()
);

-- -----------------------------------------------------------------------------
-- 7. AI TUTOR & OPERATIONAL LOGGING DOMAIN
-- -----------------------------------------------------------------------------
create table if not exists public.ai_usage_logs (
  id uuid primary key default gen_random_uuid(),
  user_id uuid references auth.users(id) on delete set null,
  conversation_id uuid references public.ai_conversations(id) on delete set null,
  service_name text not null default 'ai_knowledge',
  operation text not null
    check (operation in ('RETRIEVAL', 'GENERATION', 'ASSESSMENT', 'RECOMMENDATION', 'EMBEDDING')),
  provider text not null
    check (provider in ('GOOGLE_GEMINI', 'LOCAL_ONNX', 'SYSTEM')),
  model_identifier text not null,
  input_tokens integer default 0,
  output_tokens integer default 0,
  latency_ms numeric(8,2),
  estimated_cost_usd numeric(8,5) default 0.0,
  status text not null default 'SUCCESS'
    check (status in ('SUCCESS', 'QUOTA_EXHAUSTED_429', 'TIMEOUT', 'ERROR')),
  error_message text,
  created_at timestamptz not null default now()
);

create table if not exists public.ai_feedback_records (
  id uuid primary key default gen_random_uuid(),
  message_id uuid not null references public.ai_messages(id) on delete cascade,
  user_id uuid not null references auth.users(id) on delete cascade,
  rating integer check (rating between 1 and 5),
  feedback_type text check (feedback_type in ('HELPFUL', 'INACCURATE', 'HALLUCINATED_CITATION', 'OFF_TOPIC', 'OTHER')),
  comment text,
  created_at timestamptz not null default now()
);

create table if not exists public.ai_generation_jobs (
  id uuid primary key default gen_random_uuid(),
  user_id uuid not null references auth.users(id) on delete cascade,
  job_type text not null
    check (job_type in ('ESSAY_EVALUATION', 'SPEAKING_EVALUATION', 'LEARNING_PATH_GENERATION', 'BULK_INGESTION')),
  status text not null default 'QUEUED'
    check (status in ('QUEUED', 'PROCESSING', 'COMPLETED', 'FAILED')),
  payload jsonb not null default '{}'::jsonb,
  result jsonb,
  error_log text,
  started_at timestamptz,
  completed_at timestamptz,
  created_at timestamptz not null default now()
);

-- -----------------------------------------------------------------------------
-- 8. ADMINISTRATION, SYSTEM CONFIGURATION & AUDITING DOMAIN
-- -----------------------------------------------------------------------------
create table if not exists public.audit_logs (
  id uuid primary key default gen_random_uuid(),
  actor_id uuid references auth.users(id) on delete set null,
  action text not null,
  target_entity text not null,
  target_id text,
  metadata jsonb not null default '{}'::jsonb,
  ip_address text,
  user_agent text,
  created_at timestamptz not null default now()
);

create table if not exists public.system_settings (
  id uuid primary key default gen_random_uuid(),
  key text not null unique,
  value jsonb not null,
  description text,
  is_public boolean not null default false,
  updated_by uuid references auth.users(id),
  updated_at timestamptz not null default now()
);

create table if not exists public.knowledge_ingestion_jobs (
  id uuid primary key default gen_random_uuid(),
  source_filename text not null,
  document_checksum text not null,
  embedding_model text not null,
  collection_name text not null,
  total_chunks integer not null,
  ingested_chunks integer not null,
  status text not null check (status in ('STARTED', 'COMPLETED', 'PARTIALLY_VERIFIED', 'FAILED')),
  error_details text,
  started_at timestamptz not null default now(),
  completed_at timestamptz
);

-- -----------------------------------------------------------------------------
-- 9. HELPER FUNCTIONS FOR SCOPED RLS ACCESS
-- -----------------------------------------------------------------------------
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

create or replace function public.is_enrolled_student(target_class_id uuid)
returns boolean language sql stable security definer set search_path = public as $$
  select exists (
    select 1 from public.class_members
    where class_id = target_class_id and student_id = auth.uid() and enrollment_status = 'ENROLLED'
  );
$$;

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

create or replace function public.can_access_submission(target_submission_id uuid)
returns boolean language sql stable security definer set search_path = public as $$
  select exists (
    select 1 from public.submissions s
    join public.assignments a on a.id = s.assignment_id
    where s.id = target_submission_id
      and (s.student_id = auth.uid() or public.is_class_teacher(a.class_id))
  ) or public.is_admin();
$$;

-- -----------------------------------------------------------------------------
-- 10. ENABLE ROW LEVEL SECURITY ON ALL TABLES
-- -----------------------------------------------------------------------------
alter table public.student_learning_profiles enable row level security;
alter table public.ielts_goals enable row level security;
alter table public.placement_assessments enable row level security;
alter table public.placement_assessment_results enable row level security;
alter table public.courses enable row level security;
alter table public.course_modules enable row level security;
alter table public.lessons enable row level security;
alter table public.lesson_resources enable row level security;
alter table public.lesson_skill_tags enable row level security;
alter table public.classes enable row level security;
alter table public.class_teachers enable row level security;
alter table public.class_members enable row level security;
alter table public.assignments enable row level security;
alter table public.assignment_resources enable row level security;
alter table public.submissions enable row level security;
alter table public.submission_attachments enable row level security;
alter table public.assessment_rubrics enable row level security;
alter table public.assessment_results enable row level security;
alter table public.feedback enable row level security;
alter table public.learning_paths enable row level security;
alter table public.learning_path_items enable row level security;
alter table public.student_lesson_progress enable row level security;
alter table public.practice_attempts enable row level security;
alter table public.ai_usage_logs enable row level security;
alter table public.ai_feedback_records enable row level security;
alter table public.ai_generation_jobs enable row level security;
alter table public.audit_logs enable row level security;
alter table public.system_settings enable row level security;
alter table public.knowledge_ingestion_jobs enable row level security;

-- -----------------------------------------------------------------------------
-- 11. RLS POLICIES SPECIFICATION
-- -----------------------------------------------------------------------------

-- Student learning profiles
create policy "Student learning profile access" on public.student_learning_profiles
  for select using (user_id = auth.uid() or public.teaches_student(user_id) or public.is_admin());
create policy "Student learning profile update" on public.student_learning_profiles
  for update using (user_id = auth.uid() or public.is_admin())
  with check (user_id = auth.uid() or public.is_admin());
create policy "Student learning profile insert" on public.student_learning_profiles
  for insert with check (user_id = auth.uid() or public.is_admin());

-- IELTS Goals
create policy "IELTS goals select" on public.ielts_goals
  for select using (
    exists (select 1 from public.student_learning_profiles p where p.id = student_id and (p.user_id = auth.uid() or public.teaches_student(p.user_id))) or public.is_admin()
  );
create policy "IELTS goals manage" on public.ielts_goals
  for all using (
    exists (select 1 from public.student_learning_profiles p where p.id = student_id and p.user_id = auth.uid()) or public.is_admin()
  ) with check (
    exists (select 1 from public.student_learning_profiles p where p.id = student_id and p.user_id = auth.uid()) or public.is_admin()
  );

-- Placement assessments
create policy "Placement assessments view" on public.placement_assessments
  for select using (status = 'PUBLISHED' or public.is_admin() or public.is_teacher());
create policy "Placement assessments manage" on public.placement_assessments
  for all using (public.is_admin()) with check (public.is_admin());

-- Placement assessment results
create policy "Placement results view" on public.placement_assessment_results
  for select using (
    exists (select 1 from public.student_learning_profiles p where p.id = student_id and (p.user_id = auth.uid() or public.teaches_student(p.user_id))) or public.is_admin()
  );
create policy "Placement results insert" on public.placement_assessment_results
  for insert with check (
    exists (select 1 from public.student_learning_profiles p where p.id = student_id and p.user_id = auth.uid()) or public.is_admin()
  );
create policy "Placement results update" on public.placement_assessment_results
  for update using (
    exists (select 1 from public.student_learning_profiles p where p.id = student_id and public.teaches_student(p.user_id)) or public.is_admin()
  );

-- Courses, modules, lessons
create policy "Courses public view" on public.courses
  for select using (status = 'PUBLISHED' or public.is_teacher() or public.is_admin());
create policy "Courses teacher admin manage" on public.courses
  for all using (public.is_teacher() or public.is_admin())
  with check (public.is_teacher() or public.is_admin());

create policy "Modules view" on public.course_modules
  for select using (exists (select 1 from public.courses c where c.id = course_id and (c.status = 'PUBLISHED' or public.is_teacher() or public.is_admin())));
create policy "Modules manage" on public.course_modules
  for all using (public.is_teacher() or public.is_admin()) with check (public.is_teacher() or public.is_admin());

create policy "Lessons view" on public.lessons
  for select using (publication_status = 'PUBLISHED' or public.is_teacher() or public.is_admin());
create policy "Lessons manage" on public.lessons
  for all using (public.is_teacher() or public.is_admin()) with check (public.is_teacher() or public.is_admin());

create policy "Lesson resources view" on public.lesson_resources
  for select using (exists (select 1 from public.lessons l where l.id = lesson_id and (l.publication_status = 'PUBLISHED' or public.is_teacher() or public.is_admin())));
create policy "Lesson resources manage" on public.lesson_resources
  for all using (public.is_teacher() or public.is_admin()) with check (public.is_teacher() or public.is_admin());

create policy "Lesson skill tags read" on public.lesson_skill_tags for select using (true);
create policy "Lesson skill tags manage" on public.lesson_skill_tags for all using (public.is_teacher() or public.is_admin()) with check (public.is_teacher() or public.is_admin());

-- Classes
create policy "Classes view" on public.classes
  for select using (public.is_enrolled_student(id) or public.is_class_teacher(id) or public.is_admin());
create policy "Classes manage" on public.classes
  for all using (public.is_class_teacher(id) or public.is_admin())
  with check (primary_teacher_id = auth.uid() or public.is_admin());

create policy "Class teachers view" on public.class_teachers
  for select using (public.is_enrolled_student(class_id) or public.is_class_teacher(class_id) or public.is_admin());
create policy "Class teachers manage" on public.class_teachers
  for all using (public.is_class_teacher(class_id) or public.is_admin())
  with check (public.is_class_teacher(class_id) or public.is_admin());

create policy "Class members view" on public.class_members
  for select using (public.is_enrolled_student(class_id) or public.is_class_teacher(class_id) or public.is_admin());
create policy "Class members join" on public.class_members
  for insert with check (student_id = auth.uid() or public.is_class_teacher(class_id) or public.is_admin());
create policy "Class members manage" on public.class_members
  for update using (public.is_class_teacher(class_id) or public.is_admin());
create policy "Class members delete" on public.class_members
  for delete using (public.is_class_teacher(class_id) or public.is_admin());

-- Assignments & Resources
create policy "Assignments view" on public.assignments
  for select using (
    (publication_status = 'PUBLISHED' and public.is_enrolled_student(class_id)) or public.is_class_teacher(class_id) or public.is_admin()
  );
create policy "Assignments manage" on public.assignments
  for all using (public.is_class_teacher(class_id) or public.is_admin())
  with check (public.is_class_teacher(class_id) or public.is_admin());

create policy "Assignment resources view" on public.assignment_resources
  for select using (exists (select 1 from public.assignments a where a.id = assignment_id and ((a.publication_status = 'PUBLISHED' and public.is_enrolled_student(a.class_id)) or public.is_class_teacher(a.class_id) or public.is_admin())));
create policy "Assignment resources manage" on public.assignment_resources
  for all using (exists (select 1 from public.assignments a where a.id = assignment_id and (public.is_class_teacher(a.class_id) or public.is_admin())));

-- Submissions & Attachments
create policy "Submissions select" on public.submissions
  for select using (
    student_id = auth.uid() or exists (select 1 from public.assignments a where a.id = assignment_id and public.is_class_teacher(a.class_id)) or public.is_admin()
  );
create policy "Submissions insert" on public.submissions
  for insert with check (
    student_id = auth.uid() and exists (select 1 from public.assignments a where a.id = assignment_id and public.is_enrolled_student(a.class_id))
  );
create policy "Submissions update" on public.submissions
  for update using (
    (student_id = auth.uid() and status = 'DRAFT') or exists (select 1 from public.assignments a where a.id = assignment_id and public.is_class_teacher(a.class_id)) or public.is_admin()
  );

create policy "Submission attachments select" on public.submission_attachments
  for select using (public.can_access_submission(submission_id));
create policy "Submission attachments insert" on public.submission_attachments
  for insert with check (public.can_access_submission(submission_id));

-- Assessment results & Feedback
create policy "Assessment rubrics view" on public.assessment_rubrics for select using (true);
create policy "Assessment rubrics manage" on public.assessment_rubrics for all using (public.is_admin()) with check (public.is_admin());

create policy "Assessment results select" on public.assessment_results
  for select using (public.can_access_submission(submission_id));
create policy "Assessment results manage" on public.assessment_results
  for all using (
    exists (select 1 from public.submissions s join public.assignments a on a.id = s.assignment_id where s.id = submission_id and (public.is_class_teacher(a.class_id) or public.is_admin()))
  );

create policy "Feedback select" on public.feedback
  for select using (public.can_access_submission(submission_id));
create policy "Feedback manage" on public.feedback
  for all using (
    author_id = auth.uid() or exists (select 1 from public.submissions s join public.assignments a on a.id = s.assignment_id where s.id = submission_id and (public.is_class_teacher(a.class_id) or public.is_admin()))
  ) with check (
    author_id = auth.uid() and (public.is_teacher() or public.is_admin())
  );

-- Progress & Practice
create policy "Learning paths select" on public.learning_paths for select using (student_id = auth.uid() or public.teaches_student(student_id) or public.is_admin());
create policy "Learning paths manage" on public.learning_paths for all using (student_id = auth.uid() or public.teaches_student(student_id) or public.is_admin());

create policy "Learning path items select" on public.learning_path_items for select using (exists (select 1 from public.learning_paths lp where lp.id = path_id and (lp.student_id = auth.uid() or public.teaches_student(lp.student_id) or public.is_admin())));
create policy "Learning path items manage" on public.learning_path_items for all using (exists (select 1 from public.learning_paths lp where lp.id = path_id and (lp.student_id = auth.uid() or public.teaches_student(lp.student_id) or public.is_admin())));

create policy "Student lesson progress access" on public.student_lesson_progress
  for all using (student_id = auth.uid() or public.teaches_student(student_id) or public.is_admin())
  with check (student_id = auth.uid() or public.is_admin());

create policy "Practice attempts access" on public.practice_attempts
  for select using (student_id = auth.uid() or public.teaches_student(student_id) or public.is_admin());
create policy "Practice attempts insert" on public.practice_attempts
  for insert with check (student_id = auth.uid() or public.is_admin());

-- AI Usage Logs & Feedback
create policy "AI usage logs select" on public.ai_usage_logs for select using (user_id = auth.uid() or public.is_admin());
create policy "AI usage logs insert" on public.ai_usage_logs for insert with check (true);

create policy "AI feedback records access" on public.ai_feedback_records for all using (user_id = auth.uid() or public.is_admin()) with check (user_id = auth.uid() or public.is_admin());
create policy "AI generation jobs access" on public.ai_generation_jobs for all using (user_id = auth.uid() or public.is_admin()) with check (user_id = auth.uid() or public.is_admin());

-- Audit & Settings
create policy "Audit logs admin view" on public.audit_logs for select using (public.is_admin());
create policy "Audit logs append" on public.audit_logs for insert with check (true);

create policy "System settings view" on public.system_settings for select using (is_public = true or public.is_admin());
create policy "System settings manage" on public.system_settings for all using (public.is_admin()) with check (public.is_admin());

create policy "Ingestion jobs admin view" on public.knowledge_ingestion_jobs for all using (public.is_admin()) with check (public.is_admin());

-- -----------------------------------------------------------------------------
-- 12. PERFORMANCE INDEXES
-- -----------------------------------------------------------------------------
create index if not exists idx_user_roles_user on public.user_roles(user_id);
create index if not exists idx_student_learning_profiles_user on public.student_learning_profiles(user_id);
create index if not exists idx_classes_primary_teacher on public.classes(primary_teacher_id);
create index if not exists idx_class_members_class on public.class_members(class_id);
create index if not exists idx_class_members_student on public.class_members(student_id);
create index if not exists idx_assignments_class on public.assignments(class_id);
create index if not exists idx_submissions_assignment on public.submissions(assignment_id);
create index if not exists idx_submissions_student on public.submissions(student_id);
create index if not exists idx_assessment_results_sub on public.assessment_results(submission_id);
create index if not exists idx_feedback_sub on public.feedback(submission_id);
create index if not exists idx_student_lesson_prog on public.student_lesson_progress(student_id, lesson_id);
create index if not exists idx_ai_usage_created on public.ai_usage_logs(created_at desc);
create index if not exists idx_audit_logs_actor_time on public.audit_logs(actor_id, created_at desc);
