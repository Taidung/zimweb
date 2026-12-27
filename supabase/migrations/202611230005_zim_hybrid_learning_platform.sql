-- =============================================================================
-- Migration: 202611230005_zim_hybrid_learning_platform.sql
-- Description: Hybrid Learning Platform — Payments, Entitlements, Zoom,
--              Learning Event Pipeline, Weekly Academic Intelligence, and Interventions.
-- Tables:
--   1. public.vouchers
--   2. public.payment_transactions
--   3. public.activation_credentials
--   4. public.course_enrollments
--   5. public.attendance_records
--   6. public.student_learning_events
--   7. public.weekly_teacher_reports
--   8. public.teacher_interventions
-- Table Alterations:
--   - public.classes: add timetable, zoom_meeting_id, zoom_join_url, zoom_passcode
-- =============================================================================

-- 1. Alter classes table to support timetable and Zoom configuration
ALTER TABLE public.classes ADD COLUMN IF NOT EXISTS timetable JSONB DEFAULT '{"days": ["MONDAY", "WEDNESDAY", "FRIDAY"], "time": "19:00-21:00", "timezone": "Asia/Ho_Chi_Minh"}'::jsonb;
ALTER TABLE public.classes ADD COLUMN IF NOT EXISTS zoom_meeting_id TEXT;
ALTER TABLE public.classes ADD COLUMN IF NOT EXISTS zoom_join_url TEXT;
ALTER TABLE public.classes ADD COLUMN IF NOT EXISTS zoom_passcode TEXT;

-- 2. Vouchers Table (10% discount on registration, valid 7 days)
CREATE TABLE IF NOT EXISTS public.vouchers (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    code TEXT NOT NULL UNIQUE,
    discount_percent NUMERIC(4,2) NOT NULL DEFAULT 10.00,
    issued_to UUID REFERENCES public.profiles(id) ON DELETE CASCADE,
    valid_until TIMESTAMPTZ NOT NULL,
    is_used BOOLEAN NOT NULL DEFAULT FALSE,
    used_at TIMESTAMPTZ,
    order_id TEXT,
    created_at TIMESTAMPTZ NOT NULL DEFAULT timezone('utc'::text, now())
);

CREATE INDEX IF NOT EXISTS idx_vouchers_user ON public.vouchers(issued_to, is_used);

-- 3. Payment Transactions Table (Server-side verified, idempotent)
CREATE TABLE IF NOT EXISTS public.payment_transactions (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    idempotency_key TEXT NOT NULL UNIQUE,
    student_id UUID NOT NULL REFERENCES public.profiles(id) ON DELETE CASCADE,
    course_id UUID NOT NULL REFERENCES public.courses(id) ON DELETE RESTRICT,
    class_id UUID REFERENCES public.classes(id) ON DELETE SET NULL,
    amount NUMERIC(12,2) NOT NULL,
    currency TEXT NOT NULL DEFAULT 'VND',
    voucher_id UUID REFERENCES public.vouchers(id) ON DELETE SET NULL,
    discount_amount NUMERIC(12,2) NOT NULL DEFAULT 0.00,
    final_amount NUMERIC(12,2) NOT NULL,
    payment_method TEXT NOT NULL CHECK (payment_method IN ('SANDBOX_TEST', 'BANK_TRANSFER', 'VNPAY', 'MOMO')),
    gateway_transaction_id TEXT,
    payment_status TEXT NOT NULL DEFAULT 'COMPLETED' CHECK (payment_status IN ('PENDING', 'COMPLETED', 'FAILED', 'REFUNDED')),
    raw_payload JSONB,
    verified_at TIMESTAMPTZ,
    created_at TIMESTAMPTZ NOT NULL DEFAULT timezone('utc'::text, now())
);

CREATE INDEX IF NOT EXISTS idx_payments_student ON public.payment_transactions(student_id, payment_status);

