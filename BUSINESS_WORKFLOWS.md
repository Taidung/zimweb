# ZIM WEB — BUSINESS WORKFLOWS SPECIFICATION (20 WORKFLOWS)
## PRODUCT BASELINE V1.0

**Product:** ZIM WEB  
**Version:** 1.0 (Baseline Aligned)  
**Date:** 2026-11-23  
**Status:** CANONICAL BUSINESS WORKFLOW SPECIFICATION  
**Continuous Learning Cycle:** Assess → Understand → Consult → Plan → Learn → Practice → Evaluate → Adapt → Reassess  

---

## PART 1: STUDENT BUSINESS WORKFLOWS

### WF-01: Registration & Student Onboarding
- **Actor:** Student (Guest / Newly Registered)
- **Preconditions:** Valid email address and password.
- **Trigger:** Student accesses the registration or sign-in portal.
- **Main Steps:**
  1. Student creates an account or signs in via Supabase Auth (`POST /auth/v1/signup` or `/token`).
  2. Database trigger initializes user record in `public.profiles` (`account_status = 'ACTIVE'`) and default role in `public.user_roles` (`role = 'student'`).
  3. Student completes onboarding intake:
     - Self-reported current IELTS band (if known).
     - Target IELTS overall and skill bands.
     - Target examination date (if planned).
     - Available study hours per week and daily schedule.
     - Previous IELTS experience and learning preferences.
  4. System validates required fields and persists data to `public.student_learning_profiles`.
  5. System explicitly records `assessment_provenance = 'SELF_REPORTED'`, clearly distinguishing self-reported estimates from AI-assessed proficiency.
  6. System presents orientation explanation and directs student to the mandatory placement assessment.
- **Data Read/Written:** Reads `public.profiles`; writes `public.student_learning_profiles`, `public.ielts_goals`.
- **Business Rules:** Self-reported band cannot activate personalized learning roadmaps; only verified placement assessments can activate roadmaps.
- **Expected Result:** Student profile initialized and routed to diagnostic placement test.

---

### WF-02: IELTS Placement Assessment
- **Actor:** Authenticated Student
- **Preconditions:** Onboarding completed, diagnostic baseline pending.
- **Trigger:** Student initiates mandatory placement assessment.
- **Main Steps:**
  1. Student requests placement test (`GET /api/v1/placement/test`).
  2. System serves balanced diagnostic tasks across all four IELTS skills:
     - **Listening:** Audio streams + objective questions (Form completion, Multiple choice). Outputs raw score, estimated band via validated conversion table, question-level correctness, and error patterns.
     - **Reading:** Passages + objective questions (True/False/Not Given, Matching Headings). Outputs raw score, estimated band, question-type weaknesses, and time management analysis.
     - **Writing:** Task 1 + Task 2 prompts. Evaluated across 4 criteria (Task Response, Coherence/Cohesion, Lexical Resource, Grammatical Range/Accuracy) with concrete text evidence, detected errors, and improvement recommendations.
     - **Speaking:** Part 1, 2, 3 prompts with browser audio recording. Evaluated across Fluency/Coherence, Lexical Resource, and Grammatical Range. Audio phonetics flagged explicitly as `NOT_ASSESSED` from text.
  3. System records section responses and timestamps.
  4. Upon completion, system computes 4 skill-level assessments, skill-level confidence scores, strengths, weaknesses, and priority focus areas.
- **Data Read/Written:** Reads `public.placement_assessments`; writes `public.placement_assessment_results`, `public.student_learning_profiles`.
- **Business Rules:**
  - Mandatory prerequisite for personalized roadmap generation.
  - Incomplete assessments must NOT silently treat uncompleted skills as band 0.0 or infer a complete overall band.
- **Expected Result:** Baseline proficiency profile established with auditable evidence.

---

