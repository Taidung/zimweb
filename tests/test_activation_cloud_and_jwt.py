"""Tests for ActivationService Supabase cloud adapter and Supabase JWT email verification."""

from datetime import datetime, timezone
from types import SimpleNamespace
import pytest
from fastapi.testclient import TestClient

import services.ai_knowledge.app as app_module
import services.ai_knowledge.auth_service as auth_module
from services.ai_knowledge.activation_service import ActivationService
from services.ai_knowledge.app import app

client = TestClient(app)

COURSE_A = "caaaaaaa-5565-4444-8888-556555655565"
STUDENT_ID = "11111111-aaaa-4444-8888-111111111111"
ADMIN_ID = "33333333-cccc-4444-8888-333333333333"


class FakeSupabaseQuery:
    def __init__(self, store, table_name):
        self._store = store
        self._table = table_name
        self._filters = []
        self._limit = None
        self._insert_payload = None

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

    def insert(self, payload):
        self._insert_payload = payload
        return self

    def execute(self):
        if self._insert_payload is not None:
            row = dict(self._insert_payload)
            self._store[self._table].append(row)
            return SimpleNamespace(data=[row])
        rows = list(self._store[self._table])
        for col, val in self._filters:
            rows = [r for r in rows if r.get(col) == val]
        if self._limit is not None:
            rows = rows[: self._limit]
        return SimpleNamespace(data=rows)


class FakeSupabaseClient:
    def __init__(self, fail_probe=False):
        self.fail_probe = fail_probe
        self.tables = {
            "activation_codes": [],
            "student_course_unlocks": [],
            "activation_audit_logs": [],
        }

    def table(self, name):
        if self.fail_probe and name == "activation_codes":
            raise RuntimeError("relation public.activation_codes does not exist")
        return FakeSupabaseQuery(self.tables, name)

    def rpc(self, fn_name, params):
        assert fn_name == "redeem_student_activation_code"
        code_hash = params["p_code_hash"]
        user_id = params["p_user_id"]
        user_email = (params["p_user_email"] or "").strip().lower()
        req_course = params.get("p_requested_course_id")

        match = next(
            (r for r in self.tables["activation_codes"] if r["code_hash"] == code_hash),
            None,
        )
        if not match:
            return SimpleNamespace(execute=lambda: SimpleNamespace(data={"outcome": "NOT_FOUND"}))
        if match["status"] == "USED":
            return SimpleNamespace(execute=lambda: SimpleNamespace(data={"outcome": "ALREADY_USED"}))
        if match["status"] == "EXPIRED":
            return SimpleNamespace(execute=lambda: SimpleNamespace(data={"outcome": "EXPIRED"}))
        if match["student_email"] != user_email:
            return SimpleNamespace(execute=lambda: SimpleNamespace(data={"outcome": "EMAIL_MISMATCH"}))
        if match.get("student_user_id") and match["student_user_id"] != user_id:
            return SimpleNamespace(execute=lambda: SimpleNamespace(data={"outcome": "USER_MISMATCH"}))
        if req_course and req_course != match["course_id"]:
            return SimpleNamespace(execute=lambda: SimpleNamespace(data={"outcome": "COURSE_MISMATCH"}))

        match["status"] = "USED"
        now_iso = datetime.now(timezone.utc).isoformat()
        self.tables["student_course_unlocks"].append(
            {
                "user_id": user_id,
                "course_id": match["course_id"],
                "order_code": match["order_code"],
                "unlocked_at": now_iso,
            }
        )
        return SimpleNamespace(
            execute=lambda: SimpleNamespace(
                data={
                    "outcome": "SUCCESS",
                    "unlocked": True,
                    "course_id": match["course_id"],
                    "order_code": match["order_code"],
                    "code_hint": match["code_hint"],
                    "unlocked_at": now_iso,
                }
            )
        )


def test_01_auto_mode_selects_supabase_when_probe_succeeds_and_sqlite_when_missing(tmp_path):
    cloud_svc = ActivationService(supabase_client=FakeSupabaseClient(fail_probe=False), backend_mode="auto")
    assert cloud_svc.storage_mode == "supabase"

    fallback_svc = ActivationService(
        db_path=tmp_path / "fallback.sqlite3",
        supabase_client=FakeSupabaseClient(fail_probe=True),
        backend_mode="auto",
    )
    assert fallback_svc.storage_mode == "sqlite"


