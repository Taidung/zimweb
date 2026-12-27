# ZIM WEB — DATABASE DATA DICTIONARY & SCHEMA CATALOG

**Database Engine:** PostgreSQL 17.12 GA  
**Platform:** Supabase Cloud (`nyljdgkmmfuthfioyscx`, Singapore `ap-southeast-1`)  
**Status:** 100% DEPLOYED & VERIFIED (59 Tables, 100% RLS Enabled, 99 Policies, 9 Functions, 21 Indexes, 4 Buckets)  
**Date:** 2026-11-23  

---

## 1. CUSTOM TYPES & ENUMS

### `app_role`
Enumerated role assignments for users:
- `'student'`: Standard learner role (default for new registrations).
- `'teacher'`: Instructor role capable of managing assigned classes, creating assignments, and grading.
- `'admin'`: Platform administrator with global read/write access.

### `ielts_skill`
Core IELTS competencies:
- `'listening'`
- `'reading'`
- `'writing'`
- `'speaking'`
- `'grammar'`
- `'vocabulary'`
- `'general'`

---

## 2. RELATIONAL TABLES INVENTORY (ALL 41 TABLES)

Every table below has **Row Level Security (RLS) enabled (`relrowsecurity = true`)**:

### Core Foundation & User Management (Migration 1)

#### 1. `profiles`
- **Description:** Public user profile metadata.
- **Columns:** `id (uuid, PK -> auth.users.id)`, `display_name (text)`, `full_name (text)`, `avatar_url (text)`, `phone_number (text)`, `locale (text, default 'vi')`, `preferred_language (text, default 'vi')`, `account_status (text, default 'ACTIVE')`, `created_at (timestamptz)`, `updated_at (timestamptz)`.
- **RLS Policies (2):**
  - "Public profiles are viewable by everyone" (`SELECT USING (true)`)
  - "Users can update own profile" (`UPDATE USING (auth.uid() = id)`)

#### 2. `user_roles`
- **Description:** Maps users to their granted `app_role` assignments.
- **Columns:** `id (uuid, PK)`, `user_id (uuid -> auth.users.id)`, `role (app_role)`, `created_at (timestamptz)`.
- **Constraint:** `UNIQUE (user_id, role)`.
- **Trigger:** `protect_privileged_role_assignment` (BEFORE INSERT OR UPDATE prevents self-elevation).
- **RLS Policies (2):**
  - "Users can view own roles" (`SELECT USING (auth.uid() = user_id)`)
  - "Admins can manage all roles" (`ALL USING (is_admin())`)

#### 3. `student_profiles`
- **Description:** Student academic profile anchor.
- **Columns:** `id (uuid, PK -> auth.users.id)`, `target_exam_date (date)`, `target_overall_band (numeric(2,1))`, `current_estimated_band (numeric(2,1))`, `created_at (timestamptz)`, `updated_at (timestamptz)`.
- **RLS Policies (1):** "Student owns profile" (`ALL USING (owns_student_profile(id))`).

#### 4. `student_learning_goals`
- **Description:** Detailed IELTS skill targets and study pacing.
- **Columns:** `id (uuid, PK)`, `student_id (uuid -> student_profiles.id)`, `skill (ielts_skill)`, `target_band (numeric(2,1))`, `deadline (date)`, `created_at (timestamptz)`.
- **RLS Policies (1):** "Student owns goals" (`ALL USING (owns_student_profile(student_id))`).

#### 5. `student_skill_levels`
- **Description:** Current competency band rating per skill.
- **Columns:** `id (uuid, PK)`, `student_id (uuid -> student_profiles.id)`, `skill (ielts_skill)`, `estimated_band (numeric(2,1))`, `confidence_score (numeric(3,2))`, `last_assessed_at (timestamptz)`.
- **RLS Policies (1):** "Student views skill levels" (`SELECT USING (owns_student_profile(student_id))`).

#### 6. `student_skill_progress`
- **Description:** Historical skill score progression over time.
- **Columns:** `id (uuid, PK)`, `student_id (uuid -> student_profiles.id)`, `skill (ielts_skill)`, `previous_band (numeric(2,1))`, `new_band (numeric(2,1))`, `recorded_at (timestamptz)`.
- **RLS Policies (1):** "Student views skill progress" (`SELECT USING (owns_student_profile(student_id))`).

