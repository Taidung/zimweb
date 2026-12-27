-- ZIM WEB — Read-Only Supabase Reconciliation Script (Project: nyljdgkmmfuthfioyscx)
-- Safe SELECT-only queries for Supabase SQL Editor (zero mutations).

SELECT 'auth_users' AS entity, COUNT(*) AS total FROM auth.users
UNION ALL SELECT 'profiles', COUNT(*) FROM public.profiles
UNION ALL SELECT 'classes', COUNT(*) FROM public.classes
UNION ALL SELECT 'class_enrollments', COUNT(*) FROM public.class_enrollments
UNION ALL SELECT 'assignments', COUNT(*) FROM public.assignments
UNION ALL SELECT 'submissions', COUNT(*) FROM public.submissions;

-- Check orphan profiles (profiles without auth.users)
SELECT p.id, p.full_name
FROM public.profiles p
LEFT JOIN auth.users u ON u.id = p.id
WHERE u.id IS NULL;

-- Check class capacity compliance (Rule 3.7: max 8 students per class)
SELECT c.id, c.name, COUNT(e.id) AS enrolled_count
FROM public.classes c
LEFT JOIN public.class_enrollments e ON e.class_id = c.id
GROUP BY c.id, c.name
ORDER BY enrolled_count DESC;
