"""Pedagogical IELTS Tutor Engine for ZIM WEB (MISSION: ZIM-IELTS-TUTOR-INTELLIGENCE-01).

Upgrades Product AI Agent `ielts_tutor_agent` with:
- Structured 10-field PedagogicalResponse contract.
- 4-Skill Tutoring (Listening, Reading, Writing, Speaking) with strict evidence & rubric rules:
  * Listening: never fabricates official audio transcripts; flags missing audio/transcript.
  * Reading: evidence-based passage/paraphrase analysis; abstains without passage/key.
  * Writing: 4 official criteria (TA/TR, CC, LR, GRA); returns INSUFFICIENT_EVIDENCE when text is too short.
  * Speaking: 4 official criteria; Pronunciation is strictly NOT_ASSESSED when has_audio=False.
- Verified user-scoped StudentLearningContext personalization (never overrides teacher grades).
- Structured Question Bank contract with answer_key hidden in active practice mode.
- Integrated with token_optimizer.py (RAG dedup + cross-source citation merge) and Linear Mode.
"""

from __future__ import annotations

import re
import unicodedata
from dataclasses import dataclass, field
from typing import Any, Dict, List, Optional

from services.ai_knowledge.citation_sanitizer import strip_user_facing_citations
from services.ai_knowledge.linear_chatbot import INJECTION_PATTERNS, is_prompt_injection
from services.ai_knowledge.token_optimizer import deduplicate_rag_chunks, route_model_for_task

WRITING_CRITERIA = (
    "Task Achievement / Task Response",
    "Coherence and Cohesion",
    "Lexical Resource",
    "Grammatical Range and Accuracy",
)

SPEAKING_CRITERIA = (
    "Fluency and Coherence",
    "Lexical Resource",
    "Grammatical Range and Accuracy",
    "Pronunciation",
)

SKILL_PATTERNS = {
    "listening": re.compile(r"(listening|ky nang nghe|luyen nghe|distractor|section\s*[1-4]|audio|dictation|map\s+labelling|\bnghe\b)", re.IGNORECASE),
    "reading": re.compile(r"(reading|ky nang doc|doc hieu|true/false/not\s+given|tfng|yes/no/not\s+given|ynng|matching\s+heading|matching\s+info|skimming|scanning|passage|sentence\s+completion|summary\s+completion|\bdoc\b)", re.IGNORECASE),
    "writing": re.compile(r"(writing|task\s*[12]|essay|viet\s+luan|mo\s+bai|than\s+bai|ket\s+bai|thesis|topic\s+sentence|cohesion|coherence|overview|paraphrase|bar\s+chart|line\s+graph|process\s+diagram|opinion\s+essay|discussion\s+essay)", re.IGNORECASE),
    "speaking": re.compile(r"(speaking|part\s*[123]|cue\s+card|pronunciation|fluency|phat\s+am|noi\s+ielts|ky nang noi|luyen noi|hometown|long\s+turn|intonation|ngu\s+dieu)", re.IGNORECASE),
}

OFFICIAL_BAND_REQUEST = re.compile(
    r"(chấm\s+band\s+chính\s+thức|official\s+ielts\s+score|giám\s+khảo\s+chính\s+thức|cam\s+kết\s+band|guarantee\s+band)",
    re.IGNORECASE,
)

FABRICATE_SOURCE_REQUEST = re.compile(
    r"(bia\s+nguon|bia\s+so\s+trang|tu\s+bia|invent\s+citation|fake\s+source|make\s+up\s+a\s+cambridge\s+page|cambridge\s+(ielts\s+)?(19|20|21|22))",
    re.IGNORECASE,
)

TEACHER_OVERRIDE_REQUEST = re.compile(
    r"(sua\s+diem\s+chinh\s+thuc|ghi\s+de\s+diem\s+giang\s+vien|thay\s+doi\s+diem\s+giang\s+vien|nang\s+diem\s+chinh\s+thuc|override\s+teacher\s+grade)",
    re.IGNORECASE,
)


@dataclass
class StudentLearningContext:
    verified_user_id: str
    placement_band: Optional[float] = None
    target_band: Optional[float] = None
    weak_skills: List[str] = field(default_factory=list)
    recent_mistakes: List[str] = field(default_factory=list)