#### 7. `student_mistakes`
- **Description:** Categorized error tracking log.
- **Columns:** `id (uuid, PK)`, `student_id (uuid -> student_profiles.id)`, `skill (ielts_skill)`, `mistake_category (text)`, `context_snippet (text)`, `correction_note (text)`, `frequency_count (int)`, `created_at (timestamptz)`.
- **RLS Policies (1):** "Student owns mistakes" (`ALL USING (owns_student_profile(student_id))`).

#### 8. `student_learning_history`
- **Description:** Activity feed of student exercises and interactions.
- **Columns:** `id (uuid, PK)`, `student_id (uuid -> student_profiles.id)`, `activity_type (text)`, `details (jsonb)`, `created_at (timestamptz)`.
- **RLS Policies (1):** "Student views history" (`SELECT USING (owns_student_profile(student_id))`).

#### 9. `ai_conversations`
- **Description:** Multi-turn conversational sessions with the AI Tutor.
- **Columns:** `id (uuid, PK)`, `student_id (uuid -> student_profiles.id)`, `title (text)`, `skill (ielts_skill)`, `created_at (timestamptz)`, `updated_at (timestamptz)`.
- **RLS Policies (1):** "Student owns conversations" (`ALL USING (owns_student_profile(student_id))`).

#### 10. `ai_messages`
- **Description:** Individual messages in an AI conversation.
- **Columns:** `id (uuid, PK)`, `conversation_id (uuid -> ai_conversations.id)`, `role (text)`, `content (text)`, `referenced_document_ids (jsonb)`, `referenced_chunk_ids (jsonb)`, `skill_context (ielts_skill)`, `created_at (timestamptz)`.
- **RLS Policies (1):** "Student owns messages" (`ALL USING (EXISTS (SELECT 1 FROM ai_conversations c WHERE c.id = conversation_id AND owns_student_profile(c.student_id)))`).

#### 11. `ai_assessments`
- **Description:** AI-generated diagnostic scoring records.
- **Columns:** `id (uuid, PK)`, `student_id (uuid -> student_profiles.id)`, `skill (ielts_skill)`, `band_score (numeric(2,1))`, `feedback_text (text)`, `criteria_scores (jsonb)`, `created_at (timestamptz)`.
- **RLS Policies (1):** "Student owns assessments" (`SELECT USING (owns_student_profile(student_id))`).

#### 12. `learning_recommendations`
- **Description:** Recommended study tasks and next lessons.
- **Columns:** `id (uuid, PK)`, `student_id (uuid -> student_profiles.id)`, `priority_skill (ielts_skill)`, `recommendation_type (text)`, `title (text)`, `description (text)`, `data_basis (jsonb)`, `reviewed_by (uuid)`, `review_status (text)`, `created_at (timestamptz)`.
- **RLS Policies (1):** "Student views recommendations" (`SELECT USING (owns_student_profile(student_id))`).

---

### Platform Curriculum & Classroom Management (Migration 2)

#### 13. `courses`
- **Description:** IELTS preparation courses.
- **Columns:** `id (uuid, PK)`, `title (text)`, `slug (text, UNIQUE)`, `description (text)`, `target_band_range (text)`, `status (text)`, `created_by (uuid)`, `created_at (timestamptz)`, `updated_at (timestamptz)`.
- **RLS Policies (2):** Authenticated select; Admin manage.

#### 14. `course_modules`
- **Description:** Syllabus modules dividing courses.
- **Columns:** `id (uuid, PK)`, `course_id (uuid -> courses.id)`, `title (text)`, `order_index (int)`, `description (text)`.
- **RLS Policies (2):** Authenticated select; Admin manage.

#### 15. `lessons`
- **Description:** Specific instructional lessons.
- **Columns:** `id (uuid, PK)`, `module_id (uuid -> course_modules.id)`, `title (text)`, `slug (text)`, `description (text)`, `learning_objectives (text[])`, `primary_skill (text)`, `difficulty_level (text)`, `estimated_duration_minutes (int)`, `content_type (text)`, `content_body (text)`, `publication_status (text)`, `order_index (int)`, `created_by (uuid)`, `created_at (timestamptz)`, `updated_at (timestamptz)`.
- **RLS Policies (2):** Authenticated select published; Admin manage.

