"""Deep audit tests for Zero-Cost Free-Tier Quota Guard, Concurrency, Cache Isolation & AI Integrity (Mission 08)."""

from concurrent.futures import ThreadPoolExecutor
from unittest.mock import MagicMock

from services.ai_knowledge.free_tier_guard import (
    resolve_free_tier_model,
    SlidingWindowQuotaGuard,
    PublicConsultationCache,
    GEMINI_RPM_GUARD,
    PUBLIC_CONSULTATION_CACHE,
)
from services.ai_knowledge.consultation_service import (
    ConsultationChatRequest,
    process_consultation_message,
)


def test_1_to_3_rpm_limit_concurrency_and_window_reset(monkeypatch):
    # 1 & 2: Concurrent requests never exceed max_rpm
    guard = SlidingWindowQuotaGuard(max_rpm=5, window_seconds=60)
    with ThreadPoolExecutor(max_workers=12) as pool:
        results = list(pool.map(lambda _: guard.try_acquire(), range(20)))
    assert results.count(True) == 5
    assert results.count(False) == 15

    # 3: Sliding-window reset after window_seconds
    t = [100.0]
    monkeypatch.setattr("services.ai_knowledge.free_tier_guard.time.monotonic", lambda: t[0])
    w_guard = SlidingWindowQuotaGuard(max_rpm=2, window_seconds=60)
    assert w_guard.try_acquire() is True
    assert w_guard.try_acquire() is True
    assert w_guard.try_acquire() is False
    t[0] = 161.0
    assert w_guard.try_acquire() is True


def test_8_9_15_free_tier_allowlist_and_no_paid_fallback(monkeypatch):
    monkeypatch.setenv("ALLOW_PAID_GEMINI", "false")
    assert resolve_free_tier_model("gemini-2.5-flash") == "gemini-2.5-flash"
    assert resolve_free_tier_model("gemini-2.5-pro") == "gemini-2.5-flash"
    assert resolve_free_tier_model("gemini-1.5-pro") == "gemini-2.5-flash"
    assert resolve_free_tier_model("gpt-4o") == "gemini-2.5-flash"


def test_10_to_13_cache_ttl_eviction_and_zero_user_context_leakage(monkeypatch):
    t = [1000.0]
    monkeypatch.setattr("services.ai_knowledge.free_tier_guard.time.monotonic", lambda: t[0])
    cache = PublicConsultationCache(max_entries=128, ttl_seconds=600)

    # 11: Eviction above 128 entries
    for i in range(130):
        cache.set(f"query {i}", {"reply": f"r{i}", "status": "ANSWERED", "cited_sources": [], "confidence": 0.9}, False)
    assert cache.get("query 0", False) is None
    assert cache.get("query 1", False) is None
    assert cache.get("query 129", False) is not None

    # 10: TTL 600s expiration
    t[0] = 1601.0
    assert cache.get("query 129", False) is None

    # 12 & 13: Never caches user_context & no cross-account leakage
    payload = {"reply": "Public answer", "status": "ANSWERED", "cited_sources": [], "confidence": 0.9}
    cache.set("How to write Task 2?", payload, has_user_context=True)
    assert cache.get("How to write Task 2?", has_user_context=False) is None
    cache.set("How to write Task 2?", payload, has_user_context=False)
    assert cache.get("how to write task 2?", has_user_context=False) is not None
    assert cache.get("How to write Task 2?", has_user_context=True) is None


def test_4_to_7_14_quota_429_resource_exhausted_timeout_network_and_rag_fallback(monkeypatch):
    sample_rag = {
        "results": [
            {
                "document_id": "IELTS Writing Guide",
                "page_start": 12,
                "source_text": "Use a clear four-paragraph structure for Task 2 essays.",
            }
        ]
    }
    monkeypatch.setattr(
        "services.ai_knowledge.consultation_service.retrieve_ielts_knowledge",
        lambda *a, **kw: sample_rag,
    )

    for exc_msg, expected_status in [
        ("429 Too Many Requests", "QUOTA_EXCEEDED"),
        ("RESOURCE_EXHAUSTED: quota exceeded", "QUOTA_EXCEEDED"),
        ("ReadTimeoutError: timed out", "RAG_FALLBACK"),
        ("ConnectionError: network unreachable", "RAG_FALLBACK"),
    ]:
        PUBLIC_CONSULTATION_CACHE.clear()
        GEMINI_RPM_GUARD.reset()
        mock_client = MagicMock()
        mock_client.models.generate_content.side_effect = RuntimeError(exc_msg)
        monkeypatch.setattr(
            "services.ai_knowledge.consultation_service.get_gemini_client",
            lambda: mock_client,
        )

        res = process_consultation_message(
            ConsultationChatRequest(message="Explain cohesive devices in Task 2")
        )
        assert res.status == expected_status
        assert res.execution_mode == expected_status
        assert res.used_llm is False
        assert res.used_rag is True
        assert res.model_used is None
        assert len(res.cited_sources) == 1
        # Must explicitly label fallback/quota, never pretend to be AI-generated
        assert "[Hạn mức AI miễn phí" in res.reply or "[Phản hồi trực tiếp từ kho học liệu chuẩn]" in res.reply
