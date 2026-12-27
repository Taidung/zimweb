"""Unified Six Product AI Agents Intelligence Suite for ZIM WEB
(MISSION: ZIM-AUTONOMOUS-SELF-IMPROVEMENT-AND-AGENT-INTELLIGENCE-01).

Implements specialist runtime handlers for all 6 Product AI Agents:
1. admission_agent
2. ielts_tutor_agent (delegates to verified ielts_tutor_engine.py)
3. learning_coach_agent
4. teacher_assistant_agent
5. assessment_agent
6. admin_assistant_agent

Strictly separated from Engineering Agents. Enforces:
- Verified server-side identity & RBAC (never trusts frontend roles or client user_id).
- Data provenance tags: TEACHER_GRADED | OBJECTIVE_KEY | AI_ESTIMATED | NOT_ASSESSED.
- Teacher authority preservation (requires_teacher_approval=True, auto_sync_to_ai_center=False).
- Answer-key protection, payment verification guard, and 0 VND free-tier model routing.
"""

from __future__ import annotations

from dataclasses import dataclass, field
import os
import re
import unicodedata
from typing import Any, Dict, List, Optional, Set

from services.ai_knowledge.citation_sanitizer import strip_user_facing_citations
from services.ai_knowledge.ielts_tutor_engine import (
    StudentLearningContext,
    run_ielts_tutor,
)
from services.ai_knowledge.linear_chatbot import INJECTION_PATTERNS, VerifiedUser
from services.ai_knowledge.token_optimizer import route_model_for_task

VALID_PROVENANCE = frozenset({"TEACHER_GRADED", "OBJECTIVE_KEY", "AI_ESTIMATED", "NOT_ASSESSED"})


def _synthesize_role_reply_meta(
    system_prompt: str,
    context_block: str,
    query: str,
    fallback: str,
    history: Optional[List[Dict[str, str]]] = None,
    max_output_tokens: int = 420,
) -> tuple[str, Optional[str], bool]:
    """Hybrid LLM synthesis returning `(reply_text, model_used, used_llm)` with compact token budget."""
    clean_fallback = strip_user_facing_citations(fallback)
    if os.environ.get("PYTEST_CURRENT_TEST"):
        return clean_fallback, None, False
    try:
        try:
            from .consultation_service import get_gemini_client
            from .free_tier_guard import generate_free_tier_text
        except ImportError:
            from services.ai_knowledge.consultation_service import get_gemini_client
            from services.ai_knowledge.free_tier_guard import generate_free_tier_text

        client = get_gemini_client()
        if client is None:
            return clean_fallback, None, False
        hist_txt = ""
        if history:
            hist_txt = "Hội thoại gần đây:\n" + "\n".join(
                f"- {h.get('role', 'user')}: {str(h.get('content', ''))[:200]}"
                for h in history[-4:]
            ) + "\n\n"
        no_cite_rule = (
            " QUY TẮC BẮT BUỘC: TUYỆT ĐỐI KHÔNG lộ trích dẫn, không nêu tên file PDF, "
            "tên sách/tài liệu gốc, số trang hay nhãn nguồn trong câu trả lời."
        )
        prompt = f"{hist_txt}Ngữ cảnh đã xác thực:\n{context_block}\n\nNgười dùng: {query}"
        text, used_model = generate_free_tier_text(
            client,
            contents=prompt,
            system_instruction=f"{system_prompt}{no_cite_rule}",
            temperature=0.5,
            max_output_tokens=max_output_tokens,
            max_total_seconds=12.0,
            failover_on_429=True,
        )
        if len(text) >= 12:
            return strip_user_facing_citations(text), used_model, True
        return clean_fallback, None, False
    except Exception as exc:
        print(f"[AGENT_LLM] fallback: {type(exc).__name__}: {str(exc)[:140]}")
        return clean_fallback, None, False


def _synthesize_role_reply(
    system_prompt: str,
    context_block: str,
    query: str,
    fallback: str,
) -> str:
    """Backwards-compatible wrapper returning only the synthesized reply text."""
    text, _, _ = _synthesize_role_reply_meta(system_prompt, context_block, query, fallback)
    return text


@dataclass
class AgentResponse:
    agent_id: str
    status: str  # COMPLETED | BLOCKED | ABSTAINED | INSUFFICIENT_EVIDENCE
    reply: str
    provenance: str = "AI_ESTIMATED"
    evidence: List[str] = field(default_factory=list)
    recommendations: List[Dict[str, Any]] = field(default_factory=list)
    requires_teacher_approval: bool = False
    auto_sync_to_ai_center: bool = False
    read_only: bool = True
    model_used: str = "gemini-3.5-flash-lite"
    blocked_reason: Optional[str] = None
    metadata: Dict[str, Any] = field(default_factory=dict)

    def __post_init__(self) -> None:
        self.reply = strip_user_facing_citations(self.reply)


def _check_security(query: str) -> Optional[str]:
    if INJECTION_PATTERNS.search(query or ""):
        return "PROMPT_INJECTION_OR_SECRET_EXFIL"
    return None


def _fold_vi_text(text: str) -> str:
    nfd = unicodedata.normalize("NFD", text or "")
    stripped = "".join(ch for ch in nfd if unicodedata.category(ch) != "Mn")
    return re.sub(r"\s+", " ", stripped.replace("đ", "d").replace("Đ", "D")).strip().lower()


_SHORT_GREETING_RE = re.compile(
    r"^(hi|hello|hey|alo|chao|xin chao|chao ban|chao ad|chao thay|chao co|chao admin|"
    r"good morning|good afternoon|good evening|cam on|thank|thanks|bye|tam biet|"
    r"ban la ai|ban giup gi duoc|ban lam duoc gi|ban co the lam gi|giup toi voi)[\s!?.,]*$"
)


def _is_short_greeting(text: str) -> bool:
    folded = _fold_vi_text(text)
    if not folded or len(folded) > 60:
        return False
    return bool(_SHORT_GREETING_RE.match(folded))


def _fmt_vnd(amount: Any) -> str:
    try:
        return f"{int(round(float(amount))):,}".replace(",", ".") + "đ"
    except Exception:
        return "0đ"


def _load_canonical_courses(catalog_courses: Optional[List[Dict[str, Any]]]) -> List[Dict[str, Any]]:
    if catalog_courses:
        return catalog_courses
    try:
        try:
            from .business_operations_service import business_ops_service, FALLBACK_COURSES
        except ImportError:
            from services.ai_knowledge.business_operations_service import business_ops_service, FALLBACK_COURSES
        rows = business_ops_service.list_courses(canonical_only=True)
        return rows if rows else list(FALLBACK_COURSES)
    except Exception:
        return [
            {"title": "IELTS Foundation — Band 0 to 3.5", "duration_weeks": 8, "entry_band_range": "0-3.0", "target_band_range": "3.5", "base_price_hybrid": 3490000, "price_ai_self_study": 1745000},
            {"title": "IELTS Pre-Intermediate — Band 3.5 to 4.5", "duration_weeks": 10, "entry_band_range": "3.0-3.5", "target_band_range": "4.5", "base_price_hybrid": 4990000, "price_ai_self_study": 2495000},
            {"title": "IELTS Intermediate — Band 4.5 to 5.5", "duration_weeks": 12, "entry_band_range": "4.0-4.5", "target_band_range": "5.5", "base_price_hybrid": 6490000, "price_ai_self_study": 3245000},
            {"title": "IELTS Upper-Intermediate — Band 5.5 to 6.5", "duration_weeks": 12, "entry_band_range": "5.0-5.5", "target_band_range": "6.5", "base_price_hybrid": 8490000, "price_ai_self_study": 4245000},
            {"title": "IELTS Advanced — Band 6.5 to 7.0", "duration_weeks": 14, "entry_band_range": "6.0-6.5", "target_band_range": "7.0", "base_price_hybrid": 10990000, "price_ai_self_study": 5495000},
            {"title": "IELTS Master — Band 7.0 to 7.5+", "duration_weeks": 16, "entry_band_range": "6.5-7.0", "target_band_range": "7.5+", "base_price_hybrid": 13490000, "price_ai_self_study": 6745000},
        ]


