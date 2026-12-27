# ZIM WEB — PRODUCT REQUIREMENTS DOCUMENT (PRD)
## PRODUCT BASELINE V1.2

**Product:** ZIM WEB  
**Product Category:** AI-Personalized IELTS Learning Platform  
**Product Owner:** User  
**System Architect:** ChatGPT  
**Engineering Agent:** Antigravity (Google DeepMind)  
**Product Baseline:** V1.2 (Hybrid Learning Operations & Academic Intelligence)  
**Initial Course:** IELTS 5.5–6.5  
**Learning Scope:** Listening, Reading, Writing, Speaking  
**Operating Model:** Teacher-Led Classroom + Personal AI Classroom + Academic Intelligence  
**Status:** APPROVED PRODUCT BASELINE — CANONICAL SPECIFICATION  
**Date:** 2026-11-23  

---

# 1. PRODUCT VISION & THREE CONNECTED SYSTEMS

ZIM WEB is an AI-personalized IELTS learning platform that combines artificial intelligence and human teaching expertise to deliver individualized, adaptive learning experiences.

The platform operates across three connected systems:

1. **Teacher-Led Classroom:** Scheduled online cohort classes operated by human teachers. Strictly max 8 students per class (9 roster limit including teacher). Integrated with authorized Zoom meeting rooms, attendance tracking, lesson resource center, and post-lesson quizzes. Timetables are anchored in `Asia/Ho_Chi_Minh`.
2. **Personal AI Classroom:** Individual AI-assisted learning available on demand 24/7, operating completely independently of scheduled teacher class times. Features an Exam-Aware Adaptive Study Plan with days remaining countdown and balanced skill retention (never abandoning stronger skills without justification).
3. **Academic Intelligence:** A centralized learning analytics and teaching-planning system connecting student activity, AI preliminary evaluations, and teacher decisions. AI evaluations remain provisional; teachers hold instructional primacy and can override AI scores with mandatory audited reasons.

$$\text{\bf Assess} \longrightarrow \text{\bf Entitle} \longrightarrow \text{\bf Teacher Class} \longleftrightarrow \text{\bf Academic Intelligence} \longleftrightarrow \text{\bf AI Class} \longrightarrow \text{\bf Supervised Reassessment}$$

The central product differentiator is the shared educational evidence connecting AI learning telemetry, student practice submissions, and teacher pedagogical planning.

---

# 2. APPROVED PRODUCT BASELINE DECISIONS

The following foundational decisions are fixed and authoritative:

| Category | Approved Baseline V1.2 Decision |
| :--- | :--- |
| **Product Model** | **Hybrid Learning Operations** (Teacher-Led Classroom + Personal AI Classroom + Academic Intelligence). |
| **Cohort Capacity** | **Strictly max 8 students per class** (Total roster limit: 8 students + 1 teacher = 9). |
| **Timetable & Timezone** | Scheduled classes use `Asia/Ho_Chi_Minh` (e.g. Mon, Wed, Fri 19:00–21:00). |
| **Meeting Security** | Zoom credentials accessible only to actively entitled students and assigned teachers (403 Forbidden for unentitled users). |
| **Welcome Voucher** | **Automatic 10% voucher valid for 7 days** issued upon registration (does NOT depend on placement test). |
| **Course Purchase** | Server-side verified checkout with **idempotency key**, discount calculation (6.9M → 6.21M VND), and dual entitlement activation. |
| **Activation Security** | Activation credentials cryptographically hashed with `sha256(code)`, strictly non-reusable. |
| **Learning Pipeline** | Granular learning events logging **all 19 mandatory pipeline attributes** with distinct session IDs. |
| **Exam-Aware Planning** | Adaptive plan calculating exact days remaining until declared exam date with **Balanced Skill Retention**. |
| **Teacher Authority** | AI evaluations are provisional; teachers inspect original student evidence and submit **audited score overrides**. |
| **Academic Analytics** | **Weekly Teacher Summary** categorizing students into progressing well, insufficient engagement, incomplete homework, and approaching exam. |
| **Assessment Engine** | Blueprint-based randomized placement assessment (`BP-QUICK-30M-V1`), 22 questions, anti-leak isolation, zero-knowledge answer key security. |
| **Database Integrity** | **54 public tables, 100% RLS enabled** on Supabase Cloud (`nyljdgkmmfuthfioyscx`). |

