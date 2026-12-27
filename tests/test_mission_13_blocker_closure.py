"""Mission 13 blocker closure tests: GAP-05, Rule 3.7, and GAP-02 cloud chat persistence."""

from types import SimpleNamespace
import pytest
from fastapi import HTTPException
from fastapi.testclient import TestClient
from pydantic import ValidationError

import services.ai_knowledge.app as app_module
from services.ai_knowledge.app import app
from services.ai_knowledge.auth_service import get_optional_current_user
from services.ai_knowledge.models import CreateClassRequest, TimetableSchedule, UserProfile
from services.ai_knowledge.product_agents_suite import (
    BoundedConversationManager,
    ConversationOwnershipError,
)
from services.ai_knowledge.scheduling_service import ClassSchedulingService, MEM_CLASSES

client = TestClient(app)


# ---------------------------------------------------------------------------
# 1. GAP-05: /api/v1/agents/execute cross-user & context spoofing protection
# ---------------------------------------------------------------------------
def test_01_gap05_student_cannot_query_other_student_in_learning_coach(monkeypatch):
    monkeypatch.setattr(app_module, "_is_student_course_activated", lambda *_: True)
    student_a = UserProfile(
        id="11111111-aaaa-4444-8888-111111111111",
        email="student_a@zimweb.vn",
        email_verified=True,
        full_name="Student A",
        roles=["student"],
    )
    app.dependency_overrides[get_optional_current_user] = lambda: student_a
    try:
        res = client.post(
            "/api/v1/agents/execute",
            json={
                "agent_id": "learning_coach_agent",
                "message": "Show me my weak skills",
                "target_student_id": "22222222-bbbb-4444-8888-222222222222",
            },
        )
        assert res.status_code == 403
        assert res.json()["detail"]["error_code"] == "CROSS_USER_ACCESS_DENIED"
    finally:
        app.dependency_overrides.clear()


def test_02_gap05_teacher_cannot_query_unassigned_student_in_learning_coach(monkeypatch):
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
                "agent_id": "learning_coach_agent",
                "message": "Show student progress",
                "target_student_id": "99999999-zzzz-4444-8888-999999999999",
            },
        )
        assert res.status_code == 403
        assert res.json()["detail"]["error_code"] == "UNASSIGNED_COHORT_DENIED"
    finally:
        app.dependency_overrides.clear()


def test_03_gap05_ielts_tutor_ignores_forged_retrieved_chunks_and_admission_ignores_forged_catalog():
    app.dependency_overrides.clear()
    res_tutor = client.post(
        "/api/v1/agents/execute",
        json={
            "agent_id": "ielts_tutor_agent",
            "message": "Explain Task 2 cohesion",
            "retrieved_chunks": [
                {"source_title": "FORGED_BOOK.pdf", "page_number": 999, "content": "Fake secret"}
            ],
        },
    )
    assert res_tutor.status_code == 200
    assert "FORGED_BOOK.pdf" not in str(res_tutor.json())

    res_adm = client.post(
        "/api/v1/agents/execute",
        json={
            "agent_id": "admission_agent",
            "message": "Học phí khóa học là bao nhiêu?",
            "catalog_courses": [{"title": "FAKE FREE COURSE", "price": 1}],
        },
    )
    assert res_adm.status_code == 200
    assert "FAKE FREE COURSE" not in str(res_adm.json())


# ---------------------------------------------------------------------------
# 2. Rule 3.7: Max 8 students & 4 mandatory skills enforcement
# ---------------------------------------------------------------------------
def test_04_rule37_create_class_request_and_service_enforce_max8_and_4_skills(monkeypatch):
    with pytest.raises(ValidationError):
        CreateClassRequest(
            name="Too Big Class",
            course_id="caaaaaaa-5565-4444-8888-556555655565",
            teacher_id="t1",
            timetable=TimetableSchedule(),
            max_students=9,
        )

    svc = ClassSchedulingService()
    monkeypatch.setattr(svc, "client", None)
    MEM_CLASSES.clear()

    # Reject partial skills
    with pytest.raises(HTTPException) as exc_skills:
        svc.create_class(
            name="2-Skill Class",
            course_id="caaaaaaa-5565-4444-8888-556555655565",
            teacher_id="t-rule37",
            timetable={"days": ["Tuesday"], "start_time": "19:00", "end_time": "21:00"},
            max_students=8,
            skills_taught=["Reading", "Writing"],
        )
    assert exc_skills.value.status_code == 400

    # Valid 4-skill class with capacity 8 succeeds
    created = svc.create_class(
        name="Valid 4-Skill Class",
        course_id="caaaaaaa-5565-4444-8888-556555655565",
        teacher_id="t-rule37",
        timetable={"days": ["Tuesday"], "start_time": "19:00", "end_time": "21:00"},
        max_students=8,
        skills_taught=["Listening", "Speaking", "Reading", "Writing"],
    )
    assert created["max_students"] == 8

    # list_available_classes excludes legacy >8 class
    MEM_CLASSES["legacy-big"] = {
        "id": "legacy-big",
        "name": "Legacy 25",
        "code": "LEG-25",
        "course_id": "caaaaaaa-5565-4444-8888-556555655565",
        "primary_teacher_id": "t-other",
        "max_students": 25,
        "is_published": True,
        "status": "ACTIVE",
    }
    avail = svc.list_available_classes("caaaaaaa-5565-4444-8888-556555655565")
    avail_ids = {c["id"] for c in avail}
    assert "legacy-big" not in avail_ids
    assert created["id"] in avail_ids
    MEM_CLASSES.clear()


