# ZIM WEB — PROJECT ACCEPTANCE MATRIX (20-DOMAIN ROADMAP)

| # | Domain | Current Status | Verification Evidence |
| :-: | :--- | :--- | :--- |
| 1 | Product Requirements | `VERIFIED` | `PRODUCT_REQUIREMENTS.md`, `BUSINESS_WORKFLOWS.md` |
| 2 | Public Website (Light/Dark + Responsive) | `VERIFIED` | `Hero.tsx`, `Header.tsx`, `globals.css`, `36/36` Vitest, Chromium QA (`1282×720`, `1440×900`, `390×844`) |
| 3 | Student Portal | `VERIFIED` | `portalModularization.test.tsx`, `TSK-120D` / `TSK-121` |
| 4 | Teacher Portal | `VERIFIED` | `TSK-120D` / `TSK-121`, teacher-controlled grade isolation |
| 5 | Admin Portal | `VERIFIED` | `TSK-120D` / `TSK-121` |
| 6 | Authentication & Authorization | `VERIFIED` | Supabase JWT + RBAC + 61/61 RLS |
| 7 | Course & Class Management | `VERIFIED` | 6 IELTS levels, capacity 8/8 (`IELTS-5565-A/B`), `TSK-121` |
| 8 | Placement Test | `VERIFIED` | 30-min 4-skill diagnostic `/placement` + `/placement/results` |
| 9 | AI Agents (6 Agents, 30 Skills) | `VERIFIED` | Live Render `https://zimweb-oww3.onrender.com`, `TSK-124.2` |
| 10 | IELTS Knowledge & Hybrid RAG | `VERIFIED` | `1,061` chunks (`384d`), `rag_ready: true`, `TSK-124.1/124.2` |
| 11 | Learning Progress | `VERIFIED` | Honest empty state on homepage + real student portal tracking |
| 12 | Assessment | `VERIFIED` | Rubric-based evaluation + honest Speaking Pronunciation note |
| 13 | Payment State Machine | `VERIFIED` | `TSK-121` verified confirmation gate (no auto-confirm from screenshot) |
| 14 | Notifications & Email | `PARTIALLY VERIFIED` | SMTP/Gmail credential rotation & live email delivery check |
| 15 | Database & Security | `VERIFIED` | Supabase `nyljdgkmmfuthfioyscx`, 61/61 RLS, Gitleaks `0` leaks |
| 16 | Responsive & Accessibility | `VERIFIED` | `0` horizontal overflow (`390×844`..`1440×900`), keyboard & `prefers-reduced-motion` |
| 17 | Integration & Deployment (Preview) | `VERIFIED` | Render Free + Vercel Preview (`X-ZIM-Gateway-Mode: proxy`) |
| 18 | Performance & Reliability | `PARTIALLY VERIFIED` | Next.js `20/20` static build; Render Free cold-start latency noted |
| 19 | Full E2E Acceptance | `PARTIALLY VERIFIED` | Pending commit/push of latest UI/UX + Dark Mode + Governance changes & final Preview E2E |
| 20 | Documentation & Handover | `VERIFIED` | `MASTER_AGENT_GOVERNANCE.md`, `AGENT_ROSTER.md`, `USER_INTENT_PROTOCOL.md`, `PROJECT_STATE.json` |
