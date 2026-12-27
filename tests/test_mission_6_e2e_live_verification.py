# ==============================================================================
# ZIM WEB — MISSION 6 OPERATIONAL VERIFICATION & E2E LIVE JOURNEYS TEST SUITE
# Verifies Student, Teacher, and Admin live operational journeys against Supabase Cloud
# and FastAPI application layer services.
# ==============================================================================

import os
import sys
import pytest
from datetime import datetime
from fastapi.testclient import TestClient

pytestmark = pytest.mark.live

# Ensure workspace root is in path
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), "..")))

from services.ai_knowledge.app import app

client = TestClient(app)

@pytest.fixture(autouse=True)
def clean_dependency_overrides():
    app.dependency_overrides.clear()
    yield
    app.dependency_overrides.clear()

# ------------------------------------------------------------------------------
# JOURNEY A: STUDENT OPERATIONAL FLOW
# ------------------------------------------------------------------------------

def test_journey_a_student_profile_and_writing_evaluation():
    """Verify Student Portal AI Writing Evaluation on student submission."""
    student_headers = {
        "Authorization": "Bearer token_usr_student_01",
        "X-User-Id": "usr_student_01",
        "X-User-Role": "student"
    }

    # 1. Verify health & readiness
    res_health = client.get("/healthz")
    assert res_health.status_code == 200
    assert res_health.json()["status"].upper() == "HEALTHY"

    # 2. Verify AI Writing Evaluation on live student submission
    eval_req = {
        "task_type": "TASK_2_ESSAY",
        "prompt_text": "Some people believe that university education should be free for all students.",
        "student_essay": "Free university education offers substantial benefits for national growth. Higher education provides essential skills for modern economies. However, high costs often prevent underprivileged youths from reaching their potential. Therefore, government funding is necessary to secure equitable progress for society."
    }
    res_eval = client.post("/api/v1/tutor/evaluate-writing", json=eval_req, headers=student_headers)
    assert res_eval.status_code == 200
    data = res_eval.json()
    assert "overall_estimated_band" in data
    assert 4.0 <= data["overall_estimated_band"] <= 9.0
    assert "criteria_scores" in data
    assert "strengths" in data
    assert "weaknesses" in data


# ------------------------------------------------------------------------------
# JOURNEY B: TEACHER SUPERVISION & SCORE OVERRIDE AUDIT
# ------------------------------------------------------------------------------

def test_journey_b_teacher_supervision_and_intervention():
    """Verify Teacher Portal reviews submissions, records score override and pedagogical notes with audit trail."""
    teacher_headers = {
        "Authorization": "Bearer token_usr_teacher_01",
        "X-User-Id": "usr_teacher_01",
        "X-User-Role": "teacher"
    }

    intervention_payload = {
        "student_id": "f693aeb2-b578-46e4-9743-d7c5ae7174bc",
        "class_id": "aaaaaaaa-5565-4444-8888-aaaaaaaaaaaa",
        "intervention_type": "SCORE_OVERRIDE",
        "teacher_decision": {
            "original_score": 5.5,
            "approved_score": 6.0,
            "teacher_comment": "Học viên thể hiện cấu trúc mở bài 2 câu chuẩn xác. Khuyến khích cải thiện liên kết đoạn."
        },
        "audited_reason": "Học viên thể hiện lập luận vượt trội trong phiên thảo luận lớp học trực tiếp.",
        "original_ai_recommendation": {
            "band": 5.5,
            "criteria": {"task_response": 5.5, "coherence_cohesion": 5.5}
        }
    }

    res = client.post("/api/v1/academic-intelligence/intervention", json=intervention_payload, headers=teacher_headers)
    assert res.status_code == 200
    data = res.json()
    assert "id" in data
    assert data["student_id"] == "f693aeb2-b578-46e4-9743-d7c5ae7174bc"
    assert data["audited_reason"] == intervention_payload["audited_reason"]


# ------------------------------------------------------------------------------
# JOURNEY C: ADMIN CLASS SCHEDULING & AI ALLOCATION REVIEW
# ------------------------------------------------------------------------------

def test_journey_c_admin_allocation_proposal_and_approval():
    """Verify Admin Portal reviews AI allocation proposals and acts as authoritative human approval gate."""
    student_headers = {
        "Authorization": "Bearer token_usr_student_01",
        "X-User-Id": "usr_student_01",
        "X-User-Role": "student"
    }
    admin_headers = {
        "Authorization": "Bearer token_usr_admin_01",
        "X-User-Id": "usr_admin_01",
        "X-User-Role": "admin"
    }

    # 1. AI generates allocation recommendation for student
    recommend_payload = {
        "student_id": "f693aeb2-b578-46e4-9743-d7c5ae7174bc",
        "course_id": "caaaaaaa-1111-4444-8888-111111111111",
        "preferred_time_windows": [{"day_of_week": "MONDAY", "start_time": "19:00", "end_time": "21:00"}]
    }
    res_rec = client.post("/api/v1/classes/ai-allocation/recommend", json=recommend_payload, headers=student_headers)
    assert res_rec.status_code == 200
    rec_data = res_rec.json()
    rec_id = rec_data["id"]
    assert rec_data["status"] == "PROPOSED"

    # 2. Admin lists pending proposals
    res_list = client.get("/api/v1/classes/ai-allocation/proposals", headers=admin_headers)
    assert res_list.status_code == 200
    proposals = res_list.json()
    assert isinstance(proposals, list)
    assert any(p["id"] == rec_id for p in proposals)

    # 3. Admin reviews allocation (Approve proposal)
    review_payload = {
        "recommendation_id": rec_id,
        "admin_id": "usr_admin_01",
        "decision": "APPROVE",
        "override_class_id": None
    }
    res_review = client.post("/api/v1/classes/ai-allocation/review", json=review_payload, headers=admin_headers)
    assert res_review.status_code == 200
    data = res_review.json()
    assert "APPROVED" in data["status"]
    assert data["recommendation_id"] == rec_id


# ------------------------------------------------------------------------------
# JOURNEY D: SECURITY ISOLATION & RBAC AUTHORIZATION GATES
# ------------------------------------------------------------------------------

def test_journey_d_security_and_rbac_isolation():
    """Verify cross-role security boundaries: Student cannot access Teacher/Admin endpoints."""
    student_headers = {
        "Authorization": "Bearer token_usr_student_01",
        "X-User-Id": "usr_student_01",
        "X-User-Role": "student"
    }

    # 1. Student attempting Teacher intervention endpoint -> 403 Forbidden
    res_forbidden_teacher = client.post(
        "/api/v1/academic-intelligence/intervention",
        json={
            "student_id": "f693aeb2-b578-46e4-9743-d7c5ae7174bc",
            "class_id": "aaaaaaaa-5565-4444-8888-aaaaaaaaaaaa",
            "intervention_type": "SCORE_OVERRIDE",
            "teacher_decision": {},
            "audited_reason": "Unauthorized attempt"
        },
        headers=student_headers
    )
    assert res_forbidden_teacher.status_code == 403

    # 2. Student attempting Admin proposals endpoint -> 403 Forbidden
    res_forbidden_admin = client.get("/api/v1/classes/ai-allocation/proposals", headers=student_headers)
    assert res_forbidden_admin.status_code == 403

    # 3. Unauthenticated request -> 401 Unauthorized
    res_unauth = client.get("/api/v1/classes/ai-allocation/proposals")
    assert res_unauth.status_code == 401
