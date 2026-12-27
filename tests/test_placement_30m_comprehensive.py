"""Independent comprehensive test suite for the 30-Minute Placement Test (BP-QUICK-30M-V1).

Validates:
1. Start payload integrity (blueprint_code, 30-minute timing, 4 sections, zero answer-key leaks).
2. Honest scoring across blank, spam/repetition, and strong academic submissions.
3. Speaking consent & audio integrity (strictly NOT_ASSESSED without audio).
4. Custom target_band propagation (4.0, 6.5, 8.0) and zero 'AI Self-Study' display strings.
5. Reload persistence (section_results preserved on get_guest_form), double-submit idempotency, and claim flow.
"""

from __future__ import annotations

import json
import uuid
import pytest

from services.ai_knowledge.assessment_engine import AssessmentEngine, IN_MEMORY_QUESTIONS


def _seed_question_bank() -> None:
    if any(q.get("skill") == "listening" for q in IN_MEMORY_QUESTIONS.values()):
        return
    base_items = []
    for i in range(1, 5):
        base_items.append({
            "id": str(uuid.uuid4()),
            "question_code": f"Q-LIS-90{i}",
            "skill": "listening",
            "content_group_id": "CG-LIS-AUDIT",
            "topic": "Campus Orientation",
            "difficulty": "MEDIUM",
            "question_type": "multiple_choice",
            "prompt_text": f"Listening Q{i}",
            "stimulus_content": "Audio transcript stimulus",
            "options": [{"id": "A", "text": "Option A"}, {"id": "B", "text": "Option B"}],
            "answer_key": {"correct_option": "A"},
            "explanation": "Secret explanation",
            "active_status": True,
            "review_status": "APPROVED",
        })
        base_items.append({
            "id": str(uuid.uuid4()),
            "question_code": f"Q-RDG-90{i}",
            "skill": "reading",
            "content_group_id": "CG-RDG-AUDIT",
            "topic": "Urban Planning",
            "difficulty": "MEDIUM",
            "question_type": "multiple_choice",
            "prompt_text": f"Reading Q{i}",
            "stimulus_content": "Reading passage stimulus",
            "options": [{"id": "A", "text": "TRUE"}, {"id": "B", "text": "FALSE"}],
            "answer_key": {"correct_option": "A"},
            "explanation": "Secret explanation",
            "active_status": True,
            "review_status": "APPROVED",
        })
    base_items.append({
        "id": str(uuid.uuid4()),
        "question_code": "Q-WRIT-901",
        "skill": "writing",
        "content_group_id": "CG-WRT-AUDIT",
        "topic": "Online Learning",
        "difficulty": "MEDIUM",
        "question_type": "essay",
        "prompt_text": "Discuss online learning vs traditional classrooms.",
        "stimulus_content": "Write at least 150 words.",
        "options": None,
        "answer_key": {"rubric": "IELTS"},
        "explanation": "Rubric note",
        "active_status": True,
        "review_status": "APPROVED",
    })
    base_items.append({
        "id": str(uuid.uuid4()),
        "question_code": "Q-SPK-901",
        "skill": "speaking",
        "content_group_id": "CG-SPK-AUDIT",
        "topic": "Study Habits",
        "difficulty": "MEDIUM",
        "question_type": "interview",
        "prompt_text": "Describe your English study habits.",
        "stimulus_content": "Part 1-2-3 prompts",
        "options": None,
        "answer_key": {"rubric": "IELTS"},
        "explanation": "Rubric note",
        "active_status": True,
        "review_status": "APPROVED",
    })
    for q in base_items:
        IN_MEMORY_QUESTIONS[q["id"]] = q


@pytest.fixture(scope="module")
def engine() -> AssessmentEngine:
    _seed_question_bank()
    eng = AssessmentEngine(client=None)
    eng.client = None  # Force deterministic isolated in-memory mode
    return eng


