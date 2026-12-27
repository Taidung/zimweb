# ROLE & PERMISSION AUDIT REPORT (MISSION 10)

**Verification Date:** 2026-11-25  
**Scope:** Unauthenticated Guest, Student, Teacher, Admin RBAC & ZIM-12 Separation  

---

## 1. Portal Isolation Matrix (Live Preview Playwright Verified)

| Authenticated Role | `/portal/student` | `/portal/teacher` | `/portal/admin` | Evidence | Status |
| :--- | :---: | :---: | :---: | :--- | :--- |
| **Student** | `200 OK` (Allowed + `Đơn Hàng`) | `403 Forbidden` | `403 Forbidden` | `e2e/portals.spec.ts` | `VERIFIED` |
| **Teacher** | `403 Forbidden` | `200 OK` (`Thầy Trần Gia Huy`) | `403 Forbidden` | `e2e/portals.spec.ts` | `VERIFIED` |
| **Admin** | `403 Forbidden` | `403 Forbidden` | `200 OK` (`Đối Soát Thanh Toán QR`, `Xác Minh Email & SMTP`) | `e2e/portals.spec.ts` | `VERIFIED` |

---

## 2. Security & Domain Separation Findings

1. **ZIM-12 Teacher/AI Separation (`VERIFIED`):**
   - Teacher portal renders without combined role switcher (`Phân Hệ ZIM WEB` absent in `e2e/portals.spec.ts`).
   - Backend separation rules verified in `tests/test_mission_12_teacher_ai_separation.py` (included in the 37-test focused pass and 214-test full pass).
2. **Public Header Isolation (`VERIFIED`):**
   - Unauthenticated header in `e2e/smoke.spec.ts` does not expose Student Portal or Teacher Portal links.
3. **Backend Auth & RBAC (`VERIFIED`):**
   - `tests/test_mission_10_auth_and_security.py` and `tests/test_pilot_e2e_scenarios.py` passed with `0` failures in the `37 passed` focused suite and `214 passed` full suite.
4. **Secret Hygiene (`VERIFIED`):**
   - `gitleaks git --redact --no-banner` scanned 17 commits and reported `no leaks found` (Exit `0`).
