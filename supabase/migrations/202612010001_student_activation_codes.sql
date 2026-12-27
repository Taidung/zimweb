-- =============================================================================
-- ZIM WEB — Mission 11.1 Additive Migration: Student Activation Cloud Durability
-- File: supabase/migrations/202612010001_student_activation_codes.sql
--
-- PRECONDITIONS:
--   1. Target schema `public` has `public.courses(id)` and `public.user_roles(user_id, role)`.
--   2. `auth.users(id)` exists (Supabase Auth).
--
-- BACKUP / RECOVERY PLAN:
--   - Additive-only DDL (`CREATE TABLE IF NOT EXISTS`, `CREATE OR REPLACE FUNCTION`).
--   - Take a Supabase logical snapshot (`pg_dump --schema=public`) prior to applying in Staging/Prod.
--   - Zero existing tables, rows, or policies are altered or dropped.
--
-- IDEMPOTENCY:
--   - Safe to re-run multiple times (`IF NOT EXISTS`, `DO $$ ... IF NOT EXISTS`, `CREATE OR REPLACE`).
--
-- ROLLBACK STRATEGY:
--   DROP FUNCTION IF EXISTS public.redeem_student_activation_code(TEXT, UUID, TEXT, UUID);
--   DROP TABLE IF EXISTS public.activation_audit_logs;
--   DROP TABLE IF EXISTS public.student_course_unlocks;
--   DROP TABLE IF EXISTS public.activation_codes;
--
-- POST-MIGRATION VERIFICATION:
--   1. SELECT tablename, rowsecurity FROM pg_tables
--      WHERE schemaname = 'public' AND tablename IN ('activation_codes', 'student_course_unlocks', 'activation_audit_logs');
--   2. SELECT proname, prosecdef FROM pg_proc WHERE proname = 'redeem_student_activation_code';
-- =============================================================================

CREATE TABLE IF NOT EXISTS public.activation_codes (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    code_hash TEXT NOT NULL UNIQUE,
    code_hint TEXT NOT NULL,
    order_code TEXT NOT NULL,
    course_id UUID NOT NULL REFERENCES public.courses(id) ON DELETE CASCADE,
    student_email TEXT NOT NULL,
    student_user_id UUID REFERENCES auth.users(id) ON DELETE SET NULL,
    issued_by UUID NOT NULL REFERENCES auth.users(id) ON DELETE RESTRICT,
    issued_at TIMESTAMPTZ NOT NULL DEFAULT NOW(),
    expires_at TIMESTAMPTZ NOT NULL,
    status TEXT NOT NULL DEFAULT 'ISSUED' CHECK (status IN ('ISSUED', 'USED', 'EXPIRED', 'REVOKED')),
    used_by_user_id UUID REFERENCES auth.users(id) ON DELETE SET NULL,
    used_by_email TEXT,
    used_at TIMESTAMPTZ,
    idempotency_key TEXT UNIQUE
);

CREATE TABLE IF NOT EXISTS public.student_course_unlocks (
    user_id UUID NOT NULL REFERENCES auth.users(id) ON DELETE CASCADE,
    course_id UUID NOT NULL REFERENCES public.courses(id) ON DELETE CASCADE,
    activation_code_id UUID NOT NULL REFERENCES public.activation_codes(id) ON DELETE RESTRICT,
    order_code TEXT NOT NULL,
    unlocked_at TIMESTAMPTZ NOT NULL DEFAULT NOW(),
    PRIMARY KEY (user_id, course_id)
);

CREATE TABLE IF NOT EXISTS public.activation_audit_logs (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    event_type TEXT NOT NULL,
    actor_user_id UUID,
    actor_email TEXT,
    course_id UUID,
    order_code TEXT,
    code_hint TEXT,
    detail TEXT,
    created_at TIMESTAMPTZ NOT NULL DEFAULT NOW()
);

CREATE INDEX IF NOT EXISTS idx_activation_codes_student_email
    ON public.activation_codes (LOWER(student_email));

CREATE INDEX IF NOT EXISTS idx_student_course_unlocks_user
    ON public.student_course_unlocks (user_id);