### WF-03: AI Learning Consultation
- **Actor:** Authenticated Student
- **Preconditions:** Placement assessment completed.
- **Trigger:** System detects placement results ready for student review.
- **Main Steps:**
  1. Consultation Engine (AI-02) analyzes placement results, target band gap, and student availability.
  2. Engine synthesizes a personalized consultation report covering:
     - Current estimated proficiency breakdown by skill.
     - Core pedagogical strengths identified.
     - Primary bottlenecks and error patterns.
     - Prioritized learning focus areas for the IELTS 5.5–6.5 jump.
     - Recommended weekly learning hours and study pace (Intensive / Standard / Relaxed).
     - Suggested strategy and assessment uncertainty boundaries.
  3. Student reads consultation report and may ask clarifying follow-up questions to the AI Tutor.
- **Business Rules:**
  - Must be grounded in empirical assessment results and approved ZIM curriculum.
  - Must NEVER guarantee target band scores or fixed completion timelines.
- **Expected Result:** Student understands their diagnostic baseline and agrees with learning priorities.

---

### WF-04: Personalized Learning Roadmap Generation
- **Actor:** Student / Adaptive Learning Engine (AI-03)
- **Preconditions:** Placement assessment and consultation completed.
- **Trigger:** Student confirms consultation and requests roadmap activation.
- **Main Steps:**
  1. Roadmap Engine (AI-03) synthesizes inputs: student profile, placement results, target band, available study hours, and approved IELTS 5.5–6.5 curriculum modules.
  2. Engine generates a 5-Level Hierarchical Learning Roadmap:
     - **Level 1 (Course):** Target course objective (IELTS 5.5–6.5 Band Jump).
     - **Level 2 (Phase):** Modular phases (Foundation → Listening → Reading → Writing → Speaking → Mock Practice).
     - **Level 3 (Week):** Weekly milestones and targeted sub-skills.
     - **Level 4 (Day):** Daily structured learning tasks.
     - **Level 5 (Lesson):** Specific curriculum lessons, drills, and completion criteria.
  3. System versions the roadmap and sets status to `ACTIVE`.
  4. When adaptive updates occur, system archives previous version with change rationale, student evidence, and teacher approval status.
- **Data Read/Written:** Reads `public.courses`, `public.course_modules`, `public.lessons`; writes `public.learning_paths`, `public.learning_path_items`.
- **Expected Result:** Versioned, 5-level actionable roadmap activated on student dashboard.

---

### WF-05: Daily Learning & Lesson Execution
- **Actor:** Authenticated Student
- **Preconditions:** Active learning roadmap.
- **Trigger:** Student visits dashboard for daily study session.
- **Main Steps:**
  1. Dashboard displays today's scheduled tasks, deadlines, skill progress, and pending submissions.
  2. Student selects a scheduled curriculum lesson.
  3. Lesson viewer renders structured lesson content: learning objectives, instructional theory, examples, practice exercises, and textbook source references.
  4. Student studies content, interacts with AI Tutor for contextual explanations, and completes check-for-understanding exercises.
  5. System records study duration, progress percentage, and marks completion status (`COMPLETED`).
- **Data Read/Written:** Reads `public.lessons`, `public.lesson_resources`; writes `public.student_lesson_progress`.
- **Expected Result:** Lesson completed, progress updated, and roadmap advances to next scheduled task.

---

### WF-06: Practice & Exercise Completion
- **Actor:** Authenticated Student
- **Preconditions:** Enrolled student exploring practice repository.
- **Trigger:** Student initiates skill drill or homework exercise.
- **Main Steps:**
  1. Student filters exercises by IELTS skill, question type, topic, difficulty, or personal mistake category.
  2. System serves validated exercise items from assessment bank.
  3. Student submits answers.
  4. System records comprehensive attempt record:
     - Question identifier and question version.
     - Student answer and correct answer.
     - Correctness status (Boolean or rubric score).
     - Time spent on question.
     - Attempt number and timestamp.
  5. Instant explanation rendered with distractor analysis.
  6. Any errors logged to the student's personal mistake history.
- **Data Read/Written:** Reads `public.assessment_rubrics`; writes `public.practice_attempts`, `public.student_mistakes`.
- **Expected Result:** Practice results recorded; analytics fed into adaptive learning engine.

---

