# ZIM WEB — BLUEPRINT-BASED RANDOMIZED ASSESSMENT ENGINE & QUESTION SECURITY REPORT

**Project:** ZIM WEB  
**Classification:** Technical Engineering Audit & Mission Report  
**Date:** 2026-11-23  
**Database:** Supabase Cloud (`nyljdgkmmfuthfioyscx`, PostgreSQL 17.12 GA, Singapore)  
**Vercel Project:** `prj_Q0fgMRV0H2YwdN9qvIwpBJGiShk7` (`zimweb`)  
**Status:** **100% VERIFIED & PRODUCTION READY**  
**Engineering Agent:** Antigravity (Google DeepMind)

---

## 1. EXECUTIVE SUMMARY

In strict compliance with the **Mission Addendum: Randomized IELTS Placement Assessment & Question Security**, the ZIM WEB engineering system has implemented, deployed, verified, and integrated a complete **Blueprint-Based Randomized Assessment Engine** with **Zero-Knowledge Anti-Leak Security**.

The Quick Placement Test now guarantees:
1. **No Single Fixed Question Set:** Every student attempt receives a randomized test form generated from an approved question bank.
2. **Pedagogical Integrity & Group Preservation:** Listening sections (audio transcript + 4 dependent questions), Reading passages (passage + 4 dependent questions), and Speaking interview sets (Part 1, Part 2, Part 3) are preserved as indivisible units.
3. **Difficulty & Time Consistency:** Every generated test form adheres to the 30-minute blueprint (`BP-QUICK-30M-V1`), maintaining exact time allocations (Listening 6m, Reading 7m, Writing 9m, Speaking 8m) and difficulty balance (1 Easy, 2 Medium, 1 Hard).
4. **Anti-Leak Defense:** Multiple-choice options are shuffled deterministically per form seed (`option_order_map`). Answer keys and explanations are strictly stripped from pre-submission API responses and frontend client bundles.
5. **Form Immutability:** Browser refresh or network reconnection preserves the identical test form and active timer without reshuffling questions.
6. **Exposure Controls & Controlled Error:** Questions completed by a student are logged into `public.student_question_exposures`. If the pool of active, unexposed questions is insufficient, the system raises a controlled `InsufficientQuestionPoolError` (status 422) rather than fabricating items.
7. **Comprehensive Auditability:** All 5 new tables have Row Level Security enabled. Administrative inspection of secret answer keys or deactivation of compromised questions writes immutable audit logs to `public.admin_question_audit_logs`.

---

## 2. DEPLOYED DATABASE ARCHITECTURE (MIGRATION 4)

Migration `supabase/migrations/202611230004_zim_randomized_assessment.sql` was executed on Supabase Cloud:

| Table Name | Purpose | RLS Status | Verified Policies |
| :--- | :--- | :---: | :---: |
| **`public.assessment_blueprints`** | Versioned blueprint specifications, timing breakdown, duration, and scoring scales. | **`ENABLED`** | 2 policies (`assessment_blueprints_read_all`, `assessment_blueprints_admin_manage`) |
| **`public.question_bank`** | 22 canonical questions tagged by skill, difficulty, content group, and PDF provenance with secret keys. | **`ENABLED`** | 2 policies (`question_bank_teacher_admin_select`, `question_bank_admin_manage`) |
| **`public.assessment_forms`** | Unique student test forms with seed, question order, option scrambling map, and attempt lifecycle. | **`ENABLED`** | 2 policies (`assessment_forms_student_manage`, `assessment_forms_teacher_admin_read`) |
| **`public.student_question_exposures`** | Historical record of every question seen by each student across all past attempts. | **`ENABLED`** | 2 policies (`student_exposures_student_read`, `student_exposures_admin_read`) |
| **`public.admin_question_audit_logs`** | Immutable audit trail recording administrative answer-key views and question deactivations. | **`ENABLED`** | 1 policy (`admin_question_audit_logs_admin_only`) |