---

# 3. PRODUCT OBJECTIVES

## 3.1 Student Objectives
1. Understand current IELTS proficiency with empirical diagnostic breakdown.
2. Identify strengths, weaknesses, and sub-skill gaps across all four skills.
3. Receive a personalized, grounded AI consultation explaining learning priorities.
4. Obtain an individualized, actionable 5-level learning roadmap.
5. Study curriculum lessons calibrated to their current band level.
6. Practice targeted drills focused on recurring mistake categories.
7. Receive prompt, meaningful feedback and evidence-backed explanations.
8. Track progress over time across macro band scores and micro sub-skills.
9. Understand what to study next and the pedagogical reason why.

## 3.2 Teacher Objectives
1. Monitor assigned student cohorts with complete peer isolation.
2. Inspect comprehensive student profiles, diagnostic baselines, and roadmaps.
3. Review AI-generated assessments (Writing essays and Speaking transcripts).
4. Edit, approve, or reject AI feedback with professional commentary.
5. Create and assign targeted homework and practice activities.
6. Monitor student learning pace, submission deadlines, and dropout risks.
7. Intervene when AI recommendations diverge from student needs.
8. Maintain academic rigor, institutional standards, and instructional consistency.

## 3.3 Administrator Objectives
1. Manage users, roles, and access controls with strict auditability.
2. Author and publish courses, modules, lessons, and learning resources.
3. Manage teacher-student cohort rosters and class allocations.
4. Curate assessment blueprints, question banks, and validation workflows.
5. Oversee AI configurations, prompt versions, and knowledge base ingestion.
6. Monitor AI evaluation quality, token consumption, latency, and operational costs.
7. Audit security events, privileged operations, and data access records.
8. Maintain content versioning, editorial review, and release management.

---

# 4. USER ROLES & AUTHORIZATION MATRIX

| Role | Authorized Capabilities | Strict Prohibitions |
| :--- | :--- | :--- |
| **Student** | • Manage own profile, targets, and exam date.<br>• Complete placement and periodic tests.<br>• Consult AI Tutor and view personalized roadmap.<br>• Access published lessons and practice sets.<br>• Submit Writing essays and Speaking audio.<br>• View own grades, teacher feedback, and mistake history. | • Access other students' data (peer isolation).<br>• Modify assessment rubrics or answer keys.<br>• Alter user roles or escalate privileges.<br>• View unpublished or draft curriculum.<br>• Overwrite teacher-reviewed grades.<br>• Delete submitted exam objects from storage. |
| **Teacher** | • View assigned students and class cohorts.<br>• Inspect student learning profiles and roadmaps.<br>• Review and grade Writing/Speaking submissions.<br>• Approve, edit, or reject AI evaluations.<br>• Assign homework and create class materials.<br>• Trigger manual roadmap regeneration or intervention. | • Access students outside assigned classes.<br>• Silently overwrite original AI evaluation logs.<br>• Self-assign administrative privileges.<br>• Publish global courses without admin approval.<br>• Bypass multi-tenant class boundaries. |
| **Admin** | • Global user and role management.<br>• Manage curriculum, courses, and lessons.<br>• Curate assessment bank and blueprints.<br>• Ingest and re-index PDF knowledge collections.<br>• Monitor AI tokens, latencies, and costs.<br>• Review security audit logs and system telemetry. | • Bypass database Row Level Security (RLS).<br>• Expose server-side API keys to frontend.<br>• Execute un-audited destructive SQL commands.<br>• Modify raw IELTS source PDF documents. |

---

# 5. SPECIALIZED AI ENGINES SPECIFICATION

The platform decouples AI tutoring capabilities into 7 specialized functional engines:

