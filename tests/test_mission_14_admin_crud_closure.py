"""Mission 14 tests: DTO-12 (updateAdminStudent & updateAdminTeacher persistence + read-back) & RBAC."""

from fastapi.testclient import TestClient

import services.ai_knowledge.business_operations_service as bos_module
from services.ai_knowledge.app import app, business_ops_service
from services.ai_knowledge.auth_service import get_current_user, require_admin
from services.ai_knowledge.models import UserProfile

client = TestClient(app)

ADMIN_USER = UserProfile(
    id="33333333-cccc-4444-8888-333333333333",
    email="admin@zimweb.vn",
    email_verified=True,
    full_name="Admin Director",
    roles=["admin"],
)

STUDENT_USER = UserProfile(
    id="11111111-aaaa-4444-8888-111111111111",
    email="student@zimweb.vn",
    email_verified=True,
    full_name="Student",
    roles=["student"],
)


def test_01_non_admin_cannot_update_student_or_teacher():
    app.dependency_overrides[get_current_user] = lambda: STUDENT_USER
    try:
        r1 = client.put("/api/v1/admin/students/stu-1", json={"full_name": "Hack"})
        r2 = client.put("/api/v1/admin/teachers/tea-1", json={"full_name": "Hack"})
        assert r1.status_code == 403
        assert r2.status_code == 403
    finally:
        app.dependency_overrides.clear()


def test_02_admin_update_student_persists_all_fields_and_reads_back(monkeypatch):
    monkeypatch.setattr(business_ops_service, "client", None)
    bos_module.MEM_ADMIN_STUDENTS["stu-m14-1"] = {
        "id": "stu-m14-1",
        "full_name": "Old Student",
        "phone_number": "0900000000",
        "current_band": 5.0,
        "target_band": 6.0,
        "account_status": "ACTIVE",
    }
    app.dependency_overrides[require_admin] = lambda: ADMIN_USER
    try:
        upd = client.put(
            "/api/v1/admin/students/stu-m14-1",
            json={
                "full_name": "Updated Student M14",
                "current_band": 5.5,
                "target_band": 7.0,
                "phone": "0912345678",
            },
        )
        assert upd.status_code == 200
        body = upd.json()
        assert body["status"] == "SUCCESS"
        assert body["updated"]["full_name"] == "Updated Student M14"
        assert body["updated"]["phone_number"] == "0912345678"
        assert body["updated"]["current_estimated_band"] == 5.5
        assert body["updated"]["target_overall_band"] == 7.0

        # Read-back from in-memory catalog
        stu = bos_module.MEM_ADMIN_STUDENTS["stu-m14-1"]
        assert stu["full_name"] == "Updated Student M14"
        assert stu["phone_number"] == "0912345678"
        assert stu["current_band"] == 5.5
        assert stu["target_band"] == 7.0
    finally:
        bos_module.MEM_ADMIN_STUDENTS.pop("stu-m14-1", None)
        app.dependency_overrides.clear()


def test_03_admin_update_teacher_persists_credentials_and_band_and_reads_back(monkeypatch):
    monkeypatch.setattr(business_ops_service, "client", None)
    bos_module.MEM_ADMIN_TEACHERS["tea-m14-1"] = {
        "id": "tea-m14-1",
        "full_name": "Old Teacher",
        "ielts_overall": 8.0,
        "credentials": "Old Bio",
        "account_status": "ACTIVE",
    }
    app.dependency_overrides[require_admin] = lambda: ADMIN_USER
    try:
        upd = client.put(
            "/api/v1/admin/teachers/tea-m14-1",
            json={
                "full_name": "Updated Teacher M14",
                "ielts_band": 8.5,
                "bio": "IELTS 8.5 · 7 năm kinh nghiệm",
            },
        )
        assert upd.status_code == 200
        body = upd.json()
        assert body["status"] == "SUCCESS"
        assert body["updated"]["full_name"] == "Updated Teacher M14"
        assert body["updated"]["bio"] == "IELTS 8.5 · 7 năm kinh nghiệm"
        assert body["updated"]["ielts_overall"] == 8.5

        # Read-back via GET /api/v1/admin/teachers
        listed = client.get("/api/v1/admin/teachers")
        assert listed.status_code == 200
        raw_listed = listed.json()
        teachers = raw_listed if isinstance(raw_listed, list) else raw_listed.get("teachers", [])
        match = next(t for t in teachers if t["id"] == "tea-m14-1")
        assert match["full_name"] == "Updated Teacher M14"
        assert match["ielts_overall"] == 8.5
        assert match["credentials"] == "IELTS 8.5 · 7 năm kinh nghiệm"
    finally:
        bos_module.MEM_ADMIN_TEACHERS.pop("tea-m14-1", None)
        app.dependency_overrides.clear()
