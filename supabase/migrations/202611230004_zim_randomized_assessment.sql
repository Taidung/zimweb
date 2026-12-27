-- =============================================================================
-- Migration: 202611230004_zim_randomized_assessment.sql
-- Description: Blueprint-Based Randomized Assessment Engine & Question Security
-- Tables:
--   1. public.assessment_blueprints
--   2. public.question_bank
--   3. public.assessment_forms
--   4. public.student_question_exposures
--   5. public.admin_question_audit_logs
-- =============================================================================

-- 1. Assessment Blueprints Table
CREATE TABLE IF NOT EXISTS public.assessment_blueprints (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    blueprint_code TEXT NOT NULL UNIQUE,
    title TEXT NOT NULL,
    version INTEGER NOT NULL DEFAULT 1,
    total_duration_minutes INTEGER NOT NULL DEFAULT 30,
    timing_breakdown JSONB NOT NULL DEFAULT '{"listening": 6, "reading": 7, "writing": 9, "speaking": 8}'::jsonb,
    structure_constraints JSONB NOT NULL,
    scoring_rules JSONB NOT NULL DEFAULT '{"objective_weight": 0.5, "subjective_weight": 0.5}'::jsonb,
    is_active BOOLEAN NOT NULL DEFAULT TRUE,
    created_at TIMESTAMPTZ NOT NULL DEFAULT timezone('utc'::text, now()),
    updated_at TIMESTAMPTZ NOT NULL DEFAULT timezone('utc'::text, now())
);

-- 2. Question Bank Table
CREATE TABLE IF NOT EXISTS public.question_bank (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    question_code TEXT NOT NULL UNIQUE,
    skill TEXT NOT NULL CHECK (skill IN ('listening', 'reading', 'writing', 'speaking')),
    topic TEXT NOT NULL,
    difficulty TEXT NOT NULL CHECK (difficulty IN ('EASY', 'MEDIUM', 'HARD')),
    target_level TEXT NOT NULL DEFAULT '5.5-6.5',
    question_type TEXT NOT NULL CHECK (question_type IN (
        'MULTIPLE_CHOICE', 'FORM_COMPLETION', 'TRUE_FALSE_NOT_GIVEN',
        'MATCHING_HEADINGS', 'SHORT_ANSWER', 'ESSAY_PROMPT', 'SPEAKING_PROMPT'
    )),
    content_group_id UUID,
    content_group_type TEXT CHECK (content_group_type IN ('READING_PASSAGE', 'LISTENING_SECTION', 'SPEAKING_SET', NULL)),
    prompt_text TEXT NOT NULL,
    stimulus_content JSONB,
    options JSONB,
    answer_key JSONB NOT NULL,
    scoring_rubric JSONB,
    explanation TEXT,
    estimated_time_seconds INTEGER NOT NULL DEFAULT 60,
    source_pdf TEXT NOT NULL,
    source_page INTEGER NOT NULL,
    version INTEGER NOT NULL DEFAULT 1,
    review_status TEXT NOT NULL DEFAULT 'APPROVED' CHECK (review_status IN ('DRAFT', 'APPROVED', 'REJECTED')),
    active_status BOOLEAN NOT NULL DEFAULT TRUE,
    exposure_count INTEGER NOT NULL DEFAULT 0,
    created_at TIMESTAMPTZ NOT NULL DEFAULT timezone('utc'::text, now()),
    updated_at TIMESTAMPTZ NOT NULL DEFAULT timezone('utc'::text, now())
);

-- Indexes for hot paths in Question Bank
CREATE INDEX IF NOT EXISTS idx_question_bank_skill_active ON public.question_bank (skill, active_status, review_status);
CREATE INDEX IF NOT EXISTS idx_question_bank_group ON public.question_bank (content_group_id);
CREATE INDEX IF NOT EXISTS idx_question_bank_difficulty ON public.question_bank (difficulty);

