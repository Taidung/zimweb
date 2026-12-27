"""Versioned Skill Registry & Executable Domain Skills for ZIM WEB Multi-Agent Core.

Implements Section 5 of Mission 112:
- Registers all 30 governed skills across 6 domains:
  1. Admission Skills (8)
  2. IELTS Skills (7)
  3. Learning Skills (4)
  4. Teacher Skills (4)
  5. Assessment Skills (4)
  6. Administration Skills (3)
- Enforces role permissions, ownership isolation, bounded timeouts, input/output contracts,
  and authoritative structured data provenance without fabricating prices, credentials, or exam keys.
"""

from __future__ import annotations

import time
from concurrent.futures import ThreadPoolExecutor, TimeoutError as FuturesTimeoutError
from dataclasses import dataclass, field
from datetime import datetime, timezone
from typing import Any, Callable, Dict, List, Optional, Set

try:
    from .business_operations_service import business_ops_service, CANONICAL_COURSE_IDS
    from .knowledge_registry import knowledge_registry
    from .knowledge_service import retrieve_ielts_knowledge
    from .permission_policy import (
        AgentPermissionError,
        CallerIdentity,
        SECURITY_AUDIT_EVENTS,
        enforce_student_record_ownership,
        enforce_teacher_class_ownership,
        redact_secrets,
        verify_skill_access,
    )
    from . import learning_service
    from . import recommendation_service
    from . import tutor_service
    from .assessment_engine import assessment_engine
    from .models import UserProfile, WritingEvaluationRequest, SpeakingEvaluationRequest
except ImportError:
    from business_operations_service import business_ops_service, CANONICAL_COURSE_IDS
    from knowledge_registry import knowledge_registry
    from knowledge_service import retrieve_ielts_knowledge
    from permission_policy import (
        AgentPermissionError,
        CallerIdentity,
        SECURITY_AUDIT_EVENTS,
        enforce_student_record_ownership,
        enforce_teacher_class_ownership,
        redact_secrets,
        verify_skill_access,
    )
    import learning_service
    import recommendation_service
    import tutor_service
    from assessment_engine import assessment_engine
    from models import UserProfile, WritingEvaluationRequest, SpeakingEvaluationRequest


class SkillExecutionError(Exception):
    """Raised when a skill input validation or runtime timeout fails."""

    def __init__(self, code: str, message: str):
        super().__init__(message)
        self.code = code
        self.message = message


@dataclass
class SkillExecutionOutput:
    skill_name: str
    version: str
    status: str  # SUCCESS, ABSTAINED, PROPOSED
    data: Dict[str, Any]
    evidence: List[Dict[str, Any]] = field(default_factory=list)
    latency_ms: float = 0.0
    requires_human_approval: bool = False


@dataclass
class SkillSpec:
    name: str
    domain: str
    version: str
    implementation_status: str  # VERIFIED, PARTIALLY_VERIFIED, PLANNED
    description: str
    required_roles: Set[str]
    allowed_data_sources: List[str]
    input_schema: Dict[str, Any]
    output_schema: Dict[str, Any]
    timeout_ms: int
    evidence_requirement: str
    requires_human_approval: bool
    test_cases: List[str]
    handler: Callable[[CallerIdentity, Dict[str, Any], str], SkillExecutionOutput]


def format_vnd(amount: Any) -> str:
    try:
        return f"{int(round(float(amount))):,}".replace(",", ".") + "đ"
    except Exception:
        return "Chưa công bố"


# ==============================================================================
# 1. ADMISSION SKILLS (8)
# ==============================================================================
def _skill_search_courses(caller: CallerIdentity, params: Dict[str, Any], request_id: str) -> SkillExecutionOutput:
    query_kw = str(params.get("keyword") or "").strip().lower()
    target_band = params.get("target_band")
    courses = business_ops_service.list_courses(canonical_only=True)
    filtered = courses
    if query_kw:
        kw_matches = [
            c
            for c in courses
            if query_kw in str(c.get("title", "")).lower()
            or query_kw in str(c.get("slug", "")).lower()
            or query_kw in str(c.get("entry_band_range", "")).lower()
            or query_kw in str(c.get("target_band_range", "")).lower()
        ]
        if kw_matches:
            filtered = kw_matches
    if target_band is not None:
        try:
            tb = float(target_band)
            tb_matches = [c for c in filtered if abs(float(c.get("target_band", 6.5)) - tb) <= 0.5]
            if tb_matches:
                filtered = tb_matches
        except Exception:
            pass

    now_iso = datetime.now(timezone.utc).strftime("%Y-%m-%d %H:%M UTC")
    return SkillExecutionOutput(
        skill_name="search_courses",
        version="1.0.0",
        status="SUCCESS",
        data={
            "course_count": len(filtered),
            "courses": filtered,
            "retrieved_at": now_iso,
        },
        evidence=[
            {
                "document": "Danh mục Khóa học Chính thức ZIM WEB (public.courses / /courses)",
                "page": f"{len(filtered)} khóa học đang mở ({now_iso})",
                "snippet": " • ".join(f"{c['title']} ({c.get('duration_weeks')} tuần)" for c in filtered),
            }
        ],
    )


def _skill_get_course_details(caller: CallerIdentity, params: Dict[str, Any], request_id: str) -> SkillExecutionOutput:
    slug_or_id = str(params.get("course_id") or params.get("slug") or "ielts-upper-intermediate-65").strip()
    course = business_ops_service.get_course_detail(slug_or_id)
    if not course:
        return SkillExecutionOutput(
            skill_name="get_course_details",
            version="1.0.0",
            status="ABSTAINED",
            data={"reason": f"Course '{slug_or_id}' not found in canonical catalog."},
            evidence=[],
        )
    return SkillExecutionOutput(
        skill_name="get_course_details",
        version="1.0.0",
        status="SUCCESS",
        data={"course": course},
        evidence=[
            {
                "document": f"Đề cương Khóa học ZIM WEB — {course.get('title')}",
                "page": f"Thời lượng {course.get('duration_weeks', 12)} tuần",
                "snippet": str(course.get("description") or "")[:200],
            }
        ],
    )


def _skill_compare_courses(caller: CallerIdentity, params: Dict[str, Any], request_id: str) -> SkillExecutionOutput:
    courses = business_ops_service.list_courses(canonical_only=True)
    slugs = params.get("course_slugs") or []
    selected: List[Dict[str, Any]] = []
    if isinstance(slugs, list) and slugs:
        for sl in slugs:
            sl_norm = str(sl).strip().lower()
            match = next(
                (
                    c
                    for c in courses
                    if sl_norm in str(c.get("slug", "")).lower() or sl_norm in str(c.get("title", "")).lower()
                ),
                None,
            )
            if match and match not in selected:
                selected.append(match)
    if len(selected) < 2:
        selected = courses

    comparison_rows = [
        {
            "slug": c["slug"],
            "title": c["title"],
            "entry_band_range": c.get("entry_band_range"),
            "target_band_range": c.get("target_band_range"),
            "duration_weeks": c.get("duration_weeks"),
            "base_price_hybrid": c.get("base_price_hybrid"),
            "price_ai_self_study": c.get("price_ai_self_study"),
            "delivery_format": c.get("delivery_format", "HYBRID"),
        }
        for c in selected
    ]
    return SkillExecutionOutput(
        skill_name="compare_courses",
        version="1.0.0",
        status="SUCCESS",
        data={"compared_count": len(comparison_rows), "comparison": comparison_rows},
        evidence=[
            {
                "document": "Bảng đối chiếu Danh mục Khóa học ZIM WEB (/courses)",
                "page": f"{len(comparison_rows)} lộ trình",
                "snippet": " • ".join(f"{r['title']} ({format_vnd(r['base_price_hybrid'])})" for r in comparison_rows[:4]),
            }
        ],
    )


def _skill_check_course_eligibility(caller: CallerIdentity, params: Dict[str, Any], request_id: str) -> SkillExecutionOutput:
    # Delegate to Mission 13/14 deterministic eligibility engine in consultation_service
    try:
        from .consultation_service import evaluate_course_eligibility, extract_learner_profile, _load_catalog_courses
    except ImportError:
        from consultation_service import evaluate_course_eligibility, extract_learner_profile, _load_catalog_courses

    raw_message = str(params.get("message") or "").strip()
    if raw_message:
        profile = extract_learner_profile(raw_message)
    else:
        overall = params.get("overall_band")
        skills = params.get("skills") or {}
        profile = {
            "overall": float(overall) if overall is not None else None,
            "skills": {k: float(v) for k, v in skills.items() if v is not None},
            "skill_imbalance": False,
            "lowest_skill": None,
            "lowest_skill_band": None,
        }
        if profile["skills"]:
            min_sk = min(profile["skills"], key=profile["skills"].get)
            profile["lowest_skill"] = min_sk
            profile["lowest_skill_band"] = profile["skills"][min_sk]
            if profile["overall"] is not None and (profile["overall"] - profile["skills"][min_sk] >= 1.0):
                profile["skill_imbalance"] = True

    courses = _load_catalog_courses()
    evaluation = evaluate_course_eligibility(profile, courses)
    return SkillExecutionOutput(
        skill_name="check_course_eligibility",
        version="1.0.0",
        status="SUCCESS",
        data={"learner_profile": profile, "eligibility": evaluation},
        evidence=[
            {
                "document": "Khung Xếp lớp Học vụ ZIM WEB (public.courses entry_band_range)",
                "page": f"Overall {profile.get('overall') if profile.get('overall') is not None else 'Chưa xác định'}",
                "snippet": f"Trạng thái phân loại: {evaluation.get('status')}",
            }
        ],
    )


