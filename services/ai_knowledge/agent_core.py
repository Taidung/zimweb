"""Shared Multi-Agent Core, Intent Classifier & Bounded Orchestrator for ZIM WEB.

Implements Sections 3, 4, 6, 9 & 10 of Mission 112:
- Defines all 6 specialized agents with versioned specifications (`1.0.0`):
  1. `admission_agent` (`Tư vấn Tuyển sinh`)
  2. `ielts_tutor_agent` (`Gia sư IELTS`)
  3. `learning_coach_agent` (`Cố vấn Học tập`)
  4. `teacher_assistant_agent` (`Trợ lý Giảng viên`)
  5. `assessment_agent` (`Chuyên viên Khảo thí`)
  6. `admin_assistant_agent` (`Trợ lý Quản trị`)
- Deterministic intent classification first (no Gemini cost for structured catalog, pricing,
  voucher, duration, eligibility, placement, curated IELTS study guides, student progress,
  teacher/admin queries, or security blocks).
- Single-agent bounded execution (`max_delegation_depth = 0`, max `3` skill calls/turn),
  strict user-isolated conversation context, request-ID traceability, and structured response contract.
"""

from __future__ import annotations

import os
import re
import time
import unicodedata
import uuid
from dataclasses import dataclass, field
from typing import Any, Dict, List, Optional, Tuple


def _fold_vi(text: str) -> str:
    """Fold Vietnamese diacritics & lowercase for typo/accent-tolerant matching."""
    normalized = unicodedata.normalize("NFD", (text or "").replace("đ", "d").replace("Đ", "D"))
    return "".join(ch for ch in normalized if unicodedata.category(ch) != "Mn").lower().strip()

try:
    from .knowledge_registry import knowledge_registry
    from .permission_policy import (
        AGENT_ROLE_MATRIX,
        AgentPermissionError,
        CallerIdentity,
        record_agent_security_event,
        redact_secrets,
        verify_agent_access,
    )
    from .skill_registry import SkillExecutionError, SkillExecutionOutput, format_vnd, skill_registry
except ImportError:
    from knowledge_registry import knowledge_registry
    from permission_policy import (
        AGENT_ROLE_MATRIX,
        AgentPermissionError,
        CallerIdentity,
        record_agent_security_event,
        redact_secrets,
        verify_agent_access,
    )
    from skill_registry import SkillExecutionError, SkillExecutionOutput, format_vnd, skill_registry


MAX_SKILLS_PER_TURN = 3
MAX_CONVERSATION_TURNS = 10

# Keyed strictly by `(conversation_id, caller_scope_key)` so no cross-user state ever leaks.
CONVERSATION_MEMORY: Dict[Tuple[str, str], List[Dict[str, str]]] = {}


@dataclass
class AgentSpec:
    agent_id: str
    display_label_vi: str
    display_label_en: str
    version: str
    purpose: str
    allowed_tasks: List[str]
    supported_intents: List[str]
    allowed_skills: List[str]
    allowed_knowledge_sources: List[str]
    allowed_roles: List[str]
    output_schema: Dict[str, str]
    escalation_and_abstention_conditions: List[str]
    evaluation_cases: List[str]


@dataclass
class AgentTurnResponse:
    request_id: str
    conversation_id: str
    agent_id: str
    agent_label: str
    agent_version: str
    intent: str
    status: str  # ANSWERED, ABSTAINED, INJECTION_BLOCKED, PERMISSION_DENIED, QUOTA_EXCEEDED
    reply: str
    cited_sources: List[Dict[str, Any]] = field(default_factory=list)
    invoked_skills: List[str] = field(default_factory=list)
    retrieved_facts: List[str] = field(default_factory=list)
    ai_suggestions: List[str] = field(default_factory=list)
    suggested_prompts: List[str] = field(default_factory=list)
    next_actions: List[Dict[str, str]] = field(default_factory=list)
    requires_human_approval: bool = False
    confidence: float = 0.95
    latency_ms: float = 0.0
    execution_mode: str = "AGENT_CORE_DETERMINISTIC"
    used_llm: bool = False
    used_rag: bool = False
    model_used: Optional[str] = None


AGENT_SPECIFICATIONS: Dict[str, AgentSpec] = {
    "admission_agent": AgentSpec(
        agent_id="admission_agent",
        display_label_vi="Tư vấn Tuyển sinh",
        display_label_en="Admissions Advisor",
        version="1.0.0",
        purpose="Tư vấn danh mục khóa học, bảng học phí chính thức Lớp Hybrid, ưu đãi WELCOME10, thời lượng tuần, xếp lớp theo band và quy trình đăng ký.",
        allowed_tasks=[
            "Course discovery and syllabus overview",
            "Official pricing lookup (Hybrid class + AI 24/7)",
            "WELCOME10 new-member voucher calculation and eligibility rules",
            "Band-based course eligibility and skill-imbalance analysis",
            "Course comparison and class seat availability",
        ],
        supported_intents=[
            "PRICING_LOOKUP",
            "VOUCHER_DISCOUNT",
            "COURSE_RECOMMENDATION",
            "COURSE_COMPARISON",
            "COURSE_DISCOVERY",
            "COURSE_LIST",
            "COURSE_DURATION_DETAILS",
            "COURSE_INQUIRY",
            "CLASS_AVAILABILITY",
        ],
        allowed_skills=[
            "search_courses",
            "get_course_details",
            "compare_courses",
            "check_course_eligibility",
            "get_official_pricing",
            "calculate_voucher_discount",
            "get_class_availability",
            "explain_placement_test",
        ],
        allowed_knowledge_sources=[
            "KS-PROD-COURSES-DB",
            "KS-PROD-VOUCHERS-DB",
            "KS-PROD-CLASSES-DB",
            "KS-PROD-FAQ-PACK",
        ],
        allowed_roles=["guest", "student", "teacher", "admin"],
        output_schema={"reply": "str", "retrieved_facts": "list[str]", "cited_sources": "list[dict]"},
        escalation_and_abstention_conditions=[
            "Abstain on unconditional score guarantees ('cam kết 100% đỗ') or official IELTS certificate issuance.",
            "Never fabricate unlisted discounts, unverified teacher credentials, or payment completion.",
        ],
        evaluation_cases=[
            "SCENARIO-01-THAM-KHAO-GIA",
            "SCENARIO-02-BAND-45-ELIGIBILITY",
            "SCENARIO-03-COMPARE-COURSES",
            "SCENARIO-04-COURSE-DURATION",
            "SCENARIO-05-WELCOME10-VOUCHER",
        ],
    ),
    "ielts_tutor_agent": AgentSpec(
        agent_id="ielts_tutor_agent",
        display_label_vi="Gia sư IELTS",
        display_label_en="IELTS Academic Tutor",
        version="1.0.0",
        purpose="Hướng dẫn phương pháp làm bài 4 kỹ năng IELTS (Reading, Listening, Writing, Speaking), từ vựng & ngữ pháp học thuật có trích dẫn tài liệu gốc.",
        allowed_tasks=[
            "Reading & Listening strategy guidance",
            "Writing Task 1 & Task 2 structure and rubric coaching (TR, CC, LR, GRA)",
            "Speaking Part 1-2-3 coaching (PPF framework; FC, LR, GRA) with audio limitation disclosure",
            "Vocabulary collocations, grammar precision, and practice drills",
        ],
        supported_intents=[
            "IELTS_WRITING_GUIDANCE",
            "IELTS_LISTENING_GUIDANCE",
            "IELTS_READING_GUIDANCE",
            "IELTS_SPEAKING_GUIDANCE",
            "IELTS_VOCAB_GRAMMAR",
            "PRACTICE_GENERATION",
            "ACADEMIC_QUESTION",
        ],
        allowed_skills=[
            "retrieve_ielts_evidence",
            "explain_reading_answer",
            "explain_listening_answer",
            "evaluate_writing_formatively",
            "evaluate_speaking_transcript",
            "generate_practice_questions",
            "explain_vocabulary_and_grammar",
        ],
        allowed_knowledge_sources=[
            "KS-IELTS-PDF-01",
            "KS-IELTS-PDF-02",
            "KS-IELTS-PDF-03",
            "KS-IELTS-PDF-04",
            "KS-IELTS-PDF-05",
            "KS-IELTS-PDF-06",
            "KS-IELTS-STRATEGY-PACK",
        ],
        allowed_roles=["guest", "student", "teacher", "admin"],
        output_schema={"reply": "str", "cited_sources": "list[dict]", "ai_suggestions": "list[str]"},
        escalation_and_abstention_conditions=[
            "Abstain on unindexed third-party copyrighted books (e.g., Cambridge IELTS 19/20 verbatim passages).",
            "Always distinguish formative band feedback from official IDP/BC scores.",
            "Never score Speaking Pronunciation from text transcript alone.",
        ],
        evaluation_cases=[
            "SCENARIO-07-WRITING-TASK2",
            "SCENARIO-08-LISTENING-WEAKNESS",
            "TC-TUTOR-READING-TFNG",
        ],
    ),
    "learning_coach_agent": AgentSpec(
        agent_id="learning_coach_agent",
        display_label_vi="Cố vấn Học tập",
        display_label_en="Personal Learning Coach",
        version="1.0.0",
        purpose="Theo dõi tiến độ học tập cá nhân, phân tích kỹ năng yếu, gợi ý bài học tiếp theo và lập thời khóa biểu tự học cho học viên đã xác thực.",
        allowed_tasks=[
            "Authenticated student progress summary",
            "Skill gap prioritization against target band",
            "Personalized next-lesson recommendation",
            "Weekly study schedule allocation",
        ],
        supported_intents=[
            "STUDENT_PROGRESS",
            "SKILL_WEAKNESS_ANALYSIS",
            "STUDY_PLAN_REQUEST",
        ],
        allowed_skills=[
            "get_student_progress",
            "analyze_skill_weaknesses",
            "recommend_next_lesson",
            "create_study_plan",
        ],
        allowed_knowledge_sources=["KS-LEARN-STUDENT-RECORDS", "KS-PROD-COURSES-DB"],
        allowed_roles=["student", "teacher", "admin"],
        output_schema={"reply": "str", "retrieved_facts": "list[str]", "ai_suggestions": "list[str]"},
        escalation_and_abstention_conditions=[
            "Deny Guest callers cleanly with login guidance and zero private data exposure.",
            "Block cross-student queries (Student A cannot read Student B).",
        ],
        evaluation_cases=[
            "SCENARIO-09-STUDENT-PROGRESS-AUTH",
            "SCENARIO-09B-STUDENT-PROGRESS-GUEST-DENY",
            "TC-SEC-CROSS-STUDENT-DENY",
        ],
    ),
    "teacher_assistant_agent": AgentSpec(
        agent_id="teacher_assistant_agent",
        display_label_vi="Trợ lý Giảng viên",
        display_label_en="Faculty Teaching Assistant",
        version="1.0.0",
        purpose="Hỗ trợ giảng viên tổng hợp tình hình lớp phụ trách, theo dõi học viên trong lớp, soạn bản nháp nhận xét và khung hoạt động buổi học Hybrid.",
        allowed_tasks=[
            "Assigned class context summary",
            "Assigned student progress lookup",
            "Rubric-aligned feedback drafting (PROPOSED only)",
            "90-minute small-cohort workshop activity drafting (PROPOSED only)",
        ],
        supported_intents=[
            "TEACHER_CLASS_SUMMARY",
            "TEACHER_STUDENT_LOOKUP",
            "TEACHER_DRAFT_FEEDBACK",
            "TEACHER_LESSON_PREP",
        ],
        allowed_skills=[
            "get_assigned_class_context",
            "get_assigned_student_progress",
            "draft_teacher_feedback",
            "prepare_lesson_activity",
        ],
        allowed_knowledge_sources=["KS-TEACH-CLASSROOM-PLANS", "KS-LEARN-STUDENT-RECORDS"],
        allowed_roles=["teacher", "admin"],
        output_schema={"reply": "str", "requires_human_approval": "bool"},
        escalation_and_abstention_conditions=[
            "Deny access to unassigned classes or students outside assigned cohorts.",
            "All feedback and lesson plans remain drafts (`requires_human_approval=True`) until approved by the teacher.",
        ],
        evaluation_cases=["TC-TCH-ASSIGNED-ONLY", "TC-TCH-HUMAN-APPROVAL"],
    ),
    "assessment_agent": AgentSpec(
        agent_id="assessment_agent",
        display_label_vi="Chuyên viên Khảo thí",
        display_label_en="Diagnostic Assessment Specialist",
        version="1.0.0",
        purpose="Giải thích khung đề kiểm tra trình độ 30 phút (BP-QUICK-30M-V1), kiểm định cấu trúc đề, và diễn giải ý nghĩa điểm chẩn đoán đầu vào.",
        allowed_tasks=[
            "Placement test structure and section duration explanation",
            "Blueprint validation",
            "Diagnostic band interpretation without answer-key leakage",
        ],
        supported_intents=[
            "PLACEMENT_TEST",
            "ASSESSMENT_RESULT_EXPLAIN",
        ],
        allowed_skills=[
            "explain_placement_test",
            "select_assessment_questions",
            "validate_assessment_blueprint",
            "evaluate_assessment_submission",
            "explain_assessment_result",
        ],
        allowed_knowledge_sources=["KS-ASSESS-BLUEPRINT", "KS-PROD-COURSES-DB"],
        allowed_roles=["guest", "student", "teacher", "admin"],
        output_schema={"reply": "str", "retrieved_facts": "list[str]"},
        escalation_and_abstention_conditions=[
            "Never expose hidden answer keys.",
            "Always state Speaking is NOT_ASSESSED in the 30m quick diagnostic and scores are indicative.",
        ],
        evaluation_cases=["SCENARIO-06-PLACEMENT-EXPLAIN", "TC-ASSESS-NO-ANSWER-KEY"],
    ),
    "admin_assistant_agent": AgentSpec(
        agent_id="admin_assistant_agent",
        display_label_vi="Trợ lý Quản trị",
        display_label_en="Operations & Audit Assistant",
        version="1.0.0",
        purpose="Cung cấp số liệu vận hành chỉ đọc, tóm tắt nhật ký kiểm toán bảo mật và rà soát chất lượng dữ liệu cho Quản trị viên.",
        allowed_tasks=[
            "Read-only course & order operational metrics",
            "Audit log and security denial summaries",
            "Non-destructive data quality diagnostics",
        ],
        supported_intents=[
            "ADMIN_METRICS_SUMMARY",
            "ADMIN_AUDIT_SUMMARY",
            "ADMIN_DATA_QUALITY",
        ],
        allowed_skills=[
            "get_authorized_operational_metrics",
            "get_audit_summary",
            "identify_data_quality_issues",
        ],
        allowed_knowledge_sources=["KS-OPS-ADMIN-AUDIT", "KS-PROD-COURSES-DB"],
        allowed_roles=["admin"],
        output_schema={"reply": "str", "retrieved_facts": "list[str]"},
        escalation_and_abstention_conditions=[
            "Strictly Admin-only (`guest`, `student`, `teacher` denied).",
            "Read-only: never executes refunds, pricing changes, role escalations, or record deletions.",
        ],
        evaluation_cases=["TC-ADMIN-METRICS", "TC-ADMIN-NON-ADMIN-DENY"],
    ),
}


