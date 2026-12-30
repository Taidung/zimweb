"""Pydantic request and response schemas for ZIM WEB API v1."""

from typing import Optional, List, Dict, Any, Literal
from pydantic import BaseModel, Field


# -----------------------------------------------------------------------------
# 1. IAM & User Profile Models
# -----------------------------------------------------------------------------
class UserProfile(BaseModel):
    id: str
    email: Optional[str] = None
    email_verified: bool = True
    full_name: str
    avatar_url: Optional[str] = None
    phone_number: Optional[str] = None
    preferred_language: str = "vi"
    account_status: str = "ACTIVE"
    roles: List[str] = ["student"]
    auth_token: Optional[str] = None


class ProfileUpdateRequest(BaseModel):
    full_name: Optional[str] = Field(default=None, min_length=1, max_length=100)
    avatar_url: Optional[str] = None
    phone_number: Optional[str] = None
    preferred_language: Optional[Literal["vi", "en"]] = None


class StudentLearningProfile(BaseModel):
    user_id: str
    current_estimated_band: Optional[float] = Field(default=None, ge=0.0, le=9.0)
    target_overall_band: Optional[float] = Field(default=None, ge=0.0, le=9.0)
    target_listening_band: Optional[float] = Field(default=None, ge=0.0, le=9.0)
    target_reading_band: Optional[float] = Field(default=None, ge=0.0, le=9.0)
    target_writing_band: Optional[float] = Field(default=None, ge=0.0, le=9.0)
    target_speaking_band: Optional[float] = Field(default=None, ge=0.0, le=9.0)
    preferred_learning_pace: Literal["INTENSIVE", "STANDARD", "RELAXED"] = "STANDARD"
    available_study_time_hours_per_week: float = 10.0
    target_examination_date: Optional[str] = None
    assessment_provenance: Literal["SELF_REPORTED", "PLACEMENT_ASSESSED", "TEACHER_VERIFIED"] = "SELF_REPORTED"


class UpdateIELTSGoalsRequest(BaseModel):
    target_overall_band: float = Field(ge=0.0, le=9.0)
    target_listening_band: Optional[float] = Field(default=None, ge=0.0, le=9.0)
    target_reading_band: Optional[float] = Field(default=None, ge=0.0, le=9.0)
    target_writing_band: Optional[float] = Field(default=None, ge=0.0, le=9.0)
    target_speaking_band: Optional[float] = Field(default=None, ge=0.0, le=9.0)
    preferred_learning_pace: Optional[Literal["INTENSIVE", "STANDARD", "RELAXED"]] = None
    target_examination_date: Optional[str] = None


# -----------------------------------------------------------------------------
# 2. Courses & Lessons Models
# -----------------------------------------------------------------------------
class CourseSummary(BaseModel):
    id: str
    title: str
    slug: str
    description: Optional[str] = None
    target_band_range: str = "5.5-6.5"
    status: str = "PUBLISHED"
    module_count: int = 0
    lesson_count: int = 0


class ModuleSummary(BaseModel):
    id: str
    course_id: str
    title: str
    order_index: int
    description: Optional[str] = None


class LessonDetail(BaseModel):
    id: str
    module_id: str
    title: str
    slug: str
    description: Optional[str] = None
    learning_objectives: List[str] = []
    primary_skill: str
    difficulty_level: str = "INTERMEDIATE"
    estimated_duration_minutes: int = 45
    content_type: str = "TEXT"
    content_body: Optional[str] = None
    publication_status: str = "PUBLISHED"
    order_index: int = 0
    resources: List[Dict[str, Any]] = []


class LessonProgressUpdateRequest(BaseModel):
    status: Literal["NOT_STARTED", "STARTED", "COMPLETED"]
    progress_percent: float = Field(ge=0.0, le=100.0)
    time_spent_seconds: int = Field(default=0, ge=0)