-- 4. Activation Credentials Table (Securely hashed / stored token)
CREATE TABLE IF NOT EXISTS public.activation_credentials (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    credential_code_hash TEXT NOT NULL UNIQUE,
    student_id UUID NOT NULL REFERENCES public.profiles(id) ON DELETE CASCADE,
    payment_id UUID NOT NULL REFERENCES public.payment_transactions(id) ON DELETE CASCADE,
    course_id UUID NOT NULL REFERENCES public.courses(id) ON DELETE RESTRICT,
    class_id UUID REFERENCES public.classes(id) ON DELETE SET NULL,
    is_redeemed BOOLEAN NOT NULL DEFAULT FALSE,
    redeemed_at TIMESTAMPTZ,
    expires_at TIMESTAMPTZ NOT NULL,
    created_at TIMESTAMPTZ NOT NULL DEFAULT timezone('utc'::text, now())
);

CREATE INDEX IF NOT EXISTS idx_activation_student ON public.activation_credentials(student_id, is_redeemed);

-- 5. Course Enrollments Table (Authoritative Entitlement)
CREATE TABLE IF NOT EXISTS public.course_enrollments (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    student_id UUID NOT NULL REFERENCES public.profiles(id) ON DELETE CASCADE,
    course_id UUID NOT NULL REFERENCES public.courses(id) ON DELETE RESTRICT,
    class_id UUID REFERENCES public.classes(id) ON DELETE SET NULL,
    payment_id UUID REFERENCES public.payment_transactions(id) ON DELETE SET NULL,
    activation_credential_id UUID REFERENCES public.activation_credentials(id) ON DELETE SET NULL,
    ai_classroom_enabled BOOLEAN NOT NULL DEFAULT TRUE,
    teacher_classroom_enabled BOOLEAN NOT NULL DEFAULT TRUE,
    status TEXT NOT NULL DEFAULT 'ACTIVE' CHECK (status IN ('ACTIVE', 'EXPIRED', 'SUSPENDED', 'CANCELLED')),
    enrolled_at TIMESTAMPTZ NOT NULL DEFAULT timezone('utc'::text, now()),
    valid_until TIMESTAMPTZ NOT NULL DEFAULT timezone('utc'::text, now() + INTERVAL '120 days'),
    CONSTRAINT uq_student_course_enrollment UNIQUE (student_id, course_id)
);

CREATE INDEX IF NOT EXISTS idx_enrollments_student_status ON public.course_enrollments(student_id, status);

-- 6. Attendance Records Table (Class session attendance)
CREATE TABLE IF NOT EXISTS public.attendance_records (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    class_id UUID NOT NULL REFERENCES public.classes(id) ON DELETE CASCADE,
    lesson_id UUID REFERENCES public.lessons(id) ON DELETE SET NULL,
    student_id UUID NOT NULL REFERENCES public.profiles(id) ON DELETE CASCADE,
    status TEXT NOT NULL DEFAULT 'PRESENT' CHECK (status IN ('PRESENT', 'ABSENT', 'LATE', 'EXCUSED')),
    join_time TIMESTAMPTZ,
    leave_time TIMESTAMPTZ,
    duration_minutes INTEGER DEFAULT 0,
    marked_by TEXT NOT NULL DEFAULT 'TEACHER' CHECK (marked_by IN ('TEACHER', 'SYSTEM', 'ADMIN')),
    teacher_notes TEXT,
    recorded_at TIMESTAMPTZ NOT NULL DEFAULT timezone('utc'::text, now())
);

CREATE INDEX IF NOT EXISTS idx_attendance_class_student ON public.attendance_records(class_id, student_id);