```
                   ┌──────────────────────────────────────┐
                   │       ZIM WEB AI ORCHESTRATION       │
                   └──────────────────┬───────────────────┘
                                      │
         ┌───────────────┬────────────┴───┬───────────────┬───────────────┐
         ▼               ▼                ▼               ▼               ▼
   ┌───────────┐   ┌───────────┐    ┌───────────┐   ┌───────────┐   ┌───────────┐
   │   AI-01   │   │   AI-02   │    │   AI-03   │   │   AI-04   │   │   AI-05   │
   │Assessment │   │Consulting │    │  Roadmap  │   │ AI Tutor  │   │ Test Gen  │
   │  Engine   │   │  Engine   │    │  Engine   │   │  Engine   │   │  Engine   │
   └───────────┘   └───────────┘    └───────────┘   └───────────┘   └───────────┘
         │                                                        │
         ├────────────────────────────────────────────────────────┤
         ▼                                                        ▼
   ┌───────────┐                                            ┌───────────┐
   │   AI-06   │                                            │   AI-07   │
   │ Adaptive  │                                            │AI Quality │
   │ Learning  │                                            │Evaluation │
   └───────────┘                                            └───────────┘
```

1. **AI-01: Assessment Engine:**
   - Evaluates objective answers (deterministic matching for L/R).
   - Evaluates Writing across Task Response, Coherence/Cohesion, Lexical Resource, and Grammatical Range/Accuracy.
   - Evaluates Speaking transcripts across Fluency/Coherence, Lexical Resource, and Grammatical Range.
   - Flags audio pronunciation limitations explicitly (`NOT_ASSESSED` from text).
   - Emits confidence levels and review status (`PROVISIONAL_AI`, `TEACHER_REVIEWED`).
2. **AI-02: Consultation Engine:**
   - Interprets diagnostic assessment results.
   - Explains strengths, weaknesses, and sub-skill bottlenecks in natural language.
   - Recommends study hours per week and pace (Intensive, Standard, Relaxed).
   - Strictly abstains from making false guarantees on target bands or completion dates.
3. **AI-03: Roadmap Engine:**
   - Generates 5-level hierarchical learning roadmaps (Course, Phase, Week, Day, Lesson).
   - Maps student band gap to curriculum modules.
   - Preserves complete version history, change rationales, and teacher approval flags.
4. **AI-04: Tutor Engine:**
   - Provides multi-turn conversational tutoring grounded in 1,061 IELTS knowledge chunks.
   - Enforces 100% verified textbook citations `[Doc: ... Page: ...]`.
   - Executes honest abstention on out-of-corpus queries (e.g. non-IELTS topics).
   - Adapts pedagogical explanations to the student's current proficiency band.
5. **AI-05: Test Generation Engine:**
   - Generates skill-specific drills and practice sets.
   - Generates targeted exercises based on the student's personal mistake history.
   - Calibrates difficulty (Beginner, Intermediate, Advanced) and emits answer keys.
6. **AI-06: Adaptive Learning Engine:**
   - Detects repeated errors, skill stagnation, and learning schedule deviations.
   - Recommends remedial lessons and adjusts practice difficulty.
   - Triggers roadmap review or reassessment when criteria are met.
7. **AI-07: AI Quality Evaluation Engine:**
   - Runs automated regression benchmarks against teacher-reviewed gold standard datasets.
   - Measures inter-rater agreement between AI scores and human examiner scores.
   - Detects citation hallucinations, unsupported feedback, and scoring drift.

---

# 6. INITIAL COURSE ARCHITECTURE: IELTS 5.5–6.5

The baseline course is specifically engineered to bridge students from B2 (Band 5.5) to C1 threshold (Band 6.5) across all four skills:

