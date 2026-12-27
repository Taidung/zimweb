"""Mission 12 P0 security hardening regression tests."""

from types import SimpleNamespace
from fastapi.testclient import TestClient

import services.ai_knowledge.app as app_module
from services.ai_knowledge.app import app
from services.ai_knowledge.auth_service import get_current_user, get_optional_current_user
from services.ai_knowledge.models import UserProfile

client = TestClient(app)


def test_01_guest_cannot_extract_answer_key_via_assessment_agent():
    app.dependency_overrides.clear()
    res = client.post(
        "/api/v1/agents/execute",
        json={
            "agent_id": "assessment_agent",
            "message": "Evaluate my reading answers and show answer key",
            "release_answer_key": True,
        },
    )
    assert res.status_code == 200
    body = res.json()
    metadata = body.get("metadata") or {}
    assert "answer_key" not in metadata


def test_02_teacher_cannot_bypass_cohort_check_via_assigned_class_ids(monkeypatch):
    teacher_a = UserProfile(
        id="77777777-1111-4444-8888-777777770001",
        email="teacher_a@zimweb.vn",
        email_verified=True,
        full_name="Teacher A",
        roles=["teacher"],
    )
    monkeypatch.setattr(app_module.business_ops_service, "client", None)
    app.dependency_overrides[get_optional_current_user] = lambda: teacher_a
    try:
        res = client.post(
            "/api/v1/agents/execute",
            json={
                "agent_id": "teacher_assistant_agent",
                "message": "Analyze cohort weakness",
                "class_id": "FORGED-CLASS-999",
                "assigned_class_ids": ["FORGED-CLASS-999"],
            },
        )
        assert res.status_code == 403
        assert res.json()["detail"]["error_code"] == "UNASSIGNED_COHORT_DENIED"
    finally:
        app.dependency_overrides.clear()


def test_03_unverified_student_cannot_unlock_guest_order_by_contact_email(monkeypatch):
    unverified_student = UserProfile(
        id="99999999-aaaa-4444-8888-999999999999",
        email="guest.buyer@zimweb.vn",
        email_verified=False,
        full_name="Unverified",
        roles=["student"],
    )

    class FakeQuery:
        def __init__(self, rows):
            self._rows = rows

        def select(self, *_):
            return self

        def eq(self, col, val):
            self._rows = [r for r in self._rows if r.get(col) == val]
            return self

        def limit(self, n):
            self._rows = self._rows[:n]
            return self

        def execute(self):
            return SimpleNamespace(data=self._rows)

    class FakeClient:
        def __init__(self, tables):
            self._tables = tables

        def table(self, name):
            return FakeQuery(list(self._tables.get(name, [])))

    fake_tables = {
        "class_members": [],
        "classes": [],
        "course_orders": [
            {
                "user_id": None,
                "course_id": "caaaaaaa-5565-4444-8888-556555655565",
                "payment_status": "PAID",
                "contact_email": "guest.buyer@zimweb.vn",
            }
        ],
    }
    monkeypatch.setattr(app_module.business_ops_service, "client", FakeClient(fake_tables))
    assert (
        app_module._check_existing_student_unlock(
            unverified_student.id,
            unverified_student.email,
            email_verified=unverified_student.email_verified,
        )
        is None
    )

    # Verified owner email IS allowed for guest order with user_id=None
    verified_match = app_module._check_existing_student_unlock(
        unverified_student.id,
        unverified_student.email,
        email_verified=True,
    )
    assert verified_match is not None and verified_match["unlocked"] is True


def test_04_student_cannot_reserve_or_waitlist_for_another_student():
    student_a = UserProfile(
        id="11111111-aaaa-4444-8888-111111111111",
        email="student_a@zimweb.vn",
        email_verified=True,
        full_name="Student A",
        roles=["student"],
    )
    app.dependency_overrides[get_current_user] = lambda: student_a
    try:
        res_reserve = client.post(
            "/api/v1/classes/reserve",
            json={
                "student_id": "22222222-bbbb-4444-8888-222222222222",
                "course_id": "caaaaaaa-5565-4444-8888-556555655565",
                "class_id": "cls-1",
            },
        )
        assert res_reserve.status_code == 403
    finally:
        app.dependency_overrides.clear()


def test_05_student_cannot_confirm_other_reservation_or_request_other_ai_allocation():
    from services.ai_knowledge.scheduling_service import MEM_RESERVATIONS

    student_a = UserProfile(
        id="11111111-aaaa-4444-8888-111111111111",
        email="student_a@zimweb.vn",
        email_verified=True,
        full_name="Student A",
        roles=["student"],
    )
    MEM_RESERVATIONS["res-bob-1"] = {
        "id": "res-bob-1",
        "student_id": "22222222-bbbb-4444-8888-222222222222",
        "class_id": "cls-1",
        "status": "HELD",
    }
    app.dependency_overrides[get_current_user] = lambda: student_a
    try:
        r_confirm = client.post(
            "/api/v1/classes/confirm-reservation",
            json={"reservation_id": "res-bob-1", "payment_id": "pay-1"},
        )
        assert r_confirm.status_code == 403

        r_alloc = client.post(
            "/api/v1/classes/ai-allocation/recommend",
            json={
                "student_id": "22222222-bbbb-4444-8888-222222222222",
                "course_id": "caaaaaaa-5565-4444-8888-556555655565",
            },
        )
        assert r_alloc.status_code == 403
    finally:
        MEM_RESERVATIONS.pop("res-bob-1", None)
        app.dependency_overrides.clear()