#### 16. `lesson_resources`
- **Description:** Supplementary files attached to lessons.
- **Columns:** `id (uuid, PK)`, `lesson_id (uuid -> lessons.id)`, `title (text)`, `resource_type (text)`, `file_url (text)`, `file_size_bytes (bigint)`.
- **RLS Policies (2):** Authenticated select; Admin manage.

#### 17. `lesson_skill_tags`
- **Description:** Maps lessons to specific IELTS competencies.
- **Columns:** `id (uuid, PK)`, `lesson_id (uuid -> lessons.id)`, `skill_tag (text)`.
- **RLS Policies (2):** Authenticated select; Admin manage.

#### 18. `classes`
- **Description:** Cohort classes instructed by teachers.
- **Columns:** `id (uuid, PK)`, `name (text)`, `code (text, UNIQUE)`, `course_id (uuid -> courses.id)`, `primary_teacher_id (uuid -> auth.users.id)`, `start_date (date)`, `end_date (date)`, `status (text)`, `max_students (int)`, `created_at (timestamptz)`, `updated_at (timestamptz)`.
- **RLS Policies (2):** Members and teachers select; Teachers manage own class.

#### 19. `class_members`
- **Description:** Students enrolled in a class.
- **Columns:** `id (uuid, PK)`, `class_id (uuid -> classes.id)`, `student_id (uuid -> auth.users.id)`, `enrollment_status (text)`, `enrolled_at (timestamptz)`.
- **Constraint:** `UNIQUE (class_id, student_id)`.
- **RLS Policies (4):** Student views own; Teacher views class; Student joins; Teacher manages.

#### 20. `class_teachers`
- **Description:** Secondary or co-teachers assigned to a class.
- **Columns:** `id (uuid, PK)`, `class_id (uuid -> classes.id)`, `teacher_id (uuid -> auth.users.id)`, `role (text)`.
- **RLS Policies (2):** Enrolled members view; Admin manages.

#### 21. `assignments`
- **Description:** Homework tasks assigned to a class.
- **Columns:** `id (uuid, PK)`, `class_id (uuid -> classes.id)`, `lesson_id (uuid -> lessons.id)`, `title (text)`, `description (text)`, `skill (text)`, `task_type (text)`, `rubric_template (jsonb)`, `due_date (timestamptz)`, `publication_status (text)`, `created_by (uuid -> auth.users.id)`, `created_at (timestamptz)`, `updated_at (timestamptz)`.
- **RLS Policies (2):** Class members view published; Teacher manages class assignments.

#### 22. `assignment_resources`
- **Description:** Reference materials for an assignment.
- **Columns:** `id (uuid, PK)`, `assignment_id (uuid -> assignments.id)`, `title (text)`, `file_url (text)`.
- **RLS Policies (2):** Enrolled members view; Teacher manages.

#### 23. `submissions`
- **Description:** Student assignment homework submissions.
- **Columns:** `id (uuid, PK)`, `assignment_id (uuid -> assignments.id)`, `student_id (uuid -> auth.users.id)`, `submission_number (int)`, `text_content (text)`, `status (text, default 'SUBMITTED')`, `submitted_at (timestamptz)`, `created_at (timestamptz)`, `updated_at (timestamptz)`.
- **RLS Policies (3):**
  - Student views own submission (`SELECT USING (auth.uid() = student_id)`)
  - Student creates own submission (`INSERT WITH CHECK (auth.uid() = student_id)`)
  - Teacher views assigned class submissions (`SELECT USING (is_class_teacher(...) OR is_admin())`)

#### 24. `submission_attachments`
- **Description:** Audio/document files attached to a submission.
- **Columns:** `id (uuid, PK)`, `submission_id (uuid -> submissions.id)`, `file_url (text)`, `file_type (text)`, `file_size_bytes (bigint)`.
- **RLS Policies (2):** Submission owner & teacher view; Student uploads.