-- Strict deny-by-default RLS: clients may NEVER insert/update/delete activation tables or audit logs.
ALTER TABLE public.activation_codes ENABLE ROW LEVEL SECURITY;
ALTER TABLE public.student_course_unlocks ENABLE ROW LEVEL SECURITY;
ALTER TABLE public.activation_audit_logs ENABLE ROW LEVEL SECURITY;

DO $$
BEGIN
    IF NOT EXISTS (
        SELECT 1 FROM pg_policies WHERE schemaname = 'public' AND tablename = 'student_course_unlocks' AND policyname = 'Students read own course unlocks'
    ) THEN
        CREATE POLICY "Students read own course unlocks"
            ON public.student_course_unlocks
            FOR SELECT
            TO authenticated
            USING (auth.uid() = user_id);
    END IF;

    IF NOT EXISTS (
        SELECT 1 FROM pg_policies WHERE schemaname = 'public' AND tablename = 'activation_codes' AND policyname = 'Admins read activation codes'
    ) THEN
        CREATE POLICY "Admins read activation codes"
            ON public.activation_codes
            FOR SELECT
            TO authenticated
            USING (
                EXISTS (
                    SELECT 1 FROM public.user_roles ur
                    WHERE ur.user_id = auth.uid() AND ur.role = 'admin'
                )
            );
    END IF;

    IF NOT EXISTS (
        SELECT 1 FROM pg_policies WHERE schemaname = 'public' AND tablename = 'activation_audit_logs' AND policyname = 'Admins read activation audit logs'
    ) THEN
        CREATE POLICY "Admins read activation audit logs"
            ON public.activation_audit_logs
            FOR SELECT
            TO authenticated
            USING (
                EXISTS (
                    SELECT 1 FROM public.user_roles ur
                    WHERE ur.user_id = auth.uid() AND ur.role = 'admin'
                )
            );
    END IF;
END $$;

-- Atomic one-time activation code redemption RPC with FOR UPDATE row lock
CREATE OR REPLACE FUNCTION public.redeem_student_activation_code(
    p_code_hash TEXT,
    p_user_id UUID,
    p_user_email TEXT,
    p_requested_course_id UUID DEFAULT NULL
)
RETURNS JSONB
LANGUAGE plpgsql
SECURITY DEFINER
SET search_path = public
AS $$
DECLARE
    v_code public.activation_codes%ROWTYPE;
    v_norm_email TEXT := LOWER(TRIM(COALESCE(p_user_email, '')));
    v_now TIMESTAMPTZ := NOW();
