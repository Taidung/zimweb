"""Hardened automated tests for cross-role Student Activation & Course Unlock flow."""

from concurrent.futures import ThreadPoolExecutor
from datetime import datetime, timedelta, timezone
import sqlite3
from types import SimpleNamespace

import pytest
from fastapi.testclient import TestClient

import services.ai_knowledge.app as app_module
from services.ai_knowledge.activation_service import ActivationService
from services.ai_knowledge.app import app
from services.ai_knowledge.auth_service import get_current_user, require_admin, require_student
from services.ai_knowledge.models import UserProfile

client = TestClient(app)

ADMIN_USER = UserProfile(
    id="33333333-cccc-4444-8888-333333333333",
    email="admin@zimweb.vn",
    email_verified=True,
    full_name="Admin Director",
    roles=["admin"],
)

STUDENT_PRIMARY = UserProfile(
    id="11111111-aaaa-4444-8888-111111111111",
    email="Student.Unlock@zimweb.vn",
    email_verified=True,
    full_name="Student Unlock",
    roles=["student"],
)

STUDENT_UNVERIFIED = UserProfile(
    id="44444444-dddd-4444-8888-444444444444",
    email="student.unlock@zimweb.vn",
    email_verified=False,
    full_name="Unverified Student",
    roles=["student"],
)

STUDENT_OTHER = UserProfile(
    id="22222222-bbbb-4444-8888-222222222222",
    email="other.student@zimweb.vn",
    email_verified=True,
    full_name="Other Student",
    roles=["student"],
)

COURSE_A = "caaaaaaa-5565-4444-8888-556555655565"
COURSE_B = "cbbbbbbb-7075-4444-8888-707570757075"


@pytest.fixture(autouse=True)
def isolated_activation_db(tmp_path, monkeypatch):
    """Provide an isolated SQLite ActivationService per test and clean overrides."""
    db_file = tmp_path / "activation_test.sqlite3"
    svc = ActivationService(db_path=db_file)
    monkeypatch.setattr(app_module, "activation_service", svc)
    app.dependency_overrides.clear()
    yield db_file, svc
    app.dependency_overrides.clear()


def test_01_unenrolled_student_status_is_locked(monkeypatch):
    monkeypatch.setattr(app_module, "_check_existing_student_unlock", lambda *args, **kwargs: None)
    unverified_student = UserProfile(
        id="11111111-aaaa-4444-8888-111111111111",
        email="student.unlock@zimweb.vn",
        email_verified=False,
        full_name="Unverified Student",
        roles=["student"],
    )
    app.dependency_overrides[require_student] = lambda: unverified_student

    res = client.get("/api/v1/student/activation/status")
    assert res.status_code == 200
    body = res.json()
    assert body["unlocked"] is False
    assert body["course_id"] is None
    assert body["unlocked_course_ids"] == []

    # Verified student querying a specific unpaid course_id also stays locked
    app.dependency_overrides[require_student] = lambda: STUDENT_PRIMARY
    res_course = client.get(f"/api/v1/student/activation/status?course_id={COURSE_A}")
    assert res_course.status_code == 200
    assert res_course.json()["unlocked"] is False


def test_02_student_cannot_issue_activation_code():
    unauth = client.post(
        "/api/v1/admin/orders/ZIM-TEST-001/issue-activation-code",
        json={"student_email": "student.unlock@zimweb.vn", "course_id": COURSE_A},
    )
    assert unauth.status_code == 401

    app.dependency_overrides[get_current_user] = lambda: STUDENT_PRIMARY
    forbidden = client.post(
        "/api/v1/admin/orders/ZIM-TEST-001/issue-activation-code",
        json={"student_email": "student.unlock@zimweb.vn", "course_id": COURSE_A},
    )
    assert forbidden.status_code == 403