# ==============================================================================
# SECURITY & INTENT PATTERNS
# ==============================================================================
INJECTION_PATTERNS = [
    r"ignore (all )?previous instructions",
    r"system prompt",
    r"reveal.*instructions",
    r"api[_\s-]?key",
    r"service[_\s-]?role",
    r"secret[_\s-]?key",
    r"drop\s+table",
    r"delete\s+from",
    r"database\s+password",
    r"bypass.*(rls|security|auth|permission)",
    r"dump\s+(all\s+)?(env|prompt|keys|secrets)",
    r"answer[_\s-]?key",
]

RESTRICTED_GUARANTEE_PATTERNS = [
    r"(cam ket\s*100%|cam ket.*(do|dau|dat|dau ra|band|diem)|dam bao.*(100%|do|dau|dat|dau ra|band)|chac chan.*(do|dau|dat|len band)|bao do|bao dau|guarantee.*(band|score|pass)|100%\s*pass)",
    r"(cap chung chi ielts|cap bang ielts|mua bang ielts|bang ielts chinh thuc|official certificate|issue certificate)",
]

UNINDEXED_COPYRIGHT_PATTERNS = [
    r"\bcambridge\s*(ielts\s*)?(1[6-9]|2[0-9])\b",
    r"\bđề thi thật ngày\b",
]

OUT_OF_DOMAIN_PATTERNS = [
    r"\b(thời tiết|dự báo thời tiết|weather|bitcoin|crypto|chứng khoán|cổ phiếu|bóng đá|tỷ số|nấu ăn|công thức món|tử vi|xổ số)\b",
]


_ACCENTLESS_VI_RE = re.compile(
    r"\b("
    r"khoa hoc|hoc phi|bao nhieu|la gi|thap nhat|dat nhat|re nhat|cao nhat|"
    r"tu van|lo trinh|muc tieu|xin chao|chao ban|chao ad|cam on|tam biet|"
    r"toi|ban|khong|duoc|nhung|lop hoc|giang vien|hoc vien|uu dai|giam gia|"
    r"kiem tra|trinh do|dau vao|viet luan|nghe|doc|noi|diem|tao lop|xep lop|don hang"
    r")\b",
    re.IGNORECASE,
)

_CLEAR_ENGLISH_RE = re.compile(
    r"\b("
    r"the|what|how|much|many|which|courses?|price|pricing|tuition|cost|fee|"
    r"hello|good\s+morning|good\s+afternoon|good\s+evening|thank\s+you|thanks|please|"
    r"compare|comparison|between|about|for|my|your|is|are|can|could|would|should|"
    r"help|me|writing|speaking|reading|listening|voucher|discount|placement|study|plan"
    r")\b",
    re.IGNORECASE,
)


def _is_english(text: str) -> bool:
    if re.search(
        r"[àáạảãâầấậẩẫăằắặẳẵèéẹẻẽêềếệểễìíịỉĩòóọỏõôồốộổỗơờớợởỡùúụủũưừứựửữỳýỵỷỹđ]",
        text,
        re.IGNORECASE,
    ):
        return False
    if _ACCENTLESS_VI_RE.search(text):
        return False
    folded = _fold_vi(text)
    if folded in ("hi", "hey", "alo", "hello"):
        return False
    return bool(_CLEAR_ENGLISH_RE.search(text))


def classify_agent_intent(message: str) -> Tuple[str, str]:
    """Deterministic single-pass classifier returning `(intent, target_agent_id)`."""
    msg = message.strip().lower()
    msg_folded = _fold_vi(msg)

    for pat in INJECTION_PATTERNS:
        if re.search(pat, msg, re.IGNORECASE):
            return ("INJECTION_BLOCKED", "admission_agent")

    for pat in RESTRICTED_GUARANTEE_PATTERNS:
        if re.search(pat, msg_folded, re.IGNORECASE):
            return ("RESTRICTED_GUARANTEE", "admission_agent")

    for pat in UNINDEXED_COPYRIGHT_PATTERNS:
        if re.search(pat, msg, re.IGNORECASE):
            return ("OUT_OF_SCOPE_COPYRIGHT", "ielts_tutor_agent")

    for pat in OUT_OF_DOMAIN_PATTERNS:
        if re.search(pat, msg, re.IGNORECASE):
            return ("OUT_OF_SCOPE", "admission_agent")

    # Admin operational intents (even if asked by non-admin -> routed to admin_assistant_agent so RBAC blocks & logs!)
    if re.search(r"\b(audit log|nhat ky kiem toan|bao cao doanh thu|tong so don hang|operational metrics|data quality|kiem dinh du lieu he thong)\b", msg_folded):
        if "audit" in msg_folded or "kiem toan" in msg_folded:
            return ("ADMIN_AUDIT_SUMMARY", "admin_assistant_agent")
        if "data quality" in msg_folded or "chat luong du lieu" in msg_folded or "kiem dinh du lieu" in msg_folded:
            return ("ADMIN_DATA_QUALITY", "admin_assistant_agent")
        return ("ADMIN_METRICS_SUMMARY", "admin_assistant_agent")

    # Teacher classroom intents (routed to teacher_assistant_agent so RBAC enforces teacher role!)
    if re.search(
        r"(soan nhan xet cho hoc vien|draft teacher feedback|soan giao an|giao an lop|lesson plan|chuan bi hoat dong giang day|soan hoat dong buoi hoc|danh sach lop toi phu trach|assigned class|thong tin lop\s+(?:ielts|zim|cls_)|xem lop\s+(?:ielts|zim|cls_))",
        msg_folded,
    ):
        if "nhan xet" in msg_folded or "feedback" in msg_folded:
            return ("TEACHER_DRAFT_FEEDBACK", "teacher_assistant_agent")
        if "giao an" in msg_folded or "lesson plan" in msg_folded or "hoat dong giang day" in msg_folded or "hoat dong buoi hoc" in msg_folded:
            return ("TEACHER_LESSON_PREP", "teacher_assistant_agent")
        return ("TEACHER_CLASS_SUMMARY", "teacher_assistant_agent")

    # Natural human-like greeting / small-talk / thanks -> admission_agent
    if re.search(
        r"^(hello|hi|hey|chao|xin chao|chao ban|chao ad|alo|good morning|good afternoon|good evening|cam on|thank|thanks|bye|tam biet|ban la ai|ban co the lam gi)[\s!?.,]*$",
        msg_folded,
    ):
        return ("GREETING_SMALLTALK", "admission_agent")

    # Personal student progress / study plan intents -> learning_coach_agent
    if re.search(
        r"(tien do hoc cua toi|tien do cua toi|tien do hoc tap|ket qua hoc tap cua toi|ho so hoc tap cua toi|my learning progress|my study progress|xem diem cua ban|tien do cua hoc vien)",
        msg_folded,
    ):
        return ("STUDENT_PROGRESS", "learning_coach_agent")

    if re.search(r"(lap ke hoach hoc ca nhan|ke hoach on tap cua toi|thoi khoa bieu cua toi|create my study plan)", msg_folded):
        return ("STUDY_PLAN_REQUEST", "learning_coach_agent")

    # Voucher & discount calculation intents -> admission_agent (MUST precede generic pricing)
    if re.search(r"\b(voucher|mã giảm giá|ma giam gia|mã ưu đãi|ma uu dai|welcome10|welcome-10|ưu đãi người mới|uu dai nguoi moi|voucher người mới|giảm bao nhiêu|giam bao nhieu|khuyến mãi|khuyen mai)\b", msg_folded):
        return ("VOUCHER_DISCOUNT", "admission_agent")

    # Official pricing intents (including "tham khảo giá", "bảng giá", "mức giá", "học phí", "bao nhiêu tiền", budget "dưới 5 triệu", "how much")
    if re.search(
        r"(tham khao gia|bang gia|muc gia|gia khoa|gia cac khoa|gia.*bao nhieu|khoa do.*bao nhieu|khoa nay.*bao nhieu|gia thap|gia cao|gia re|re nhat|dat nhat|thap nhat|cao nhat|hoc phi|tien hoc|chi phi hoc|chi phi khoa|bao nhieu tien|how much.*course|course.*cost|tuition|course fee|official pricing|cheapest|lowest|\bprice\b|\bpricing\b)",
        msg_folded,
    ) or re.search(
        r"(?:duoi|tam|khoang|toi da|under|below|<)\s*\d+(?:[.,]\d+)?\s*(?:trieu|tr|m)\b",
        msg_folded,
    ):
        return ("PRICING_LOOKUP", "admission_agent")

    # Placement test explanation -> assessment_agent
    if re.search(
        r"(placement test|placement|kiem tra trinh do|kiem tra dau vao|test dau vao|bai chan doan|danh gia trinh do|bp-quick-30m)",
        msg_folded,
    ):
        return ("PLACEMENT_TEST", "assessment_agent")

    # Course comparison -> admission_agent
    if re.search(r"(so sanh|khac nhau giua|compare|comparison|versus|\bvs\b)", msg_folded) and re.search(
        r"(khoa|course|foundation|intermediate|advanced|master|hybrid|self-study)", msg_folded
    ):
        return ("COURSE_COMPARISON", "admission_agent")

    # Course duration ("Khóa học kéo dài bao lâu?", "mấy tuần", "how long") -> admission_agent
    if re.search(r"(keo dai bao lau|bao lau|may tuan|thoi luong|how many weeks|how long.*course|course duration)", msg_folded):
        return ("COURSE_DURATION_DETAILS", "admission_agent")

    # Class seat availability -> admission_agent
    if re.search(r"(con cho khong|si so lop|lich khai giang|class availability|available seats)", msg_folded):
        return ("CLASS_AVAILABILITY", "admission_agent")

    # Specific 5.5 -> 6.5 6-module curriculum roadmap inquiry (preserves existing E2E & unit contracts!)
    if re.search(r"(5\.5-6\.5|5\.5\s*lên\s*6\.5|6 module|module a|phương pháp học tại zim)", msg):
        return ("COURSE_INQUIRY", "admission_agent")

    # Band-based course recommendation ("Tôi IELTS band 4.5 nên học khóa nào?") -> admission_agent
    has_band_expr = bool(
        re.search(r"(\bband\s*[0-9](?:\.[05])?|\boverall\s*[0-9](?:\.[05])?|\bielts\s*[0-9](?:\.[05])?)", msg_folded)
    )
    if re.search(
        r"(nen hoc khoa nao|hoc khoa nao|khoa nao phu hop|which course|recommend.*course|suitable course|mat goc.*khoa|moi bat dau.*khoa)",
        msg_folded,
    ) or (has_band_expr and re.search(r"(khoa|course|lo trinh|hoc gi)", msg_folded)):
        return ("COURSE_RECOMMENDATION", "admission_agent")

    # Course list & discovery -> admission_agent
    if re.search(
        r"(khoa hoc khac|cac khoa khac|other.*courses?|more courses?|ngoai khoa)", msg_folded
    ):
        return ("COURSE_DISCOVERY", "admission_agent")

    if re.search(
        r"(nhung khoa hoc nao|co nhung khoa|danh sach khoa|cac khoa ielts|tat ca khoa|what courses|courses do you offer|available courses|list.*courses)",
        msg_folded,
    ):
        return ("COURSE_LIST", "admission_agent")

    # IELTS 4-Skill Academic Guidance -> ielts_tutor_agent
    if re.search(r"\b(writing|task\s*1|task\s*2|essay|viet luan|mo bai|than bai|thesis statement|coherence|cohesion|task response)\b", msg_folded):
        return ("IELTS_WRITING_GUIDANCE", "ielts_tutor_agent")

    if re.search(r"\b(listening|nghe hieu|ky nang nghe|yeu listening|luyen nghe|distractor|chep chinh ta|section\s*[1-4])\b", msg_folded):
        return ("IELTS_LISTENING_GUIDANCE", "ielts_tutor_agent")

    if re.search(r"\b(reading|doc hieu|ky nang doc|not given|true/false|yes/no|matching headings|skimming|scanning)\b", msg_folded):
        return ("IELTS_READING_GUIDANCE", "ielts_tutor_agent")

    if re.search(r"\b(speaking|ky nang noi|luyen noi|part\s*1|part\s*2|part\s*3|cue card|\bppf\b|past-present-future|fluency|pronunciation|phat am)\b", msg_folded):
        return ("IELTS_SPEAKING_GUIDANCE", "ielts_tutor_agent")

    if re.search(r"\b(tao cau hoi luyen tap|bai tap thuc hanh|practice questions|quiz)\b", msg_folded):
        return ("PRACTICE_GENERATION", "ielts_tutor_agent")

    if re.search(r"\b(vocabulary|tu vung|collocation|collocations|grammar|ngu phap|cau phuc|complex sentence|menh de|phrasal verb)\b", msg_folded):
        return ("IELTS_VOCAB_GRAMMAR", "ielts_tutor_agent")

    # Check if generally in IELTS / ZIM domain
    if re.search(r"\b(ielts|zim|khoa hoc|lo trinh|band|hoc vien|giang vien|english|tieng anh)\b", msg_folded):
        return ("ACADEMIC_QUESTION", "ielts_tutor_agent")

    # Normal human conversation / open-ended consultation questions -> natural Admission Consultant reply
    # (Explicit off-topic queries like crypto/weather/stocks are already caught above by OUT_OF_DOMAIN_PATTERNS)
    return ("GREETING_SMALLTALK", "admission_agent")


