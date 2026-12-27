# STUDENT JOURNEY REPORT (PERSONA B — MISSION 11)

**Test Account:** `student_a1@zimweb.vn` (Synthetic Pilot Student A1 — `Nguyen Van An`)  
**Verified Preview:** `https://zimweb-r59bpou3h-nguyenxuanquang230504-2304.vercel.app`  

---

## 1. Scenario Results

| Scenario | Status | Notes & Evidence |
| :--- | :---: | :--- |
| **Login & Student Dashboard (`/auth/login`, `/portal/student`)** | `VERIFIED` | Redirects to `/portal/student`, displays `Nguyen Van An`, 4-skill cards, ZIM-12 separation (`PostgreSQL 17.12` & Teacher/Admin switchers hidden). Fixed HTTP 400 `profiles.role` error (`DEF-03`). |
| **Four IELTS Skills & AI Tutor (`/lessons/*`, `Phòng Học AI Cá Nhân Hóa`)** | `VERIFIED` | Lesson 1 quiz (`3/3`), Speaking mic consent barrier (`Tôi Đồng Ý Cấp Quyền Microphone`), and Writing AI Tutor evaluation work end-to-end. |
| **Placement Test (`/placement`, `/placement/results`)** | `VERIFIED` | Unrecorded mic strictly stays `NOT_ASSESSED`. Fixed invalid email validation + empty/XSS-only Writing returning `0` instead of Band 4.5–5.0 (`b8f08d84` re-verified). Note: Listening uses text stimulus (`ENVIRONMENT BLOCKER` for audio MP3). |
| **Course Selection, Voucher & Orders (`/courses/[slug]`, `Đơn Hàng & Thanh Toán`)** | `VERIFIED` | `WELCOME10` 10% calculation & order creation (`ZIM-*`) verified. Real bank QR settlement `BLOCKED` by 0 VND policy. |
| **Logout & Session Clearance** | `VERIFIED` | Clean logout redirects to `/` and `/portal/student` displays `Yêu cầu đăng nhập` with zero pre-auth REST queries. |
