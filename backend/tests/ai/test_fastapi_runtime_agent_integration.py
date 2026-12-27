"""Live FastAPI Runtime Integration Tests for All 6 Product AI Agents
(MISSION: ZIM-PRODUCT-AGENT-RUNTIME-INTEGRATION-ACCEPTANCE-01).

Proves actual HTTP execution through FastAPI app.py -> permission_policy -> agent_core -> skill_registry -> consultation_service.
"""

from fastapi.testclient import TestClient
from services.ai_knowledge.app import app

client = TestClient(app)


def test_fastapi_agents_registry_enforces_guest_visibility_and_registers_all_six():
    from services.ai_knowledge.agent_core import AGENT_SPECIFICATIONS

    for expected in (
        "admission_agent",
        "ielts_tutor_agent",
        "learning_coach_agent",
        "teacher_assistant_agent",
        "assessment_agent",
        "admin_assistant_agent",
    ):
        assert expected in AGENT_SPECIFICATIONS

    # Unauthenticated guest sees ONLY guest-authorized agents (never teacher/admin/coach)
    res = client.get("/api/v1/agents/registry")
    assert res.status_code == 200
    body = res.json()
    agents = body.get("agents", body)
    agent_ids = {a["agent_id"] for a in agents} if isinstance(agents, list) else set(agents.keys())
    assert agent_ids == {"admission_agent", "assessment_agent", "ielts_tutor_agent"}


def test_fastapi_agents_invoke_enforces_backend_rbac_on_teacher_and_admin():
    # Unauthenticated/guest caller attempting admin_assistant_agent -> MUST be 403 Forbidden
    res_admin = client.post(
        "/api/v1/agents/invoke",
        json={"agent_id": "admin_assistant_agent", "skill_name": "get_admin_metrics_summary", "params": {}},
    )
    assert res_admin.status_code == 403

    # Unauthenticated/guest caller attempting teacher_assistant_agent -> MUST be 403 Forbidden
    res_teacher = client.post(
        "/api/v1/agents/invoke",
        json={"agent_id": "teacher_assistant_agent", "skill_name": "get_teacher_class_summary", "params": {}},
    )
    assert res_teacher.status_code == 403


def test_fastapi_consultation_chat_handles_vietnamese_followup_pricing():
    res = client.post(
        "/api/v1/consultation/chat",
        json={"message": "thế giá khóa đó là bao nhiêu", "conversation_id": "conv_runtime_test"},
    )
    assert res.status_code == 200
    data = res.json()
    assert data.get("reply")
    assert "3.490.000" in data["reply"] or "8.490.000" in data["reply"]
