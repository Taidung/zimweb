-- =============================================================================
-- Migration: 202611230006_zim_class_scheduling_and_allocation.sql
-- Description: Admin-Controlled Class Scheduling, Seat Reservations,
--              Waitlists, Class Transfers & AI-Assisted Student Allocation.
-- Product Baseline: V1.2 Addendum
-- =============================================================================

-- 1. Extend public.classes with publication and waitlist settings
ALTER TABLE public.classes ADD COLUMN IF NOT EXISTS is_published boolean not null default true;
ALTER TABLE public.classes ADD COLUMN IF NOT EXISTS is_registration_open boolean not null default true;
ALTER TABLE public.classes ADD COLUMN IF NOT EXISTS waitlist_enabled boolean not null default true;
ALTER TABLE public.classes ADD COLUMN IF NOT EXISTS waitlist_capacity integer not null default 5;

-- 2. Create public.enrollment_reservations (Temporary seat holds during checkout)
CREATE TABLE IF NOT EXISTS public.enrollment_reservations (
    id uuid primary key default gen_random_uuid(),
    student_id uuid not null references public.profiles(id) on delete cascade,
    course_id uuid not null references public.courses(id) on delete cascade,
    class_id uuid not null references public.classes(id) on delete cascade,
    reservation_status text not null check (reservation_status in ('RESERVED', 'CONFIRMED', 'EXPIRED', 'CANCELLED')) default 'RESERVED',
    reserved_at timestamptz not null default now(),
    expires_at timestamptz not null default (now() + interval '15 minutes'),
    confirmed_at timestamptz
);

-- 3. Create public.class_waitlist_entries
CREATE TABLE IF NOT EXISTS public.class_waitlist_entries (
    id uuid primary key default gen_random_uuid(),
    class_id uuid not null references public.classes(id) on delete cascade,
    student_id uuid not null references public.profiles(id) on delete cascade,
    status text not null check (status in ('PENDING', 'OFFERED', 'ENROLLED', 'CANCELLED')) default 'PENDING',
    preferred_time_windows jsonb,
    notes text,
    created_at timestamptz not null default now(),
    unique(class_id, student_id)
);

-- 4. Create public.class_transfer_history (Preserving audit trail)
CREATE TABLE IF NOT EXISTS public.class_transfer_history (
    id uuid primary key default gen_random_uuid(),
    student_id uuid not null references public.profiles(id) on delete cascade,
    source_class_id uuid not null references public.classes(id) on delete cascade,
    target_class_id uuid not null references public.classes(id) on delete cascade,
    transferred_by uuid not null references public.profiles(id) on delete cascade,
    reason text not null,
    old_zoom_revoked boolean not null default true,
    new_zoom_granted boolean not null default true,
    transferred_at timestamptz not null default now()
);

-- 5. Create public.class_schedule_change_history
CREATE TABLE IF NOT EXISTS public.class_schedule_change_history (
    id uuid primary key default gen_random_uuid(),
    class_id uuid not null references public.classes(id) on delete cascade,
    changed_by uuid not null references public.profiles(id) on delete cascade,
    old_schedule jsonb not null,
    new_schedule jsonb not null,
    reason text not null,
    changed_at timestamptz not null default now()
);

-- 6. Create public.class_allocation_recommendations (AI-Assisted Proposals)
CREATE TABLE IF NOT EXISTS public.class_allocation_recommendations (
    id uuid primary key default gen_random_uuid(),
    student_id uuid not null references public.profiles(id) on delete cascade,
    target_course_id uuid not null references public.courses(id) on delete cascade,
    recommended_class_id uuid references public.classes(id) on delete set null,
    suggested_action text not null check (suggested_action in ('ASSIGN_EXISTING', 'OPEN_NEW_CLASS', 'REDISTRIBUTE_STUDENTS', 'WAITLIST')),
    suggested_schedule jsonb,
    compatibility_score numeric not null default 1.0,
    explanation text not null,
    status text not null check (status in ('PROPOSED', 'APPROVED', 'REJECTED', 'SUPERSEDED')) default 'PROPOSED',
    reviewed_by uuid references public.profiles(id) on delete set null,
    reviewed_at timestamptz,
    created_at timestamptz not null default now()
);

-- 7. Enable Row Level Security (RLS) on all 5 new tables
ALTER TABLE public.enrollment_reservations ENABLE ROW LEVEL SECURITY;
ALTER TABLE public.class_waitlist_entries ENABLE ROW LEVEL SECURITY;
ALTER TABLE public.class_transfer_history ENABLE ROW LEVEL SECURITY;
ALTER TABLE public.class_schedule_change_history ENABLE ROW LEVEL SECURITY;
ALTER TABLE public.class_allocation_recommendations ENABLE ROW LEVEL SECURITY;

