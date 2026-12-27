# Mission 10.1 — Cross-Portal E2E Workflow Evidence (9 Workflows)

| # | Workflow | UI | API | Auth/RBAC | Business Logic | DB Write / Read-Back | Browser E2E | Verdict |
| :---: | :--- | :---: | :---: | :---: | :---: | :---: | :---: | :---: |
| 1 | Guest → Register → Email Verification | `VERIFIED` | `VERIFIED` | `VERIFIED` | `VERIFIED` | `BLOCKED` | `BLOCKED` | `IMPLEMENTED_NOT_VERIFIED` |
| 2 | Placement Test (30m 4-skill) | `VERIFIED` | `VERIFIED` | `VERIFIED` | `VERIFIED` | `BLOCKED` | `BLOCKED` | `IMPLEMENTED_NOT_VERIFIED` |
| 3 | Course → Voucher → Payment → Activation | `VERIFIED` | `VERIFIED` | `VERIFIED` | `VERIFIED` | `BLOCKED` | `BLOCKED` | `IMPLEMENTED_NOT_VERIFIED` |
| 4 | Student → Class Enrollment (Rule 3.7, max 8) | `VERIFIED` | `VERIFIED` | `VERIFIED` | `VERIFIED` | `BLOCKED` | `BLOCKED` | `IMPLEMENTED_NOT_VERIFIED` |
| 5 | Admin → Class/Teacher/Schedule Management | `VERIFIED` | `VERIFIED` | `VERIFIED` | `VERIFIED` | `BLOCKED` | `BLOCKED` | `IMPLEMENTED_NOT_VERIFIED` |
| 6 | Admin → Payment/Voucher Management | `VERIFIED` | `VERIFIED` | `VERIFIED` | `VERIFIED` | `BLOCKED` | `BLOCKED` | `IMPLEMENTED_NOT_VERIFIED` |
| 7 | Teacher → Lesson/Homework/Grading/Feedback | `VERIFIED` | `VERIFIED` | `VERIFIED` | `VERIFIED` | `BLOCKED` | `BLOCKED` | `IMPLEMENTED_NOT_VERIFIED` |
| 8 | Student → Learning/Submission/Speaking | `VERIFIED` | `VERIFIED` | `VERIFIED` | `VERIFIED` | `BLOCKED` | `PARTIAL` (headless Speaking PASS) | `PARTIAL` |
| 9 | Student/Teacher/Admin → 6 AI Agents → Persistence | `VERIFIED` | `VERIFIED` | `VERIFIED` | `VERIFIED` | `VERIFIED` (local SQLite) / `BLOCKED` (cloud) | `VERIFIED` (local) | `PARTIAL` |
