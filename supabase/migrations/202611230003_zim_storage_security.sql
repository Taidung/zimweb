-- =============================================================================
-- ZIM WEB — SUPABASE STORAGE SECURITY MIGRATION
-- Migration ID: 202611230003_zim_storage_security
-- Mission: 4 — Supabase Database Architecture, Authentication, RBAC & Storage
-- Target: PostgreSQL 15+ / Supabase Storage
-- =============================================================================

-- Ensure storage schema exists (standard in Supabase)
create schema if not exists storage;

-- -----------------------------------------------------------------------------
-- 1. BUCKET DEFINITIONS
-- -----------------------------------------------------------------------------
insert into storage.buckets (id, name, public, file_size_limit, allowed_mime_types)
values
  (
    'student-submissions',
    'student-submissions',
    false,
    26214400, -- 25 MB
    array['application/pdf', 'application/vnd.openxmlformats-officedocument.wordprocessingml.document', 'application/msword', 'text/plain']
  ),
  (
    'speaking-audio',
    'speaking-audio',
    false,
    52428800, -- 50 MB
    array['audio/webm', 'audio/mp4', 'audio/mpeg', 'audio/wav', 'audio/ogg', 'audio/x-m4a']
  ),
  (
    'lesson-resources',
    'lesson-resources',
    false,
    104857600, -- 100 MB
    array['application/pdf', 'audio/mpeg', 'audio/mp4', 'audio/wav', 'application/vnd.ms-powerpoint', 'application/vnd.openxmlformats-officedocument.presentationml.presentation', 'image/jpeg', 'image/png']
  ),
  (
    'user-avatars',
    'user-avatars',
    true,
    5242880, -- 5 MB
    array['image/jpeg', 'image/png', 'image/webp']
  )
on conflict (id) do update set
  public = excluded.public,
  file_size_limit = excluded.file_size_limit,
  allowed_mime_types = excluded.allowed_mime_types;

-- -----------------------------------------------------------------------------
-- 2. STORAGE RLS POLICIES
-- -----------------------------------------------------------------------------

-- Note: Row Level Security is already enabled on storage.objects by default in Supabase

-- Policy 1: User Avatars
create policy "User avatars public read" on storage.objects
  for select using (bucket_id = 'user-avatars');

create policy "User avatars self upload" on storage.objects
  for insert with check (
    bucket_id = 'user-avatars'
    and auth.uid()::text = (storage.foldername(name))[1]
  );

create policy "User avatars self update" on storage.objects
  for update using (
    bucket_id = 'user-avatars'
    and auth.uid()::text = (storage.foldername(name))[1]
  );

-- Policy 2: Student Submissions Bucket (Private)
create policy "Student submissions upload own" on storage.objects
  for insert with check (
    bucket_id = 'student-submissions'
    and auth.uid()::text = (storage.foldername(name))[2]
  );

create policy "Student submissions read access" on storage.objects
  for select using (
    bucket_id = 'student-submissions'
    and (
      auth.uid()::text = (storage.foldername(name))[2]
      or public.is_teacher()
      or public.is_admin()
    )
  );

-- Policy 3: Speaking Audio Bucket (Private)
create policy "Speaking audio upload own" on storage.objects
  for insert with check (
    bucket_id = 'speaking-audio'
    and auth.uid()::text = (storage.foldername(name))[1]
  );

create policy "Speaking audio read access" on storage.objects
  for select using (
    bucket_id = 'speaking-audio'
    and (
      auth.uid()::text = (storage.foldername(name))[1]
      or public.is_teacher()
      or public.is_admin()
    )
  );

-- Policy 4: Lesson Resources Bucket (Protected)
create policy "Lesson resources read authenticated" on storage.objects
  for select using (
    bucket_id = 'lesson-resources'
    and auth.role() = 'authenticated'
  );

create policy "Lesson resources manage teacher admin" on storage.objects
  for all using (
    bucket_id = 'lesson-resources'
    and (public.is_teacher() or public.is_admin())
  ) with check (
    bucket_id = 'lesson-resources'
    and (public.is_teacher() or public.is_admin())
  );
