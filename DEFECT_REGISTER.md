# DEFECT REGISTER (MISSION 11)

| ID | Persona | Route | Severity | Classification | Status | Summary |
| :--- | :--- | :--- | :---: | :--- | :---: | :--- |
| **DEF-01** | E (Adversarial) | `/portal/*` | High (P0) | `VERIFIED DEFECT` | **FIXED & RETESTED** | Portal `useEffect` fired Supabase REST queries before `AuthGuard` resolved (`0/29` queries post-fix). |
| **DEF-02** | C (Teacher) | `/portal/teacher` | High (P0) | `VERIFIED DEFECT` | **FIXED & RETESTED** | Teacher A could switch into Teacher B's `Lớp B` & `IELTSA` overwrote Cohort A metadata. |
| **DEF-03** | B, C, D, E | `/portal/*` | High (P1) | `VERIFIED DEFECT` | **FIXED & RETESTED** | `data-service.ts` queried non-existent `profiles.role` & `courses.code` (HTTP 400); Teacher roster showed `Học viên A1..A8`. |
| **DEF-04** | A, B | `/courses/[slug]` | High (P1) | `VERIFIED DEFECT` | **FIXED & RETESTED** | Initial `0 đ` flash & async race when toggling Hybrid vs AI Self-Study or typing voucher. |
| **DEF-05** | B, E | `/placement` | High (P1) | `VERIFIED DEFECT` | **FIXED & RETESTED** | Accepted invalid email & awarded Band 4.5–5.0 to `<script>alert(1)</script>` / empty Writing (`0` post-fix). |
| **DEF-06** | C (Teacher) | `/portal/teacher` | Medium (P2) | `VERIFIED DEFECT` | **FIXED & RETESTED** | Top search bar did not filter `Danh Sách 8 Học Viên`. |
| **DEF-07** | E, F | AI Modal | Medium (P2) | `VERIFIED DEFECT` | **FIXED & RETESTED** | Missing `maxLength` & word-wrap caused 2000-char horizontal overflow; chips clipped by scrollbar. |
| **DEF-08** | A, F | `/` (Mobile) | Medium (P3) | `VERIFIED DEFECT` | **FIXED & RETESTED** | Floating `"Tư vấn lộ trình"` pill overlapped `"Về đầu trang ↑"` at `390x844`. |
| **DEF-09** | A, F | `/auth/register` | Medium (P3) | `VERIFIED DEFECT` | **FIXED & RETESTED** | `#terms` & `#privacy` were dead hash links -> replaced with legal modal dialogs. |
| **DEF-10** | E | `/non-existent-page-xyz` | Low (P3) | `UX IMPROVEMENT` | **FIXED & RETESTED** | Bare Next.js default 404 -> replaced with branded `not-found.tsx`. |
| **ENV-01** | B, D | `/portal/admin` | High | `EXTERNAL SERVICE BLOCKER` | **OPEN (0 VND)** | Live Techcombank/SePay/Casso merchant credentials intentionally unconfigured. |
| **ENV-02** | B | `/placement` | Medium | `ENVIRONMENT BLOCKER` | **OPEN (Asset)** | Listening placement section renders text transcript without MP3 audio asset. |
| **ENV-03** | D | `/portal/admin` | Medium | `ENVIRONMENT BLOCKER` | **OPEN (0 VND)** | `BACKEND_API_URL` unset on Preview; Admin SMTP user list requires Service Role / FastAPI host. |
| **M12-DEF-01** | A, F | `/api/v1/consultation/chat` | High (P1) | `VERIFIED DEFECT` | **FIXED & RETESTED** | Preview Edge fallback & `consultation_service.py` returned 6-module/Placement boilerplate for all course discovery/comparison/band queries instead of real catalog data. |
| **M12-DEF-02** | A, E, F | `AIConsultationModal.tsx` | Medium (P2) | `VERIFIED DEFECT` | **FIXED & RETESTED** | Chat stream & input flex row lacked `min-w-0` / `overflow-x-hidden` / `break-words` on citations, risking overflow at `320px`–`390px` viewports. |
| **M13-DEF-01** | A, B | `/api/v1/consultation/chat` | High (P1) | `VERIFIED DEFECT` | **FIXED & RETESTED** | Band 4.0 query falsely recommended Foundation (`0-3.0`) & Pre-Intermediate (`3.0-3.5`); replaced with Structured Course Eligibility Engine + skill breakdown check in `route.ts` & `consultation_service.py` (`zimweb-4heh0653c`). |
