# CONSULTATION RUNTIME TRACE (MISSION 12)

## End-to-End Request Trace on Vercel Preview (`0 VND` Hobby)

1. **Frontend Component:** [`frontend/src/components/AIConsultationModal.tsx`](file:///D:/quang_nguyen_ptit/zimwweb/frontend/src/components/AIConsultationModal.tsx) -> `sendQuery()` posts `{ message: query }` via `apiClient.post("/api/v1/consultation/chat", ...)`.
2. **API Endpoint:** `POST https://<preview-domain>/api/v1/consultation/chat`.
3. **Next.js Route Handler:** [`frontend/src/app/api/v1/[...path]/route.ts`](file:///D:/quang_nguyen_ptit/zimwweb/frontend/src/app/api/v1/%5B...path%5D/route.ts) checks `process.env.BACKEND_API_URL`.
   - **On Vercel Preview:** `BACKEND_API_URL` is unset (no paid VPS hosting under 0 VND constraint) -> executes `handleFallback()` in `route.ts`.
   - **On Local Full-Stack:** `BACKEND_API_URL` proxies to FastAPI [`services/ai_knowledge/consultation_service.py`](file:///D:/quang_nguyen_ptit/zimwweb/services/ai_knowledge/consultation_service.py) `process_consultation_message()`.
4. **Course Catalog Source:**
   - `route.ts`: `fetchCanonicalCourses()` queries live Supabase `courses` table via `@supabase/supabase-js` with canonical 6-course fallback.
   - `consultation_service.py`: `business_ops_service.list_courses()` queries live Supabase `courses` table with canonical 6-course fallback.
5. **Response Serialization & UI Rendering:** JSON `{ intent, reply, status, cited_sources, confidence, latency_ms }` rendered in `AIConsultationModal.tsx` with source citation pills and abstention status badges.
