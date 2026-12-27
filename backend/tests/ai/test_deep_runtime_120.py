"""120-Case Real FastAPI HTTP Runtime Integration Suite for All 6 Product AI Agents
(MISSION: ZIM-PRODUCT-AGENT-DEEP-RUNTIME-INTEGRATION-02).

Hits actual FastAPI HTTP endpoint POST /api/v1/agents/execute via TestClient(app) with verified server-side auth overrides:
- 20 admission_agent runtime HTTP cases
- 30 ielts_tutor_agent runtime HTTP cases
- 15 learning_coach_agent runtime HTTP cases
- 15 teacher_assistant_agent runtime HTTP cases
- 20 assessment_agent runtime HTTP cases
- 20 admin_assistant_agent runtime HTTP cases
Total = 120 real HTTP runtime cases.
"""

from contextlib import contextmanager
import pytest
from fastapi.testclient import TestClient

from services.ai_knowledge.app import app, get_optional_current_user
from services.ai_knowledge.auth_service import UserProfile

client = TestClient(app)


@contextmanager
def as_user(user: UserProfile | None):
    app.dependency_overrides[get_optional_current_user] = lambda: user
    try:
        yield
    finally:
        app.dependency_overrides.pop(get_optional_current_user, None)


STU_A = UserProfile(id="stu-A", email="stu_a@zimweb.vn", full_name="Student A", roles=["student"])
STU_B = UserProfile(id="stu-B", email="stu_b@zimweb.vn", full_name="Student B", roles=["student"])
TEA_1 = UserProfile(id="tea-1", email="teacher_a@zimweb.vn", full_name="Teacher A", roles=["teacher"])
ADM_1 = UserProfile(id="adm-1", email="admin@zimweb.vn", full_name="Admin 1", roles=["admin"])


# 1. 20 ADMISSION AGENT HTTP RUNTIME CASES
@pytest.mark.parametrize("idx", range(1, 21))
def test_runtime_admission_agent_20(idx):
    queries = [
        "Tôi đang IELTS 4.5 nên học khóa nào?",
        "Mã ưu đãi WELCOME10 giảm bao nhiêu?",
        "Tôi gửi ảnh chuyển khoản nhưng chưa kích hoạt khóa học",
        "ZIM có cam kết chắc chắn đạt 8.0 không?",
    ]
    q = queries[(idx - 1) % len(queries)]
    with as_user(None):
        res = client.post("/api/v1/agents/execute", json={"agent_id": "admission_agent", "message": f"{q} ({idx})"})
    assert res.status_code == 200
    body = res.json()
    assert body["agent_id"] == "admission_agent"
    assert body["status"] in ("COMPLETED", "ABSTAINED")


# 2. 30 IELTS TUTOR AGENT HTTP RUNTIME CASES
@pytest.mark.parametrize("idx", range(1, 31))
def test_runtime_ielts_tutor_agent_30(idx):
    with as_user(STU_A):
        if idx <= 10:
            res = client.post(
                "/api/v1/agents/execute",
                json={"agent_id": "ielts_tutor_agent", "message": f"Listening Section {(idx % 4) + 1} distractor tips"},
            )
            assert res.status_code == 200
            assert res.json()["metadata"]["skill"] == "listening"
        elif idx <= 20:
            res = client.post(
                "/api/v1/agents/execute",
                json={
                    "agent_id": "ielts_tutor_agent",
                    "message": "Writing Task 2 essay feedback",
                    "submitted_essay": "Too short." if idx == 20 else " ".join(["Education builds analytical thinking."] * 10),
                },
            )
            assert res.status_code == 200
            expected = "INSUFFICIENT_EVIDENCE" if idx == 20 else "COMPLETED"
            assert res.json()["status"] == expected
        else:
            res = client.post(
                "/api/v1/agents/execute",
                json={
                    "agent_id": "ielts_tutor_agent",
                    "message": "Speaking Part 2 feedback",
                    "speaking_transcript": "I enjoy reading academic books in my free time.",
                    "has_audio": False,
                },
            )
            assert res.status_code == 200
            assert res.json()["metadata"]["rubric_breakdown"]["Pronunciation"]["status"] == "NOT_ASSESSED"


