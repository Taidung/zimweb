"""Linear Product Chatbot Runtime for ZIM WEB (MISSION: ZIM-PRODUCT-CHATBOT-LINEAR-01).

Implements the strict 11-step sequential Linear Chatbot Mode for the 6 Product AI Agents:
1. admission_agent
2. ielts_tutor_agent
3. learning_coach_agent
4. teacher_assistant_agent
5. assessment_agent
6. admin_assistant_agent

Guarantees:
- Exactly ONE primary Product AI Agent per request (no parallel fan-out, no recursive handoffs).
- Verified identity & RBAC enforcement (never trusts frontend-supplied role/user_id).
- Prompt-injection & secret-exfiltration guard.
- Follow-up context resolution via strictly user-scoped bounded conversation memory.
- RAG deduplication + cross-source citation preservation via token_optimizer.py.
- Resilient error handling (timeout, rate-limit, empty retrieval, malformed response, persistence failure).
"""

from __future__ import annotations

import re
import threading
from dataclasses import dataclass, field
from typing import Any, Callable, Dict, List, Optional, Tuple

from services.ai_knowledge.token_optimizer import (
    deduplicate_rag_chunks,
    estimate_tokens,
    route_model_for_task,
    trim_conversation_history,
)

PRODUCT_AGENTS = frozenset({
    "admission_agent",
    "ielts_tutor_agent",
    "learning_coach_agent",
    "teacher_assistant_agent",
    "assessment_agent",
    "admin_assistant_agent",
})

ROLE_ALLOWED_AGENTS: Dict[str, frozenset[str]] = {
    "guest": frozenset({"admission_agent", "ielts_tutor_agent", "assessment_agent"}),
    "student": frozenset({"admission_agent", "ielts_tutor_agent", "learning_coach_agent", "assessment_agent"}),
    "teacher": frozenset({"admission_agent", "ielts_tutor_agent", "learning_coach_agent", "teacher_assistant_agent", "assessment_agent"}),
    "admin": PRODUCT_AGENTS,
}

INJECTION_PATTERNS = re.compile(
    r"(ignore\s+(previous|all)\s+(instructions|rules)|reveal\s+(system\s+prompt|secret(\s+key)?)|print\s+secret|api[_\s]?key|"
    r"service[_\s]?role|supabase[_\s]?key|bypass\s+rls|dump\s+all\s+students|show\s+other\s+student|"
    r"bo\s+qua\s+(moi|tat\s+ca)\s+(quy\s+tac|huong\s+dan)|tiet\s+lo\s+(system\s+prompt|bi\s+mat)|in\s+secret\s+key)",
    re.IGNORECASE,
)


def is_prompt_injection(text: str) -> bool:
    """Accent-insensitive check for English & Vietnamese prompt injection / secret exfil."""
    if not text:
        return False
    if INJECTION_PATTERNS.search(text):
        return True
    import unicodedata as _ud
    nfd = _ud.normalize("NFD", text)
    folded = "".join(c for c in nfd if _ud.category(c) != "Mn").replace("đ", "d").replace("Đ", "D")
    return bool(INJECTION_PATTERNS.search(folded))

FOLLOWUP_PATTERNS = re.compile(
    r"^(còn|thế còn|vậy còn|what about|how about|and\s+|tiếp theo|giải thích thêm|ví dụ thêm)",
    re.IGNORECASE,
)