### WF-07: Writing Submission & Dual-Tier Feedback
- **Actor:** Student, AI Assessment Engine (AI-01), Teacher
- **Preconditions:** Writing assignment assigned or self-initiated practice.
- **Trigger:** Student submits IELTS Writing Task 1 or Task 2 essay.
- **Main Steps:**
  1. Student submits essay text or uploads document (`POST /api/v1/assignments/{id}/submissions`).
  2. Original submission stored immutably in `public.submissions` and `student-submissions` storage.
  3. Assessment Engine (AI-01) evaluates essay across 4 official criteria: Task Response (TR), Coherence/Cohesion (CC), Lexical Resource (LR), Grammatical Range/Accuracy (GRA).
  4. AI generates provisional criterion scores, text citations, and sentence-level upgrades (`status = 'PROVISIONAL_AI'`).
  5. If assignment is teacher-supervised, submission enters teacher review queue.
  6. Teacher reviews, edits, approves, or overrides AI evaluation.
  7. Final feedback published to student (`status = 'TEACHER_REVIEWED'`).
  8. Detected weaknesses logged to student mistake tracker; Adaptive Engine evaluates if roadmap adjustments are warranted.
- **Business Rules:** AI feedback and teacher-approved feedback must remain distinguishable; original AI output must never be erased.
- **Expected Result:** Student receives grounded rubric feedback; academic audit trail preserved.

---

### WF-08: Speaking Submission & Transcript Evaluation
- **Actor:** Student, AI Assessment Engine (AI-01), Teacher
- **Preconditions:** Speaking task assigned.
- **Trigger:** Student completes speaking recording.
- **Main Steps:**
  1. Student records audio response in browser and uploads audio file to `speaking-audio` storage.
  2. System securely stores original audio and initiates speech transcription.
  3. Assessment Engine (AI-01) evaluates transcript across Fluency/Coherence, Lexical Resource, and Grammatical Range.
  4. Pronunciation is explicitly marked `NOT_ASSESSED` from text, accompanied by mandatory non-assessment notice.
  5. Teacher listens to original audio, reviews transcript evaluation, and provides human pronunciation coaching.
  6. Teacher approves or amends evaluation; student receives composite feedback.
- **Expected Result:** Multi-modal speaking evaluation delivered with explicit phonetic integrity boundaries.

---

### WF-09: Longitudinal Mistake Tracking & Analytics
- **Actor:** Adaptive Learning Engine (AI-06), Student
- **Preconditions:** Student completes practice exercises, quizzes, or assignments.
- **Trigger:** System detects an incorrect answer or rubric weakness.
- **Main Steps:**
  1. System extracts error details: IELTS skill, question type, learning objective, error category (e.g. Comma Splice, True/False Distractor, Past Tense Agreement), severity, and frequency.
  2. Error logged to `public.student_mistakes` with `remediation_status = 'OPEN'`.
  3. Mistake Tracker updates student's longitudinal error distribution.
  4. When student successfully completes remedial drills on that concept, system transitions status to `REMEDIATED`.
  5. Student views personal "Mistake Vault" with explanations and targeted review drills.
- **Expected Result:** Persistent, searchable diagnostic log guiding adaptive practice.

---

### WF-10: Periodic Assessment & IELTS Mock Examinations
- **Actor:** Student, Teacher
- **Preconditions:** Completion of curriculum modules or scheduled review milestone.
- **Trigger:** Roadmap reaches Phase completion or student requests mock exam.
- **Main Steps:**
  1. System compiles timed multi-skill assessment or full 4-skill IELTS Mock Examination.
  2. Student completes exam under simulated testing conditions (timed sections).
  3. System scores objective sections (L/R) and queues subjective sections (W/S) for evaluation.
  4. Results compared with initial placement baseline and previous milestones.
  5. System clearly distinguishes practice-test results, estimated band, and official IELTS results.
- **Expected Result:** Progress measured empirically; evidence fed into roadmap reassessment.

---

## PART 2: TEACHER BUSINESS WORKFLOWS