```
┌──────────────────────────────────────────────────────────────────────────────┐
│                  COURSE: IELTS 5.5–6.5 (BAND JUMP MASTERCLASS)               │
├──────────────────────────────────────────────────────────────────────────────┤
│  MODULE A: Foundation & Diagnostic Recovery                                  │
│  - Academic grammar foundations (Compound-complex syntax, passive voice)     │
│  - Core vocabulary foundations (Academic Word List, topical collocations)    │
│  - Error remediation from diagnostic placement assessment                    │
├──────────────────────────────────────────────────────────────────────────────┤
│  MODULE B: Listening Development                                             │
│  - Recognizing paraphrases & distraction traps                               │
│  - Section 1 & 2: Form/table completion, map/diagram labeling                │
│  - Section 3 & 4: Multiple choice, matching, academic lecture tracking       │
├──────────────────────────────────────────────────────────────────────────────┤
│  MODULE C: Reading Development                                               │
│  - Skimming, scanning, and evidence location techniques                      │
│  - True / False / Not Given & Yes / No / Not Given logic traps               │
│  - Matching headings & matching information strategies                       │
│  - Time management under 60-minute examination constraints                   │
├──────────────────────────────────────────────────────────────────────────────┤
│  MODULE D: Writing Development                                               │
│  - Task 1: Describing trends, comparisons, diagrams, and process flows       │
│  - Task 2: 4-paragraph essay model (Introduction, 2 Body, Conclusion)        │
│  - Cohesion & coherence: Topic sentences, cohesive devices, logical flow     │
│  - Lexical precision & avoiding common Vietnamese-English transfer errors    │
├──────────────────────────────────────────────────────────────────────────────┤
│  MODULE E: Speaking Development                                              │
│  - Part 1: Fluency, natural response extension, avoiding short answers       │
│  - Part 2: 2-minute cue card strategy (Past-Present-Future structure)        │
│  - Part 3: Abstract thematic discussions, speculative language, justification│
│  - Audio recording practice & phonetic self-review                           │
├──────────────────────────────────────────────────────────────────────────────┤
│  MODULE F: Integrated IELTS Practice & Mock Tests                            │
│  - Timed multi-skill practice drills                                         │
│  - Full IELTS Mock Examination simulation                                    │
│  - Longitudinal performance analysis and pre-exam adaptation                 │
└──────────────────────────────────────────────────────────────────────────────┘
```

---

# 7. SIX-PDF CONTENT TRANSFORMATION PIPELINE

The platform preserves the original 6 source PDFs in `data/ielts_materials/`:
1. `IELTS_Writing_Masterclass_8_5.pdf`
2. `IELTS_Speaking_Masterclass_8.5.pdf`
3. `IELTS_Listening_Masterclass_8.5.pdf`
4. `IELTS_Reading_Masterclass_8.5.pdf`
5. `IELTS_Grammar_Masterclass_8.5.pdf`
6. `IELTS_Speaking_Master_Plan.pdf`

### 15-Step Transformation Pipeline:
1. **Source Inventory:** Verify SHA-256 integrity and file discovery.
2. **Text Extraction:** Extract clean text and page boundaries.
3. **Extraction Audit:** Verify extraction completeness (>95% text density).
4. **Targeted OCR:** Apply OCR only where scanned tables or diagrams occur.
5. **Structural Parsing:** Segment text by chapter, section, and subtopic headers.
6. **IELTS Skill Mapping:** Classify chunks into Listening, Reading, Writing, Speaking, Grammar, Vocabulary.
7. **Objective Extraction:** Derive discrete, testable learning objectives per section.
8. **Curriculum Synthesis:** Group sections into Modules A through F.
9. **Exemplar Extraction:** Extract model essays, cue card speeches, and passage examples.
10. **Assessment Bank Extraction:** Separate exercises, question prompts, and answer keys.
11. **Provenance Linking:** Link every generated lesson and exercise to `(filename, page_start, page_end)`.
12. **Vector Indexing:** Embed chunks into ChromaDB with deterministic IDs and metadata.
13. **Duplicate De-duplication:** Eliminate redundant text overlaps.
14. **Pedagogical Review:** Submit structured lessons for teacher/admin review.
15. **Versioned Publication:** Publish approved curriculum to Supabase Cloud tables.

### 15 Mandatory Metadata Attributes:
`document_id`, `document_name`, `document_version`, `page_start`, `page_end`, `skill`, `topic`, `subtopic`, `learning_objective`, `difficulty`, `lesson_id`, `module_id`, `content_type`, `approval_status`, `extraction_status`.

---

# 8. CURRENT IMPLEMENTATION STATUS & GAP ANALYSIS

