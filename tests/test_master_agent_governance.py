import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
HARNESS = ROOT / ".agent" / "harness"


def test_nine_official_agent_roles_and_concurrency_policy():
    profiles = json.loads((HARNESS / "agent_profiles.json").read_text(encoding="utf-8"))
    roles = profiles["roles"]
    expected_roles = {
        "chief_orchestrator",
        "intent_product_analyst",
        "system_architect",
        "backend_db_engineer",
        "frontend_ux_engineer",
        "ai_data_engineer",
        "devops_engineer",
        "qa_security_engineer",
        "product_reviewer",
    }
    assert expected_roles.issubset(set(roles.keys()))
    assert profiles["concurrency_policy"]["default_max_heavy_subagents"] == 2
    assert profiles["concurrency_policy"]["file_ownership_isolation"] == "strict_no_concurrent_same_file_edit"
    assert roles["intent_product_analyst"]["is_heavy_slot"] is False
    assert "edit_file" not in roles["intent_product_analyst"]["tool_permissions"]
    assert "edit_file" not in roles["product_reviewer"]["tool_permissions"]


def test_default_workflow_includes_ipea_and_preserves_existing_12_workflows():
    wf_data = json.loads((HARNESS / "workflows.json").read_text(encoding="utf-8"))
    wf_ids = [w["workflow_id"] for w in wf_data["workflows"]]
    assert wf_ids[0] == "WF-ENG-00"
    for i in range(1, 13):
        assert f"WF-ENG-{i:02d}" in wf_ids


def test_ipea_handoff_schema_enforces_explicit_vs_inferred_separation():
    schema = json.loads((HARNESS / "ipea_handoff_schema.json").read_text(encoding="utf-8"))
    required = set(schema["required"])
    for field in [
        "mission_id",
        "user_intent",
        "explicit_requirements",
        "inferred_requirements",
        "source_materials",
        "visual_specification",
        "acceptance_criteria",
        "authorization_scope",
    ]:
        assert field in required


def test_persistent_governance_artifacts_and_project_state_json():
    required_files = [
        ROOT / "MASTER_AGENT_GOVERNANCE.md",
        ROOT / "AGENT_ROSTER.md",
        ROOT / "USER_INTENT_PROTOCOL.md",
        ROOT / "PROJECT_ACCEPTANCE_MATRIX.md",
        ROOT / "PROJECT_STATE.json",
    ]
    for f in required_files:
        assert f.exists(), f"Missing governance artifact: {f.name}"

    state = json.loads((ROOT / "PROJECT_STATE.json").read_text(encoding="utf-8"))
    assert state["governance_mission"] == "ZIM-MASTER-AGENT-GOVERNANCE"
    assert state["cloud_stack"]["production_deployed"] is False
    assert state["cloud_stack"]["cost_budget_vnd"] == 0