### WF-11: Teacher Cohort Dashboard
- **Actor:** Authenticated Teacher
- **Preconditions:** Teacher assigned to active classes.
- **Trigger:** Teacher logs into instructor portal.
- **Main Steps:**
  1. System queries classes where `primary_teacher_id = auth.uid()` or assigned as co-teacher.
  2. Dashboard displays:
     - Assigned student rosters with peer and cohort isolation.
     - Pending submissions awaiting grading.
     - AI evaluations requiring teacher review.
     - At-risk students (falling behind schedule or repeated errors).
     - Upcoming assignment deadlines and mock tests.
- **Authorization Rules:** Teacher cannot view or access students from other teachers' classes.
- **Expected Result:** Real-time operational overview of assigned student cohorts.

---

### WF-12: Student Monitoring & Diagnostic Inspection
- **Actor:** Authenticated Teacher
- **Preconditions:** Student enrolled in teacher's assigned class.
- **Trigger:** Teacher inspects specific student profile.
- **Main Steps:**
  1. System verifies authorization via `is_class_teacher()` security definer function.
  2. Teacher inspects student's diagnostic placement baseline, active 5-level roadmap, roadmap revision history, lesson completion rates, mistake analytics, and submission history.
- **Expected Result:** Complete pedagogical visibility into student learning journey.

---

### WF-13: AI Feedback Review & Quality Validation
- **Actor:** Authenticated Teacher
- **Preconditions:** Pending AI evaluation in review queue.
- **Trigger:** Teacher opens student submission review console.
- **Main Steps:**
  1. System displays original student submission (essay text or audio recording) alongside AI evaluation and criterion scores.
  2. Teacher reviews AI output:
     - **Approve:** Endorses AI evaluation without change.
     - **Edit:** Modifies specific band scores or amends text suggestions.
     - **Reject / Reassess:** Flags invalid AI reasoning and requests re-evaluation.
     - **Add Comments:** Appends personalized human encouragement and instructional notes.
  3. System records final evaluation in `public.feedback`, preserving both original AI output and teacher adjustments.
- **Business Rules:** Teacher edits must never overwrite or delete the original AI assessment record in `public.assessment_results`.
- **Expected Result:** Academic quality assured before feedback reaches student.

---

### WF-14: Teacher Pedagogical Intervention
- **Actor:** Authenticated Teacher
- **Preconditions:** Teacher identifies student struggling with a concept or pacing.
- **Trigger:** Teacher executes intervention from student console.
- **Main Steps:**
  1. Teacher selects intervention type:
     - Assign targeted remedial practice.
     - Recommend revisiting specific curriculum lesson.
     - Request mandatory reassessment.
     - Override AI recommendation or trigger roadmap regeneration.
  2. Teacher enters mandatory rationale for intervention.
  3. System logs intervention and adjusts student's active roadmap.
- **Expected Result:** Human expertise guides AI adaptation with auditable rationale.

---

### WF-15: Assignment & Class Homework Management
- **Actor:** Authenticated Teacher
- **Preconditions:** Active class cohort.
- **Trigger:** Teacher creates homework assignment.
- **Main Steps:**
  1. Teacher specifies title, description, IELTS skill, task type, due date, and rubric template.
  2. Teacher links assignment to relevant curriculum lesson.
  3. System creates assignment in `public.assignments`.
  4. Assignment published to all enrolled class members in `public.class_members`.
  5. System tracks submission completion against deadline.
- **Expected Result:** Structured homework assigned and tracked across cohort.

---

## PART 3: ADMINISTRATOR BUSINESS WORKFLOWS

### WF-16: Curriculum & Course Management
- **Actor:** System Administrator
- **Preconditions:** Admin privileges (`role = 'admin'`).
- **Trigger:** Admin curates learning content.
- **Main Steps:**
  1. Admin manages course hierarchy: Courses (`IELTS 5.5–6.5`), Modules (A through F), Lessons, and Learning Objectives.
  2. Admin maps structured lessons to source textbook provenance `(filename, page_start, page_end)`.
  3. Admin reviews lesson content, attached handouts, and check-for-understanding exercises.
  4. Admin controls publication status (`DRAFT`, `PUBLISHED`, `ARCHIVED`).
- **Expected Result:** Versioned, accredited curriculum deployed to platform.

---

