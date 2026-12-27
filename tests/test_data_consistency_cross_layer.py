"""Cross-Layer Data Consistency & Single-Source-of-Truth Verification Suite.

Verifies alignment across:
1. Canonical 6-Course Catalog & Pricing (business_operations_service <-> admission_agent <-> consultation_service).
2. Admin Ops Snapshot <-> /api/v1/admin/operations/summary <-> admin_assistant_agent arithmetic invariants.
3. Teacher AI Agent zero-fabrication parity (_hydrate_teacher_class_context never fabricates 5.0).
4. Student Progress Profile <-> 4-Skill Practice Studios closed-loop parity & ZIM-12 Teacher Primacy.
"""

from __future__ import annotations

from types import SimpleNamespace
from fastapi.testclient import TestClient
import pytest

import services.ai_knowledge.app as app_module
import services.ai_knowledge.practice_studio_service as practice_svc
from services.ai_knowledge.academic_intelligence_engine import AcademicIntelligenceEngine
from services.ai_knowledge.app import app
from services.ai_knowledge.auth_service import require_admin
from services.ai_knowledge.business_operations_service import FALLBACK_COURSES, business_ops_service
from services.ai_knowledge.models import UserProfile
from services.ai_knowledge.product_agents_suite import _load_canonical_courses, run_admin_assistant_agent
from services.ai_knowledge.linear_chatbot import VerifiedUser

client = TestClient(app)


@pytest.fixture(autouse=True)
def _clean_overrides():
    app.dependency_overrides.clear()
    yield
    app.dependency_overrides.clear()


# ---------------------------------------------------------------------------
# 1. CANONICAL 6-COURSE CATALOG & PRICING PARITY
# ---------------------------------------------------------------------------
def test_consistency_01_canonical_6_course_pricing_parity():
    assert len(FALLBACK_COURSES) == 6
    expected_by_id = {c["id"]: c["base_price_hybrid"] for c in FALLBACK_COURSES}
    expected_by_title = {c["title"]: c["base_price_hybrid"] for c in FALLBACK_COURSES}
    assert sorted(expected_by_id.values()) == [3490000, 4990000, 6490000, 8490000, 10990000, 13490000]

    loaded = _load_canonical_courses(None)
    assert len(loaded) == 6
    for row in loaded:
        assert row["title"] in expected_by_title
        assert int(row["base_price_hybrid"]) == int(expected_by_title[row["title"]])

    live_catalog = business_ops_service.list_courses(canonical_only=True)
    assert len(live_catalog) == 6
    for row in live_catalog:
        assert row["id"] in expected_by_id
        assert int(row["base_price_hybrid"]) == int(expected_by_id[row["id"]])


# ---------------------------------------------------------------------------
# 2. ADMIN OPS SNAPSHOT <-> /admin/operations/summary <-> ADMIN AGENT PARITY
# ---------------------------------------------------------------------------
def test_consistency_02_admin_orders_and_summary_arithmetic_parity(monkeypatch):
    fake_orders = [
        {"id": "o1", "payment_status": "PAID"},
        {"id": "o2", "payment_status": "COMPLETED"},
        {"id": "o3", "payment_status": "PENDING"},
        {"id": "o4", "payment_status": "PENDING_MANUAL"},
        {"id": "o5", "payment_status": "EXPIRED"},
        {"id": "o6", "payment_status": "CANCELLED"},
    ]
    fake_classes = [
        {"id": "c1", "code": "IELTS-5565-A", "name": "A", "max_students": 8, "status": "ACTIVE", "primary_teacher_id": None, "timetable": {}},
        {"id": "c2", "code": "IELTSA", "name": "Legacy", "max_students": 25, "status": "ACTIVE", "primary_teacher_id": None, "timetable": {}},
    ]

    class _FakeQuery:
        def __init__(self, rows):
            self._rows = rows
        def select(self, *args, **kwargs):
            return self
        def in_(self, *args, **kwargs):
            return self
        def order(self, *args, **kwargs):
            return self
        def limit(self, *args, **kwargs):
            return self
        def execute(self):
            return SimpleNamespace(data=self._rows, count=len(self._rows))

    class _FakeDb:
        def table(self, name):
            if name == "classes":
                return _FakeQuery(fake_classes)
            if name == "course_orders":
                return _FakeQuery(fake_orders)
            if name == "class_members":
                return _FakeQuery([{"class_id": "c1"}, {"class_id": "c1"}])
            if name == "user_roles":
                return _FakeQuery([{"user_id": "s1", "role": "student"}, {"user_id": "t1", "role": "teacher"}])
            return _FakeQuery([])

    monkeypatch.setattr(app_module.business_ops_service, "client", _FakeDb())

    snap = app_module._hydrate_admin_ops_snapshot()
    assert snap["total_orders"] == 6
    assert snap["paid_orders"] == 2
    assert snap["pending_payments"] == 2
    assert snap["expired_orders"] == 2
    assert snap["other_orders"] == 0
    assert snap["paid_orders"] + snap["pending_payments"] + snap["expired_orders"] + snap["other_orders"] == snap["total_orders"]
    assert snap["total_enrolled"] == 2

    admin_user = UserProfile(id="99999999-1111-4444-8888-999999990001", email="admin@zimweb.vn", email_verified=True, full_name="Admin", roles=["admin"])
    app.dependency_overrides[require_admin] = lambda: admin_user
    res = client.get("/api/v1/admin/operations/summary")
    assert res.status_code == 200
    body = res.json()
    assert body["orders_summary"] == {"total": 6, "paid": 2, "pending": 2, "expired": 2, "other": 0}
    assert body["classes_summary"]["total_enrolled"] == 2
    assert body["classes_summary"]["legacy_over_cap_classes"] == 1

    agent_res = run_admin_assistant_agent("kiểm tra đơn hàng", VerifiedUser(user_id=admin_user.id, role="admin"), ops_snapshot=snap)
    assert "hết hạn/hủy: **2**" in agent_res.reply