-- 3. Assessment Forms Table (Unique generated form per student attempt)
CREATE TABLE IF NOT EXISTS public.assessment_forms (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    assessment_id UUID REFERENCES public.placement_assessments(id) ON DELETE SET NULL,
    student_id UUID NOT NULL REFERENCES public.profiles(id) ON DELETE CASCADE,
    blueprint_id UUID NOT NULL REFERENCES public.assessment_blueprints(id) ON DELETE RESTRICT,
    blueprint_version INTEGER NOT NULL DEFAULT 1,
    form_seed TEXT NOT NULL,
    selected_content_groups JSONB NOT NULL DEFAULT '[]'::jsonb,
    question_ids JSONB NOT NULL,
    question_order JSONB NOT NULL,
    option_order_map JSONB NOT NULL DEFAULT '{}'::jsonb,
    scoring_version INTEGER NOT NULL DEFAULT 1,
    attempt_status TEXT NOT NULL DEFAULT 'GENERATED' CHECK (attempt_status IN (
        'GENERATED', 'IN_PROGRESS', 'SUBMITTED', 'GRADED', 'EXPIRED'
    )),
    started_at TIMESTAMPTZ,
    submitted_at TIMESTAMPTZ,
    expires_at TIMESTAMPTZ,
    student_responses JSONB,
    calculated_scores JSONB,
    generated_at TIMESTAMPTZ NOT NULL DEFAULT timezone('utc'::text, now())
);

CREATE INDEX IF NOT EXISTS idx_assessment_forms_student ON public.assessment_forms (student_id, attempt_status);

-- 4. Student Question Exposures Table (Tracks exposure history per student)
CREATE TABLE IF NOT EXISTS public.student_question_exposures (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    student_id UUID NOT NULL REFERENCES public.profiles(id) ON DELETE CASCADE,
    question_id UUID NOT NULL REFERENCES public.question_bank(id) ON DELETE CASCADE,
    form_id UUID NOT NULL REFERENCES public.assessment_forms(id) ON DELETE CASCADE,
    exposed_at TIMESTAMPTZ NOT NULL DEFAULT timezone('utc'::text, now())
);

CREATE INDEX IF NOT EXISTS idx_student_exposures_lookup ON public.student_question_exposures (student_id, question_id);

-- 5. Admin Question Audit Logs Table
CREATE TABLE IF NOT EXISTS public.admin_question_audit_logs (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    admin_id UUID NOT NULL REFERENCES public.profiles(id) ON DELETE CASCADE,
    action TEXT NOT NULL CHECK (action IN (
        'VIEW_ANSWER_KEY', 'APPROVE_QUESTION', 'REJECT_QUESTION',
        'DEACTIVATE_QUESTION', 'EDIT_METADATA', 'VERSION_BLUEPRINT', 'PREVIEW_FORM'
    )),
    target_type TEXT NOT NULL CHECK (target_type IN ('QUESTION', 'BLUEPRINT', 'FORM')),
    target_id UUID NOT NULL,
    details JSONB,
    created_at TIMESTAMPTZ NOT NULL DEFAULT timezone('utc'::text, now())
);

-- =============================================================================
-- Row Level Security (RLS) Policies
-- =============================================================================

-- Enable RLS on all 5 tables
ALTER TABLE public.assessment_blueprints ENABLE ROW LEVEL SECURITY;
ALTER TABLE public.question_bank ENABLE ROW LEVEL SECURITY;
ALTER TABLE public.assessment_forms ENABLE ROW LEVEL SECURITY;
ALTER TABLE public.student_question_exposures ENABLE ROW LEVEL SECURITY;
ALTER TABLE public.admin_question_audit_logs ENABLE ROW LEVEL SECURITY;

-- Assessment Blueprints: Everyone authenticated can read active blueprints, admins can manage
CREATE POLICY "assessment_blueprints_read_all"
    ON public.assessment_blueprints FOR SELECT
    TO authenticated
    USING (is_active = TRUE OR EXISTS (
        SELECT 1 FROM public.user_roles ur
        WHERE ur.user_id = auth.uid() AND ur.role = 'admin'
    ));

