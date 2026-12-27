"""Shared Runtime Unification & Security Hard-Gate Tests
(Mission: ZIM-AI-AGENT-RUNTIME-UNIFICATION-02).

Verifies:
- Explicit agent_id routing & invalid agent rejection (404)
- Server-side identity & RBAC enforcement (403 on unauthorized agent / role spoofing)
- Conversation ownership isolation (no cross-user conversation_id hijacking)
- Cross-agent history isolation & bounded multi-turn continuity
- Zero cross-user / cross-class data leakage across all 6 Product AI Agents
"""

from __future__ import annotations

import pytest
from fastapi.testclient import TestClient

from services.ai_knowledge.app import app
from services.ai_knowledge.product_agents_suite import (
    BoundedConversationManager,
    ConversationOwnershipError,
    run_admin_assistant_agent,
    run_assessment_agent,
    run_learning_coach_agent,
    run_teacher_assistant_agent,
)
from services.ai_knowledge.linear_chatbot import VerifiedUser


client = TestClient(app)


def test_invalid_agent_id_returns_404():
    res = client.post("/api/v1/agents/execute", json={"agent_id": "non_existent_agent", "message": "hello"})
    assert res.status_code == 404


def test_guest_cannot_invoke_admin_or_teacher_agent():
    for restricted in ("admin_assistant_agent", "teacher_assistant_agent"):
        res = client.post(
            "/api/v1/agents/execute",
            json={"agent_id": restricted, "message": "show stats", "role": "admin"},
        )
        assert res.status_code == 403, f"Expected 403 for guest spoofing role on {restricted}, got {res.status_code}"


def test_guest_can_invoke_admission_agent_via_unified_runtime():
    res = client.post(
        "/api/v1/agents/execute",
        json={"agent_id": "admission_agent", "message": "Cho tôi biết về mã WELCOME10"},
    )
    assert res.status_code == 200
    body = res.json()
    assert body.get("agent_id") == "admission_agent"
    assert body.get("status") == "COMPLETED"
    assert "WELCOME10" in body.get("reply", "")


def test_conversation_ownership_blocks_cross_user_hijacking(tmp_path):
    mgr = BoundedConversationManager(max_turns=5, db_path=str(tmp_path / "own.sqlite3"))
    mgr.append_turn("conv_001", "student_a1", "ielts_tutor_agent", "How to write Task 2?", "Start with a clear thesis.")
    # Owner can read
    hist = mgr.get_history("conv_001", "student_a1", "ielts_tutor_agent")
    assert len(hist) == 2
    # Another user MUST be blocked
    with pytest.raises(ConversationOwnershipError):
        mgr.get_history("conv_001", "student_a2", "ielts_tutor_agent")
    with pytest.raises(ConversationOwnershipError):
        mgr.append_turn("conv_001", "student_a2", "ielts_tutor_agent", "Steal history", "nope")


def test_conversation_history_isolated_per_agent_and_bounded(tmp_path):
    mgr = BoundedConversationManager(max_turns=2, db_path=str(tmp_path / "iso.sqlite3"))
    for i in range(4):
        mgr.append_turn("conv_002", "student_a1", "admission_agent", f"q{i}", f"a{i}")
    # Bounded to 2 turns = 4 messages
    adm_hist = mgr.get_history("conv_002", "student_a1", "admission_agent")
    assert len(adm_hist) == 4
    assert adm_hist[0]["content"] == "q2"
    # Different agent does NOT see admission_agent history
    tutor_hist = mgr.get_history("conv_002", "student_a1", "ielts_tutor_agent")
    assert tutor_hist == []


def test_cross_user_and_cross_cohort_hard_gates():
    stu_a = VerifiedUser("student_a1", "student")
    tch_a = VerifiedUser("teacher_a", "teacher")

    r1 = run_learning_coach_agent("xem tiến độ", stu_a, target_student_id="student_a2", skill_records={})
    assert r1.status == "BLOCKED" and r1.blocked_reason == "CROSS_USER_ACCESS_DENIED"

    r2 = run_assessment_agent("xem bài", stu_a, attempt_owner_id="student_a2")
    assert r2.status == "BLOCKED" and r2.blocked_reason == "CROSS_USER_ACCESS_DENIED"

    r3 = run_teacher_assistant_agent("xem lớp B", tch_a, class_id="IELTS-5565-B", assigned_class_ids={"IELTS-5565-A"})
    assert r3.status == "BLOCKED" and r3.blocked_reason == "UNASSIGNED_COHORT_DENIED"

    r4 = run_admin_assistant_agent("xem doanh thu", tch_a)
    assert r4.status == "BLOCKED" and r4.blocked_reason == "RBAC_FORBIDDEN"


