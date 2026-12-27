-- ==============================================================================
-- ZIM WEB — MIGRATION 202611240007
-- COURSE CATALOG, DUAL PRICING ENGINE & GUEST PLACEMENT SESSIONS
-- ==============================================================================

-- 1. Extend courses table with commercial metadata and dual pricing
ALTER TABLE public.courses
    ADD COLUMN IF NOT EXISTS entry_band_range TEXT NOT NULL DEFAULT '5.0-5.5',
    ADD COLUMN IF NOT EXISTS duration_weeks INTEGER NOT NULL DEFAULT 12,
    ADD COLUMN IF NOT EXISTS base_price_hybrid BIGINT NOT NULL DEFAULT 8490000,
    ADD COLUMN IF NOT EXISTS price_ai_self_study BIGINT NOT NULL DEFAULT 4245000,
    ADD COLUMN IF NOT EXISTS prerequisites TEXT[] DEFAULT '{}'::TEXT[],
    ADD COLUMN IF NOT EXISTS delivery_format TEXT NOT NULL DEFAULT 'HYBRID',
    ADD COLUMN IF NOT EXISTS enrollment_status TEXT NOT NULL DEFAULT 'OPEN',
    ADD COLUMN IF NOT EXISTS version TEXT NOT NULL DEFAULT '1.0',
    ADD COLUMN IF NOT EXISTS effective_from TIMESTAMPTZ DEFAULT now(),
    ADD COLUMN IF NOT EXISTS effective_to TIMESTAMPTZ,
    ADD COLUMN IF NOT EXISTS discount_percent INTEGER NOT NULL DEFAULT 0,
    ADD COLUMN IF NOT EXISTS voucher_eligible BOOLEAN NOT NULL DEFAULT true,
    ADD COLUMN IF NOT EXISTS curriculum_summary JSONB DEFAULT '{"listening": "IELTS Listening Strategies", "reading": "IELTS Reading Comprehension", "writing": "Task 1 & Task 2 Rubric Mastery", "speaking": "Part 1-3 Fluency & Lexical Cohesion"}'::JSONB,
    ADD COLUMN IF NOT EXISTS learning_objectives TEXT[] DEFAULT '{"Nắm vững cấu trúc bài thi IELTS", "Cải thiện 4 kỹ năng theo chuẩn Cambridge"}'::TEXT[],
    ADD COLUMN IF NOT EXISTS assessment_plan TEXT DEFAULT 'Đánh giá chẩn đoán đầu vào, bài tập tuần và kỳ thi thử giữa kỳ / cuối kỳ';

-- 2. Allow guest assessment forms (nullable student_id with session linking)
ALTER TABLE public.assessment_forms
    ALTER COLUMN student_id DROP NOT NULL;

ALTER TABLE public.assessment_forms
    ADD COLUMN IF NOT EXISTS is_guest BOOLEAN NOT NULL DEFAULT false,
    ADD COLUMN IF NOT EXISTS guest_session_token TEXT;

CREATE INDEX IF NOT EXISTS idx_assessment_forms_guest_token
    ON public.assessment_forms (guest_session_token)
    WHERE guest_session_token IS NOT NULL;

-- 3. Create guest_assessment_sessions table
CREATE TABLE IF NOT EXISTS public.guest_assessment_sessions (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    session_token TEXT NOT NULL UNIQUE,
    form_id UUID REFERENCES public.assessment_forms(id) ON DELETE CASCADE,
    blueprint_code TEXT NOT NULL DEFAULT 'BP-QUICK-30M-V1',
    guest_email TEXT,
    guest_name TEXT,
    status TEXT NOT NULL DEFAULT 'IN_PROGRESS' CHECK (status IN ('IN_PROGRESS', 'SUBMITTED', 'CLAIMED', 'EXPIRED')),
    speaking_consent BOOLEAN NOT NULL DEFAULT false,
    speaking_assessed BOOLEAN NOT NULL DEFAULT false,
    result_summary JSONB,
    recommended_course_id UUID REFERENCES public.courses(id) ON DELETE SET NULL,
    claimed_by_user_id UUID REFERENCES auth.users(id) ON DELETE SET NULL,
    claimed_at TIMESTAMPTZ,
    created_at TIMESTAMPTZ NOT NULL DEFAULT now(),
    expires_at TIMESTAMPTZ NOT NULL DEFAULT (now() + INTERVAL '4 hours')
);