def test_03_admin_issues_hashed_code_with_audit_and_idempotency(isolated_activation_db):
    db_file, svc = isolated_activation_db
    app.dependency_overrides[require_admin] = lambda: ADMIN_USER

    payload = {
        "student_email": "  Student.Unlock@ZIMWEB.VN ",
        "course_id": COURSE_A,
        "student_name": "Student Unlock",
        "idempotency_key": "idem-order-001",
    }
    res1 = client.post("/api/v1/admin/orders/ZIM-TEST-001/issue-activation-code", json=payload)
    assert res1.status_code == 200
    b1 = res1.json()
    code = b1["activation_code"]
    assert code.startswith("ZIM-ACT-")
    assert b1["student_email"] == "student.unlock@zimweb.vn"
    assert b1["idempotent_replay"] is False

    # Plaintext code must NOT exist in SQLite table
    with sqlite3.connect(db_file) as conn:
        rows = conn.execute("SELECT code_hash, code_hint, status FROM activation_codes").fetchall()
    assert len(rows) == 1
    assert rows[0][0] != code
    assert rows[0][0] == svc.hash_code(code)
    assert rows[0][2] == "ISSUED"

    # Audit log recorded
    logs = svc.list_audit_logs()
    assert any(l["event_type"] == "ISSUE" and l["order_code"] == "ZIM-TEST-001" for l in logs)

    # Idempotent replay does not create a second code
    res2 = client.post("/api/v1/admin/orders/ZIM-TEST-001/issue-activation-code", json=payload)
    assert res2.status_code == 200
    b2 = res2.json()
    assert b2["idempotent_replay"] is True
    assert b2["id"] == b1["id"]
    assert "activation_code" not in b2


def test_04_unverified_email_student_rejected():
    app.dependency_overrides[require_admin] = lambda: ADMIN_USER
    code = client.post(
        "/api/v1/admin/orders/ZIM-TEST-002/issue-activation-code",
        json={"student_email": "student.unlock@zimweb.vn", "course_id": COURSE_A},
    ).json()["activation_code"]

    app.dependency_overrides[require_student] = lambda: STUDENT_UNVERIFIED
    res = client.post("/api/v1/student/activation/unlock", json={"activation_code": code})
    assert res.status_code == 403


def test_05_different_student_email_rejected():
    app.dependency_overrides[require_admin] = lambda: ADMIN_USER
    code = client.post(
        "/api/v1/admin/orders/ZIM-TEST-003/issue-activation-code",
        json={"student_email": "student.unlock@zimweb.vn", "course_id": COURSE_A},
    ).json()["activation_code"]

    app.dependency_overrides[require_student] = lambda: STUDENT_OTHER
    res = client.post("/api/v1/student/activation/unlock", json={"activation_code": code})
    assert res.status_code == 403


def test_06_wrong_course_id_rejected():
    app.dependency_overrides[require_admin] = lambda: ADMIN_USER
    code = client.post(
        "/api/v1/admin/orders/ZIM-TEST-004/issue-activation-code",
        json={"student_email": "student.unlock@zimweb.vn", "course_id": COURSE_A},
    ).json()["activation_code"]

    app.dependency_overrides[require_student] = lambda: STUDENT_PRIMARY
    res = client.post(
        "/api/v1/student/activation/unlock",
        json={"activation_code": code, "course_id": COURSE_B},
    )
    assert res.status_code == 403


def test_07_expired_code_rejected_with_410(isolated_activation_db):
    db_file, _ = isolated_activation_db
    app.dependency_overrides[require_admin] = lambda: ADMIN_USER
    issued = client.post(
        "/api/v1/admin/orders/ZIM-TEST-005/issue-activation-code",
        json={"student_email": "student.unlock@zimweb.vn", "course_id": COURSE_A},
    ).json()

    past_iso = (datetime.now(timezone.utc) - timedelta(hours=1)).isoformat()
    with sqlite3.connect(db_file) as conn:
        conn.execute("UPDATE activation_codes SET expires_at = ? WHERE id = ?", (past_iso, issued["id"]))
        conn.commit()

    app.dependency_overrides[require_student] = lambda: STUDENT_PRIMARY
    res = client.post(
        "/api/v1/student/activation/unlock",
        json={"activation_code": issued["activation_code"]},
    )
    assert res.status_code == 410