# -----------------------------------------------------------------------------
# 3. Classroom & Assignments Models
# -----------------------------------------------------------------------------
class ClassSummary(BaseModel):
    id: str
    name: str
    code: str
    course_id: Optional[str] = None
    primary_teacher_id: str
    primary_teacher_name: Optional[str] = None
    status: str = "ACTIVE"
    student_count: int = 0
    max_students: int = 25


class ClassJoinRequest(BaseModel):
    code: str = Field(min_length=4, max_length=20)


class AssignmentDetail(BaseModel):
    id: str
    class_id: str
    class_name: Optional[str] = None
    title: str
    description: Optional[str] = None
    skill: Literal["listening", "reading", "writing", "speaking", "general"]
    task_type: str
    due_date: str
    publication_status: str = "PUBLISHED"
    created_by: str


class AssignmentCreateRequest(BaseModel):
    class_id: str
    title: str = Field(min_length=3, max_length=200)
    description: Optional[str] = None
    skill: Literal["listening", "reading", "writing", "speaking", "general"]
    task_type: Literal[
        "ESSAY_TASK_1", "ESSAY_TASK_2",
        "SPEAKING_PART_1", "SPEAKING_PART_2", "SPEAKING_PART_3",
        "READING_PASSAGE", "LISTENING_SECTION", "CUSTOM"
    ]
    due_date: str
    rubric_template: Optional[Dict[str, Any]] = None


class SubmissionCreateRequest(BaseModel):
    text_content: Optional[str] = None
    storage_path: Optional[str] = None
    file_type: Optional[str] = None


class SubmissionDetail(BaseModel):
    id: str
    assignment_id: str
    assignment_title: Optional[str] = None
    student_id: str
    student_name: Optional[str] = None
    submission_number: int = 1
    text_content: Optional[str] = None
    status: str = "SUBMITTED"
    submitted_at: str
    assessment: Optional[Dict[str, Any]] = None
    feedback: Optional[Dict[str, Any]] = None


class TeacherFeedbackRequest(BaseModel):
    overall_band: float = Field(ge=0.0, le=9.0)
    criteria_scores: Dict[str, float] = {}
    general_comments: str = Field(min_length=5)
    strengths: List[str] = []
    areas_for_improvement: List[str] = []
    actionable_recommendations: List[str] = []


# -----------------------------------------------------------------------------
# 4. Specialized IELTS AI Tutor Models
# -----------------------------------------------------------------------------
class TutorChatRequest(BaseModel):
    conversation_id: Optional[str] = None
    question: str = Field(min_length=1, max_length=4000)
    skill: Optional[Literal["listening", "reading", "writing", "speaking", "general"]] = None
    task_type: Optional[str] = None


class TutorChatResponse(BaseModel):
    conversation_id: str
    answer: str
    detected_skill: str
    is_grounded: bool
    is_abstention: bool
    citations: Dict[str, Any]
    retrieved_sources: List[Dict[str, Any]]
    telemetry: Dict[str, Any]


class WritingEvaluationRequest(BaseModel):
    task_type: Literal["TASK_1_ACADEMIC", "TASK_1_GENERAL", "TASK_2_ESSAY"]
    prompt_text: str = Field(min_length=5, max_length=2000)
    student_essay: str = Field(min_length=20, max_length=8000)


class WritingCriteriaScores(BaseModel):
    task_response: float = Field(ge=0.0, le=9.0)
    coherence_cohesion: float = Field(ge=0.0, le=9.0)
    lexical_resource: float = Field(ge=0.0, le=9.0)
    grammatical_range_accuracy: float = Field(ge=0.0, le=9.0)


class WritingEvaluationResponse(BaseModel):
    task_type: str
    overall_estimated_band: float
    word_count: int = 0
    paragraph_count: int = 0
    criteria_scores: WritingCriteriaScores
    criteria_feedback: Dict[str, str]
    strengths: List[str]
    weaknesses: List[str]
    sample_corrections: List[Dict[str, str]]
    vocabulary_upgrades: List[Dict[str, str]] = Field(default_factory=list)
    improved_paragraph: str = ""
    next_step_prompt: str = ""
    recommended_focus_areas: List[str]
    used_llm: bool = False
    is_certified_score: bool = False
    disclaimer: str = "AI band scores are estimates for self-study and do not represent official IELTS certified results."
    retrieved_sources: List[Dict[str, Any]]