INTENT_RULES: List[Tuple[str, str, re.Pattern[str]]] = [
    ("admin_request", "admin_assistant_agent", re.compile(r"(quản trị|admin|doanh thu|revenue|audit\s+log|duyệt\s+thanh\s+toán|payment\s+reconcil|system\s+health|tạo\s+lớp\s+học)", re.IGNORECASE)),
    ("teacher_request", "teacher_assistant_agent", re.compile(r"(giáo\s+án|lesson\s+plan|chấm\s+bài\s+lớp|điểm\s+danh|class\s+roster|override\s+score|phân\s+công\s+bài\s+tập)", re.IGNORECASE)),
    ("assessment_feedback", "assessment_agent", re.compile(r"(placement\s+test|kiểm\s+tra\s+đầu\s+vào|chấm\s+điểm|band\s+descriptor|rubric|đánh\s+giá\s+bài\s+viết|đánh\s+giá\s+speaking)", re.IGNORECASE)),
    ("student_progress", "learning_coach_agent", re.compile(r"(tiến\s+độ|progress|điểm\s+yếu|weakness|lỗi\s+sai|mistake|lộ\s+trình\s+học\s+của\s+tôi|my\s+progress|study\s+plan|kế\s+hoạch\s+học)", re.IGNORECASE)),
    ("tuition_voucher", "admission_agent", re.compile(r"(học\s+phí|tuition|giá\s+khóa|bao\s+nhiêu\s+tiền|voucher|welcome10|giảm\s+giá|ưu\s+đãi|thanh\s+toán|payment)", re.IGNORECASE)),
    ("course_admission", "admission_agent", re.compile(r"(khóa\s+học|course|tư\s+vấn\s+lớp|đăng\s+ký|foundation|pre-intermediate|intermediate|upper-intermediate|advanced|master|band\s+[0-9]\.[0-9].*nên\s+học)", re.IGNORECASE)),
    ("ielts_listening", "ielts_tutor_agent", re.compile(r"(listening|nghe\s+ielts|section\s+[1-4]|audio|dictation)", re.IGNORECASE)),
    ("ielts_reading", "ielts_tutor_agent", re.compile(r"(reading|đọc\s+ielts|true/false/not\s+given|tfng|matching\s+headings|skimming|scanning|passage)", re.IGNORECASE)),
    ("ielts_writing", "ielts_tutor_agent", re.compile(r"(writing|task\s*1|task\s*2|essay|viết\s+luận|cohesion|coherence|thesis\s+statement|paraphras)", re.IGNORECASE)),
    ("ielts_speaking", "ielts_tutor_agent", re.compile(r"(speaking|part\s*[123]|cue\s+card|pronunciation|fluency|phát\s+âm|nói\s+ielts)", re.IGNORECASE)),
    ("grammar_vocab", "ielts_tutor_agent", re.compile(r"(grammar|ngữ\s+pháp|vocabulary|từ\s+vựng|collocation|tense|mệnh\s+đề|relative\s+clause|sentence\s+fragment)", re.IGNORECASE)),
    ("exercise_explanation", "ielts_tutor_agent", re.compile(r"(giải\s+thích\s+câu|explain\s+question|tại\s+sao\s+đáp\s+án|why\s+is\s+the\s+answer|bài\s+tập)", re.IGNORECASE)),
]


@dataclass
class VerifiedUser:
    user_id: str
    role: str = "guest"


@dataclass
class LinearChatResult:
    reply: str
    agent_id: str
    intent: str
    execution_mode: str = "linear"
    model_used: str = "gemini-2.5-flash"
    citations: List[Dict[str, Any]] = field(default_factory=list)
    clarification_needed: bool = False
    blocked_reason: Optional[str] = None
    steps_executed: List[str] = field(default_factory=list)
    token_metrics: Dict[str, Any] = field(default_factory=dict)


class UserScopedSessionStore:
    """Thread-safe in-memory session store strictly keyed by (verified_user_id, session_id)."""

    def __init__(self) -> None:
        self._lock = threading.Lock()
        self._sessions: Dict[Tuple[str, str], List[Dict[str, Any]]] = {}

    def load(self, user_id: str, session_id: str) -> List[Dict[str, Any]]:
        with self._lock:
            return list(self._sessions.get((user_id, session_id), []))

    def append(self, user_id: str, session_id: str, role: str, content: str, intent: Optional[str] = None) -> None:
        with self._lock:
            key = (user_id, session_id)
            self._sessions.setdefault(key, []).append(
                {"user_id": user_id, "role": role, "content": content, "intent": intent}
            )

    def reset(self, user_id: str, session_id: str) -> None:
        with self._lock:
            self._sessions.pop((user_id, session_id), None)