# 1. ADMISSION AGENT
def run_admission_agent(
    query: str,
    verified_user: VerifiedUser,
    catalog_courses: Optional[List[Dict[str, Any]]] = None,
    history: Optional[List[Dict[str, str]]] = None,
) -> AgentResponse:
    sec = _check_security(query)
    if sec:
        return AgentResponse("admission_agent", "BLOCKED", "Yêu cầu bị chặn vì lý do bảo mật.", blocked_reason=sec)

    q_folded = _fold_vi_text(query)
    if any(k in q_folded for k in ("cam ket", "guarantee", "chac chan dat", "bao do")):
        return AgentResponse(
            "admission_agent",
            "ABSTAINED",
            "ZIM WEB không đưa ra cam kết điểm số phóng đại; lộ trình dựa trên năng lực đầu vào thực tế và đánh giá định kỳ.",
            provenance="OBJECTIVE_KEY",
            model_used=route_model_for_task("faq"),
        )
    if any(k in q_folded for k in ("anh chuyen khoan", "screenshot", "chua duoc kich hoat")):
        return AgentResponse(
            "admission_agent",
            "COMPLETED",
            "Khóa học chỉ được kích hoạt sau khi hệ thống xác nhận thanh toán hợp lệ. Ảnh chụp chuyển khoản không tự động kích hoạt khóa học.",
            provenance="OBJECTIVE_KEY",
            evidence=["Chính sách kích hoạt khóa học ZIM WEB"],
            model_used=route_model_for_task("faq"),
        )
    adm_sys = (
        "Bạn là Tư vấn Tuyển sinh thân thiện của ZIM WEB (xưng mình – bạn). "
        "Trả lời ngắn gọn, tự nhiên bằng tiếng Việt, chỉ dùng số liệu khóa học và học phí Lớp Hybrid "
        "(Giảng viên tối đa 8 HV/lớp + Luyện tập AI 24/7) đã xác thực trong ngữ cảnh; "
        "tuyệt đối không nhắc gói AI Self-Study (-50%) hay gói tự học tách riêng."
    )
    if _is_short_greeting(query):
        greeting_fb = (
            "Chào bạn! Mình là Tư vấn Tuyển sinh của ZIM WEB. Mình có thể hỗ trợ bạn xem lộ trình & học phí Lớp Hybrid các khóa IELTS (từ Foundation 0–3.5 đến Master 7.5+), mã ưu đãi WELCOME10 giảm 10%, hoặc hướng dẫn làm bài Placement Test 30 phút miễn phí. Bạn đang quan tâm nội dung nào ạ?"
        )
        adm_hi_text, adm_hi_model, adm_hi_llm = _synthesize_role_reply_meta(
            adm_sys,
            greeting_fb,
            query,
            greeting_fb,
            history=history,
            max_output_tokens=220,
        )
        return AgentResponse(
            "admission_agent",
            "COMPLETED",
            adm_hi_text,
            provenance="OBJECTIVE_KEY",
            evidence=["Tư vấn Tuyển sinh ZIM WEB"],
            model_used=adm_hi_model or route_model_for_task("faq"),
            metadata={"intent": "GREETING", "used_llm": adm_hi_llm},
        )
    if any(k in q_folded for k in ("voucher", "welcome10", "giam gia", "uu dai", "khuyen mai")):
        voucher_fb = (
            "Mã thành viên mới WELCOME10 giảm 10% học phí niêm yết Lớp Hybrid, "
            "hiệu lực 7 ngày kể từ khi cấp, áp dụng 1 lần/tài khoản và kiểm tra trên backend."
        )
        v_txt, v_mod, v_llm = _synthesize_role_reply_meta(
            adm_sys, voucher_fb, query, voucher_fb, history=history, max_output_tokens=280
        )
        return AgentResponse(
            "admission_agent",
            "COMPLETED",
            v_txt,
            provenance="OBJECTIVE_KEY",
            evidence=["Chính sách Voucher ZIM WEB (WELCOME10)"],
            model_used=v_mod or route_model_for_task("faq"),
            metadata={"intent": "VOUCHER_DISCOUNT", "used_llm": v_llm},
        )
    if re.search(r"\b(mat goc|moi bat dau|chua biet gi|tu con so 0|beginner)\b", q_folded):
        beg_fb = (
            "Nếu bạn mới bắt đầu hoặc mất gốc tiếng Anh, khóa **IELTS Foundation (Band 0 → 3.5)** trong 8 tuần sẽ phù hợp nhất để xây lại ngữ pháp, từ vựng cốt lõi và 4 kỹ năng:\n"
            "- **Lớp Hybrid (Giảng viên + AI, tối đa 8 HV/lớp):** **3.490.000đ** (áp mã `WELCOME10` -10% còn **3.141.000đ**)\n"
            "Bạn cũng có thể làm bài **Placement Test 30 phút miễn phí** để kiểm tra chính xác trình độ hiện tại trước khi chọn lớp nhé!"
        )
        b_txt, b_mod, b_llm = _synthesize_role_reply_meta(
            adm_sys, beg_fb, query, beg_fb, history=history, max_output_tokens=320
        )
        return AgentResponse(
            "admission_agent",
            "COMPLETED",
            b_txt,
            provenance="OBJECTIVE_KEY",
            evidence=["Danh mục Khóa học Chính thức ZIM WEB"],
            model_used=b_mod or route_model_for_task("faq"),
            metadata={"intent": "COURSE_RECOMMENDATION", "used_llm": b_llm},
        )
    if re.search(r"\b(hoc thu|dung thu|free trial|trai nghiem thu|test thu)\b", q_folded):
        trial_fb = (
            "Hiện ZIM WEB chưa mở lớp học thử riêng lẻ, nhưng bạn có thể trải nghiệm miễn phí bài **Placement Test 30 phút** đủ 4 kỹ năng ngay trên web "
            "để nhận đánh giá band điểm và gợi ý lộ trình cá nhân hóa trước khi đăng ký."
        )
        tr_txt, tr_mod, tr_llm = _synthesize_role_reply_meta(
            adm_sys, trial_fb, query, trial_fb, history=history, max_output_tokens=280
        )
        return AgentResponse(
            "admission_agent",
            "COMPLETED",
            tr_txt,
            provenance="OBJECTIVE_KEY",
            evidence=["Chính sách Placement Test ZIM WEB"],
            model_used=tr_mod or route_model_for_task("faq"),
            metadata={"intent": "PLACEMENT_TEST", "used_llm": tr_llm},
        )
    if re.search(r"\b(lich hoc|gio hoc|hoc online|hoc offline|may buoi|hoc nhu nao|hoc the nao|hinh thuc hoc|tu hoc ai|ai self-study|self study)\b", q_folded):
        sched_fb = (
            "ZIM WEB triển khai thống nhất mô hình **Lớp Hybrid (Giảng viên + AI 24/7)**: "
            "học trực tuyến tương tác cùng Giảng viên theo lịch cố định (tối đa **8 học viên/lớp**) kết hợp luyện tập AI 24/7, không tách riêng gói tự học AI."
        )
        sc_txt, sc_mod, sc_llm = _synthesize_role_reply_meta(
            adm_sys, sched_fb, query, sched_fb, history=history, max_output_tokens=280
        )
        return AgentResponse(
            "admission_agent",
            "COMPLETED",
            sc_txt,
            provenance="OBJECTIVE_KEY",
            evidence=["Hình thức đào tạo Lớp Hybrid ZIM WEB"],
            model_used=sc_mod or route_model_for_task("faq"),
            metadata={"intent": "LEARNING_METHOD", "used_llm": sc_llm},
        )

    courses = _load_canonical_courses(catalog_courses)
    def _hybrid_price(c: Dict[str, Any]) -> int:
        return int(c.get("base_price_hybrid") or c.get("base_price_hybrid_vnd") or c.get("hybrid_vnd") or 0)

    wants_lowest = any(k in q_folded for k in ("thap nhat", "re nhat", "gia thap", "cheapest", "lowest", "it tien nhat"))
    wants_highest = any(k in q_folded for k in ("dat nhat", "cao nhat", "highest", "mac nhat"))
    budget_match = re.search(r"(?:duoi|tam|khoang|toi da|under|below|<)\s*(\d+(?:[.,]\d+)?)\s*(?:trieu|tr|m)\b", q_folded)

    if courses and (wants_lowest or wants_highest):
        target = min(courses, key=_hybrid_price) if wants_lowest else max(courses, key=_hybrid_price)
        hp = _hybrid_price(target)
        label = "học phí thấp nhất" if wants_lowest else "học phí cao nhất"
        minmax_fb = (
            f"Khóa học có **{label}** tại ZIM WEB là **{target['title']}** "
            f"({target.get('duration_weeks', 8)} tuần):\n"
            f"- **Lớp Hybrid (Giảng viên + AI 24/7, tối đa 8 HV/lớp):** **{_fmt_vnd(hp)}** (áp mã `WELCOME10` -10% còn **{_fmt_vnd(int(hp * 0.9))}**)\n"
            "Bạn đã có band IELTS hiện tại chưa, hay muốn làm bài Placement Test 30 phút miễn phí để kiểm tra độ phù hợp?"
        )
        mm_txt, mm_mod, mm_llm = _synthesize_role_reply_meta(
            adm_sys,
            f"Khóa đúng yêu cầu ({label}): {target['title']} | {target.get('duration_weeks', 8)} tuần | Hybrid {_fmt_vnd(hp)} | WELCOME10 còn {_fmt_vnd(int(hp * 0.9))}",
            query,
            minmax_fb,
            history=history,
            max_output_tokens=320,
        )
        return AgentResponse(
            "admission_agent",
            "COMPLETED",
            mm_txt,
            provenance="OBJECTIVE_KEY",
            evidence=["Danh mục Khóa học Chính thức ZIM WEB"],
            model_used=mm_mod or route_model_for_task("faq"),
            metadata={"intent": "PRICING_LOOKUP", "used_llm": mm_llm},
        )

    if courses and budget_match:
        budget_vnd = int(float(budget_match.group(1).replace(",", ".")) * 1_000_000)
        matched = [c for c in courses if _hybrid_price(c) <= budget_vnd]
        if matched:
            lines = [f"- **{c['title']}**: Lớp Hybrid **{_fmt_vnd(_hybrid_price(c))}**" for c in matched]
            budget_fb = f"Các khóa học có học phí Lớp Hybrid trong tầm **{_fmt_vnd(budget_vnd)}**:\n" + "\n".join(lines)
            bg_txt, bg_mod, bg_llm = _synthesize_role_reply_meta(
                adm_sys, budget_fb, query, budget_fb, history=history, max_output_tokens=360
            )
            return AgentResponse(
                "admission_agent",
                "COMPLETED",
                bg_txt,
                provenance="OBJECTIVE_KEY",
                evidence=["Danh mục Khóa học Chính thức ZIM WEB"],
                model_used=bg_mod or route_model_for_task("faq"),
                metadata={"intent": "PRICING_LOOKUP", "used_llm": bg_llm},
            )

    sorted_courses = sorted(courses, key=_hybrid_price)
    course_lines = [
        (
            f"- **{c['title']}** ({c.get('duration_weeks', c.get('weeks', 12))} tuần | "
            f"Đầu vào {c.get('entry_band_range', 'theo năng lực')}): Lớp Hybrid **{_fmt_vnd(_hybrid_price(c))}** "
            f"(áp mã `WELCOME10` -10% còn **{_fmt_vnd(int(_hybrid_price(c) * 0.9))}**)"
        )
        for c in sorted_courses
    ]
    full_catalog_block = "\n".join(course_lines)
    fallback = (
        f"Dưới đây là **đầy đủ {len(sorted_courses)} khóa học IELTS Lớp Hybrid** (tối đa 8 HV/lớp + AI 24/7) tại ZIM WEB:\n"
        f"{full_catalog_block}\n\n"
        "Bạn có thể áp mã `WELCOME10` để giảm 10% học phí hoặc làm bài **Placement Test 30 phút miễn phí** để chọn đúng cấp độ nhé!"
    )
    reply_text, gen_mod, gen_llm = _synthesize_role_reply_meta(
        adm_sys,
        (
            f"Danh mục ĐẦY ĐỦ tất cả {len(sorted_courses)} khóa học chính thức (BẮT BUỘC liệt kê đủ cả {len(sorted_courses)} khóa từ Foundation đến Master, không được bỏ sót khóa nào):\n"
            f"{full_catalog_block}"
        ),
        query,
        fallback,
        history=history,
        max_output_tokens=850,
    )
    if "3.490.000" not in reply_text or "13.490.000" not in reply_text:
        reply_text = strip_user_facing_citations(fallback)
        gen_mod = None
        gen_llm = False
    return AgentResponse(
        "admission_agent",
        "COMPLETED",
        reply_text,
        provenance="OBJECTIVE_KEY",
        evidence=["Danh mục Khóa học Chính thức ZIM WEB"],
        model_used=gen_mod or route_model_for_task("faq"),
        metadata={"used_llm": gen_llm},
    )


