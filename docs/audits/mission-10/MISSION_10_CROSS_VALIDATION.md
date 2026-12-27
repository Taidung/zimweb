# Mission 10 — Backward vs. Forward Cross-Validation

1. **Where Backward & Forward Agree (`VERIFIED`):**
   - Public Website, Rule 3.7 backend logic, 6 Product Contracts, distinct `AGENT_UI_PROFILES`, RBAC unauthenticated `401` & cross-user/cross-class `403`, zero secrets in repo.
2. **Where Backward & Forward Diverge (Real Gaps Surfaced):**
   - **Teacher Roster (`M10-GAP-01`):** Backward requirement expects 8 Cohort A students; Forward browser trace on `/portal/teacher` observed only 1 QA row (`Học viên QA1` in `IELTSA`).
   - **Cloud Persistence (`M10-GAP-02`):** Local SQLite satisfies local restart tests, but fails Render/Vercel ephemeral cloud deployment constraints.
   - **Write E2E (`M10-GAP-03`):** 36+ Admin/Teacher/Student APIs exist, but full write+read-back cross-portal E2E has not been executed against an isolated live DB namespace.
