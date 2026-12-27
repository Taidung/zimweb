# Mission 10.1 — Supabase RLS & Data Security Deep Audit

## 1. Migration-Verified RLS Policies (`supabase/migrations/`)
- `public.profiles`: `"Users can view their profile"`, `"Users can update their profile"` (`202611220001_zim_learning_foundation.sql` L186–189).
- `public.student_learning_profiles`: `"Student learning profile access/update/insert"` (`202611230002_zim_learning_platform_schema.sql` L520–525).
- `public.class_members`: `"Class members view"`, `"Class members join"`, `"Class members manage"`, `"Class members delete"` (`202611230002_zim_learning_platform_schema.sql` L598–604).

## 2. Privileged Access & Bypass Surface
- **Frontend:** Uses ONLY `NEXT_PUBLIC_SUPABASE_URL` + `NEXT_PUBLIC_SUPABASE_PUBLISHABLE_KEY` (`VERIFIED` — zero service-role key in client bundle).
- **Backend (`render.yaml`):** Uses `SUPABASE_SECRET_KEY` (`sync: false`, Render secret env var only). All Admin/Teacher/Student endpoints enforce `get_optional_current_user` / `CallerIdentity` / `verify_agent_access` (`11/11` tested endpoints return `401` unauthenticated; cross-user/cross-class return `403`).

## 3. Verification Boundary
- Live `pg_policies` inspection on `nyljdgkmmfuthfioyscx` is `BLOCKED — READ-ONLY CONSTRAINT` locally (no service-role key in `.env`). Owner can run `SELECT tablename, policyname, cmd, qual FROM pg_policies WHERE schemaname = 'public';` in Supabase SQL Editor.