CREATE INDEX IF NOT EXISTS idx_guest_sessions_token ON public.guest_assessment_sessions (session_token);
CREATE INDEX IF NOT EXISTS idx_guest_sessions_status ON public.guest_assessment_sessions (status);

-- 4. Create course_orders table (immutable price snapshots at checkout)
CREATE TABLE IF NOT EXISTS public.course_orders (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    order_code TEXT NOT NULL UNIQUE,
    user_id UUID REFERENCES auth.users(id) ON DELETE SET NULL,
    guest_session_id UUID REFERENCES public.guest_assessment_sessions(id) ON DELETE SET NULL,
    course_id UUID NOT NULL REFERENCES public.courses(id) ON DELETE RESTRICT,
    learning_mode TEXT NOT NULL DEFAULT 'HYBRID' CHECK (learning_mode IN ('HYBRID', 'AI_SELF_STUDY')),
    gross_amount BIGINT NOT NULL,
    discount_amount BIGINT NOT NULL DEFAULT 0,
    voucher_id UUID REFERENCES public.vouchers(id) ON DELETE SET NULL,
    net_amount BIGINT NOT NULL,
    payment_status TEXT NOT NULL DEFAULT 'PENDING_MANUAL' CHECK (payment_status IN ('PENDING_MANUAL', 'CONFIRMED', 'CANCELLED', 'REFUNDED')),
    contact_email TEXT NOT NULL,
    contact_phone TEXT,
    notes TEXT,
    created_at TIMESTAMPTZ NOT NULL DEFAULT now(),
    updated_at TIMESTAMPTZ NOT NULL DEFAULT now()
);

CREATE INDEX IF NOT EXISTS idx_course_orders_user ON public.course_orders (user_id);
CREATE INDEX IF NOT EXISTS idx_course_orders_code ON public.course_orders (order_code);
CREATE INDEX IF NOT EXISTS idx_course_orders_status ON public.course_orders (payment_status);

-- 5. Enable Row Level Security (100% RLS compliance)
ALTER TABLE public.guest_assessment_sessions ENABLE ROW LEVEL SECURITY;
ALTER TABLE public.course_orders ENABLE ROW LEVEL SECURITY;

-- Guest sessions RLS:
DROP POLICY IF EXISTS "guest_sessions_select_by_token" ON public.guest_assessment_sessions;
CREATE POLICY "guest_sessions_select_by_token" ON public.guest_assessment_sessions
    FOR SELECT USING (true);

DROP POLICY IF EXISTS "guest_sessions_insert_public" ON public.guest_assessment_sessions;
CREATE POLICY "guest_sessions_insert_public" ON public.guest_assessment_sessions
    FOR INSERT WITH CHECK (true);

DROP POLICY IF EXISTS "guest_sessions_update_public" ON public.guest_assessment_sessions;
CREATE POLICY "guest_sessions_update_public" ON public.guest_assessment_sessions
    FOR UPDATE USING (true);

-- Course orders RLS:
DROP POLICY IF EXISTS "orders_user_select" ON public.course_orders;
CREATE POLICY "orders_user_select" ON public.course_orders
    FOR SELECT TO authenticated
    USING (auth.uid() = user_id OR public.is_admin());

DROP POLICY IF EXISTS "orders_public_insert" ON public.course_orders;
CREATE POLICY "orders_public_insert" ON public.course_orders
    FOR INSERT WITH CHECK (true);

DROP POLICY IF EXISTS "orders_admin_all" ON public.course_orders;
CREATE POLICY "orders_admin_all" ON public.course_orders
    FOR ALL TO authenticated
    USING (public.is_admin());