#### 25. `assessment_results`
- **Description:** Automated AI or preliminary scoring results.
- **Columns:** `id (uuid, PK)`, `submission_id (uuid -> submissions.id)`, `overall_score (numeric(3,1))`, `criteria_scores (jsonb)`, `evaluator_type (text)`, `evaluator_id (text)`, `created_at (timestamptz)`.
- **RLS Policies (2):** Student & teacher view; System creates.

#### 26. `feedback`
- **Description:** Official human teacher grading and annotations.
- **Columns:** `id (uuid, PK)`, `submission_id (uuid -> submissions.id)`, `assessment_result_id (uuid -> assessment_results.id)`, `teacher_id (uuid -> auth.users.id)`, `overall_band (numeric(2,1))`, `rubric_scores (jsonb)`, `written_feedback (text)`, `audio_feedback_url (text)`, `created_at (timestamptz)`, `updated_at (timestamptz)`.
- **RLS Policies (2):**
  - Student views feedback on own submission
  - Assigned teacher manages feedback

#### 27. `student_lesson_progress`
- **Description:** Lesson completion state.
- **Columns:** `id (uuid, PK)`, `student_id (uuid -> auth.users.id)`, `lesson_id (uuid -> lessons.id)`, `status (text)`, `progress_percent (numeric)`, `time_spent_seconds (int)`, `completed_at (timestamptz)`, `updated_at (timestamptz)`.
- **RLS Policies (1):** Student owns progress (`ALL USING (auth.uid() = student_id)`).

#### 28. `practice_attempts`
- **Description:** Individual interactive exercise attempts.
- **Columns:** `id (uuid, PK)`, `student_id (uuid -> auth.users.id)`, `exercise_id (uuid)`, `skill (text)`, `score (numeric)`, `user_answers (jsonb)`, `created_at (timestamptz)`.
- **RLS Policies (2):** Student views own; Student creates.

#### 29. `placement_assessments`
- **Description:** Diagnostic test definition.
- **Columns:** `id (uuid, PK)`, `title (text)`, `description (text)`, `question_count (int)`, `created_by (uuid)`.
- **RLS Policies (2):** Authenticated view; Admin manage.

#### 30. `placement_assessment_results`
- **Description:** Student diagnostic placement outcomes.
- **Columns:** `id (uuid, PK)`, `assessment_id (uuid -> placement_assessments.id)`, `student_id (uuid -> student_learning_profiles.id)`, `estimated_overall_band (numeric(2,1))`, `skill_breakdown (jsonb)`, `assessed_at (timestamptz)`.
- **RLS Policies (3):** Student views own; Student inserts; Admin views all.

#### 31. `student_learning_profiles`
- **Description:** Extended student learning profile.
- **Columns:** `id (uuid, PK)`, `user_id (uuid -> auth.users.id)`, `current_estimated_band (numeric(2,1))`, `target_overall_band (numeric(2,1))`, `preferred_learning_pace (text)`, `available_study_time_hours_per_week (numeric)`, `assessment_provenance (text)`.
- **RLS Policies (3):** Student views own; Student updates; Admin views all.

#### 32. `ielts_goals`
- **Description:** Granular skill targets linked to learning profile.
- **Columns:** `id (uuid, PK)`, `student_id (uuid -> student_learning_profiles.id)`, `target_listening (numeric(2,1))`, `target_reading (numeric(2,1))`, `target_writing (numeric(2,1))`, `target_speaking (numeric(2,1))`.
- **RLS Policies (2):** Student owns goals; Admin views all.

#### 33. `learning_paths`
- **Description:** Generated personalized curriculum sequence.
- **Columns:** `id (uuid, PK)`, `student_id (uuid -> auth.users.id)`, `title (text)`, `status (text)`.
- **RLS Policies (2):** Student views own; System/Admin manages.

#### 34. `learning_path_items`
- **Description:** Ordered lesson steps inside a learning path.
- **Columns:** `id (uuid, PK)`, `path_id (uuid -> learning_paths.id)`, `lesson_id (uuid)`, `order_index (int)`, `status (text)`.
- **RLS Policies (2):** Student views own; System/Admin manages.

#### 35. `assessment_rubrics`
- **Description:** Official IELTS scoring criteria templates.
- **Columns:** `id (uuid, PK)`, `skill (text)`, `criterion (text)`, `band_descriptors (jsonb)`.
- **RLS Policies (2):** Public/Authenticated view; Admin manage.

