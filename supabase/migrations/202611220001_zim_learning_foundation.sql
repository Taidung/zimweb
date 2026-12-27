create extension if not exists "pgcrypto";

create type public.app_role as enum ('student', 'teacher', 'admin');
create type public.ielts_skill as enum ('listening', 'reading', 'writing', 'speaking');

create table public.profiles (
  id uuid primary key references auth.users(id) on delete cascade,
  display_name text,
  locale text not null default 'vi',
  created_at timestamptz not null default now(),
  updated_at timestamptz not null default now()
);

create table public.user_roles (
  id uuid primary key default gen_random_uuid(),
  user_id uuid not null references auth.users(id) on delete cascade,
  role public.app_role not null,
  assigned_by uuid references auth.users(id),
  created_at timestamptz not null default now(),
  unique (user_id, role)
);

create table public.student_profiles (
  id uuid primary key default gen_random_uuid(),
  user_id uuid not null unique references auth.users(id) on delete cascade,
  current_ielts_band numeric(2,1),
  target_ielts_band numeric(2,1),
  learning_preferences jsonb not null default '{}'::jsonb,
  created_at timestamptz not null default now(),
  updated_at timestamptz not null default now()
);

create table public.student_learning_goals (
  id uuid primary key default gen_random_uuid(),
  student_id uuid not null references public.student_profiles(id) on delete cascade,
  skill public.ielts_skill,
  target_band numeric(2,1) not null,
  target_date date,
  status text not null default 'active',
  created_at timestamptz not null default now(),
  updated_at timestamptz not null default now()
);

create table public.student_skill_levels (
  id uuid primary key default gen_random_uuid(),
  student_id uuid not null references public.student_profiles(id) on delete cascade,
  skill public.ielts_skill not null,
  estimated_band numeric(2,1),
  source text not null default 'placement',
  measured_at timestamptz not null default now(),
  unique (student_id, skill)
);

create table public.student_skill_progress (
  id uuid primary key default gen_random_uuid(),
  student_id uuid not null references public.student_profiles(id) on delete cascade,
  skill public.ielts_skill not null,
  activity_type text not null,
  score numeric(6,3),
  completion_percent numeric(5,2),
  completed_at timestamptz,
  created_at timestamptz not null default now()
);

create table public.student_learning_history (
  id uuid primary key default gen_random_uuid(),
  student_id uuid not null references public.student_profiles(id) on delete cascade,
  activity_type text not null,
  activity_id uuid,
  metadata jsonb not null default '{}'::jsonb,
  occurred_at timestamptz not null default now()
);

create table public.student_mistakes (
  id uuid primary key default gen_random_uuid(),
  student_id uuid not null references public.student_profiles(id) on delete cascade,
  skill public.ielts_skill not null,
  mistake_type text not null,
  student_response text,
  correction text,
  source_document_id text,
  source_chunk_id text,
  resolved boolean not null default false,
  created_at timestamptz not null default now()
);

create table public.ai_conversations (
  id uuid primary key default gen_random_uuid(),
  student_id uuid not null references public.student_profiles(id) on delete cascade,
  title text,
  skill public.ielts_skill,
  created_at timestamptz not null default now(),
  updated_at timestamptz not null default now()
);

create table public.ai_messages (
  id uuid primary key default gen_random_uuid(),
  conversation_id uuid not null references public.ai_conversations(id) on delete cascade,
  role text not null check (role in ('system', 'student', 'assistant')),
  content text not null,
  referenced_document_ids jsonb not null default '[]'::jsonb,
  referenced_chunk_ids jsonb not null default '[]'::jsonb,
  skill_context public.ielts_skill,
  created_at timestamptz not null default now()
);

create table public.ai_assessments (
  id uuid primary key default gen_random_uuid(),
  student_id uuid not null references public.student_profiles(id) on delete cascade,
  skill public.ielts_skill not null,
  assessment_type text not null,
  estimated_scores jsonb not null,
  overall_estimated_band numeric(2,1),
  disclaimer text not null default 'AI estimate only; not an official IELTS score.',
  source_submission_id uuid,
  created_at timestamptz not null default now()
);

create table public.learning_recommendations (
  id uuid primary key default gen_random_uuid(),
  student_id uuid not null references public.student_profiles(id) on delete cascade,
  priority_skill public.ielts_skill,
  recommendation_type text not null,
  title text not null,
  description text,
  data_basis jsonb not null default '{}'::jsonb,
  reviewed_by uuid references auth.users(id),
  review_status text not null default 'pending',
  created_at timestamptz not null default now()
);