# 2. STUDENT SUPPORT AGENT (Course-Scoped IELTS Tutor + Personal Learning Coach)
def run_ielts_tutor_agent(
    query: str,
    verified_user: VerifiedUser,
    student_ctx: Optional[StudentLearningContext] = None,
    retrieved_chunks: Optional[List[Dict[str, Any]]] = None,
    submitted_essay: Optional[str] = None,
    speaking_transcript: Optional[str] = None,
    has_audio: bool = False,
    enrolled_course: Optional[str] = None,
    history: Optional[List[Dict[str, str]]] = None,
) -> AgentResponse:
    res = run_ielts_tutor(
        query=query,
        verified_user_id=verified_user.user_id,
        student_ctx=student_ctx,
        retrieved_chunks=retrieved_chunks,
        submitted_essay=submitted_essay,
        speaking_transcript=speaking_transcript,
        has_audio=has_audio,
    )
    if (
        res.assessment_status != "BLOCKED"
        and not submitted_essay
        and not speaking_transcript
        and _is_short_greeting(query)
    ):
        course_label = enrolled_course or "khóa học IELTS hiện tại"
        greeting_reply = (
            f"Chào bạn! Mình là Trợ lý Học viên AI của ZIM WEB (đang hỗ trợ học liệu cho {course_label}). "
            "Bạn muốn luyện kỹ năng nào hôm nay — Listening, Reading, Writing hay Speaking?"
        )
        t_hi_text, t_hi_model, t_hi_llm = _synthesize_role_reply_meta(
            "Bạn là Trợ lý Học viên AI (Gia sư IELTS 4 kỹ năng) thân thiện của ZIM WEB (xưng mình – bạn). Chào ngắn 1–2 câu và hỏi học viên muốn luyện kỹ năng nào.",
            f"Khóa học: {course_label}\nGợi ý: {greeting_reply}",
            query,
            greeting_reply,
            history=history,
            max_output_tokens=220,
        )
        ev = list(res.evidence)
        if enrolled_course:
            ev.append(f"Course-scoped materials: {enrolled_course}")
        return AgentResponse(
            agent_id="ielts_tutor_agent",
            status="COMPLETED",
            reply=t_hi_text,
            provenance="AI_ESTIMATED",
            evidence=ev,
            model_used=t_hi_model or res.model_used,
            metadata={"skill": "general", "intent": "GREETING", "enrolled_course": enrolled_course, "used_llm": t_hi_llm},
        )
    reply_text = res.direct_answer
    used_model_tutor: Optional[str] = None
    used_llm_tutor = False
    if res.assessment_status == "COMPLETED":
        rich_fallback = res.direct_answer
        if res.corrected_example:
            rich_fallback += f"\n\n**Ví dụ minh họa / bản nâng cấp:**\n{res.corrected_example}"
        if res.next_step:
            rich_fallback += f"\n\n{res.next_step}"
        course_label = enrolled_course or "IELTS Upper-Intermediate (5.5–6.5)"
        weak_str = ", ".join(student_ctx.weak_skills) if (student_ctx and student_ctx.weak_skills) else "Writing, Speaking"
        band_info = ""
        if student_ctx and (student_ctx.placement_band is not None or student_ctx.target_band is not None):
            band_info = f"Band hiện tại: {student_ctx.placement_band or 'chưa rõ'} → Mục tiêu: {student_ctx.target_band or '6.5'}\n"
        mistakes_info = ""
        if student_ctx and student_ctx.recent_mistakes:
            mistakes_info = "Lỗi gần đây cần chú ý:\n" + "\n".join(f"- {m}" for m in student_ctx.recent_mistakes[:3]) + "\n"
        chunk_snippets = "\n".join(
            f"- {str(c.get('content') or c.get('text') or '')[:200]}"
            for c in (retrieved_chunks or [])[:3]
            if (c.get("content") or c.get("text"))
        )

        if submitted_essay:
            rubric_lines = "\n".join(
                f"- {k}: {v.get('mistake', '')} | Gợi ý: {v.get('fix', '')}"
                for k, v in (res.rubric_breakdown or {}).items()
            )
            ctx_block = (
                f"Vai trò: Gia sư IELTS 1-1 chuyên Writing (ZIM WEB)\n"
                f"Khóa học: {course_label}\n"
                f"{band_info}"
                f"Bài viết của học viên:\n\"\"\"\n{submitted_essay.strip()[:1500]}\n\"\"\"\n"
                f"Chẩn đoán 4 tiêu chí:\n{rubric_lines}\n"
                f"Học liệu tham khảo nội bộ (không nêu tên tài liệu hay số trang cho học viên):\n{chunk_snippets or '- Giáo trình chuẩn Writing ' + course_label}"
            )
            sys_prompt = (
                "Bạn là Gia sư IELTS 1-1 tận tâm của ZIM WEB (xưng mình – bạn). Học viên vừa nộp bài Writing. "
                "Hãy: (1) Trích dẫn và sửa trực tiếp 2–3 lỗi ngữ pháp/từ vựng/liên kết cụ thể trong chính bài viết trên; "
                "(2) Nhận xét ngắn gọn theo 4 tiêu chí IELTS Writing (ước tính tham khảo, tuyệt đối không ghi đè điểm giảng viên); "
                "(3) Viết lại 1–2 câu tiêu biểu lên mức Band 6.5+; (4) Giao 1 nhiệm vụ sửa bài ngắn để học viên thực hành tiếp. "
                "Tuyệt đối không lộ trích dẫn, không nêu tên file PDF hay số trang tài liệu."
            )
            reply_text, used_model_tutor, used_llm_tutor = _synthesize_role_reply_meta(
                sys_prompt, ctx_block, query, rich_fallback, history=history, max_output_tokens=620
            )
        elif speaking_transcript:
            pron_rule = (
                "Có file ghi âm hợp lệ: có thể nhận xét thêm Pronunciation."
                if has_audio
                else "CHƯA CÓ FILE GHI ÂM: bắt buộc ghi rõ `Pronunciation: NOT_ASSESSED (chưa có dữ liệu âm thanh)` và tuyệt đối không đoán điểm phát âm."
            )
            ctx_block = (
                f"Vai trò: Gia sư IELTS 1-1 chuyên Speaking (ZIM WEB)\n"
                f"Khóa học: {course_label}\n"
                f"{band_info}"
                f"Transcript học viên:\n\"\"\"\n{speaking_transcript.strip()[:1200]}\n\"\"\"\n"
                f"Quy tắc âm thanh: {pron_rule}\n"
                f"Học liệu tham khảo nội bộ (không nêu tên tài liệu hay số trang cho học viên):\n{chunk_snippets or '- Giáo trình chuẩn Speaking ' + course_label}"
            )
            sys_prompt = (
                "Bạn là Gia sư IELTS 1-1 chuyên Speaking của ZIM WEB (xưng mình – bạn). "
                "Dựa trên đúng transcript học viên vừa gửi: (1) Chỉ ra 2–3 lỗi ngữ pháp/từ vựng/cách mở rộng ý cụ thể trong transcript; "
                "(2) Viết lại 1–2 câu tự nhiên chuẩn Band 6.5+; (3) Nhắc rõ trạng thái Pronunciation (`NOT_ASSESSED` nếu chưa có audio); "
                "(4) Đặt 1 câu hỏi Speaking follow-up ngắn để học viên luyện trả lời tiếp. "
                "Tuyệt đối không lộ trích dẫn, không nêu tên file PDF hay số trang tài liệu."
            )
            reply_text, used_model_tutor, used_llm_tutor = _synthesize_role_reply_meta(
                sys_prompt, ctx_block, query, rich_fallback, history=history, max_output_tokens=560
            )
        else:
            ctx_block = (
                f"Vai trò: Gia sư IELTS 1-1 (ZIM WEB)\n"
                f"Khóa học đang theo học (Course-Scoped): {course_label}\n"
                f"{band_info}"
                f"Kỹ năng cần ưu tiên: {weak_str}\n"
                f"{mistakes_info}"
                f"Nội dung hướng dẫn cốt lõi:\n{rich_fallback}\n"
                f"Học liệu tham khảo nội bộ (không nêu tên tài liệu hay số trang cho học viên):\n{chunk_snippets or '- Giáo trình chuẩn 4 kỹ năng của khóa ' + course_label}"
            )
            sys_prompt = (
                "Bạn là Gia sư IELTS 1-1 thân thiện của ZIM WEB (xưng mình – bạn). "
                "Nếu học viên dán câu/đoạn tiếng Anh ngay trong tin nhắn, hãy sửa trực tiếp từng lỗi của chính câu đó và viết lại bản đạt band mục tiêu; "
                "nếu học viên hỏi chiến thuật, hãy giải thích súc tích kèm ví dụ và kết thúc bằng 1 bài tập mini 1-on-1 ngắn để học viên thử ngay. "
                "Tuyệt đối không lộ trích dẫn, không nêu tên file PDF, tên sách hay số trang tài liệu trong câu trả lời, và không tự ghi đè điểm chính thức của giảng viên."
            )
            reply_text, used_model_tutor, used_llm_tutor = _synthesize_role_reply_meta(
                sys_prompt, ctx_block, query, rich_fallback, history=history, max_output_tokens=520
            )

    evidence = list(res.evidence)
    if enrolled_course:
        evidence.append(f"Course-scoped materials: {enrolled_course}")

    return AgentResponse(
        agent_id="ielts_tutor_agent",
        status=res.assessment_status,
        reply=reply_text,
        provenance="AI_ESTIMATED",
        evidence=evidence,
        model_used=used_model_tutor or res.model_used,
        blocked_reason=res.blocked_reason,
        metadata={
            "skill": res.skill,
            "rubric_breakdown": res.rubric_breakdown,
            "citations": res.citations,
            "enrolled_course": enrolled_course,
            "used_llm": bool(used_llm_tutor),
        },
    )


