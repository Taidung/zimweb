"""ZIM WEB — Mission 120B Persistence Safety & Failure-Injection Test Suite (TSK-120B).

Verifies:
1. Under STRICT_PERSISTENCE_MODE=1 (Preview/Production behavior), simulated Supabase write
   failures raise HTTP 503 with error_code='PERSISTENCE_UNAVAILABLE' — NEVER fake 200 SUCCESS.
2. Covers all 4 backend write flows: create_course_order, create_class, transfer_student,
   and hybrid checkout.
3. Under normal pytest mode (STRICT_PERSISTENCE_MODE unset), isolated MEM_* test fallback
   remains operational without mutating live Supabase.
"""

import uuid
import pytest
from fastapi import HTTPException

from services.ai_knowledge.business_operations_service import business_ops_service
from services.ai_knowledge.scheduling_service import ClassSchedulingService, MEM_CLASSES
from services.ai_knowledge.hybrid_platform_service import HybridPlatformService
from services.ai_knowledge.persistence_guard import (
    is_in_memory_fallback_allowed,
    handle_persistence_failure,
)


class _FailingTable:
    def insert(self, *_a, **_kw):
        return self

    def upsert(self, *_a, **_kw):
        return self

    def update(self, *_a, **_kw):
        return self

    def delete(self, *_a, **_kw):
        return self

    def eq(self, *_a, **_kw):
        return self

    def select(self, *_a, **_kw):
        return self

    def execute(self):
        raise RuntimeError("Simulated Supabase write timeout")


class _FailingSupabaseClient:
    def table(self, _name: str):
        return _FailingTable()


def test_01_guard_respects_strict_persistence_mode(monkeypatch):
    monkeypatch.delenv("STRICT_PERSISTENCE_MODE", raising=False)
    assert is_in_memory_fallback_allowed() is True

    monkeypatch.setenv("STRICT_PERSISTENCE_MODE", "1")
    assert is_in_memory_fallback_allowed() is False

    with pytest.raises(HTTPException) as exc_info:
        handle_persistence_failure("unit_op", RuntimeError("db down"), entity="orders")
    assert exc_info.value.status_code == 503
    assert exc_info.value.detail["error_code"] == "PERSISTENCE_UNAVAILABLE"


def test_02_create_course_order_returns_503_on_db_failure_in_strict_mode(monkeypatch):
    monkeypatch.setenv("STRICT_PERSISTENCE_MODE", "1")
    monkeypatch.setattr(business_ops_service, "client", _FailingSupabaseClient())

    with pytest.raises(HTTPException) as exc_info:
        business_ops_service.create_course_order(
            course_id="caaaaaaa-5565-4444-8888-556555655565",
            learning_mode="HYBRID",
            contact_email="strict_order_test@zim.vn",
            contact_phone="0900000001",
        )
    assert exc_info.value.status_code == 503
    assert exc_info.value.detail["error_code"] == "PERSISTENCE_UNAVAILABLE"


def test_03_create_class_returns_503_on_db_failure_in_strict_mode(monkeypatch):
    monkeypatch.setenv("STRICT_PERSISTENCE_MODE", "1")
    svc = ClassSchedulingService()
    svc.client = _FailingSupabaseClient()

    with pytest.raises(HTTPException) as exc_info:
        svc.create_class(
            name=f"Strict Fail Class {uuid.uuid4().hex[:6]}",
            course_id=f"course-strict-{uuid.uuid4().hex[:8]}",
            teacher_id=f"teacher-strict-{uuid.uuid4().hex[:8]}",
            timetable={"days": ["Monday", "Wednesday"], "start_time": "19:00", "end_time": "21:00", "timezone": "Asia/Ho_Chi_Minh"},
        )
    assert exc_info.value.status_code == 503
    assert exc_info.value.detail["error_code"] == "PERSISTENCE_UNAVAILABLE"


def test_04_transfer_student_returns_503_on_db_failure_in_strict_mode(monkeypatch):
    monkeypatch.setenv("STRICT_PERSISTENCE_MODE", "1")
    svc = ClassSchedulingService()
    svc.client = _FailingSupabaseClient()

    course_id = f"course-tr-{uuid.uuid4().hex[:8]}"
    src_id = f"cls-src-{uuid.uuid4().hex[:8]}"
    tgt_id = f"cls-tgt-{uuid.uuid4().hex[:8]}"
    MEM_CLASSES[src_id] = {
        "id": src_id, "name": "Src", "course_id": course_id, "max_students": 8,
        "timetable": {"days": ["Monday"], "start_time": "19:00", "end_time": "21:00", "timezone": "Asia/Ho_Chi_Minh"},
    }
    MEM_CLASSES[tgt_id] = {
        "id": tgt_id, "name": "Tgt", "course_id": course_id, "max_students": 8,
        "timetable": {"days": ["Tuesday"], "start_time": "19:00", "end_time": "21:00", "timezone": "Asia/Ho_Chi_Minh"},
    }
    try:
        with pytest.raises(HTTPException) as exc_info:
            svc.transfer_student(
                student_id=f"stu-tr-{uuid.uuid4().hex[:8]}",
                source_class_id=src_id,
                target_class_id=tgt_id,
                admin_id="admin-1",
                reason="Schedule adjustment",
            )
        assert exc_info.value.status_code == 503
        assert exc_info.value.detail["error_code"] == "PERSISTENCE_UNAVAILABLE"
    finally:
        MEM_CLASSES.pop(src_id, None)
        MEM_CLASSES.pop(tgt_id, None)


def test_05_hybrid_checkout_returns_503_on_db_failure_in_strict_mode(monkeypatch):
    monkeypatch.setenv("STRICT_PERSISTENCE_MODE", "1")
    svc = HybridPlatformService()
    svc.client = _FailingSupabaseClient()

    with pytest.raises(HTTPException) as exc_info:
        svc.verify_payment_and_activate_enrollment(
            student_id=f"stu-chk-{uuid.uuid4().hex[:8]}",
            course_id="caaaaaaa-5565-4444-8888-556555655565",
            class_id=None,
            payment_method="SANDBOX_TEST",
            idempotency_key=f"IDEM-STRICT-{uuid.uuid4().hex}",
        )
    assert exc_info.value.status_code == 503
    assert exc_info.value.detail["error_code"] == "PERSISTENCE_UNAVAILABLE"