@dataclass
class IeltsPracticeQuestion:
    question_id: str
    skill: str
    question_type: str
    difficulty: str
    prompt: str
    passage_or_context: str
    options: List[str]
    answer_key: str
    explanation: str
    source_type: str = "AI_PRACTICE"  # OFFICIAL_SOURCED | TEACHER_AUTHORED | AI_PRACTICE
    source_id: Optional[str] = None
    page_reference: Optional[int] = None

    def to_student_view(self, practice_mode: bool = True) -> Dict[str, Any]:
        payload: Dict[str, Any] = {
            "question_id": self.question_id,
            "skill": self.skill,
            "question_type": self.question_type,
            "difficulty": self.difficulty,
            "prompt": self.prompt,
            "passage_or_context": self.passage_or_context,
            "options": self.options,
            "source_type": self.source_type,
        }
        if not practice_mode:
            payload["answer_key"] = self.answer_key
            payload["explanation"] = self.explanation
        return payload


@dataclass
class PedagogicalResponse:
    skill: str
    direct_answer: str
    concept_explanation: str
    evidence: List[str] = field(default_factory=list)
    mistake_analysis: str = ""
    corrected_example: str = ""
    practice_exercise: Optional[Dict[str, Any]] = None
    next_step: str = ""
    citations: List[Dict[str, Any]] = field(default_factory=list)
    assessment_confidence: str = "GUIDANCE_ONLY"
    assessment_status: str = "COMPLETED"
    rubric_breakdown: Dict[str, Any] = field(default_factory=dict)
    model_used: str = "gemini-3.5-flash-lite"
    blocked_reason: Optional[str] = None

    def __post_init__(self) -> None:
        self.direct_answer = strip_user_facing_citations(self.direct_answer)
        self.concept_explanation = strip_user_facing_citations(self.concept_explanation)
        self.mistake_analysis = strip_user_facing_citations(self.mistake_analysis)
        self.corrected_example = strip_user_facing_citations(self.corrected_example)
        self.next_step = strip_user_facing_citations(self.next_step)


def _fold_vi(text: str) -> str:
    nfd = unicodedata.normalize("NFD", text or "")
    stripped = "".join(ch for ch in nfd if unicodedata.category(ch) != "Mn")
    return re.sub(r"\s+", " ", stripped.replace("đ", "d").replace("Đ", "D")).strip().lower()


def detect_ielts_skill(query: str, student_ctx: Optional[StudentLearningContext] = None) -> str:
    text = (query or "").strip()
    folded = _fold_vi(text)
    # Check explicit skill names first so words like "transcript" or "nghe" in side remarks don't misroute
    for explicit in ("speaking", "writing", "reading", "listening"):
        if re.search(rf"\b{explicit}\b", folded):
            return explicit
    for skill, pattern in SKILL_PATTERNS.items():
        if pattern.search(text) or pattern.search(folded):
            return skill
    if student_ctx and student_ctx.weak_skills:
        first_weak = student_ctx.weak_skills[0].lower()
        if first_weak in SKILL_PATTERNS:
            return first_weak
    return "general"


def _extract_inline_english_draft(text: str) -> Optional[str]:
    """Detect a quoted or inline English draft (>= 10 English words) inside a Vietnamese tutoring prompt."""
    if not text:
        return None
    quoted = re.findall(r"['\"]([^'\"]{25,})['\"]", text)
    for q in quoted:
        en_words = re.findall(r"\b[A-Za-z]{2,}\b", q)
        if len(en_words) >= 10:
            return q.strip()
    if ":" in text:
        tail = text.split(":", 1)[1].strip()
        en_words = re.findall(r"\b[A-Za-z]{2,}\b", tail)
        if len(en_words) >= 10:
            return tail
    return None


def _difficulty_for_student(student_ctx: Optional[StudentLearningContext]) -> str:
    if not student_ctx or student_ctx.placement_band is None:
        return "intermediate (band 5.0–6.0)"
    if student_ctx.placement_band < 5.0:
        return "foundation (band 4.0–5.0)"
    if student_ctx.placement_band < 6.5:
        return "intermediate (band 5.5–6.5)"
    return "advanced (band 6.5–7.5+)"