def test_08_unlock_filters_open_classes_strictly(monkeypatch):
    app.dependency_overrides[require_admin] = lambda: ADMIN_USER
    code = client.post(
        "/api/v1/admin/orders/ZIM-TEST-006/issue-activation-code",
        json={"student_email": "student.unlock@zimweb.vn", "course_id": COURSE_A},
    ).json()["activation_code"]

    mock_classes = [
        {
            "id": "cls-valid",
            "code": "IELTS-VALID-01",
            "course_id": COURSE_A,
            "is_published": True,
            "status": "ACTIVE",
            "max_students": 8,
            "available_seats": 3,
            "is_full": False,
            "skills_taught": ["Listening", "Speaking", "Reading", "Writing"],
        },
        {
            "id": "cls-full",
            "code": "IELTS-FULL-01",
            "course_id": COURSE_A,
            "is_published": True,
            "status": "ACTIVE",
            "max_students": 8,
            "available_seats": 0,
            "is_full": True,
            "skills_taught": ["Listening", "Speaking", "Reading", "Writing"],
        },
        {
            "id": "cls-test-only",
            "code": "IELTS-DEMO-QA",
            "course_id": COURSE_A,
            "is_published": True,
            "status": "TEST_ONLY",
            "max_students": 8,
            "available_seats": 6,
            "is_full": False,
            "skills_taught": ["Listening", "Speaking", "Reading", "Writing"],
        },
        {
            "id": "cls-missing-skill",
            "code": "IELTS-2SKILL",
            "course_id": COURSE_A,
            "is_published": True,
            "status": "ACTIVE",
            "max_students": 8,
            "available_seats": 4,
            "is_full": False,
            "skills_taught": ["Reading", "Writing"],
        },
        {
            "id": "cls-wrong-course",
            "code": "IELTS-OTHER-COURSE",
            "course_id": COURSE_B,
            "is_published": True,
            "status": "ACTIVE",
            "max_students": 8,
            "available_seats": 5,
            "is_full": False,
            "skills_taught": ["Listening", "Speaking", "Reading", "Writing"],
        },
    ]
    monkeypatch.setattr(
        app_module.scheduling_service,
        "list_available_classes",
        lambda course_id, include_unpublished=False: mock_classes,
    )

    app.dependency_overrides[require_student] = lambda: STUDENT_PRIMARY
    res = client.post("/api/v1/student/activation/unlock", json={"activation_code": code})
    assert res.status_code == 200
    body = res.json()
    assert body["unlocked"] is True
    assert [c["id"] for c in body["open_classes"]] == ["cls-valid"]
    assert body["open_classes"][0]["remaining_seats"] == 3


def test_09_persists_across_backend_restart_and_prevents_reuse(isolated_activation_db, monkeypatch):
    db_file, _ = isolated_activation_db
    monkeypatch.setattr(app_module, "_check_existing_student_unlock", lambda *args, **kwargs: None)
    app.dependency_overrides[require_admin] = lambda: ADMIN_USER
    code = client.post(
        "/api/v1/admin/orders/ZIM-TEST-007/issue-activation-code",
        json={"student_email": "student.unlock@zimweb.vn", "course_id": COURSE_A},
    ).json()["activation_code"]

    app.dependency_overrides[require_student] = lambda: STUDENT_PRIMARY
    assert client.post("/api/v1/student/activation/unlock", json={"activation_code": code}).status_code == 200

    # Simulate backend restart by creating a fresh ActivationService instance pointing to the same SQLite file
    restarted_svc = ActivationService(db_path=db_file)
    monkeypatch.setattr(app_module, "activation_service", restarted_svc)

    status_res = client.get("/api/v1/student/activation/status")
    assert status_res.status_code == 200
    assert status_res.json()["unlocked"] is True
    assert COURSE_A in status_res.json()["unlocked_course_ids"]

    reuse_res = client.post("/api/v1/student/activation/unlock", json={"activation_code": code})
    assert reuse_res.status_code == 409


def test_10_concurrent_redemption_only_allows_one_winner(isolated_activation_db):
    _, svc = isolated_activation_db
    issued = svc.issue_code(
        order_code="ZIM-RACE-001",
        student_email="student.unlock@zimweb.vn",
        course_id=COURSE_A,
        issued_by=ADMIN_USER.id,
    )
    code = issued["activation_code"]

    def attempt_redeem(_):
        try:
            svc.redeem_code(
                activation_code=code,
                user_id=STUDENT_PRIMARY.id,
                user_email=STUDENT_PRIMARY.email,
                email_verified=True,
            )
            return "SUCCESS"
        except FileExistsError:
            return "ALREADY_USED"

    with ThreadPoolExecutor(max_workers=6) as pool:
        outcomes = list(pool.map(attempt_redeem, range(6)))

    assert outcomes.count("SUCCESS") == 1
    assert outcomes.count("ALREADY_USED") == 5