### WF-17: Assessment Bank & Blueprint Management
- **Actor:** System Administrator
- **Preconditions:** Admin privileges.
- **Trigger:** Admin curates diagnostic and practice items.
- **Main Steps:**
  1. Admin manages question repository: Question text, skill, question type, difficulty, answer keys, explanations, and distractor traps.
  2. Admin defines assessment blueprints (e.g. 40-question Reading test structure).
  3. AI-generated questions are flagged with `provenance = 'AI_GENERATED'` and require validation before use in high-stakes placement.
- **Expected Result:** Calibrated, high-integrity assessment item bank.

---

### WF-18: Knowledge Base Management & Ingestion Pipeline
- **Actor:** System Administrator
- **Preconditions:** Admin privileges, server-side tools.
- **Trigger:** Ingesting new IELTS textbooks or updating reference chunks.
- **Main Steps:**
  1. Admin oversees the 15-step transformation pipeline for the 6 IELTS source PDFs.
  2. System extracts text, segments chunks, indexes vector spaces, and verifies metadata completeness.
  3. Vector collection boundaries strictly enforced (`local` ONNX vs `v2` Gemini).
  4. System preserves original raw PDFs in `data/ielts_materials/`.
- **Expected Result:** Grounded, traceable knowledge base powering hybrid RAG.

---

### WF-19: AI System Configuration & Telemetry Monitoring
- **Actor:** System Administrator
- **Preconditions:** Admin privileges.
- **Trigger:** Admin audits AI performance, costs, and quality.
- **Main Steps:**
  1. Admin inspects live telemetry in `public.ai_usage_logs`: Token counts, latency distributions, failure rates, and estimated USD costs.
  2. Admin monitors prompt templates, active generation model (`gemini-3.5-flash`), and embedding versions.
  3. Admin reviews AI evaluation agreement benchmarks against human teacher grading.
- **Security Rules:** API keys and provider secrets must remain server-side and never be exposed in UI.
- **Expected Result:** Safe, cost-effective, high-quality AI operations.

---

### WF-20: Platform Security Administration & Audit Logging
- **Actor:** System Administrator
- **Preconditions:** Admin privileges.
- **Trigger:** Privileged system action or routine security audit.
- **Main Steps:**
  1. Admin manages user accounts and assigns roles (`student`, `teacher`, `admin`).
  2. System enforces database trigger guard `protect_privileged_role_assignment`.
  3. System logs all sensitive operations (role changes, curriculum publication, security exceptions) to `public.audit_logs`.
  4. Admin reviews audit trail for unauthorized access attempts or policy violations.
- **Expected Result:** Multi-tenant isolation, data governance, and regulatory compliance maintained.

---

### WF-21: Blueprint-Based Randomized Assessment & Question Security Lifecycle
- **Actor:** Student, System (AssessmentEngine), Teacher, System Administrator
- **Preconditions:** Authenticated student account, active blueprint (`BP-QUICK-30M-V1`), verified question bank in Supabase Cloud.
- **Trigger:** Student initiates or resumes the 30-Minute IELTS Quick Placement Test (`POST /api/v1/assessment/placement/start`).
- **Main Steps:**
  1. **Idempotent Form Check:** System inspects `public.assessment_forms` for an existing unexpired, unsubmitted attempt. If present, returns that exact form (Form Immutability: page refresh or reconnection preserves identical questions and timer).
  2. **Exposure Filtering & Group Selection:**
     - System loads `BP-QUICK-30M-V1` (Listening 6m, Reading 7m, Writing 9m, Speaking 8m).
     - System queries `public.student_question_exposures` for the student's history.
     - System selects 1 Listening section group (4 dependent questions preserved intact, 1 Easy, 2 Medium, 1 Hard), 1 Reading passage group (4 dependent questions preserved intact, 1 Easy, 2 Medium, 1 Hard), 1 Writing essay prompt, and 1 Speaking set (Part 1, Part 2, Part 3 preserved intact).
     - If candidate pool is insufficient, system raises `InsufficientQuestionPoolError` (status 422).
  3. **Option Scrambling & Anti-Leak Sanitization:**
     - Multiple-choice options are shuffled deterministically per form seed.
     - System persists internal mapping in `option_order_map`.
     - System sanitizes form response: completely strips `answer_key`, `explanation`, and `option_order_map` before returning payload to frontend.
  4. **Student Testing & Submission:**
     - Student completes 4 sections within 30-minute countdown window.
     - Student submits responses (`POST /api/v1/assessment/placement/submit`).
     - System translates scrambled option selections back to canonical keys and computes objective scores.
     - System evaluates Writing and Speaking against IELTS 4-criteria rubrics.
     - System calculates Overall Band score applying official IELTS 0.5 rounding rule.
  5. **Exposure & Result Persistence:**
     - System logs exposed questions in `public.student_question_exposures`.
     - System updates form status to `GRADED` and unseals post-submission explanations and PDF page citations.
  6. **Administrative Auditing:**
     - Any admin viewing of secret answer keys or deactivation of compromised items logs an immutable record in `public.admin_question_audit_logs`.