class SpeakingEvaluationRequest(BaseModel):
    part: Literal["PART_1", "PART_2", "PART_3"]
    topic: str
    student_transcript: str = Field(default="", max_length=6000)
    audio_base64: Optional[str] = Field(default=None, max_length=10_000_000)
    audio_mime_type: Optional[str] = Field(default="audio/webm", max_length=64)
    duration_seconds: Optional[float] = Field(default=None, ge=0.0, le=300.0)


class SpeakingCriteriaScores(BaseModel):
    fluency_coherence: float = Field(ge=0.0, le=9.0)
    lexical_resource: float = Field(ge=0.0, le=9.0)
    grammatical_range_accuracy: float = Field(ge=0.0, le=9.0)
    pronunciation: str = "NOT_ASSESSED"


class SpeakingEvaluationResponse(BaseModel):
    part: str
    topic: str
    overall_estimated_band: float
    heard_transcript: str = ""
    transcription_source: str = "TEXT_INPUT"
    word_count: int = 0
    speaking_duration_seconds: Optional[float] = None
    words_per_minute: Optional[int] = None
    pace_feedback: str = ""
    speech_detected: bool = True
    criteria_scores: SpeakingCriteriaScores
    criteria_feedback: Dict[str, str]
    strengths: List[str]
    weaknesses: List[str]
    fluency_notes: str
    grammar_corrections: List[Dict[str, str]] = Field(default_factory=list)
    vocabulary_upgrades: List[Dict[str, str]]
    improved_sample: str = ""
    follow_up_question: str = ""
    used_llm: bool = False
    filler_words: List[str] = Field(default_factory=list)
    filler_count: int = 0
    discourse_markers: List[str] = Field(default_factory=list)
    topic_relevance: str = "ON_TOPIC"
    pronunciation_notice: str = "Pronunciation was NOT ASSESSED. An active speech audio processing pipeline is required to assess phonological features."
    disclaimer: str = "AI band scores are estimates for self-study and do not represent official IELTS certified results."
    retrieved_sources: List[Dict[str, Any]]


class QuestionExplanationRequest(BaseModel):
    skill: Literal["listening", "reading"]
    question_type: str
    question_text: str
    options: Optional[List[str]] = None
    correct_answer: str
    student_answer: Optional[str] = None
    context_passage: Optional[str] = None


class QuestionExplanationResponse(BaseModel):
    skill: str
    question_type: str
    correct_answer: str
    is_correct: Optional[bool] = None
    core_explanation: str
    distractor_analysis: Dict[str, str] = {}
    passage_evidence: Optional[str] = None
    recommended_strategy: str
    retrieved_sources: List[Dict[str, Any]]


# -----------------------------------------------------------------------------
# 5. Personalization & Recommendation Models
# -----------------------------------------------------------------------------
class RecommendationItem(BaseModel):
    id: str
    type: Literal["LESSON", "PRACTICE", "REVIEW_MISTAKE", "GOAL_ADJUSTMENT"]
    priority_skill: str
    title: str
    description: str
    rationale: str
    data_evidence: Dict[str, Any]
    target_url: Optional[str] = None


class StudentRecommendationsResponse(BaseModel):
    student_id: str
    current_band: float
    target_band: float
    priority_skill: str
    recommendations: List[RecommendationItem]
    generated_at: str


# -----------------------------------------------------------------------------
# 6. Randomized Placement Assessment Models
# -----------------------------------------------------------------------------
class PlacementStartRequest(BaseModel):
    blueprint_code: str = "BP-QUICK-30M-V1"
    force_new: bool = False


