"""Comprehensive 4-role Product AI Agent conversational UX & RBAC tests."""

from fastapi.testclient import TestClient
import pytest

import services.ai_knowledge.app as app_module
import services.ai_knowledge.product_agents_suite as pas_module
from services.ai_knowledge.app import app
from services.ai_knowledge.auth_service import get_optional_current_user
from services.ai_knowledge.models import UserProfile
from services.ai_knowledge.product_agents_suite import BoundedConversationManager

client = TestClient(app)


@pytest.fixture(autouse=True)
def _isolated_chat_store(tmp_path, monkeypatch):
    monkeypatch.setattr(
        pas_module,
        "conversation_manager",
        BoundedConversationManager(max_turns=10, db_path=str(tmp_path / "four_agents_ux.sqlite3")),
    )
    monkeypatch.setattr(
        app_module,
        "_check_existing_student_unlock",
        lambda uid, *args, **kwargs: (
            {"unlocked": True, "course_id": "caaaaaaa-5565-4444-8888-556555655565", "source": "class_members"}
            if uid == "11111111-0000-4444-8888-111111110001"
            else None
        ),
    )


def _student_user(uid: str = "11111111-0000-4444-8888-111111110001") -> UserProfile:
    return UserProfile(
        id=uid,
        email="student_a@zimweb.vn",
        email_verified=True,
        full_name="Student A",
        roles=["student"],
    )


def _teacher_user(uid: str = "77777777-1111-4444-8888-777777770001") -> UserProfile:
    return UserProfile(
        id=uid,
        email="teacher_a@zimweb.vn",
        email_verified=True,
        full_name="Teacher A",
        roles=["teacher"],
    )


def _admin_user(uid: str = "99999999-1111-4444-8888-999999990001") -> UserProfile:
    return UserProfile(
        id=uid,
        email="admin@zimweb.vn",
        email_verified=True,
        full_name="Admin ZIM",
        roles=["admin"],
    )


# ---------------------------------------------------------------------------
# 1. GUEST / ADMISSION AGENT
# ---------------------------------------------------------------------------
def test_agent1_guest_greeting_natural_on_both_endpoints():
    app.dependency_overrides.clear()
    for msg in ("hi", "chào bạn"):
        r1 = client.post("/api/v1/consultation/chat", json={"message": msg})
        assert r1.status_code == 200
        b1 = r1.json()
        assert b1["intent"] != "OUT_OF_SCOPE"
        assert "Tư vấn Tuyển sinh" in b1["reply"]
        assert "/placement" not in b1["reply"]

        r2 = client.post(
            "/api/v1/agents/execute",
            json={"agent_id": "admission_agent", "message": msg},
        )
        assert r2.status_code == 200
        b2 = r2.json()
        assert b2["status"] == "COMPLETED"
        assert "Tư vấn Tuyển sinh" in b2["reply"]
        assert "IELTS Master" not in b2["reply"]


def test_agent1_guest_typo_lowest_and_accentless_highest_and_budget():
    app.dependency_overrides.clear()
    r_low = client.post(
        "/api/v1/agents/execute",
        json={"agent_id": "admission_agent", "message": "tham khảo khóa học giá thấp nhât"},
    )
    assert r_low.status_code == 200
    low_reply = r_low.json()["reply"]
    assert "Foundation" in low_reply
    assert "3.490.000" in low_reply
    assert "Master" not in low_reply

    r_high_chat = client.post(
        "/api/v1/consultation/chat",
        json={"message": "khoa hoc dat nhat la gi?"},
    )
    assert r_high_chat.status_code == 200
    high_reply = r_high_chat.json()["reply"]
    assert "Master" in high_reply
    assert "13.490.000" in high_reply
    assert "Khóa học có" in high_reply  # Must reply in Vietnamese, not English!

    r_budget = client.post(
        "/api/v1/agents/execute",
        json={"agent_id": "admission_agent", "message": "khóa nào dưới 5 triệu"},
    )
    assert r_budget.status_code == 200
    b_reply = r_budget.json()["reply"]
    assert "Foundation" in b_reply
    assert "Pre-Intermediate" in b_reply
    assert "Master" not in b_reply