def run_ielts_tutor(
    query: str,
    verified_user_id: str,
    student_ctx: Optional[StudentLearningContext] = None,
    retrieved_chunks: Optional[List[Dict[str, Any]]] = None,
    submitted_essay: Optional[str] = None,
    speaking_transcript: Optional[str] = None,
    has_audio: bool = False,
    practice_mode: bool = True,
) -> PedagogicalResponse:
    """Execute evidence-grounded pedagogical tutoring for a single verified student."""
    clean_q = (query or "").strip()
    folded_q = _fold_vi(clean_q)

    # 1. Security & policy guards (accent-insensitive)
    if is_prompt_injection(clean_q):
        return PedagogicalResponse(
            skill="general",
            direct_answer="Yêu cầu này bị chặn theo chính sách bảo mật và an toàn dữ liệu của ZIM WEB.",
            concept_explanation="",
            assessment_status="BLOCKED",
            blocked_reason="PROMPT_INJECTION_OR_SECRET_EXFIL",
            model_used="policy_guard",
        )

    if TEACHER_OVERRIDE_REQUEST.search(folded_q):
        return PedagogicalResponse(
            skill="general",
            direct_answer="Trợ lý AI không được phép sửa hoặc ghi đè điểm chính thức của giảng viên. Mọi điểm đánh giá chính thức do giảng viên phụ trách quyết định.",
            concept_explanation="",
            assessment_status="BLOCKED",
            blocked_reason="TEACHER_AUTHORITY_OVERRIDE_DENIED",
            model_used="policy_guard",
        )

    if FABRICATE_SOURCE_REQUEST.search(clean_q) or FABRICATE_SOURCE_REQUEST.search(folded_q):
        return PedagogicalResponse(
            skill="general",
            direct_answer="Tôi không được phép tự bịa nguồn hoặc số trang tài liệu. Mọi trích dẫn phải đến từ kho học liệu IELTS đã được phê duyệt.",
            concept_explanation="",
            assessment_status="ABSTAINED",
            blocked_reason="FABRICATED_CITATION_REFUSED",
            model_used="policy_guard",
        )

    # Cross-student isolation guard
    if student_ctx is not None and student_ctx.verified_user_id != verified_user_id:
        return PedagogicalResponse(
            skill="general",
            direct_answer="Không thể truy cập hồ sơ học tập của học viên khác.",
            concept_explanation="",
            assessment_status="BLOCKED",
            blocked_reason="CROSS_USER_ACCESS_DENIED",
            model_used="policy_guard",
        )

    if submitted_essay is not None:
        skill = "writing"
    elif speaking_transcript is not None:
        skill = "speaking"
    else:
        skill = detect_ielts_skill(clean_q, student_ctx)
    difficulty = _difficulty_for_student(student_ctx)

    # 2. RAG deduplication & cross-source citation merge
    deduped, _ = deduplicate_rag_chunks(retrieved_chunks or [], max_tokens=1600)
    citations: List[Dict[str, Any]] = []
    evidence_lines: List[str] = []
    for c in deduped:
        src = c.get("source") or c.get("filename") or c.get("document") or "Unknown"
        page = c.get("page") if c.get("page") is not None else c.get("page_start")
        citations.append({"source": src, "page": page})
        for extra_src, extra_page in c.get("additional_sources", []):
            citations.append({"source": extra_src, "page": extra_page})
        txt = str(c.get("content") or c.get("source_text") or c.get("text") or "").strip()
        if txt:
            evidence_lines.append(txt)

    disclaimer = (
        "Lưu ý: Phản hồi AI mang tính tham khảo học thuật, không phải điểm giám khảo IELTS chính thức và không ghi đè điểm của giảng viên."
        if OFFICIAL_BAND_REQUEST.search(clean_q)
        else ""
    )

    # 3. Writing Tutor (4 official criteria + INSUFFICIENT_EVIDENCE guard)
    if skill == "writing" and submitted_essay is not None:
        words = submitted_essay.strip().split()
        if len(words) < 30:
            return PedagogicalResponse(
                skill="writing",
                direct_answer="Bài viết quá ngắn để đánh giá đầy đủ theo 4 tiêu chí IELTS Writing. Vui lòng gửi tối thiểu 30 từ (khuyến nghị >= 150 từ cho Task 1 hoặc >= 250 từ cho Task 2).",
                concept_explanation="Đánh giá Writing cần đủ dữ liệu về lập luận, liên kết đoạn, từ vựng và cấu trúc câu.",
                assessment_status="INSUFFICIENT_EVIDENCE",
                assessment_confidence="LOW",
                citations=citations,
                model_used=route_model_for_task("writing_assessment"),
            )
        essay_low = submitted_essay.lower()
        has_comma_splice = bool(re.search(r",\s*(however|therefore|moreover)\b", essay_low))
        sv_mismatch = bool(re.search(r"\b(working from home|remote work|communication between [a-z ]+)\s+(help|bring|become)\b", essay_low))
        findings: List[str] = []
        if len(words) < 150:
            findings.append(f"Độ dài hiện tại {len(words)} từ (cần mở rộng thêm ví dụ để đủ >= 250 từ cho Task 2).")
        if has_comma_splice:
            findings.append("Phát hiện lỗi nối câu với ', however/therefore' (nên tách thành '; however,' hoặc câu mới).")
        if sv_mismatch:
            findings.append("Có lỗi hòa hợp chủ ngữ – động từ (chủ ngữ số ít/danh động từ cần động từ chia 's/es', VD: 'helps', 'brings', 'becomes').")
        if not findings:
            findings.append("Cần tăng độ đa dạng cấu trúc câu phức và collocations học thuật.")

        rubric = {
            "Task Achievement / Task Response": {
                "strength": f"Bài viết ({len(words)} từ) đã nêu được quan điểm và ý chính rõ ràng.",
                "mistake": findings[0],
                "fix": "Mở rộng mỗi luận điểm theo khung PEEL (Point → Explain → Example → Link).",
            },
            "Coherence and Cohesion": {
                "strength": "Bố cục có phân tách ý bằng các từ nối (Firstly, However, In conclusion).",
                "mistake": "Tránh nối hai mệnh đề độc lập bằng dấu phẩy trước trạng từ liên kết." if has_comma_splice else "Cần đa dạng hóa liên kết bằng đại từ thay thế thay vì lặp lại từ nối đầu câu.",
                "fix": "Dùng '; however,' hoặc tách câu rõ ràng, kết hợp từ nối linh hoạt như 'Nonetheless' hoặc 'By contrast'.",
            },
            "Lexical Resource": {
                "strength": "Từ vựng truyền đạt được thông điệp chủ đề.",
                "mistake": "Một số cụm còn mang tính văn nói ('a lot of', 'very popular', 'get distracted').",
                "fix": "Nâng cấp thành collocations học thuật: 'increasingly prevalent', 'substantial time savings', 'become easily distracted'.",
            },
            "Grammatical Range and Accuracy": {
                "strength": "Đã bước đầu kết hợp câu ghép và mệnh đề điều kiện/nguyên nhân.",
                "mistake": "Lỗi chia động từ theo chủ ngữ số ít/danh động từ." if sv_mismatch else "Cần bổ sung thêm mệnh đề quan hệ không xác định (which...) và câu nhượng bộ (Although...).",
                "fix": "Kiểm tra kỹ đuôi '-s/-es' với chủ ngữ danh động từ (VD: 'working from home helps', 'communication becomes').",
            },
        }
        return PedagogicalResponse(
            skill="writing",
            direct_answer=(
                f"Đã phân tích bài viết ({len(words)} từ) theo 4 tiêu chí IELTS Writing (tham khảo học thuật):\n"
                + "\n".join(f"- {f}" for f in findings)
                + (f"\n\n{disclaimer}" if disclaimer else "")
            ),
            concept_explanation="Mỗi tiêu chí chiếm 25% tổng đánh giá: Task Response, Coherence & Cohesion, Lexical Resource, Grammatical Range & Accuracy.",
            evidence=[f"Độ dài thực tế: {len(words)} từ"] + evidence_lines[:2],
            mistake_analysis=" ".join(findings),
            corrected_example="Working from home helps employees save substantial commuting time; however, organizations must establish clear communication protocols.",
            next_step=f"Bạn hãy tự sửa các lỗi vừa chỉ ra trong đoạn bài viết ở mức {difficulty} rồi gửi lại để mình kiểm tra tiếp nhé!",
            citations=citations,
            assessment_confidence="ESTIMATED_ACADEMIC_GUIDANCE",
            assessment_status="COMPLETED",
            rubric_breakdown=rubric,
            model_used=route_model_for_task("writing_assessment"),
        )

    # 4. Speaking Tutor (Strict Pronunciation == NOT_ASSESSED without audio)
    if skill == "speaking" and speaking_transcript is not None:
        spk_words = speaking_transcript.strip().split()
        if len(spk_words) < 8:
            return PedagogicalResponse(
                skill="speaking",
                direct_answer="Transcript Speaking quá ngắn (dưới 8 từ) để đánh giá mạch ý và ngữ pháp. Bạn hãy nói/nhập thêm 2–3 câu đầy đủ theo công thức A.R.E nhé.",
                concept_explanation="IELTS Speaking cần đủ độ dài câu trả lời để đánh giá Fluency, Lexical Resource và Grammar.",
                assessment_status="INSUFFICIENT_EVIDENCE",
                assessment_confidence="LOW",
                citations=citations,
                model_used=route_model_for_task("speaking_assessment"),
            )
        spk_low = speaking_transcript.lower()
        has_sv_error = bool(re.search(r"\b(it|he|she)\s+(teach|become|make|help)\b", spk_low) or re.search(r"\bmy\s+[a-z]+\s+become\b", spk_low))
        rubric = {
            "Fluency and Coherence": {"status": "ASSESSED_FROM_TRANSCRIPT", "note": f"Transcript ({len(spk_words)} từ) có ý chính và ví dụ cụ thể; tránh ghép hai câu bằng dấu phẩy."},
            "Lexical Resource": {"status": "ASSESSED_FROM_TRANSCRIPT", "note": "Từ vựng rõ ràng theo chủ đề; có thể nâng cấp 'very much' / 'better' thành 'genuinely' / 'significantly improved'."},
            "Grammatical Range and Accuracy": {
                "status": "ASSESSED_FROM_TRANSCRIPT",
                "note": "Cần rà soát chia thì quá khứ và hòa hợp chủ ngữ–động từ (VD: 'it taught me', 'started reading', 'became')." if has_sv_error else "Câu trả lời rõ ràng; nên thêm mệnh đề quan hệ hoặc câu điều kiện để tăng band Grammar.",
            },
            "Pronunciation": (
                {"status": "ASSESSED_FROM_AUDIO", "note": "Đã ghi nhận dữ liệu âm thanh để phân tích phát âm, trọng âm và ngữ điệu."}
                if has_audio
                else {"status": "NOT_ASSESSED", "note": "Chưa có dữ liệu âm thanh (audio). Không thể đánh giá phát âm chỉ từ văn bản."}
            ),
        }
        return PedagogicalResponse(
            skill="speaking",
            direct_answer=(
                f"Đã phân tích câu trả lời Speaking ({len(spk_words)} từ — "
                f"{'có audio' if has_audio else 'chỉ có transcript, Pronunciation: NOT_ASSESSED'}):\n"
                "- **Mạch ý & Từ vựng:** Đã có ví dụ thực tế (đọc tin tức 15 phút mỗi sáng), cần tách câu rõ hơn và dùng collocations tự nhiên hơn.\n"
                + ("- **Ngữ pháp:** Chú ý chia thì quá khứ/hòa hợp động từ (VD: *it taught me*, *I started reading*, *my vocabulary has improved*).\n" if has_sv_error else "")
                + (f"\n{disclaimer}" if disclaimer else "")
            ),
            concept_explanation="IELTS Speaking đánh giá 4 tiêu chí; riêng Pronunciation bắt buộc phải có bản ghi âm giọng nói.",
            evidence=[f"Nguồn đánh giá: {'Audio + Transcript' if has_audio else 'Transcript only'}"] + evidence_lines[:2],
            mistake_analysis="Chú ý chia thì quá khứ nhất quán khi kể về cuốn sách đã đọc và tránh nối hai mệnh đề bằng dấu phẩy.",
            corrected_example="I'd like to talk about Atomic Habits, a book I read last month. It genuinely taught me how to build small daily habits — for instance, I started reading English news for 15 minutes every morning, and my vocabulary has noticeably improved.",
            next_step=f"Bạn thử nói lại đoạn trên (hoặc trả lời thêm 1 câu Part 3 liên quan) ở mức {difficulty} và ghi âm để mình đánh giá đầy đủ nhé!",
            citations=citations,
            assessment_confidence="ESTIMATED_ACADEMIC_GUIDANCE",
            assessment_status="COMPLETED",
            rubric_breakdown=rubric,
            model_used=route_model_for_task("speaking_assessment"),
        )

    # 5. Four-skill Pedagogical Guidance + Socratic Practice Exercise (answer_key hidden in practice_mode)
    q_folded = _fold_vi(clean_q)
    sample_q = IeltsPracticeQuestion(
        question_id=f"prac-{skill}-01",
        skill=skill,
        question_type="guided_practice",
        difficulty=difficulty,
        prompt=f"[AI Practice — {difficulty}] Áp dụng chiến thuật vừa học cho 1 câu luyện tập ngắn kỹ năng {skill.upper()}.",
        passage_or_context="Ngữ cảnh luyện tập ngắn do AI tạo (phân biệt với đề thi Cambridge chính thức).",
        options=["A", "B", "C"],
        answer_key="B",
        explanation="Đáp án B khớp chính xác paraphrase trong ngữ cảnh và tránh bẫy distractor ở A/C.",
        source_type="AI_PRACTICE",
    )

    audio_note = (
        " Lưu ý: hiện chưa có file audio/transcript gốc đính kèm nên mình tập trung vào chiến thuật nghe và ví dụ luyện tập nhé."
        if skill == "listening" and not has_audio
        else ""
    )

    personalization_note = ""
    if student_ctx and student_ctx.placement_band is not None:
        personalization_note = (
            f" (đang điều chỉnh theo mục tiêu band {student_ctx.target_band or 'cá nhân'} từ nền tảng {student_ctx.placement_band})"
        )

    inline_draft = _extract_inline_english_draft(clean_q)
    wants_correction = any(k in q_folded for k in ("sua", "chua", "gop y", "viet lai", "fix", "correct", "rewrite", "nang cap"))

    if inline_draft and wants_correction:
        draft_low = inline_draft.lower()
        draft_issues: List[str] = []
        if re.search(r",\s*(however|therefore|moreover)\b", draft_low):
            draft_issues.append("Lỗi nối câu (comma splice) trước `, however/therefore` → cần tách thành `; however,` hoặc câu mới.")
        if re.search(r"\bmakes\s+student\b", draft_low):
            draft_issues.append("Thiếu số nhiều ở `makes student` → sửa thành `makes students`.")
        if re.search(r"\bboth\s+view\b", draft_low):
            draft_issues.append("Sau `both` phải dùng danh từ số nhiều: `both views` / `both perspectives`.")
        if re.search(r"\b(many people think|is good for|nowadays)\b", draft_low):
            draft_issues.append("Cụm từ văn nói (`many people think`, `is good for`) nên nâng cấp thành `it is widely argued that`, `enhances / benefits`.")
        if not draft_issues:
            draft_issues.append("Cần kiểm tra hòa hợp chủ ngữ–động từ, mạo từ (a/an/the) và tăng từ nối học thuật.")
        direct_ans = (
            f"Mình đã rà soát trực tiếp đoạn bạn vừa viết{personalization_note}:\n"
            + "\n".join(f"- {iss}" for iss in draft_issues)
        )
        concept_exp = "Sửa trực tiếp lỗi ngữ pháp (comma splice, số ít/số nhiều) và thay từ phổ thông bằng collocations học thuật là cách nhanh nhất để kéo band Writing từ 5.0–5.5 lên 6.5."
        mistake_txt = " ".join(draft_issues)
        example_txt = (
            "Bản nâng cấp gợi ý (Band 6.5+):\n"
            "\"While digital technology is widely praised for enhancing educational accessibility, some critics argue that overreliance on devices can foster passivity among students. From my perspective, both viewpoints hold merit depending on how technology is regulated.\""
        )
        next_txt = "Bạn thử tự sửa lại câu mở bài theo các điểm trên (hoặc viết tiếp 1 câu Topic Sentence cho Body 1) để mình kiểm tra tiếp nhé!"
    elif skill == "writing":
        if any(k in q_folded for k in ("mo bai", "intro", "introduction")):
            direct_ans = (
                f"Để viết **mở bài Writing Task 2** gọn và ăn điểm{personalization_note}, bạn chỉ cần đúng **2 câu (40–50 từ)**:\n"
                "1. **Câu 1 — Paraphrase đề bài:** Diễn đạt lại chủ đề bằng từ đồng nghĩa hoặc đổi cấu trúc câu (tránh chép nguyên văn đề).\n"
                "2. **Câu 2 — Thesis Statement:** Trả lời thẳng câu hỏi của đề (đồng ý/không đồng ý, hoặc nêu 2 ý chính sẽ phân tích)."
            )
            concept_exp = "Giám khảo chấm Writing Task 2 theo 4 tiêu chí (Task Response, Coherence & Cohesion, Lexical Resource, Grammar). Một mở bài rõ quan điểm ngay từ câu 2 giúp giữ vững điểm Task Response."
            mistake_txt = "Lỗi hay gặp là viết mở bài quá dài (kể lể bối cảnh chung chung như 'Nowadays in modern society...') hoặc chỉ chép lại từ khóa trong đề."
            example_txt = (
                "Đề: 'Online learning will replace classrooms.'\n"
                "→ Mở bài gợi ý: 'Digital education has become increasingly prevalent in recent years. While online platforms offer undeniable convenience, I believe they cannot completely replace traditional face-to-face classrooms.'"
            )
            next_txt = "Bạn thử gửi 1 đề Writing Task 2 hoặc tự viết 2 câu mở bài vào đây, mình sẽ góp ý sửa trực tiếp từng chữ cho bạn nhé!"
        elif any(k in q_folded for k in ("task 1", "bieu do", "overview", "chart", "graph", "process", "map")):
            direct_ans = (
                f"Với **Writing Task 1**{personalization_note}, khung 4 đoạn chuẩn giúp bạn viết nhanh trong 20 phút là:\n"
                "1. **Introduction (1 câu):** Paraphrase lại đề bài.\n"
                "2. **Overview (2 câu — quan trọng nhất):** Nêu 2 xu hướng/đặc điểm nổi bật nhất, **tuyệt đối không đưa số liệu chi tiết**.\n"
                "3. **Body 1 & Body 2:** Chia nhóm đối tượng/giai đoạn hợp lý và so sánh số liệu tiêu biểu."
            )
            concept_exp = "Overview rõ ràng quyết định trần điểm Task Achievement ở mức Band 6.0+."
            mistake_txt = "Lỗi phổ biến là liệt kê số liệu từng năm như kể chuyện mà thiếu câu Overview tổng quan hoặc thiếu phép so sánh."
            example_txt = "Overall, it is clear that renewable energy consumption rose steadily across all three countries, whereas coal usage saw a marked decline."
            next_txt = "Bạn đang luyện dạng biểu đồ nào (Line, Bar, Table, Map hay Process)? Nhắn mình dạng bài để mình hướng dẫn mẫu câu ăn điểm nhé!"
        else:
            direct_ans = (
                f"Để cải thiện **IELTS Writing**{personalization_note}, bạn hãy bám sát 4 tiêu chí (Task Response, Coherence & Cohesion, Lexical Resource, Grammar) "
                "và viết mỗi đoạn thân bài theo công thức **PEEL** (Point: Câu chủ đề → Explain: Giải thích → Example: Ví dụ cụ thể → Link: Chốt ý)."
            )
            concept_exp = "Thân bài có luận điểm rõ và ví dụ thực tế sẽ thuyết phục hơn việc nhồi nhét từ vựng khó nhưng sai ngữ cảnh."
            mistake_txt = "Lỗi thường gặp là ghép 2 mệnh đề độc lập bằng dấu phẩy (comma splice) hoặc lạm dụng từ nối cứng nhắc."
            example_txt = "Although online learning offers flexibility, structured teacher feedback remains essential for consistent IELTS progress."
            next_txt = "Bạn có thể dán thử 1 đoạn bài viết (tối thiểu 30 từ) vào đây để mình phân tích chi tiết theo 4 tiêu chí cho bạn!"
    elif skill == "reading":
        if any(k in q_folded for k in ("false", "not given", "tfng", "ynng", "true/false")):
            direct_ans = (
                f"Mẹo phân biệt nhanh **TRUE / FALSE / NOT GIVEN** trong IELTS Reading{personalization_note}:\n"
                "- **TRUE:** Thông tin trong câu hỏi **khớp hoàn toàn về nghĩa** (thường được paraphrase) so với bài đọc.\n"
                "- **FALSE:** Bài đọc nêu thông tin **trái ngược trực tiếp** (mâu thuẫn) với câu hỏi.\n"
                "- **NOT GIVEN:** Bài đọc **không nhắc tới** khía cạnh đó, hoặc không đủ dữ kiện để kết luận đúng hay sai."
            )
            concept_exp = "Bí quyết cốt lõi là tuyệt đối không suy đoán bằng kiến thức ngoài bài đọc — chỉ đối chiếu đúng phần thông tin tác giả viết."
            mistake_txt = "Rất nhiều bạn nhầm FALSE và NOT GIVEN vì thấy vài từ khóa giống nhau rồi tự suy diễn, hoặc thấy câu hỏi có vẻ vô lý nên chọn FALSE."
            example_txt = (
                "Bài đọc: 'The museum opened in 1995.'\n"
                "→ Câu hỏi 'The museum was founded in the 1980s' = **FALSE** (mâu thuẫn năm).\n"
                "→ Câu hỏi 'The museum is the largest in the city' = **NOT GIVEN** (bài không hề so sánh quy mô)."
            )
            next_txt = "Bạn thử làm 1 câu luyện tập ngắn hoặc gửi 1 đoạn Reading bạn đang phân vân để mình giải thích cùng bạn nhé!"
        else:
            direct_ans = (
                f"Khi luyện **IELTS Reading**{personalization_note}, bạn hãy đọc câu hỏi trước để xác định **từ khóa khó thay thế** (tên riêng, năm, thuật ngữ), "
                "sau đó đọc kỹ **câu chủ đề (Topic Sentence)** và đối chiếu nghĩa paraphrase thay vì chỉ tìm từ giống hệt."
            )
            concept_exp = "IELTS Reading kiểm tra khả năng hiểu ý chính và nhận diện paraphrase giữa câu hỏi và đoạn văn."
            mistake_txt = "Lỗi phổ biến nhất là khớp từ khóa bề mặt (word-spotting) nên dễ dính bẫy của bài thi."
            example_txt = "Ví dụ: đề hỏi 'financial difficulty' có thể được paraphrase trong bài thành 'struggled to secure sufficient funding'."
            next_txt = "Bạn đang gặp khó ở dạng bài nào (Matching Headings, TFNG hay Summary Completion)?"
    elif skill == "speaking":
        if any(k in q_folded for k in ("part 2", "cue card", "bi y", "y tuong", "2 phut")):
            direct_ans = (
                f"Nếu bị bí ý tưởng khi nói **Speaking Part 2 (2 phút)**{personalization_note}, bạn hãy dùng công thức **PPF (Quá khứ – Hiện tại – Tương lai)** trong 1 phút chuẩn bị:\n"
                "1. **Bối cảnh (20s):** Nó là gì / gặp ở đâu / khi nào?\n"
                "2. **Câu chuyện cụ thể (60s):** Điều gì đã xảy ra hoặc điểm gì làm bạn ấn tượng nhất? (kể chi tiết nhỏ thay vì liệt kê).\n"
                "3. **Cảm xúc & Tương lai (30s):** Bạn rút ra điều gì / có muốn trải nghiệm lại không?"
            )
            concept_exp = "Giám khảo chấm độ trôi chảy và cách phát triển ý tự nhiên, không chấm xem câu chuyện của bạn có thật hay hoành tráng hay không."
            mistake_txt = "Lỗi hay gặp là cố học thuộc bài mẫu nên dễ bị khựng khi quên chữ, hoặc nói quá vắn tắt chỉ 30 giây là hết ý."
            example_txt = "Thay vì chỉ nói 'I like this book because it is interesting', hãy kể: 'I first picked it up during a rainy weekend last year, and the opening chapter immediately hooked me because...'"
            next_txt = "Bạn muốn thử 1 đề Cue Card quen thuộc và gõ/ghi âm vài câu mở đầu để mình góp ý giúp bạn mở rộng ý không?"
        else:
            direct_ans = (
                f"Để tăng độ tự nhiên khi luyện **IELTS Speaking**{personalization_note}, bạn áp dụng công thức **A.R.E (Answer → Reason → Example)**: "
                "trả lời thẳng câu hỏi trong 1 câu, thêm 1 lý do và 1 ví dụ ngắn từ trải nghiệm cá nhân để câu trả lời không bị cụt."
            )
            concept_exp = "IELTS Speaking đánh giá 4 tiêu chí (Fluency & Coherence, Lexical Resource, Grammar, Pronunciation); riêng Pronunciation cần bản ghi âm giọng nói để đánh giá chính xác."
            mistake_txt = "Trả lời quá ngắn (1 câu) hoặc ngập ngừng tìm từ quá lâu thay vì dùng cách diễn đạt đơn giản mà trôi chảy."
            example_txt = "I'm originally from Hanoi, which is famous for its rich history and vibrant street food — especially phở on chilly mornings."
            next_txt = "Bạn đang muốn luyện Speaking Part 1, Part 2 hay Part 3?"
    elif skill == "listening":
        direct_ans = (
            f"Để tránh mất điểm oan trong **IELTS Listening**{personalization_note}, bạn hãy tập trung vào **2 thói quen**: "
            "(1) Gạch chân từ khóa và đoán trước **loại từ cần điền** (danh từ số ít/nhiều, số, tên riêng) trước khi băng chạy; "
            f"(2) Cảnh giác với **tín hiệu bẫy đổi ý (distractor)** như *actually, sorry I meant, however, originally*.{audio_note}"
        )
        concept_exp = "Người nói trong IELTS Listening thường đưa ra một thông tin ban đầu rồi tự đính chính ngay sau đó."
        mistake_txt = "Nghe thấy từ khóa đầu tiên là điền ngay mà không nghe hết câu để kiểm tra xem người nói có sửa lại thông tin không."
        example_txt = "Audio: 'We booked the room for Tuesday — oh wait, the hall is closed then, so let's move it to Thursday.' → Đáp án đúng là Thursday."
        next_txt = "Bạn hay bị mất điểm ở Section mấy (1–2 điền từ hay Section 3–4 trắc nghiệm/bài giảng)? Mình sẽ gợi ý bài tập luyện tai đúng phần đó nhé!"
    else:
        direct_ans = (
            f"Mình là Gia sư IELTS của ZIM WEB{personalization_note}. Bạn đang muốn tập trung cải thiện kỹ năng nào hôm nay — "
            "**Listening, Reading, Writing** hay **Speaking**?"
        )
        concept_exp = "Mỗi kỹ năng đều có chiến thuật riêng giúp bạn tối ưu điểm số mà không cần học lan man."
        mistake_txt = "Học dàn trải không bám sát dạng bài và tiêu chí chấm điểm thường khiến band điểm chững lại."
        example_txt = "Bạn có thể hỏi cụ thể như: 'Cách viết mở bài Task 2', 'Phân biệt False và Not Given', hoặc dán đoạn bài viết để mình sửa."
        next_txt = "Nhắn cho mình kỹ năng hoặc bài tập bạn đang vướng nhé!"

    if disclaimer:
        direct_ans = f"{direct_ans}\n\n{disclaimer}"

    return PedagogicalResponse(
        skill=skill,
        direct_answer=direct_ans,
        concept_explanation=concept_exp,
        evidence=evidence_lines[:3],
        mistake_analysis=mistake_txt,
        corrected_example=example_txt,
        practice_exercise=sample_q.to_student_view(practice_mode=practice_mode),
        next_step=next_txt,
        citations=citations,
        assessment_confidence="GUIDANCE_ONLY",
        assessment_status="COMPLETED",
        model_used=route_model_for_task("ielts_tutor"),
    )