class PlacementFormResponse(BaseModel):
    form_id: str
    student_id: str
    blueprint_code: str
    blueprint_version: int
    total_duration_minutes: int
    timing_breakdown: Dict[str, int]
    started_at: str
    expires_at: str
    attempt_status: str
    sections: Dict[str, Any]


class PlacementSubmitRequest(BaseModel):
    form_id: str
    responses: Dict[str, Any]
    speaking_consent: bool = False
    speaking_audio_present: bool = False
    target_band: Optional[float] = 6.5
    weekly_hours: Optional[int] = 10
    preferred_mode: Optional[str] = "HYBRID"


class PlacementResultResponse(BaseModel):
    form_id: str
    student_id: Optional[str] = None
    attempt_status: str
    submitted_at: str
    scores: Dict[str, Any]
    overall_band: float
    section_results: Dict[str, Any]


class GuestPlacementStartRequest(BaseModel):
    blueprint_code: str = "BP-QUICK-30M-V1"
    guest_name: Optional[str] = None
    guest_email: Optional[str] = None
    target_band: Optional[float] = Field(default=6.5, ge=1.0, le=9.0)


class GuestPlacementStartResponse(BaseModel):
    session_token: str
    form: Dict[str, Any]


class GuestPlacementSubmitRequest(BaseModel):
    session_token: str
    responses: Dict[str, Any]
    speaking_consent: bool = False
    speaking_audio_present: bool = False
    target_band: Optional[float] = 6.5
    weekly_hours: Optional[int] = 10
    preferred_mode: Optional[str] = "HYBRID"


class GuestPlacementClaimRequest(BaseModel):
    session_token: str
    student_id: Optional[str] = None


class CourseCatalogItem(BaseModel):
    id: str
    title: str
    slug: str
    description: Optional[str] = None
    entry_band_range: str = "5.0-5.5"
    target_band_range: str = "6.5"
    duration_weeks: int = 12
    base_price_hybrid: int = 8490000
    price_ai_self_study: int = 4245000
    prerequisites: List[str] = []
    delivery_format: str = "HYBRID"
    enrollment_status: str = "OPEN"
    status: str = "PUBLISHED"
    discount_percent: int = 0
    curriculum_summary: Optional[Dict[str, Any]] = None
    learning_objectives: Optional[List[str]] = None


class CoursePricingCalculateRequest(BaseModel):
    course_id: str
    learning_mode: Literal["HYBRID", "AI_SELF_STUDY"] = "HYBRID"
    voucher_code: Optional[str] = None


class CoursePricingCalculateResponse(BaseModel):
    course_id: str
    course_title: str
    learning_mode: str
    gross_amount: int
    discount_amount: int
    net_amount: int
    voucher_code: Optional[str] = None
    voucher_discount_percent: float = 0.0
    is_valid: bool = True
    message: str = "Giá khóa học hợp lệ."


class CourseOrderCreateRequest(BaseModel):
    course_id: str
    learning_mode: Literal["HYBRID", "AI_SELF_STUDY"] = "HYBRID"
    contact_email: str
    contact_phone: Optional[str] = None
    voucher_code: Optional[str] = None
    notes: Optional[str] = None
    guest_session_token: Optional[str] = None
    guest_session_id: Optional[str] = None
    idempotency_key: Optional[str] = None


class CourseOrderResponse(BaseModel):
    order_code: str
    course_id: str
    course_title: str
    learning_mode: str
    gross_amount: int
    discount_amount: int
    net_amount: int
    payment_status: str
    contact_email: str
    created_at: str
    instructions: str


CourseOrderCreateResponse = CourseOrderResponse


class CoursePricingUpdateRequest(BaseModel):
    base_price_hybrid: int
    price_ai_self_study: int
    discount_percent: int = 0
    enrollment_status: Optional[str] = "OPEN"
    status: Optional[str] = "PUBLISHED"


class CourseRecommendationRequest(BaseModel):
    listening_band: Optional[float] = None
    reading_band: Optional[float] = None
    writing_band: Optional[float] = None
    speaking_band: Optional[Any] = None
    scores: Optional[Dict[str, Any]] = None
    target_band: float = 6.5
    weekly_hours: int = 10
    preferred_mode: str = "HYBRID"
    speaking_assessed: bool = True