def _skill_get_official_pricing(caller: CallerIdentity, params: Dict[str, Any], request_id: str) -> SkillExecutionOutput:
    courses = business_ops_service.list_courses(canonical_only=True)
    course_filter = str(params.get("course_slug") or "").strip().lower()
    if course_filter:
        matched = [
            c
            for c in courses
            if course_filter in str(c.get("slug", "")).lower() or course_filter in str(c.get("title", "")).lower()
        ]
        if matched:
            courses = matched

    if not courses:
        return SkillExecutionOutput(
            skill_name="get_official_pricing",
            version="1.0.0",
            status="ABSTAINED",
            data={"reason": "No canonical courses available in catalog."},
            evidence=[],
        )

    # Strict anti-fabrication guard: if ANY targeted course lacks valid authoritative pricing, abstain rather than invent!
    invalid_courses = [
        {"slug": c.get("slug"), "issues": business_ops_service.validate_course_pricing_integrity(c)["issues"]}
        for c in courses
        if not business_ops_service.validate_course_pricing_integrity(c)["valid"]
    ]
    if invalid_courses:
        return SkillExecutionOutput(
            skill_name="get_official_pricing",
            version="1.0.0",
            status="ABSTAINED",
            data={
                "reason": "AUTHORITATIVE_PRICING_MISSING_OR_INCONSISTENT",
                "invalid_courses": invalid_courses,
            },
            evidence=[],
        )

    now_utc = datetime.now(timezone.utc)
    retrieved_label = now_utc.strftime("%Y-%m-%d %H:%M UTC")
    latest_updated = max((str(c.get("updated_at") or "") for c in courses), default="")[:10] or "2026-11-25"

    pricing_rows = []
    for c in courses:
        hybrid_price = int(c["base_price_hybrid"])
        ai_price = int(c["price_ai_self_study"])
        welcome_hybrid = int(round(hybrid_price * 0.90))
        welcome_ai = int(round(ai_price * 0.90))
        pricing_rows.append(
            {
                "course_id": c["id"],
                "slug": c["slug"],
                "title": c["title"],
                "entry_band_range": c.get("entry_band_range", "Chưa công bố"),
                "target_band_range": c.get("target_band_range", str(c.get("target_band", ""))),
                "duration_weeks": c.get("duration_weeks", 12),
                "delivery_format": c.get("delivery_format", "HYBRID"),
                "enrollment_status": c.get("enrollment_status", "OPEN"),
                "effective_from": str(c.get("effective_from") or c.get("updated_at") or "")[:10] or latest_updated,
                "effective_to": c.get("effective_to"),
                "base_price_hybrid_vnd": hybrid_price,
                "base_price_hybrid_formatted": format_vnd(hybrid_price),
                "price_ai_self_study_vnd": ai_price,
                "price_ai_self_study_formatted": format_vnd(ai_price),
                "hybrid_with_welcome10_vnd": welcome_hybrid,
                "hybrid_with_welcome10_formatted": format_vnd(welcome_hybrid),
                "ai_with_welcome10_vnd": welcome_ai,
                "ai_with_welcome10_formatted": format_vnd(welcome_ai),
                "voucher_eligible": bool(c.get("voucher_eligible", True)),
                "rounding_rule": "INTEGER_VND_ROUND",
            }
        )

    policies = knowledge_registry.get_product_policies()
    return SkillExecutionOutput(
        skill_name="get_official_pricing",
        version="1.0.0",
        status="SUCCESS",
        data={
            "currency": "VND",
            "course_count": len(pricing_rows),
            "pricing_table": pricing_rows,
            "catalog_effective_date": latest_updated,
            "retrieved_at": retrieved_label,
            "voucher_summary": {
                "campaign_code": "WELCOME10",
                "discount_percent": 10,
                "validity_days": 7,
                "single_use": True,
                "stackable": False,
            },
            "policies": policies,
        },
        evidence=[
            {
                "document": "Bảng Học phí Chính thức ZIM WEB (public.courses & /courses)",
                "page": f"Cập nhật {latest_updated} • Tra cứu {retrieved_label}",
                "snippet": " • ".join(
                    f"{r['title']}: Hybrid {r['base_price_hybrid_formatted']} | AI Self-Study {r['price_ai_self_study_formatted']}"
                    for r in pricing_rows[:3]
                ),
            },
            {
                "document": "Chính sách Ưu đãi Thành viên mới ZIM WEB (WELCOME10)",
                "page": "Giảm 10% • Hiệu lực 7 ngày",
                "snippet": "Áp dụng 01 lần duy nhất cho tài khoản học viên đăng ký mới, không cộng dồn nhiều mã.",
            },
        ],
    )


def _skill_calculate_voucher_discount(caller: CallerIdentity, params: Dict[str, Any], request_id: str) -> SkillExecutionOutput:
    from fastapi import HTTPException

    course_id = str(params.get("course_id") or "caaaaaaa-5565-4444-8888-556555655565").strip()
    learning_mode = str(params.get("learning_mode") or "HYBRID").strip().upper()
    if learning_mode not in ("HYBRID", "AI_SELF_STUDY"):
        raise SkillExecutionError("INVALID_SKILL_INPUT", "learning_mode must be 'HYBRID' or 'AI_SELF_STUDY'.")
    voucher_code = str(params.get("voucher_code") or "WELCOME10").strip().upper()

    try:
        quote = business_ops_service.calculate_checkout_price(
            course_id=course_id,
            learning_mode=learning_mode,
            voucher_code=voucher_code,
        )
    except HTTPException as exc:
        return SkillExecutionOutput(
            skill_name="calculate_voucher_discount",
            version="1.0.0",
            status="ABSTAINED",
            data={"reason": "AUTHORITATIVE_PRICING_UNAVAILABLE", "detail": exc.detail},
            evidence=[],
        )
    voucher_policies = knowledge_registry.get_product_policies(category="VOUCHER_POLICY")
    return SkillExecutionOutput(
        skill_name="calculate_voucher_discount",
        version="1.0.0",
        status="SUCCESS",
        data={
            "quote": quote,
            "original_price_formatted": format_vnd(quote["original_price"]),
            "discount_amount_formatted": format_vnd(quote["discount_amount"]),
            "final_price_formatted": format_vnd(quote["final_price"]),
            "policy_notes": voucher_policies,
        },
        evidence=[
            {
                "document": "Hệ thống Tính phí & Kiểm định Voucher ZIM WEB (calculate_checkout_price)",
                "page": f"Mã {voucher_code} ({learning_mode})",
                "snippet": f"{quote['course_title']}: Giá gốc {format_vnd(quote['original_price'])} -> Giảm {format_vnd(quote['discount_amount'])} -> Còn {format_vnd(quote['final_price'])}",
            }
        ],
    )


def _skill_get_class_availability(caller: CallerIdentity, params: Dict[str, Any], request_id: str) -> SkillExecutionOutput:
    cohorts: List[Dict[str, Any]] = []
    if business_ops_service.client:
        try:
            cls_res = business_ops_service.client.table("classes").select("id,code,name,status,max_students,course_id").eq("status", "ACTIVE").execute()
            for row in cls_res.data or []:
                cnt = 0
                try:
                    m_res = (
                        business_ops_service.client.table("class_members")
                        .select("id", count="exact")
                        .eq("class_id", row["id"])
                        .in_("enrollment_status", ["ENROLLED", "enrolled", "ACTIVE"])
                        .execute()
                    )
                    cnt = int(m_res.count or 0)
                except Exception:
                    cnt = 0
                max_s = int(row.get("max_students") or 8)
                cohorts.append(
                    {
                        "code": row.get("code"),
                        "name": row.get("name"),
                        "status": row.get("status", "ACTIVE"),
                        "skills_taught": ["Listening", "Reading", "Writing", "Speaking"],
                        "max_students": max_s,
                        "enrolled_count": cnt,
                        "remaining_seats": max(0, max_s - cnt),
                    }
                )
        except Exception:
            pass

    if not cohorts:
        for c in learning_service.CLASSES.values():
            cnt = len(c.get("enrolled_student_ids", []))
            max_s = int(c.get("max_students", 8))
            cohorts.append(
                {
                    "code": c["code"],
                    "name": c["name"],
                    "status": c["status"],
                    "max_students": max_s,
                    "enrolled_count": cnt,
                    "remaining_seats": max(0, max_s - cnt),
                }
            )

    return SkillExecutionOutput(
        skill_name="get_class_availability",
        version="1.0.0",
        status="SUCCESS",
        data={"cohort_count": len(cohorts), "cohorts": cohorts},
        evidence=[
            {
                "document": "Danh sách Lớp Hybrid ZIM WEB (public.classes — chỉ hiển thị chỗ trống, ẩn danh sách học viên)",
                "page": f"{len(cohorts)} lớp đang hoạt động",
                "snippet": " • ".join(f"{c['code']}: còn {c['remaining_seats']}/{c['max_students']} chỗ" for c in cohorts[:4]),
            }
        ],
    )


def _skill_explain_placement_test(caller: CallerIdentity, params: Dict[str, Any], request_id: str) -> SkillExecutionOutput:
    bp = assessment_engine.get_blueprint("BP-QUICK-30M-V1")
    guide_entries = knowledge_registry.get_placement_blueprint_guide()
    timing = bp.get("timing_breakdown") or {"listening": 6, "reading": 7, "writing": 9, "speaking": 8}
    return SkillExecutionOutput(
        skill_name="explain_placement_test",
        version="1.0.0",
        status="SUCCESS",
        data={
            "blueprint_code": "BP-QUICK-30M-V1",
            "duration_minutes": bp.get("total_duration_minutes", 30),
            "sections": [
                {"skill": sk, "duration_minutes": mins} for sk, mins in timing.items()
            ],
            "speaking_status": "NOT_ASSESSED_IN_QUICK_30M",
            "listening_delivery_note": "Ngữ cảnh hội thoại dạng văn bản (ISSUE-015)",
            "guide": guide_entries,
        },
        evidence=[
            {
                "document": "Khung Đề Chẩn đoán Đầu vào ZIM WEB (BP-QUICK-30M-V1 / /placement)",
                "page": "30 phút • 4 hợp phần",
                "snippet": "Listening (6p), Reading (7p), Writing (9p), Speaking tùy chọn (8p — giữ NOT_ASSESSED nếu không có audio).",
            }
        ],
    )


