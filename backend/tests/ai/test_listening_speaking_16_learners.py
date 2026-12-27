"""Regression & Acceptance Tests for 16-Learner / 2-Teacher Scenario + Listening & Speaking Engines."""

from services.ai_knowledge.listening_speaking_ops_engine import (
    ListeningQuestion,
    build_16_learner_2_teacher_scenario,
    compare_speaking_attempts,
    evaluate_speaking_attempt,
    score_listening_submission,
)


def test_16_learner_2_teacher_scenario_integrity():
    sc = build_16_learner_2_teacher_scenario()
    assert sc["is_demo"] is True
    assert len(sc["teachers"]) == 2
    assert len(sc["classes"]) == 2
    assert len(sc["learners"]) == 16
    assert all(l["is_demo"] is True for l in sc["learners"])
    assert all(len(c["skills"]) == 4 and c["capacity"] == 8 for c in sc["classes"])
    archetypes = {l["archetype"] for l in sc["learners"]}
    for req in (
        "weak_listening",
        "strong_listening_weak_speaking",
        "repeated_grammar_errors",
        "vocabulary_limitations",
        "improving_after_remedial",
        "unchanged_performance",
        "requires_teacher_intervention",
    ):
        assert req in archetypes


def test_listening_scoring_normalization_variants_and_no_invented_timestamps():
    qs = [
        ListeningQuestion("q1", "form_completion", "Write the colour", ["colour", "color"], "UK/US spelling accepted.", "src_1", "sec1.mp3", "00:42"),
        ListeningQuestion("q2", "multiple_choice", "Choose A, B, or C", ["B"], "Speaker rejects A as distractor.", "src_1", "sec1.mp3", None),
        ListeningQuestion("q3", "sentence_completion", "Maximum guests", ["15", "fifteen"], "Mentioned as fifteen guests.", "src_1", "sec1.mp3", "01:18"),
    ]
    res = score_listening_submission(qs, {"q1": "  Color! ", "q2": "A", "q3": "FIFTEEN"})
    assert res["raw_score"] == 2
    assert res["total_questions"] == 3
    assert res["provenance"] == "OBJECTIVE_KEY"
    assert res["details"][0]["is_correct"] is True
    assert res["details"][0]["audio_timestamp"] == "00:42"
    assert res["details"][1]["is_correct"] is False
    assert res["details"][1]["audio_timestamp"] is None  # Never invented
    assert "multiple_choice" in res["mistake_types"]


def test_speaking_audio_validation_actionable_correction_and_attempt_comparison():
    # Invalid audio format rejected
    bad = evaluate_speaking_attempt("Hello", audio_mime_type="application/pdf", audio_size_bytes=500)
    assert bad["status"] == "INVALID_AUDIO_FORMAT"

    # Empty audio rejected
    empty = evaluate_speaking_attempt("Hello", audio_mime_type="audio/webm", audio_size_bytes=0)
    assert empty["status"] == "EMPTY_AUDIO"

    # Attempt 1: filler words + subject-verb error + no audio -> Pronunciation LIMITED_OR_NOT_ASSESSED
    a1 = evaluate_speaking_attempt("Um, like, he go to school every day, uh, because it is good.")
    assert a1["status"] == "COMPLETED"
    assert a1["criteria"]["Pronunciation"]["status"] == "LIMITED_OR_NOT_ASSESSED"
    assert a1["mistake_count"] >= 2

    # Attempt 2: improved with real audio -> Pronunciation AUDIO_FEATURES_ANALYZED
    a2 = evaluate_speaking_attempt(
        "He regularly attends university classes because they help him build strong academic writing skills.",
        audio_mime_type="audio/webm",
        audio_size_bytes=48000,
        audio_duration_sec=6.0,
    )
    assert a2["criteria"]["Pronunciation"]["status"] == "AUDIO_FEATURES_ANALYZED"
    diff = compare_speaking_attempts(a1, a2)
    assert diff["improved"] is True
    assert diff["mistake_reduction"] > 0
    assert diff["filler_reduction"] > 0