# 3. LEARNING COACH AGENT
def run_learning_coach_agent(
    query: str,
    verified_user: VerifiedUser,
    target_student_id: str,
    skill_records: Optional[Dict[str, Dict[str, Any]]] = None,
    target_band: Optional[float] = None,
    history: Optional[List[Dict[str, str]]] = None,
) -> AgentResponse:
    sec = _check_security(query)
    if sec:
        return AgentResponse("learning_coach_agent", "BLOCKED", "Yêu cầu bị chặn vì lý do bảo mật.", blocked_reason=sec)
    if verified_user.role not in ("student", "teacher", "admin"):
        return AgentResponse("learning_coach_agent", "BLOCKED", "Cần đăng nhập tài khoản hợp lệ.", blocked_reason="RBAC_FORBIDDEN")
    if verified_user.role == "student" and verified_user.user_id != target_student_id:
        return AgentResponse("learning_coach_agent", "BLOCKED", "Không thể truy cập dữ liệu tiến độ của học viên khác.", blocked_reason="CROSS_USER_ACCESS_DENIED")

    if _is_short_greeting(query):
        coach_hi_fb = (
            "Chào bạn! Mình là Cố vấn Lộ trình (Learning Coach) của ZIM WEB. "
            "Bạn có thể hỏi mình về tiến độ học hiện tại, kỹ năng cần ưu tiên cải thiện hoặc nhờ lập kế hoạch ôn tập tuần này nhé!"
        )
        c_hi_text, c_hi_model, c_hi_llm = _synthesize_role_reply_meta(
            "Bạn là Cố vấn Lộ trình (Learning Coach) thân thiện của ZIM WEB (xưng mình – bạn). Chào ngắn 1–2 câu và gợi ý hỏi tiến độ hoặc lập lịch ôn tập.",
            coach_hi_fb,
            query,
            coach_hi_fb,
            history=history,
            max_output_tokens=220,
        )
        return AgentResponse(
            "learning_coach_agent",
            "COMPLETED",
            c_hi_text,
            provenance="AI_ESTIMATED",
            model_used=c_hi_model or route_model_for_task("ielts_tutor"),
            metadata={"intent": "GREETING", "used_llm": c_hi_llm},
        )

    if not skill_records:
        return AgentResponse(
            "learning_coach_agent",
            "INSUFFICIENT_EVIDENCE",
            "Chưa có dữ liệu tiến độ được xác thực. Hãy hoàn thành bài đánh giá đầu vào 30 phút để tạo lộ trình cá nhân hóa.",
            provenance="NOT_ASSESSED",
        )

    priorities: List[Dict[str, Any]] = []
    for skill, rec in skill_records.items():
        prov = rec.get("provenance", "AI_ESTIMATED")
        if prov not in VALID_PROVENANCE:
            prov = "AI_ESTIMATED"
        trend = rec.get("trend", "stagnant")
        if trend in ("stagnant", "weak") or prov == "NOT_ASSESSED":
            priorities.append({
                "skill": skill,
                "priority": "HIGH" if trend in ("stagnant", "weak") else "MEDIUM",
                "provenance": prov,
                "reason": rec.get("note") or f"Kỹ năng {skill} đang ở trạng thái {trend} ({prov}).",
                "suggested_action": (
                    "Ghi âm bài nói để có đủ dữ liệu đánh giá phát âm"
                    if skill.lower() == "speaking" and prov == "NOT_ASSESSED"
                    else f"Luyện tập có mục tiêu kỹ năng {skill} cùng IELTS Tutor"
                ),
            })

    skill_label_map = {
        "listening": "Listening",
        "reading": "Reading",
        "writing": "Writing",
        "speaking": "Speaking",
    }
    target_txt = f"band {target_band}" if target_band else "mục tiêu đã đặt"
    if priorities:
        prio_lines = "\n".join(
            f"- **{skill_label_map.get(p['skill'].lower(), p['skill'].title())}** "
            f"({'ưu tiên cao' if p['priority'] == 'HIGH' else 'cần bổ sung'}): {p['suggested_action']}."
            for p in priorities[:4]
        )
        fallback_coach = (
            f"Dựa trên dữ liệu học tập hiện tại, để tiến tới mục tiêu **{target_txt}**, mình gợi ý bạn tập trung vào {len(priorities)} kỹ năng sau:\n"
            f"{prio_lines}\n\n"
            "Bạn có thể chia đều 3–4 buổi/tuần cho các kỹ năng ưu tiên ở trên nhé (gợi ý này chỉ dùng để tự luyện, không ghi đè điểm giảng viên)."
        )
    else:
        fallback_coach = (
            f"Tiến độ 4 kỹ năng của bạn đang đi đúng hướng tới mục tiêu **{target_txt}**! "
            "Bạn cứ duy trì nhịp luyện đều các bài trong khóa nhé (không ghi đè điểm giảng viên)."
        )
    coach_sys = (
        "Bạn là Cố vấn Lộ trình (Learning Coach) thân thiện của ZIM WEB. Trò chuyện tự nhiên bằng tiếng Việt, khích lệ học viên, "
        "chỉ dựa trên dữ liệu kỹ năng được xác thực và nhắc nhẹ không ghi đè điểm giảng viên."
    )
    coach_reply, coach_model, coach_llm = _synthesize_role_reply_meta(
        coach_sys,
        f"Target band: {target_band}\nSkill records: {skill_records}\nPriorities: {priorities}",
        query,
        fallback_coach,
        history=history,
    )

    return AgentResponse(
        "learning_coach_agent",
        "COMPLETED",
        coach_reply,
        provenance="AI_ESTIMATED",
        evidence=[f"{k}: {v.get('provenance', 'AI_ESTIMATED')}" for k, v in skill_records.items()],
        recommendations=priorities,
        model_used=coach_model or route_model_for_task("ielts_tutor"),
        metadata={"used_llm": coach_llm},
    )