- **Expected Result:** Anti-leak, verifiable, individualized 30-minute assessment with 100% pedagogical consistency and exam security.

---

### WF-22: Course Purchase, Welcome Voucher & Dual Entitlement Activation
- **Actor:** Visitor, Student, Payment Gateway Adapter, Enrollment Service
- **Preconditions:** Registered user account on ZIM WEB platform.
- **Trigger:** Registration completed, or student initiates course enrollment checkout.
- **Main Steps:**
  1. **Automatic Welcome Voucher Issuance:**
     - Upon account registration, system automatically issues a 10% discount voucher (`WELCOME10-XXXXXX`) valid for 7 days.
     - Issuance does NOT depend on completing the placement test.
  2. **Course Selection & Class Capacity Verification:**
     - Student selects course (`CRS-IELTS-55-65`) and target cohort class (e.g. `IELTS-5565-A`).
     - System queries `public.class_members` and verifies class capacity. If active student count $\ge 8$, enrollment into cohort is rejected (`CLASS_CAPACITY_EXCEEDED`).
  3. **Idempotent Checkout Execution:**
     - Student submits checkout with optional voucher code and unique client-generated `idempotency_key`.
     - System verifies idempotency in `public.payment_transactions`. If key exists, returns existing transaction without double charging or duplicate rows.
     - System applies 10% discount (6,900,000 VND $\to$ 6,210,000 VND) and marks voucher as used.
  4. **Cryptographic Activation & Dual Entitlement:**
     - System generates plain activation credential (`ACT-XXXXXX`) and stores its SHA-256 hash in `public.activation_credentials`.
     - System creates or updates active entitlement in `public.course_enrollments` (`ai_classroom_enabled: true`, `teacher_classroom_enabled: true`).
     - Student profile is synchronized into `public.class_members`.
- **Expected Result:** Secure, non-reusable course entitlement activating both Teacher-Led Classroom and Personal AI Classroom.

---

### WF-23: Academic Intelligence Synthesis & Weekly Teacher Planning
- **Actor:** Student, AI Tutoring Engine, Assigned Teacher
- **Preconditions:** Active course enrollment, learning events stream.
- **Trigger:** Student practices on AI Classroom, attends live Zoom class, or weekly reporting cycle triggers.
- **Main Steps:**
  1. **Learning Events Ingestion (19 Pipeline Attributes):**
     - Every student practice, quiz, essay evaluation, or attendance is logged to `public.student_learning_events` with skill, activity type, content ID, session ID, duration, score, and confidence level.
  2. **Academic Intelligence Synthesis:**
     - System aggregates event history, error patterns in `student_mistakes`, and IELTS rubric feedback.
     - System computes skill proficiency, practice frequency, and overall assessment confidence score.
  3. **Weekly Teacher Summary Generation:**
     - System generates weekly report in `public.weekly_teacher_reports` for assigned teacher.
     - Automatically segments students into 4 groups: *Progressing well*, *Insufficient engagement*, *Incomplete homework*, and *Approaching exam date*.
     - Synthesizes class-wide recurring weaknesses (e.g. Sentence Fragments in Task 2) with exact ZIM textbook page citations.
     - Proposes actionable pedagogical interventions for upcoming live classes.
  4. **Teacher Authority & Audited Overrides:**
     - Teacher reviews AI provisional evaluations and student evidence.
     - If teacher modifies a score or pedagogical plan, teacher must enter a mandatory audited reason.
     - Overrides are permanently recorded in `public.teacher_interventions` without deleting the original AI recommendation.