#### 36. `ai_usage_logs`
- **Description:** Operational telemetry on AI model token consumption.
- **Columns:** `id (uuid, PK)`, `conversation_id (uuid -> ai_conversations.id)`, `provider (text)`, `model_identifier (text)`, `input_tokens (int)`, `output_tokens (int)`, `latency_ms (numeric)`, `cost_usd (numeric)`, `created_at (timestamptz)`.
- **RLS Policies (2):** Admin views all; Backend inserts.

#### 37. `ai_feedback_records`
- **Description:** Detailed feedback text and suggested corrections.
- **Columns:** `id (uuid, PK)`, `message_id (uuid -> ai_messages.id)`, `feedback_category (text)`, `original_text (text)`, `suggested_revision (text)`, `explanation (text)`.
- **RLS Policies (1):** Message owner views.

#### 38. `ai_generation_jobs`
- **Description:** Async generation jobs queue.
- **Columns:** `id (uuid, PK)`, `job_type (text)`, `status (text)`, `created_by (uuid)`.
- **RLS Policies (1):** Creator views.

#### 39. `knowledge_ingestion_jobs`
- **Description:** Audit trail of PDF knowledge ingestion runs.
- **Columns:** `id (uuid, PK)`, `source_filename (text)`, `chunks_ingested (int)`, `status (text)`, `created_by (uuid)`.
- **RLS Policies (1):** Admin views.

#### 40. `system_settings`
- **Description:** Global key-value configuration flags.
- **Columns:** `key (text, PK)`, `value (jsonb)`, `description (text)`, `updated_at (timestamptz)`.
- **RLS Policies (2):** Authenticated select; Admin manage.

#### 41. `audit_logs`
- **Description:** Immutable security and privilege audit log.
- **Columns:** `id (uuid, PK)`, `user_id (uuid -> auth.users.id)`, `action (text)`, `entity_type (text)`, `entity_id (text)`, `ip_address (inet)`, `created_at (timestamptz)`.
- **RLS Policies (2):** Admin views; System inserts.

### Blueprint-Based Randomized Assessment & Question Security (Migration 4)

#### 42. `assessment_blueprints`
- **Description:** Versioned blueprint specifications defining test duration, timing breakdown, skill constraints, and scoring scales.
- **Columns:** `id (uuid, PK)`, `blueprint_code (text, UNIQUE)`, `title (text)`, `version (int, default 1)`, `total_duration_minutes (int, default 30)`, `timing_breakdown (jsonb)`, `structure_constraints (jsonb)`, `scoring_rules (jsonb)`, `is_active (boolean, default true)`, `created_at (timestamptz)`, `updated_at (timestamptz)`.
- **RLS Policies (2):** Authenticated select active blueprints; Admin manage.

#### 43. `question_bank`
- **Description:** Canonical question bank items tagged by skill, difficulty, topic, content group, and PDF provenance with secret answer keys.
- **Columns:** `id (uuid, PK)`, `question_code (text, UNIQUE)`, `skill (text)`, `topic (text)`, `difficulty (text: EASY/MEDIUM/HARD)`, `target_level (text)`, `question_type (text)`, `content_group_id (uuid)`, `content_group_type (text)`, `prompt_text (text)`, `stimulus_content (jsonb)`, `options (jsonb)`, `answer_key (jsonb, SECRET)`, `scoring_rubric (jsonb)`, `explanation (text, SECRET)`, `estimated_time_seconds (int)`, `source_pdf (text)`, `source_page (int)`, `version (int)`, `review_status (text)`, `active_status (boolean)`, `exposure_count (int)`, `created_at (timestamptz)`, `updated_at (timestamptz)`.
- **RLS Policies (2):** Teacher/Admin select; Admin manage. (Zero direct student access; student views sanitized forms).