# ---------------------------------------------------------------------------
# 3. TEACHER AGENT ZERO-FABRICATION PARITY
# ---------------------------------------------------------------------------
def test_consistency_03_teacher_hydration_never_fabricates_band_5_0(monkeypatch):
    class _FakeQuery:
        def __init__(self, rows):
            self._rows = rows
        def select(self, *args, **kwargs):
            return self
        def eq(self, *args, **kwargs):
            return self
        def in_(self, *args, **kwargs):
            return self
        def limit(self, *args, **kwargs):
            return self
        def execute(self):
            return SimpleNamespace(data=self._rows, count=len(self._rows))

    class _FakeDb:
        def table(self, name):
            if name == "classes":
                return _FakeQuery([{"id": "cls-1", "code": "IELTS-5565-A", "name": "Sec A", "max_students": 8, "status": "ACTIVE"}])
            if name == "class_members":
                return _FakeQuery([{"student_id": "stu-null-band", "enrollment_status": "ENROLLED"}])
            if name == "profiles":
                return _FakeQuery([{"id": "stu-null-band", "full_name": "Lê Văn Test"}])
            if name == "student_learning_profiles":
                return _FakeQuery([{"user_id": "stu-null-band", "current_estimated_band": None, "target_overall_band": 6.5}])
            return _FakeQuery([])

    monkeypatch.setattr(app_module.business_ops_service, "client", _FakeDb())
    ctx = app_module._hydrate_teacher_class_context("IELTS-5565-A")
    assert ctx is not None
    assert "Lê Văn Test (Chưa đánh giá → 6.5)" in ctx["students_roster"]
    assert "Band 5.0" not in str(ctx["students_roster"])


# ---------------------------------------------------------------------------
# 4. STUDENT PROGRESS PROFILE <-> PRACTICE STUDIOS & EXCUSED ATTENDANCE
# ---------------------------------------------------------------------------
def test_consistency_04_studio_course_resolution_and_zim12_teacher_primacy(monkeypatch):
    stu_uid = "11111111-1111-4111-8111-111111111111"
    custom_course_id = "c0000005-0000-0000-0000-000000000005"

    class _FakeQuery:
        def __init__(self, rows):
            self._rows = rows
        def select(self, *args, **kwargs):
            return self
        def eq(self, *args, **kwargs):
            return self
        def in_(self, *args, **kwargs):
            return self
        def order(self, *args, **kwargs):
            return self
        def limit(self, *args, **kwargs):
            return self
        def execute(self):
            return SimpleNamespace(data=self._rows, count=len(self._rows))

    class _FakeDb:
        def table(self, name):
            if name == "class_members":
                return _FakeQuery([{"class_id": "cls-adv", "enrollment_status": "ENROLLED"}])
            if name == "classes":
                return _FakeQuery([{"id": "cls-adv", "code": "ADV-1", "name": "Advanced", "course_id": custom_course_id, "primary_teacher_id": "t-1"}])
            if name == "profiles":
                return _FakeQuery([{"id": stu_uid, "full_name": "Học Viên A"}])
            if name == "student_learning_profiles":
                return _FakeQuery([{"id": "lp-1", "user_id": stu_uid, "current_estimated_band": None, "target_overall_band": 7.0}])
            if name == "submissions":
                return _FakeQuery([{"id": "sub-1", "assignment_id": "a1", "status": "GRADED", "submitted_at": "2026-12-10T00:00:00Z"}])
            if name == "assessment_results":
                return _FakeQuery([{"submission_id": "sub-1", "assessor_role": "TEACHER", "overall_band": 6.0, "status": "TEACHER_REVIEWED"}])
            if name == "student_learning_events":
                return _FakeQuery([
                    {"skill": "listening", "activity_type": "AI_LISTENING_STUDIO", "is_correct": True, "evaluation_result": {"estimated_band": 7.5}, "source": "AI_CLASSROOM"},
                    {"skill": "speaking", "activity_type": "AI_SPEAKING_STUDIO", "is_correct": None, "evaluation_result": {"estimated_band": 7.0}, "source": "AI_CLASSROOM"},
                ])
            if name == "attendance_records":
                return _FakeQuery([
                    {"status": "PRESENT", "duration_minutes": 90},
                    {"status": "EXCUSED", "duration_minutes": 0},
                    {"status": "ABSENT", "duration_minutes": 0},
                ])
            return _FakeQuery([])

    fake_db = _FakeDb()
    monkeypatch.setattr(practice_svc.business_ops_service, "client", fake_db)
    assert practice_svc._resolve_student_course_id(stu_uid) == custom_course_id

    engine = AcademicIntelligenceEngine(client=fake_db)
    prof = engine.get_student_progress_profile(stu_uid)
    skills = prof["per_skill_assessment"]

    # Listening studio updates Listening with OBJECTIVE_KEY
    assert skills["listening"]["estimated_band"] == 7.5
    assert skills["listening"]["provenance"] == "OBJECTIVE_KEY"

    # Speaking has a TEACHER_GRADED submission (6.0), so AI_SPEAKING_STUDIO (7.0) MUST NOT override it (ZIM-12)
    assert skills["speaking"]["estimated_band"] == 6.0
    assert skills["speaking"]["provenance"] == "TEACHER_GRADED"

    # Attendance rate counts PRESENT + EXCUSED (2/3 = 66.7%)
    assert prof["weekly_target_progress"]["attendance_rate_percent"] == 66.7