| Component / Workflow | Baseline V1.0 Requirement | Code / DB Implementation | Status |
| :--- | :--- | :--- | :---: |
| **WF-01: Onboarding** | Collect goals, pace, exam date; separate self-reported band. | `auth_service.py`, `student_learning_profiles` | **`VERIFIED`** |
| **WF-02: Placement** | Mandatory 4-skill diagnostic test; no zero inference on partial. | DB schema deployed (`placement_assessments`) | **`PARTIALLY VERIFIED`** |
| **WF-03: Consultation**| AI consultation explaining strengths/weaknesses; no false promises. | `tutor_service.py` chat backend | **`PARTIALLY VERIFIED`** |
| **WF-04: Roadmap** | 5-level hierarchical roadmap (Course → Lesson); versioned. | DB schema deployed (`learning_paths`) | **`PARTIALLY VERIFIED`** |
| **WF-05: Daily Learning**| Student dashboard with today's tasks, deadlines, progress. | APIs in `app.py`; UI in Mission 6 | **`PARTIALLY VERIFIED`** |
| **WF-06: Practice** | Exercises preserving attempt, time, question version, correctness. | Table `practice_attempts` deployed | **`PARTIALLY VERIFIED`** |
| **WF-07: Writing** | 4-criteria rubric; AI draft + teacher approval without overwrite. | `tutor_service.evaluate_writing`, `feedback` table | **`VERIFIED`** |
| **WF-08: Speaking** | Audio storage, transcript eval, pronunciation limitation notice. | `speaking-audio` bucket, `evaluate_speaking` | **`VERIFIED`** |
| **WF-09: Mistakes** | Longitudinal mistake tracker classified by skill and category. | DB design established; endpoint pending | **`PLANNED`** |
| **WF-10: Mock Tests** | Periodic full tests; clearly distinguish estimated vs official band. | Modules F in curriculum design | **`PLANNED`** |
| **WF-11: Teacher Dash**| Teacher monitoring assigned cohorts only; peer isolation. | DB RLS `is_class_teacher()`; API verified | **`VERIFIED`** |
| **WF-12: Student Monitor**| Teacher inspects student profile, roadmap, and submissions. | APIs in `app.py`; UI in Mission 6 | **`PARTIALLY VERIFIED`** |
| **WF-13: Review AI** | Teacher approves/edits AI grade; preserves original AI output. | `assessment_results` preserves assessor role | **`VERIFIED`** |
| **WF-14: Intervention** | Teacher overrides AI roadmap/task with recorded rationale. | DB schema ready; API endpoint pending | **`PLANNED`** |
| **WF-15: Assignments** | Teacher assigns homework linked to curriculum and deadlines. | `assignments` table, `create_assignment` API | **`VERIFIED`** |
| **WF-16: Curriculum** | Admin manages courses, modules, lessons; IELTS 5.5–6.5 initial. | Tables `courses`, `lessons`; seeded in DB | **`VERIFIED`** |
| **WF-17: Question Bank**| Admin manages questions, difficulty, answer keys, blueprints. | Schema deployed; authoring UI pending | **`PARTIALLY VERIFIED`** |
| **WF-18: Knowledge Base**| Ingestion management, chunk metadata, PDF preservation. | 1,061 Chroma chunks; `knowledge_service.py` | **`VERIFIED`** |
| **WF-19: AI Management**| Telemetry, token counts, cost tracking, model versions. | `ai_usage_logs` live table; Gemini 3.5 Flash | **`VERIFIED`** |
| **WF-20: Admin Audit** | RBAC enforcement, audit trail of sensitive operations. | `audit_logs` table, role trigger guard | **`VERIFIED`** |

---

# 9. AI & TEACHER CONTROL GOVERNANCE POLICY

```
┌─────────────────────────────────────────────────────────────────────────────┐
│                       CONTROL & APPROVAL BOUNDARIES                         │
├─────────────────────────────────────────────────────────────────────────────┤
│  AI AUTONOMOUS ACTIONS (Permitted without human approval):                  │
│  - Explain educational content and IELTS concepts.                          │
│  - Recommend personalized practice exercises based on mistake patterns.     │
│  - Generate draft assessments for student Writing and Speaking practice.    │
│  - Suggest roadmap revisions based on learning velocity.                    │
│  - Summarize diagnostic strengths, weaknesses, and progress metrics.        │
├─────────────────────────────────────────────────────────────────────────────┤
│  TEACHER APPROVAL REQUIRED (Mandatory human checkpoint):                    │
│  - Final official grades on teacher-assigned homework.                      │
│  - Overriding or editing AI-generated band scores and feedback.             │
│  - Manual interventions altering a student's assigned learning roadmap.     │
│  - Publication of teacher-created classroom materials.                      │
├─────────────────────────────────────────────────────────────────────────────┤
│  ADMIN APPROVAL REQUIRED (Highest governance tier):                         │
│  - Publishing new official curriculum courses, modules, or lessons.         │
│  - Modifying official assessment blueprints and evaluation rubrics.         │
│  - AI model provider, embedding version, or system prompt modifications.    │
│  - Assigning privileged user roles (`teacher`, `admin`).                    │
│  - Production database schema migrations or security policy adjustments.    │
└─────────────────────────────────────────────────────────────────────────────┘
```