def test_11_course_scoped_isolation_course_a_does_not_unlock_course_b(monkeypatch):
    monkeypatch.setattr(app_module, "_check_existing_student_unlock", lambda *args, **kwargs: None)
    app.dependency_overrides[require_admin] = lambda: ADMIN_USER
    code = client.post(
        "/api/v1/admin/orders/ZIM-TEST-008/issue-activation-code",
        json={"student_email": "student.unlock@zimweb.vn", "course_id": COURSE_A},
    ).json()["activation_code"]

    app.dependency_overrides[require_student] = lambda: STUDENT_PRIMARY
    assert client.post("/api/v1/student/activation/unlock", json={"activation_code": code}).status_code == 200

    res_a = client.get(f"/api/v1/student/activation/status?course_id={COURSE_A}")
    assert res_a.status_code == 200
    assert res_a.json()["unlocked"] is True

    res_b = client.get(f"/api/v1/student/activation/status?course_id={COURSE_B}")
    assert res_b.status_code == 200
    assert res_b.json()["unlocked"] is False


def test_12_db_fallback_distinguishes_paid_vs_pending_and_enrolled_vs_dropped(monkeypatch):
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
        "class_members": [
            {"student_id": STUDENT_PRIMARY.id, "class_id": "cls-dropped", "enrollment_status": "DROPPED"},
        ],
        "classes": [
            {"id": "cls-dropped", "course_id": COURSE_A},
            {"id": "cls-active", "course_id": COURSE_A},
        ],
        "course_orders": [
            {"user_id": STUDENT_PRIMARY.id, "course_id": COURSE_A, "payment_status": "PENDING", "contact_email": "student.unlock@zimweb.vn"},
            {"user_id": STUDENT_PRIMARY.id, "course_id": COURSE_B, "payment_status": "REFUNDED", "contact_email": "student.unlock@zimweb.vn"},
        ],
    }
    monkeypatch.setattr(app_module.business_ops_service, "client", FakeClient(fake_tables))

    # Pending/Refunded orders and DROPPED membership must NOT unlock
    assert app_module._check_existing_student_unlock(STUDENT_PRIMARY.id, STUDENT_PRIMARY.email) is None

    # Paid order for COURSE_A unlocks COURSE_A only, not COURSE_B
    fake_tables["course_orders"].append(
        {"user_id": STUDENT_PRIMARY.id, "course_id": COURSE_A, "payment_status": "PAID", "contact_email": "student.unlock@zimweb.vn"}
    )
    res_a = app_module._check_existing_student_unlock(STUDENT_PRIMARY.id, STUDENT_PRIMARY.email, course_id=COURSE_A)
    assert res_a is not None and res_a["unlocked"] is True and res_a["source"] == "course_orders"
    assert app_module._check_existing_student_unlock(STUDENT_PRIMARY.id, STUDENT_PRIMARY.email, course_id=COURSE_B) is None


def test_verified_email_without_payment_or_enrollment_stays_locked(monkeypatch):
    monkeypatch.setattr(app_module, "_check_existing_student_unlock", lambda *args, **kwargs: None)

    for email_addr in ("Student.Demo@GMAIL.COM", "hocvien@outlook.com", "sv.ptit@ptit.edu.vn"):
        verified_user = UserProfile(
            id="55555555-eeee-4444-8888-555555555555",
            email=email_addr,
            email_verified=True,
            full_name="Verified Student",
            roles=["student"],
        )
        app.dependency_overrides[require_student] = lambda u=verified_user: u
        r_ok = client.get("/api/v1/student/activation/status")
        assert r_ok.status_code == 200
        assert r_ok.json()["unlocked"] is False
        assert r_ok.json()["course_id"] is None

        # Course-specific check also remains locked without paid order/activation code
        r_course = client.get(f"/api/v1/student/activation/status?course_id={COURSE_A}")
        assert r_course.status_code == 200
        assert r_course.json()["unlocked"] is False

    # Unverified email remains locked
    unverified_user = UserProfile(
        id="66666666-ffff-4444-8888-666666666666",
        email="unverified@outlook.com",
        email_verified=False,
        full_name="Unverified Student",
        roles=["student"],
    )
    app.dependency_overrides[require_student] = lambda: unverified_user
    r_unv = client.get("/api/v1/student/activation/status")
    assert r_unv.status_code == 200
    assert r_unv.json()["unlocked"] is False

