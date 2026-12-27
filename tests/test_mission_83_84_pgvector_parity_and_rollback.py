"""ZIM-083 & ZIM-084: pgvector Parity, Failure Simulation & Rollback Tests."""

import os
from unittest.mock import patch
import pytest

pytestmark = pytest.mark.live

from services.ai_knowledge import knowledge_service as ks


def test_pgvector_backend_returns_verified_results():
    res = ks.retrieve_ielts_knowledge(
        "IELTS Speaking Part 2 cue card",
        top_k=5,
        collection_name="zimweb_ielts_knowledge_local",
        backend="pgvector",
    )
    assert res["status"] == "VERIFIED"
    assert res["router_telemetry"]["backend_used"] == "pgvector"
    assert res["router_telemetry"]["requested_backend"] == "pgvector"
    assert res["router_telemetry"]["actual_backend"] == "pgvector"
    assert res["router_telemetry"]["request_id"]
    assert res["router_telemetry"]["latency_ms"] >= 0
    assert len(res["results"]) == 5


def test_pgvector_unavailable_gracefully_rolls_back_to_chroma():
    with patch.object(ks, "_retrieve_from_pgvector", side_effect=TimeoutError("Simulated Supabase DB timeout")):
        res = ks.retrieve_ielts_knowledge(
            "IELTS Writing Task 2 coherence",
            top_k=5,
            collection_name="zimweb_ielts_knowledge_local",
            backend="pgvector",
        )
    assert res["status"] == "VERIFIED"
    assert len(res["results"]) == 5
    assert res["router_telemetry"]["fallback_used"] is True
    assert res["router_telemetry"]["requested_backend"] == "pgvector"
    assert res["router_telemetry"]["actual_backend"] == "chroma"
    assert "TimeoutError" in (res["router_telemetry"]["error_details"] or "")
    assert "pgvector unavailable" in (res["router_telemetry"]["fallback_reason"] or "")


def test_invalid_vector_dimension_rejected_by_pgvector_helper():
    with pytest.raises(ValueError, match="Invalid vector dimension"):
        ks._retrieve_from_pgvector(
            target_collection="zimweb_ielts_knowledge_local",
            query_vector=[0.1, 0.2, 0.3],  # wrong dim (3 != 384)
            top_k=5,
            effective_skill=None,
            intent={"skill": "IELTS_GENERAL", "confidence": 0.5},
            embedding_provider="local_onnx",
            embedding_model="all-MiniLM-L6-v2",
            fallback_used=False,
            fallback_reason=None,
            search_mode="dense",
        )


def test_env_backend_switch_and_rollback_preserves_chroma_counts(monkeypatch):
    monkeypatch.setenv("RAG_BACKEND", "pgvector")
    pg_res = ks.retrieve_ielts_knowledge(
        "IELTS Reading skimming and scanning",
        top_k=3,
        collection_name="zimweb_ielts_knowledge_local",
    )
    assert pg_res["router_telemetry"]["backend_used"] == "pgvector"

    # Rollback to chroma
    monkeypatch.setenv("RAG_BACKEND", "chroma")
    ch_res = ks.retrieve_ielts_knowledge(
        "IELTS Reading skimming and scanning",
        top_k=3,
        collection_name="zimweb_ielts_knowledge_local",
    )
    assert ch_res["status"] == "VERIFIED"
    assert len(ch_res["results"]) == 3
    assert ks.chroma_client().get_collection("zimweb_ielts_knowledge_local").count() == 1061