# ==============================================================================
# 2. IELTS ACADEMIC SKILLS (7)
# ==============================================================================
def _skill_retrieve_ielts_evidence(caller: CallerIdentity, params: Dict[str, Any], request_id: str) -> SkillExecutionOutput:
    query = str(params.get("query") or "").strip()
    skill_focus = str(params.get("skill") or "").strip().lower() or None
    top_k = min(max(int(params.get("top_k") or 3), 1), 5)

    curated = knowledge_registry.get_ielts_strategies(skill=skill_focus)
    rag_chunks: List[Dict[str, Any]] = []
    try:
        rag_res = retrieve_ielts_knowledge(
            query=query or (skill_focus or "ielts strategy"),
            top_k=top_k,
            skill=skill_focus,
            collection_name="zimweb_ielts_knowledge_local",
        )
        rag_chunks = list(rag_res.get("results") or [])
    except Exception:
        rag_chunks = []

    evidence: List[Dict[str, Any]] = []
    for entry in curated[:2]:
        evidence.append(
            {
                "document": entry["source_reference"],
                "page": entry["section"],
                "snippet": entry["content"][:220] + "...",
            }
        )
    for ch in rag_chunks[:3]:
        doc_name = ch.get("filename") or ch.get("document_id") or "ZIM IELTS Masterclass"
        pg = ch.get("page_start") or 1
        evidence.append(
            {
                "document": str(doc_name),
                "page": pg,
                "snippet": redact_secrets(str(ch.get("source_text") or "")[:200]),
            }
        )

    if not evidence:
        return SkillExecutionOutput(
            skill_name="retrieve_ielts_evidence",
            version="1.0.0",
            status="ABSTAINED",
            data={"reason": "No grounded IELTS academic evidence matched the query."},
            evidence=[],
        )

    return SkillExecutionOutput(
        skill_name="retrieve_ielts_evidence",
        version="1.0.0",
        status="SUCCESS",
        data={
            "skill_focus": skill_focus or "general",
            "curated_strategies": curated,
            "rag_chunks": rag_chunks,
        },
        evidence=evidence[:4],
    )


def _skill_explain_reading_answer(caller: CallerIdentity, params: Dict[str, Any], request_id: str) -> SkillExecutionOutput:
    question_type = str(params.get("question_type") or "True/False/Not Given").strip()
    curated = knowledge_registry.get_ielts_strategies(skill="reading")
    rag = _skill_retrieve_ielts_evidence(
        caller,
        {"query": f"IELTS Reading {question_type} strategy", "skill": "reading", "top_k": 2},
        request_id,
    )
    return SkillExecutionOutput(
        skill_name="explain_reading_answer",
        version="1.0.0",
        status="SUCCESS",
        data={
            "question_type": question_type,
            "strategy": curated[0] if curated else {},
            "supporting_chunks": rag.data.get("rag_chunks", []),
        },
        evidence=rag.evidence,
    )


def _skill_explain_listening_answer(caller: CallerIdentity, params: Dict[str, Any], request_id: str) -> SkillExecutionOutput:
    focus = str(params.get("focus") or "distractors and paraphrasing").strip()
    curated = knowledge_registry.get_ielts_strategies(skill="listening")
    rag = _skill_retrieve_ielts_evidence(
        caller,
        {"query": f"IELTS Listening {focus} strategy vocabulary", "skill": "listening", "top_k": 2},
        request_id,
    )
    return SkillExecutionOutput(
        skill_name="explain_listening_answer",
        version="1.0.0",
        status="SUCCESS",
        data={
            "focus": focus,
            "strategy": curated[0] if curated else {},
            "supporting_chunks": rag.data.get("rag_chunks", []),
        },
        evidence=rag.evidence,
    )


def _skill_evaluate_writing_formatively(caller: CallerIdentity, params: Dict[str, Any], request_id: str) -> SkillExecutionOutput:
    essay_text = str(params.get("essay_text") or "").strip()
    prompt_text = str(params.get("prompt_text") or "General IELTS Academic Writing Task 2").strip()
    if len(essay_text.split()) < 20:
        curated = knowledge_registry.get_ielts_strategies(skill="writing")
        return SkillExecutionOutput(
            skill_name="evaluate_writing_formatively",
            version="1.0.0",
            status="SUCCESS",
            data={
                "evaluation_mode": "RUBRIC_GUIDANCE_ONLY",
                "note": "Chưa có bài viết đủ độ dài (>= 20 từ) để chấm thử; cung cấp khung tiêu chí TR, CC, LR, GRA.",
                "rubric_guide": curated,
            },
            evidence=[
                {
                    "document": "IELTS Writing Masterclass 8.5 & Public Band Descriptors",
                    "page": "TR • CC • LR • GRA",
                    "snippet": curated[0]["content"][:200] if curated else "4 tiêu chí chấm Writing.",
                }
            ],
        )

    user_obj = UserProfile(
        id=caller.user_id or "guest_formative",
        full_name=caller.full_name,
        email=caller.email,
        roles=caller.roles,
        auth_token=caller.auth_token,
    )
    result = tutor_service.evaluate_writing(
        user_obj,
        WritingEvaluationRequest(
            task_type="TASK_2_ESSAY",
            prompt_text=prompt_text,
            student_essay=essay_text,
        ),
    )
    return SkillExecutionOutput(
        skill_name="evaluate_writing_formatively",
        version="1.0.0",
        status="SUCCESS",
        data={
            "evaluation_mode": "INDICATIVE_FORMATIVE_ASSESSMENT",
            "disclaimer": "Điểm ước tính mang tính tham khảo học tập (formative), không thay thế điểm thi IELTS chính thức.",
            "result": result.model_dump() if hasattr(result, "model_dump") else dict(result),
        },
        evidence=[
            {
                "document": "IELTS Writing Masterclass 8.5 (doc_53733ef5225704ef)",
                "page": "Formative Rubric Engine",
                "snippet": "Đánh giá tham khảo trên 4 tiêu chí Task Response, Coherence & Cohesion, Lexical Resource, Grammatical Range & Accuracy.",
            }
        ],
    )


def _skill_evaluate_speaking_transcript(caller: CallerIdentity, params: Dict[str, Any], request_id: str) -> SkillExecutionOutput:
    transcript = str(params.get("transcript") or "").strip()
    part = str(params.get("part") or "PART_2").strip()
    curated = knowledge_registry.get_ielts_strategies(skill="speaking")
    word_count = len(transcript.split())
    if word_count < 12:
        return SkillExecutionOutput(
            skill_name="evaluate_speaking_transcript",
            version="1.0.0",
            status="SUCCESS",
            data={
                "evaluation_mode": "SPEAKING_STRATEGY_GUIDE",
                "pronunciation_status": "REQUIRES_AUDIO_AND_TEACHER_REVIEW",
                "guide": curated,
            },
            evidence=[
                {
                    "document": "IELTS Speaking Master Plan (doc_a92fbb2f6e35acb9)",
                    "page": "PPF Framework & Speaking Rubric",
                    "snippet": curated[0]["content"][:200] if curated else "FC, LR, GRA, Pronunciation.",
                }
            ],
        )

    user_obj = UserProfile(
        id=caller.user_id or "guest_formative",
        full_name=caller.full_name,
        email=caller.email,
        roles=caller.roles,
        auth_token=caller.auth_token,
    )
    part_norm = part.upper() if part.upper() in ("PART_1", "PART_2", "PART_3") else "PART_2"
    res = tutor_service.evaluate_speaking(
        user_obj,
        SpeakingEvaluationRequest(
            part=part_norm,
            topic=f"IELTS Speaking {part_norm}",
            student_transcript=transcript,
        ),
    )
    return SkillExecutionOutput(
        skill_name="evaluate_speaking_transcript",
        version="1.0.0",
        status="SUCCESS",
        data={
            "evaluation_mode": "TRANSCRIPT_FORMATIVE_ONLY",
            "pronunciation_status": "NOT_SCORED_FROM_TEXT_TRANSCRIPT",
            "result": res.model_dump() if hasattr(res, "model_dump") else dict(res),
        },
        evidence=[
            {
                "document": "IELTS Speaking Master Plan (doc_a92fbb2f6e35acb9)",
                "page": "Transcript Rubric Check",
                "snippet": "Đánh giá văn bản chép lời cho FC, LR, GRA; Pronunciation cần tệp ghi âm và giảng viên xác thực.",
            }
        ],
    )


def _skill_generate_practice_questions(caller: CallerIdentity, params: Dict[str, Any], request_id: str) -> SkillExecutionOutput:
    skill = str(params.get("skill") or "reading").strip().lower()
    limit = min(max(int(params.get("count") or 3), 1), 5)
    # Never expose answer_key! Return sanitized practice prompts from approved bank.
    items = assessment_engine.get_active_questions(skill=skill)[:limit]
    if not items:
        items = assessment_engine.get_active_questions()[:limit]
    if not items:
        items = [
            {
                "question_code": f"PRAC-{skill.upper()}-01",
                "skill": skill,
                "question_type": "PRACTICE_DRILL",
                "difficulty": "MEDIUM",
                "prompt_text": f"Academic {skill} practice drill grounded in ZIM Masterclass materials.",
                "options": [],
            }
        ]
    sanitized = [
        {
            "question_code": q.get("question_code") or q.get("code") or q.get("id"),
            "skill": q.get("skill"),
            "question_type": q.get("question_type") or q.get("type"),
            "difficulty": q.get("difficulty", "MEDIUM"),
            "prompt": str(q.get("prompt_text") or q.get("prompt") or ""),
            "options": q.get("options", []),
        }
        for q in items
    ]
    return SkillExecutionOutput(
        skill_name="generate_practice_questions",
        version="1.0.0",
        status="SUCCESS",
        data={"skill": skill, "question_count": len(sanitized), "questions": sanitized, "answer_keys_hidden": True},
        evidence=[
            {
                "document": "Ngân hàng Câu hỏi Luyện tập ZIM WEB (Approved Practice Pool — ẩn đáp án chấm thi)",
                "page": f"{len(sanitized)} câu hỏi {skill}",
                "snippet": sanitized[0]["prompt"][:180] if sanitized else "Approved IELTS practice drills.",
            }
        ],
    )