-- 8. Non-Destructive RLS Policies

-- enrollment_reservations
DO $$ BEGIN
    IF NOT EXISTS (SELECT 1 FROM pg_policies WHERE tablename = 'enrollment_reservations' AND policyname = 'reservations_student_view') THEN
        CREATE POLICY reservations_student_view ON public.enrollment_reservations FOR SELECT USING (auth.uid() = student_id OR is_admin());
    END IF;
    IF NOT EXISTS (SELECT 1 FROM pg_policies WHERE tablename = 'enrollment_reservations' AND policyname = 'reservations_admin_manage') THEN
        CREATE POLICY reservations_admin_manage ON public.enrollment_reservations FOR ALL USING (is_admin());
    END IF;
END $$;

-- class_waitlist_entries
DO $$ BEGIN
    IF NOT EXISTS (SELECT 1 FROM pg_policies WHERE tablename = 'class_waitlist_entries' AND policyname = 'waitlist_student_view') THEN
        CREATE POLICY waitlist_student_view ON public.class_waitlist_entries FOR SELECT USING (auth.uid() = student_id OR is_admin());
    END IF;
    IF NOT EXISTS (SELECT 1 FROM pg_policies WHERE tablename = 'class_waitlist_entries' AND policyname = 'waitlist_student_insert') THEN
        CREATE POLICY waitlist_student_insert ON public.class_waitlist_entries FOR INSERT WITH CHECK (auth.uid() = student_id OR is_admin());
    END IF;
    IF NOT EXISTS (SELECT 1 FROM pg_policies WHERE tablename = 'class_waitlist_entries' AND policyname = 'waitlist_admin_manage') THEN
        CREATE POLICY waitlist_admin_manage ON public.class_waitlist_entries FOR ALL USING (is_admin());
    END IF;
END $$;

-- class_transfer_history
DO $$ BEGIN
    IF NOT EXISTS (SELECT 1 FROM pg_policies WHERE tablename = 'class_transfer_history' AND policyname = 'transfers_student_view') THEN
        CREATE POLICY transfers_student_view ON public.class_transfer_history FOR SELECT USING (auth.uid() = student_id OR is_admin() OR is_teacher());
    END IF;
    IF NOT EXISTS (SELECT 1 FROM pg_policies WHERE tablename = 'class_transfer_history' AND policyname = 'transfers_admin_manage') THEN
        CREATE POLICY transfers_admin_manage ON public.class_transfer_history FOR ALL USING (is_admin());
    END IF;
END $$;

-- class_schedule_change_history
DO $$ BEGIN
    IF NOT EXISTS (SELECT 1 FROM pg_policies WHERE tablename = 'class_schedule_change_history' AND policyname = 'schedule_change_read_all') THEN
        CREATE POLICY schedule_change_read_all ON public.class_schedule_change_history FOR SELECT USING (true);
    END IF;
    IF NOT EXISTS (SELECT 1 FROM pg_policies WHERE tablename = 'class_schedule_change_history' AND policyname = 'schedule_change_admin_manage') THEN
        CREATE POLICY schedule_change_admin_manage ON public.class_schedule_change_history FOR ALL USING (is_admin());
    END IF;
END $$;

-- class_allocation_recommendations
DO $$ BEGIN
    IF NOT EXISTS (SELECT 1 FROM pg_policies WHERE tablename = 'class_allocation_recommendations' AND policyname = 'allocation_admin_manage') THEN
        CREATE POLICY allocation_admin_manage ON public.class_allocation_recommendations FOR ALL USING (is_admin());
    END IF;
    IF NOT EXISTS (SELECT 1 FROM pg_policies WHERE tablename = 'class_allocation_recommendations' AND policyname = 'allocation_student_view') THEN
        CREATE POLICY allocation_student_view ON public.class_allocation_recommendations FOR SELECT USING (auth.uid() = student_id OR is_admin());
    END IF;
END $$;

-- 9. Performance Indexes
CREATE INDEX IF NOT EXISTS idx_enrollment_reservations_class_status ON public.enrollment_reservations(class_id, reservation_status, expires_at);
CREATE INDEX IF NOT EXISTS idx_class_waitlist_class_status ON public.class_waitlist_entries(class_id, status);
CREATE INDEX IF NOT EXISTS idx_class_transfer_student ON public.class_transfer_history(student_id);
CREATE INDEX IF NOT EXISTS idx_class_allocation_student_status ON public.class_allocation_recommendations(student_id, status);