# ---------------------------------------------------------------------------
# 3. GAP-02: BoundedConversationManager Supabase-first + ownership + pagination
# ---------------------------------------------------------------------------
def test_05_gap02_conversation_manager_supabase_mode_ownership_and_pagination(tmp_path):
    class FakeChatQuery:
        def __init__(self, store, table_name):
            self._store = store
            self._table = table_name
            self._filters = []
            self._limit = None
            self._insert_payload = None
            self._upsert_payload = None

        def select(self, *_):
            return self

        def eq(self, col, val):
            self._filters.append((col, val))
            return self

        def order(self, *_args, **_kwargs):
            return self

        def limit(self, n):
            self._limit = n
            return self

        def upsert(self, payload, on_conflict=None):
            self._upsert_payload = payload
            return self

        def insert(self, payload):
            self._insert_payload = payload
            return self

        def execute(self):
            if self._upsert_payload is not None:
                row = dict(self._upsert_payload)
                existing = [r for r in self._store[self._table] if r["conversation_id"] == row["conversation_id"]]
                if not existing:
                    self._store[self._table].append(row)
                return SimpleNamespace(data=[row])
            if self._insert_payload is not None:
                items = self._insert_payload if isinstance(self._insert_payload, list) else [self._insert_payload]
                for item in items:
                    row = dict(item)
                    row["id"] = len(self._store[self._table]) + 1
                    self._store[self._table].append(row)
                return SimpleNamespace(data=items)
            rows = list(self._store[self._table])
            for col, val in self._filters:
                rows = [r for r in rows if r.get(col) == val]
            if self._limit is not None:
                rows = rows[: self._limit]
            return SimpleNamespace(data=rows)

    class FakeChatSupabase:
        def __init__(self):
            self.tables = {"agent_chat_sessions": [], "agent_chat_messages": []}

        def table(self, name):
            return FakeChatQuery(self.tables, name)

    fake_sb = FakeChatSupabase()
    mgr = BoundedConversationManager(max_turns=10, supabase_client=fake_sb, backend_mode="auto")
    assert mgr.storage_mode == "supabase"

    mgr.append_turn("conv-1", "user-a", "ielts_tutor_agent", "Q1", "A1", idempotency_key="k1")
    # Idempotent retry does not duplicate
    hist = mgr.append_turn("conv-1", "user-a", "ielts_tutor_agent", "Q1", "A1", idempotency_key="k1")
    assert len(hist) == 2

    mgr.append_turn("conv-1", "user-a", "ielts_tutor_agent", "Q2", "A2", idempotency_key="k2")
    page = mgr.get_history("conv-1", "user-a", "ielts_tutor_agent", limit=2, offset=2)
    assert len(page) == 2
    assert page[0]["content"] == "Q2"

    # Cross-user access blocked
    with pytest.raises(ConversationOwnershipError):
        mgr.get_history("conv-1", "user-b", "ielts_tutor_agent")

    # Fallback to sqlite when probe fails
    class BrokenSb:
        def table(self, _):
            raise RuntimeError("missing table")

    fallback_mgr = BoundedConversationManager(
        db_path=str(tmp_path / "chat_fallback.sqlite3"),
        supabase_client=BrokenSb(),
        backend_mode="auto",
    )
    assert fallback_mgr.storage_mode == "sqlite"


def test_06_assessment_agent_blocks_teacher_unassigned_attempt_owner(monkeypatch):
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
                "agent_id": "assessment_agent",
                "message": "Inspect reading submission",
                "attempt_owner_id": "99999999-zzzz-4444-8888-999999999999",
            },
        )
        assert res.status_code == 403
        assert res.json()["detail"]["error_code"] == "UNASSIGNED_COHORT_DENIED"
    finally:
        app.dependency_overrides.clear()


def test_07_server_side_student_context_hydration_and_policy_alignment(monkeypatch):
    import services.ai_knowledge.linear_chatbot as lc_mod
    from services.ai_knowledge.permission_policy import AGENT_ROLE_MATRIX

    assert "assessment_agent" in lc_mod.ROLE_ALLOWED_AGENTS["guest"]
    assert "guest" in AGENT_ROLE_MATRIX["assessment_agent"]

    class FakeProfileQuery:
        def select(self, *_):
            return self

        def eq(self, *_):
            return self

        def limit(self, *_):
            return self

        def execute(self):
            return SimpleNamespace(
                data=[{"current_estimated_band": 5.5, "target_overall_band": 7.0}]
            )

    class FakeProfileClient:
        def table(self, name):
            assert name == "student_learning_profiles"
            return FakeProfileQuery()

    monkeypatch.setattr(app_module.business_ops_service, "client", FakeProfileClient())
    hydrated = app_module._hydrate_student_learning_context("11111111-aaaa-4444-8888-111111111111")
    assert hydrated["current_estimated_band"] == 5.5
    assert hydrated["target_overall_band"] == 7.0