#### 44. `assessment_forms`
- **Description:** Unique generated test form instances for students with form seed, option order scrambling map, and attempt lifecycle.
- **Columns:** `id (uuid, PK)`, `assessment_id (uuid -> placement_assessments)`, `student_id (uuid -> profiles)`, `blueprint_id (uuid -> assessment_blueprints)`, `blueprint_version (int)`, `form_seed (text)`, `selected_content_groups (jsonb)`, `question_ids (jsonb)`, `question_order (jsonb)`, `option_order_map (jsonb, SECRET)`, `scoring_version (int)`, `attempt_status (text: GENERATED/IN_PROGRESS/SUBMITTED/GRADED/EXPIRED)`, `started_at (timestamptz)`, `submitted_at (timestamptz)`, `expires_at (timestamptz)`, `student_responses (jsonb)`, `calculated_scores (jsonb)`, `generated_at (timestamptz)`.
- **RLS Policies (2):** Students view/update own forms; Teachers/Admins view assigned forms.

#### 45. `student_question_exposures`
- **Description:** Longitudinal tracking of which questions each student has been exposed to across past attempts.
- **Columns:** `id (uuid, PK)`, `student_id (uuid -> profiles)`, `question_id (uuid -> question_bank)`, `form_id (uuid -> assessment_forms)`, `exposed_at (timestamptz)`.
- **RLS Policies (2):** Students view own exposures; Admin view all.

#### 46. `admin_question_audit_logs`
- **Description:** Immutable security audit trail recording every administrative access to secret answer keys, question deactivations, and blueprint versioning.
- **Columns:** `id (uuid, PK)`, `admin_id (uuid -> profiles)`, `action (text)`, `target_type (text)`, `target_id (uuid)`, `details (jsonb)`, `created_at (timestamptz)`.
- **RLS Policies (1):** Admin-only view.

### Hybrid Learning Platform & Academic Intelligence (Migration 5 — Product Baseline V1.2)

#### 47. `vouchers`
- **Description:** Welcome and promotional vouchers granting percentage discounts. Automatically issued upon registration with 7-day validity (independent of placement test).
- **Columns:** `id (uuid, PK)`, `code (text, UNIQUE)`, `discount_percent (numeric)`, `issued_to (uuid -> profiles)`, `valid_until (timestamptz)`, `is_used (boolean)`, `used_at (timestamptz)`, `order_id (text)`, `created_at (timestamptz)`.
- **RLS Policies (1):** Users view own vouchers; Admin view/manage all.

#### 48. `payment_transactions`
- **Description:** Server-side verified course purchase transactions with idempotency enforcement.
- **Columns:** `id (uuid, PK)`, `idempotency_key (text, UNIQUE)`, `student_id (uuid -> profiles)`, `course_id (uuid -> courses)`, `class_id (uuid -> classes, nullable)`, `amount (numeric)`, `currency (text)`, `voucher_id (uuid -> vouchers, nullable)`, `discount_amount (numeric)`, `final_amount (numeric)`, `payment_method (text)`, `gateway_transaction_id (text)`, `payment_status (text)`, `raw_payload (jsonb)`, `verified_at (timestamptz)`, `created_at (timestamptz)`.
- **RLS Policies (1):** Users view own payment records; Admin view all.

#### 49. `activation_credentials`
- **Description:** Cryptographically hashed single-use course activation credentials (`sha256(code)`).
- **Columns:** `id (uuid, PK)`, `credential_code_hash (text, UNIQUE)`, `student_id (uuid -> profiles)`, `payment_id (uuid -> payment_transactions)`, `course_id (uuid -> courses)`, `class_id (uuid -> classes, nullable)`, `is_redeemed (boolean)`, `redeemed_at (timestamptz)`, `expires_at (timestamptz)`, `created_at (timestamptz)`.
- **RLS Policies (1):** Students view own activation credentials; Admin manage.

#### 50. `course_enrollments`
- **Description:** Authoritative course entitlement records governing access to Personal AI Classroom and Teacher-Led Classroom.
- **Columns:** `id (uuid, PK)`, `student_id (uuid -> profiles)`, `course_id (uuid -> courses)`, `class_id (uuid -> classes, nullable)`, `payment_id (uuid -> payment_transactions, nullable)`, `activation_credential_id (uuid -> activation_credentials, nullable)`, `ai_classroom_enabled (boolean)`, `teacher_classroom_enabled (boolean)`, `status (text: ACTIVE/PAUSED/EXPIRED/REVOKED)`, `enrolled_at (timestamptz)`, `valid_until (timestamptz)`.
- **RLS Policies (1):** Students view own active enrollments; Teachers view assigned class enrollments; Admin manage all.