create or replace function public.is_admin()
returns boolean language sql stable security definer set search_path = public as $$
  select exists (
    select 1 from public.user_roles
    where user_id = auth.uid() and role = 'admin'
  );
$$;

create or replace function public.is_teacher()
returns boolean language sql stable security definer set search_path = public as $$
  select exists (
    select 1 from public.user_roles
    where user_id = auth.uid() and role = 'teacher'
  );
$$;

create or replace function public.prevent_privileged_self_assignment()
returns trigger language plpgsql security definer set search_path = public as $$
begin
  if tg_op = 'INSERT' and auth.uid() = new.user_id and new.role in ('admin', 'teacher') then
    raise exception 'Users cannot assign themselves privileged roles';
  end if;
  if tg_op = 'UPDATE' and auth.uid() = new.user_id and new.role in ('admin', 'teacher') and new.role is distinct from old.role then
    raise exception 'Users cannot assign themselves privileged roles';
  end if;
  return new;
end;
$$;

create trigger protect_privileged_role_assignment
before insert or update on public.user_roles
for each row execute function public.prevent_privileged_self_assignment();

create or replace function public.owns_student_profile(target_student uuid)
returns boolean language sql stable security definer set search_path = public as $$
  select exists (
    select 1 from public.student_profiles
    where id = target_student and user_id = auth.uid()
  );
$$;

alter table public.profiles enable row level security;
alter table public.user_roles enable row level security;
alter table public.student_profiles enable row level security;
alter table public.student_learning_goals enable row level security;
alter table public.student_skill_levels enable row level security;
alter table public.student_skill_progress enable row level security;
alter table public.student_learning_history enable row level security;
alter table public.student_mistakes enable row level security;
alter table public.ai_conversations enable row level security;
alter table public.ai_messages enable row level security;
alter table public.ai_assessments enable row level security;
alter table public.learning_recommendations enable row level security;

create policy "Users can view their profile" on public.profiles
for select using (id = auth.uid() or public.is_admin());

create policy "Users can update their profile" on public.profiles
for update using (id = auth.uid()) with check (id = auth.uid());

create policy "Users can view own roles" on public.user_roles
for select using (user_id = auth.uid() or public.is_admin());

create policy "Only admins manage roles" on public.user_roles
for all using (public.is_admin()) with check (public.is_admin());

create policy "Student profile access" on public.student_profiles
for all using (user_id = auth.uid() or public.is_admin())
with check (user_id = auth.uid() or public.is_admin());

create policy "Learning goal access" on public.student_learning_goals
for all using (public.owns_student_profile(student_id) or public.is_admin())
with check (public.owns_student_profile(student_id) or public.is_admin());

create policy "Skill level access" on public.student_skill_levels
for all using (public.owns_student_profile(student_id) or public.is_admin())
with check (public.owns_student_profile(student_id) or public.is_admin());

create policy "Skill progress access" on public.student_skill_progress
for all using (public.owns_student_profile(student_id) or public.is_admin())
with check (public.owns_student_profile(student_id) or public.is_admin());

create policy "Learning history access" on public.student_learning_history
for all using (public.owns_student_profile(student_id) or public.is_admin())
with check (public.owns_student_profile(student_id) or public.is_admin());

create policy "Mistake access" on public.student_mistakes
for all using (public.owns_student_profile(student_id) or public.is_admin())
with check (public.owns_student_profile(student_id) or public.is_admin());

create policy "Conversation access" on public.ai_conversations
for all using (public.owns_student_profile(student_id) or public.is_admin())
with check (public.owns_student_profile(student_id) or public.is_admin());

create policy "Message access" on public.ai_messages
for all using (
  exists (
    select 1 from public.ai_conversations c
    where c.id = conversation_id and public.owns_student_profile(c.student_id)
  ) or public.is_admin()
)
with check (
  exists (
    select 1 from public.ai_conversations c
    where c.id = conversation_id and public.owns_student_profile(c.student_id)
  ) or public.is_admin()
);

create policy "Assessment access" on public.ai_assessments
for all using (public.owns_student_profile(student_id) or public.is_admin())
with check (public.owns_student_profile(student_id) or public.is_admin());

create policy "Recommendation access" on public.learning_recommendations
for all using (public.owns_student_profile(student_id) or public.is_admin())
with check (public.owns_student_profile(student_id) or public.is_admin());
