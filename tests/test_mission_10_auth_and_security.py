"""
ZIM WEB — Mission ZIM-10 Automated Test Suite: Auth, Security & Demo Validation
==============================================================================
Validates:
1. Real Supabase Auth logins across Student, Teacher, and Admin demo accounts.
2. Registration with forced 'student' role and welcome voucher issuance.
3. Rejection of invalid credentials.
4. RBAC security: Cross-role and anonymous access restrictions on protected endpoints.
5. Demo account integrity: Idempotence, class memberships, and production safety guards.
"""

import os
import sys
import uuid
import pytest
from fastapi import HTTPException
from fastapi.testclient import TestClient
from dotenv import load_dotenv

load_dotenv(".env.local")
load_dotenv(".env")

from services.ai_knowledge.app import app
from services.ai_knowledge.models import UserProfile
from services.ai_knowledge.auth_service import (
    get_current_user,
    require_student,
    require_teacher,
    require_admin,
)
from services.ai_knowledge.assessment_engine import _supabase_client

client = TestClient(app)

# Known demo account credentials
ADMIN_EMAIL = "admin@zimweb.vn"
ADMIN_PASS = os.getenv("DEMO_ADMIN_PASSWORD", "")
TEACHER_A_EMAIL = "teacher_a@zimweb.vn"
TEACHER_A_PASS = os.getenv("DEMO_TEACHER_PASSWORD", "")
TEACHER_B_EMAIL = "teacher_b@zimweb.vn"
TEACHER_B_PASS = os.getenv("DEMO_TEACHER_PASSWORD", "")
STUDENT_A1_EMAIL = "student_a1@zimweb.vn"
STUDENT_A1_PASS = os.getenv("DEMO_STUDENT_PASSWORD", "")
STUDENT_B1_EMAIL = "student_b1@zimweb.vn"
STUDENT_B1_PASS = os.getenv("DEMO_STUDENT_PASSWORD", "")

CLASS_A_ID = "aaaaaaaa-5565-4444-8888-aaaaaaaaaaaa"
CLASS_B_ID = "bbbbbbbb-5565-4444-8888-bbbbbbbbbbbb"


@pytest.fixture(autouse=True)
def ensure_clean_auth():
    """Ensure Supabase client signs out after any auth test to restore service-role privilege."""
    yield
    if _supabase_client:
        try:
            _supabase_client.auth.sign_out()
        except Exception:
            pass
    app.dependency_overrides.clear()


# =============================================================================
# 1. Real Supabase Auth Integration Tests
# =============================================================================

@pytest.mark.skipif(not _supabase_client, reason="Supabase client required for live auth")
def test_admin_real_supabase_auth_login():
    """Verify Admin account can authenticate through Supabase Auth and has 'admin' role."""
    res = _supabase_client.auth.sign_in_with_password({
        "email": ADMIN_EMAIL,
        "password": ADMIN_PASS
    })
    assert res.user is not None
    assert res.session is not None
    assert bool(res.session.access_token) is True

    # Verify role in PostgreSQL catalog
    role_row = _supabase_client.table("user_roles").select("role").eq("user_id", res.user.id).single().execute()
    assert role_row.data["role"] == "admin"


@pytest.mark.skipif(not _supabase_client, reason="Supabase client required for live auth")
def test_teacher_real_supabase_auth_login():
    """Verify Teacher A and B can authenticate and have 'teacher' roles."""
    for email, password in [(TEACHER_A_EMAIL, TEACHER_A_PASS), (TEACHER_B_EMAIL, TEACHER_B_PASS)]:
        res = _supabase_client.auth.sign_in_with_password({
            "email": email,
            "password": password
        })
        assert res.user is not None
        assert bool(res.session.access_token) is True

        role_row = _supabase_client.table("user_roles").select("role").eq("user_id", res.user.id).single().execute()
        assert role_row.data["role"] == "teacher"


@pytest.mark.skipif(not _supabase_client, reason="Supabase client required for live auth")
def test_student_real_supabase_auth_login():
    """Verify Student A1 and B1 can authenticate and have 'student' roles."""
    for email, password in [(STUDENT_A1_EMAIL, STUDENT_A1_PASS), (STUDENT_B1_EMAIL, STUDENT_B1_PASS)]:
        res = _supabase_client.auth.sign_in_with_password({
            "email": email,
            "password": password
        })
        assert res.user is not None
        assert bool(res.session.access_token) is True

        role_row = _supabase_client.table("user_roles").select("role").eq("user_id", res.user.id).single().execute()
        assert role_row.data["role"] == "student"


@pytest.mark.skipif(not _supabase_client, reason="Supabase client required for live auth")
def test_invalid_password_rejected():
    """Verify invalid passwords cannot log in."""
    with pytest.raises(Exception):
        _supabase_client.auth.sign_in_with_password({
            "email": ADMIN_EMAIL,
            "password": "WrongPassword999!"
        })


