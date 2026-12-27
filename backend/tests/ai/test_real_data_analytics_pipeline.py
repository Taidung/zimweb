"""End-to-End Tests for Real Data Source Registry, Ingestion Pipeline & Analytics API
(MISSION: ZIM-REAL-DATA-ANALYTICS-AND-AGENT-INTELLIGENCE-01).
"""

from contextlib import contextmanager
from fastapi.testclient import TestClient

from services.ai_knowledge.analytics_and_data_service import (
    ANALYTICS_STORE,
    get_admin_analytics,
    get_data_source_registry,
    get_student_analytics,
    get_teacher_analytics,
    ingest_learning_records,
)
from services.ai_knowledge.app import app, get_optional_current_user, require_admin
from services.ai_knowledge.auth_service import UserProfile

client = TestClient(app)


@contextmanager
def as_admin():
    adm = UserProfile(id="adm-1", email="admin@zimweb.vn", full_name="Admin", roles=["admin"])
    app.dependency_overrides[require_admin] = lambda: adm
    app.dependency_overrides[get_optional_current_user] = lambda: adm
    try:
        yield
    finally:
        app.dependency_overrides.pop(require_admin, None)
        app.dependency_overrides.pop(get_optional_current_user, None)


def test_data_source_registry_verifies_curated_sha256_and_categories():
    sources = get_data_source_registry()
    by_id = {s["source_id"]: s for s in sources}
    assert by_id["src_ielts_curated_384d"]["validation_status"] == "VERIFIED"
    assert by_id["src_ielts_curated_384d"]["record_count"] == 1061
    assert by_id["src_ielts_curated_384d"]["sha256"] is not None
    assert by_id["src_demo_cohort_qa"]["data_category"] == "DEMO"


def test_ingestion_validates_deduplicates_and_rejects_invalid_records():
    batch = [
        {"student_id": "stu-real-1", "skill": "reading", "score": 6.5, "provenance": "OBJECTIVE_KEY", "recorded_at": "2026-11-27"},
        {"student_id": "stu-real-1", "skill": "reading", "score": 6.5, "provenance": "OBJECTIVE_KEY", "recorded_at": "2026-11-27"},  # duplicate
        {"student_id": "stu-real-1", "skill": "invalid_skill", "score": 7.0, "provenance": "OBJECTIVE_KEY"},  # invalid
        {"student_id": "stu-real-1"},  # missing fields
    ]
    res = ingest_learning_records(batch, source_id="src_test_batch", is_demo=False)
    assert res["accepted_count"] == 1
    assert res["duplicate_count"] == 1
    assert res["rejected_count"] == 2


def test_demo_and_real_data_separation_and_live_mutation():
    # Default include_demo=False excludes DEMO records
    real_only = get_admin_analytics(include_demo=False)
    assert real_only["data_scope"] == "REAL_ONLY"
    assert real_only["status"] == "INSUFFICIENT_DATA"

    # include_demo=True shows controlled DEMO cohort
    with_demo = get_admin_analytics(include_demo=True)
    assert with_demo["status"] == "OK"
    assert with_demo["total_records"] >= 4
    assert with_demo["skill_breakdown"]["writing"]["avg_estimated_or_graded"] == 5.5

    # Teacher analytics scoped to assigned class only
    t_assigned = get_teacher_analytics({"IELTS-DEMO-QA"}, include_demo=True)
    assert "demo-stu-01" in t_assigned["at_risk_students"]
    t_unassigned = get_teacher_analytics({"OTHER-CLASS"}, include_demo=True)
    assert t_unassigned["status"] == "INSUFFICIENT_DATA"

    # Student analytics strictly scoped to student_id & preserves NOT_ASSESSED for Speaking
    s_demo = get_student_analytics("demo-stu-01", include_demo=True)
    assert s_demo["skills"]["speaking"]["provenance"] == "NOT_ASSESSED"


def test_fastapi_analytics_endpoints_enforce_rbac():
    # Unauthenticated student analytics -> 401
    assert client.get("/api/v1/analytics/student").status_code == 401

    # Admin endpoints with verified Admin -> 200
    with as_admin():
        r_src = client.get("/api/v1/analytics/data-sources")
        assert r_src.status_code == 200
        assert len(r_src.json()["sources"]) >= 3

        r_adm = client.get("/api/v1/analytics/admin?include_demo=true")
        assert r_adm.status_code == 200
        assert r_adm.json()["status"] == "OK"