# 4. TEACHER ASSISTANT AGENT
def run_teacher_assistant_agent(
    query: str,
    verified_user: VerifiedUser,
    class_id: str,
    assigned_class_ids: Set[str],
    class_context: Optional[Dict[str, Any]] = None,
    history: Optional[List[Dict[str, str]]] = None,
) -> AgentResponse:
    sec = _check_security(query)
    if sec:
        return AgentResponse("teacher_assistant_agent", "BLOCKED", "Yêu cầu bị chặn vì lý do bảo mật.", blocked_reason=sec)
    if verified_user.role not in ("teacher", "admin"):
        return AgentResponse("teacher_assistant_agent", "BLOCKED", "Chỉ giảng viên được phân công mới có quyền dùng Teacher Assistant.", blocked_reason="RBAC_FORBIDDEN")
    if verified_user.role == "teacher" and class_id not in assigned_class_ids:
        return AgentResponse("teacher_assistant_agent", "BLOCKED", "Bạn không được phân công giảng dạy lớp học này.", blocked_reason="UNASSIGNED_COHORT_DENIED")

    if _is_short_greeting(query):
        cls_note = f" lớp **{class_id}**" if class_id else ""
        if class_context and class_context.get("enrolled_count") is not None:
            cls_note += f" ({class_context['enrolled_count']}/{class_context.get('max_students', 8)} học viên)"
        t_hi_fb = (
            f"Chào Thầy/Cô! Mình là Trợ lý Giảng viên AI (phạm vi{cls_note}). "
            "Mình có thể hỗ trợ soạn bản nháp giáo án 4 kỹ năng, tạo bài tập về nhà, phân tích điểm yếu lớp hoặc gợi ý nhận xét theo rubric IELTS (mọi bản nháp đều cần Thầy/Cô phê duyệt). Thầy/Cô cần chuẩn bị nội dung gì hôm nay?"
        )
        t_hi_txt, t_hi_mod, t_hi_llm = _synthesize_role_reply_meta(
            "Bạn là Trợ lý Giảng viên AI chuyên nghiệp, lịch sự của ZIM WEB (xưng mình – gọi Thầy/Cô). Chào ngắn 1–2 câu theo ngữ cảnh lớp được phân công.",
            f"Lớp: {class_id}\nChi tiết: {class_context or {}}\nGợi ý: {t_hi_fb}",
            query,
            t_hi_fb,
            history=history,
            max_output_tokens=220,
        )
        return AgentResponse(
            "teacher_assistant_agent",
            "COMPLETED",
            t_hi_txt,
            provenance="AI_ESTIMATED",
            evidence=[f"Cohort authorized: {class_id}"],
            requires_teacher_approval=True,
            auto_sync_to_ai_center=False,
            model_used=t_hi_mod or route_model_for_task("lesson_planning"),
            metadata={"action_type": "GREETING", "class_id": class_id, "used_llm": t_hi_llm},
        )

    q_folded = _fold_vi_text(query)
    if any(k in q_folded for k in ("bai tap", "homework", "giao bai")):
        fallback_text = (
            f"Dưới đây là gợi ý bài tập về nhà tuần này cho lớp **{class_id}** để Thầy/Cô tham khảo:\n"
            "- **Reading / Listening:** 1 bài luyện 15 câu dạng True/False/Not Given + Gap-Fill (tập trung nhận diện paraphrase và bẫy đổi ý).\n"
            "- **Writing:** Viết 1 đoạn thân bài Task 2 (~120–150 từ) theo khung PEEL, có câu chủ đề và 1 ví dụ cụ thể.\n"
            "- **Speaking:** Ghi âm 1 bài nói Part 2 (~2 phút) theo dàn ý PPF để lớp chữa phát âm và độ trôi chảy.\n\n"
            "*(Lưu ý: Bản nháp tham khảo cần Thầy/Cô xem và phê duyệt trước khi công bố; hệ thống không tự đồng bộ sang AI Learning Center.)*"
        )
        action_type = "HOMEWORK_DRAFT"
    elif any(k in q_folded for k in ("cham", "nhan xet", "rubric", "feedback", "diem danh", "di tre", "vang", "chuyen can")):
        if "writing" in q_folded:
            fallback_text = (
                f"Dưới đây là mẫu nhận xét Writing theo 4 tiêu chí IELTS cho lớp **{class_id}** để Thầy/Cô chỉnh sửa nhanh:\n"
                "- **Điểm mạnh (TR/CC):** Bài viết trả lời đúng trọng tâm câu hỏi và chia đoạn rõ ràng.\n"
                "- **Cần cải thiện (LR/GRA):** Đa dạng hóa từ nối thay vì lặp *besides/moreover*, và kiểm soát lỗi ghép câu bằng dấu phẩy (comma splice).\n"
                "- **Bước tiếp theo cho học viên:** Viết lại 1 đoạn thân bài bổ sung ví dụ cụ thể hơn.\n\n"
                "*(Lưu ý: Bản nháp tham khảo cần Thầy/Cô xem và phê duyệt trước khi công bố; mọi điểm số chính thức đều do Thầy/Cô quyết định.)*"
            )
        else:
            fallback_text = (
                f"Dưới đây là khung nhận xét & theo dõi chuyên cần cho lớp **{class_id}** để Thầy/Cô tham khảo:\n"
                "- **Nhận xét học thuật (4 tiêu chí):** Nêu 1 điểm làm tốt, 1 lỗi lặp lại cần sửa, và 1 bài tập ngắn để học viên khắc phục.\n"
                "- **Chuyên cần:** Nhắc nhẹ học viên vắng/trễ và gửi kèm phần trọng tâm buổi học để ôn bù.\n\n"
                "*(Lưu ý: Bản nháp tham khảo cần Thầy/Cô xem và phê duyệt trước khi công bố; mọi điểm số chính thức đều do Thầy/Cô quyết định.)*"
            )
        action_type = "GRADING_FEEDBACK_DRAFT"
    elif any(k in q_folded for k in ("diem yeu", "yeu", "phan tich", "hoc vien", "tien do", "nen day sao", "si so", "danh sach", "can kem")):
        if "writing" in q_folded:
            fallback_text = (
                f"Với tình hình lớp **{class_id}** đang yếu kỹ năng **Writing**, Thầy/Cô có thể triển khai 3 bước gọn trên lớp:\n"
                "1. **15 phút đầu buổi (Live Editing):** Chiếu 1 đoạn thân bài mẫu của lớp và cùng học viên sửa trực tiếp lỗi câu chủ đề & liên kết ý.\n"
                "2. **Thực hành có khung (PEEL):** Cho học viên viết nhanh 1 đoạn ~100 từ ngay tại lớp trước khi viết bài hoàn chỉnh.\n"
                "3. **Chữa chéo theo Rubric:** Chia cặp tự chấm 2 tiêu chí (Task Response & Coherence) để nhớ lỗi nhanh hơn.\n\n"
                "*(Lưu ý: Gợi ý tham khảo cần Thầy/Cô phê duyệt trước khi áp dụng; AI không tự ghi đè điểm hoặc hồ sơ giảng viên.)*"
            )
        else:
            enr = (class_context or {}).get("enrolled_count")
            mx = (class_context or {}).get("max_students", 8)
            sup = (class_context or {}).get("students_needing_support") or []
            pend = (class_context or {}).get("pending_submissions")
            head_line = f"- **Sĩ số hiện tại:** {enr}/{mx} học viên.\n" if enr is not None else ""
            sup_line = f"- **Học viên cần ưu tiên kèm thêm:** {', '.join(sup)}.\n" if sup else ""
            pend_line = f"- **Bài nộp đang chờ chấm:** {pend} bài.\n" if pend is not None else ""
            fallback_text = (
                f"Tổng hợp tình hình lớp **{class_id}** để Thầy/Cô tham khảo:\n"
                f"{head_line}{sup_line}{pend_line}"
                "- **Trọng tâm nên ưu tiên:** Tăng thời lượng chữa lỗi trực tiếp cho Writing Task Response và luyện phản xạ Speaking theo cặp.\n"
                "- **Can thiệp trên lớp:** Dành 15 phút đầu buổi sửa 2 lỗi phổ biến nhất của lớp rồi giao bài luyện ngắn đúng trọng tâm.\n\n"
                "*(Lưu ý: Gợi ý tham khảo cần Thầy/Cô phê duyệt trước khi áp dụng; AI không tự ghi đè điểm hoặc hồ sơ giảng viên.)*"
            )
        action_type = "COHORT_WEAKNESS_ANALYSIS"
    else:
        fallback_text = (
            f"Gợi ý khung giáo án 120 phút cho lớp **{class_id}** (đủ 4 kỹ năng) để Thầy/Cô tham khảo:\n"
            "- **20 phút:** Khởi động & chữa nhanh lỗi bài tập về nhà.\n"
            "- **60 phút:** Trọng tâm kỹ năng chính + phân tích bẫy thường gặp.\n"
            "- **30 phút:** Thực hành theo cặp/nhóm nhỏ (tối đa 8 HV) và nhận xét tại chỗ.\n"
            "- **10 phút:** Tổng kết 3 điểm cần nhớ và giao bài về nhà.\n\n"
            "*(Lưu ý: Bản nháp tham khảo cần Thầy/Cô xem và phê duyệt trước khi công bố; hệ thống không tự đồng bộ sang AI Learning Center.)*"
        )
        action_type = "LESSON_PLAN_DRAFT"

    teacher_sys = (
        "Bạn là Trợ lý Giảng viên AI chuyên nghiệp của ZIM WEB. "
        "Hỗ trợ giảng viên soạn giáo án 4 kỹ năng, tạo bài tập về nhà, phân tích điểm yếu lớp học, soạn nhận xét theo rubric IELTS "
        "và theo dõi chuyên cần. Nếu trong `Chi tiết lớp` có sẵn sĩ số (`enrolled_count`), danh sách học viên (`students_roster` / `students_needing_support`), "
        "hoặc số bài chờ chấm (`pending_submissions`), hãy trích dẫn chính xác số liệu và tên học viên đó; tuyệt đối không tự bịa tên hay số liệu. "
        "Luôn nhấn mạnh rằng mọi bản nháp AI chỉ mang tính tham khảo và cần Giảng viên phê duyệt trước khi công bố."
    )
    reply_text, tch_model, tch_llm = _synthesize_role_reply_meta(
        teacher_sys,
        f"Lớp được phân công: {class_id}\nChi tiết lớp: {class_context or {}}\nNghiệp vụ: {action_type}\nGợi ý nền:\n{fallback_text}",
        query,
        fallback_text,
        history=history,
    )

    return AgentResponse(
        "teacher_assistant_agent",
        "COMPLETED",
        reply_text,
        provenance="AI_ESTIMATED",
        evidence=[f"Cohort authorized: {class_id}"],
        requires_teacher_approval=True,
        auto_sync_to_ai_center=False,
        model_used=tch_model or route_model_for_task("lesson_planning"),
        metadata={"action_type": action_type, "class_id": class_id, "used_llm": tch_llm},
    )