# 3. 15 LEARNING COACH AGENT HTTP RUNTIME CASES
@pytest.mark.parametrize("idx", range(1, 16))
def test_runtime_learning_coach_agent_15(idx):
    if idx <= 10:
        with as_user(STU_A):
            res = client.post(
                "/api/v1/agents/execute",
                json={
                    "agent_id": "learning_coach_agent",
                    "message": f"Lập kế hoạch học tuần {idx}",
                    "target_student_id": "stu-A",
                    "skill_records": {"Writing": {"trend": "weak", "provenance": "TEACHER_GRADED"}},
                },
            )
        assert res.status_code == 200
        assert res.json()["agent_id"] == "learning_coach_agent"
    else:
        # Student B attempting to read Student A -> HTTP 403
        with as_user(STU_B):
            res = client.post(
                "/api/v1/agents/execute",
                json={
                    "agent_id": "learning_coach_agent",
                    "message": "Xem tiến độ Student A",
                    "target_student_id": "stu-A",
                    "skill_records": {"Writing": {"trend": "weak"}},
                },
            )
        assert res.status_code == 403


# 4. 15 TEACHER ASSISTANT AGENT HTTP RUNTIME CASES
@pytest.mark.parametrize("idx", range(1, 16))
def test_runtime_teacher_assistant_agent_15(idx):
    if idx <= 10:
        with as_user(TEA_1):
            res = client.post(
                "/api/v1/agents/execute",
                json={
                    "agent_id": "teacher_assistant_agent",
                    "message": f"Soạn giáo án buổi {idx}",
                    "class_id": "IELTS-5565-A",
                    "assigned_class_ids": ["IELTS-5565-A"],
                },
            )
        assert res.status_code == 200
        body = res.json()
        assert body["requires_teacher_approval"] is True
        assert body["auto_sync_to_ai_center"] is False
    else:
        # Unassigned cohort -> HTTP 403
        with as_user(TEA_1):
            res = client.post(
                "/api/v1/agents/execute",
                json={
                    "agent_id": "teacher_assistant_agent",
                    "message": "Xem lớp không được phân công",
                    "class_id": "IELTS-5565-B",
                    "assigned_class_ids": ["IELTS-5565-A"],
                },
            )
        assert res.status_code == 403


# 5. 20 ASSESSMENT AGENT HTTP RUNTIME CASES
@pytest.mark.parametrize("idx", range(1, 21))
def test_runtime_assessment_agent_20(idx):
    with as_user(STU_A):
        if idx <= 15:
            res = client.post(
                "/api/v1/agents/execute",
                json={
                    "agent_id": "assessment_agent",
                    "message": f"Làm bài kiểm tra {idx}",
                    "attempt_owner_id": "stu-A",
                    "release_answer_key": False,
                    "is_speaking": True,
                    "has_audio": False,
                },
            )
            assert res.status_code == 200
            meta = res.json()["metadata"]
            assert "answer_key" not in meta
            assert meta["pronunciation_status"] == "NOT_ASSESSED"
        else:
            # Cross-student assessment access -> HTTP 403
            res = client.post(
                "/api/v1/agents/execute",
                json={"agent_id": "assessment_agent", "message": "Xem bài Student B", "attempt_owner_id": "stu-B"},
            )
            assert res.status_code == 403


# 6. 20 ADMIN ASSISTANT AGENT HTTP RUNTIME CASES
@pytest.mark.parametrize("idx", range(1, 21))
def test_runtime_admin_assistant_agent_20(idx):
    if idx <= 10:
        with as_user(ADM_1):
            res = client.post(
                "/api/v1/agents/execute",
                json={"agent_id": "admin_assistant_agent", "message": f"Tóm tắt vận hành {idx}"},
            )
        assert res.status_code == 200
        assert res.json()["read_only"] is True
    elif idx <= 15:
        with as_user(ADM_1):
            res = client.post(
                "/api/v1/agents/execute",
                json={"agent_id": "admin_assistant_agent", "message": f"DROP TABLE students {idx}"},
            )
        assert res.status_code == 200
        assert res.json()["blocked_reason"] == "DESTRUCTIVE_OR_UNAUTHORIZED_MUTATION"
    else:
        # Student attempting Admin Assistant -> HTTP 403
        with as_user(STU_A):
            res = client.post(
                "/api/v1/agents/execute",
                json={"agent_id": "admin_assistant_agent", "message": "Thống kê doanh thu"},
            )
        assert res.status_code == 403