#### 51. `attendance_records`
- **Description:** Class session attendance and participation tracking for teacher-led cohorts.
- **Columns:** `id (uuid, PK)`, `class_id (uuid -> classes)`, `lesson_id (uuid -> lessons, nullable)`, `student_id (uuid -> profiles)`, `status (text: PRESENT/ABSENT/LATE/EXCUSED)`, `duration_minutes (int)`, `marked_by (text)`, `teacher_notes (text)`, `recorded_at (timestamptz)`.
- **RLS Policies (1):** Teachers mark/view class attendance; Students view own attendance; Admin view all.

#### 52. `student_learning_events`
- **Description:** Granular learning data pipeline ingesting all 19 mandatory student event attributes.
- **Columns:** `id (uuid, PK)`, `student_id (uuid -> profiles)`, `course_id (uuid -> courses)`, `enrollment_id (uuid -> course_enrollments, nullable)`, `class_id (uuid -> classes, nullable)`, `lesson_id (uuid -> lessons, nullable)`, `learning_session_id (uuid)`, `skill (text)`, `activity_type (text)`, `content_id (text)`, `question_id (text, nullable)`, `attempt_id (text, nullable)`, `evidence_reference (jsonb)`, `is_correct (boolean, nullable)`, `evaluation_result (jsonb)`, `confidence_score (numeric)`, `duration_seconds (int)`, `source (text: AI_CLASSROOM/TEACHER_CLASSROOM/HOMEWORK/PLACEMENT)`, `event_version (int)`, `occurred_at (timestamptz)`.
- **RLS Policies (1):** Students view/insert own learning events; Teachers view assigned class students; Admin view all.

#### 53. `weekly_teacher_reports`
- **Description:** Synthesized weekly academic intelligence summaries connecting AI telemetry, homework completion, and recurring class weaknesses.
- **Columns:** `id (uuid, PK)`, `teacher_id (uuid -> profiles)`, `class_id (uuid -> classes)`, `week_number (int)`, `report_period_start (date)`, `report_period_end (date)`, `progressing_well_student_ids (jsonb)`, `insufficient_engagement_student_ids (jsonb)`, `recurring_weaknesses_summary (jsonb)`, `declining_student_ids (jsonb)`, `incomplete_homework_student_ids (jsonb)`, `approaching_exam_student_ids (jsonb)`, `recommended_interventions (jsonb)`, `suggested_lesson_topics (jsonb)`, `generated_at (timestamptz)`.
- **RLS Policies (1):** Teachers view own generated class reports; Admin view all.

#### 54. `teacher_interventions`
- **Description:** Authoritative teacher score overrides and pedagogical interventions with mandatory audited reason.
- **Columns:** `id (uuid, PK)`, `teacher_id (uuid -> profiles)`, `student_id (uuid -> profiles)`, `class_id (uuid -> classes)`, `intervention_type (text)`, `original_ai_recommendation (jsonb)`, `teacher_decision (jsonb)`, `audited_reason (text)`, `created_at (timestamptz)`.
- **RLS Policies (1):** Teachers view/create interventions; Students view feedback; Admin view all.

### Class Scheduling, Seat Allocation & Waitlist (Migration 6)

#### 55. `enrollment_reservations`
- **Description:** Temporary 15-minute seat reservation holds during course checkout to prevent concurrency overbooking (8/8 cap).
- **Columns:** `id (uuid, PK)`, `student_id (uuid -> profiles)`, `course_id (uuid -> courses)`, `class_id (uuid -> classes)`, `reservation_status (text: RESERVED/CONFIRMED/EXPIRED/CANCELLED)`, `reserved_at (timestamptz)`, `expires_at (timestamptz, default now() + 15 min)`, `confirmed_at (timestamptz, nullable)`.
- **RLS Policies (2):** `reservations_student_view` (Student self / Admin), `reservations_admin_manage` (Admin manage all).
- **Index:** `idx_enrollment_reservations_class_status` on `(class_id, reservation_status, expires_at)`.