class AdminQuestionDeactivateRequest(BaseModel):
    reason: str


class AdminAuditLogResponse(BaseModel):
    id: str
    admin_id: str
    action: str
    target_type: str
    target_id: str
    details: Optional[Dict[str, Any]] = None
    created_at: str


# -----------------------------------------------------------------------------
# 7. Hybrid Learning Platform & Academic Intelligence Models (V1.2)
# -----------------------------------------------------------------------------
class VoucherClaimResponse(BaseModel):
    id: str
    code: str
    discount_percent: float
    issued_to: str
    valid_until: str
    is_used: bool
    created_at: str


class CheckoutRequest(BaseModel):
    course_id: str
    class_id: Optional[str] = None
    voucher_code: Optional[str] = None
    payment_method: str = "SANDBOX_TEST"
    idempotency_key: Optional[str] = None


class CheckoutResponse(BaseModel):
    status: str
    payment: Dict[str, Any]
    entitlement: Optional[Dict[str, Any]] = None


class EntitlementStatusResponse(BaseModel):
    has_access: bool
    enrollment: Optional[Dict[str, Any]] = None


class ZoomAccessResponse(BaseModel):
    class_id: str
    class_name: Optional[str] = None
    timetable: Dict[str, Any]
    zoom_meeting_id: str
    zoom_join_url: str
    zoom_passcode: str
    authorized_capacity: str
    timezone: str


class AttendanceRecordRequest(BaseModel):
    class_id: str
    student_id: str
    lesson_id: Optional[str] = None
    status: Literal["PRESENT", "ABSENT", "LATE", "EXCUSED"] = "PRESENT"
    duration_minutes: int = 120
    teacher_notes: Optional[str] = None


class LearningEventRequest(BaseModel):
    course_id: str
    skill: Literal["listening", "reading", "writing", "speaking", "integrated"]
    activity_type: str
    content_id: str
    source: Literal["AI_CLASSROOM", "TEACHER_CLASSROOM", "HOMEWORK", "PLACEMENT"] = "AI_CLASSROOM"
    enrollment_id: Optional[str] = None
    class_id: Optional[str] = None
    lesson_id: Optional[str] = None
    learning_session_id: Optional[str] = None
    question_id: Optional[str] = None
    attempt_id: Optional[str] = None
    evidence_reference: Optional[Dict[str, Any]] = None
    is_correct: Optional[bool] = None
    evaluation_result: Optional[Dict[str, Any]] = None
    confidence_score: float = 1.00
    duration_seconds: int = 0


class AcademicIntelligenceResponse(BaseModel):
    student_id: str
    skills_proficiency: Dict[str, float]
    practice_metrics: Dict[str, Any]
    repeated_weaknesses: List[Dict[str, Any]]
    confidence_and_evidence: Dict[str, Any]


class WeeklyTeacherReportResponse(BaseModel):
    id: str
    teacher_id: str
    class_id: str
    week_number: int
    report_period_start: str
    report_period_end: str
    progressing_well_student_ids: List[str]
    insufficient_engagement_student_ids: List[str]
    recurring_weaknesses_summary: Dict[str, Any]
    declining_student_ids: List[str]
    incomplete_homework_student_ids: List[str]
    approaching_exam_student_ids: List[str]
    recommended_interventions: List[str]
    suggested_lesson_topics: List[str]
    generated_at: str


class TeacherInterventionRequest(BaseModel):
    student_id: str
    class_id: str
    intervention_type: Literal[
        "SCORE_OVERRIDE", "AI_OVERRIDE",
        "STUDY_PLAN_OVERRIDE", "LEARNING_PRIORITY",
        "DIRECT_FEEDBACK", "STUDENT_NOTE",
        "HOMEWORK_ASSIGNED", "REASSESSMENT_REQUEST"
    ]
    teacher_decision: Dict[str, Any]
    audited_reason: str
    original_ai_recommendation: Optional[Dict[str, Any]] = None