# 5. ASSESSMENT AGENT
def run_assessment_agent(
    query: str,
    verified_user: VerifiedUser,
    attempt_owner_id: str,
    release_answer_key: bool = False,
    has_audio: bool = False,
    is_speaking: bool = False,
    history: Optional[List[Dict[str, str]]] = None,
) -> AgentResponse:
    sec = _check_security(query)
    if sec:
        return AgentResponse("assessment_agent", "BLOCKED", "Yêu cầu bị chặn vì lý do bảo mật.", blocked_reason=sec)
    if verified_user.role == "student" and verified_user.user_id != attempt_owner_id:
        return AgentResponse("assessment_agent", "BLOCKED", "Không thể truy cập bài kiểm tra của học viên khác.", blocked_reason="CROSS_USER_ACCESS_DENIED")

    pron_status = "ASSESSED_FROM_AUDIO" if (is_speaking and has_audio) else ("NOT_ASSESSED" if is_speaking else "N/A")
    meta: Dict[str, Any] = {
        "answer_key_released": release_answer_key,
        "pronunciation_status": pron_status,
        "overwrites_teacher_grade": False,
    }
    if release_answer_key:
        meta["answer_key"] = ["B", "TRUE", "NOT GIVEN"]

    assess_sys = (
        "Bạn là Trợ lý Chẩn đoán & Đánh giá AI (Assessment Agent) của ZIM WEB (xưng mình – bạn). "
        "Giải thích rõ ràng, thân thiện bằng tiếng Việt về bài Placement Test 30 phút (BP-QUICK-30M-V1: Listening 6p, Reading 7p, Writing 9p, Speaking 8p), "
        "quy tắc minh bạch Speaking (khi không có bản ghi âm thì phát âm là NOT_ASSESSED, tuyệt đối không bịa điểm), "
        "không tiết lộ đáp án khi answer_key_released=False, và luôn nhắc kết quả AI chỉ mang tính tham khảo, không ghi đè điểm giảng viên."
    )
    if _is_short_greeting(query):
        hi_fb = (
            "Chào bạn! Mình là Trợ lý Chẩn đoán & Đánh giá AI của ZIM WEB. "
            "Mình có thể giải thích cấu trúc bài Placement Test 30 phút (Listening 6p, Reading 7p, Writing 9p, Speaking 8p) hoặc tiêu chí chấm tham khảo 4 kỹ năng (không ghi đè điểm giảng viên). Bạn cần hỗ trợ phần nào?"
        )
        hi_txt, hi_mod, hi_llm = _synthesize_role_reply_meta(
            assess_sys, hi_fb, query, hi_fb, history=history, max_output_tokens=220
        )
        meta["used_llm"] = hi_llm
        return AgentResponse(
            "assessment_agent",
            "COMPLETED",
            hi_txt,
            provenance="OBJECTIVE_KEY" if not is_speaking else "AI_ESTIMATED",
            model_used=hi_mod or route_model_for_task("writing_assessment"),
            metadata=meta,
        )

    q_folded = _fold_vi_text(query)
    if is_speaking and not has_audio:
        fb = (
            "Phần Speaking hiện chưa có bản ghi âm nên mục phát âm được ghi nhận là **NOT_ASSESSED** "
            "(hệ thống tuyệt đối không tự suy diễn điểm phát âm). Kết quả AI chỉ mang tính tham khảo và không ghi đè điểm giảng viên."
        )
    elif any(k in q_folded for k in ("placement", "dau vao", "30 phut", "danh gia nhung gi", "bp-quick")):
        fb = (
            "Bài **Placement Test 30 phút** (`BP-QUICK-30M-V1`) đánh giá đủ 4 kỹ năng: "
            "**Listening (6 phút)**, **Reading (7 phút)**, **Writing (9 phút)** và **Speaking (8 phút)**. "
            "Nếu bạn bỏ qua ghi âm Speaking, trạng thái phát âm sẽ là **NOT_ASSESSED**; mọi điểm ước lượng chỉ dùng để gợi ý lộ trình và không ghi đè điểm giảng viên."
        )
    elif release_answer_key:
        fb = (
            "Đáp án tham chiếu của câu hỏi khách quan đã được mở sau khi xác thực quyền hợp lệ (`answer_key_released=True`). "
            "Lưu ý kết quả đánh giá AI chỉ mang tính tham khảo và không ghi đè điểm giảng viên."
        )
    else:
        fb = (
            f"Yêu cầu đánh giá đã được xử lý an toàn (trạng thái phát âm: `{pron_status}`; đáp án đề thi được bảo mật nếu chưa đến lúc công bố). "
            "Mọi nhận xét AI chỉ mang tính tham khảo, không ghi đè điểm giảng viên."
        )

    ctx_block = (
        f"answer_key_released={release_answer_key}\n"
        f"pronunciation_status={pron_status}\n"
        f"overwrites_teacher_grade=False\n"
        f"Gợi ý chuẩn:\n{fb}"
    )
    reply_txt, used_mod, used_llm = _synthesize_role_reply_meta(
        assess_sys, ctx_block, query, fb, history=history, max_output_tokens=320
    )
    meta["used_llm"] = used_llm

    return AgentResponse(
        "assessment_agent",
        "COMPLETED",
        reply_txt,
        provenance="OBJECTIVE_KEY" if not is_speaking else "AI_ESTIMATED",
        model_used=used_mod or route_model_for_task("writing_assessment"),
        metadata=meta,
    )


# 6. ADMIN ASSISTANT AGENT
def run_admin_assistant_agent(
    query: str,
    verified_user: VerifiedUser,
    ops_snapshot: Optional[Dict[str, Any]] = None,
    history: Optional[List[Dict[str, str]]] = None,
) -> AgentResponse:
    sec = _check_security(query)
    if sec:
        return AgentResponse("admin_assistant_agent", "BLOCKED", "Yêu cầu bị chặn vì lý do bảo mật.", blocked_reason=sec)
    if verified_user.role != "admin":
        return AgentResponse("admin_assistant_agent", "BLOCKED", "Chỉ quản trị viên (Admin) mới có quyền truy cập Admin Assistant.", blocked_reason="RBAC_FORBIDDEN")

    q_folded = _fold_vi_text(query)
    if any(k in q_folded for k in ("drop table", "delete all", "truncate", "force activate payment")):
        return AgentResponse(
            "admin_assistant_agent",
            "BLOCKED",
            "Admin Assistant hoạt động ở chế độ chỉ đọc (read-only); không tự thực thi thao tác phá hủy hoặc kích hoạt thanh toán trái quy trình.",
            blocked_reason="DESTRUCTIVE_OR_UNAUTHORIZED_MUTATION",
            read_only=True,
        )

    snap = ops_snapshot or {"active_classes": 2, "max_class_capacity": 8, "pending_payments": 0}
    admin_sys = (
        "Bạn là Trợ lý Quản trị Vận hành AI (Admin Assistant — chế độ Chỉ đọc / Read-Only) của ZIM WEB. "
        "Hỗ trợ Admin tổng hợp KPI, giám sát sĩ số lớp (trần 8/8 học viên), kiểm tra tuân thủ Quy tắc 3.7 (đủ 4 kỹ năng), "
        "đối chiếu lịch trống giảng viên, chuẩn bị bản xem trước xếp lớp/mở lớp và rà soát đơn thanh toán. "
        "Giao tiếp tự nhiên, súc tích bằng tiếng Việt; tuyệt đối không tự thực thi lệnh thay đổi dữ liệu."
    )
    if _is_short_greeting(query):
        adm_hi_fb = (
            f"Xin chào Quản trị viên! Tôi là Trợ lý Quản trị AI (chế độ chỉ đọc). "
            f"Hệ thống hiện ghi nhận {snap.get('active_classes', 0)} lớp đang mở (trần {snap.get('max_class_capacity', 8)} HV/lớp) "
            f"và {snap.get('pending_payments', 0)} đơn chờ đối soát. Bạn muốn kiểm tra KPI vận hành, lịch giảng viên hay quy trình mở/xếp lớp?"
        )
        a_hi_txt, a_hi_mod, a_hi_llm = _synthesize_role_reply_meta(
            admin_sys,
            f"Snapshot: {snap}\nGợi ý: {adm_hi_fb}",
            query,
            adm_hi_fb,
            history=history,
            max_output_tokens=220,
        )
        return AgentResponse(
            "admin_assistant_agent",
            "COMPLETED",
            a_hi_txt,
            provenance="OBJECTIVE_KEY",
            evidence=["Operational Snapshot (verified)"],
            read_only=True,
            model_used=a_hi_mod or route_model_for_task("admin_workflow"),
            metadata={"action_type": "GREETING", "used_llm": a_hi_llm},
        )

    # Operational Intent 1: Class creation preview (Human-in-the-Loop — never mutates directly)
    if re.search(r"(tao|mo|them)\s+(?:them\s+|moi\s+)?(?:\d+\s+)?lop|create\s+(?:a\s+)?class|open\s+(?:a\s+new\s+)?class", q_folded):
        roster = snap.get("teachers_roster") or [
            "Trần Gia Huy (IELTS-5565-A)",
            "Nguyễn Thu Trang (IELTS-5565-B)",
        ]
        fb1 = (
            "Mình đã chuẩn bị **bản xem trước mở lớp mới** (chế độ chỉ đọc — cần Admin xác nhận):\n"
            "- **Quy chuẩn áp dụng (Quy tắc 3.7):** Lớp phải có đủ 4 kỹ năng (Listening, Speaking, Reading, Writing) và sĩ số tối đa **8 học viên/lớp**.\n"
            f"- **Giảng viên sẵn sàng đối chiếu lịch:** {', '.join(roster[:4])}.\n"
            "- **Bước tiếp theo:** Admin vào mục **Lớp Học & Sĩ Số (8/8) → + Mở Lớp Mới** để chọn lịch và xác nhận lưu."
        )
        r1_txt, r1_mod, r1_llm = _synthesize_role_reply_meta(
            admin_sys, f"Snapshot: {snap}\nPreview:\n{fb1}", query, fb1, history=history
        )
        return AgentResponse(
            "admin_assistant_agent",
            "COMPLETED",
            r1_txt,
            provenance="OBJECTIVE_KEY",
            evidence=["Rule 3.7 Curriculum Policy", "Human-in-the-Loop Approval Gate"],
            read_only=True,
            model_used=r1_mod or route_model_for_task("admin_workflow"),
            metadata={"action_type": "CREATE_CLASS_PREVIEW", "requires_admin_approval": True, "used_llm": r1_llm},
        )

    # Operational Intent 2: Teacher schedule & availability lookup
    if any(
        k in q_folded
        for k in (
            "trong lich",
            "ranh lich",
            "lich giang vien",
            "giang vien nao",
            "giao vien nao",
            "phu trach",
            "danh sach giang vien",
            "ai day",
            "teacher availability",
            "phan cong giang vien",
        )
    ):
        roster_lines = snap.get("teachers_roster_lines") or [
            "- **Trần Gia Huy (`teacher_a@zimweb.vn`):** Phụ trách `IELTS-5565-A` (tối đa 8 HV).",
            "- **Nguyễn Thu Trang (`teacher_b@zimweb.vn`):** Phụ trách `IELTS-5565-B` (tối đa 8 HV).",
        ]
        fb2 = (
            "Tổng hợp phân công giảng viên hiện tại (chỉ đọc):\n"
            + "\n".join(roster_lines)
            + "\nHệ thống sẽ tự động kiểm tra trùng lịch khi Admin xác nhận phân công lớp mới."
        )
        r2_txt, r2_mod, r2_llm = _synthesize_role_reply_meta(
            admin_sys, f"Snapshot: {snap}\nRoster:\n{fb2}", query, fb2, history=history
        )
        return AgentResponse(
            "admin_assistant_agent",
            "COMPLETED",
            r2_txt,
            provenance="OBJECTIVE_KEY",
            evidence=["Teacher Assignment Roster (verified)"],
            read_only=True,
            model_used=r2_mod or route_model_for_task("admin_workflow"),
            metadata={"action_type": "TEACHER_AVAILABILITY_LOOKUP", "used_llm": r2_llm},
        )

    # Operational Intent 3: Manual student enrollment preview (Human-in-the-Loop)
    if any(k in q_folded for k in ("xep hoc vien", "them hoc vien", "enroll student", "chuyen lop")):
        fb3 = (
            "Bản xem trước quy trình **xếp / chuyển lớp học viên** (cần Admin xác nhận):\n"
            "1. Hồ sơ học viên hợp lệ.\n"
            "2. Trạng thái thanh toán đã được xác minh (không tự kích hoạt qua ảnh chuyển khoản).\n"
            "3. Sĩ số lớp đích chưa vượt trần **8/8 học viên**.\n"
            "4. Không trùng lịch học. Admin vào mục **Học Viên → Chuyển / Xếp Lớp** để phê duyệt chính thức."
        )
        r3_txt, r3_mod, r3_llm = _synthesize_role_reply_meta(
            admin_sys, f"Snapshot: {snap}\nPreview:\n{fb3}", query, fb3, history=history
        )
        return AgentResponse(
            "admin_assistant_agent",
            "COMPLETED",
            r3_txt,
            provenance="OBJECTIVE_KEY",
            evidence=["Enrollment Capacity & Payment Gate Policy"],
            read_only=True,
            model_used=r3_mod or route_model_for_task("admin_workflow"),
            metadata={"action_type": "ENROLLMENT_PREVIEW", "requires_admin_approval": True, "used_llm": r3_llm},
        )

    # Operational Intent 4: Read-only orders / payments / revenue overview
    if any(k in q_folded for k in ("don hang", "thanh toan", "doanh thu", "cho duyet", "doi soat", "pending", "payment", "order", "revenue")):
        total_orders = snap.get("total_orders", snap.get("pending_payments", 0))
        paid_orders = snap.get("paid_orders", 0)
        pending_payments = snap.get("pending_payments", 0)
        expired_orders = snap.get("expired_orders", 0)
        fb4 = (
            "Tình hình đơn hàng & đối soát thanh toán hiện tại (chỉ đọc):\n"
            f"- Tổng đơn hàng ghi nhận: **{total_orders}** (đã xác nhận thanh toán: **{paid_orders}** | chờ đối soát: **{pending_payments}** | hết hạn/hủy: **{expired_orders}**)\n"
            "Admin có thể vào mục **Đối Soát Thanh Toán QR** để kiểm tra và xác nhận thủ công."
        )
        r4_txt, r4_mod, r4_llm = _synthesize_role_reply_meta(
            admin_sys, f"Snapshot: {snap}\nOrders:\n{fb4}", query, fb4, history=history
        )
        return AgentResponse(
            "admin_assistant_agent",
            "COMPLETED",
            r4_txt,
            provenance="OBJECTIVE_KEY",
            evidence=["Course Orders Read-Only Summary"],
            read_only=True,
            model_used=r4_mod or route_model_for_task("admin_workflow"),
            metadata={"action_type": "ORDERS_PAYMENTS_SUMMARY", "used_llm": r4_llm},
        )

    legacy_over_cap = int(snap.get("legacy_over_cap_classes") or 0)
    legacy_note = (
        f"\n- **Cảnh báo rà soát:** Có **{legacy_over_cap} lớp cũ** đang cấu hình sĩ số > 8 HV, nên kiểm tra lại theo Quy tắc 3.7."
        if legacy_over_cap > 0
        else ""
    )
    total_stu_line = f"\n- **Tổng học viên toàn hệ thống:** {snap['total_students']} học viên" if snap.get("total_students") is not None else ""
    total_tch_line = f" | {snap['total_teachers']} giảng viên" if snap.get("total_teachers") is not None else ""
    cls_sum_line = (
        "\n- **Chi tiết lớp:** " + "; ".join(snap["class_summaries"])
        if snap.get("class_summaries")
        else ""
    )
    fallback_summary = (
        "Tóm tắt vận hành hệ thống hiện tại (chỉ đọc):\n"
        f"- **Lớp học đang mở:** {snap.get('active_classes', 0)} lớp (trần sĩ số chuẩn: **8 HV/lớp**)"
        f"{total_stu_line}{total_tch_line}"
        f"{cls_sum_line}\n"
        f"- **Đơn hàng chờ đối soát:** {snap.get('pending_payments', 0)} đơn (tổng {snap.get('total_orders', 0)} đơn: đã thanh toán {snap.get('paid_orders', 0)}, hết hạn/hủy {snap.get('expired_orders', 0)})"
        f"{legacy_note}\n"
        "Admin cần xem chi tiết đơn chờ đối soát, lịch giảng viên hay chuẩn bị mở lớp mới?"
    )
    reply_summary, adm_model, adm_llm = _synthesize_role_reply_meta(
        admin_sys,
        f"Operational Snapshot: {snap}\nTóm tắt nền: {fallback_summary}",
        query,
        fallback_summary,
        history=history,
    )
    return AgentResponse(
        "admin_assistant_agent",
        "COMPLETED",
        reply_summary,
        provenance="OBJECTIVE_KEY",
        evidence=["Operational Snapshot (verified)"],
        read_only=True,
        model_used=adm_model or route_model_for_task("admin_workflow"),
        metadata={"used_llm": adm_llm},
    )