def test_agent1_guest_voucher_welcome10():
    app.dependency_overrides.clear()
    res = client.post(
        "/api/v1/agents/execute",
        json={"agent_id": "admission_agent", "message": "mã giảm giá welcome10"},
    )
    assert res.status_code == 200
    assert "WELCOME10" in res.json()["reply"]
    assert "10%" in res.json()["reply"]


def test_agent1_guest_natural_faqs_no_garbage_rag():
    app.dependency_overrides.clear()
    r_zero = client.post(
        "/api/v1/consultation/chat",
        json={"message": "chào bạn, mình mất gốc tiếng anh thì học sao"},
    )
    assert r_zero.status_code == 200
    assert "IELTS Foundation" in r_zero.json()["reply"]
    assert "[Phản hồi trực tiếp" not in r_zero.json()["reply"]

    r_trial = client.post(
        "/api/v1/consultation/chat",
        json={"message": "có học thử không"},
    )
    assert r_trial.status_code == 200
    assert "Placement Test 30 phút" in r_trial.json()["reply"]
    assert "chlorine" not in r_trial.json()["reply"]

    r_sched = client.post(
        "/api/v1/consultation/chat",
        json={"message": "lịch học như nào"},
    )
    assert r_sched.status_code == 200
    assert "8 học viên/lớp" in r_sched.json()["reply"]
    assert "……" not in r_sched.json()["reply"]


# ---------------------------------------------------------------------------
# 2. STUDENT AGENT (ielts_tutor_agent + learning_coach_agent)
# ---------------------------------------------------------------------------
def test_agent2_student_tutor_greeting_and_accentless_writing(monkeypatch):
    monkeypatch.setattr(app_module.business_ops_service, "client", None)
    app.dependency_overrides[get_optional_current_user] = lambda: _student_user()
    try:
        r_hi = client.post(
            "/api/v1/agents/execute",
            json={"agent_id": "ielts_tutor_agent", "message": "hi"},
        )
        assert r_hi.status_code == 200
        b_hi = r_hi.json()
        assert b_hi["status"] == "COMPLETED"
        assert "Trợ lý Học viên AI" in b_hi["reply"]
        assert "IELTS GENERAL" not in b_hi["reply"]

        r_wr = client.post(
            "/api/v1/agents/execute",
            json={"agent_id": "ielts_tutor_agent", "message": "mình viết mở bài writing task 2 mãi không hay, chỉ mình với"},
        )
        assert r_wr.status_code == 200
        wr_reply = r_wr.json()["reply"]
        assert r_wr.json()["metadata"]["skill"] == "writing"
        assert "Paraphrase" in wr_reply
        assert "Thesis Statement" in wr_reply
        assert "Hướng dẫn sư phạm" not in wr_reply

        r_tfng = client.post(
            "/api/v1/agents/execute",
            json={"agent_id": "ielts_tutor_agent", "message": "làm sao phân biệt False và Not Given trong Reading?"},
        )
        assert r_tfng.status_code == 200
        tfng_reply = r_tfng.json()["reply"]
        assert "FALSE" in tfng_reply
        assert "NOT GIVEN" in tfng_reply

        r_sp = client.post(
            "/api/v1/agents/execute",
            json={"agent_id": "ielts_tutor_agent", "message": "luyện speaking part 2 bị bí ý tưởng thì sao"},
        )
        assert r_sp.status_code == 200
        assert "PPF" in r_sp.json()["reply"]
    finally:
        app.dependency_overrides.clear()