def test_execute_endpoint_tracks_conversation_id_and_turns():
    res1 = client.post(
        "/api/v1/agents/execute",
        json={"agent_id": "admission_agent", "message": "Học phí khóa Foundation", "conversation_id": "conv_e2e_test_01"},
    )
    assert res1.status_code == 200
    b1 = res1.json()
    assert b1.get("conversation_id") == "conv_e2e_test_01"
    assert b1.get("history_turns", 0) >= 1

    res2 = client.post(
        "/api/v1/agents/execute",
        json={"agent_id": "admission_agent", "message": "Mã WELCOME10 giảm bao nhiêu?", "conversation_id": "conv_e2e_test_01"},
    )
    assert res2.status_code == 200
    assert res2.json().get("history_turns", 0) >= 2


def test_conversation_history_reload_endpoint_returns_messages():
    conv_id = "conv_reload_rc04_01"
    r_post = client.post(
        "/api/v1/agents/execute",
        json={"agent_id": "admission_agent", "message": "Cho tôi biết về mã WELCOME10", "conversation_id": conv_id},
    )
    assert r_post.status_code == 200
    r_get = client.get(f"/api/v1/agents/conversations/{conv_id}?agent_id=admission_agent")
    assert r_get.status_code == 200
    body = r_get.json()
    assert body["conversation_id"] == conv_id
    assert body["turns"] >= 1
    assert len(body["messages"]) >= 2


def test_sqlite_conversation_persists_across_restart_and_prevents_duplicate_retry(tmp_path):
    db_file = str(tmp_path / "test_conv.sqlite3")
    mgr1 = BoundedConversationManager(max_turns=10, db_path=db_file)
    mgr1.append_turn(
        "conv_persist_01", "student_a1", "ielts_tutor_agent",
        "How to improve Cohesion?", "Use clear topic sentences.",
        idempotency_key="retry_key_1",
    )
    # Duplicate retry with same idempotency_key MUST NOT duplicate messages
    mgr1.append_turn(
        "conv_persist_01", "student_a1", "ielts_tutor_agent",
        "How to improve Cohesion?", "Use clear topic sentences.",
        idempotency_key="retry_key_1",
    )

    # Simulate full backend restart by instantiating a brand new manager on the same SQLite DB
    mgr2 = BoundedConversationManager(max_turns=10, db_path=db_file)
    restored = mgr2.get_history("conv_persist_01", "student_a1", "ielts_tutor_agent")
    assert len(restored) == 2
    assert restored[0]["content"] == "How to improve Cohesion?"

    # Ownership MUST still be enforced after restart
    with pytest.raises(ConversationOwnershipError):
        mgr2.get_history("conv_persist_01", "student_a2", "ielts_tutor_agent")


def test_admin_assistant_operational_previews_enforce_hitl_and_readonly():
    admin = VerifiedUser("admin_01", "admin")
    r_cls = run_admin_assistant_agent("Tạo lớp IELTS-5565-C vào tối T3-T5-T7", admin)
    assert r_cls.status == "COMPLETED"
    assert r_cls.read_only is True
    assert r_cls.metadata.get("action_type") == "CREATE_CLASS_PREVIEW"
    assert r_cls.metadata.get("requires_admin_approval") is True

    r_tch = run_admin_assistant_agent("Kiểm tra giáo viên nào còn trống lịch tối T3-T5-T7", admin)
    assert r_tch.status == "COMPLETED"
    assert r_tch.metadata.get("action_type") == "TEACHER_AVAILABILITY_LOOKUP"

    r_enr = run_admin_assistant_agent("Xếp học viên mới vào lớp IELTS-5565-C", admin)
    assert r_enr.status == "COMPLETED"
    assert r_enr.metadata.get("action_type") == "ENROLLMENT_PREVIEW"
    assert r_enr.metadata.get("requires_admin_approval") is True


def test_teacher_assistant_distinct_operational_intents_preserve_authority():
    tch = VerifiedUser("teacher_a", "teacher")
    assigned = {"IELTS-5565-A"}

    r_hw = run_teacher_assistant_agent("Soạn bài tập về nhà tuần 5", tch, "IELTS-5565-A", assigned)
    assert r_hw.status == "COMPLETED" and r_hw.metadata.get("action_type") == "HOMEWORK_DRAFT"
    assert r_hw.requires_teacher_approval is True and r_hw.auto_sync_to_ai_center is False

    r_an = run_teacher_assistant_agent("Phân tích điểm yếu học viên trong lớp", tch, "IELTS-5565-A", assigned)
    assert r_an.status == "COMPLETED" and r_an.metadata.get("action_type") == "COHORT_WEAKNESS_ANALYSIS"

    r_lp = run_teacher_assistant_agent("Gợi ý giáo án tuần 6", tch, "IELTS-5565-A", assigned)
    assert r_lp.status == "COMPLETED" and r_lp.metadata.get("action_type") == "LESSON_PLAN_DRAFT"