-- 7. Student Learning Events Table (Comprehensive granular pipeline)
CREATE TABLE IF NOT EXISTS public.student_learning_events (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    student_id UUID NOT NULL REFERENCES public.profiles(id) ON DELETE CASCADE,
    course_id UUID NOT NULL REFERENCES public.courses(id) ON DELETE RESTRICT,
    enrollment_id UUID REFERENCES public.course_enrollments(id) ON DELETE SET NULL,
    class_id UUID REFERENCES public.classes(id) ON DELETE SET NULL,
    lesson_id UUID REFERENCES public.lessons(id) ON DELETE SET NULL,
    learning_session_id UUID NOT NULL,
    skill TEXT NOT NULL CHECK (skill IN ('listening', 'reading', 'writing', 'speaking', 'grammar', 'vocabulary', 'general')),
    activity_type TEXT NOT NULL,
    content_id TEXT NOT NULL,
    question_id TEXT,
    attempt_id TEXT,
    evidence_reference JSONB,
    is_correct BOOLEAN,
    evaluation_result JSONB,
    confidence_score NUMERIC(3,2) DEFAULT 1.00,
    duration_seconds INTEGER DEFAULT 0,
    source TEXT NOT NULL CHECK (source IN ('AI_CLASSROOM', 'TEACHER_CLASSROOM', 'ASSESSMENT', 'HOMEWORK')),
    event_version INTEGER NOT NULL DEFAULT 1,
    occurred_at TIMESTAMPTZ NOT NULL DEFAULT timezone('utc'::text, now())
);

CREATE INDEX IF NOT EXISTS idx_learning_events_student ON public.student_learning_events(student_id, skill, occurred_at);
CREATE INDEX IF NOT EXISTS idx_learning_events_class ON public.student_learning_events(class_id, occurred_at);

-- 8. Weekly Teacher Reports Table (AI-to-Teacher Academic Intelligence)
CREATE TABLE IF NOT EXISTS public.weekly_teacher_reports (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    teacher_id UUID NOT NULL REFERENCES public.profiles(id) ON DELETE CASCADE,
    class_id UUID NOT NULL REFERENCES public.classes(id) ON DELETE CASCADE,
    week_number INTEGER NOT NULL,
    report_period_start DATE NOT NULL,
    report_period_end DATE NOT NULL,
    progressing_well_student_ids JSONB NOT NULL DEFAULT '[]'::jsonb,
    insufficient_engagement_student_ids JSONB NOT NULL DEFAULT '[]'::jsonb,
    recurring_weaknesses_summary JSONB NOT NULL DEFAULT '{}'::jsonb,
    declining_student_ids JSONB NOT NULL DEFAULT '[]'::jsonb,
    incomplete_homework_student_ids JSONB NOT NULL DEFAULT '[]'::jsonb,
    approaching_exam_student_ids JSONB NOT NULL DEFAULT '[]'::jsonb,
    recommended_interventions JSONB NOT NULL DEFAULT '[]'::jsonb,
    suggested_lesson_topics JSONB NOT NULL DEFAULT '[]'::jsonb,
    generated_at TIMESTAMPTZ NOT NULL DEFAULT timezone('utc'::text, now())
);

CREATE INDEX IF NOT EXISTS idx_weekly_reports_teacher ON public.weekly_teacher_reports(teacher_id, class_id, week_number);

-- 9. Teacher Interventions Table (Teacher Authority & Override Audits)
CREATE TABLE IF NOT EXISTS public.teacher_interventions (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    teacher_id UUID NOT NULL REFERENCES public.profiles(id) ON DELETE CASCADE,
    student_id UUID NOT NULL REFERENCES public.profiles(id) ON DELETE CASCADE,
    class_id UUID REFERENCES public.classes(id) ON DELETE SET NULL,
    intervention_type TEXT NOT NULL CHECK (intervention_type IN ('AI_OVERRIDE', 'LEARNING_PRIORITY', 'HOMEWORK_ASSIGNED', 'REASSESSMENT_REQUEST', 'STUDENT_NOTE')),
    target_entity_type TEXT,
    target_entity_id TEXT,
    original_ai_recommendation JSONB,
    teacher_decision JSONB NOT NULL,
    audited_reason TEXT NOT NULL,
    created_at TIMESTAMPTZ NOT NULL DEFAULT timezone('utc'::text, now())
);