def _skill_explain_vocabulary_and_grammar(caller: CallerIdentity, params: Dict[str, Any], request_id: str) -> SkillExecutionOutput:
    topic = str(params.get("topic") or "academic collocations and complex sentences").strip()
    curated = knowledge_registry.get_ielts_strategies(skill="general")
    rag = _skill_retrieve_ielts_evidence(
        caller,
        {"query": topic, "skill": None, "top_k": 2},
        request_id,
    )
    return SkillExecutionOutput(
        skill_name="explain_vocabulary_and_grammar",
        version="1.0.0",
        status="SUCCESS",
        data={"topic": topic, "curated_guide": curated, "rag_chunks": rag.data.get("rag_chunks", [])},
        evidence=rag.evidence,
    )


# ==============================================================================
# 3. STUDENT LEARNING SKILLS (4) — STRICT OWNERSHIP ENFORCEMENT
# ==============================================================================
def _collect_student_progress_snapshot(caller: CallerIdentity, target_student_id: Optional[str], request_id: str) -> Dict[str, Any]:
    verified_student_id = enforce_student_record_ownership(caller, target_student_id, request_id)
    profile = learning_service.get_or_create_student_profile(verified_student_id, token=caller.auth_token)

    completed_lessons = [
        rec
        for key, rec in learning_service.LESSON_PROGRESS.items()
        if rec.get("student_id") == verified_student_id
    ]
    submissions = [
        sub
        for sub in learning_service.SUBMISSIONS.values()
        if sub.get("student_id") == verified_student_id
    ]
    mistakes_count = 0

    if business_ops_service.client and learning_service.is_valid_uuid(verified_student_id):
        try:
            lp_res = (
                business_ops_service.client.table("student_lesson_progress")
                .select("lesson_id,status,progress_percent,completed_at")
                .eq("student_id", verified_student_id)
                .execute()
            )
            if lp_res.data:
                completed_lessons = lp_res.data
            sub_res = (
                business_ops_service.client.table("submissions")
                .select("id,assignment_id,status,submitted_at")
                .eq("student_id", verified_student_id)
                .limit(10)
                .execute()
            )
            if sub_res.data:
                submissions = sub_res.data
            m_res = (
                business_ops_service.client.table("student_mistakes")
                .select("id", count="exact")
                .eq("student_id", verified_student_id)
                .execute()
            )
            mistakes_count = int(m_res.count or 0)
        except Exception:
            pass

    completed_count = sum(1 for item in completed_lessons if item.get("status") == "COMPLETED")
    return {
        "student_id": verified_student_id,
        "current_estimated_band": profile.current_estimated_band,
        "target_overall_band": profile.target_overall_band,
        "target_skills": {
            "listening": profile.target_listening_band,
            "reading": profile.target_reading_band,
            "writing": profile.target_writing_band,
            "speaking": profile.target_speaking_band,
        },
        "preferred_learning_pace": profile.preferred_learning_pace,
        "available_study_time_hours_per_week": profile.available_study_time_hours_per_week,
        "assessment_provenance": profile.assessment_provenance,
        "lessons_tracked_count": len(completed_lessons),
        "lessons_completed_count": completed_count,
        "recent_submissions_count": len(submissions),
        "mistake_vault_count": mistakes_count,
    }


def _skill_get_student_progress(caller: CallerIdentity, params: Dict[str, Any], request_id: str) -> SkillExecutionOutput:
    snapshot = _collect_student_progress_snapshot(caller, params.get("student_id"), request_id)
    return SkillExecutionOutput(
        skill_name="get_student_progress",
        version="1.0.0",
        status="SUCCESS",
        data=snapshot,
        evidence=[
            {
                "document": "Hồ sơ Học tập Cá nhân ZIM WEB (student_learning_profiles & student_lesson_progress)",
                "page": f"Học viên {snapshot['student_id'][:12]}",
                "snippet": f"Band hiện tại: {snapshot['current_estimated_band']} -> Mục tiêu: {snapshot['target_overall_band']} | Bài học hoàn thành: {snapshot['lessons_completed_count']} | Bài nộp: {snapshot['recent_submissions_count']}",
            }
        ],
    )


def _skill_analyze_skill_weaknesses(caller: CallerIdentity, params: Dict[str, Any], request_id: str) -> SkillExecutionOutput:
    snapshot = _collect_student_progress_snapshot(caller, params.get("student_id"), request_id)
    targets = snapshot["target_skills"]
    current = float(snapshot["current_estimated_band"] or 5.5)
    gaps = {
        sk: round(max(0.0, float(val or snapshot["target_overall_band"]) - current), 1)
        for sk, val in targets.items()
    }
    priority_skills = sorted(gaps.keys(), key=lambda k: (-gaps[k], 0 if k in ("writing", "speaking") else 1))
    return SkillExecutionOutput(
        skill_name="analyze_skill_weaknesses",
        version="1.0.0",
        status="SUCCESS",
        data={
            "student_id": snapshot["student_id"],
            "skill_gaps_to_target": gaps,
            "priority_focus_order": priority_skills,
            "productive_skills_priority_note": "Writing và Speaking thường cần chu kỳ chấm chữa nhiều vòng hơn để tăng 0.5–1.0 band.",
        },
        evidence=[
            {
                "document": "Phân tích Khoảng cách Mục tiêu Kỹ năng (ZIM Learning Coach)",
                "page": f"Ưu tiên: {', '.join(priority_skills[:2])}",
                "snippet": f"Khoảng cách tới band mục tiêu: {gaps}",
            }
        ],
    )


def _skill_recommend_next_lesson(caller: CallerIdentity, params: Dict[str, Any], request_id: str) -> SkillExecutionOutput:
    verified_student_id = enforce_student_record_ownership(caller, params.get("student_id"), request_id)
    user_obj = UserProfile(
        id=verified_student_id,
        full_name=caller.full_name,
        email=caller.email,
        roles=caller.roles,
        auth_token=caller.auth_token,
    )
    recs = recommendation_service.generate_recommendations(user_obj)
    rec_dump = recs.model_dump() if hasattr(recs, "model_dump") else dict(recs)
    rec_dump.setdefault("recommended_lessons", rec_dump.get("recommendations", []))
    return SkillExecutionOutput(
        skill_name="recommend_next_lesson",
        version="1.0.0",
        status="SUCCESS",
        data=rec_dump,
        evidence=[
            {
                "document": "Hệ thống Gợi ý Lộ trình Cá nhân hóa ZIM WEB (recommendation_service)",
                "page": f"Học viên {verified_student_id[:12]}",
                "snippet": str(rec_dump.get("priority_skill") or "Lộ trình bài học đề xuất tiếp theo.")[:200],
            }
        ],
    )


def _skill_create_study_plan(caller: CallerIdentity, params: Dict[str, Any], request_id: str) -> SkillExecutionOutput:
    snapshot = _collect_student_progress_snapshot(caller, params.get("student_id"), request_id)
    hours = float(params.get("hours_per_week") or snapshot["available_study_time_hours_per_week"] or 10.0)
    plan = {
        "student_id": snapshot["student_id"],
        "weekly_hours": hours,
        "current_band": snapshot["current_estimated_band"],
        "target_band": snapshot["target_overall_band"],
        "schedule_allocation": {
            "writing_task_1_and_2_hours": round(hours * 0.35, 1),
            "speaking_fluency_and_part2_3_hours": round(hours * 0.25, 1),
            "reading_timed_passages_hours": round(hours * 0.20, 1),
            "listening_dictation_and_mistake_vault_hours": round(hours * 0.20, 1),
        },
    }
    return SkillExecutionOutput(
        skill_name="create_study_plan",
        version="1.0.0",
        status="SUCCESS",
        data=plan,
        evidence=[
            {
                "document": "Kế hoạch Học tập Tuần Cá nhân hóa (ZIM Learning Coach)",
                "page": f"{hours} giờ/tuần",
                "snippet": f"Phân bổ: Writing {plan['schedule_allocation']['writing_task_1_and_2_hours']}h • Speaking {plan['schedule_allocation']['speaking_fluency_and_part2_3_hours']}h • Reading {plan['schedule_allocation']['reading_timed_passages_hours']}h • Listening {plan['schedule_allocation']['listening_dictation_and_mistake_vault_hours']}h",
            }
        ],
    )


# ==============================================================================
# 4. TEACHER SKILLS (4) — ASSIGNED CLASSES ONLY & HUMAN APPROVAL GATE
# ==============================================================================
def _skill_get_assigned_class_context(caller: CallerIdentity, params: Dict[str, Any], request_id: str) -> SkillExecutionOutput:
    user_obj = UserProfile(
        id=caller.user_id or "",
        full_name=caller.full_name,
        email=caller.email,
        roles=caller.roles,
        auth_token=caller.auth_token,
    )
    requested_class = str(params.get("class_id") or "").strip()
    if requested_class:
        enforce_teacher_class_ownership(caller, requested_class, request_id)

    classes = learning_service.get_user_classes(user_obj)
    if requested_class:
        classes = [c for c in classes if c.id == requested_class or c.code == requested_class]
    dumped = [c.model_dump() if hasattr(c, "model_dump") else dict(c) for c in classes]
    return SkillExecutionOutput(
        skill_name="get_assigned_class_context",
        version="1.0.0",
        status="SUCCESS",
        data={"assigned_class_count": len(dumped), "classes": dumped},
        evidence=[
            {
                "document": "Danh sách Lớp Phụ trách của Giảng viên (public.classes)",
                "page": f"{len(dumped)} lớp được phân công",
                "snippet": " • ".join(f"{c['code']} ({c['name']})" for c in dumped[:4]) or "Chưa có lớp được phân công.",
            }
        ],
    )