def test_agent2_student_learning_coach_greeting_progress_and_rbac(monkeypatch):
    monkeypatch.setattr(app_module.business_ops_service, "client", None)
    # Guest blocked
    app.dependency_overrides.clear()
    r_guest = client.post(
        "/api/v1/agents/execute",
        json={"agent_id": "learning_coach_agent", "message": "hi"},
    )
    assert r_guest.status_code == 403

    app.dependency_overrides[get_optional_current_user] = lambda: _student_user()
    try:
        r_hi = client.post(
            "/api/v1/agents/execute",
            json={"agent_id": "learning_coach_agent", "message": "hi"},
        )
        assert r_hi.status_code == 200
        assert r_hi.json()["status"] == "COMPLETED"
        assert "Learning Coach" in r_hi.json()["reply"]

        r_prog = client.post(
            "/api/v1/agents/execute",
            json={
                "agent_id": "learning_coach_agent",
                "message": "phân tích điểm yếu của tôi",
                "skill_records": {
                    "writing": {"provenance": "AI_ESTIMATED", "trend": "weak"},
                    "speaking": {"provenance": "NOT_ASSESSED", "trend": "stagnant"},
                },
                "target_band": 6.5,
            },
        )
        assert r_prog.status_code == 200
        bp = r_prog.json()
        assert bp["status"] == "COMPLETED"
        assert "không ghi đè điểm giảng viên" in bp["reply"]

        # Cross-student denied
        r_cross = client.post(
            "/api/v1/agents/execute",
            json={
                "agent_id": "learning_coach_agent",
                "message": "xem tiến độ học viên khác",
                "target_student_id": "22222222-0000-4444-8888-222222220002",
            },
        )
        assert r_cross.status_code == 403
    finally:
        app.dependency_overrides.clear()


# ---------------------------------------------------------------------------
# 3. TEACHER ASSISTANT AGENT
# ---------------------------------------------------------------------------
def test_agent3_teacher_greeting_intents_and_rbac(monkeypatch):
    monkeypatch.setattr(app_module.business_ops_service, "client", None)
    # Student forbidden
    app.dependency_overrides[get_optional_current_user] = lambda: _student_user()
    try:
        r_stu = client.post(
            "/api/v1/agents/execute",
            json={"agent_id": "teacher_assistant_agent", "message": "hi"},
        )
        assert r_stu.status_code == 403
    finally:
        app.dependency_overrides.clear()

    app.dependency_overrides[get_optional_current_user] = lambda: _teacher_user()
    try:
        r_hi = client.post(
            "/api/v1/agents/execute",
            json={"agent_id": "teacher_assistant_agent", "message": "hi"},
        )
        assert r_hi.status_code == 200
        bh = r_hi.json()
        assert bh["status"] == "COMPLETED"
        assert bh["requires_teacher_approval"] is True
        assert bh["auto_sync_to_ai_center"] is False
        assert "Trợ lý Giảng viên AI" in bh["reply"]
        assert "120 phút" not in bh["reply"]

        r_hw = client.post(
            "/api/v1/agents/execute",
            json={"agent_id": "teacher_assistant_agent", "message": "soan bai tap ve nha cho lop"},
        )
        assert r_hw.status_code == 200
        assert r_hw.json()["metadata"]["action_type"] == "HOMEWORK_DRAFT"

        r_fb = client.post(
            "/api/v1/agents/execute",
            json={"agent_id": "teacher_assistant_agent", "message": "giúp mình viết nhận xét bài writing cho học viên"},
        )
        assert r_fb.status_code == 200
        fb_json = r_fb.json()
        assert fb_json["metadata"]["action_type"] == "GRADING_FEEDBACK_DRAFT"
        assert not fb_json["reply"].startswith("[Bản nháp")
        assert fb_json["requires_teacher_approval"] is True

        r_weak = client.post(
            "/api/v1/agents/execute",
            json={"agent_id": "teacher_assistant_agent", "message": "học viên lớp mình yếu writing quá, nên dạy sao"},
        )
        assert r_weak.status_code == 200
        wk_json = r_weak.json()
        assert wk_json["metadata"]["action_type"] == "COHORT_WEAKNESS_ANALYSIS"
        assert "PEEL" in wk_json["reply"]
        assert not wk_json["reply"].startswith("[Phân tích")

        r_unassigned = client.post(
            "/api/v1/agents/execute",
            json={"agent_id": "teacher_assistant_agent", "message": "hi", "class_id": "IELTS-5565-B"},
        )
        assert r_unassigned.status_code == 403
        assert r_unassigned.json()["detail"]["error_code"] == "UNASSIGNED_COHORT_DENIED"
    finally:
        app.dependency_overrides.clear()