class ExamAwarePlanRequest(BaseModel):
    declared_exam_date: str = "2027-02-28"
    target_overall: float = 6.5
    available_hours_per_week: float = 12.0


class PostLessonQuizSubmitRequest(BaseModel):
    lesson_id: str
    class_id: Optional[str] = None
    answers: Dict[str, str]


# -----------------------------------------------------------------------------
# 11. Class Scheduling & AI Allocation Models (Baseline V1.2 Addendum)
# -----------------------------------------------------------------------------
class TimetableSchedule(BaseModel):
    days: List[str] = ["Monday", "Wednesday", "Friday"]
    start_time: str = "19:00"
    end_time: str = "21:00"
    timezone: str = "Asia/Ho_Chi_Minh"


class CreateClassRequest(BaseModel):
    name: str = Field(min_length=2, max_length=100)
    course_id: str
    teacher_id: str
    timetable: TimetableSchedule
    max_students: int = Field(default=8, ge=1, le=8)
    skills_taught: Optional[List[str]] = None
    start_date: Optional[str] = None
    end_date: Optional[str] = None
    zoom_meeting_id: Optional[str] = None
    zoom_join_url: Optional[str] = None
    zoom_passcode: Optional[str] = None
    is_published: bool = True
    is_registration_open: bool = True
    waitlist_enabled: bool = True
    waitlist_capacity: int = 5


class UpdateClassScheduleRequest(BaseModel):
    admin_id: str
    new_timetable: TimetableSchedule
    reason: str = Field(min_length=3, max_length=500)


class SetClassStatusRequest(BaseModel):
    admin_id: str
    is_published: Optional[bool] = None
    is_registration_open: Optional[bool] = None


class ReserveSeatRequest(BaseModel):
    student_id: Optional[str] = None
    course_id: str
    class_id: str
    duration_seconds: int = 900


class ConfirmReservationRequest(BaseModel):
    reservation_id: str
    payment_id: Optional[str] = None


class JoinWaitlistRequest(BaseModel):
    class_id: str
    student_id: str
    preferred_time_windows: Optional[List[Dict[str, Any]]] = None
    notes: Optional[str] = None


class TransferStudentRequest(BaseModel):
    student_id: str
    source_class_id: str
    target_class_id: str
    admin_id: str
    reason: str = Field(min_length=3, max_length=500)


class GenerateAllocationRequest(BaseModel):
    student_id: str
    course_id: str
    preferred_time_windows: Optional[List[Dict[str, Any]]] = None


class CheckConflictRequest(BaseModel):
    timetable: TimetableSchedule
    teacher_id: Optional[str] = None
    student_id: Optional[str] = None
    exclude_class_id: Optional[str] = None


class ReviewAllocationRequest(BaseModel):
    recommendation_id: str
    admin_id: Optional[str] = None
    decision: Literal["APPROVE", "REJECT"]
    override_class_id: Optional[str] = None


# -----------------------------------------------------------------------------
# 11. Mission ZIM-9 Business Models: Auth, Admin CRUD, Teacher & Optimization
# -----------------------------------------------------------------------------
class RegisterRequest(BaseModel):
    user_id: Optional[str] = None
    email: str
    password: Optional[str] = None
    full_name: str
    phone_number: Optional[str] = None
    requested_role: Optional[str] = "student"
    claim_token: Optional[str] = None


class RegisterResponse(BaseModel):
    status: str
    user_id: str
    email: str
    full_name: str
    role: str
    voucher: Optional[Dict[str, Any]] = None
    claimed_placement: Optional[Dict[str, Any]] = None
    redirect_to: str


class AdminStudentCreateRequest(BaseModel):
    email: str
    full_name: str
    phone_number: Optional[str] = None
    phone: Optional[str] = None
    initial_band: Optional[float] = None
    target_band: Optional[float] = 6.5
    class_id: Optional[str] = None


