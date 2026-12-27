# ZIM WEB — SECURITY & AUTHORIZATION SPECIFICATION

**Project:** ZIM WEB  
**Classification:** Internal Technical Security Architecture  
**Date:** 2026-11-23  
**Status:** CANONICAL SECURITY POLICY — AUDITED & VERIFIED  
**Audit Baseline:** Master Engineering Mission ZIM-3R-12W.1  
**Master Audit Reference:** [`RLS_RUNTIME_VERIFICATION_REPORT.md`](file:///D:/quang_nguyen_ptit/zimwweb/RLS_RUNTIME_VERIFICATION_REPORT.md)  

---

## 1. THREAT MODEL & DEFENSE-IN-DEPTH ARCHITECTURE

ZIM WEB implements a three-tier defense-in-depth model:
1. **Tier 1 (Edge & Transport Layer):** HTTPS encryption, CORS restriction, Supabase Auth JWT signature validation.
2. **Tier 2 (Application Service Layer):** FastAPI route dependencies (`get_current_user`, `require_student`, `require_teacher`, `require_admin`).
3. **Tier 3 (Database & Storage Layer):** PostgreSQL Row Level Security (RLS) on 100% of tables (59/59) and storage objects (`storage.objects`), backed by `SECURITY DEFINER` helper functions and trigger guards.

---

## 2. ROLE-BASED ACCESS CONTROL (RBAC) MODEL

| Role | Target Entity | Permitted Operations | Prohibited Operations |
| :--- | :--- | :--- | :--- |
| **`student`** | Self | - Read public curriculum & lessons.<br>- Update own profile & learning goals.<br>- Submit assignment homework.<br>- Read own submissions & teacher feedback.<br>- Access AI Tutor & practice drills. | - Access submissions of other students.<br>- Access classes not enrolled in.<br>- Elevate own role to teacher or admin.<br>- Create assignments or courses. |
| **`teacher`** | Assigned Cohorts | - View enrolled students in assigned classes.<br>- Create & publish assignments for assigned classes.<br>- Review & grade submissions in assigned classes.<br>- Upload lesson resources.<br>- Review AI preliminary assessments & apply overrides. | - Access submissions from unrelated classes.<br>- Assign `admin` role to self or others.<br>- Delete courses or system settings.<br>- Modify platform security policies. |
| **`admin`** | Platform-Wide | - Global read & write across all courses & classes.<br>- Manage user accounts & role assignments.<br>- Ingest knowledge base documents.<br>- View AI telemetry, audit logs, & system settings. | - Expose secret keys or service role keys.<br>- Bypass audit logging for destructive actions. |

---

## 3. ROW LEVEL SECURITY (RLS) MATRIX

- **Total Public Tables:** 59 tables.
- **RLS Enabled:** 59 / 59 tables (100.0% enabled).
- **Total Public Policies:** 107 active policies.

| Table Category | Tables Included | Key Policy Enforced |
| :--- | :--- | :--- |
| **Identity & Access** | `profiles`, `user_roles`, `audit_logs` | Role assignment trigger blocks self-elevation; audit logs immutable. |
| **Student Profiles** | `student_learning_profiles`, `student_profiles` | Student isolated to own record (`owns_student_profile(id)`); teacher views assigned class. |
| **Classes & Timetables** | `classes`, `class_members`, `class_transfer_history` | Students view published classes; enrolled class scoping. |
| **Assignments & Submissions** | `assignments`, `submissions`, `assignment_evaluations` | Student peer isolation: Student B receives 0 results querying Student A submissions. |
| **Pedagogy & Remediation** | `mistake_vault`, `learning_events`, `teacher_interventions` | Student isolated to own errors; teacher intervention requires audited justification. |
| **Scheduling Operations** | `enrollment_reservations`, `class_waitlist_entries` | 15-minute seat reservation holds; conflict isolation. |

---

## 4. STORAGE RUNTIME SECURITY & IMMUTABILITY

The Supabase Storage runtime security model enforces strict data isolation across 4 dedicated buckets and 9 policies in `storage.objects`:

| Bucket Name | Public Read | Upload Policy | Download Policy | Immutability Safeguard |
| :--- | :---: | :--- | :--- | :--- |
| `course-assets` | **Yes** | Teacher / Admin only | Public | Versioned resource files. |
| `student-submissions` | **No** | Student own folder (`{uid}/*`) | Student owner, assigned teacher, admin | **INSERT-only (UPDATE blocked)**. Submissions cannot be retroactively modified. |
| `speaking-audio` | **No** | Student own folder (`{uid}/*`) | Student owner, assigned teacher, admin | **INSERT-only (UPDATE blocked)**. Audio files immutable after upload. |
| `public-avatars` | **Yes** | User own folder (`{uid}/*`) | Public | User profile avatar images. |

---

## 5. PRIVILEGE ESCALATION SAFEGUARDS

### 5.1 Role Assignment Trigger Guard
The `public.user_roles` table is protected by a PostgreSQL `BEFORE INSERT OR UPDATE` trigger `trg_protect_user_roles`:
```sql
CREATE OR REPLACE FUNCTION public.protect_user_roles()
RETURNS trigger LANGUAGE plpgsql SECURITY DEFINER AS $$
BEGIN
  IF NOT public.is_admin() THEN
    RAISE EXCEPTION 'Unauthorized: Only administrators can modify user roles.';
  END IF;
  RETURN NEW;
END;
$$;
```
Verified empirically: Student and teacher attempts to insert or update `role = 'admin'` are rejected with PostgreSQL authorization exceptions.