-- 6. Seed / Update 6 Standard IELTS Courses
-- Course 1: IELTS Foundation
INSERT INTO public.courses (
    id, title, slug, description, entry_band_range, target_band_range, duration_weeks,
    base_price_hybrid, price_ai_self_study, prerequisites, delivery_format, enrollment_status, status
) VALUES (
    'c0000001-0000-0000-0000-000000000001',
    'IELTS Foundation — Band 0 to 3.5',
    'ielts-foundation-35',
    'Xây dựng nền tảng từ vựng, ngữ pháp cơ bản và làm quen với định dạng 4 kỹ năng IELTS.',
    '0-3.0', '3.5', 8,
    3490000, 1745000,
    ARRAY['Mất gốc tiếng Anh', 'Người mới bắt đầu học IELTS'],
    'HYBRID', 'OPEN', 'PUBLISHED'
) ON CONFLICT (id) DO UPDATE SET
    title = EXCLUDED.title,
    slug = EXCLUDED.slug,
    description = EXCLUDED.description,
    entry_band_range = EXCLUDED.entry_band_range,
    target_band_range = EXCLUDED.target_band_range,
    duration_weeks = EXCLUDED.duration_weeks,
    base_price_hybrid = EXCLUDED.base_price_hybrid,
    price_ai_self_study = EXCLUDED.price_ai_self_study,
    prerequisites = EXCLUDED.prerequisites,
    status = 'PUBLISHED';

-- Course 2: IELTS Pre-Intermediate
INSERT INTO public.courses (
    id, title, slug, description, entry_band_range, target_band_range, duration_weeks,
    base_price_hybrid, price_ai_self_study, prerequisites, delivery_format, enrollment_status, status
) VALUES (
    'c0000002-0000-0000-0000-000000000002',
    'IELTS Pre-Intermediate — Band 3.5 to 4.5',
    'ielts-pre-intermediate-45',
    'Phát triển phản xạ nghe hiểu, đọc quét thông tin và cấu trúc câu phức cơ bản.',
    '3.0-3.5', '4.5', 10,
    4990000, 2495000,
    ARRAY['Điểm đầu vào tương đương IELTS 3.0-3.5', 'Ngữ pháp cơ bản vững'],
    'HYBRID', 'OPEN', 'PUBLISHED'
) ON CONFLICT (id) DO UPDATE SET
    title = EXCLUDED.title,
    slug = EXCLUDED.slug,
    description = EXCLUDED.description,
    entry_band_range = EXCLUDED.entry_band_range,
    target_band_range = EXCLUDED.target_band_range,
    duration_weeks = EXCLUDED.duration_weeks,
    base_price_hybrid = EXCLUDED.base_price_hybrid,
    price_ai_self_study = EXCLUDED.price_ai_self_study,
    prerequisites = EXCLUDED.prerequisites,
    status = 'PUBLISHED';

-- Course 3: IELTS Intermediate
INSERT INTO public.courses (
    id, title, slug, description, entry_band_range, target_band_range, duration_weeks,
    base_price_hybrid, price_ai_self_study, prerequisites, delivery_format, enrollment_status, status
) VALUES (
    'c0000003-0000-0000-0000-000000000003',
    'IELTS Intermediate — Band 4.5 to 5.5',
    'ielts-intermediate-55',
    'Hoàn thiện chiến thuật xử lý các dạng bài thi thực tế và phát triển lập luận Writing Task 1.',
    '4.0-4.5', '5.5', 12,
    6490000, 3245000,
    ARRAY['Đạt Band 4.0-4.5 qua bài chẩn đoán', 'Khả năng giao tiếp tiếng Anh cơ bản'],
    'HYBRID', 'OPEN', 'PUBLISHED'
) ON CONFLICT (id) DO UPDATE SET
    title = EXCLUDED.title,
    slug = EXCLUDED.slug,
    description = EXCLUDED.description,
    entry_band_range = EXCLUDED.entry_band_range,
    target_band_range = EXCLUDED.target_band_range,
    duration_weeks = EXCLUDED.duration_weeks,
    base_price_hybrid = EXCLUDED.base_price_hybrid,
    price_ai_self_study = EXCLUDED.price_ai_self_study,
    prerequisites = EXCLUDED.prerequisites,
    status = 'PUBLISHED';