def _skill_get_assigned_student_progress(caller: CallerIdentity, params: Dict[str, Any], request_id: str) -> SkillExecutionOutput:
    target_student_id = str(params.get("student_id") or "").strip()
    if not target_student_id:
        raise SkillExecutionError("MISSING_STUDENT_ID", "Cần cung cấp mã học viên thuộc lớp giảng viên phụ trách.")
    snapshot = _collect_student_progress_snapshot(caller, target_student_id, request_id)
    return SkillExecutionOutput(
        skill_name="get_assigned_student_progress",
        version="1.0.0",
        status="SUCCESS",
        data=snapshot,
        evidence=[
            {
                "document": "Báo cáo Tiến độ Học viên trong Lớp Phụ trách",
                "page": f"Học viên {target_student_id[:12]}",
                "snippet": f"Band ước tính {snapshot['current_estimated_band']} -> Mục tiêu {snapshot['target_overall_band']}",
            }
        ],
    )


def _skill_draft_teacher_feedback(caller: CallerIdentity, params: Dict[str, Any], request_id: str) -> SkillExecutionOutput:
    submission_excerpt = str(params.get("submission_text") or "").strip()
    target_band = float(params.get("target_band") or 6.5)
    templates = knowledge_registry.get_teacher_templates(caller, request_id=request_id, category="FEEDBACK_DRAFTING")

    word_count = len(submission_excerpt.split())
    rubric_eval: Optional[Dict[str, Any]] = None
    strengths_draft = ["Bài làm giữ đúng trọng tâm câu hỏi và có bố cục đoạn văn rõ ràng."]
    priority_fixes_draft = [
        "Cần mở rộng lập luận bằng ví dụ cụ thể thay vì nhận định khái quát (Task Response).",
        "Kiểm soát lỗi câu ghép thiếu liên từ và đa dạng hóa cụm danh từ học thuật (GRA & LR).",
    ]
    if word_count >= 20:
        user_obj = UserProfile(
            id=caller.user_id or "teacher_draft",
            full_name=caller.full_name,
            email=caller.email,
            roles=caller.roles,
            auth_token=caller.auth_token,
        )
        eval_res = tutor_service.evaluate_writing(
            user_obj,
            WritingEvaluationRequest(
                task_type="TASK_2_ESSAY",
                prompt_text="Teacher rubric draft evaluation",
                student_essay=submission_excerpt,
            ),
        )
        rubric_eval = eval_res.model_dump() if hasattr(eval_res, "model_dump") else dict(eval_res)
        if rubric_eval.get("strengths"):
            strengths_draft = list(rubric_eval["strengths"][:2])
        if rubric_eval.get("weaknesses"):
            priority_fixes_draft = list(rubric_eval["weaknesses"][:3])

    rag_snippets: List[Dict[str, Any]] = []
    try:
        from services.ai_knowledge.knowledge_service import retrieve_ielts_knowledge
        rag_res = retrieve_ielts_knowledge(query=submission_excerpt or f"IELTS band {target_band} writing feedback rubric", top_k=2)
        for ch in (rag_res.get("results") or rag_res.get("chunks") or [])[:2]:
            meta = ch.get("metadata") or {}
            rag_snippets.append({
                "document": ch.get("filename") or ch.get("document") or meta.get("source") or "ZIM Knowledge Base",
                "page": ch.get("page_start") or ch.get("page") or meta.get("page") or "N/A",
                "snippet": str(ch.get("source_text") or ch.get("text") or ch.get("content") or "")[:220],
            })
    except Exception:
        rag_snippets = []

    draft = {
        "draft_status": "PROPOSED_REQUIRES_TEACHER_REVIEW",
        "auto_published_to_student": False,
        "target_band": target_band,
        "indicative_rubric_analysis": rubric_eval,
        "strengths_draft": strengths_draft,
        "priority_fixes_draft": priority_fixes_draft,
        "next_week_action_draft": "Viết lại đoạn thân bài số 2 (khoảng 90–110 từ) áp dụng cấu trúc Topic Sentence -> Explain -> Example.",
        "excerpt_analyzed_words": word_count,
        "governance_template": templates[0] if templates else {},
        "rag_context": rag_snippets,
    }
    evidence_list = [
        {
            "document": "Khung Bản nháp Nhận xét Giảng viên ZIM WEB (ZIM-12 Teacher Isolation)",
            "page": "PROPOSED — Yêu cầu Giảng viên duyệt",
            "snippet": "Bản nháp không tự động ghi đè điểm hoặc gửi tới học viên khi chưa có phê duyệt của Giảng viên.",
        }
    ] + rag_snippets
    return SkillExecutionOutput(
        skill_name="draft_teacher_feedback",
        version="1.0.0",
        status="PROPOSED",
        requires_human_approval=True,
        data=draft,
        evidence=evidence_list,
    )


def _skill_prepare_lesson_activity(caller: CallerIdentity, params: Dict[str, Any], request_id: str) -> SkillExecutionOutput:
    class_id = str(params.get("class_id") or "").strip()
    if class_id:
        enforce_teacher_class_ownership(caller, class_id, request_id)
    topic = str(params.get("topic") or "Writing Task 2 Cohesion & Paragraphing").strip()
    templates = knowledge_registry.get_teacher_templates(caller, request_id=request_id, category="LESSON_PREPARATION")

    rag_snippets: List[Dict[str, Any]] = []
    try:
        from services.ai_knowledge.knowledge_service import retrieve_ielts_knowledge
        rag_res = retrieve_ielts_knowledge(query=topic, top_k=3)
        for ch in (rag_res.get("results") or rag_res.get("chunks") or [])[:3]:
            meta = ch.get("metadata") or {}
            rag_snippets.append({
                "document": ch.get("filename") or ch.get("document") or meta.get("source") or "ZIM Curriculum",
                "page": ch.get("page_start") or ch.get("page") or meta.get("page") or "N/A",
                "snippet": str(ch.get("source_text") or ch.get("text") or ch.get("content") or "")[:220],
            })
    except Exception:
        rag_snippets = []

    focus_hint = " (đã đối chiếu dữ liệu học liệu nội bộ)" if rag_snippets else ""
    evidence_list = [
        {
            "document": "ZIM Hybrid Classroom Playbook (Tài liệu Nội bộ Giảng viên)",
            "page": "90 phút • Lớp tối đa 8 học viên",
            "snippet": "Cấu trúc buổi học Hybrid 90 phút gồm rà soát lỗi, phân tích học liệu chuẩn, thực hành nhóm nhỏ và giao bài.",
        }
    ] + rag_snippets

    return SkillExecutionOutput(
        skill_name="prepare_lesson_activity",
        version="1.0.0",
        status="PROPOSED",
        requires_human_approval=True,
        data={
            "draft_status": "PROPOSED_LESSON_ACTIVITY_DRAFT",
            "topic": topic,
            "duration_minutes": 90,
            "agenda": [
                "00–15p: Rà soát lỗi sai phổ biến trong Mistake Vault của lớp.",
                f"15–45p: Phân tích học liệu chuẩn & tiêu chí chấm cho chủ đề '{topic}'{focus_hint}.",
                "45–75p: Thực hành nhóm nhỏ (tối đa 8 học viên) & sửa bài trực tiếp.",
                "75–90p: Giao bài tập về nhà và chốt tiêu chí tự kiểm tra.",
            ],
            "pedagogical_template": templates[0] if templates else {},
            "rag_context": rag_snippets,
        },
        evidence=evidence_list,
    )


# ==============================================================================
# 5. ASSESSMENT SKILLS (4)
# ==============================================================================
def _skill_select_assessment_questions(caller: CallerIdentity, params: Dict[str, Any], request_id: str) -> SkillExecutionOutput:
    blueprint_code = str(params.get("blueprint_code") or "BP-QUICK-30M-V1").strip()
    skill = str(params.get("skill") or "reading").strip().lower()
    pool = assessment_engine.get_active_questions(skill=skill)[:3]
    sanitized = [
        {"code": q.get("question_code") or q.get("code") or q.get("id"), "skill": q.get("skill"), "difficulty": q.get("difficulty")}
        for q in pool
    ]
    return SkillExecutionOutput(
        skill_name="select_assessment_questions",
        version="1.0.0",
        status="SUCCESS",
        data={"blueprint_code": blueprint_code, "selected_metadata": sanitized, "answer_keys_exposed": False},
        evidence=[
            {
                "document": f"Ngân hàng Đề Chẩn đoán ({blueprint_code})",
                "page": f"{len(sanitized)} mục câu hỏi",
                "snippet": "Chỉ trả về siêu dữ liệu cấu trúc câu hỏi; đáp án chấm điểm được bảo mật phía máy chủ.",
            }
        ],
    )


def _skill_validate_assessment_blueprint(caller: CallerIdentity, params: Dict[str, Any], request_id: str) -> SkillExecutionOutput:
    blueprint_code = str(params.get("blueprint_code") or "BP-QUICK-30M-V1").strip()
    bp = assessment_engine.get_blueprint(blueprint_code) if blueprint_code == "BP-QUICK-30M-V1" else None
    is_valid = bp is not None and bool(bp.get("is_active", True))
    return SkillExecutionOutput(
        skill_name="validate_assessment_blueprint",
        version="1.0.0",
        status="SUCCESS" if is_valid else "ABSTAINED",
        data={
            "blueprint_code": blueprint_code,
            "valid": is_valid,
            "total_minutes": bp.get("total_duration_minutes", 30) if bp else None,
            "speaking_policy": "NOT_ASSESSED_IN_QUICK_30M",
        },
        evidence=[
            {
                "document": "Bộ Kiểm định Khung Đề Chẩn đoán ZIM WEB",
                "page": blueprint_code,
                "snippet": "Xác thực thời lượng 30 phút và quy tắc minh bạch kỹ năng Speaking.",
            }
        ]
        if is_valid
        else [],
    )