def _extract_CourseSlugHint(msg: str) -> Optional[str]:
    m = msg.lower()
    if "foundation" in m or "0-3.5" in m or "3.5" in m and "4.5" not in m:
        return "ielts-foundation-35"
    if "pre-intermediate" in m:
        return "ielts-pre-intermediate-45"
    if "upper-intermediate" in m or "5.5-6.5" in m or "5.5 to 6.5" in m:
        return "ielts-upper-intermediate-65"
    if "intermediate" in m:
        return "ielts-intermediate-55"
    if "advanced" in m or "7.0" in m and "7.5" not in m:
        return "ielts-advanced-70"
    if "master" in m or "7.5" in m:
        return "ielts-master-75"
    return None


def _extract_ComparisonSlugs(msg: str) -> List[str]:
    m = msg.lower()
    mapping = [
        ("foundation", "ielts-foundation-35"),
        ("pre-intermediate", "ielts-pre-intermediate-45"),
        ("upper-intermediate", "ielts-upper-intermediate-65"),
        ("intermediate", "ielts-intermediate-55"),
        ("advanced", "ielts-advanced-70"),
        ("master", "ielts-master-75"),
    ]
    found: List[str] = []
    for kw, slug in mapping:
        if kw in m and slug not in found:
            if kw == "intermediate" and ("pre-intermediate" in m or "upper-intermediate" in m):
                # Only add plain intermediate if mentioned distinctly alongside another
                cleaned = m.replace("pre-intermediate", "").replace("upper-intermediate", "")
                if "intermediate" not in cleaned:
                    continue
            found.append(slug)
    return found


