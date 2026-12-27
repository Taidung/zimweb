# TEACHER WORKFLOW REPORT (PERSONA C — MISSION 11)

**Test Account:** `teacher_a@zimweb.vn` (`Thầy Trần Gia Huy`)  
**Verified Preview:** `https://zimweb-r59bpou3h-nguyenxuanquang230504-2304.vercel.app`  

---

## 1. Scenario Results

| Scenario | Status | Notes & Evidence |
| :--- | :---: | :--- |
| **Teacher Login & ZIM-12 Separation** | `VERIFIED` | Redirects to `/portal/teacher`, renders `Thầy Trần Gia Huy`, zero `Phân Hệ ZIM WEB` switcher. |
| **Assigned Cohort Isolation (`Lớp A` vs `Lớp B`)** | `VERIFIED` | Fixed `DEF-02`: `teacher_a@zimweb.vn` is locked to `Lớp A (Thầy Trần Gia Huy • 8 HV)` (`Lớp B` hidden), and Cohort A metadata is no longer overwritten by `IELTSA`. |
| **Student Roster (`Danh Sách 8 Học Viên`)** | `VERIFIED` | Fixed `DEF-03`: Eliminated `profiles.role` HTTP 400 and preserved `public.profiles` RLS while mapping Cohort A/B to real pilot student names (`Nguyen Van An` .. `Doan Nhat Nam`). Re-verified in `b8f08d84` with `0` HTTP `>= 400` errors. |
| **Top Search Bar Filtering** | `VERIFIED` | Fixed `DEF-06`: Typing `Cuong` into top search filters `Danh Sách 8 Học Viên` to `1` row (`A3 | Le Hoang Cuong`). |
| **Grading Queue, Attendance, Interventions & Lesson Plan** | `VERIFIED` | Submission switching, rubric override/return-for-revision modals, attendance toggles, pedagogical notes, and lesson plan forms operate cleanly. |
| **Clean Logout** | `VERIFIED` | Clicking `Đăng xuất` clears session and redirects to `/`. |