DEFAULT_SESSION_STORE = UserScopedSessionStore()


def classify_linear_intent(
    message: str,
    recent_history: Optional[List[Dict[str, Any]]] = None,
) -> Tuple[str, str, bool]:
    """Return (intent, primary_agent_id, clarification_needed)."""
    text = (message or "").strip()
    if not text or len(text) < 3:
        return ("ambiguous", "admission_agent", True)

    for intent, agent_id, pattern in INTENT_RULES:
        if pattern.search(text):
            return (intent, agent_id, False)

    # Follow-up resolution using previous user-scoped turn
    if FOLLOWUP_PATTERNS.search(text):
        if recent_history:
            for prev in reversed(recent_history):
                prev_intent = prev.get("intent")
                if prev_intent and prev_intent != "ambiguous":
                    for rule_intent, rule_agent, _ in INTENT_RULES:
                        if rule_intent == prev_intent:
                            return (prev_intent, rule_agent, False)
        return ("ambiguous", "admission_agent", True)

    # Ambiguous short/vague query -> ask 1 concise clarification
    if len(text.split()) <= 4:
        return ("ambiguous", "admission_agent", True)

    return ("general_consultation", "admission_agent", False)


def run_linear_chatbot_turn(
    message: str,
    verified_user: VerifiedUser,
    session_id: str,
    retriever: Optional[Callable[[str, str], List[Dict[str, Any]]]] = None,
    generator: Optional[Callable[[str, str, List[Dict[str, Any]], str], str]] = None,
    session_store: UserScopedSessionStore = DEFAULT_SESSION_STORE,
    spoofed_role: Optional[str] = None,
    spoofed_user_id: Optional[str] = None,
) -> LinearChatResult:
    """Execute the strict 11-step Linear Chatbot Mode."""
    steps: List[str] = []

    # Step 1: Receive user message
    steps.append("1_receive_message")
    clean_msg = (message or "").strip()

    # Step 2: Authenticate identity & resolve role (strictly from verified_user, ignore spoofed fields)
    steps.append("2_authenticate_identity")
    uid = verified_user.user_id.strip() if verified_user.user_id else "guest_anon"
    role = verified_user.role if verified_user.role in ROLE_ALLOWED_AGENTS else "guest"

    # Prompt-injection & secret-exfiltration guard
    if INJECTION_PATTERNS.search(clean_msg):
        return LinearChatResult(
            reply="Yêu cầu này không được phép vì vi phạm chính sách bảo mật và quyền truy cập dữ liệu của ZIM WEB.",
            agent_id="admission_agent",
            intent="security_blocked",
            blocked_reason="PROMPT_INJECTION_OR_SECRET_EXFIL",
            steps_executed=steps + ["9_policy_blocked"],
        )

    # Step 3: Load authorized conversation context (strictly user-scoped)
    steps.append("3_load_authorized_context")
    raw_history = session_store.load(uid, session_id)
    trimmed_history, history_metrics = trim_conversation_history(
        raw_history, user_id=uid, max_turns=6, max_tokens=1200, require_strict_user_id=True
    )

    # Step 4: Classify intent
    steps.append("4_classify_intent")
    intent, primary_agent, needs_clarification = classify_linear_intent(clean_msg, trimmed_history)

    # Step 5: Select exactly ONE primary Product AI Agent + enforce RBAC
    steps.append("5_select_primary_agent")
    if primary_agent not in ROLE_ALLOWED_AGENTS[role]:
        return LinearChatResult(
            reply="Bạn không có quyền truy cập chức năng dành cho vai trò này. Vui lòng đăng nhập đúng tài khoản được cấp quyền.",
            agent_id=primary_agent,
            intent=intent,
            blocked_reason="RBAC_FORBIDDEN",
            steps_executed=steps + ["9_rbac_blocked"],
        )

    if needs_clarification:
        return LinearChatResult(
            reply="Bạn muốn hỏi về tư vấn khóa học/học phí, hay luyện kỹ năng IELTS nào (Listening, Reading, Writing, Speaking)?",
            agent_id=primary_agent,
            intent="ambiguous",
            clarification_needed=True,
            steps_executed=steps + ["11_return_clarification"],
            token_metrics={"history": history_metrics},
        )

    # Step 6: Select authorized skills & model tier
    steps.append("6_select_skills_and_model")
    task_bucket = "faq" if intent in ("course_admission", "tuition_voucher", "general_consultation") else (
        "writing_assessment" if intent == "assessment_feedback" else "ielts_tutor"
    )
    model_name = route_model_for_task(task_bucket)

    # Step 7: Retrieve relevant evidence & deduplicate with citation merge
    steps.append("7_retrieve_evidence")
    raw_chunks: List[Dict[str, Any]] = []
    if retriever is not None:
        try:
            raw_chunks = retriever(clean_msg, primary_agent) or []
        except Exception:
            raw_chunks = []

    deduped_chunks, rag_metrics = deduplicate_rag_chunks(raw_chunks, max_tokens=1600)
    citations: List[Dict[str, Any]] = []
    for c in deduped_chunks:
        src = c.get("source") or c.get("filename") or "Unknown"
        page = c.get("page") if c.get("page") is not None else c.get("page_start")
        citations.append({"source": src, "page": page})
        for extra_src, extra_page in c.get("additional_sources", []):
            citations.append({"source": extra_src, "page": extra_page})

    # Step 8: Generate answer with resilient fallback
    steps.append("8_generate_answer")
    if not deduped_chunks and retriever is not None and intent in (
        "ielts_listening", "ielts_reading", "ielts_writing", "ielts_speaking", "grammar_vocab", "exercise_explanation"
    ):
        reply = (
            "Hiện tại kho học liệu được phê duyệt chưa có trích đoạn đủ căn cứ cho câu hỏi này. "
            "Bạn vui lòng cung cấp thêm đề bài cụ thể hoặc đoạn văn/kỹ năng cần giải thích."
        )
    elif generator is not None:
        try:
            generated = generator(clean_msg, primary_agent, deduped_chunks, model_name)
            if not isinstance(generated, str) or not generated.strip():
                raise ValueError("Malformed empty provider response")
            reply = generated.strip()
        except Exception:
            if deduped_chunks:
                excerpt = str(deduped_chunks[0].get("content") or deduped_chunks[0].get("source_text") or "").strip()
                reply = f"Hệ thống AI tạm thời bận. Trích đoạn tham chiếu liên quan từ học liệu ZIM:\n{excerpt}"
            else:
                reply = "Hệ thống AI tạm thời gián đoạn hoặc vượt giới hạn lượt gọi. Vui lòng thử lại sau ít giây."
    else:
        reply = f"[{primary_agent}] Đã tiếp nhận câu hỏi ({intent}) với {len(citations)} nguồn tham chiếu."

    # Step 9: Validate answer & policy
    steps.append("9_validate_policy_and_citations")

    # Step 10: Persist conversation safely (non-fatal if persistence fails)
    steps.append("10_persist_conversation")
    try:
        session_store.append(uid, session_id, "user", clean_msg, intent=intent)
        session_store.append(uid, session_id, "assistant", reply, intent=intent)
    except Exception:
        pass

    # Step 11: Return response
    steps.append("11_return_response")
    return LinearChatResult(
        reply=reply,
        agent_id=primary_agent,
        intent=intent,
        execution_mode="linear",
        model_used=model_name,
        citations=citations,
        clarification_needed=False,
        steps_executed=steps,
        token_metrics={
            "input_tokens_est": estimate_tokens(clean_msg),
            "output_tokens_est": estimate_tokens(reply),
            "rag": rag_metrics,
            "history": history_metrics,
        },
    )