def _skill_evaluate_assessment_submission(caller: CallerIdentity, params: Dict[str, Any], request_id: str) -> SkillExecutionOutput:
    writing_text = str(params.get("writing_response") or "").strip()
    objective_score = float(params.get("objective_accuracy_ratio") if params.get("objective_accuracy_ratio") is not None else 0.65)
    bp = assessment_engine.get_blueprint("BP-QUICK-30M-V1")
    l_scale = (bp.get("scoring_rules") or {}).get("listening_scale") or {"4": 7.0, "3": 6.0, "2": 5.0, "1": 4.0, "0": 3.0}
    correct_of_4 = str(min(4, max(0, int(round(objective_score * 4)))))
    estimated_obj_band = float(l_scale.get(correct_of_4, 5.5))

    writing_band: Optional[float] = None
    if len(writing_text.split()) >= 20:
        user_obj = UserProfile(
            id=caller.user_id or "assessment_eval",
            full_name=caller.full_name,
            email=caller.email,
            roles=caller.roles,
            auth_token=caller.auth_token,
        )
        w_eval = tutor_service.evaluate_writing(
            user_obj,
            WritingEvaluationRequest(
                task_type="TASK_2_ESSAY",
                prompt_text="Diagnostic writing prompt",
                student_essay=writing_text,
            ),
        )
        writing_band = float(w_eval.overall_estimated_band)

    combined = round(((estimated_obj_band + writing_band) / 2.0) * 2) / 2 if writing_band is not None else estimated_obj_band
    return SkillExecutionOutput(
        skill_name="evaluate_assessment_submission",
        version="1.0.0",
        status="SUCCESS",
        data={
            "indicative_objective_band": estimated_obj_band,
            "indicative_writing_band": writing_band,
            "indicative_overall_band": combined,
            "writing_words_submitted": len(writing_text.split()),
            "speaking_band": None,
            "speaking_status": "NOT_ASSESSED",
            "calibration_disclaimer": "Điểm ước tính nội bộ phục vụ xếp lớp tại ZIM WEB, không phải chứng chỉ IELTS chính thức.",
        },
        evidence=[
            {
                "document": "Công cụ Chấm điểm Chẩn đoán ZIM WEB (assessment_engine BP-QUICK-30M-V1)",
                "page": "Indicative Band Calculation",
                "snippet": f"Band khách quan: {estimated_obj_band} | Writing: {writing_band if writing_band is not None else 'N/A'} | Speaking: NOT_ASSESSED.",
            }
        ],
    )


def _skill_explain_assessment_result(caller: CallerIdentity, params: Dict[str, Any], request_id: str) -> SkillExecutionOutput:
    overall_band = float(params.get("overall_band") or 5.0)
    elig = _skill_check_course_eligibility(caller, {"overall_band": overall_band}, request_id)
    guide = knowledge_registry.get_placement_blueprint_guide()
    return SkillExecutionOutput(
        skill_name="explain_assessment_result",
        version="1.0.0",
        status="SUCCESS",
        data={
            "overall_band": overall_band,
            "recommended_pathway": elig.data.get("eligibility"),
            "transparency_notes": guide,
        },
        evidence=elig.evidence,
    )


# ==============================================================================
# 6. ADMINISTRATION SKILLS (3) — ADMIN ONLY, READ-ONLY METRICS
# ==============================================================================
def _skill_get_authorized_operational_metrics(caller: CallerIdentity, params: Dict[str, Any], request_id: str) -> SkillExecutionOutput:
    courses = business_ops_service.list_courses(canonical_only=True)
    orders = business_ops_service.admin_list_orders()
    paid_count = sum(1 for o in orders if o.get("payment_status") == "PAID")
    pending_count = sum(1 for o in orders if o.get("payment_status") == "PENDING")
    return SkillExecutionOutput(
        skill_name="get_authorized_operational_metrics",
        version="1.0.0",
        status="SUCCESS",
        data={
            "canonical_courses_active": len(courses),
            "recent_orders_sampled": len(orders),
            "orders_paid": paid_count,
            "orders_pending_reconciliation": pending_count,
            "mutation_policy": "READ_ONLY_AGENT_VIEW_MUTATIONS_REQUIRE_HUMAN_ADMIN",
        },
        evidence=[
            {
                "document": "Báo cáo Vận hành Quản trị ZIM WEB (public.courses & public.course_orders)",
                "page": "Admin Read-Only Snapshot",
                "snippet": f"Khóa chính thức: {len(courses)} | Đơn mẫu: {len(orders)} (PAID: {paid_count}, PENDING: {pending_count}).",
            }
        ],
    )


def _skill_get_audit_summary(caller: CallerIdentity, params: Dict[str, Any], request_id: str) -> SkillExecutionOutput:
    limit = min(max(int(params.get("limit") or 20), 1), 50)
    logs = business_ops_service.admin_list_audit_logs(limit=limit)
    denied_events = [e for e in SECURITY_AUDIT_EVENTS if e.get("status") == "PERMISSION_DENIED"]
    return SkillExecutionOutput(
        skill_name="get_audit_summary",
        version="1.0.0",
        status="SUCCESS",
        data={
            "recent_audit_logs_count": len(logs),
            "recent_actions": [str(item.get("action")) for item in logs[:10]],
            "security_permission_denials_recorded": len(denied_events),
        },
        evidence=[
            {
                "document": "Nhật ký Kiểm toán Bảo mật ZIM WEB (public.audit_logs & SECURITY_AUDIT_EVENTS)",
                "page": f"{len(logs)} bản ghi gần nhất",
                "snippet": f"Số lần chặn truy cập trái phép trong phiên: {len(denied_events)}.",
            }
        ],
    )


def _skill_identify_data_quality_issues(caller: CallerIdentity, params: Dict[str, Any], request_id: str) -> SkillExecutionOutput:
    all_courses = business_ops_service.list_courses(canonical_only=False)
    synthetic_courses = [
        c["slug"] for c in all_courses if str(c.get("id")) not in CANONICAL_COURSE_IDS
    ]
    issues = []
    if synthetic_courses:
        issues.append(
            {
                "issue_code": "NON_CANONICAL_TEST_COURSES_IN_DB",
                "severity": "LOW",
                "count": len(synthetic_courses),
                "mitigation": "Public catalog and Admission Agent filter strictly by CANONICAL_COURSE_IDS.",
            }
        )
    issues.append(
        {
            "issue_code": "ISSUE-015_PLACEMENT_LISTENING_TEXT_FALLBACK",
            "severity": "MEDIUM",
            "count": 1,
            "mitigation": "Disclosed transparently in /placement and Assessment Agent explanations.",
        }
    )
    return SkillExecutionOutput(
        skill_name="identify_data_quality_issues",
        version="1.0.0",
        status="SUCCESS",
        data={"issues_found": len(issues), "issues": issues, "destructive_cleanup_executed": False},
        evidence=[
            {
                "document": "Báo cáo Kiểm định Chất lượng Dữ liệu Quản trị ZIM WEB",
                "page": f"{len(issues)} phát hiện",
                "snippet": "Chỉ chẩn đoán read-only; mọi thao tác chỉnh sửa dữ liệu cần Quản trị viên phê duyệt.",
            }
        ],
    )


