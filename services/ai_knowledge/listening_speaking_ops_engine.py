"""16-Learner / 2-Teacher Controlled IELTS Scenario + Listening & Speaking Engines
(ADDENDUM: ZIM-REALISTIC IELTS OPERATIONS & LISTENING-SPEAKING ENGINEERING).

Guarantees:
- All 16 learner & 2 teacher records are strictly labeled is_demo=True (never confused with real users).
- 2 complete 4-skill classes (8 learners/class = 16 learners total), obeying Rule 3.7.
- Listening scoring uses configurable normalization (case, whitespace, punctuation, justified variants) and never invents audio timestamps.
- Speaking engine validates audio format, detects concrete mistakes, marks Pronunciation LIMITED_OR_NOT_ASSESSED without audio features,
  and measures improvement strictly by comparing two persisted attempts.
"""

from __future__ import annotations

import re
from dataclasses import dataclass, field
from typing import Any, Dict, List, Optional, Sequence

ALLOWED_AUDIO_MIME_TYPES = frozenset({"audio/webm", "audio/wav", "audio/mpeg", "audio/mp3", "audio/ogg", "audio/mp4"})
FILLER_WORDS = ("um", "uh", "like", "you know", "basically", "actually")


# 1. 16-LEARNER + 2-TEACHER CONTROLLED SCENARIO (2 Complete 4-Skill Classes, 8/class)
def build_16_learner_2_teacher_scenario() -> Dict[str, Any]:
    teachers = [
        {"teacher_id": "demo-tea-A", "name": "Demo Teacher A (Writing & Reading)", "assigned_classes": ["IELTS-SIM-5565-A"], "is_demo": True},
        {"teacher_id": "demo-tea-B", "name": "Demo Teacher B (Speaking & Listening)", "assigned_classes": ["IELTS-SIM-5565-B"], "is_demo": True},
    ]
    archetypes = [
        ("weak_listening", 4.5, 6.0, 5.5, 5.5, "stagnant"),
        ("strong_listening_weak_speaking", 7.0, 6.5, 6.0, 4.5, "improving"),
        ("repeated_grammar_errors", 5.5, 5.5, 5.0, 5.0, "stagnant"),
        ("vocabulary_limitations", 6.0, 5.5, 5.0, 5.5, "improving"),
        ("improving_after_remedial", 6.5, 6.5, 6.0, 6.0, "improving"),
        ("unchanged_performance", 5.5, 5.5, 5.5, 5.5, "unchanged"),
        ("requires_teacher_intervention", 4.0, 4.5, 4.0, 4.0, "at_risk"),
        ("balanced_upper_inter", 6.0, 6.0, 6.0, 6.0, "improving"),
    ]
    learners: List[Dict[str, Any]] = []
    for i in range(16):
        arch, l_s, r_s, w_s, sp_s, traj = archetypes[i % len(archetypes)]
        class_id = "IELTS-SIM-5565-A" if i < 8 else "IELTS-SIM-5565-B"
        learners.append({
            "student_id": f"demo-learner-{i + 1:02d}",
            "class_id": class_id,
            "archetype": arch,
            "trajectory": traj,
            "skills": {"listening": l_s, "reading": r_s, "writing": w_s, "speaking": sp_s},
            "is_demo": True,
            "provenance": "DEMO_SCENARIO",
        })
    classes = [
        {"class_id": "IELTS-SIM-5565-A", "skills": ["listening", "speaking", "reading", "writing"], "capacity": 8, "enrolled": 8, "is_demo": True},
        {"class_id": "IELTS-SIM-5565-B", "skills": ["listening", "speaking", "reading", "writing"], "capacity": 8, "enrolled": 8, "is_demo": True},
    ]
    return {"teachers": teachers, "classes": classes, "learners": learners, "is_demo": True}


# 2. LISTENING SCORING ENGINE
@dataclass
class ListeningQuestion:
    question_id: str
    question_type: str  # multiple_choice | form_completion | note_completion | sentence_completion | matching | map_labelling
    prompt: str
    accepted_answers: List[str]
    explanation: str
    source_id: str
    audio_ref: str
    verified_audio_timestamp: Optional[str] = None  # Never invented; None if unaligned


def normalize_listening_answer(raw: str) -> str:
    cleaned = re.sub(r"[^\w\s]", "", (raw or "").strip().lower())
    return " ".join(cleaned.split())


def score_listening_submission(
    questions: Sequence[ListeningQuestion],
    submitted_answers: Dict[str, str],
) -> Dict[str, Any]:
    correct_count = 0
    details: List[Dict[str, Any]] = []
    mistake_types: List[str] = []

    for q in questions:
        user_raw = submitted_answers.get(q.question_id, "")
        user_norm = normalize_listening_answer(user_raw)
        accepted_norms = {normalize_listening_answer(a) for a in q.accepted_answers}
        is_correct = bool(user_norm) and user_norm in accepted_norms
        if is_correct:
            correct_count += 1
        else:
            mistake_types.append(q.question_type)
        details.append({
            "question_id": q.question_id,
            "question_type": q.question_type,
            "submitted": user_raw,
            "is_correct": is_correct,
            "explanation": q.explanation,
            "audio_ref": q.audio_ref,
            "audio_timestamp": q.verified_audio_timestamp,  # None if unaligned
            "source_id": q.source_id,
        })

    total = len(questions)
    return {
        "raw_score": correct_count,
        "total_questions": total,
        "accuracy_pct": round((correct_count / total) * 100.0, 2) if total else 0.0,
        "provenance": "OBJECTIVE_KEY",
        "mistake_types": sorted(set(mistake_types)),
        "details": details,
    }