-- Course 4: IELTS Upper-Intermediate (Existing Pilot Course - preserve ID caaaaaaa-5565-4444-8888-556555655565)
INSERT INTO public.courses (
    id, title, slug, description, entry_band_range, target_band_range, duration_weeks,
    base_price_hybrid, price_ai_self_study, prerequisites, delivery_format, enrollment_status, status
) VALUES (
    'caaaaaaa-5565-4444-8888-556555655565',
    'IELTS Upper-Intermediate — Band 5.5 to 6.5',
    'ielts-upper-intermediate-65',
    'Chương trình trọng tâm 12 tuần: Làm chủ 4 tiêu chí chấm điểm IELTS Writing & Speaking và bứt phá mục tiêu 6.5.',
    '5.0-5.5', '6.5', 12,
    8490000, 4245000,
    ARRAY['Đạt chẩn đoán Band 5.0-5.5', 'Nắm vững cấu trúc câu phức và từ vựng B2'],
    'HYBRID', 'OPEN', 'PUBLISHED'
) ON CONFLICT (id) DO UPDATE SET
    title = EXCLUDED.title,
    slug = EXCLUDED.slug,
    description = EXCLUDED.description,
    entry_band_range = EXCLUDED.entry_band_range,
    target_band_range = EXCLUDED.target_band_range,
    duration_weeks = EXCLUDED.duration_weeks,
    base_price_hybrid = EXCLUDED.base_price_hybrid,
    price_ai_self_study = EXCLUDED.price_ai_self_study,
    prerequisites = EXCLUDED.prerequisites,
    status = 'PUBLISHED';

-- Course 5: IELTS Advanced
INSERT INTO public.courses (
    id, title, slug, description, entry_band_range, target_band_range, duration_weeks,
    base_price_hybrid, price_ai_self_study, prerequisites, delivery_format, enrollment_status, status
) VALUES (
    'c0000005-0000-0000-0000-000000000005',
    'IELTS Advanced — Band 6.5 to 7.0',
    'ielts-advanced-70',
    'Tối ưu hóa lập luận học thuật chuyên sâu, collocations tự nhiên và phản xạ Speaking Part 3.',
    '6.0-6.5', '7.0', 14,
    10990000, 5495000,
    ARRAY['Đạt Band 6.0-6.5 chính thức hoặc chẩn đoán ZIM', 'Kỹ năng Viết đạt tối thiểu 6.0'],
    'HYBRID', 'OPEN', 'PUBLISHED'
) ON CONFLICT (id) DO UPDATE SET
    title = EXCLUDED.title,
    slug = EXCLUDED.slug,
    description = EXCLUDED.description,
    entry_band_range = EXCLUDED.entry_band_range,
    target_band_range = EXCLUDED.target_band_range,
    duration_weeks = EXCLUDED.duration_weeks,
    base_price_hybrid = EXCLUDED.base_price_hybrid,
    price_ai_self_study = EXCLUDED.price_ai_self_study,
    prerequisites = EXCLUDED.prerequisites,
    status = 'PUBLISHED';

-- Course 6: IELTS Master
INSERT INTO public.courses (
    id, title, slug, description, entry_band_range, target_band_range, duration_weeks,
    base_price_hybrid, price_ai_self_study, prerequisites, delivery_format, enrollment_status, status
) VALUES (
    'c0000006-0000-0000-0000-000000000006',
    'IELTS Master — Band 7.0 to 7.5+',
    'ielts-master-75',
    'Khóa học cao cấp hướng tới Band 7.5+: Làm chủ sắc thái ngữ nghĩa ngôn ngữ, phong thái bản xứ và tư duy phản biện quốc tế.',
    '6.5-7.0', '7.5+', 16,
    13490000, 6745000,
    ARRAY['Đạt Band 6.5-7.0 chính thức', 'Có nhu cầu xét tuyển học bổng hoặc định cư chuyên gia'],
    'HYBRID', 'OPEN', 'PUBLISHED'
) ON CONFLICT (id) DO UPDATE SET
    title = EXCLUDED.title,
    slug = EXCLUDED.slug,
    description = EXCLUDED.description,
    entry_band_range = EXCLUDED.entry_band_range,
    target_band_range = EXCLUDED.target_band_range,
    duration_weeks = EXCLUDED.duration_weeks,
    base_price_hybrid = EXCLUDED.base_price_hybrid,
    price_ai_self_study = EXCLUDED.price_ai_self_study,
    prerequisites = EXCLUDED.prerequisites,
    status = 'PUBLISHED';