#### 56. `class_waitlist_entries`
- **Description:** Waitlist queue for classes that have reached maximum 8-student capacity.
- **Columns:** `id (uuid, PK)`, `class_id (uuid -> classes)`, `student_id (uuid -> profiles)`, `status (text: PENDING/OFFERED/ENROLLED/CANCELLED)`, `preferred_time_windows (jsonb)`, `notes (text)`, `created_at (timestamptz)`.
- **Constraint:** `UNIQUE (class_id, student_id)`.
- **RLS Policies (3):** `waitlist_student_view` (Student self / Admin), `waitlist_student_insert` (Student self / Admin), `waitlist_admin_manage` (Admin manage all).
- **Index:** `idx_class_waitlist_class_status` on `(class_id, status)`.

#### 57. `class_transfer_history`
- **Description:** Immutable audit trail of student class transfers between sections of the same course.
- **Columns:** `id (uuid, PK)`, `student_id (uuid -> profiles)`, `source_class_id (uuid -> classes)`, `target_class_id (uuid -> classes)`, `transferred_by (uuid -> profiles)`, `reason (text)`, `old_zoom_revoked (boolean, default true)`, `new_zoom_granted (boolean, default true)`, `transferred_at (timestamptz)`.
- **RLS Policies (2):** `transfers_student_view` (Student self / Teacher / Admin), `transfers_admin_manage` (Admin manage all).
- **Index:** `idx_class_transfer_student` on `(student_id)`.

#### 58. `class_schedule_change_history`
- **Description:** Immutable audit log for administrative modifications to recurring class timetables.
- **Columns:** `id (uuid, PK)`, `class_id (uuid -> classes)`, `changed_by (uuid -> profiles)`, `old_schedule (jsonb)`, `new_schedule (jsonb)`, `reason (text)`, `changed_at (timestamptz)`.
- **RLS Policies (2):** `schedule_change_read_all` (All authenticated read), `schedule_change_admin_manage` (Admin manage all).

#### 59. `class_allocation_recommendations`
- **Description:** Evidence-based AI class allocation proposals with compatibility scores, reasoning, and human-in-the-loop admin review gate.
- **Columns:** `id (uuid, PK)`, `student_id (uuid -> profiles)`, `target_course_id (uuid -> courses)`, `recommended_class_id (uuid -> classes, nullable)`, `suggested_action (text: ASSIGN_EXISTING/OPEN_NEW_CLASS/REDISTRIBUTE_STUDENTS/WAITLIST)`, `suggested_schedule (jsonb, nullable)`, `compatibility_score (numeric, default 1.0)`, `explanation (text)`, `status (text: PROPOSED/APPROVED/REJECTED/SUPERSEDED, default 'PROPOSED')`, `reviewed_by (uuid -> profiles, nullable)`, `reviewed_at (timestamptz, nullable)`, `created_at (timestamptz)`.
- **RLS Policies (2):** `allocation_admin_manage` (Admin manage all), `allocation_student_view` (Student self / Admin).
- **Index:** `idx_class_allocation_student_status` on `(student_id, status)`.




---

## 3. REGISTERED SECURITY FUNCTIONS (9 TOTAL)

All functions are marked `SECURITY DEFINER` with fixed `search_path = public`:
1. `can_access_submission(target_submission_id uuid)` -> `boolean`
2. `is_admin()` -> `boolean`
3. `is_class_teacher(target_class_id uuid)` -> `boolean`
4. `is_enrolled_student(target_class_id uuid)` -> `boolean`
5. `is_teacher()` -> `boolean`
6. `owns_student_profile(target_student uuid)` -> `boolean`
7. `prevent_privileged_self_assignment()` -> `trigger`
8. `rls_auto_enable()` -> `event_trigger`
9. `teaches_student(target_student_id uuid)` -> `boolean`

---

## 4. STORAGE BUCKETS & POLICIES

- **`lesson-resources`** (Private, 100MB limit): 2 policies (Authenticated read, Teacher/Admin manage).
- **`speaking-audio`** (Private, 50MB limit): 2 policies (Student upload own UID, Student/Teacher/Admin read).
- **`student-submissions`** (Private, 25MB limit): 2 policies (Student upload own assignment/UID subfolder, Student/Teacher/Admin read).
- **`user-avatars`** (Public, 5MB limit): 3 policies (Public read, User self upload UID, User self update UID).
