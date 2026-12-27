# ZIM WEB — Owner Handover Guide (Mission 11)

**Mission ID:** `ZIM-WEB-MISSION-11-AUTONOMOUS-DELIVERY`  
**Date:** 2026-11-28 | **Branch:** `main` | **Budget:** `0 VND` | **Production:** NOT DEPLOYED

---

## 1. Architecture & Environments
- **Frontend (Next.js 15 App Router):** Deployed on Vercel Hobby Preview (URL provided in deployment summary).
- **Backend (FastAPI + ChromaDB `1,061` chunks):** Deployed on Render Free (`https://zimweb-oww3.onrender.com`).
- **Database & Auth:** Supabase Cloud (`nyljdgkmmfuthfioyscx`, PostgreSQL 17.12 GA, `61/61` RLS enabled).
- **6 Product AI Agents:** `admission_agent`, `ielts_tutor_agent`, `learning_coach_agent`, `teacher_assistant_agent`, `assessment_agent`, `admin_assistant_agent`.

## 2. Required Environment Variables (Names Only — Zero Secret Values)
- **Frontend (Vercel):** `NEXT_PUBLIC_SUPABASE_URL`, `NEXT_PUBLIC_SUPABASE_PUBLISHABLE_KEY`, `BACKEND_API_URL`, `NEXT_PUBLIC_API_URL`.
- **Backend (Render):** `ENVIRONMENT`, `PAYMENT_MODE`, `SUPABASE_URL`, `SUPABASE_SECRET_KEY`, `GEMINI_API_KEY`, `SMTP_HOST`, `SMTP_PORT`, `SMTP_USER`, `SMTP_PASSWORD`, `SMTP_FROM`.

## 3. Exact Local Commands
- **Run Backend:** `.venv\Scripts\python.exe -m uvicorn services.ai_knowledge.app:app --host 127.0.0.1 --port 8000`
- **Run Frontend:** `cd frontend && npm run dev`
- **Run Backend Tests:** `.venv\Scripts\pytest.exe tests/ai_agent_product_eval/ -q`
- **Run Frontend Tests & Typecheck:** `cd frontend && npx tsc --noEmit && npm run test -- --run`
- **Apply New Cloud Chat Persistence Migration (`GAP-02`):** Run `supabase/migrations/202611280001_agent_chat_persistence.sql` in Supabase SQL Editor (`nyljdgkmmfuthfioyscx`).
- **Run Read-Only Reconciliation (`GAP-01`):** Run `scripts/supabase_readonly_reconciliation.sql` in Supabase SQL Editor.

## 4. Portal Access & Accounts (Zero Passwords in Markdown)
- **Admin (`/portal/admin`):** `admin@zimweb.vn` (manage passwords via Supabase Dashboard → Authentication → Users).
- **Teachers (`/portal/teacher`):** `teacher_a@zimweb.vn` (`IELTS-5565-A`), `teacher_b@zimweb.vn` (`IELTS-5565-B`).
- **Students (`/portal/student`):** `student_a1..a8@zimweb.vn`, `student_b1..b8@zimweb.vn`.

## 5. Known Limitations & Pre-Production Steps
1. Execute `supabase/migrations/202611280001_agent_chat_persistence.sql` in Supabase SQL Editor for durable Cloud chat persistence across Render sleep/redeploy.
2. Execute `scripts/supabase_readonly_reconciliation.sql` to reconcile `teacher_a`'s `class_members` rows (`GAP-01`).
3. Render Free cold-start takes ~15–30s on first API call after idle.
4. Speaking Pronunciation displays `NOT_ASSESSED` until a dedicated acoustic scorer is integrated.
