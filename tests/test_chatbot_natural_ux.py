"""Tests for natural Vietnamese greeting, typo/accent-tolerant pricing, and budget filtering."""

from services.ai_knowledge.consultation_service import (
    ConsultationChatRequest,
    process_consultation_message,
)


def test_01_short_greeting_returns_natural_direct_reply():
    for msg in ("hi", "hello", "xin chào", "chào ad"):
        res = process_consultation_message(ConsultationChatRequest(message=msg))
        assert res.status == "ANSWERED"
        assert res.intent == "GREETING"
        assert res.execution_mode == "GREETING_DIRECT"
        assert res.used_llm is False
        assert "Chào bạn" in res.reply


def test_02_lowest_priced_course_handles_typo_without_tone_mark():
    res = process_consultation_message(
        ConsultationChatRequest(message="tham khảo khóa học giá thấp nhât")
    )
    assert res.status == "ANSWERED"
    assert res.intent == "PRICING_LOOKUP"
    assert "IELTS Foundation" in res.reply
    assert "3.490.000đ" in res.reply
    assert "13.490.000đ" not in res.reply


def test_03_highest_priced_course_accent_insensitive():
    res = process_consultation_message(
        ConsultationChatRequest(message="khoa hoc dat nhat la gi?")
    )
    assert res.status == "ANSWERED"
    assert res.intent == "PRICING_LOOKUP"
    assert "IELTS Master" in res.reply
    assert "13.490.000đ" in res.reply
    assert "IELTS Foundation" not in res.reply


def test_04_budget_filter_under_5_million():
    res = process_consultation_message(
        ConsultationChatRequest(message="khóa học dưới 5 triệu")
    )
    assert res.status == "ANSWERED"
    assert res.intent == "PRICING_LOOKUP"
    assert "IELTS Foundation" in res.reply
    assert "IELTS Pre-Intermediate" in res.reply
    assert "IELTS Master" not in res.reply