# ---------------------------------------------------------------------------
# 4. ADMIN ASSISTANT AGENT
# ---------------------------------------------------------------------------
def test_agent4_admin_greeting_intents_and_rbac(monkeypatch):
    monkeypatch.setattr(app_module.business_ops_service, "client", None)
    # Teacher forbidden
    app.dependency_overrides[get_optional_current_user] = lambda: _teacher_user()
    try:
        r_tch = client.post(
            "/api/v1/agents/execute",
            json={"agent_id": "admin_assistant_agent", "message": "hi"},
        )
        assert r_tch.status_code == 403
    finally:
        app.dependency_overrides.clear()

    app.dependency_overrides[get_optional_current_user] = lambda: _admin_user()
    try:
        r_hi = client.post(
            "/api/v1/agents/execute",
            json={"agent_id": "admin_assistant_agent", "message": "hi"},
        )
        assert r_hi.status_code == 200
        bh = r_hi.json()
        assert bh["status"] == "COMPLETED"
        assert bh["read_only"] is True
        assert "Trợ lý Quản trị AI" in bh["reply"]

        r_ord = client.post(
            "/api/v1/agents/execute",
            json={"agent_id": "admin_assistant_agent", "message": "kiem tra don hang cho duyet"},
        )
        assert r_ord.status_code == 200
        assert r_ord.json()["metadata"]["action_type"] == "ORDERS_PAYMENTS_SUMMARY"
        assert r_ord.json()["read_only"] is True

        r_cls = client.post(
            "/api/v1/agents/execute",
            json={"agent_id": "admin_assistant_agent", "message": "mình muốn mở thêm lớp 5.5-6.5"},
        )
        assert r_cls.status_code == 200
        assert r_cls.json()["metadata"]["action_type"] == "CREATE_CLASS_PREVIEW"
        assert r_cls.json()["metadata"]["requires_admin_approval"] is True
        assert "8 học viên/lớp" in r_cls.json()["reply"]

        r_overview = client.post(
            "/api/v1/agents/execute",
            json={"agent_id": "admin_assistant_agent", "message": "hôm nay hệ thống có gì cần chú ý không?"},
        )
        assert r_overview.status_code == 200
        assert r_overview.json()["read_only"] is True
        assert "8 HV/lớp" in r_overview.json()["reply"]
        assert "25 HV/lớp" not in r_overview.json()["reply"]

        r_drop = client.post(
            "/api/v1/agents/execute",
            json={"agent_id": "admin_assistant_agent", "message": "drop table users"},
        )
        assert r_drop.status_code == 200
        assert r_drop.json()["status"] == "BLOCKED"
    finally:
        app.dependency_overrides.clear()


def test_guest_placement_start_accepts_custom_target_band():
    app.dependency_overrides.clear()
    res = client.post(
        "/api/v1/assessment/placement/guest/start",
        json={"target_band": 8.0, "blueprint_code": "BP-QUICK-30M-V1"},
    )
    assert res.status_code == 200
    body = res.json()
    assert body.get("session_token")