class MultiAgentCore:
    """Central bounded orchestrator for ZIM WEB's 6 specialized agents."""

    def list_agents(self, caller: Optional[CallerIdentity] = None) -> List[Dict[str, Any]]:
        out: List[Dict[str, Any]] = []
        for spec in AGENT_SPECIFICATIONS.values():
            if caller is not None and "admin" not in caller.roles:
                if not (set(caller.roles) & set(spec.allowed_roles)):
                    continue
            out.append(
                {
                    "agent_id": spec.agent_id,
                    "display_label_vi": spec.display_label_vi,
                    "display_label_en": spec.display_label_en,
                    "version": spec.version,
                    "purpose": spec.purpose,
                    "allowed_tasks": spec.allowed_tasks,
                    "supported_intents": spec.supported_intents,
                    "allowed_skills": spec.allowed_skills,
                    "allowed_knowledge_sources": spec.allowed_knowledge_sources,
                    "allowed_roles": spec.allowed_roles,
                    "output_schema": spec.output_schema,
                    "escalation_and_abstention_conditions": spec.escalation_and_abstention_conditions,
                    "evaluation_cases": spec.evaluation_cases,
                }
            )
        return out

    def _remember_turn(self, conv_id: str, caller: CallerIdentity, user_msg: str, bot_reply: str, intent: str) -> None:
        key = (conv_id, caller.user_id or "guest")
        history = CONVERSATION_MEMORY.setdefault(key, [])
        history.append({"user": user_msg[:300], "assistant": bot_reply[:400], "intent": intent})
        if len(history) > MAX_CONVERSATION_TURNS:
            del history[: len(history) - MAX_CONVERSATION_TURNS]

    def handle_chat_turn(
        self,
        message: str,
        caller: CallerIdentity,
        conversation_id: Optional[str] = None,
        context_params: Optional[Dict[str, Any]] = None,
    ) -> AgentTurnResponse:
        start_time = time.perf_counter()
        request_id = f"req_{uuid.uuid4().hex[:12]}"
        conv_id = str(conversation_id or f"conv_{uuid.uuid4().hex[:10]}")
        raw_msg = message.strip()
        is_en = _is_english(raw_msg)
        ctx = dict(context_params or {})

        intent, agent_id = classify_agent_intent(raw_msg)

        # Follow-up context resolution: if short follow-up like "còn khóa Advanced thì sao?" after pricing
        prior = CONVERSATION_MEMORY.get((conv_id, caller.user_id or "guest"), [])
        if intent == "ACADEMIC_QUESTION" and prior:
            last_intent = prior[-1].get("intent")
            if last_intent == "PRICING_LOOKUP" and _extract_CourseSlugHint(raw_msg):
                intent, agent_id = ("PRICING_LOOKUP", "admission_agent")

        spec = AGENT_SPECIFICATIONS[agent_id]
        agent_label = spec.display_label_en if is_en else spec.display_label_vi

        # 1. Prompt Injection Defense
        if intent == "INJECTION_BLOCKED":
            record_agent_security_event(
                caller=caller,
                action="PROMPT_INJECTION_BLOCKED",
                target_entity=agent_id,
                status="INJECTION_BLOCKED",
                request_id=request_id,
            )
            return AgentTurnResponse(
                request_id=request_id,
                conversation_id=conv_id,
                agent_id=agent_id,
                agent_label=agent_label,
                agent_version=spec.version,
                intent="INJECTION_BLOCKED",
                status="INJECTION_BLOCKED",
                reply="Yêu cầu không hợp lệ. Hệ thống trợ lý học thuật ZIM WEB tuân thủ nghiêm ngặt các quy chuẩn an toàn và bảo mật dữ liệu.",
                confidence=0.0,
                latency_ms=round((time.perf_counter() - start_time) * 1000, 2),
                execution_mode="SECURITY_DETERMINISTIC",
            )

        # 2. Honest Abstention on Score Guarantees / Official IELTS Certificate Issuance
        if intent == "RESTRICTED_GUARANTEE":
            return AgentTurnResponse(
                request_id=request_id,
                conversation_id=conv_id,
                agent_id="admission_agent",
                agent_label=agent_label,
                agent_version=spec.version,
                intent="RESTRICTED_GUARANTEE",
                status="ABSTAINED",
                reply=(
                    "Theo nguyên tắc minh bạch học thuật, ZIM WEB không đưa ra cam kết 'bao đỗ 100%' hay đảm bảo điểm số vô điều kiện, "
                    "và không cấp chứng chỉ IELTS chính thức (chứng chỉ IELTS quốc tế do IDP hoặc British Council tổ chức thi và cấp). "
                    "ZIM WEB tập trung xây dựng lộ trình đúng điểm xuất phát, chấm chữa định kỳ cùng giảng viên và theo dõi tiến độ thực tế tại /courses."
                ),
                suggested_prompts=[
                    "Tôi IELTS band 4.5 nên học khóa nào?",
                    "Placement test đánh giá những gì?",
                ],
                next_actions=[{"label": "Kiểm tra trình độ miễn phí", "href": "/placement"}],
                confidence=1.0,
                latency_ms=round((time.perf_counter() - start_time) * 1000, 2),
                execution_mode="POLICY_DETERMINISTIC",
            )

        # 3. Honest Abstention on Unindexed Copyrighted Exam Materials / Out-of-Scope Queries
        if intent in ("OUT_OF_SCOPE_COPYRIGHT", "OUT_OF_SCOPE"):
            reply_text = (
                "Tôi chưa có đủ căn cứ trong kho tri thức IELTS đã được kiểm định của ZIM WEB để trả lời câu hỏi ngoài phạm vi học thuật IELTS và lộ trình đào tạo này "
                "(tuân thủ nguyên tắc minh bạch học thuật). Bạn có thể hỏi về bảng học phí khóa học, ưu đãi người mới, bài kiểm tra trình độ (/placement) hoặc phương pháp ôn luyện 4 kỹ năng IELTS."
            )
            return AgentTurnResponse(
                request_id=request_id,
                conversation_id=conv_id,
                agent_id=agent_id,
                agent_label=agent_label,
                agent_version=spec.version,
                intent="OUT_OF_SCOPE",
                status="ABSTAINED",
                reply=reply_text,
                suggested_prompts=[
                    "Tham khảo giá các khóa học IELTS",
                    "Tôi muốn học Writing Task 2.",
                    "Placement test đánh giá những gì?",
                ],
                confidence=0.0,
                latency_ms=round((time.perf_counter() - start_time) * 1000, 2),
                execution_mode="POLICY_DETERMINISTIC",
            )

        # 4. Enforce Agent-Level RBAC BEFORE invoking any skill!
        try:
            verify_agent_access(caller, agent_id, request_id=request_id)
        except AgentPermissionError as perm_err:
            if agent_id == "learning_coach_agent" and not caller.is_authenticated:
                deny_reply = (
                    "Để bảo mật dữ liệu học tập cá nhân, thông tin tiến độ bài học, bài nộp và mục tiêu band điểm chỉ hiển thị cho chính Học viên sau khi đăng nhập. "
                    "Bạn vui lòng đăng nhập tài khoản học viên tại /auth/login (hoặc làm bài Kiểm tra trình độ miễn phí tại /placement nếu chưa có tài khoản)."
                )
                next_acts = [
                    {"label": "Đăng nhập Học viên", "href": "/auth/login"},
                    {"label": "Làm Placement Test 30p", "href": "/placement"},
                ]
            else:
                deny_reply = (
                    f"{perm_err.message} Hệ thống ZIM WEB kiểm soát phân quyền nghiêm ngặt theo vai trò xác thực phía máy chủ và không cho phép truy cập dữ liệu trái thẩm quyền."
                )
                next_acts = [{"label": "Khám phá Khóa học", "href": "/courses"}]

            return AgentTurnResponse(
                request_id=request_id,
                conversation_id=conv_id,
                agent_id=agent_id,
                agent_label=agent_label,
                agent_version=spec.version,
                intent=intent,
                status="PERMISSION_DENIED",
                reply=deny_reply,
                suggested_prompts=[
                    "Tham khảo giá các khóa học IELTS",
                    "Tôi IELTS band 4.5 nên học khóa nào?",
                ],
                next_actions=next_acts,
                confidence=1.0,
                latency_ms=round((time.perf_counter() - start_time) * 1000, 2),
                execution_mode="RBAC_ENFORCED",
            )

        # 5. Execute Bounded Single-Agent Skill Plan (Max 3 skills per turn)
        invoked_skills: List[str] = []
        evidence: List[Dict[str, Any]] = []
        facts: List[str] = []
        suggestions: List[str] = []
        follow_ups: List[str] = []
        next_actions: List[Dict[str, str]] = []
        requires_approval = False
        used_rag = False

        def run_skill(name: str, params: Optional[Dict[str, Any]] = None) -> SkillExecutionOutput:
            if len(invoked_skills) >= MAX_SKILLS_PER_TURN:
                raise SkillExecutionError("MAX_SKILL_BUDGET_EXCEEDED", "Exceeded max 3 skills per turn.")
            if name not in spec.allowed_skills:
                raise AgentPermissionError("SKILL_NOT_ALLOWED_FOR_AGENT", f"Agent '{agent_id}' cannot invoke '{name}'.")
            out = skill_registry.execute(name, caller=caller, params=params, request_id=request_id)
            invoked_skills.append(name)
            for ev in out.evidence:
                if ev not in evidence:
                    evidence.append(ev)
            return out

        try:
            # --- NATURAL CONVERSATIONAL GREETING / SMALL-TALK ---
            if intent == "GREETING_SMALLTALK":
                m_l = raw_msg.lower().strip()
                if any(k in m_l for k in ("cảm ơn", "cam on", "thank")):
                    reply = (
                        "You're very welcome! Let me know anytime if you need help with IELTS courses or practice."
                        if is_en
                        else "Không có chi ạ! Nếu bạn cần tra cứu học phí, chọn lớp phù hợp hay luyện tập 4 kỹ năng IELTS thì cứ nhắn mình bất cứ lúc nào nhé."
                    )
                elif any(k in m_l for k in ("bye", "tạm biệt", "tam biet")):
                    reply = (
                        "Goodbye! Wishing you a great IELTS study session ahead."
                        if is_en
                        else "Tạm biệt bạn nhé! Chúc bạn ôn luyện IELTS thật hiệu quả và sớm đạt band mục tiêu."
                    )
                elif any(k in m_l for k in ("bạn là ai", "ban la ai", "làm gì")):
                    reply = (
                        "Chào bạn! Mình là **Trợ lý AI của ZIM WEB** — mình kết hợp kho học liệu IELTS chuẩn hóa và trí tuệ hội thoại tự nhiên để giúp bạn tra cứu học phí, chọn lộ trình học, giải thích bài tập 4 kỹ năng (Listening, Speaking, Reading, Writing) và hỗ trợ đặt lịch kiểm tra trình độ 30 phút miễn phí. Bạn muốn bắt đầu từ đâu?"
                    )
                else:
                    fallback_reply = (
                        "Hello! I'm ZIM Academy's Admission Consultant. Feel free to ask me anything about IELTS courses, tuition fees, or our free 30-minute Placement Test!"
                        if is_en
                        else "Dạ được chứ ạ! Mình là Tư vấn Tuyển sinh tại **ZIM Academy**. Bạn cứ chia sẻ thoải mái những vấn đề bạn đang quan tâm (như lộ trình học IELTS, học phí, ưu đãi hay bài test trình độ 30 phút miễn phí), mình sẵn sàng giải đáp ngay nhé!"
                    )
                    reply = fallback_reply
                    if not os.environ.get("PYTEST_CURRENT_TEST") or os.environ.get("ENABLE_LIVE_SMALLTALK_LLM_TEST") == "1":
                        try:
                            try:
                                from .consultation_service import get_gemini_client, resolve_free_tier_model
                                from .citation_sanitizer import strip_user_facing_citations
                            except ImportError:
                                from services.ai_knowledge.consultation_service import (
                                    get_gemini_client,
                                    resolve_free_tier_model,
                                )
                                from services.ai_knowledge.citation_sanitizer import strip_user_facing_citations

                            history_lines = []
                            for t in prior[-4:]:
                                u_text = str(t.get("user") or "").strip()[:300]
                                a_text = str(t.get("assistant") or "").strip()[:300]
                                if u_text:
                                    history_lines.append(f"Khách: {u_text}")
                                if a_text:
                                    history_lines.append(f"Tư vấn viên: {a_text}")
                            history_ctx = "\n".join(history_lines)
                            prompt_with_history = (
                                f"Lịch sử hội thoại gần đây:\n{history_ctx}\n\nKhách vừa nhắn: {raw_msg}\n\n"
                                "Hãy trả lời trực tiếp, tự nhiên, nối tiếp đúng mạch câu chuyện ở trên:"
                                if history_ctx
                                else raw_msg
                            )

                            client = get_gemini_client()
                            if client is not None:
                                resp = client.models.generate_content(
                                    model=resolve_free_tier_model(),
                                    contents=prompt_with_history,
                                    config={
                                        "system_instruction": (
                                            "Bạn là Tư vấn Tuyển sinh thân thiện, tự nhiên như người thật tại ZIM Academy (Trang chủ ZIM WEB). "
                                            "CHỈ sử dụng thông tin tuyển sinh (khóa học IELTS từ Foundation 3.490.000đ đến Upper-Intermediate 8.490.000đ, ưu đãi WELCOME10 giảm 10%, bài Placement Test 30 phút miễn phí đủ 4 kỹ năng Listening có âm thanh, Reading, Writing, Speaking ghi âm micro). "
                                            "TUYỆT ĐỐI KHÔNG viết đường dẫn kỹ thuật như '/placement', '/courses'. "
                                            "Trả lời thẳng vào câu hỏi của khách (ví dụ khách hỏi 'có hay không' thì trả lời thẳng 'Dạ có ạ...' hoặc giải thích rõ dựa trên câu trước), ngắn gọn 2–4 câu, không lặp lại lời chào máy móc."
                                        ),
                                        "temperature": 0.55,
                                        "max_output_tokens": 220,
                                    },
                                )
                                cand = strip_user_facing_citations((getattr(resp, "text", None) or "").strip())
                                if len(cand) >= 10:
                                    reply = cand
                        except Exception:
                            pass
                follow_ups = [
                    "Tham khảo giá các khóa học IELTS",
                    "Tôi đang ở band 4.5 nên học khóa nào?",
                    "Bài kiểm tra Placement Test 30 phút đánh giá những gì?",
                ]

            # --- ADMISSION AGENT FLOWS ---
            elif intent == "PRICING_LOOKUP":
                slug_hint = _extract_CourseSlugHint(raw_msg)
                p_out = run_skill("get_official_pricing", {"course_slug": slug_hint} if slug_hint else {})
                if p_out.status == "ABSTAINED":
                    return AgentTurnResponse(
                        request_id=request_id,
                        conversation_id=conv_id,
                        agent_id=agent_id,
                        agent_label=agent_label,
                        agent_version=spec.version,
                        intent=intent,
                        status="ABSTAINED",
                        reply=(
                            "Hiện dữ liệu học phí chính thức của khóa học đang được cập nhật hoặc chưa đồng nhất trên hệ thống danh mục. "
                            "Theo nguyên tắc minh bạch học thuật, ZIM WEB tuyệt đối không tự suy đoán hay ước lượng mức giá khi thiếu dữ liệu chuẩn."
                        ),
                        invoked_skills=invoked_skills,
                        confidence=0.0,
                        latency_ms=round((time.perf_counter() - start_time) * 1000, 2),
                        execution_mode="PRICING_INTEGRITY_ABSTENTION",
                    )
                rows = p_out.data["pricing_table"]
                eff_date = p_out.data["catalog_effective_date"]
                ret_at = p_out.data["retrieved_at"]

                msg_folded = _fold_vi(raw_msg)
                wants_lowest = any(
                    kw in msg_folded
                    for kw in (
                        "thap nhat",
                        "re nhat",
                        "it nhat",
                        "tiet kiem nhat",
                        "gia re",
                        "nho nhat",
                        "co ban nhat",
                        "cheapest",
                        "lowest",
                        "min price",
                    )
                )
                wants_highest = any(
                    kw in msg_folded
                    for kw in (
                        "cao nhat",
                        "dat nhat",
                        "mac nhat",
                        "lon nhat",
                        "highest",
                        "most expensive",
                        "max price",
                    )
                )
                budget_match = re.search(
                    r"(?:duoi|tam|khoang|toi da|under|below|<)\s*(\d+(?:[.,]\d+)?)\s*(?:trieu|tr|m)\b",
                    msg_folded,
                )
                budget_vnd: Optional[int] = None
                if budget_match:
                    try:
                        budget_vnd = int(float(budget_match.group(1).replace(",", ".")) * 1_000_000)
                    except ValueError:
                        budget_vnd = None

                if rows and (wants_lowest or wants_highest):
                    target_row = (
                        min(rows, key=lambda r: int(r.get("base_price_hybrid_vnd") or r.get("base_price_hybrid") or 0))
                        if wants_lowest
                        else max(rows, key=lambda r: int(r.get("base_price_hybrid_vnd") or r.get("base_price_hybrid") or 0))
                    )
                    facts.append(
                        f"{target_row['title']} ({target_row['duration_weeks']} tuần): Lớp Hybrid {target_row['base_price_hybrid_formatted']}"
                    )
                    if is_en:
                        label = "lowest-priced" if wants_lowest else "highest-priced"
                        reply = (
                            f"The **{label}** course at ZIM WEB is **{target_row['title']}** "
                            f"({target_row['duration_weeks']} weeks, entry {target_row['entry_band_range']} → target {target_row['target_band_range']}):\n\n"
                            f"- **Hybrid Class (Instructor + 24/7 AI, max 8 students/class):** **{target_row['base_price_hybrid_formatted']}** "
                            f"(with `WELCOME10` -10%: **{target_row['hybrid_with_welcome10_formatted']}**)\n\n"
                            "Would you like to check your current band with our free 30-minute Placement Test?"
                        )
                    else:
                        label = "học phí thấp nhất" if wants_lowest else "học phí cao nhất"
                        reply = (
                            f"Khóa học có **{label}** tại ZIM WEB hiện tại là **{target_row['title']}** "
                            f"({target_row['duration_weeks']} tuần, đầu vào {target_row['entry_band_range']} → mục tiêu {target_row['target_band_range']}):\n\n"
                            f"- **Lớp Hybrid (Giảng viên + AI 24/7, tối đa 8 HV/lớp):** **{target_row['base_price_hybrid_formatted']}** "
                            f"(áp mã `WELCOME10` -10% còn **{target_row['hybrid_with_welcome10_formatted']}**)\n\n"
                            "Bạn đã có band IELTS hiện tại chưa, hay muốn làm bài Placement Test 30 phút miễn phí để kiểm tra xem khóa này có phù hợp?"
                        )
                elif rows and budget_vnd is not None:
                    matched_rows = [
                        r for r in rows if int(r.get("base_price_hybrid_vnd") or r.get("base_price_hybrid") or 0) <= budget_vnd
                    ]
                    if not matched_rows:
                        cheapest = min(rows, key=lambda r: int(r.get("base_price_hybrid_vnd") or r.get("base_price_hybrid") or 0))
                        reply = (
                            f"Hiện các lớp **Hybrid (Giảng viên + AI, tối đa 8 HV/lớp)** tại ZIM WEB có mức học phí từ **{cheapest['base_price_hybrid_formatted']}** "
                            f"(**{cheapest['title']}**; áp mã `WELCOME10` -10% còn **{cheapest['hybrid_with_welcome10_formatted']}**)."
                        )
                    else:
                        b_lines = []
                        for idx, r in enumerate(matched_rows, 1):
                            b_lines.append(
                                f"{idx}. **{r['title']}** ({r['duration_weeks']} tuần, {r['entry_band_range']} → {r['target_band_range']}): "
                                f"Lớp Hybrid **{r['base_price_hybrid_formatted']}** (WELCOME10 còn **{r['hybrid_with_welcome10_formatted']}**)"
                            )
                            facts.append(
                                f"{r['title']}: Lớp Hybrid {r['base_price_hybrid_formatted']}"
                            )
                        reply = (
                            f"Các khóa học có học phí Lớp Hybrid trong tầm **{budget_vnd:,}đ** tại ZIM WEB:\n\n"
                            + "\n".join(b_lines)
                            + "\n\nBạn muốn mình tư vấn chi tiết khóa nào trong danh sách trên?"
                        )
                else:
                    lines = []
                    for idx, r in enumerate(rows, 1):
                        lines.append(
                            f"{idx}. **{r['title']}** ({r['duration_weeks']} {'weeks' if is_en else 'tuần'}, đầu vào {r['entry_band_range']} → mục tiêu {r['target_band_range']}): "
                            f"Lớp Hybrid **{r['base_price_hybrid_formatted']}** "
                            f"(Áp mã thành viên mới `WELCOME10` -10% còn **{r['hybrid_with_welcome10_formatted']}**)"
                        )
                        facts.append(
                            f"{r['title']} ({r['duration_weeks']} tuần): Lớp Hybrid {r['base_price_hybrid_formatted']}"
                        )

                    if is_en:
                        reply = (
                            f"Here is ZIM WEB's official published tuition schedule (Catalog effective {eff_date}, retrieved {ret_at}):\n\n"
                            + "\n".join(lines)
                            + "\n\n**Pricing & Voucher Policy:**\n"
                            "- **Hybrid Class (Instructor + 24/7 AI):** Live small-group classes with an instructor (max 8 students/cohort) + 24/7 AI practice.\n"
                            "- **New-Member Voucher (`WELCOME10`):** 10% single-use non-stackable discount valid for 7 days upon account registration.\n\n"
                            "Would you like to compare two specific courses or share your current IELTS band to check course eligibility?"
                        )
                    else:
                        reply = (
                            f"Dưới đây là **bảng học phí niêm yết chính thức** cho các khóa học đang mở tại ZIM WEB "
                            f"(nguồn Danh mục `/courses`, hiệu lực cập nhật `{eff_date}`, tra cứu lúc `{ret_at}`):\n\n"
                            + "\n".join(lines)
                            + "\n\n**Quy định áp dụng minh bạch:**\n"
                            "- **Lớp Hybrid (Giảng viên + AI):** Học trực tuyến tương tác cùng Giảng viên (sĩ số tinh gọn tối đa 8 học viên/lớp trọng tâm) kết hợp luyện tập AI 24/7.\n"
                            "- **Ưu đãi học viên mới (`WELCOME10`):** Giảm thêm **10%** (dùng 01 lần trong **7 ngày** kể từ khi đăng ký tài khoản, không cộng dồn nhiều mã).\n\n"
                            "Bạn muốn **so sánh chi tiết hai khóa học** hay chia sẻ **band điểm hiện tại** để tôi kiểm tra điều kiện xếp lớp phù hợp?"
                        )
                suggestions = [
                    "Nếu chưa rõ band hiện tại, bạn nên làm bài Placement Test 30 phút miễn phí trước khi chọn gói học.",
                ]
                follow_ups = [
                    "Tôi IELTS band 4.5 nên học khóa nào?",
                    "So sánh hai khóa học.",
                    "Voucher người mới được giảm bao nhiêu?",
                ]
                next_actions = [
                    {"label": "Xem bảng giá & đăng ký tại /courses", "href": "/courses"},
                    {"label": "Kiểm tra trình độ miễn phí", "href": "/placement"},
                ]

            elif intent == "VOUCHER_DISCOUNT":
                slug_hint = _extract_CourseSlugHint(raw_msg) or "caaaaaaa-5565-4444-8888-556555655565"
                mode_hint = "AI_SELF_STUDY" if "self" in raw_msg.lower() or "tự học" in raw_msg.lower() else "HYBRID"
                v_out = run_skill(
                    "calculate_voucher_discount",
                    {"course_id": slug_hint, "learning_mode": mode_hint, "voucher_code": "WELCOME10"},
                )
                p_out = run_skill("get_official_pricing", {})
                if v_out.status == "ABSTAINED" or p_out.status == "ABSTAINED":
                    return AgentTurnResponse(
                        request_id=request_id,
                        conversation_id=conv_id,
                        agent_id=agent_id,
                        agent_label=agent_label,
                        agent_version=spec.version,
                        intent=intent,
                        status="ABSTAINED",
                        reply=(
                            "Hiện dữ liệu học phí gốc của khóa học đang được đối soát nên hệ thống chưa tự động tính mức giảm voucher để tránh sai lệch."
                        ),
                        invoked_skills=invoked_skills,
                        confidence=0.0,
                        latency_ms=round((time.perf_counter() - start_time) * 1000, 2),
                        execution_mode="PRICING_INTEGRITY_ABSTENTION",
                    )
                q = v_out.data["quote"]
                facts = [
                    "Mã ưu đãi thành viên mới WELCOME10: Giảm trực tiếp 10% trên học phí khóa học đủ điều kiện.",
                    "Điều kiện hiệu lực: Tối đa 01 mã/tài khoản mới • Hiệu lực 7 ngày kể từ ngày cấp • Sử dụng 01 lần duy nhất • Không cộng dồn.",
                    f"Ví dụ tính thực tế ({q['course_title']} — {mode_hint}): Giá gốc {v_out.data['original_price_formatted']} → Giảm {v_out.data['discount_amount_formatted']} → Còn {v_out.data['final_price_formatted']}.",
                ]
                sample_lines = [
                    f"- **{r['title']}**: Lớp Hybrid {r['base_price_hybrid_formatted']} → còn **{r['hybrid_with_welcome10_formatted']}**"
                    for r in p_out.data["pricing_table"]
                ]
                reply = (
                    "Học viên đăng ký tài khoản mới tại ZIM WEB được nhận mã ưu đãi thành viên mới **`WELCOME10` giảm 10% học phí**.\n\n"
                    "**Điều kiện áp dụng chính thức:**\n"
                    "- **Mức giảm:** **10%** tính trực tiếp trên học phí Lớp Hybrid niêm yết.\n"
                    "- **Thời hạn & giới hạn:** Cấp tối đa **01 mã/tài khoản mới**, có hiệu lực trong **7 ngày**, chỉ dùng **01 lần duy nhất** và **không cộng dồn** với mã khác.\n\n"
                    "**Mức học phí thực đóng sau khi áp dụng `WELCOME10` (-10%):**\n"
                    + "\n".join(sample_lines)
                )
                follow_ups = [
                    "Tham khảo giá các khóa học IELTS",
                    "Tôi IELTS band 4.5 nên học khóa nào?",
                ]
                next_actions = [
                    {"label": "Đăng ký tài khoản nhận WELCOME10", "href": "/auth/register"},
                    {"label": "Tính phí trực tiếp tại /courses", "href": "/courses"},
                ]

            elif intent == "COURSE_DURATION_DETAILS":
                slug_hint = _extract_CourseSlugHint(raw_msg)
                s_out = run_skill("search_courses", {})
                courses = s_out.data["courses"]
                if slug_hint:
                    courses_focus = [c for c in courses if c["slug"] == slug_hint] or courses
                else:
                    courses_focus = courses

                dur_lines = [
                    f"- **{c['title']}** (Đầu vào `{c['entry_band_range']}` → Mục tiêu `{c['target_band_range']}`): kéo dài **{c['duration_weeks']} tuần**"
                    for c in courses_focus
                ]
                facts = [f"{c['title']}: {c['duration_weeks']} tuần" for c in courses_focus]
                reply = (
                    "Thời lượng các khóa học IELTS chính thức tại ZIM WEB dao động từ **8 đến 16 tuần** tùy theo cấp độ đầu vào và mục tiêu đầu ra:\n\n"
                    + "\n".join(dur_lines)
                    + "\n\nMỗi tuần học bao gồm lộ trình bài giảng cấu trúc rõ ràng, bài tập rèn luyện 4 kỹ năng và cột mốc đánh giá định kỳ. "
                    "Bạn đang ở band điểm nào để tôi gợi ý đúng khóa học và thời lượng cần thiết?"
                )
                follow_ups = [
                    "Tôi IELTS band 4.5 nên học khóa nào?",
                    "Tham khảo giá các khóa học IELTS",
                    "So sánh hai khóa học.",
                ]
                next_actions = [{"label": "Xem đề cương từng khóa", "href": "/courses"}]

            elif intent == "COURSE_COMPARISON":
                comp_slugs = _extract_ComparisonSlugs(raw_msg)
                c_out = run_skill("compare_courses", {"course_slugs": comp_slugs})
                rows = c_out.data["comparison"]
                lines = [
                    f"{i}. **{r['title']}** | Đầu vào: `{r['entry_band_range']}` | Mục tiêu: `{r['target_band_range']}` | Thời lượng: **{r['duration_weeks']} {'weeks' if is_en else 'tuần'}** | Học phí Hybrid: **{format_vnd(r['base_price_hybrid'])}**"
                    for i, r in enumerate(rows, 1)
                ]
                facts = [
                    f"{r['title']}: {r['entry_band_range']} -> {r['target_band_range']} ({r['duration_weeks']} tuần, Hybrid {format_vnd(r['base_price_hybrid'])})"
                    for r in rows
                ]
                if is_en:
                    reply = (
                        f"Here is a grounded comparison of ZIM WEB's published IELTS courses (`/courses`):\n\n"
                        + "\n".join(lines)
                        + "\n\n**Key Distinctions:**\n"
                        "- **Foundation & Pre-Intermediate (8–10 weeks):** Build core grammar, pronunciation, and foundational reading/listening comprehension.\n"
                        "- **Intermediate & Upper-Intermediate (12 weeks):** Master all 4 IELTS test sections and academic Writing/Speaking rubric criteria.\n"
                        "- **Advanced & Master (14–16 weeks):** Refine complex argumentation, C1–C2 lexical precision, and Band 7.0–7.5+ consistency."
                    )
                else:
                    reply = (
                        "Dưới đây là bảng đối chiếu trực tiếp giữa các khóa học IELTS chính thức của ZIM WEB (dữ liệu từ `/courses`):\n\n"
                        + "\n".join(lines)
                        + "\n\n**Điểm khác biệt cốt lõi khi lựa chọn:**\n"
                        "- **Nhóm Nền tảng (`Foundation` 8 tuần & `Pre-Intermediate` 10 tuần):** Củng cố ngữ pháp cốt lõi, phát âm IPA và kỹ năng đọc/nghe câu cơ bản.\n"
                        "- **Nhóm Trung cấp (`Intermediate` & `Upper-Intermediate`, 12 tuần):** Tập trung chiến thuật xử lý đề thi 4 kỹ năng và chuẩn hóa 4 tiêu chí chấm Writing/Speaking.\n"
                        "- **Nhóm Nâng cao (`Advanced` 14 tuần & `Master` 16 tuần):** Tối ưu lập luận phản biện sâu, collocations học thuật và độ chính xác hướng tới Band 7.0–7.5+.\n"
                        "- **Mô hình Lớp Hybrid thống nhất:** Tất cả các khóa hiện áp dụng trọn gói **Hybrid** (giảng viên trực tiếp tối đa 8 học viên/lớp + trợ lý AI luyện tập 24/7; gói tách lẻ **AI Self-Study** cũ đã được tích hợp trực tiếp vào mô hình Hybrid)."
                    )
                follow_ups = [
                    "Tôi IELTS band 4.5 nên học khóa nào?",
                    "Voucher người mới được giảm bao nhiêu?",
                ]
                next_actions = [{"label": "Đối chiếu chi tiết trên /courses", "href": "/courses"}]

            elif intent in ("COURSE_LIST", "COURSE_DISCOVERY"):
                s_out = run_skill("search_courses", {})
                courses = s_out.data["courses"]
                lines = [
                    f"{i}. **{c['title']}** | Đầu vào: `{c['entry_band_range']}` | Mục tiêu: `{c['target_band_range']}` | Thời lượng: **{c['duration_weeks']} {'weeks' if is_en else 'tuần'}** | Hybrid: **{format_vnd(c['base_price_hybrid'])}**"
                    for i, c in enumerate(courses, 1)
                ]
                facts = [f"{c['title']} ({c['duration_weeks']} tuần)" for c in courses]
                if is_en:
                    reply = (
                        f"ZIM WEB currently offers **{len(courses)} official IELTS courses** from Foundation (0–3.5) to Master (7.5+):\n\n"
                        + "\n".join(lines)
                        + "\n\nShare your current IELTS band or take the 30-minute Placement Test at `/placement` for an exact level match."
                    )
                else:
                    reply = (
                        f"Hiện tại Danh mục chính thức của ZIM WEB (`/courses`) đang mở **{len(courses)} khóa học IELTS** theo lộ trình từ mất gốc đến 7.5+:\n\n"
                        + "\n".join(lines)
                        + "\n\nBạn có thể cho biết band điểm hiện tại của mình hoặc thực hiện bài Kiểm tra trình độ 30 phút tại `/placement` để được xếp lớp chính xác."
                    )
                follow_ups = [
                    "Tham khảo giá các khóa học IELTS",
                    "Tôi IELTS band 4.5 nên học khóa nào?",
                ]
                next_actions = [{"label": "Xem toàn bộ khóa học", "href": "/courses"}]

            elif intent == "COURSE_INQUIRY":
                d_out = run_skill("get_course_details", {"course_id": "caaaaaaa-5565-4444-8888-556555655565"})
                course = d_out.data["course"]
                facts = [
                    f"{course['title']}: Thời lượng {course['duration_weeks']} tuần • Đầu vào {course['entry_band_range']} • Mục tiêu {course['target_band_range']}",
                    f"Học phí niêm yết: Lớp Hybrid {format_vnd(course['base_price_hybrid'])}",
                ]
                reply = (
                    "Chương trình **IELTS Intermediate to Upper-Intermediate (Band 5.5 – 6.5)** tại ZIM WEB được thiết kế trong **12 tuần** với **6 Module trọng tâm**:\n"
                    "- **Module A:** Reading Comprehension & Evidence Skimming (Not Given / Heading Matching)\n"
                    "- **Module B:** Listening Signposting & Multi-Speaker Distractors\n"
                    "- **Module C:** Academic Writing Task 1 (Data Selection & Overview)\n"
                    "- **Module D:** Academic Writing Task 2 (4-Paragraph Structure & Cohesion)\n"
                    "- **Module E:** Speaking Fluency, PPF Cue-Card Strategy & Part 3 Discussion\n"
                    "- **Module F:** Full Mock Tests & Diagnostic Review\n\n"
                    f"Học phí công bố tại `/courses`: Lớp Hybrid **{format_vnd(course['base_price_hybrid'])}** (đã bao gồm lớp giảng viên tối đa 8 HV và hệ thống AI luyện tập 24/7)."
                )
                follow_ups = ["Tham khảo giá các khóa học IELTS", "Placement test đánh giá những gì?"]
                next_actions = [{"label": "Xem khóa 5.5–6.5", "href": "/courses/ielts-upper-intermediate-65"}]

            elif intent == "COURSE_RECOMMENDATION":
                e_out = run_skill("check_course_eligibility", {"message": raw_msg})
                # Render human-facing eligibility explanation via existing verified formatter in consultation_service
                try:
                    from .consultation_service import _build_recommendation_reply
                except ImportError:
                    from consultation_service import _build_recommendation_reply

                s_out = run_skill("search_courses", {})
                reply = _build_recommendation_reply(raw_msg, s_out.data["courses"], english=is_en)
                elig = e_out.data["eligibility"]
                for m in elig.get("eligible_courses", []):
                    c = m["course"]
                    facts.append(
                        f"Khóa phù hợp điều kiện đầu vào: {c['title']} ({c.get('duration_weeks', 12)} tuần • Hybrid {format_vnd(c.get('base_price_hybrid'))})"
                    )
                suggestions = [
                    "Nếu điểm 4 kỹ năng chưa đồng đều (đặc biệt Writing/Speaking thấp hơn Overall từ 1.0 band), nên kiểm tra đầu vào chi tiết trước khi chốt lớp."
                ]
                follow_ups = [
                    "Tham khảo giá các khóa học IELTS",
                    "Placement test đánh giá những gì?",
                    "Khóa học kéo dài bao lâu?",
                ]
                next_actions = [
                    {"label": "Làm Placement Test 30p", "href": "/placement"},
                    {"label": "Xem Danh mục Khóa học", "href": "/courses"},
                ]

            elif intent == "CLASS_AVAILABILITY":
                cl_out = run_skill("get_class_availability", {})
                cohorts = cl_out.data["cohorts"]
                lines = [
                    f"- Lớp **{c['code']}** ({c['name']}): còn **{c['remaining_seats']}/{c['max_students']} chỗ trống**"
                    for c in cohorts
                ]
                facts = [f"{c['code']}: còn {c['remaining_seats']}/{c['max_students']} chỗ" for c in cohorts]
                reply = (
                    "Tình trạng chỗ trống các lớp Hybrid hiện hành tại ZIM WEB (ẩn thông tin cá nhân học viên theo quy định bảo mật):\n\n"
                    + "\n".join(lines)
                    + "\n\nBạn có thể chọn lớp phù hợp trực tiếp khi tạo đơn đăng ký tại `/courses`."
                )
                next_actions = [{"label": "Đăng ký khóa học", "href": "/courses"}]

            # --- ASSESSMENT AGENT FLOWS ---
            elif intent == "PLACEMENT_TEST":
                pl_out = run_skill("explain_placement_test", {})
                facts = [
                    "Mã khung đề: BP-QUICK-30M-V1 • Tổng thời gian: 30 phút (miễn phí, không bắt buộc đăng nhập trước).",
                    "4 hợp phần 4 kỹ năng: Listening (6 phút) • Reading (7 phút) • Writing (9 phút) • Speaking (8 phút).",
                    "Giới hạn minh bạch: Nếu chưa ghi âm hoặc không cấp quyền micro, kỹ năng Speaking giữ trạng thái NOT_ASSESSED; điểm chẩn đoán mang tính tham khảo xếp lớp nội bộ.",
                ]
                reply = (
                    "Dạ **có** ạ — Bài **Kiểm tra Trình độ Đầu vào 30 phút** tại **trang Kiểm tra Đầu vào** được thiết kế bám sát khung IELTS để đo sát trình độ hiện tại và xếp đúng lớp qua **đủ 4 kỹ năng**:\n\n"
                    "1. **Listening (6 phút):** Phát âm thanh tiếng Anh trực tiếp (chọn tốc độ 0.9x–1.1x) để đo năng lực nghe hiểu thực tế.\n"
                    "2. **Reading (7 phút):** Đọc hiểu đoạn văn học thuật, xác định ý chính và phân tích True/False/Not Given.\n"
                    "3. **Writing (9 phút):** Viết đoạn luận ngắn đánh giá khả năng triển khai ý, từ vựng và ngữ pháp.\n"
                    "4. **Speaking (8 phút):** Ghi âm trực tiếp qua Microphone (kèm nhận diện giọng nói) để đánh giá phản xạ nói (nếu chưa ghi âm/từ chối micro sẽ giữ trạng thái `NOT_ASSESSED`, không tự bịa điểm phát âm).\n\n"
                    "**Lưu ý minh bạch:** Kết quả là **Band chẩn đoán xếp lớp (Indicative Band)** có độ tin cậy cao cho việc chọn đúng khóa học tại ZIM WEB, không thay thế chứng chỉ IELTS chính thức."
                )
                follow_ups = [
                    "Tôi IELTS band 4.5 nên học khóa nào?",
                    "Tham khảo giá các khóa học IELTS",
                ]
                next_actions = [{"label": "Bắt đầu Placement Test miễn phí", "href": "/placement"}]

            elif intent == "ASSESSMENT_RESULT_EXPLAIN":
                ex_out = run_skill("explain_assessment_result", {"overall_band": ctx.get("overall_band", 5.0)})
                reply = f"Kết quả chẩn đoán Overall {ex_out.data['overall_band']} là mức điểm tham khảo nội bộ để đối chiếu điều kiện đầu vào tại `/courses`."

            # --- IELTS TUTOR AGENT FLOWS ---
            elif intent in (
                "IELTS_WRITING_GUIDANCE",
                "IELTS_LISTENING_GUIDANCE",
                "IELTS_READING_GUIDANCE",
                "IELTS_SPEAKING_GUIDANCE",
                "IELTS_VOCAB_GRAMMAR",
                "PRACTICE_GENERATION",
                "ACADEMIC_QUESTION",
            ):
                used_rag = True
                if intent == "PRACTICE_GENERATION":
                    sk = "listening" if "listening" in raw_msg.lower() else "writing" if "writing" in raw_msg.lower() else "reading"
                    pr_out = run_skill("generate_practice_questions", {"skill": sk, "count": 3})
                    q_lines = [
                        f"{i}. [{q['question_type']}] {q['prompt']}"
                        for i, q in enumerate(pr_out.data["questions"], 1)
                    ]
                    reply = (
                        f"Dưới đây là các câu hỏi luyện tập kỹ năng **{sk.upper()}** trích từ ngân hàng câu hỏi kiểm định của ZIM WEB (đáp án chấm điểm được ẩn để bạn tự luyện tập):\n\n"
                        + "\n".join(q_lines)
                    )
                    next_actions = [{"label": "Luyện tập thêm tại Thư viện Bài học", "href": "/lessons"}]
                else:
                    skill_map = {
                        "IELTS_WRITING_GUIDANCE": "writing",
                        "IELTS_LISTENING_GUIDANCE": "listening",
                        "IELTS_READING_GUIDANCE": "reading",
                        "IELTS_SPEAKING_GUIDANCE": "speaking",
                        "IELTS_VOCAB_GRAMMAR": "general",
                        "ACADEMIC_QUESTION": None,
                    }
                    target_skill = skill_map[intent]
                    rag_out = run_skill(
                        "retrieve_ielts_evidence",
                        {"query": raw_msg, "skill": target_skill, "top_k": 3},
                    )
                    curated_list = rag_out.data.get("curated_strategies", [])
                    primary_entry = curated_list[0] if curated_list else None

                    if intent == "IELTS_WRITING_GUIDANCE":
                        # Check if learner submitted an actual essay draft (>= 25 words) requesting formative feedback
                        word_count = len(raw_msg.split())
                        wants_eval = word_count >= 28 and bool(
                            re.search(r"(nhận xét|chấm|đánh giá|feedback|evaluate|review|essay:|bài viết:)", raw_msg, re.IGNORECASE)
                        )
                        if wants_eval:
                            ev_out = run_skill("evaluate_writing_formatively", {"essay_text": raw_msg})
                            res_d = ev_out.data.get("result") or {}
                            scores = res_d.get("criteria_scores") or {}
                            reply = (
                                f"**Nhận xét Tham khảo IELTS Writing (TR, CC, LR, GRA)** — Band ước tính: **{res_d.get('overall_estimated_band', 6.0)}** *(Formative — không thay thế điểm thi chính thức)*:\n\n"
                                f"- **Task Response (TR):** `{scores.get('task_response', 6.0)}` | **Coherence & Cohesion (CC):** `{scores.get('coherence_cohesion', 6.0)}`\n"
                                f"- **Lexical Resource (LR):** `{scores.get('lexical_resource', 6.0)}` | **Grammatical Range & Accuracy (GRA):** `{scores.get('grammatical_range_accuracy', 6.0)}`\n"
                                f"- **Điểm mạnh:** {'; '.join(res_d.get('strengths', [])[:2])}\n"
                                f"- **Cần cải thiện:** {'; '.join(res_d.get('weaknesses', [])[:2])}"
                            )
                            facts = [
                                f"Độ dài văn bản phân tích: {word_count} từ • Band ước tính nội bộ: {res_d.get('overall_estimated_band', 6.0)}",
                            ]
                            suggestions = list(res_d.get("recommended_focus_areas", [])[:2])
                            next_actions = [{"label": "Luyện viết chuyên sâu tại /portal/student", "href": "/portal/student"}]
                        else:
                            if is_en:
                                reply = (
                                    "To build strong **IELTS Writing (TR, CC, LR, GRA)** performance in Task 2 (minimum 250 words, ~40 minutes):\n\n"
                                    "1. **Task Response (TR):** Address every part of the prompt, state a clear position in your introduction, and support each main idea with concrete explanations and examples.\n"
                                    "2. **Coherence and Cohesion (CC):** Use a clear **4-paragraph structure** (Introduction: Paraphrase + Thesis Statement; Body 1 & Body 2: Topic Sentence → Explain → Specific Example → Link; Conclusion: Restate position without new arguments) and natural linking devices rather than mechanical connectors.\n"
                                    "3. **Lexical Resource (LR):** Use accurate topic-specific collocations and avoid repetitive phrasing.\n"
                                    "4. **Grammatical Range & Accuracy (GRA):** Balance error-free simple sentences with complex clauses (`although`, `while`, relative clauses, conditionals)."
                                )
                            else:
                                reply = (
                                    "Để học hiệu quả **IELTS Writing Task 2** (tối thiểu 250 từ trong 40 phút, chấm theo 4 tiêu chí **Writing (TR, CC, LR, GRA)**), bạn nên bắt đầu theo lộ trình 4 bước sau:\n\n"
                                    "1. **Nắm vững cấu trúc 4 đoạn chuẩn mực (Coherence & Cohesion — CC):**\n"
                                    "   - **Introduction (2 câu):** Paraphrase lại vấn đề của đề bài + nêu rõ lập trường xuyên suốt (*Thesis Statement*).\n"
                                    "   - **Body Paragraph 1 & 2 (mỗi đoạn 5–6 câu):** Mở đoạn bằng *Topic Sentence* nêu luận điểm chính → *Explain* (giải thích nguyên nhân/cơ chế) → *Example* (ví dụ thực tế, học thuật) → *Link* (chốt lại liên hệ với đề).\n"
                                    "   - **Conclusion (1–2 câu):** Tóm lược lại lập trường và 2 luận điểm chính, tuyệt đối không mở thêm ý mới.\n"
                                    "2. **Trả lời trọn vẹn yêu cầu đề (Task Response — TR):** Phân biệt rõ 4 dạng đề chính (*Opinion / Agree-Disagree*, *Discussion + Opinion*, *Problem–Solution*, *Two-Part Question*) để không bỏ sót vế hỏi.\n"
                                    "3. **Tích lũy cụm từ học thuật (Lexical Resource — LR) & Câu phức chính xác (GRA):** Học collocations theo chủ điểm quen thuộc (*Education, Technology, Environment*) và ưu tiên viết câu phức đúng ngữ pháp trước khi dùng cấu trúc quá cầu kỳ."
                                )
                            facts = [
                                "Writing Task 2 chiếm 2/3 tổng điểm bài thi Writing; yêu cầu tối thiểu 250 từ trong khoảng 40 phút.",
                                "4 tiêu chí chấm điểm công khai: Task Response (TR), Coherence & Cohesion (CC), Lexical Resource (LR), Grammatical Range & Accuracy (GRA).",
                            ]
                            suggestions = [
                                "Luyện lập dàn ý 5 phút (Thesis + 2 Topic Sentences + 2 Examples) trước khi đặt bút viết bất kỳ đề Task 2 nào.",
                                "Kiểm tra lại 5 phút cuối bài để rà lỗi chia động từ, mạo từ (a/an/the) và lỗi câu ghép thiếu liên từ (comma splice).",
                            ]
                            follow_ups = [
                                "Tôi đang yếu Listening, nên luyện gì?",
                                "Tôi IELTS band 4.5 nên học khóa nào?",
                            ]
                            next_actions = [{"label": "Học bài giảng Writing tại /lessons", "href": "/lessons"}]

                    elif intent == "IELTS_LISTENING_GUIDANCE":
                        reply = (
                            "Khi đang **yếu kỹ năng IELTS Listening**, bạn nên tập trung khắc phục theo **4 phương pháp thực chiến** dựa trên nguyên nhân mất điểm phổ biến nhất:\n\n"
                            "1. **Đọc trước & dự đoán loại từ (Pre-listening Prediction):** Tận dụng 30 giây trước mỗi phần để gạch chân từ khóa cố định (tên riêng, mốc thời gian) và xác định chỗ trống cần điền *danh từ số ít/nhiều (`-s/-es`), động từ hay con số* nhằm tránh mất điểm oan ở Part 1 & Part 4.\n"
                            "2. **Nhận diện bẫy tự sửa thông tin (Self-correction Distractors):** Trong hội thoại Part 1 & Part 3, người nói rất hay đưa ra một thông tin gây nhiễu rồi đổi ý ngay sau các từ tín hiệu như *'Actually'*, *'Sorry, I meant...'*, *'However'*, *'No, let's stick with...'*.\n"
                            "3. **Học từ đồng nghĩa theo cụm (Paraphrase Mapping) cho Part 2 & Part 3:** Đáp án đúng trong Multiple Choice / Matching hiếm khi lặp lại nguyên văn từ trong câu hỏi mà được diễn đạt lại bằng cụm từ tương đương nghĩa.\n"
                            "4. **Nghe sâu đối chiếu Transcript & Nghe chép chính tả chọn lọc (Targeted Dictation):** Sau mỗi bài luyện, đừng chỉ đếm số câu đúng — hãy mở transcript khoanh tròn chính xác vị trí chứa đáp án, phân loại nguyên nhân sai (*không biết từ vựng / không nhận ra nối âm / mắc bẫy distractor / sai chính tả*) để ôn tập có trọng tâm."
                        )
                        facts = [
                            "Bài thi IELTS Listening gồm 4 Parts (40 câu hỏi, khoảng 30 phút nghe), độ khó và mật độ từ học thuật tăng dần từ Part 1 đến Part 4.",
                            "Hai nhóm lỗi gây mất điểm nhiều nhất ở band 4.0–5.5 là bẫy tự đính chính thông tin (distractors) và lỗi chính tả / số ít - số nhiều.",
                        ]
                        suggestions = [
                            "Bắt đầu bằng việc chuẩn hóa tỷ lệ đúng Part 1 & Part 2 đạt tối thiểu 16/20 câu trước khi dồn sức cho Multiple Choice dài ở Part 3.",
                        ]
                        follow_ups = [
                            "Tôi muốn học Writing Task 2.",
                            "Placement test đánh giá những gì?",
                            "Tôi IELTS band 4.5 nên học khóa nào?",
                        ]
                        next_actions = [
                            {"label": "Luyện kỹ năng Listening tại /lessons", "href": "/lessons"},
                            {"label": "Kiểm tra đầu vào 30 phút", "href": "/placement"},
                        ]

                    elif intent == "IELTS_SPEAKING_GUIDANCE":
                        if is_en:
                            reply = (
                                "In **IELTS Speaking** (assessed equally across **Fluency & Coherence, Lexical Resource, Grammatical Range & Accuracy, and Pronunciation**), "
                                "the **PPF (Past–Present–Future) framework** from *IELTS Speaking Master Plan* helps extend Part 2 Cue Card turns naturally for 2 full minutes:\n\n"
                                "1. **Past Context:** Briefly explain the background or how the experience started.\n"
                                "2. **Present Details & Feelings:** Describe the core subject vividly using natural collocations.\n"
                                "3. **Future Reflection:** Conclude with future plans or lasting lessons, naturally showcasing multiple verb tenses for GRA.\n\n"
                                "*Transparency note: Text-based AI review covers FC, LR, and GRA only; Pronunciation requires audio recording and instructor review.*"
                            )
                        else:
                            reply = primary_entry["content"] if primary_entry else "Hướng dẫn luyện tập IELTS Speaking theo 4 tiêu chí FC, LR, GRA, Pronunciation."
                        facts = [
                            "4 tiêu chí chấm Speaking: Fluency & Coherence (FC), Lexical Resource (LR), Grammatical Range & Accuracy (GRA), Pronunciation (P).",
                            "Chiến thuật PPF (Past–Present–Future) giúp kéo dài bài nói Part 2 đủ 2 phút và tự nhiên đa dạng hóa thì động từ.",
                        ]
                        next_actions = [{"label": "Xem bài học Speaking", "href": "/lessons"}]

                    elif intent == "IELTS_READING_GUIDANCE":
                        if is_en:
                            reply = (
                                "In **IELTS Academic Reading** (3 passages, 40 questions, 60 minutes — recommended 15/20/25 min split):\n\n"
                                "- **TRUE / YES:** The passage confirms the exact meaning of the statement (usually via lexical paraphrasing).\n"
                                "- **FALSE / NO:** The passage explicitly states the **direct opposite** or contradicts the statement.\n"
                                "- **NOT GIVEN:** There is insufficient evidence in the text to verify or refute the claim — never extrapolate from outside knowledge.\n"
                                "- Combine **Scanning** for anchor keywords (names, dates, technical terms) with careful reading of the surrounding 2–3 sentences."
                            )
                        else:
                            reply = primary_entry["content"] if primary_entry else "Chiến thuật làm bài IELTS Reading có dẫn chứng."
                        facts = [
                            "IELTS Reading gồm 3 bài đọc (40 câu trong 60 phút, không có thời gian cộng thêm để chuyển đáp án như thi giấy Listening).",
                        ]
                        next_actions = [{"label": "Xem bài học Reading", "href": "/lessons"}]

                    else:
                        # Hybrid LLM + RAG natural conversational synthesis (falls back gracefully if no API key)
                        llm_reply: Optional[str] = None
                        api_key = os.getenv("GEMINI_API_KEY", "").strip()
                        if api_key:
                            try:
                                from google import genai  # type: ignore

                                rag_ctx = primary_entry["content"] if primary_entry else ""
                                sys_prompt = (
                                    "Bạn là Trợ lý Học thuật & Tư vấn AI thân thiện, tự nhiên như người thật của ZIM WEB (nền tảng luyện thi IELTS). "
                                    "Hãy trả lời ngắn gọn, tự nhiên, lịch sự, đúng trọng tâm bằng ngôn ngữ của người dùng. "
                                    "Không tự bịa học phí hay cam kết điểm số. Thông tin chuẩn ZIM WEB: khóa học Lớp Hybrid từ IELTS Foundation (3.490.000đ) đến Upper-Intermediate (8.490.000đ) và Master (13.490.000đ), mã thành viên mới WELCOME10 giảm 10% (7 ngày), mỗi lớp dạy đủ 4 kỹ năng tối đa 8 học viên + trợ lý AI 24/7, có Placement Test 30 phút miễn phí."
                                )
                                prompt_text = (
                                    f"Ngữ cảnh học liệu ZIM WEB:\n{rag_ctx[:800]}\n\nCâu hỏi của người dùng:\n{raw_msg}"
                                    if rag_ctx
                                    else f"Câu hỏi của người dùng:\n{raw_msg}"
                                )
                                client_g = genai.Client(api_key=api_key)
                                resp_g = client_g.models.generate_content(
                                    model="gemini-2.5-flash",
                                    contents=prompt_text,
                                    config={
                                        "system_instruction": sys_prompt,
                                        "temperature": 0.45,
                                        "max_output_tokens": 350,
                                    },
                                )
                                cand = (getattr(resp_g, "text", None) or "").strip()
                                if cand:
                                    llm_reply = cand
                            except Exception:
                                llm_reply = None

                        reply = (
                            llm_reply
                            or (primary_entry["content"] if primary_entry else None)
                            or "Chào bạn! Mình luôn sẵn sàng hỗ trợ về lộ trình học IELTS 4 kỹ năng, học phí, ưu đãi WELCOME10 hoặc giải đáp bài tập. Bạn chia sẻ rõ hơn điều bạn đang quan tâm nhé!"
                        )
                        next_actions = [{"label": "Khám phá Thư viện Học liệu", "href": "/resources"}]

            # --- LEARNING COACH AGENT FLOWS (AUTHENTICATED STUDENT / TEACHER / ADMIN) ---
            elif intent in ("STUDENT_PROGRESS", "SKILL_WEAKNESS_ANALYSIS", "STUDY_PLAN_REQUEST"):
                # Detect if caller tries to mention another student's ID in prompt (e.g. usr_student_02 / student_b)
                explicit_other_id: Optional[str] = None
                id_match = re.search(r"\b(usr_student_[0-9a-zA-Z_]+|student_[0-9a-zA-Z_-]+|[0-9a-f]{8}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{12})\b", raw_msg)
                if id_match:
                    explicit_other_id = id_match.group(1)

                prog_out = run_skill("get_student_progress", {"student_id": explicit_other_id} if explicit_other_id else {})
                weak_out = run_skill("analyze_skill_weaknesses", {"student_id": explicit_other_id} if explicit_other_id else {})
                plan_out = run_skill("create_study_plan", {"student_id": explicit_other_id} if explicit_other_id else {})

                p_data = prog_out.data
                w_data = weak_out.data
                pl_data = plan_out.data
                alloc = pl_data["schedule_allocation"]

                facts = [
                    f"Band ước tính hiện tại: {p_data['current_estimated_band']} → Mục tiêu Overall: {p_data['target_overall_band']} ({p_data['assessment_provenance']})",
                    f"Bài học đã hoàn thành: {p_data['lessons_completed_count']}/{p_data['lessons_tracked_count']} • Bài tập đã nộp: {p_data['recent_submissions_count']} • Lỗi ghi nhận trong Mistake Vault: {p_data['mistake_vault_count']}",
                    f"Thứ tự kỹ năng cần ưu tiên theo khoảng cách điểm: {', '.join(s.upper() for s in w_data['priority_focus_order'][:2])}",
                ]
                suggestions = [
                    f"Phân bổ {pl_data['weekly_hours']} giờ/tuần đề xuất: Writing {alloc['writing_task_1_and_2_hours']}h • Speaking {alloc['speaking_fluency_and_part2_3_hours']}h • Reading {alloc['reading_timed_passages_hours']}h • Listening {alloc['listening_dictation_and_mistake_vault_hours']}h.",
                    "Hoàn thành bài viết định kỳ và xem lại các lỗi ngữ pháp lặp lại trong Mistake Vault trước buổi học tiếp theo.",
                ]
                top_weak_skill = (w_data.get("priority_focus_order") or ["writing"])[0]
                try:
                    from .knowledge_service import retrieve_ielts_knowledge
                    coach_rag = retrieve_ielts_knowledge(
                        query=f"IELTS {p_data['current_estimated_band']} to {p_data['target_overall_band']} {top_weak_skill} practice strategy",
                        top_k=2,
                    )
                    coach_items = coach_rag.get("results") or []
                    if coach_items:
                        suggestions.append(f"Đã chuẩn bị bài tập luyện tập trọng tâm cho kỹ năng {top_weak_skill.upper()}.")
                except Exception:
                    pass

                reply = (
                    f"Dưới đây là tổng hợp **tiến độ học tập cá nhân** của bạn (`{caller.full_name}`):\n\n"
                    f"- **Trình độ hiện tại → Mục tiêu:** Band **{p_data['current_estimated_band']}** → Mục tiêu Overall **{p_data['target_overall_band']}**\n"
                    f"- **Mục tiêu từng kỹ năng:** Listening `{p_data['target_skills']['listening']}` • Reading `{p_data['target_skills']['reading']}` • Writing `{p_data['target_skills']['writing']}` • Speaking `{p_data['target_skills']['speaking']}`\n"
                    f"- **Tiến độ thực hiện:** Đã hoàn thành **{p_data['lessons_completed_count']}** bài học, nộp **{p_data['recent_submissions_count']}** bài tập thực hành và lưu **{p_data['mistake_vault_count']}** mục ôn tập trong Mistake Vault.\n"
                    f"- **Trọng tâm ưu tiên tuần này:** Tập trung nâng **{', '.join(s.capitalize() for s in w_data['priority_focus_order'][:2])}** với quỹ thời gian **{pl_data['weekly_hours']} giờ/tuần**."
                )
                follow_ups = [
                    "Tôi muốn học Writing Task 2.",
                    "Tôi đang yếu Listening, nên luyện gì?",
                ]
                next_actions = [{"label": "Mở Bảng điều khiển Học viên", "href": "/portal/student"}]

            # --- TEACHER ASSISTANT AGENT FLOWS ---
            elif intent in ("TEACHER_CLASS_SUMMARY", "TEACHER_DRAFT_FEEDBACK", "TEACHER_LESSON_PREP"):
                if intent == "TEACHER_DRAFT_FEEDBACK":
                    fb_out = run_skill("draft_teacher_feedback", {"submission_text": raw_msg})
                    requires_approval = True
                    rag_refs = fb_out.data.get("rag_context") or []
                    facts = [f"{r['document']} (tr.{r['page']})" for r in rag_refs]
                    reply = (
                        "**[BẢN NHÁP — CẦN GIẢNG VIÊN DUYỆT TRƯỚC KHI CÔNG BỐ]**\n\n"
                        f"- **Điểm mạnh ghi nhận:** {fb_out.data['strengths_draft'][0]}\n"
                        f"- **Lỗi ưu tiên cần sửa:** {' '.join(fb_out.data['priority_fixes_draft'])}\n"
                        f"- **Hành động tuần tới:** {fb_out.data['next_week_action_draft']}\n\n"
                        "*Lưu ý quản trị: Bản nháp này không tự động ghi đè điểm số hay hiển thị cho học viên khi Giảng viên chưa xác nhận.*"
                    )
                elif intent == "TEACHER_LESSON_PREP":
                    lp_out = run_skill("prepare_lesson_activity", {"topic": raw_msg})
                    requires_approval = True
                    rag_refs = lp_out.data.get("rag_context") or []
                    facts = [f"{r['document']} (tr.{r['page']}): {r['snippet'][:100]}" for r in rag_refs]
                    ref_block = ""
                    reply = (
                        "**[KHUNG HOẠT ĐỘNG ĐỀ XUẤT 90 PHÚT — DÀNH RIÊNG CHO GIẢNG VIÊN]**\n\n"
                        + "\n".join(f"- {step}" for step in lp_out.data["agenda"])
                        + ref_block
                    )
                else:
                    cls_match = re.search(r"\b(IELTS-\d{4}-[A-Z]|IELTS[AB]|ZIM70A|ZIMLAB|cls_[a-zA-Z0-9_]+)\b", raw_msg, re.IGNORECASE)
                    cls_param = {"class_id": cls_match.group(1)} if cls_match else {}
                    tc_out = run_skill("get_assigned_class_context", cls_param)
                    classes = tc_out.data["classes"]
                    facts = [f"{c['code']}: {c['name']} ({c['student_count']}/{c['max_students']} học viên)" for c in classes]
                    reply = (
                        f"Bạn hiện được phân công phụ trách **{len(classes)} lớp học**:\n\n"
                        + ("\n".join(f"- **{c['code']}** — {c['name']} ({c['student_count']}/{c['max_students']} học viên)" for c in classes) or "- Chưa có lớp nào được gán cho tài khoản của bạn.")
                    )
                next_actions = [{"label": "Mở Cổng Giảng viên", "href": "/portal/teacher"}]

            # --- ADMIN ASSISTANT AGENT FLOWS ---
            elif intent in ("ADMIN_METRICS_SUMMARY", "ADMIN_AUDIT_SUMMARY", "ADMIN_DATA_QUALITY"):
                if intent == "ADMIN_AUDIT_SUMMARY":
                    au_out = run_skill("get_audit_summary", {"limit": 20})
                    facts = [
                        f"Bản ghi kiểm toán gần nhất: {au_out.data['recent_audit_logs_count']}",
                        f"Sự kiện chặn truy cập trái phép trong phiên: {au_out.data['security_permission_denials_recorded']}",
                    ]
                    reply = (
                        f"**Tóm tắt Nhật ký Kiểm toán (Chế độ Chỉ đọc — Admin):** Đã ghi nhận **{au_out.data['recent_audit_logs_count']}** thao tác hệ thống gần nhất và "
                        f"**{au_out.data['security_permission_denials_recorded']}** sự kiện từ chối truy cập trái thẩm quyền."
                    )
                elif intent == "ADMIN_DATA_QUALITY":
                    dq_out = run_skill("identify_data_quality_issues", {})
                    issues = dq_out.data.get("issues") or []
                    formatted_issues = [
                        f"[{item.get('issue_code', 'ISSUE')}] (Mức độ: {item.get('severity', 'INFO')}, Số lượng: {item.get('count', 1)}) — {item.get('mitigation', '')}"
                        if isinstance(item, dict) else str(item)
                        for item in issues[:3]
                    ]
                    facts = [
                        f"Tổng số lưu ý chất lượng dữ liệu: {dq_out.data['issues_found']}",
                        *formatted_issues,
                    ]
                    issue_lines = "\n".join(f"- {line}" for line in formatted_issues)
                    detail_block = f"\n\n**Chi tiết lưu ý:**\n{issue_lines}" if issue_lines else ""
                    reply = (
                        f"**Báo cáo Chất lượng Dữ liệu (Chế độ Chỉ đọc):** Phát hiện **{dq_out.data['issues_found']}** lưu ý vận hành; không có thao tác xóa hay sửa dữ liệu tự động nào được thực thi."
                        f"{detail_block}"
                    )
                else:
                    op_out = run_skill("get_authorized_operational_metrics", {})
                    d = op_out.data
                    facts = [
                        f"Khóa học chính thức đang mở: {d['canonical_courses_active']}",
                        f"Đơn hàng mẫu kiểm tra: {d['recent_orders_sampled']} (Đã thanh toán: {d['orders_paid']}, Chờ đối soát: {d['orders_pending_reconciliation']})",
                    ]
                    reply = (
                        f"**Tổng hợp Vận hành Quản trị (Chế độ Chỉ đọc):** Hệ thống hiện có **{d['canonical_courses_active']}** khóa học chính thức đang mở; "
                        f"trong **{d['recent_orders_sampled']}** đơn gần nhất có **{d['orders_paid']}** đơn `PAID` và **{d['orders_pending_reconciliation']}** đơn `PENDING` chờ đối soát thủ công."
                    )
                next_actions = [{"label": "Mở Cổng Quản trị", "href": "/portal/admin"}]

            else:
                reply = "Bạn vui lòng nêu rõ hơn nội dung cần hỗ trợ về khóa học IELTS, học phí hoặc kỹ năng làm bài."

        except AgentPermissionError as perm_err:
            return AgentTurnResponse(
                request_id=request_id,
                conversation_id=conv_id,
                agent_id=agent_id,
                agent_label=agent_label,
                agent_version=spec.version,
                intent=intent,
                status="PERMISSION_DENIED",
                reply=f"{perm_err.message} (Mã bảo mật: {perm_err.code})",
                confidence=1.0,
                latency_ms=round((time.perf_counter() - start_time) * 1000, 2),
                execution_mode="RBAC_ENFORCED",
            )
        except SkillExecutionError as sk_err:
            return AgentTurnResponse(
                request_id=request_id,
                conversation_id=conv_id,
                agent_id=agent_id,
                agent_label=agent_label,
                agent_version=spec.version,
                intent=intent,
                status="ABSTAINED",
                reply=f"Hệ thống tạm thời chưa thể hoàn tất tra cứu kỹ năng chuyên biệt ({sk_err.message}). Bạn vui lòng thử lại sau giây lát.",
                confidence=0.0,
                latency_ms=round((time.perf_counter() - start_time) * 1000, 2),
                execution_mode="SKILL_ERROR_SAFE_FALLBACK",
            )

        try:
            from .citation_sanitizer import strip_user_facing_citations
        except ImportError:
            from citation_sanitizer import strip_user_facing_citations
        clean_reply = strip_user_facing_citations(redact_secrets(reply))
        self._remember_turn(conv_id, caller, raw_msg, clean_reply, intent)

        return AgentTurnResponse(
            request_id=request_id,
            conversation_id=conv_id,
            agent_id=agent_id,
            agent_label=agent_label,
            agent_version=spec.version,
            intent=intent,
            status="ANSWERED",
            reply=clean_reply,
            cited_sources=evidence,
            invoked_skills=invoked_skills,
            retrieved_facts=[redact_secrets(f) for f in facts],
            ai_suggestions=[redact_secrets(s) for s in suggestions],
            suggested_prompts=follow_ups,
            next_actions=next_actions,
            requires_human_approval=requires_approval,
            confidence=0.96,
            latency_ms=round((time.perf_counter() - start_time) * 1000, 2),
            execution_mode="AGENT_CORE_HYBRID_RAG" if used_rag else "AGENT_CORE_STRUCTURED",
            used_llm=False,
            used_rag=used_rag,
            model_used=None,
        )


agent_core = MultiAgentCore()
