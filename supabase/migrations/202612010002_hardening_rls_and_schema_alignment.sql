-- =============================================================================
-- ZIM WEB — Additive Schema & RLS Hardening Migration Blueprint
-- File: supabase/migrations/202612010002_hardening_rls_and_schema_alignment.sql
--
-- PRECONDITIONS:
--   1. `public.profiles`, `public.classes`, `public.guest_assessment_sessions` exist.
--
-- ROLLBACK STRATEGY:
--   ALTER TABLE public.classes DROP CONSTRAINT IF EXISTS chk_classes_max_students_rule_37;
--   ALTER TABLE public.classes DROP COLUMN IF EXISTS skills_taught;
--   ALTER TABLE public.profiles DROP COLUMN IF EXISTS ielts_overall;
-- =============================================================================

-- 1. Persist teacher IELTS band in public.profiles (closes DTO-12 live DB gap)
ALTER TABLE public.profiles
    ADD COLUMN IF NOT EXISTS ielts_overall NUMERIC(2,1);

-- 2. Persist Rule 3.7 4-skill array & capacity ceiling on public.classes
ALTER TABLE public.classes
    ADD COLUMN IF NOT EXISTS skills_taught TEXT[] DEFAULT ARRAY['Listening', 'Speaking', 'Reading', 'Writing'];

DO $$
BEGIN
    IF NOT EXISTS (
        SELECT 1
        FROM pg_constraint
        WHERE conname = 'chk_classes_max_students_rule_37'
    ) THEN
        ALTER TABLE public.classes
            ADD CONSTRAINT chk_classes_max_students_rule_37
            CHECK (max_students >= 1 AND max_students <= 8) NOT VALID;
    END IF;
END $$;