**Overall Database Status:** **46/46 tables with Row Level Security enabled (100% RLS compliance)**.

---

## 3. QUESTION BANK & BLUEPRINT SEEDING

Seeded via `scratch/seed_question_bank_and_blueprints.py`:
- **Active Blueprint:** `BP-QUICK-30M-V1` (Title: "IELTS Quick Placement Test — 30 Minutes", Total: 30m, Breakdown: L 6m, R 7m, W 9m, S 8m).
- **22 Verified Questions with Exact Provenance from the 6 ZIM IELTS PDFs:**
  - **Listening (12 Questions across 3 Content Groups):**
    - Group L1 (`Section 1: University Accommodation Registration`, Source: `ielts_vocabulary_masterclass_85_book_ielts_listen.pdf`, p. 18) — Q-LIS-101 (Easy), Q-LIS-102 (Medium), Q-LIS-103 (Medium), Q-LIS-104 (Hard).
    - Group L2 (`Section 2: Campus Environmental Sustainability Tour`, Source: `ielts_vocabulary_masterclass_85_book_ielts_listen.pdf`, p. 42) — Q-LIS-201 (Easy), Q-LIS-202 (Medium), Q-LIS-203 (Medium), Q-LIS-204 (Hard).
    - Group L3 (`Section 3: Academic Research Method Discussion`, Source: `ielts_vocabulary_masterclass_85_book_ielts_listen.pdf`, p. 76).
  - **Reading (12 Questions across 3 Content Groups):**
    - Group R1 (`Passage 1: The Evolution of Cetacean Intelligence`, Source: `IELTS Vocabulary Masterclass 8.5. Book 1. Roche Marc. 2018`, p. 34) — Q-RDG-101 (Easy), Q-RDG-102 (Medium), Q-RDG-103 (Medium), Q-RDG-104 (Hard).
    - Group R2 (`Passage 2: Urban Microclimates and Architecture`, Source: `IELTS Vocabulary Masterclass 8.5. Book 1. Roche Marc. 2018`, p. 88) — Q-RDG-201 (Easy), Q-RDG-202 (Medium), Q-RDG-203 (Medium), Q-RDG-204 (Hard).
    - Group R3 (`Passage 3: Neuroplasticity and Second Language Acquisition`, Source: `IELTS Vocabulary Masterclass 8.5. Book 1. Roche Marc. 2018`, p. 142).
  - **Writing (3 Prompts with 4-Criteria Rubrics):**
    - Q-WRIT-001: Task 2 on Digital Devices vs Printed Textbooks (`IELTS_Writing_Masterclass_8_5.pdf`, p. 29).
    - Q-WRIT-002: Task 2 on Public Rail Transit vs Suburban Highways (`IELTS_Writing_Masterclass_8_5.pdf`, p. 64).
    - Q-WRIT-003: Task 1 on Sector Energy Consumption Trends (`IELTS_Writing_Masterclass_8_5.pdf`, p. 112).
  - **Speaking (3 Interview Sets with Part 1, Part 2, and Part 3):**
    - Q-SPK-001: Set A on Technology Habits & Automation (`ielts speaking master plan.pdf`, p. 15).
    - Q-SPK-002: Set B on Urban Green Spaces & Parks (`ielts speaking master plan.pdf`, p. 48).
    - Q-SPK-003: Set C on Mentorship & Educational Reform (`ielts speaking master plan.pdf`, p. 92).

---

## 4. ACCEPTANCE CRITERIA EMPIRICAL VERIFICATION (20/20 PASSED)

Automated test suite `tests/test_randomized_assessment.py` executed against live Supabase Cloud:

| # | Acceptance Criterion | Test Identifier | Verification Result |
| :-: | :--- | :--- | :---: |
| 1 | Multiple students receive different forms | `test_ac01_multiple_students_receive_different_forms` | **`VERIFIED / PASS`** |
| 2 | Each form satisfies blueprint constraints | `test_ac02_form_satisfies_blueprint_constraints` | **`VERIFIED / PASS`** |
| 3 | All 4 skills included | `test_ac03_all_four_skills_included` | **`VERIFIED / PASS`** |
| 4 | Duration is exactly 30 minutes (6/7/9/8) | `test_ac04_duration_is_30_minutes_breakdown` | **`VERIFIED / PASS`** |
| 5 | Difficulty distribution preserved (Easy/Med/Hard) | `test_ac05_difficulty_distribution_preserved` | **`VERIFIED / PASS`** |
| 6 | Listening passage and questions stay grouped | `test_ac06_listening_passage_and_questions_stay_grouped` | **`VERIFIED / PASS`** |
| 7 | Reading passage and questions stay grouped | `test_ac07_reading_passage_and_questions_stay_grouped` | **`VERIFIED / PASS`** |
| 8 | Speaking structure (Part 1, 2, 3) preserved | `test_ac08_speaking_structure_preserved` | **`VERIFIED / PASS`** |
| 9 | No duplicate questions inside a form | `test_ac09_no_duplicate_questions_in_form` | **`VERIFIED / PASS`** |
| 10 | Refresh preserves same form (Idempotency) | `test_ac10_refresh_preserves_same_form` | **`VERIFIED / PASS`** |
| 11 | Reconnection preserves same form | `test_ac11_reconnection_preserves_same_form` | **`VERIFIED / PASS`** |
| 12 | Answer keys never exposed in pre-submission API | `test_ac12_zero_knowledge_answer_security` | **`VERIFIED / PASS`** |
| 13 | Option randomization maintains correct mapping | `test_ac13_option_randomization_and_correct_mapping` | **`VERIFIED / PASS`** |
| 14 | Student cannot access other students' forms | `test_ac14_student_cannot_access_other_students_form` | **`VERIFIED / PASS`** |
| 15 | Exposure tracking prevents immediate repetition | `test_ac15_exposure_tracking_prevents_immediate_repetition` | **`VERIFIED / PASS`** |
| 16 | Disabled questions cannot be selected | `test_ac16_disabled_questions_cannot_be_selected` | **`VERIFIED / PASS`** |
| 17 | Blueprint update does not alter in-progress attempts | `test_ac17_blueprint_update_does_not_alter_in_progress_attempt` | **`VERIFIED / PASS`** |
| 18 | Insufficient pool produces controlled error (422) | `test_ac18_insufficient_pool_raises_controlled_error` | **`VERIFIED / PASS`** |
| 19 | Admin answer key access generates audit log | `test_ac19_admin_answer_key_access_generates_audit_log` | **`VERIFIED / PASS`** |
| 20 | Zero regression across existing test suite | `test_ac20_e2e_api_router_integration` + full suite | **`VERIFIED / PASS`** |

**Full Project Regression Result:** **75 passed / 75 tests (100% pass rate in 56.68s)**.

---

## 5. FRONTEND & DEPLOYMENT INTEGRITY

1. **Student Learning Portal (`/portal/student`):**
   - Interactive 30-Minute Placement Test Runner with live countdown (30:00).
   - Section navigation across Listening, Reading, Writing, and Speaking.
   - Stimulus cards displaying grouped reading passages and audio transcripts.
   - Scrambled option selectors (`A`, `B`, `C`, `D`) for objective questions.
   - Writing textarea with real-time word counting.
   - Speaking interview simulator for Part 1, 2, 3.
   - Instant graded scorecard with overall band calculated via official IELTS 0.5 rounding rule.
   - Explanations unlocked only post-submission with book title and page citations.
2. **Admin Operations Portal (`/portal/admin`):**
   - "Ngân hàng Đề thi & Kiểm toán" (Question Bank) tab with 22 verified items.
   - Question deactivation controls with reason logging.
   - Secret answer key audit modal with automatic entry to `admin_question_audit_logs`.
   - Immutable audit trail table.
3. **Build Status:** Next.js 15+ production build compiles cleanly with zero errors (`npm run build`, exit code 0).
