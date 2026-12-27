import pytest
from services.ai_knowledge.knowledge_service import build_rag_context
from services.ai_knowledge.token_optimizer import (
    deduplicate_rag_chunks,
    route_model_for_task,
    trim_conversation_history,
)


def test_rag_deduplication_saves_tokens_and_merges_cross_source_citations():
    chunks = [
        {"content": "IELTS Writing Task 2 requires a clear thesis statement and coherent body paragraphs.", "source": "zim_writing_guide.pdf", "page": 12},
        {"content": "  ielts writing task 2 requires a clear thesis statement and coherent body paragraphs. ", "source": "cambridge_ielts_18.pdf", "page": 88},
        {"content": "Cohesion and Coherence evaluates logical paragraphing and cohesive devices.", "source": "ielts_band_descriptors.pdf", "page": 4},
        {"content": "Lexical Resource assesses range, accuracy, and collocation precision.", "source": "ielts_band_descriptors.pdf", "page": 5},
    ]
    kept, metrics = deduplicate_rag_chunks(chunks, max_tokens=1600)

    assert metrics["before_chunks"] == 4
    assert metrics["after_chunks"] == 3
    assert metrics["duplicates_removed"] == 1
    assert metrics["citations_merged"] == 1
    assert metrics["saved_tokens"] > 0
    assert ("cambridge_ielts_18.pdf", 88) in kept[0]["additional_sources"]


def test_runtime_build_rag_context_deduplicates_and_preserves_all_sources():
    results = [
        {"filename": "zim_guide.pdf", "page_start": 10, "source_text": "Use topic sentences to open every IELTS body paragraph clearly."},
        {"filename": "ielts_rubric.pdf", "page_start": 3, "source_text": "Use topic sentences to open every IELTS body paragraph clearly."},
        {"filename": "zim_guide.pdf", "page_start": 15, "source_text": "Avoid memorized templates in Task 2 essays."},
    ]
    ctx = build_rag_context(results)
    assert ctx.count("Use topic sentences to open every IELTS body paragraph clearly.") == 1
    assert "zim_guide.pdf - trang 10" in ctx
    assert "ielts_rubric.pdf - trang 3" in ctx
    assert "zim_guide.pdf - trang 15" in ctx


def test_conversation_history_strict_user_isolation_and_windowing():
    history = [
        {"user_id": "student-1", "role": "user", "content": f"Turn {i}: Explain IELTS Reading True/False/Not Given strategy in detail."}
        for i in range(14)
    ] + [
        {"user_id": None, "role": "user", "content": "UNTAGGED CLIENT MESSAGE MUST BE REJECTED"},
        {"user_id": "student-2", "role": "user", "content": "PRIVATE OTHER STUDENT DATA MUST NOT LEAK"},
    ]

    trimmed, metrics = trim_conversation_history(history, user_id="student-1", max_turns=6, max_tokens=1200)
    assert metrics["before_messages"] == 14
    assert metrics["after_messages"] == 6
    assert metrics["saved_tokens"] > 0
    assert all(m.get("user_id") == "student-1" for m in trimmed)
    assert not any("UNTAGGED CLIENT MESSAGE" in m["content"] for m in trimmed)
    assert not any("PRIVATE OTHER STUDENT DATA" in m["content"] for m in trimmed)

    with pytest.raises(ValueError):
        trim_conversation_history(history, user_id="")


def test_model_routing_preserves_high_stakes_assessment_quality():
    assert route_model_for_task("classification") == "gemini-2.5-flash-lite"
    assert route_model_for_task("navigation") == "gemini-2.5-flash-lite"
    assert route_model_for_task("faq") == "gemini-2.5-flash-lite"
    assert route_model_for_task("writing_assessment") == "gemini-2.5-flash"
    assert route_model_for_task("speaking_assessment") == "gemini-2.5-flash"
    assert route_model_for_task("ielts_tutor") == "gemini-2.5-flash"