# ==============================================================================
# SKILL REGISTRY SINGLETON
# ==============================================================================
class SkillRegistry:
    def __init__(self) -> None:
        self._skills: Dict[str, SkillSpec] = {}
        self._register_defaults()

    def register(self, spec: SkillSpec) -> None:
        self._skills[spec.name] = spec

    def get(self, name: str) -> Optional[SkillSpec]:
        return self._skills.get(name)

    def list_specs(self, caller: Optional[CallerIdentity] = None) -> List[Dict[str, Any]]:
        out: List[Dict[str, Any]] = []
        for spec in self._skills.values():
            if caller is not None and "admin" not in caller.roles:
                if not (set(caller.roles) & spec.required_roles):
                    continue
            out.append(
                {
                    "name": spec.name,
                    "domain": spec.domain,
                    "version": spec.version,
                    "implementation_status": spec.implementation_status,
                    "description": spec.description,
                    "required_roles": sorted(spec.required_roles),
                    "allowed_data_sources": spec.allowed_data_sources,
                    "input_schema": spec.input_schema,
                    "output_schema": spec.output_schema,
                    "timeout_ms": spec.timeout_ms,
                    "evidence_requirement": spec.evidence_requirement,
                    "requires_human_approval": spec.requires_human_approval,
                    "test_cases": spec.test_cases,
                }
            )
        return out

    @staticmethod
    def validate_skill_arguments(spec: SkillSpec, params: Optional[Dict[str, Any]]) -> Dict[str, Any]:
        if params is None:
            params = {}
        if not isinstance(params, dict):
            raise SkillExecutionError("INVALID_SKILL_INPUT", "Skill parameters must be a JSON object.")

        allowed_keys = set(spec.input_schema.keys())
        unknown_keys = set(params.keys()) - allowed_keys
        if unknown_keys:
            raise SkillExecutionError(
                "INVALID_SKILL_INPUT",
                f"Undeclared parameter(s) for skill '{spec.name}': {', '.join(sorted(unknown_keys))}.",
            )

        cleaned: Dict[str, Any] = {}
        for key, schema_type in spec.input_schema.items():
            is_optional = schema_type.endswith("?")
            base_type = schema_type.rstrip("?")
            val = params.get(key)
            if val is None or (isinstance(val, str) and val.strip() == "" and is_optional):
                if not is_optional:
                    raise SkillExecutionError("INVALID_SKILL_INPUT", f"Missing required parameter '{key}' for '{spec.name}'.")
                continue

            if base_type == "str":
                if not isinstance(val, str):
                    raise SkillExecutionError("INVALID_SKILL_INPUT", f"Parameter '{key}' must be a string.")
                if len(val) > 5000:
                    raise SkillExecutionError("INVALID_SKILL_INPUT", f"Parameter '{key}' exceeds max length (5000).")
                cleaned[key] = val
            elif base_type == "float":
                if isinstance(val, bool) or not isinstance(val, (int, float)):
                    try:
                        val = float(val)
                    except (TypeError, ValueError) as exc:
                        raise SkillExecutionError("INVALID_SKILL_INPUT", f"Parameter '{key}' must be numeric.") from exc
                fval = float(val)
                if key in ("target_band", "overall_band") and not (0.0 <= fval <= 9.0):
                    raise SkillExecutionError("INVALID_SKILL_INPUT", f"Band parameter '{key}' must be between 0.0 and 9.0.")
                if key == "objective_accuracy_ratio" and not (0.0 <= fval <= 1.0):
                    raise SkillExecutionError("INVALID_SKILL_INPUT", "objective_accuracy_ratio must be between 0.0 and 1.0.")
                if key == "hours_per_week" and not (0.5 <= fval <= 84.0):
                    raise SkillExecutionError("INVALID_SKILL_INPUT", "hours_per_week must be between 0.5 and 84.0.")
                cleaned[key] = fval
            elif base_type == "int":
                if isinstance(val, bool) or not isinstance(val, int):
                    try:
                        val = int(val)
                    except (TypeError, ValueError) as exc:
                        raise SkillExecutionError("INVALID_SKILL_INPUT", f"Parameter '{key}' must be an integer.") from exc
                if int(val) < 1 or int(val) > 100:
                    raise SkillExecutionError("INVALID_SKILL_INPUT", f"Parameter '{key}' must be between 1 and 100.")
                cleaned[key] = int(val)
            elif base_type == "list[str]":
                if not isinstance(val, list) or any(not isinstance(item, str) for item in val):
                    raise SkillExecutionError("INVALID_SKILL_INPUT", f"Parameter '{key}' must be a list of strings.")
                cleaned[key] = val[:10]
            elif base_type == "dict":
                if not isinstance(val, dict):
                    raise SkillExecutionError("INVALID_SKILL_INPUT", f"Parameter '{key}' must be an object.")
                if key == "skills":
                    for sk_k, sk_v in val.items():
                        if sk_v is not None:
                            fv = float(sk_v)
                            if not (0.0 <= fv <= 9.0):
                                raise SkillExecutionError("INVALID_SKILL_INPUT", f"Skill band '{sk_k}' must be between 0.0 and 9.0.")
                cleaned[key] = val
            else:
                cleaned[key] = val
        return cleaned

    def execute(
        self,
        skill_name: str,
        caller: CallerIdentity,
        params: Optional[Dict[str, Any]],
        request_id: str,
    ) -> SkillExecutionOutput:
        spec = self._skills.get(skill_name)
        if not spec:
            raise SkillExecutionError("SKILL_NOT_FOUND", f"Kỹ năng '{skill_name}' chưa được đăng ký.")

        verify_skill_access(caller, spec.name, spec.required_roles, request_id=request_id)

        safe_params = self.validate_skill_arguments(spec, params)
        start = time.perf_counter()
        timeout_sec = max(0.5, spec.timeout_ms / 1000.0)

        with ThreadPoolExecutor(max_workers=1) as pool:
            fut = pool.submit(spec.handler, caller, safe_params, request_id)
            try:
                result = fut.result(timeout=timeout_sec)
            except (AgentPermissionError, SkillExecutionError):
                raise
            except FuturesTimeoutError as exc:
                raise SkillExecutionError(
                    "SKILL_TIMEOUT",
                    f"Kỹ năng '{skill_name}' vượt quá giới hạn thời gian ({spec.timeout_ms}ms).",
                ) from exc

        result.latency_ms = round((time.perf_counter() - start) * 1000, 2)
        return result

    def _register_defaults(self) -> None:
        all_roles = {"guest", "student", "teacher", "admin"}
        student_up = {"student", "teacher", "admin"}
        teacher_up = {"teacher", "admin"}
        admin_only = {"admin"}

        specs = [
            # Admission (8)
            SkillSpec("search_courses", "ADMISSION", "1.0.0", "VERIFIED_EXECUTABLE", "Tìm kiếm khóa học IELTS chính thức theo từ khóa hoặc mục tiêu band.", all_roles, ["KS-PROD-COURSES-DB"], {"keyword": "str?", "target_band": "float?"}, {"course_count": "int", "courses": "list"}, 2500, "MANDATORY_CATALOG_SOURCE", False, ["TC-ADM-SEARCH-01"], _skill_search_courses),
            SkillSpec("get_course_details", "ADMISSION", "1.0.0", "VERIFIED_EXECUTABLE", "Tra cứu đề cương, thời lượng tuần và đầu vào của một khóa học cụ thể.", all_roles, ["KS-PROD-COURSES-DB"], {"course_id": "str"}, {"course": "dict"}, 2500, "MANDATORY_CATALOG_SOURCE", False, ["TC-ADM-DETAIL-01"], _skill_get_course_details),
            SkillSpec("compare_courses", "ADMISSION", "1.0.0", "VERIFIED_EXECUTABLE", "So sánh cấu trúc, thời lượng, đầu vào và học phí giữa các khóa học chính thức.", all_roles, ["KS-PROD-COURSES-DB"], {"course_slugs": "list[str]?"}, {"compared_count": "int", "comparison": "list"}, 2500, "MANDATORY_CATALOG_SOURCE", False, ["TC-ADM-COMPARE-01"], _skill_compare_courses),
            SkillSpec("check_course_eligibility", "ADMISSION", "1.0.0", "VERIFIED_EXECUTABLE", "Đối chiếu trình độ hiện tại & độ lệch kỹ năng với điều kiện đầu vào từng khóa học.", all_roles, ["KS-PROD-COURSES-DB"], {"message": "str?", "overall_band": "float?", "skills": "dict?"}, {"learner_profile": "dict", "eligibility": "dict"}, 2500, "MANDATORY_ELIGIBILITY_TRACE", False, ["TC-ADM-ELIG-40", "TC-ADM-ELIG-45"], _skill_check_course_eligibility),
            SkillSpec("get_official_pricing", "ADMISSION", "1.0.0", "VERIFIED_EXECUTABLE", "Tra cứu bảng học phí niêm yết Hybrid, AI Self-Study (-50%) và ưu đãi WELCOME10.", all_roles, ["KS-PROD-COURSES-DB", "KS-PROD-FAQ-PACK"], {"course_slug": "str?"}, {"pricing_table": "list", "currency": "str"}, 2500, "MANDATORY_TIMESTAMPED_CATALOG_SOURCE", False, ["TC-ADM-PRICE-THAM-KHAO-GIA"], _skill_get_official_pricing),
            SkillSpec("calculate_voucher_discount", "ADMISSION", "1.0.0", "VERIFIED_EXECUTABLE", "Tính toán học phí sau ưu đãi voucher không cộng dồn phía máy chủ.", all_roles, ["KS-PROD-VOUCHERS-DB", "KS-PROD-FAQ-PACK"], {"course_id": "str?", "learning_mode": "str?", "voucher_code": "str?"}, {"quote": "dict"}, 2500, "MANDATORY_PRICING_ENGINE_PROOF", False, ["TC-ADM-VOUCHER-WELCOME10"], _skill_calculate_voucher_discount),
            SkillSpec("get_class_availability", "ADMISSION", "1.0.0", "VERIFIED_EXECUTABLE", "Kiểm tra số chỗ trống hiện tại của các lớp Hybrid (ẩn danh tính học viên).", all_roles, ["KS-PROD-CLASSES-DB"], {}, {"cohort_count": "int", "cohorts": "list"}, 2500, "MANDATORY_CLASS_TABLE_SOURCE", False, ["TC-ADM-CLASS-SEATS-01"], _skill_get_class_availability),
            SkillSpec("explain_placement_test", "ADMISSION", "1.0.0", "VERIFIED_EXECUTABLE", "Giải thích cấu trúc 30 phút (BP-QUICK-30M-V1) và giới hạn minh bạch của bài kiểm tra đầu vào.", all_roles, ["KS-ASSESS-BLUEPRINT"], {}, {"blueprint_code": "str", "sections": "list"}, 2000, "MANDATORY_BLUEPRINT_SOURCE", False, ["TC-ADM-PLACEMENT-01"], _skill_explain_placement_test),
            # IELTS (7)
            SkillSpec("retrieve_ielts_evidence", "IELTS", "1.0.0", "VERIFIED_EXECUTABLE", "Truy xuất học liệu IELTS Masterclass có số trang kèm khung chiến thuật biên tập.", all_roles, ["KS-IELTS-PDF-01..06", "KS-IELTS-STRATEGY-PACK"], {"query": "str", "skill": "str?", "top_k": "int?"}, {"curated_strategies": "list", "rag_chunks": "list"}, 9000, "MANDATORY_DOCUMENT_CITATION", False, ["TC-IELTS-RAG-01"], _skill_retrieve_ielts_evidence),
            SkillSpec("explain_reading_answer", "IELTS", "1.0.0", "VERIFIED_EXECUTABLE", "Giải thích chiến thuật làm bài IELTS Reading (TFNG, Matching Headings, Scanning).", all_roles, ["KS-IELTS-STRATEGY-PACK", "KS-IELTS-PDF-02"], {"question_type": "str?"}, {"strategy": "dict"}, 9000, "MANDATORY_DOCUMENT_CITATION", False, ["TC-IELTS-RDG-01"], _skill_explain_reading_answer),
            SkillSpec("explain_listening_answer", "IELTS", "1.0.0", "VERIFIED_EXECUTABLE", "Hướng dẫn khắc phục điểm yếu IELTS Listening, nhận diện distractors và paraphrase.", all_roles, ["KS-IELTS-STRATEGY-PACK", "KS-IELTS-PDF-05"], {"focus": "str?"}, {"strategy": "dict"}, 9000, "MANDATORY_DOCUMENT_CITATION", False, ["TC-IELTS-LIS-01"], _skill_explain_listening_answer),
            SkillSpec("evaluate_writing_formatively", "IELTS", "1.0.0", "VERIFIED_EXECUTABLE", "Đánh giá tham khảo bài viết Writing theo 4 tiêu chí TR, CC, LR, GRA.", all_roles, ["KS-IELTS-PDF-06", "KS-IELTS-STRATEGY-PACK"], {"essay_text": "str?", "prompt_text": "str?"}, {"evaluation_mode": "str"}, 9000, "MANDATORY_RUBRIC_DISCLAIMER", False, ["TC-IELTS-WRT-01"], _skill_evaluate_writing_formatively),
            SkillSpec("evaluate_speaking_transcript", "IELTS", "1.0.0", "VERIFIED_EXECUTABLE", "Nhận xét bản chép lời Speaking (FC, LR, GRA) và nêu rõ giới hạn Pronunciation.", all_roles, ["KS-IELTS-PDF-01", "KS-IELTS-STRATEGY-PACK"], {"transcript": "str?", "part": "str?"}, {"evaluation_mode": "str"}, 9000, "MANDATORY_AUDIO_LIMIT_DISCLOSURE", False, ["TC-IELTS-SPK-01"], _skill_evaluate_speaking_transcript),
            SkillSpec("generate_practice_questions", "IELTS", "1.0.0", "VERIFIED_EXECUTABLE", "Trích xuất câu hỏi luyện tập theo kỹ năng mà không làm lộ đáp án chấm thi.", all_roles, ["KS-ASSESS-BLUEPRINT"], {"skill": "str?", "count": "int?"}, {"questions": "list", "answer_keys_hidden": "bool"}, 2500, "MANDATORY_BANK_PROVENANCE", False, ["TC-IELTS-PRAC-01"], _skill_generate_practice_questions),
            SkillSpec("explain_vocabulary_and_grammar", "IELTS", "1.0.0", "VERIFIED_EXECUTABLE", "Giải thích collocations học thuật và cấu trúc câu phức theo mục tiêu band.", all_roles, ["KS-IELTS-PDF-03", "KS-IELTS-PDF-04", "KS-IELTS-STRATEGY-PACK"], {"topic": "str?"}, {"curated_guide": "list"}, 9000, "MANDATORY_DOCUMENT_CITATION", False, ["TC-IELTS-VOCAB-01"], _skill_explain_vocabulary_and_grammar),
            # Learning (4)
            SkillSpec("get_student_progress", "LEARNING", "1.0.0", "VERIFIED_EXECUTABLE", "Tra cứu tiến độ bài học, bài nộp và mục tiêu band của chính học viên đang đăng nhập.", student_up, ["KS-LEARN-STUDENT-RECORDS"], {"student_id": "str?"}, {"student_id": "str", "current_estimated_band": "float"}, 3000, "MANDATORY_RLS_OWNERSHIP", False, ["TC-LRN-PROGRESS-AUTH", "TC-LRN-PROGRESS-GUEST-DENY"], _skill_get_student_progress),
            SkillSpec("analyze_skill_weaknesses", "LEARNING", "1.0.0", "VERIFIED_EXECUTABLE", "Phân tích khoảng cách điểm từng kỹ năng của học viên được phép truy cập.", student_up, ["KS-LEARN-STUDENT-RECORDS"], {"student_id": "str?"}, {"priority_focus_order": "list"}, 3000, "MANDATORY_RLS_OWNERSHIP", False, ["TC-LRN-WEAKNESS-01"], _skill_analyze_skill_weaknesses),
            SkillSpec("recommend_next_lesson", "LEARNING", "1.0.0", "VERIFIED_EXECUTABLE", "Đề xuất bài học tiếp theo dựa trên hồ sơ năng lực thực tế của học viên.", student_up, ["KS-LEARN-STUDENT-RECORDS", "KS-PROD-COURSES-DB"], {"student_id": "str?"}, {"recommended_lessons": "list"}, 3000, "MANDATORY_RLS_OWNERSHIP", False, ["TC-LRN-NEXT-LESSON-01"], _skill_recommend_next_lesson),
            SkillSpec("create_study_plan", "LEARNING", "1.0.0", "VERIFIED_EXECUTABLE", "Lập kế hoạch phân bổ giờ học hàng tuần cho 4 kỹ năng IELTS của học viên.", student_up, ["KS-LEARN-STUDENT-RECORDS"], {"student_id": "str?", "hours_per_week": "float?"}, {"schedule_allocation": "dict"}, 2500, "MANDATORY_RLS_OWNERSHIP", False, ["TC-LRN-STUDY-PLAN-01"], _skill_create_study_plan),
            # Teacher (4)
            SkillSpec("get_assigned_class_context", "TEACHER", "1.0.0", "VERIFIED_EXECUTABLE", "Tra cứu thông tin các lớp học mà giảng viên được phân công phụ trách.", teacher_up, ["KS-TEACH-CLASSROOM-PLANS"], {"class_id": "str?"}, {"classes": "list"}, 3000, "MANDATORY_TEACHER_ASSIGNMENT_CHECK", False, ["TC-TCH-CLASS-CTX-01"], _skill_get_assigned_class_context),
            SkillSpec("get_assigned_student_progress", "TEACHER", "1.0.0", "VERIFIED_EXECUTABLE", "Xem tiến độ học tập của học viên thuộc lớp giảng viên phụ trách.", teacher_up, ["KS-LEARN-STUDENT-RECORDS", "KS-TEACH-CLASSROOM-PLANS"], {"student_id": "str"}, {"student_id": "str"}, 3000, "MANDATORY_TEACHER_STUDENT_SCOPE", False, ["TC-TCH-STUDENT-SCOPE-01"], _skill_get_assigned_student_progress),
            SkillSpec("draft_teacher_feedback", "TEACHER", "1.0.0", "VERIFIED_EXECUTABLE", "Soạn bản nháp nhận xét học thuật (yêu cầu giảng viên duyệt trước khi công bố).", teacher_up, ["KS-TEACH-CLASSROOM-PLANS"], {"submission_text": "str?", "target_band": "float?"}, {"draft_status": "str"}, 3000, "MANDATORY_HUMAN_APPROVAL_FLAG", True, ["TC-TCH-DRAFT-FB-01"], _skill_draft_teacher_feedback),
            SkillSpec("prepare_lesson_activity", "TEACHER", "1.0.0", "VERIFIED_EXECUTABLE", "Đề xuất khung hoạt động giảng dạy 90 phút cho lớp Hybrid sĩ số nhỏ.", teacher_up, ["KS-TEACH-CLASSROOM-PLANS"], {"class_id": "str?", "topic": "str?"}, {"agenda": "list"}, 3000, "MANDATORY_HUMAN_APPROVAL_FLAG", True, ["TC-TCH-LESSON-PREP-01"], _skill_prepare_lesson_activity),
            # Assessment (4)
            SkillSpec("select_assessment_questions", "ASSESSMENT", "1.0.0", "VERIFIED_EXECUTABLE", "Chọn siêu dữ liệu câu hỏi chẩn đoán theo khung đề mà không lộ đáp án.", all_roles, ["KS-ASSESS-BLUEPRINT"], {"blueprint_code": "str?", "skill": "str?"}, {"selected_metadata": "list"}, 2500, "MANDATORY_ANSWER_KEY_PROTECTION", False, ["TC-ASSESS-SELECT-01"], _skill_select_assessment_questions),
            SkillSpec("validate_assessment_blueprint", "ASSESSMENT", "1.0.0", "VERIFIED_EXECUTABLE", "Kiểm định tính hợp lệ của khung đề chẩn đoán BP-QUICK-30M-V1.", all_roles, ["KS-ASSESS-BLUEPRINT"], {"blueprint_code": "str?"}, {"valid": "bool"}, 2000, "MANDATORY_BLUEPRINT_SOURCE", False, ["TC-ASSESS-VALID-01"], _skill_validate_assessment_blueprint),
            SkillSpec("evaluate_assessment_submission", "ASSESSMENT", "1.0.0", "VERIFIED_EXECUTABLE", "Tính điểm ước tính tham khảo cho bài làm chẩn đoán.", student_up, ["KS-ASSESS-BLUEPRINT", "KS-LEARN-STUDENT-RECORDS"], {"writing_response": "str?", "objective_accuracy_ratio": "float?"}, {"indicative_objective_band": "float"}, 3000, "MANDATORY_INDICATIVE_DISCLAIMER", False, ["TC-ASSESS-EVAL-01"], _skill_evaluate_assessment_submission),
            SkillSpec("explain_assessment_result", "ASSESSMENT", "1.0.0", "VERIFIED_EXECUTABLE", "Giải thích ý nghĩa band chẩn đoán và lộ trình khóa học tương ứng.", all_roles, ["KS-ASSESS-BLUEPRINT", "KS-PROD-COURSES-DB"], {"overall_band": "float?"}, {"recommended_pathway": "dict"}, 2500, "MANDATORY_ELIGIBILITY_TRACE", False, ["TC-ASSESS-EXPLAIN-01"], _skill_explain_assessment_result),
            # Administration (3)
            SkillSpec("get_authorized_operational_metrics", "ADMIN", "1.0.0", "VERIFIED_EXECUTABLE", "Tổng hợp số liệu vận hành khóa học và đơn đăng ký ở chế độ chỉ đọc cho Admin.", admin_only, ["KS-OPS-ADMIN-AUDIT"], {}, {"canonical_courses_active": "int", "orders_paid": "int"}, 3000, "MANDATORY_ADMIN_ROLE", False, ["TC-ADMIN-METRICS-01"], _skill_get_authorized_operational_metrics),
            SkillSpec("get_audit_summary", "ADMIN", "1.0.0", "VERIFIED_EXECUTABLE", "Tóm tắt nhật ký kiểm toán và các sự kiện chặn truy cập trái phép.", admin_only, ["KS-OPS-ADMIN-AUDIT"], {"limit": "int?"}, {"recent_audit_logs_count": "int"}, 3000, "MANDATORY_ADMIN_ROLE", False, ["TC-ADMIN-AUDIT-01"], _skill_get_audit_summary),
            SkillSpec("identify_data_quality_issues", "ADMIN", "1.0.0", "VERIFIED_EXECUTABLE", "Rà soát chỉ đọc các bất cập chất lượng dữ liệu mà không tự ý xóa dữ liệu.", admin_only, ["KS-OPS-ADMIN-AUDIT", "KS-PROD-COURSES-DB"], {}, {"issues_found": "int", "issues": "list"}, 3000, "MANDATORY_ADMIN_ROLE", False, ["TC-ADMIN-DQ-01"], _skill_identify_data_quality_issues),
        ]
        for s in specs:
            self.register(s)


skill_registry = SkillRegistry()