---

# 10. PRODUCT SUCCESS METRICS

The platform evaluates success through empirical, behavioral metrics:
1. **Diagnostic Completion Rate:** Percentage of onboarded students completing the mandatory 4-skill placement test.
2. **Roadmap Activation Rate:** Percentage of students actively pursuing their 5-level roadmap.
3. **Daily / Weekly Active Learners:** Engagement frequency across curriculum lessons and practice drills.
4. **Sub-Skill Mastery Velocity:** Rate of reduction in recurring error patterns recorded in the mistake tracker.
5. **AI Evaluation Reliability:** Correlation between AI rubric scores and teacher-approved scores (>0.85 Pearson $r$).
6. **Teacher Intervention Rate:** Percentage of AI evaluations requiring human correction (targeting <15%).
7. **Citation Precision:** Zero hallucinated citations in grounded RAG tutor responses.
8. **AI Cost Efficiency:** Operational inference cost maintained under \$0.05 per active student study session.

---

# 11. NON-GOALS FOR INITIAL RELEASE

To preserve focus and engineering rigor, the following are explicitly out of scope for V1.0:
- Unsupervised autonomous AI grading for high-stakes official IELTS certification.
- Guaranteed band score marketing claims.
- Automated unreviewed publication of third-party courseware.
- Unrestricted teacher access to cross-cohort student data.
- Direct acoustic pronunciation grading without a validated speech-to-phoneme audio pipeline.

---

# 12. THE THREE CORE QUESTIONS PRINCIPLE

Every system capability in ZIM WEB must directly contribute to answering three fundamental questions for each student at any point in time:

$$\begin{aligned}
\text{\bf Question 1:} & \quad \text{What does this student currently know?} \\
\text{\bf Question 2:} & \quad \text{What should this student learn next?} \\
\text{\bf Question 3:} & \quad \text{What empirical evidence demonstrates that the student is improving?}
\end{aligned}$$

---

# 13. BLUEPRINT-BASED RANDOMIZED ASSESSMENT & QUESTION SECURITY

To prevent test exposure, answer sharing, and question memorization, the IELTS Quick Placement Test (30 minutes) does not use a single fixed question set for all students, nor does it use unrestricted random selection.

### 13.1 Blueprint Specification (`BP-QUICK-30M-V1`)
- **Total Duration:** Exactly 30 minutes.
- **Skill Breakdown:**
  - **Listening:** 6 minutes (1 Section stimulus + 4 dependent questions; difficulty mix: 1 Easy, 2 Medium, 1 Hard).
  - **Reading:** 7 minutes (1 Passage stimulus + 4 dependent questions; difficulty mix: 1 Easy, 2 Medium, 1 Hard).
  - **Writing:** 9 minutes (1 Prompt evaluated across 4 IELTS criteria: TR, CC, LR, GRA).
  - **Speaking:** 8 minutes (1 Interview Set containing Part 1, Part 2 Cue Card, and Part 3 Discussion).

### 13.2 Group Integrity & Difficulty Parity
- **Passage/Section Preservation:** Questions dependent on an audio recording or reading passage are never separated or mixed across different stimulus texts.
- **Difficulty Parity:** Every test form maintains identical difficulty ratios and target level coverage (IELTS 5.5–6.5).

### 13.3 Zero-Knowledge Anti-Leak Security Model
- **Answer Key Isolation:** Secret `answer_key`, `explanation`, and `option_order_map` are strictly isolated on the server.
- **Pre-Submission Sanitization:** Pre-submission API endpoints return only question prompts, stimulus texts, and scrambled options.
- **Option Scrambling:** Multiple-choice options are shuffled deterministically based on form seed. Scrambled labels (A, B, C, D) are translated back to true keys only upon server-side grading.
- **Post-Submission Unsealing:** Explanations and provenance citations are unsealed only after form status transitions to `GRADED`.