CREATE INDEX IF NOT EXISTS idx_interventions_student ON public.teacher_interventions(student_id, teacher_id);

-- =============================================================================
-- Row Level Security (RLS) Configuration
-- =============================================================================

ALTER TABLE public.vouchers ENABLE ROW LEVEL SECURITY;
ALTER TABLE public.payment_transactions ENABLE ROW LEVEL SECURITY;
ALTER TABLE public.activation_credentials ENABLE ROW LEVEL SECURITY;
ALTER TABLE public.course_enrollments ENABLE ROW LEVEL SECURITY;
ALTER TABLE public.attendance_records ENABLE ROW LEVEL SECURITY;
ALTER TABLE public.student_learning_events ENABLE ROW LEVEL SECURITY;
ALTER TABLE public.weekly_teacher_reports ENABLE ROW LEVEL SECURITY;
ALTER TABLE public.teacher_interventions ENABLE ROW LEVEL SECURITY;

-- Vouchers: Student reads own vouchers, Admin manages
DO $$ BEGIN
    IF NOT EXISTS (SELECT 1 FROM pg_policies WHERE tablename = 'vouchers' AND policyname = 'vouchers_student_select') THEN
        CREATE POLICY "vouchers_student_select" ON public.vouchers FOR SELECT TO authenticated
        USING (auth.uid() = issued_to OR is_admin());
    END IF;
    IF NOT EXISTS (SELECT 1 FROM pg_policies WHERE tablename = 'vouchers' AND policyname = 'vouchers_admin_manage') THEN
        CREATE POLICY "vouchers_admin_manage" ON public.vouchers FOR ALL TO authenticated
        USING (is_admin()) WITH CHECK (is_admin());
    END IF;
END $$;

-- Payments: Student reads own payments, Admin manages
DO $$ BEGIN
    IF NOT EXISTS (SELECT 1 FROM pg_policies WHERE tablename = 'payment_transactions' AND policyname = 'payments_student_select') THEN
        CREATE POLICY "payments_student_select" ON public.payment_transactions FOR SELECT TO authenticated
        USING (auth.uid() = student_id OR is_admin());
    END IF;
    IF NOT EXISTS (SELECT 1 FROM pg_policies WHERE tablename = 'payment_transactions' AND policyname = 'payments_admin_manage') THEN
        CREATE POLICY "payments_admin_manage" ON public.payment_transactions FOR ALL TO authenticated
        USING (is_admin()) WITH CHECK (is_admin());
    END IF;
END $$;

-- Activation Credentials: User views own, Admin manages
DO $$ BEGIN
    IF NOT EXISTS (SELECT 1 FROM pg_policies WHERE tablename = 'activation_credentials' AND policyname = 'activation_student_select') THEN
        CREATE POLICY "activation_student_select" ON public.activation_credentials FOR SELECT TO authenticated
        USING (auth.uid() = student_id OR is_admin());
    END IF;
    IF NOT EXISTS (SELECT 1 FROM pg_policies WHERE tablename = 'activation_credentials' AND policyname = 'activation_admin_manage') THEN
        CREATE POLICY "activation_admin_manage" ON public.activation_credentials FOR ALL TO authenticated
        USING (is_admin()) WITH CHECK (is_admin());
    END IF;
END $$;

-- Course Enrollments: Student views own, Teachers view assigned class students, Admin manages
DO $$ BEGIN
    IF NOT EXISTS (SELECT 1 FROM pg_policies WHERE tablename = 'course_enrollments' AND policyname = 'enrollments_student_select') THEN
        CREATE POLICY "enrollments_student_select" ON public.course_enrollments FOR SELECT TO authenticated
        USING (auth.uid() = student_id OR (class_id IS NOT NULL AND is_class_teacher(class_id)) OR is_admin());
    END IF;
    IF NOT EXISTS (SELECT 1 FROM pg_policies WHERE tablename = 'course_enrollments' AND policyname = 'enrollments_admin_manage') THEN
        CREATE POLICY "enrollments_admin_manage" ON public.course_enrollments FOR ALL TO authenticated
        USING (is_admin()) WITH CHECK (is_admin());
    END IF;
