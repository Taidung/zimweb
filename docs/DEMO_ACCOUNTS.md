# ZIM WEB — FICTIONAL DEMO ACCOUNT DIRECTORY
**Project:** ZIM WEB — AI-Personalized IELTS Learning Platform  
**Environment:** Development & QA Only (Disabled in Production)  
**Security Notice:** All identities in this file are entirely fictional Vietnamese sample profiles created for testing and demonstration. No real personal information is used. Real service role secrets are never committed.  
**Standard Development Passwords:** Controlled via local environment variables (`DEMO_STUDENT_PASSWORD`, `DEMO_TEACHER_PASSWORD`, `DEMO_ADMIN_PASSWORD`).

---

## 1. DEMO CREDENTIAL MATRIX

### 1.1 Admin / Quản trị
The platform administrator oversees course management, class timetables, and teacher/student allocations.

| Role | Display Name | Email | Password | Access Workspace |
| :--- | :--- | :--- | :--- | :--- |
| **Quản trị** | Quản trị viên (Ban Quản trị ZIM WEB) | `admin@zimweb.vn` | `<DEMO_ADMIN_PASSWORD>` | `/portal/admin` |
| *Legacy Alias* | ZIM Platform Admin | `test_admin@zim.vn` | `<DEMO_ADMIN_PASSWORD>` | `/portal/admin` |

---

### 1.2 Giảng viên (Teachers)
Assigned to specific class cohorts to review student progress, mark writing essays, conduct speaking interviews, and evaluate attendance.

| Role | Display Name | Email | Assigned Class | Password | Access Workspace |
| :--- | :--- | :--- | :--- | :--- | :--- |
| **Giảng viên** | Thầy Trần Gia Huy | `teacher_a@zimweb.vn` | Class A (`IELTS-5565-A`, T2-4-6 19:00–21:00) | `<DEMO_TEACHER_PASSWORD>` | `/portal/teacher` |
| **Giảng viên** | Cô Nguyễn Thu Trang | `teacher_b@zimweb.vn` | Class B (`IELTS-5565-B`, T3-5-CN 19:00–21:00) | `<DEMO_TEACHER_PASSWORD>` | `/portal/teacher` |

*Legacy aliases `test_teacher_a@zim.vn` and `test_teacher_b@zim.vn` remain synchronized for test suite backward compatibility.*

---

### 1.3 Học viên (16 Fictional Students)
16 realistic Vietnamese fictional student identities with complete 12-week longitudinal study history, diagnostic assessments, mistake vaults, and attendance records.

#### Class A (Cohort A — 8 Học viên)
*Lịch học: Thứ Hai, Thứ Tư, Thứ Sáu (19:00 – 21:00)*

| # | Display Name | Email | Band Điểm | Password | Lớp |
| :--- | :--- | :--- | :--- | :--- | :--- |
| 1 | **Nguyễn Minh Anh** | `student_a1@zimweb.vn` | 5.0 → 6.5 | `<DEMO_STUDENT_PASSWORD>` | Class A |
| 2 | **Trần Đức Minh** | `student_a2@zimweb.vn` | 5.5 → 6.5 | `<DEMO_STUDENT_PASSWORD>` | Class A |
| 3 | **Lê Khánh Linh** | `student_a3@zimweb.vn` | 5.0 → 6.5 | `<DEMO_STUDENT_PASSWORD>` | Class A |
| 4 | **Phạm Gia Bảo** | `student_a4@zimweb.vn` | 5.5 → 6.5 | `<DEMO_STUDENT_PASSWORD>` | Class A |
| 5 | **Đặng Quốc Tuấn** | `student_a5@zimweb.vn` | 5.5 → 6.5 | `<DEMO_STUDENT_PASSWORD>` | Class A |
| 6 | **Vũ Mai Phương** | `student_a6@zimweb.vn` | 5.0 → 6.5 | `<DEMO_STUDENT_PASSWORD>` | Class A |
| 7 | **Bùi Minh Khôi** | `student_a7@zimweb.vn` | 5.5 → 6.5 | `<DEMO_STUDENT_PASSWORD>` | Class A |
| 8 | **Đỗ Hoàng Yến** | `student_a8@zimweb.vn` | 5.0 → 6.5 | `<DEMO_STUDENT_PASSWORD>` | Class A |

#### Class B (Cohort B — 8 Học viên)
*Lịch học: Thứ Ba, Thứ Năm, Chủ Nhật (19:00 – 21:00)*

| # | Display Name | Email | Band Điểm | Password | Lớp |
| :--- | :--- | :--- | :--- | :--- | :--- |
| 9 | **Hoàng Ngọc Hà** | `student_b1@zimweb.vn` | 5.5 → 6.5 | `<DEMO_STUDENT_PASSWORD>` | Class B |
| 10 | **Vũ Quang Huy** | `student_b2@zimweb.vn` | 5.0 → 6.5 | `<DEMO_STUDENT_PASSWORD>` | Class B |
| 11 | **Đỗ Phương Thảo** | `student_b3@zimweb.vn` | 5.5 → 6.5 | `<DEMO_STUDENT_PASSWORD>` | Class B |
| 12 | **Bùi Thành Nam** | `student_b4@zimweb.vn` | 5.0 → 6.5 | `<DEMO_STUDENT_PASSWORD>` | Class B |
| 13 | **Phan Nhật Minh** | `student_b5@zimweb.vn` | 5.5 → 6.5 | `<DEMO_STUDENT_PASSWORD>` | Class B |
| 14 | **Cao Thùy Dương** | `student_b6@zimweb.vn` | 5.0 → 6.5 | `<DEMO_STUDENT_PASSWORD>` | Class B |
| 15 | **Trịnh Bảo Ngọc** | `student_b7@zimweb.vn` | 5.5 → 6.5 | `<DEMO_STUDENT_PASSWORD>` | Class B |
| 16 | **Dương Tuấn Kiệt** | `student_b8@zimweb.vn` | 5.5 → 6.5 | `<DEMO_STUDENT_PASSWORD>` | Class B |

---

## 2. SEEDING & CREDENTIAL RETRIEVAL PROCEDURES

### 2.1 How to Run the Seed Script
The seed script is safe, idempotent, and maintains all database relations:

```bash
# In the repository root:
python scripts/seed_demo_accounts.py
```

### 2.2 How to Reset Demo Credentials
If any demo account password is changed or needs to be refreshed:
1. Ensure `.env.local` contains valid `SUPABASE_SERVICE_ROLE_KEY`.
2. Run `python scripts/seed_demo_accounts.py`.
3. The script will reset all demo passwords to their standard development defaults (`<DEMO_STUDENT_PASSWORD>`, `<DEMO_TEACHER_PASSWORD>`, `<DEMO_ADMIN_PASSWORD>`).

### 2.3 Production Safeguards
The seed mechanism includes strict environment guards:
```python
if os.getenv("ENVIRONMENT") == "production" or os.getenv("NODE_ENV") == "production":
    raise SystemExit("Demo seeding is strictly disabled in Production.")
```
In production, the demo account quick-fill selector on `/auth/login` is automatically hidden.
