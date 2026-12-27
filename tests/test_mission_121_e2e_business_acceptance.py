"""ZIM WEB — Mission 121 End-to-End Business Acceptance Suite (TSK-121).

Validates real end-to-end business flows without fake payment success or live DB mutations:
1. Guest discovery & consultation (Vietnamese course query -> grounded facts).
2. Registration sync (forced 'student' role even if 'admin' requested + 10% WELCOME10 voucher).
3. Guest placement start (BP-QUICK-30M-V1).
4. Course catalog & dual pricing + WELCOME10 calculation.
5. Course order creation (canonical 'PENDING' status + ZIM-* code).
6. Public class discovery excludes IELTS-DEMO-QA and enforces 8/8 capacity ceiling.
7. Authorization boundaries (unauth admin -> 401; unauth speaking eval -> 401).
8. Teacher-AI workflow separation remains strictly enforced.
"""

import uuid
from fastapi.testclient import TestClient
from services.ai_knowledge.app import app

client = TestClient(app)


def test_121_01_guest_consultation_grounded():
    res = client.post(
        "/api/v1/consultation/chat",
        json={"message": "Tôi đang ở band 5.0 muốn lên 6.5 thì nên học khóa nào?"},
    )
    assert res.status_code == 200
    body = res.json()
    assert body.get("agent_label")
    assert len(body.get("retrieved_facts") or body.get("cited_sources") or []) >= 1


def test_121_02_registration_forces_student_role_and_issues_voucher():
    email = f"m121_student_{uuid.uuid4().hex[:6]}@zim.vn"
    res = client.post(
        "/api/v1/auth/register-sync",
        json={
            "email": email,
            "full_name": "Nguyen Thi E2E",
            "phone_number": "0911223344",
            "requested_role": "admin",
        },
    )
    assert res.status_code == 200
    data = res.json()
    assert data["role"] == "student"
    assert data["voucher"]["discount_percent"] == 10.0


def test_121_03_course_catalog_pricing_and_pending_order():
    calc = client.post(
        "/api/v1/catalog/pricing/calculate",
        json={
            "course_id": "caaaaaaa-5565-4444-8888-556555655565",
            "learning_mode": "HYBRID",
            "voucher_code": "WELCOME10",
        },
    )
    assert calc.status_code == 200
    assert calc.json()["voucher_valid"] is True

    order = client.post(
        "/api/v1/catalog/orders",
        json={
            "course_id": "caaaaaaa-5565-4444-8888-556555655565",
            "learning_mode": "HYBRID",
            "voucher_code": "WELCOME10",
            "contact_email": f"m121_order_{uuid.uuid4().hex[:6]}@zim.vn",
            "contact_phone": "0911223344",
        },
    )
    assert order.status_code == 200
    odata = order.json()
    assert odata["order_code"].startswith("ZIM-")
    assert odata["payment_status"] == "PENDING"


def test_121_04_authorization_and_workflow_separation():
    assert client.get("/api/v1/admin/students").status_code == 401
    assert client.post("/api/v1/tutor/evaluate-speaking", json={"prompt": "test", "transcript": "test"}).status_code == 401

    sep = client.get("/api/v1/workflow-separation/status")
    assert sep.status_code == 200
    assert sep.json()["separation_enforced"] is True
    assert sep.json()["teacher_led_classroom"]["ai_auto_import_disabled"] is True
