# CONTROLLED PILOT READINESS MATRIX (MISSION 13 — PART 7 & 8)

**Preview Release Candidate:** `https://zimweb-pdipmf880-nguyenxuanquang230504-2304.vercel.app` (`dpl_Ev1FruGaJxuLwfju5r1Qas6BBZc4`)  
**Overall Verdict:** **`RELEASE CANDIDATE VERIFIED`** *(0 VND Controlled Pilot — Production Deployment & Commercial Onboarding Remain `BLOCKED`)*

| Journey / Control | Runtime Environment | Status | Notes |
| :--- | :--- | :---: | :--- |
| **Guest: Homepage, Catalog, AI Consultation, Registration** | Deployed Vercel Preview (`dpl_Ev1FruGaJxuLwfju5r1Qas6BBZc4`) | `VERIFIED` | `9/9` browser scenarios + `46/46` Playwright+axe (`320px`–`1440px`) |
| **Student: Auth, Orders, Placement, 4-Skill Portal** | Deployed Preview + Supabase Cloud | `VERIFIED` | `e2e/portals.spec.ts` + Mission 11 real browser retest |
| **Teacher: Class A Roster, Search, ZIM-12 Separation** | Deployed Preview + Supabase Cloud | `VERIFIED` | `teacher_a@zimweb.vn` locked to `Lớp A`; real student names & search verified |
| **Admin: 19 Tabs, Zero HTTP 400, Portal Isolation** | Deployed Preview + Supabase Cloud | `VERIFIED` | `0` HTTP `>= 400` errors; `403` on `/portal/teacher` & `/portal/student` |
| **Full Backend + FastAPI + RAG + Guard** | Local Python `pytest` + Supabase Cloud | `VERIFIED` | **219/219 passed** (`274.94s`, Exit `0`) |
| **Live Bank QR Settlement (`ENV-01`)** | Sandbox only | `BLOCKED` | Intentionally disabled under 0 VND policy |
| **Public Production Deploy (`vercel --prod`)** | Blocked by policy | `BLOCKED` | Requires PO approval & hosting plan review |