BEGIN
    IF v_norm_email = '' THEN
        RETURN jsonb_build_object('outcome', 'EMAIL_REQUIRED');
    END IF;

    SELECT *
    INTO v_code
    FROM public.activation_codes
    WHERE code_hash = p_code_hash
    FOR UPDATE;

    IF NOT FOUND THEN
        INSERT INTO public.activation_audit_logs
            (event_type, actor_user_id, actor_email, course_id, detail, created_at)
        VALUES
            ('UNLOCK_REJECTED_NOT_FOUND', p_user_id, v_norm_email, p_requested_course_id, 'Activation code hash not found', v_now);
        RETURN jsonb_build_object('outcome', 'NOT_FOUND');
    END IF;

    IF v_code.status = 'USED' THEN
        INSERT INTO public.activation_audit_logs
            (event_type, actor_user_id, actor_email, course_id, order_code, code_hint, detail, created_at)
        VALUES
            ('UNLOCK_REJECTED_ALREADY_USED', p_user_id, v_norm_email, v_code.course_id, v_code.order_code, v_code.code_hint, 'Attempted reuse of already-used activation code', v_now);
        RETURN jsonb_build_object('outcome', 'ALREADY_USED');
    END IF;

    IF v_code.status = 'REVOKED' THEN
        INSERT INTO public.activation_audit_logs
            (event_type, actor_user_id, actor_email, course_id, order_code, code_hint, detail, created_at)
        VALUES
            ('UNLOCK_REJECTED_REVOKED', p_user_id, v_norm_email, v_code.course_id, v_code.order_code, v_code.code_hint, 'Attempted use of revoked activation code', v_now);
        RETURN jsonb_build_object('outcome', 'REVOKED');
    END IF;

    IF v_code.status = 'EXPIRED' OR v_code.expires_at <= v_now THEN
        UPDATE public.activation_codes
        SET status = 'EXPIRED'
        WHERE id = v_code.id AND status = 'ISSUED';

        INSERT INTO public.activation_audit_logs
            (event_type, actor_user_id, actor_email, course_id, order_code, code_hint, detail, created_at)
        VALUES
            ('UNLOCK_REJECTED_EXPIRED', p_user_id, v_norm_email, v_code.course_id, v_code.order_code, v_code.code_hint, 'Activation code expired before redemption', v_now);
        RETURN jsonb_build_object('outcome', 'EXPIRED');
    END IF;

    IF LOWER(TRIM(v_code.student_email)) <> v_norm_email THEN
        INSERT INTO public.activation_audit_logs
            (event_type, actor_user_id, actor_email, course_id, order_code, code_hint, detail, created_at)
        VALUES
            ('UNLOCK_REJECTED_EMAIL_MISMATCH', p_user_id, v_norm_email, v_code.course_id, v_code.order_code, v_code.code_hint, 'Email mismatch against issued target', v_now);
        RETURN jsonb_build_object('outcome', 'EMAIL_MISMATCH');
    END IF;

    IF v_code.student_user_id IS NOT NULL AND v_code.student_user_id <> p_user_id THEN
        INSERT INTO public.activation_audit_logs
            (event_type, actor_user_id, actor_email, course_id, order_code, code_hint, detail, created_at)
        VALUES
            ('UNLOCK_REJECTED_USER_MISMATCH', p_user_id, v_norm_email, v_code.course_id, v_code.order_code, v_code.code_hint, 'User ID mismatch against issued target user', v_now);
        RETURN jsonb_build_object('outcome', 'USER_MISMATCH');
    END IF;

    IF p_requested_course_id IS NOT NULL AND p_requested_course_id <> v_code.course_id THEN
        INSERT INTO public.activation_audit_logs
            (event_type, actor_user_id, actor_email, course_id, order_code, code_hint, detail, created_at)
        VALUES
            ('UNLOCK_REJECTED_COURSE_MISMATCH', p_user_id, v_norm_email, p_requested_course_id, v_code.order_code, v_code.code_hint, 'Requested course mismatch', v_now);
        RETURN jsonb_build_object('outcome', 'COURSE_MISMATCH');
    END IF;

    UPDATE public.activation_codes
    SET status = 'USED',
        used_by_user_id = p_user_id,
        used_by_email = v_norm_email,
        used_at = v_now
    WHERE id = v_code.id AND status = 'ISSUED';

    IF NOT FOUND THEN
        RETURN jsonb_build_object('outcome', 'ALREADY_USED');
    END IF;

    INSERT INTO public.student_course_unlocks
        (user_id, course_id, activation_code_id, order_code, unlocked_at)
    VALUES
        (p_user_id, v_code.course_id, v_code.id, v_code.order_code, v_now)
    ON CONFLICT (user_id, course_id) DO NOTHING;

    INSERT INTO public.activation_audit_logs
        (event_type, actor_user_id, actor_email, course_id, order_code, code_hint, detail, created_at)
    VALUES
        ('UNLOCK_SUCCESS', p_user_id, v_norm_email, v_code.course_id, v_code.order_code, v_code.code_hint, 'Student successfully redeemed activation code', v_now);

    RETURN jsonb_build_object(
        'outcome', 'SUCCESS',
        'unlocked', TRUE,
        'course_id', v_code.course_id::TEXT,
        'order_code', v_code.order_code,
        'code_hint', v_code.code_hint,
        'unlocked_at', v_now
    );
END;
$$;

REVOKE ALL ON FUNCTION public.redeem_student_activation_code(TEXT, UUID, TEXT, UUID) FROM PUBLIC;
GRANT EXECUTE ON FUNCTION public.redeem_student_activation_code(TEXT, UUID, TEXT, UUID) TO service_role;