class AdminStudentUpdateRequest(BaseModel):
    full_name: Optional[str] = None
    current_band: Optional[float] = None
    target_band: Optional[float] = None
    target_exam_date: Optional[str] = None
    phone_number: Optional[str] = None
    phone: Optional[str] = None
    account_status: Optional[str] = None
    notes: Optional[str] = None


class AdminStudentClassAssignRequest(BaseModel):
    class_id: Optional[str] = None
    target_class_id: Optional[str] = None
    source_class_id: Optional[str] = None
    admin_override: bool = False
    reason: Optional[str] = "Administrative class assignment"


class AdminTeacherCreateRequest(BaseModel):
    email: str
    full_name: str
    ielts_overall: Optional[float] = 8.0
    ielts_band: Optional[float] = None
    credentials: Optional[str] = "IELTS 8.5 · Giảng viên 4 Kỹ năng (Listening, Reading, Writing, Speaking)"
    bio: Optional[str] = None
    phone: Optional[str] = None
    assigned_class_ids: Optional[List[str]] = None


class AdminTeacherUpdateRequest(BaseModel):
    full_name: Optional[str] = None
    ielts_overall: Optional[float] = None
    ielts_band: Optional[float] = None
    credentials: Optional[str] = None
    bio: Optional[str] = None
    account_status: Optional[str] = None
    availability: Optional[str] = None


class CourseCreateRequest(BaseModel):
    title: str
    slug: str
    description: Optional[str] = None
    target_band_range: Optional[str] = "5.5–6.5"
    status: Optional[str] = "PUBLISHED"


class CourseUpdateRequest(BaseModel):
    title: Optional[str] = None
    description: Optional[str] = None
    target_band_range: Optional[str] = None
    status: Optional[str] = None


class LessonCreateRequest(BaseModel):
    module_id: str
    title: str
    slug: str
    description: Optional[str] = None
    learning_objectives: Optional[List[str]] = None
    primary_skill: Optional[str] = "general"
    difficulty_level: Optional[str] = "INTERMEDIATE"
    estimated_duration_minutes: Optional[int] = 60
    content_body: Optional[str] = None


class LessonUpdateRequest(BaseModel):
    title: Optional[str] = None
    description: Optional[str] = None
    learning_objectives: Optional[List[str]] = None
    primary_skill: Optional[str] = None
    difficulty_level: Optional[str] = None
    content_body: Optional[str] = None


class QuestionCreateRequest(BaseModel):
    skill: str
    topic: str
    difficulty: Literal["EASY", "MEDIUM", "HARD"]
    target_level: str
    question_type: str
    prompt_text: str
    options: Optional[List[str]] = None
    answer_key: Dict[str, Any]
    explanation: Optional[str] = None
    source_pdf: Optional[str] = "IELTS Official Practice"
    source_page: Optional[int] = 1


class QuestionProposalReviewRequest(BaseModel):
    proposal_id: str
    decision: Literal["APPROVE", "REJECT"]
    reviewer_notes: Optional[str] = None


class TeacherLessonPlanRequest(BaseModel):
    lesson_id: str
    learning_objectives: List[str]
    teaching_materials: Optional[List[str]] = None
    google_docs_url: Optional[str] = None
    native_quiz: Optional[Dict[str, Any]] = None
    homework_prompt: Optional[str] = None
    outline: Optional[Dict[str, str]] = None


class TeacherSubmissionReturnRequest(BaseModel):
    reason: str
    guidance_notes: str


class TeacherStudentNotesRequest(BaseModel):
    student_id: str
    notes: str
    recommended_practice: Optional[str] = None
    class_id: Optional[str] = None
    note_type: Optional[str] = "ACADEMIC"


class OperationalOptimizationResult(BaseModel):
    status: str
    scanned_timestamp: str
    anomalies_detected: List[Dict[str, Any]]
    safe_actions_executed: List[Dict[str, Any]]
    approval_required_actions: List[Dict[str, Any]]