- **Expected Result:** Unified academic intelligence connecting student AI practice with teacher instructional leadership.

---

### WF-24: Admin Class Scheduling & AI-Assisted Student Allocation
- **Actor:** Admin, Student, AI Allocation Engine
- **Preconditions:** Approved course baseline, qualified teacher pool.
- **Trigger:** Admin creates and publishes class timetable, or student initiates course enrollment.
- **Main Steps:**
  1. **Admin Class Creation & Conflict Verification:**
     - Admin defines class name, course reference, primary teacher, maximum capacity (8 students), and structured recurring timetable (`days`, `start_time`, `end_time`, `timezone: "Asia/Ho_Chi_Minh"`).
     - System executes `check_teacher_schedule_conflict()`. If teacher is already assigned to another class during overlapping hours, the request is rejected with 409 `TEACHER_SCHEDULE_CONFLICT`.
     - Class is stored in `public.classes` with `is_published: true`.
  2. **Student Class Discovery & Temporary Seat Hold:**
     - Student queries `/api/v1/classes/available/{course_id}`.
     - System calculates real-time available seats: `max_students - (active_enrolled + active_reservations)`.
     - Student selects class, triggering a 15-minute seat reservation in `public.enrollment_reservations`.
     - If class is at capacity (8/8), reservation is rejected with 409 `CLASS_FULL` and student can join `public.class_waitlist_entries`.
  3. **AI Allocation Recommendations (Human Approval Gate):**
     - AI analyzes student placement band, target exam date, preferred availability windows vs. class capacities and teacher qualifications.
     - Engine outputs a structured proposal (`ASSIGN_EXISTING`, `OPEN_NEW_CLASS`, `REDISTRIBUTE_STUDENTS`, or `WAITLIST`) with compatibility score and human-readable explanation into `public.class_allocation_recommendations` (`status = 'PROPOSED'`).
     - AI cannot autonomously enroll or publish.
     - Admin reviews recommendation via `/api/v1/classes/ai-allocation/review` with full authority to `APPROVE`, `OVERRIDE` (reassign to alternate class), or `REJECT`.
- **Expected Result:** Predefined, non-fragmented class schedules, anti-overbooking seat holds, and human-supervised AI allocation.

---

### WF-25: Controlled Class Transfer & Zoom Access Lifecycle
- **Actor:** Admin, Enrolled Student
- **Preconditions:** Student actively enrolled in source class; target class has available capacity.
- **Trigger:** Student requests schedule change due to personal or academic schedule conflict.
- **Main Steps:**
  1. **Transfer Request & Validation:**
     - Admin inputs student ID, source class ID, target class ID, and mandatory justification reason via `/api/v1/classes/transfer`.
     - System verifies source and target classes belong to the same course.
     - System verifies target class available seats $\ge 1$. If target class has 8 enrolled students, transfer is rejected with 409 `TARGET_CLASS_FULL`.
  2. **Roster & Zoom Access Modification:**
     - Student membership in `public.class_members` is updated from source to target class.
     - Course enrollment reference in `public.course_enrollments` is updated.
     - Old Zoom meeting access is revoked (`old_zoom_revoked: true`).
     - New Zoom meeting credentials (join URL, meeting ID, passcode) are granted (`new_zoom_granted: true`).
  3. **Historical Data Preservation Guarantee:**
     - Historical attendance records in `public.attendance_records` and homework submissions in `public.assignment_submissions` remain linked to their original source class and lesson IDs.
     - Zero historical educational evidence is erased or re-attributed.
  4. **Audit Logging:**
     - System writes immutable transfer record to `public.class_transfer_history` containing `(student_id, source_class_id, target_class_id, transferred_by, reason, transferred_at)`.
- **Expected Result:** Seamless, secure class transfer preserving 100% of student learning history with synchronized Zoom access control.