def test_start_form_anti_leak_and_blueprint(engine: AssessmentEngine):
    res = engine.start_guest_placement(
        email="audit_start@example.com",
        full_name="Audit Start",
        target_band=7.5,
        blueprint_code="BP-QUICK-30M-V1",
    )
    assert res["blueprint_code"] == "BP-QUICK-30M-V1"
    assert res["total_duration_minutes"] == 30
    assert res["session_token"].startswith("gst_")
    serialized = json.dumps(res, ensure_ascii=False)
    for forbidden in ('"answer_key"', '"correct_option"', '"acceptable_answers"', '"option_order_map"', '"explanation"'):
        assert forbidden not in serialized


def test_blank_submission_scores_honestly_and_recommends_foundation(engine: AssessmentEngine):
    start = engine.start_guest_placement(email="blank@example.com", full_name="Blank", target_band=6.5)
    sub = engine.submit_guest_placement(
        session_token=start["session_token"],
        responses={},
        speaking_consent=False,
        speaking_audio_present=False,
        target_band=6.5,
    )
    assert sub["scores"]["writing_band"] <= 2.5
    assert sub["overall_band"] <= 3.0
    assert sub["scores"]["speaking_status"] == "NOT_ASSESSED"
    assert "Foundation" in sub["recommendations"]["best_fit_course"]["title"]


def test_spam_repetition_writing_is_capped_not_inflated(engine: AssessmentEngine):
    start = engine.start_guest_placement(email="spam@example.com", full_name="Spam", target_band=6.5)
    wrt_code = start["sections"]["writing"]["questions"][0]["question_code"]
    sub = engine.submit_guest_placement(
        session_token=start["session_token"],
        responses={wrt_code: ("test " * 160).strip()},
        speaking_consent=False,
        speaking_audio_present=False,
    )
    assert sub["scores"]["writing_band"] <= 3.5


def test_strong_academic_writing_scores_above_6_and_speaking_without_audio_stays_not_assessed(engine: AssessmentEngine):
    start = engine.start_guest_placement(email="strong@example.com", full_name="Strong", target_band=8.0)
    wrt_code = start["sections"]["writing"]["questions"][0]["question_code"]
    spk_code = start["sections"]["speaking"]["questions"][0]["question_code"]
    essay = (
        "Online education has transformed modern universities by making high-quality lectures accessible across geographical boundaries. "
        "First, digital platforms provide remarkable flexibility for working learners who must balance full-time jobs with academic ambitions. "
        "For example, recorded seminars allow students to revisit complex theories at their own pace, which significantly improves comprehension. "
        "However, traditional classrooms remain irreplaceable because face-to-face interaction fosters collaborative problem-solving and immediate feedback. "
        "Furthermore, laboratory experiments require physical presence to develop practical skills. "
        "In conclusion, although online learning offers convenience, a blended model is the most effective approach."
    )
    sub = engine.submit_guest_placement(
        session_token=start["session_token"],
        responses={wrt_code: essay, spk_code: "I practice speaking every day with friends."},
        speaking_consent=True,
        speaking_audio_present=False,
        target_band=8.0,
    )
    assert sub["scores"]["writing_band"] >= 6.0
    assert sub["scores"]["speaking_status"] == "NOT_ASSESSED"
    assert sub["scores"]["speaking_band"] == "NOT_ASSESSED"
    assert sub["recommendations"]["target_band"] == 8.0
    assert "Self-Study" not in json.dumps(sub["recommendations"], ensure_ascii=False)
    assert "ai_self_study" in sub["recommendations"]["pricing_summary"]


def test_reload_preserves_section_results_double_submit_and_claim(engine: AssessmentEngine):
    start = engine.start_guest_placement(email="reload@example.com", full_name="Reload", target_band=4.0)
    tok = start["session_token"]
    sub1 = engine.submit_guest_placement(session_token=tok, responses={}, target_band=4.0)
    sub2 = engine.submit_guest_placement(session_token=tok, responses={}, target_band=4.0)
    assert sub1["overall_band"] == sub2["overall_band"]

    reloaded = engine.get_guest_form(tok)
    assert reloaded["status"] == "SUBMITTED"
    assert reloaded["overall_band"] == sub1["overall_band"]
    assert "section_results" in reloaded
    assert len(reloaded["section_results"]["writing"]["evaluations"]) == 1

    claimed = engine.claim_guest_placement(tok, student_id="11111111-0000-4444-8888-111111110099")
    assert claimed["status"] == "CLAIMED"