END $$;

-- Attendance: Students view own attendance, Teachers view & manage assigned class attendance
DO $$ BEGIN
    IF NOT EXISTS (SELECT 1 FROM pg_policies WHERE tablename = 'attendance_records' AND policyname = 'attendance_student_select') THEN
        CREATE POLICY "attendance_student_select" ON public.attendance_records FOR SELECT TO authenticated
        USING (auth.uid() = student_id OR is_class_teacher(class_id) OR is_admin());
    END IF;
    IF NOT EXISTS (SELECT 1 FROM pg_policies WHERE tablename = 'attendance_records' AND policyname = 'attendance_teacher_manage') THEN
        CREATE POLICY "attendance_teacher_manage" ON public.attendance_records FOR ALL TO authenticated
        USING (is_class_teacher(class_id) OR is_admin()) WITH CHECK (is_class_teacher(class_id) OR is_admin());
    END IF;
END $$;

-- Student Learning Events: Student views own events, Class teacher views events of assigned students
DO $$ BEGIN
    IF NOT EXISTS (SELECT 1 FROM pg_policies WHERE tablename = 'student_learning_events' AND policyname = 'learning_events_student_select') THEN
        CREATE POLICY "learning_events_student_select" ON public.student_learning_events FOR SELECT TO authenticated
        USING (auth.uid() = student_id OR (class_id IS NOT NULL AND is_class_teacher(class_id)) OR is_admin());
    END IF;
    IF NOT EXISTS (SELECT 1 FROM pg_policies WHERE tablename = 'student_learning_events' AND policyname = 'learning_events_insert') THEN
        CREATE POLICY "learning_events_insert" ON public.student_learning_events FOR INSERT TO authenticated
        WITH CHECK (auth.uid() = student_id OR is_admin());
    END IF;
END $$;

-- Weekly Teacher Reports: Assigned Teacher views and manages, Admin views
DO $$ BEGIN
    IF NOT EXISTS (SELECT 1 FROM pg_policies WHERE tablename = 'weekly_teacher_reports' AND policyname = 'weekly_reports_teacher_select') THEN
        CREATE POLICY "weekly_reports_teacher_select" ON public.weekly_teacher_reports FOR SELECT TO authenticated
        USING (auth.uid() = teacher_id OR is_admin());
    END IF;
    IF NOT EXISTS (SELECT 1 FROM pg_policies WHERE tablename = 'weekly_teacher_reports' AND policyname = 'weekly_reports_teacher_manage') THEN
        CREATE POLICY "weekly_reports_teacher_manage" ON public.weekly_teacher_reports FOR ALL TO authenticated
        USING (auth.uid() = teacher_id OR is_admin()) WITH CHECK (auth.uid() = teacher_id OR is_admin());
    END IF;
END $$;

-- Teacher Interventions: Teacher and Student view, Teacher creates, Admin manages
DO $$ BEGIN
    IF NOT EXISTS (SELECT 1 FROM pg_policies WHERE tablename = 'teacher_interventions' AND policyname = 'interventions_select') THEN
        CREATE POLICY "interventions_select" ON public.teacher_interventions FOR SELECT TO authenticated
        USING (auth.uid() = teacher_id OR auth.uid() = student_id OR is_admin());
    END IF;
    IF NOT EXISTS (SELECT 1 FROM pg_policies WHERE tablename = 'teacher_interventions' AND policyname = 'interventions_teacher_manage') THEN
        CREATE POLICY "interventions_teacher_manage" ON public.teacher_interventions FOR ALL TO authenticated
        USING (auth.uid() = teacher_id OR is_admin()) WITH CHECK (auth.uid() = teacher_id OR is_admin());
    END IF;
END $$;
