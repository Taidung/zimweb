"""Mission 09 Educational Intelligence & Personalized Learning Evaluation Suite."""

from types import SimpleNamespace
from services.ai_knowledge.models import (
    UserProfile,
    SpeakingEvaluationRequest,
    WritingEvaluationRequest,
    QuestionExplanationRequest,
)
from services.ai_knowledge.tutor_service import (
    evaluate_speaking,
    evaluate_writing,
    explain_question,
)
from services.ai_knowledge.recommendation_service import generate_recommendations


TEST_USER = UserProfile(id="std_eval_01", email="eval@zimweb.vn", full_name="Eval Student", role="student", auth_token="test-token")


def test_speaking_all_required_profiles_and_not_assessed_pronunciation():
    # 1. Short response
    short_res = evaluate_speaking(
        TEST_USER,
        SpeakingEvaluationRequest(part="PART_1", topic="Hometown", student_transcript="My hometown is Hanoi and it is nice."),
    )
    assert short_res.criteria_scores.pronunciation == "NOT_ASSESSED"
    assert any("ngắn" in w.lower() for w in short_res.weaknesses)

    # 2. Long, well-structured response
    long_text = (
        "Well, honestly, looking back at my hometown of Da Nang, it has transformed into a captivating and memorable coastal city. "
        "When I was a child, the streets used to be quiet, although nowadays tourism brings significant economic growth. "
        "As a matter of fact, I would say the balance between modern infrastructure and natural beaches makes it truly rewarding for residents and visitors alike. "
        "In the future, I believe sustainable planning will remain pivotal for preserving its charm."
    )
    long_res = evaluate_speaking(
        TEST_USER,
        SpeakingEvaluationRequest(part="PART_2", topic="Describe your hometown", student_transcript=long_text),
    )
    assert long_res.criteria_scores.fluency_coherence >= 6.5
    assert long_res.criteria_scores.pronunciation == "NOT_ASSESSED"

    # 3. Repetitive vocabulary & fillers
    rep_res = evaluate_speaking(
        TEST_USER,
        SpeakingEvaluationRequest(
            part="PART_1",
            topic="Reading books",
            student_transcript="Um I like books because books are good and books help me learn books every day with books.",
        ),
    )
    assert any("lặp" in w.lower() or "đệm" in w.lower() for w in rep_res.weaknesses)

    # 4. Fluent but grammatically inaccurate
    inacc_res = evaluate_speaking(
        TEST_USER,
        SpeakingEvaluationRequest(
            part="PART_2",
            topic="A memorable trip",
            student_transcript="Honestly, when I visit Da Nang last year, the weather was very good and I am agree that it was fun.",
        ),
    )
    assert inacc_res.criteria_scores.grammatical_range_accuracy <= 5.5
    assert any("ngữ pháp" in w.lower() or "thì" in w.lower() for w in inacc_res.weaknesses)

    # 5. Off-topic response
    off_res = evaluate_speaking(
        TEST_USER,
        SpeakingEvaluationRequest(
            part="PART_3",
            topic="Environmental conservation",
            student_transcript="I really enjoy playing football with my friends on Sunday afternoon at the local stadium.",
        ),
    )
    assert any("chủ đề" in w.lower() for w in off_res.weaknesses)


def test_reading_and_listening_explainer_evidence_and_insufficient_state():
    # With passage evidence & contrast/negation
    res_with_passage = explain_question(
        TEST_USER,
        QuestionExplanationRequest(
            skill="reading",
            question_type="True/False/Not Given",
            question_text="The government funded the entire solar project.",
            options=["TRUE", "FALSE", "NOT GIVEN"],
            correct_answer="FALSE",
            student_answer="NOT GIVEN",
            context_passage="The initial solar research was financed by private investors, whereas government grants were declined.",
        ),
    )
    assert res_with_passage.passage_evidence is not None
    assert "private investors" in res_with_passage.passage_evidence
    assert "Quy tắc vàng" in res_with_passage.recommended_strategy

    # Without passage/transcript -> explicit insufficient-evidence notice, no fabricated quote
    res_no_passage = explain_question(
        TEST_USER,
        QuestionExplanationRequest(
            skill="listening",
            question_type="Multiple Choice",
            question_text="What time does the library close?",
            options=["5 PM", "6 PM", "7 PM"],
            correct_answer="6 PM",
            student_answer="5 PM",
            context_passage=None,
        ),
    )
    assert res_no_passage.passage_evidence is None
    assert "Chưa có đoạn văn/transcript" in res_no_passage.core_explanation
    assert "Quy tắc vàng (Listening)" in res_no_passage.recommended_strategy


def test_writing_task1_task2_separation_and_grammar_detection():
    t1_no_overview = evaluate_writing(
        TEST_USER,
        WritingEvaluationRequest(
            task_type="TASK_1_ACADEMIC",
            prompt_text="Summarize the chart.",
            student_essay="The chart shows energy consumption in 2010 and 2020. Coal was 40 percent and solar was 10 percent.",
        ),
    )
    assert any("Overview" in w for w in t1_no_overview.weaknesses)

    t2_grammar = evaluate_writing(
        TEST_USER,
        WritingEvaluationRequest(
            task_type="TASK_2_ESSAY",
            prompt_text="Discuss education funding.",
            student_essay="I am agree that informations about funding should be public. Although costs are high, education is vital.",
        ),
    )
    assert any("agree" in c["explanation"].lower() or "không đếm được" in c["explanation"].lower() for c in t2_grammar.sample_corrections)


def test_personalized_learning_engine_traceability_and_isolation():
    u1 = SimpleNamespace(id="std_trace_01")
    u2 = SimpleNamespace(id="std_trace_02")
    r1 = generate_recommendations(u1)
    r2 = generate_recommendations(u2)
    assert r1.student_id == "std_trace_01"
    assert r2.student_id == "std_trace_02"
    assert len(r1.recommendations) >= 2
    practice_rec = next(r for r in r1.recommendations if r.type == "PRACTICE")
    assert "strongest_skill" in practice_rec.data_evidence
    assert "next_milestone" in practice_rec.data_evidence