def test_02_supabase_mode_issue_idempotency_and_atomic_rpc_redemption():
    fake_sb = FakeSupabaseClient()
    svc = ActivationService(supabase_client=fake_sb, backend_mode="supabase")
    assert svc.storage_mode == "supabase"

    issued = svc.issue_code(
        order_code="ZIM-CLOUD-001",
        student_email="Student.Cloud@ZIMWEB.VN",
        course_id=COURSE_A,
        issued_by=ADMIN_ID,
        idempotency_key="idem-cloud-1",
    )
    code = issued["activation_code"]
    assert len(fake_sb.tables["activation_codes"]) == 1
    assert fake_sb.tables["activation_codes"][0]["code_hash"] == svc.hash_code(code)
    assert fake_sb.tables["activation_codes"][0]["code_hash"] != code

    replay = svc.issue_code(
        order_code="ZIM-CLOUD-001",
        student_email="student.cloud@zimweb.vn",
        course_id=COURSE_A,
        issued_by=ADMIN_ID,
        idempotency_key="idem-cloud-1",
    )
    assert replay["idempotent_replay"] is True
    assert "activation_code" not in replay
    assert len(fake_sb.tables["activation_codes"]) == 1

    # Wrong email rejected
    with pytest.raises(PermissionError):
        svc.redeem_code(code, user_id=STUDENT_ID, user_email="other@zimweb.vn", email_verified=True)

    # Matching email succeeds
    redeemed = svc.redeem_code(code, user_id=STUDENT_ID, user_email="student.cloud@zimweb.vn", email_verified=True)
    assert redeemed["unlocked"] is True
    assert redeemed["course_id"] == COURSE_A

    # Unlock visible via get_student_unlocks
    unlocks = svc.get_student_unlocks(STUDENT_ID)
    assert len(unlocks) == 1
    assert unlocks[0]["course_id"] == COURSE_A

    # Reuse rejected
    with pytest.raises(FileExistsError):
        svc.redeem_code(code, user_id=STUDENT_ID, user_email="student.cloud@zimweb.vn", email_verified=True)


def test_03_jwt_email_verified_and_spoof_resistance(tmp_path, monkeypatch):
    monkeypatch.setenv("NEXT_PUBLIC_SUPABASE_URL", "https://example.supabase.co")
    monkeypatch.setenv("NEXT_PUBLIC_SUPABASE_PUBLISHABLE_KEY", "anon-test-key")

    svc = ActivationService(db_path=tmp_path / "jwt_test.sqlite3")
    monkeypatch.setattr(app_module, "activation_service", svc)
    issued = svc.issue_code(
        order_code="ZIM-JWT-001",
        student_email="verified.student@zimweb.vn",
        course_id=COURSE_A,
        issued_by=ADMIN_ID,
    )
    code = issued["activation_code"]

    def make_httpx_client(user_payload, status_code=200):
        class FakeHttpxClient:
            def __init__(self, **_kwargs):
                pass

            def __enter__(self):
                return self

            def __exit__(self, *_args):
                return False

            def get(self, url, **_kwargs):
                if "/auth/v1/user" in url:
                    return SimpleNamespace(status_code=status_code, json=lambda: user_payload)
                return SimpleNamespace(status_code=200, json=lambda: [{"role": "student"}])

        return FakeHttpxClient

    # 1. Expired / invalid JWT -> 401
    monkeypatch.setattr(auth_module.httpx, "Client", make_httpx_client({}, status_code=401))
    res_401 = client.post(
        "/api/v1/student/activation/unlock",
        headers={"Authorization": "Bearer expired.jwt.token"},
        json={"activation_code": code},
    )
    assert res_401.status_code == 401

    # 2. Unverified Supabase JWT (no email_confirmed_at/confirmed_at) -> 403 even if frontend sends spoofed fields
    monkeypatch.setattr(
        auth_module.httpx,
        "Client",
        make_httpx_client(
            {
                "id": STUDENT_ID,
                "email": "verified.student@zimweb.vn",
                "email_confirmed_at": None,
                "confirmed_at": None,
                "user_metadata": {"full_name": "Unverified"},
            },
            status_code=200,
        ),
    )
    res_unverified = client.post(
        "/api/v1/student/activation/unlock",
        headers={"Authorization": "Bearer valid.unverified.jwt"},
        json={"activation_code": code, "email_verified": True, "student_email": "verified.student@zimweb.vn"},
    )
    assert res_unverified.status_code == 403

    # 3. Verified JWT with different email cannot spoof target email in JSON body -> 403
    monkeypatch.setattr(
        auth_module.httpx,
        "Client",
        make_httpx_client(
            {
                "id": "22222222-bbbb-4444-8888-222222222222",
                "email": "attacker@zimweb.vn",
                "email_confirmed_at": "2026-12-01T00:00:00Z",
                "user_metadata": {"full_name": "Attacker"},
            },
            status_code=200,
        ),
    )
    res_spoof = client.post(
        "/api/v1/student/activation/unlock",
        headers={"Authorization": "Bearer attacker.verified.jwt"},
        json={"activation_code": code, "student_email": "verified.student@zimweb.vn", "user_id": STUDENT_ID},
    )
    assert res_spoof.status_code == 403

    # 4. Matching verified JWT succeeds -> 200
    monkeypatch.setattr(
        auth_module.httpx,
        "Client",
        make_httpx_client(
            {
                "id": STUDENT_ID,
                "email": "verified.student@zimweb.vn",
                "email_confirmed_at": "2026-12-01T00:00:00Z",
                "user_metadata": {"full_name": "Verified Student"},
            },
            status_code=200,
        ),
    )
    res_ok = client.post(
        "/api/v1/student/activation/unlock",
        headers={"Authorization": "Bearer valid.verified.jwt"},
        json={"activation_code": code},
    )
    assert res_ok.status_code == 200
    assert res_ok.json()["unlocked"] is True