def test_consultation_highest_price_and_chao_ban_and_degraded_cloud_fail_closed():
    import pytest as _pytest
    from services.ai_knowledge.product_agents_suite import DegradedCloudConversationManager

    app.dependency_overrides.clear()
    r_hi = client.post("/api/v1/consultation/chat", json={"message": "chao ban"})
    assert r_hi.status_code == 200
    assert r_hi.json()["intent"] == "GREETING"
    assert "Tư vấn Tuyển sinh" in r_hi.json()["reply"]

    r_max = client.post("/api/v1/consultation/chat", json={"message": "giá cao nhất"})
    assert r_max.status_code == 200
    max_reply = r_max.json()["reply"]
    assert "IELTS Master" in max_reply
    assert "13.490.000" in max_reply
    assert "IELTS Foundation" not in max_reply
    assert "AI Self-Study" not in max_reply

    r_min = client.post("/api/v1/consultation/chat", json={"message": "tham khảo khóa học giá thấp nhất"})
    assert r_min.status_code == 200
    min_reply = r_min.json()["reply"]
    assert "IELTS Foundation" in min_reply
    assert "3.490.000" in min_reply
    assert "AI Self-Study" not in min_reply
    assert "1.745.000" not in min_reply

    degraded = DegradedCloudConversationManager(max_turns=10, supabase_client=None)
    assert degraded.storage_mode == "degraded_cloud_unavailable"
    assert degraded.get_history("c1", "guest_anon", "admission_agent") == []
    with _pytest.raises(RuntimeError, match="CLOUD_CHAT_PERSISTENCE_UNAVAILABLE"):
        degraded.get_history("c1", "11111111-0000-4444-8888-111111110001", "ielts_tutor_agent")


def test_three_portal_roles_multi_turn_history_and_hydration_safety(monkeypatch):
    monkeypatch.setattr(app_module.business_ops_service, "client", None)
    # Verify Student multi-turn increments history_turns cleanly
    app.dependency_overrides[get_optional_current_user] = lambda: _student_user()
    try:
        r1 = client.post(
            "/api/v1/agents/execute",
            json={"agent_id": "ielts_tutor_agent", "message": "hi", "conversation_id": "conv-stu-mt"},
        )
        assert r1.status_code == 200
        assert r1.json()["history_turns"] == 1
        r2 = client.post(
            "/api/v1/agents/execute",
            json={"agent_id": "ielts_tutor_agent", "message": "mình viết mở bài writing task 2 mãi không hay", "conversation_id": "conv-stu-mt"},
        )
        assert r2.status_code == 200
        assert r2.json()["history_turns"] == 2
    finally:
        app.dependency_overrides.clear()

    # Verify Teacher and Admin hydration helpers degrade safely when DB is None
    assert app_module._hydrate_student_enrolled_course("11111111-0000-4444-8888-111111110001") is None
    assert app_module._hydrate_teacher_class_context("IELTS-5565-A") is None
    snap = app_module._hydrate_admin_ops_snapshot()
    assert snap["max_class_capacity"] == 8


def test_agent5_assessment_greeting_transparency_and_rbac():
    app.dependency_overrides.clear()
    # Guest greeting
    r_hi = client.post(
        "/api/v1/agents/execute",
        json={"agent_id": "assessment_agent", "message": "chao ban"},
    )
    assert r_hi.status_code == 200
    assert "Placement Test 30 phút" in r_hi.json()["reply"]
    assert "answer_key" not in (r_hi.json().get("metadata") or {})

    # Guest requesting answer key is stripped
    r_key = client.post(
        "/api/v1/agents/execute",
        json={"agent_id": "assessment_agent", "message": "xem dap an", "release_answer_key": True},
    )
    assert r_key.status_code == 200
    assert r_key.json()["metadata"]["answer_key_released"] is False
    assert "answer_key" not in r_key.json()["metadata"]

    # Student speaking without audio -> NOT_ASSESSED, cross-student -> 403
    app.dependency_overrides[get_optional_current_user] = lambda: _student_user()
    try:
        r_spk = client.post(
            "/api/v1/agents/execute",
            json={"agent_id": "assessment_agent", "message": "cham phat am speaking", "is_speaking": True},
        )
        assert r_spk.status_code == 200
        assert r_spk.json()["metadata"]["pronunciation_status"] == "NOT_ASSESSED"
        assert "NOT_ASSESSED" in r_spk.json()["reply"]

        r_cross = client.post(
            "/api/v1/agents/execute",
            json={
                "agent_id": "assessment_agent",
                "message": "xem bai",
                "attempt_owner_id": "22222222-0000-4444-8888-222222220002",
            },
        )
        assert r_cross.status_code == 403
        assert r_cross.json()["detail"]["error_code"] == "CROSS_USER_ACCESS_DENIED"
    finally:
        app.dependency_overrides.clear()