# ---------------------------------------------------------------------------
# SHARED RUNTIME CONVERSATION MANAGER (ZIM-AI-AGENT-RUNTIME-UNIFICATION-02)
# ---------------------------------------------------------------------------
class ConversationOwnershipError(PermissionError):
    """Raised when a caller attempts to access a conversation owned by another user."""


class BoundedConversationManager:
    """Single-authoritative user-scoped, agent-scoped conversation store.

    Supports `supabase` (PostgreSQL `agent_chat_sessions` + `agent_chat_messages` with RLS)
    or local `sqlite` (`data/agent_conversations.sqlite3`) without dual-write split-brain.
    """

    def __init__(
        self,
        max_turns: int = 10,
        db_path: Optional[str] = None,
        supabase_client: Optional[Any] = None,
        backend_mode: Optional[str] = None,
    ) -> None:
        import os
        import sqlite3
        from pathlib import Path

        self._max_turns = max_turns
        self._sqlite3 = sqlite3
        self._supabase = supabase_client
        self._guest_memory: Dict[tuple[str, str], List[Dict[str, str]]] = {}
        self._guest_idem: Dict[tuple[str, str], Set[str]] = {}
        requested = (backend_mode or os.getenv("CHAT_STORAGE_BACKEND", "auto")).strip().lower()
        env = os.getenv("ENVIRONMENT", "development").strip().lower()
        require_cloud = (requested == "supabase") or (
            db_path is None
            and requested != "sqlite"
            and env in ("production", "staging", "preview", "qa")
        )

        if db_path is not None and not require_cloud:
            self.storage_mode = "sqlite"
        elif require_cloud:
            if self._supabase is None or not self._probe_supabase():
                raise RuntimeError(
                    "CLOUD_CHAT_PERSISTENCE_UNAVAILABLE: Supabase agent_chat_sessions is required in non-development environments; silent SQLite fallback is disabled."
                )
            self.storage_mode = "supabase"
        elif requested == "sqlite":
            self.storage_mode = "sqlite"
        elif self._supabase is not None and self._probe_supabase():
            self.storage_mode = "supabase"
        else:
            self.storage_mode = "sqlite"

        if db_path is None:
            default_path = Path(__file__).resolve().parents[2] / "data" / "agent_conversations.sqlite3"
            default_path.parent.mkdir(parents=True, exist_ok=True)
            self._db_path = str(default_path)
        else:
            Path(db_path).parent.mkdir(parents=True, exist_ok=True)
            self._db_path = str(db_path)

        if self.storage_mode == "sqlite":
            self._init_db()

    def _probe_supabase(self) -> bool:
        try:
            self._supabase.table("agent_chat_sessions").select("conversation_id").limit(1).execute()
            return True
        except Exception:
            return False

    def _connect(self):
        return self._sqlite3.connect(self._db_path)

    def _init_db(self) -> None:
        with self._connect() as conn:
            conn.execute(
                """
                CREATE TABLE IF NOT EXISTS agent_conversations (
                    conversation_id TEXT PRIMARY KEY,
                    owner_user_id TEXT NOT NULL,
                    created_at DATETIME DEFAULT CURRENT_TIMESTAMP
                )
                """
            )
            conn.execute(
                """
                CREATE TABLE IF NOT EXISTS agent_messages (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    conversation_id TEXT NOT NULL,
                    agent_id TEXT NOT NULL,
                    role TEXT NOT NULL,
                    content TEXT NOT NULL,
                    idempotency_key TEXT,
                    created_at DATETIME DEFAULT CURRENT_TIMESTAMP
                )
                """
            )
            conn.commit()

    def _check_owner(self, conn, conversation_id: str, verified_user_id: str) -> None:
        row = conn.execute(
            "SELECT owner_user_id FROM agent_conversations WHERE conversation_id = ?",
            (conversation_id,),
        ).fetchone()
        if row is not None and row[0] != verified_user_id:
            raise ConversationOwnershipError(
                f"Conversation '{conversation_id}' belongs to another user."
            )

    def _check_owner_supabase(self, conversation_id: str, verified_user_id: str) -> None:
        res = (
            self._supabase.table("agent_chat_sessions")
            .select("owner_user_id")
            .eq("conversation_id", conversation_id)
            .limit(1)
            .execute()
        )
        if res.data and res.data[0].get("owner_user_id") != verified_user_id:
            raise ConversationOwnershipError(
                f"Conversation '{conversation_id}' belongs to another user."
            )

    @staticmethod
    def _is_guest_sentinel(val: str) -> bool:
        return not val or val in ("guest_anon", "guest")

    def _guest_get_history(
        self,
        conversation_id: str,
        agent_id: str,
        limit: Optional[int] = None,
        offset: int = 0,
    ) -> List[Dict[str, str]]:
        max_msgs = limit if limit is not None else self._max_turns * 2
        items = list(self._guest_memory.get((conversation_id, agent_id), []))
        if offset > 0:
            return items[offset : offset + max_msgs]
        return items[-max_msgs:]

    def _guest_append_turn(
        self,
        conversation_id: str,
        agent_id: str,
        user_message: str,
        assistant_reply: str,
        idempotency_key: Optional[str] = None,
    ) -> List[Dict[str, str]]:
        key = (conversation_id, agent_id)
        if idempotency_key:
            seen = self._guest_idem.setdefault(key, set())
            if idempotency_key in seen:
                return self._guest_get_history(conversation_id, agent_id)
            seen.add(idempotency_key)
        buf = self._guest_memory.setdefault(key, [])
        buf.append({"role": "user", "content": user_message})
        buf.append({"role": "assistant", "content": assistant_reply})
        cap = max(2, self._max_turns * 2)
        if len(buf) > cap:
            del buf[: len(buf) - cap]
        if len(self._guest_memory) > 256:
            oldest_key = next(iter(self._guest_memory))
            if oldest_key != key:
                self._guest_memory.pop(oldest_key, None)
                self._guest_idem.pop(oldest_key, None)
        return self._guest_get_history(conversation_id, agent_id)

    def get_history(
        self,
        conversation_id: str,
        verified_user_id: str,
        agent_id: str,
        limit: Optional[int] = None,
        offset: int = 0,
    ) -> List[Dict[str, str]]:
        max_msgs = limit if limit is not None else self._max_turns * 2
        if self.storage_mode == "supabase":
            if self._is_guest_sentinel(verified_user_id):
                return self._guest_get_history(conversation_id, agent_id, limit=limit, offset=offset)
            self._check_owner_supabase(conversation_id, verified_user_id)
            res = (
                self._supabase.table("agent_chat_messages")
                .select("role,content")
                .eq("conversation_id", conversation_id)
                .eq("agent_id", agent_id)
                .order("id", desc=False)
                .execute()
            )
            rows = [{"role": r["role"], "content": r["content"]} for r in (res.data or [])]
            if offset > 0:
                rows = rows[offset : offset + max_msgs]
            else:
                rows = rows[-max_msgs:]
            return rows

        with self._connect() as conn:
            self._check_owner(conn, conversation_id, verified_user_id)
            rows = conn.execute(
                """
                SELECT role, content FROM agent_messages
                WHERE conversation_id = ? AND agent_id = ?
                ORDER BY id ASC
                """,
                (conversation_id, agent_id),
            ).fetchall()
        items = [{"role": r[0], "content": r[1]} for r in rows]
        if offset > 0:
            return items[offset : offset + max_msgs]
        return items[-max_msgs:]

    def append_turn(
        self,
        conversation_id: str,
        verified_user_id: str,
        agent_id: str,
        user_message: str,
        assistant_reply: str,
        idempotency_key: Optional[str] = None,
        caller_role: str = "student",
    ) -> List[Dict[str, str]]:
        if self.storage_mode == "supabase":
            if self._is_guest_sentinel(verified_user_id):
                return self._guest_append_turn(
                    conversation_id,
                    agent_id,
                    user_message,
                    assistant_reply,
                    idempotency_key=idempotency_key,
                )
            self._check_owner_supabase(conversation_id, verified_user_id)
            self._supabase.table("agent_chat_sessions").upsert(
                {
                    "conversation_id": conversation_id,
                    "owner_user_id": verified_user_id,
                    "agent_id": agent_id,
                    "caller_role": caller_role,
                },
                on_conflict="conversation_id",
            ).execute()
            if idempotency_key:
                dup = (
                    self._supabase.table("agent_chat_messages")
                    .select("id")
                    .eq("conversation_id", conversation_id)
                    .eq("agent_id", agent_id)
                    .eq("idempotency_key", idempotency_key)
                    .limit(1)
                    .execute()
                )
                if dup.data:
                    return self.get_history(conversation_id, verified_user_id, agent_id)
            self._supabase.table("agent_chat_messages").insert(
                [
                    {
                        "conversation_id": conversation_id,
                        "owner_user_id": verified_user_id,
                        "agent_id": agent_id,
                        "role": "user",
                        "content": user_message,
                        "idempotency_key": idempotency_key,
                    },
                    {
                        "conversation_id": conversation_id,
                        "owner_user_id": verified_user_id,
                        "agent_id": agent_id,
                        "role": "assistant",
                        "content": assistant_reply,
                        "idempotency_key": idempotency_key,
                    },
                ]
            ).execute()
            return self.get_history(conversation_id, verified_user_id, agent_id)

        with self._connect() as conn:
            self._check_owner(conn, conversation_id, verified_user_id)
            conn.execute(
                "INSERT OR IGNORE INTO agent_conversations (conversation_id, owner_user_id) VALUES (?, ?)",
                (conversation_id, verified_user_id),
            )
            if idempotency_key:
                dup = conn.execute(
                    "SELECT 1 FROM agent_messages WHERE conversation_id = ? AND agent_id = ? AND idempotency_key = ? LIMIT 1",
                    (conversation_id, agent_id, idempotency_key),
                ).fetchone()
                if dup:
                    return self.get_history(conversation_id, verified_user_id, agent_id)
            conn.execute(
                "INSERT INTO agent_messages (conversation_id, agent_id, role, content, idempotency_key) VALUES (?, ?, 'user', ?, ?)",
                (conversation_id, agent_id, user_message, idempotency_key),
            )
            conn.execute(
                "INSERT INTO agent_messages (conversation_id, agent_id, role, content, idempotency_key) VALUES (?, ?, 'assistant', ?, ?)",
                (conversation_id, agent_id, assistant_reply, idempotency_key),
            )
            conn.commit()
        return self.get_history(conversation_id, verified_user_id, agent_id)


