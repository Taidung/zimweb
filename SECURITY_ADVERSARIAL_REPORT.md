# SECURITY & ADVERSARIAL QA REPORT (PERSONA E — MISSION 11)

**Verified Preview:** `https://zimweb-r59bpou3h-nguyenxuanquang230504-2304.vercel.app`  

---

## 1. Adversarial & Authorization Checks

| Check | Outcome | Evidence |
| :--- | :---: | :--- |
| **Unauthenticated Portal Access (`/portal/student`, `/teacher`, `/admin`)** | `VERIFIED` | Fixed `DEF-01` (`AuthGuard` component-boundary isolation). Re-verified on `dpl_E5FLVisJLvus827TNkW8oHw9SpTj`: fresh-tab audit recorded **0/29 Supabase REST/API queries** before login barrier. |
| **Cross-Role 403 Isolation (Student <-> Teacher <-> Admin)** | `VERIFIED` | Playwright `e2e/portals.spec.ts` + live browser checks confirm `403 Forbidden` across all unauthorized role/portal combinations; `teacher_a@zimweb.vn` locked to `Lớp A`. |
| **XSS Injection (`<script>alert(1)</script><img src=x onerror=alert(2)>`)** | `VERIFIED` | Escaped safely in AI Consultation Modal (`&lt;script&gt;...`) and `/placement` (`dialogTriggered: null`). |
| **Placement XSS / Empty Writing Score Hardening** | `VERIFIED` | Fixed `DEF-05`: `<script>alert(1)</script>` + `0/2` Listening + `0/2` Reading now yields `Overall Band 0`, `Writing 0`, `Listening 0`, `Reading 0` (`b8f08d84` re-verified). |
| **Double-Submit & Empty Auth Forms (`/auth/login`)** | `VERIFIED` | Empty blocked by required fields; double-click sends only 1 `POST /auth/v1/token` and disables button. |
| **Secret Hygiene (`gitleaks`)** | `VERIFIED` | `gitleaks git --redact --no-banner`: **0 leaks** across 18 commits. |
| **Supabase `profiles` RLS Integrity** | `VERIFIED` | Confirmed live `pg_policies` on `public.profiles`: `SELECT` restricted to `((id = auth.uid()) OR is_admin())`. Zero RLS weakening performed. |