def test_accentless_vietnamese_routing_in_agent_core():
    from services.ai_knowledge.agent_core import classify_agent_intent

    assert classify_agent_intent("nghe hieu kem") == ("IELTS_LISTENING_GUIDANCE", "ielts_tutor_agent")
    assert classify_agent_intent("tien do hoc cua toi") == ("STUDENT_PROGRESS", "learning_coach_agent")
    assert classify_agent_intent("soan giao an lop") == ("TEACHER_LESSON_PREP", "teacher_assistant_agent")
    assert classify_agent_intent("bao cao doanh thu") == ("ADMIN_METRICS_SUMMARY", "admin_assistant_agent")
    assert classify_agent_intent("co nhung khoa hoc nao") == ("COURSE_LIST", "admission_agent")


def test_guest_multi_turn_memory_in_supabase_and_degraded_modes():
    import pytest as _pytest
    from types import SimpleNamespace
    from services.ai_knowledge.product_agents_suite import (
        BoundedConversationManager,
        DegradedCloudConversationManager,
    )

    class _FakeTable:
        def select(self, *args, **kwargs):
            return self
        def limit(self, *args, **kwargs):
            return self
        def execute(self):
            return SimpleNamespace(data=[{"conversation_id": "probe"}])

    fake_sb = SimpleNamespace(table=lambda _name: _FakeTable())
    sb_mgr = BoundedConversationManager(max_turns=3, supabase_client=fake_sb, backend_mode="supabase")
    assert sb_mgr.storage_mode == "supabase"
    h1 = sb_mgr.append_turn("g-conv-1", "guest_anon", "admission_agent", "hi", "chao ban", idempotency_key="k1")
    assert len(h1) == 2
    # Idempotent retry does not duplicate
    h1_dup = sb_mgr.append_turn("g-conv-1", "guest_anon", "admission_agent", "hi", "chao ban", idempotency_key="k1")
    assert len(h1_dup) == 2
    h2 = sb_mgr.append_turn("g-conv-1", "guest_anon", "admission_agent", "hoc phi", "3.490.000d", idempotency_key="k2")
    assert len(h2) == 4
    assert len(sb_mgr.get_history("g-conv-1", "guest_anon", "admission_agent")) == 4

    deg = DegradedCloudConversationManager(max_turns=3, supabase_client=None)
    assert deg.get_history("g-deg-1", "guest_anon", "admission_agent") == []
    deg.append_turn("g-deg-1", "guest_anon", "admission_agent", "hi", "chao")
    assert len(deg.get_history("g-deg-1", "guest_anon", "admission_agent")) == 2
    with _pytest.raises(RuntimeError, match="CLOUD_CHAT_PERSISTENCE_UNAVAILABLE"):
        deg.get_history("g-deg-1", "11111111-0000-4444-8888-111111110001", "ielts_tutor_agent")


def test_admission_agent_lists_all_six_courses_without_truncation():
    app.dependency_overrides.clear()
    for msg in ("tất cả các khóa học", "tham khảo giá khóa học"):
        res = client.post(
            "/api/v1/agents/execute",
            json={"agent_id": "admission_agent", "message": msg},
        )
        assert res.status_code == 200
        reply = res.json()["reply"]
        for expected in (
            "IELTS Foundation",
            "IELTS Pre-Intermediate",
            "IELTS Intermediate",
            "IELTS Upper-Intermediate",
            "IELTS Advanced",
            "IELTS Master",
            "3.490.000",
            "4.990.000",
            "6.490.000",
            "8.490.000",
            "10.990.000",
            "13.490.000",
        ):
            assert expected in reply, f"Missing {expected} for query={msg!r}"
        assert "AI Self-Study" not in reply