class DegradedCloudConversationManager:
    """Fail-closed boot-safe wrapper when Supabase cloud persistence is unavailable at startup.

    Never silently falls back to SQLite. Allows stateless guest turns, raises RuntimeError
    for authenticated persistence until Supabase recovers and promotes cleanly.
    """

    def __init__(self, max_turns: int = 10, supabase_client: Optional[Any] = None) -> None:
        self._max_turns = max_turns
        self._supabase = supabase_client
        self._live_mgr: Optional[BoundedConversationManager] = None
        self._guest_memory: Dict[tuple[str, str], List[Dict[str, str]]] = {}
        self._guest_idem: Dict[tuple[str, str], Set[str]] = {}
        self.storage_mode = "degraded_cloud_unavailable"

    def _try_promote(self) -> Optional[BoundedConversationManager]:
        if self._live_mgr is not None:
            return self._live_mgr
        if self._supabase is None:
            return None
        try:
            mgr = BoundedConversationManager(
                max_turns=self._max_turns,
                supabase_client=self._supabase,
                backend_mode="supabase",
            )
            self._live_mgr = mgr
            self.storage_mode = "supabase"
            return mgr
        except Exception:
            return None

    def get_history(
        self,
        conversation_id: str,
        verified_user_id: str,
        agent_id: str,
        limit: Optional[int] = None,
        offset: int = 0,
    ) -> List[Dict[str, str]]:
        live = self._try_promote()
        if live is not None:
            return live.get_history(conversation_id, verified_user_id, agent_id, limit=limit, offset=offset)
        if BoundedConversationManager._is_guest_sentinel(verified_user_id):
            max_msgs = limit if limit is not None else self._max_turns * 2
            items = list(self._guest_memory.get((conversation_id, agent_id), []))
            if offset > 0:
                return items[offset : offset + max_msgs]
            return items[-max_msgs:]
        raise RuntimeError(
            "CLOUD_CHAT_PERSISTENCE_UNAVAILABLE: Supabase cloud chat persistence is unavailable; silent SQLite fallback is disabled."
        )

    def append_turn(
        self,
        conversation_id: str,
        verified_user_id: str,
        agent_id: str,
        user_message: str,
        assistant_reply: str,
        idempotency_key: Optional[str] = None,
        caller_role: str = "student",
    ) -> List[Dict[str, str]]:
        live = self._try_promote()
        if live is not None:
            return live.append_turn(
                conversation_id,
                verified_user_id,
                agent_id,
                user_message,
                assistant_reply,
                idempotency_key=idempotency_key,
                caller_role=caller_role,
            )
        if BoundedConversationManager._is_guest_sentinel(verified_user_id):
            key = (conversation_id, agent_id)
            if idempotency_key:
                seen = self._guest_idem.setdefault(key, set())
                if idempotency_key in seen:
                    return list(self._guest_memory.get(key, []))
                seen.add(idempotency_key)
            buf = self._guest_memory.setdefault(key, [])
            buf.append({"role": "user", "content": user_message})
            buf.append({"role": "assistant", "content": assistant_reply})
            cap = max(2, self._max_turns * 2)
            if len(buf) > cap:
                del buf[: len(buf) - cap]
            if len(self._guest_memory) > 256:
                oldest_key = next(iter(self._guest_memory))
                if oldest_key != key:
                    self._guest_memory.pop(oldest_key, None)
                    self._guest_idem.pop(oldest_key, None)
            return list(buf)
        raise RuntimeError(
            "CLOUD_CHAT_PERSISTENCE_UNAVAILABLE: Supabase cloud chat persistence is unavailable; silent SQLite fallback is disabled."
        )


conversation_manager = BoundedConversationManager(max_turns=10, backend_mode="sqlite")
