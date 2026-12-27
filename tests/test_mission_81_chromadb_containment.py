"""ZIM-081 ChromaDB Security Containment & Vector Registry Tests."""

import pytest
from services.ai_knowledge import knowledge_service as ks


def test_collection_allowlist_rejects_unapproved_collection():
    with pytest.raises(ValueError, match="allowlist"):
        ks.validate_collection_name("malicious_user_collection")

    with pytest.raises(ValueError, match="allowlist"):
        ks.retrieve_ielts_knowledge(
            "IELTS writing coherence",
            collection_name="arbitrary_injected_collection",
        )


def test_vector_containment_posture():
    status = ks.get_vector_containment_status()
    assert status["local_persistent_client_only"] is True
    assert status["http_client_disabled"] is True
    assert status["collection_allowlist_enforced"] is True
    assert status["untrusted_embedding_fn_blocked"] is True
    assert status["trust_remote_code_disabled"] is True
    assert "zimweb_ielts_knowledge_local" in status["allowed_collections"]


def test_local_retrieval_still_functional_after_containment():
    res = ks.retrieve_ielts_knowledge(
        "IELTS Speaking Part 2 cue card strategies",
        top_k=5,
        collection_name="zimweb_ielts_knowledge_local",
    )
    assert res["status"] == "VERIFIED"
    assert len(res["results"]) > 0
    assert res["router_telemetry"]["collection_used"] == "zimweb_ielts_knowledge_local"