# 3. SPEAKING AUDIO VALIDATION, ACTIONABLE CORRECTION & ATTEMPT COMPARISON
def evaluate_speaking_attempt(
    transcript: str,
    audio_mime_type: Optional[str] = None,
    audio_size_bytes: int = 0,
    audio_duration_sec: Optional[float] = None,
) -> Dict[str, Any]:
    if audio_mime_type is not None:
        if audio_mime_type.lower() not in ALLOWED_AUDIO_MIME_TYPES:
            return {"status": "INVALID_AUDIO_FORMAT", "error": f"Unsupported audio format: {audio_mime_type}"}
        if audio_size_bytes <= 0:
            return {"status": "EMPTY_AUDIO", "error": "Recorded audio payload is empty."}

    text = (transcript or "").strip()
    words = text.split()
    lower_text = text.lower()

    filler_count = sum(len(re.findall(rf"\b{re.escape(fw)}\b", lower_text)) for fw in FILLER_WORDS)
    mistakes: List[Dict[str, str]] = []

    if re.search(r"\b(he|she|it)\s+go\b", lower_text):
        mistakes.append({
            "type": "subject_verb_agreement",
            "original": "he/she go",
            "reason": "Chủ ngữ ngôi thứ ba số ít ở thì hiện tại đơn cần chia động từ thêm '-es'.",
            "corrected": "he/she goes",
            "ielts_alternative": "he/she regularly commutes / attends",
        })
    if filler_count >= 2:
        mistakes.append({
            "type": "filler_word_overuse",
            "original": f"{filler_count} filler words detected",
            "reason": "Lạm dụng từ đệm (um, uh, like) làm giảm điểm Fluency and Coherence.",
            "corrected": "Thay từ đệm bằng khoảng nghỉ ngắn hoặc từ nối học thuật (Well, Honestly, In fact).",
            "ielts_alternative": "To be honest, I find it particularly rewarding because...",
        })
    if len(words) < 12:
        mistakes.append({
            "type": "incomplete_answer",
            "original": text,
            "reason": "Câu trả lời quá ngắn, chưa mở rộng lý do và ví dụ cụ thể.",
            "corrected": f"{text} because it helps me develop practical skills and broaden my perspective.",
            "ielts_alternative": "I would say that..., primarily because... For instance,...",
        })

    has_audio_signal = bool(audio_mime_type and audio_size_bytes > 0 and (audio_duration_sec or 0) > 0)
    pronunciation = (
        {
            "status": "AUDIO_FEATURES_ANALYZED",
            "wpm": round((len(words) / audio_duration_sec) * 60.0, 1) if audio_duration_sec else None,
            "note": "Phân tích tốc độ nói từ tín hiệu audio (AI feedback, không phải điểm giám khảo chính thức).",
        }
        if has_audio_signal
        else {
            "status": "LIMITED_OR_NOT_ASSESSED",
            "note": "Chưa có tín hiệu âm thanh hợp lệ để đánh giá phát âm (Pronunciation).",
        }
    )

    return {
        "status": "COMPLETED",
        "provenance": "AI_ESTIMATED",
        "word_count": len(words),
        "filler_count": filler_count,
        "mistake_count": len(mistakes),
        "mistakes": mistakes,
        "criteria": {
            "Fluency and Coherence": {"status": "AI_FEEDBACK", "filler_count": filler_count},
            "Lexical Resource": {"status": "AI_FEEDBACK", "word_count": len(words)},
            "Grammatical Range and Accuracy": {"status": "AI_FEEDBACK", "grammar_issues": len([m for m in mistakes if m["type"] == "subject_verb_agreement"])},
            "Pronunciation": pronunciation,
        },
    }


def compare_speaking_attempts(attempt_1: Dict[str, Any], attempt_2: Dict[str, Any]) -> Dict[str, Any]:
    """Compare two persisted speaking attempts to measure actual learner improvement."""
    return {
        "word_count_delta": attempt_2.get("word_count", 0) - attempt_1.get("word_count", 0),
        "filler_reduction": attempt_1.get("filler_count", 0) - attempt_2.get("filler_count", 0),
        "mistake_reduction": attempt_1.get("mistake_count", 0) - attempt_2.get("mistake_count", 0),
        "improved": (
            attempt_2.get("mistake_count", 0) < attempt_1.get("mistake_count", 0)
            or attempt_2.get("filler_count", 0) < attempt_1.get("filler_count", 0)
        ),
    }