CREATE POLICY "assessment_blueprints_admin_manage"
    ON public.assessment_blueprints FOR ALL
    TO authenticated
    USING (EXISTS (
        SELECT 1 FROM public.user_roles ur
        WHERE ur.user_id = auth.uid() AND ur.role = 'admin'
    ))
    WITH CHECK (EXISTS (
        SELECT 1 FROM public.user_roles ur
        WHERE ur.user_id = auth.uid() AND ur.role = 'admin'
    ));

-- Question Bank: Teachers and Admins can view/manage. Service role has full access.
-- Direct client access for students is blocked; students query sanitized forms via API endpoints.
CREATE POLICY "question_bank_teacher_admin_select"
    ON public.question_bank FOR SELECT
    TO authenticated
    USING (EXISTS (
        SELECT 1 FROM public.user_roles ur
        WHERE ur.user_id = auth.uid() AND ur.role IN ('admin', 'teacher')
    ));

CREATE POLICY "question_bank_admin_manage"
    ON public.question_bank FOR ALL
    TO authenticated
    USING (EXISTS (
        SELECT 1 FROM public.user_roles ur
        WHERE ur.user_id = auth.uid() AND ur.role = 'admin'
    ))
    WITH CHECK (EXISTS (
        SELECT 1 FROM public.user_roles ur
        WHERE ur.user_id = auth.uid() AND ur.role = 'admin'
    ));

-- Assessment Forms: Students can only view and update their own forms
CREATE POLICY "assessment_forms_student_select"
    ON public.assessment_forms FOR SELECT
    TO authenticated
    USING (
        student_id = auth.uid()
        OR EXISTS (
            SELECT 1 FROM public.user_roles ur
            WHERE ur.user_id = auth.uid() AND ur.role IN ('admin', 'teacher')
        )
    );

CREATE POLICY "assessment_forms_student_update"
    ON public.assessment_forms FOR UPDATE
    TO authenticated
    USING (student_id = auth.uid() AND attempt_status IN ('GENERATED', 'IN_PROGRESS'))
    WITH CHECK (student_id = auth.uid());

CREATE POLICY "assessment_forms_admin_manage"
    ON public.assessment_forms FOR ALL
    TO authenticated
    USING (EXISTS (
        SELECT 1 FROM public.user_roles ur
        WHERE ur.user_id = auth.uid() AND ur.role = 'admin'
    ))
    WITH CHECK (EXISTS (
        SELECT 1 FROM public.user_roles ur
        WHERE ur.user_id = auth.uid() AND ur.role = 'admin'
    ));

-- Student Question Exposures: Students can view own exposures; Admins full access
CREATE POLICY "student_exposures_student_select"
    ON public.student_question_exposures FOR SELECT
    TO authenticated
    USING (student_id = auth.uid() OR EXISTS (
        SELECT 1 FROM public.user_roles ur
        WHERE ur.user_id = auth.uid() AND ur.role = 'admin'
    ));

CREATE POLICY "student_exposures_admin_manage"
    ON public.student_question_exposures FOR ALL
    TO authenticated
    USING (EXISTS (
        SELECT 1 FROM public.user_roles ur
        WHERE ur.user_id = auth.uid() AND ur.role = 'admin'
    ))
    WITH CHECK (EXISTS (
        SELECT 1 FROM public.user_roles ur
        WHERE ur.user_id = auth.uid() AND ur.role = 'admin'
    ));

-- Admin Question Audit Logs: Admin only
CREATE POLICY "admin_audit_logs_select"
    ON public.admin_question_audit_logs FOR SELECT
    TO authenticated
    USING (EXISTS (
        SELECT 1 FROM public.user_roles ur
        WHERE ur.user_id = auth.uid() AND ur.role = 'admin'
    ));

CREATE POLICY "admin_audit_logs_insert"
    ON public.admin_question_audit_logs FOR INSERT
    TO authenticated
    WITH CHECK (EXISTS (
        SELECT 1 FROM public.user_roles ur
        WHERE ur.user_id = auth.uid() AND ur.role = 'admin'
    ));