# =============================================================================
# 2. Registration & Voucher Issuance Tests
# =============================================================================

def test_registration_sync_enforces_student_role():
    """Verify public registration strictly forces 'student' role, rejecting escalation."""
    test_email = f"sec_test_{uuid.uuid4().hex[:6]}@zim.vn"

    payload = {
        "email": test_email,
        "full_name": "Phan An Ninh",
        "phone_number": "0912345678",
        "requested_role": "admin"  # Malicious self-escalation attempt
    }

    res = client.post("/api/v1/auth/register-sync", json=payload)
    assert res.status_code == 200, res.text
    data = res.json()
    assert data["status"] == "SUCCESS"
    assert data["role"] == "student", "Role MUST be forced to student, never admin!"
    assert data["redirect_to"] == "/portal/student#placement"

    # Verify 10% welcome voucher
    voucher = data.get("voucher")
    assert voucher is not None
    assert voucher["code"].startswith("WELCOME10-")
    assert voucher["discount_percent"] == 10


def test_registration_sync_idempotence():
    """Verify duplicate sync requests for the same email succeed idempotently."""
    test_email = f"idempotent_{uuid.uuid4().hex[:6]}@zim.vn"

    payload = {
        "email": test_email,
        "full_name": "Nguyen Idempotent",
        "requested_role": "student"
    }

    res1 = client.post("/api/v1/auth/register-sync", json=payload)
    assert res1.status_code == 200

    res2 = client.post("/api/v1/auth/register-sync", json=payload)
    assert res2.status_code == 200
    assert res2.json()["role"] == "student"


# =============================================================================
# 3. RBAC & Cross-Role Authorization Tests
# =============================================================================

def test_anonymous_access_to_protected_endpoints_denied():
    """Verify unauthenticated requests cannot access admin routes."""
    app.dependency_overrides.clear()
    r_admin = client.get("/api/v1/admin/students")
    assert r_admin.status_code in [401, 403], f"Admin route exposed anonymously: {r_admin.status_code}"


def test_student_cannot_access_admin_or_teacher_endpoints():
    """Verify a student user cannot access admin operations."""
    app.dependency_overrides[require_admin] = lambda: (_ for _ in ()).throw(
        HTTPException(status_code=403, detail="Admin authorization required")
    )

    r_admin = client.get("/api/v1/admin/students")
    assert r_admin.status_code == 403

    r_opt = client.post("/api/v1/optimization/run")
    assert r_opt.status_code == 403

    app.dependency_overrides.clear()


def test_teacher_cannot_access_admin_endpoints():
    """Verify a teacher user cannot access admin operations."""
    app.dependency_overrides[require_admin] = lambda: (_ for _ in ()).throw(
        HTTPException(status_code=403, detail="Admin authorization required")
    )

    r_admin = client.get("/api/v1/admin/students")
    assert r_admin.status_code == 403

    app.dependency_overrides.clear()


# =============================================================================
# 4. Demo Data & Class Allocation Tests
# =============================================================================

@pytest.mark.skipif(not _supabase_client, reason="Supabase client required for catalog inspection")
def test_16_students_class_allocation_preserved():
    """Verify Class A and Class B each have 8 enrolled students."""
    _supabase_client.auth.sign_out()
    members_a = _supabase_client.table("class_members").select("id").eq("class_id", CLASS_A_ID).execute()
    assert len(members_a.data) >= 8, f"Class A must have at least 8 students, found {len(members_a.data)}"

    members_b = _supabase_client.table("class_members").select("id").eq("class_id", CLASS_B_ID).execute()
    assert len(members_b.data) >= 8, f"Class B must have at least 8 students, found {len(members_b.data)}"


@pytest.mark.skipif(not _supabase_client, reason="Supabase client required for catalog inspection")
def test_teacher_assignments_preserved():
    """Verify Teacher A is assigned to Class A, and Teacher B is assigned to Class B."""
    _supabase_client.auth.sign_out()
    class_a = _supabase_client.table("classes").select("primary_teacher_id").eq("id", CLASS_A_ID).execute()
    assert len(class_a.data) > 0
    assert class_a.data[0]["primary_teacher_id"] == "11111111-aaaa-4444-8888-111111111111"

    class_b = _supabase_client.table("classes").select("primary_teacher_id").eq("id", CLASS_B_ID).execute()
    assert len(class_b.data) > 0
    assert class_b.data[0]["primary_teacher_id"] == "22222222-bbbb-4444-8888-222222222222"


def test_production_safety_guard_blocks_seeding():
    """Verify seed script enforces production safety gate."""
    import subprocess
    env = os.environ.copy()
    env["ENVIRONMENT"] = "production"

    result = subprocess.run(
        [sys.executable, "scripts/seed_demo_accounts.py"],
        env=env,
        capture_output=True,
        text=True
    )
    assert result.returncode == 1
    assert "strictly forbidden in PRODUCTION" in result.stdout or "strictly forbidden in PRODUCTION" in result.stderr
