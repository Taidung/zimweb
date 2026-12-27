# 02 — ADMIN CRUD COMPLETION MATRIX

| Module Admin | UI | API | Business Logic | Persistence | Authorization (`require_admin`) | Read-Back | Trạng thái |
| :--- | :---: | :---: | :---: | :---: | :---: | :---: | :---: |
| **Students CRUD** | ✅ | ✅ | ✅ | ✅ (`profiles` + `student_learning_profiles`) | ✅ (`403` non-admin) | ✅ (`test_02` M14) | `VERIFIED` (Local) |
| **Teachers CRUD** | ✅ | ✅ | ✅ | ✅ (`profiles.bio`) / ⚠️ `ielts_overall` in-mem | ✅ (`403` non-admin) | ✅ (`test_03` M14) | `PARTIALLY_VERIFIED` |
| **Courses & Lessons** | ✅ | ✅ | ✅ | ✅ | ✅ | ✅ (`data-service.ts` aligned M13) | `PARTIALLY_VERIFIED` |
| **Classes & Schedule (Rule 3.7)** | ✅ | ✅ | ✅ | ✅ (`max_students <= 8`, 4 skills) | ✅ | ✅ (`44/44` M13) | `VERIFIED` (Local) |
| **Enrollments & Transfers** | ✅ | ✅ | ✅ | ✅ (`CLASS_ENROLLMENT_LOCK`) | ✅ | ✅ (`21/21` scheduling) | `VERIFIED` (Local) |
| **Orders, Payments & Activation** | ✅ | ✅ | ✅ | ✅ (`ActivationService` SHA-256) | ✅ | ✅ (`15/15` activation) | `PARTIALLY_VERIFIED` |
| **Vouchers (`WELCOME10`)** | ✅ | ✅ | ✅ | ✅ (`VOUCHER_REDEMPTION_LOCK`) | ✅ | ✅ (`test_121_03`) | `VERIFIED` (Local) |
| **Question Bank & Audit Logs** | ✅ | ✅ | ✅ | ✅ | ✅ | ✅ (`data-service.ts` aligned M13) | `PARTIALLY_VERIFIED` |