### 13.4 Form Immutability & Exposure Controls
- **Idempotency on Disconnect:** Refreshing the browser or reconnecting after network loss preserves the exact same form and remaining time window.
- **Longitudinal Exposure Tracking:** Each completed attempt logs questions into `student_question_exposures` to avoid immediate repetition on re-tests.
- **Controlled Error on Insufficient Pool:** If available unexposed questions cannot fulfill blueprint constraints, the engine raises `InsufficientQuestionPoolError` (status 422).
- **Administrative Auditing:** Viewing answer keys or deactivating questions writes immutable audit logs to `admin_question_audit_logs`.

---

# 14. HYBRID LEARNING PLATFORM & ACADEMIC INTELLIGENCE (BASELINE V1.2)

### 14.1 Three Connected Learning Systems
1. **Teacher-led Classroom:** Scheduled online classes operated by human teachers, capped at max 8 active students. Integrated with dynamic Zoom links, authenticated attendance, lesson resource centers, and deterministic post-lesson quizzes.
2. **Personal AI Classroom:** 24/7 on-demand adaptive learning. Features a real-time exam countdown timer (e.g. 97 days remaining) and dynamic hours allocation balancing high-weakness skills against retention maintenance for strong skills.
3. **Academic Intelligence:** Centralized learning analytics connecting student practice, AI prelim grading, and teacher human oversight. AI generates provisional 4-criteria rubric scores, while teachers maintain mandatory-reason score overrides and generate weekly class reports.

### 14.2 Dual-Entitlement Course Activation
- Course checkout requires server-side validation with idempotency keys.
- Successful enrollment issues SHA-256 hashed activation credentials and grants dual access:
  - Teacher-Led Classroom (live classes, Zoom links, cohort roster).
  - Personal AI Classroom (unlimited 24/7 AI tutor and practice drills).
- Unauthorized or unentitled users attempting to join live classes or Zoom sessions receive HTTP 403 Forbidden.

---

# 15. ADMIN-CONTROLLED CLASS SCHEDULING & AI-ASSISTED STUDENT ALLOCATION

### 15.1 Core Scheduling Business Rules
1. **Admin Exclusive Authority:** Students never create arbitrary class schedules. Admin creates and publishes all classes with predefined recurring timetables (`days`, `start_time`, `end_time`, `timezone: "Asia/Ho_Chi_Minh"`).
2. **Course Boundary Enforcement:** Students can only view and select available classes associated with their enrolled and confirmed course.
3. **Strict Capacity Limit:** Class capacity is capped at maximum 8 active students (9 roster ceiling including the primary instructor).
4. **Race-Condition Seat Holds (`enrollment_reservations`):** 
   - During checkout, students receive a temporary 15-minute (900s) seat reservation hold.
   - Available seats are calculated in real time: $$\text{Available} = \max(0, \text{Capacity} - (\text{Enrolled} + \text{Active Holds}))$$
   - Confirmed upon verified payment; expired holds are automatically returned to the available seat pool.
5. **Class Waitlist Queue:** When a class reaches maximum capacity (8/8), eligible students can join the waitlist (`class_waitlist_entries`) with position tracking.
6. **Teacher & Student Schedule Conflict Detection:**
   - Teachers cannot be double-booked across overlapping weekly timetables.
   - Students cannot be enrolled in multiple classes that have overlapping schedules.
7. **Controlled Class Transfer Lifecycle:**
   - Admin can transfer students between classes of the same course.
   - System automatically revokes previous class Zoom access and issues new class Zoom credentials.
   - Historical records (attendance in past lessons, assignment submissions, assessment results) remain permanently bound to the original class/lesson IDs.
   - Full audit trail is recorded in `class_transfer_history`.
8. **AI-Assisted Allocation Engine:**
   - AI analyzes placement test scores, sub-skill weaknesses, target exam dates, student availability windows, class vacancies, and teacher workloads.
   - Recommends optimal class placement with compatibility scores (0–100%) and transparent, human-readable explanations.
9. **Admin Human Approval Gate:**
   - All AI allocation recommendations are created with status `PROPOSED`.
   - The AI engine is strictly prohibited from autonomously modifying student rosters, publishing classes, or altering timetables.
   - Admin must explicitly review each proposal and choose `APPROVE`, `OVERRIDE`, or `REJECT`.


