"""ZIM-075 Security, Payment Reconciliation, RBAC & Audit Trail Tests."""

import uuid
import pytest
from fastapi.testclient import TestClient

from services.ai_knowledge.app import app
from services.ai_knowledge.auth_service import UserProfile, get_current_user
from services.ai_knowledge.business_operations_service import (
    BusinessOperationsService,
    MEM_AUDIT_LOGS,
)

COURSE_ID = "c0000001-0000-0000-0000-000000000001"


def _make_user(role: str, user_id: str | None = None) -> UserProfile:
    uid = user_id or str(uuid.uuid4())
    return UserProfile(
        id=uid,
        email=f"{role}_{uid[:6]}@zimweb.vn",
        roles=[role],
        full_name=f"Test {role.title()}",
    )


class TestZim075PaymentWebhookAndReconciliation:
    def setup_method(self):
        self.svc = BusinessOperationsService()

    def test_order_creation_returns_pending_and_vietqr_url(self):
        student_id = str(uuid.uuid4())
        order = self.svc.create_course_order(
            course_id=COURSE_ID,
            student_id=student_id,
            learning_mode="HYBRID",
            contact_email="student_qr@zimweb.vn",
            contact_phone="0901234567",
        )
        assert order["payment_status"] == "PENDING"
        instr = order["payment_instructions"]
        assert instr["bank_name"] == "Techcombank"
        assert instr["account_number"] == "19036888666888"
        assert "https://img.vietqr.io/image/TCB-19036888666888" in instr["qr_url"]
        assert instr["live_bank_api_status"] == "BLOCKED"

    def test_webhook_rejects_invalid_signature(self):
        order = self.svc.create_course_order(
            course_id=COURSE_ID,
            student_id=str(uuid.uuid4()),
            learning_mode="AI_SELF_STUDY",
            contact_email="sigtest@zimweb.vn",
        )
        with pytest.raises(PermissionError):
            self.svc.process_payment_webhook(
                order_code=order["order_code"],
                amount=order["net_amount"],
                transaction_ref=f"TX-{uuid.uuid4().hex[:8]}",
                status="PAID",
                signature="tampered-invalid-signature",
            )

    def test_webhook_wrong_amount_marks_under_review_without_activation(self):
        student_id = str(uuid.uuid4())
        order = self.svc.create_course_order(
            course_id=COURSE_ID,
            student_id=student_id,
            learning_mode="HYBRID",
            contact_email="wrongamt@zimweb.vn",
        )
        tx_ref = f"TX-WRONG-{uuid.uuid4().hex[:8]}"
        wrong_amount = order["net_amount"] - 100000
        sig = self.svc.compute_webhook_signature(order["order_code"], wrong_amount, tx_ref, "PAID")

        res = self.svc.process_payment_webhook(
            order_code=order["order_code"],
            amount=wrong_amount,
            transaction_ref=tx_ref,
            status="PAID",
            signature=sig,
        )
        assert res["payment_status"] == "UNDER_REVIEW"
        assert res["course_activated"] is False
        assert "Sai lệch số tiền" in res["discrepancy_reason"]

    def test_webhook_valid_paid_activates_once_and_is_idempotent(self):
        student_id = str(uuid.uuid4())
        order = self.svc.create_course_order(
            course_id=COURSE_ID,
            student_id=student_id,
            learning_mode="HYBRID",
            contact_email="validpay@zimweb.vn",
        )
        tx_ref = f"TX-OK-{uuid.uuid4().hex[:8]}"
        sig = self.svc.compute_webhook_signature(order["order_code"], order["net_amount"], tx_ref, "PAID")

        first = self.svc.process_payment_webhook(
            order_code=order["order_code"],
            amount=order["net_amount"],
            transaction_ref=tx_ref,
            status="PAID",
            signature=sig,
        )
        assert first["payment_status"] == "PAID"
        assert first["course_activated"] is True
        assert first["idempotent_replay"] is False

        # Duplicate webhook replay must not double-activate or fail
        second = self.svc.process_payment_webhook(
            order_code=order["order_code"],
            amount=order["net_amount"],
            transaction_ref=tx_ref,
            status="PAID",
            signature=sig,
        )
        assert second["idempotent_replay"] is True

    def test_cancelled_order_rejects_webhook(self):
        admin_id = str(uuid.uuid4())
        order = self.svc.create_course_order(
            course_id=COURSE_ID,
            student_id=str(uuid.uuid4()),
            learning_mode="HYBRID",
            contact_email="cancel@zimweb.vn",
        )
        self.svc.admin_reconcile_order(
            order_id=order["order_id"],
            action="CANCEL",
            discrepancy_reason="Học viên hủy đăng ký trước khi thanh toán",
            admin_id=admin_id,
        )
        tx_ref = f"TX-CAN-{uuid.uuid4().hex[:8]}"
        sig = self.svc.compute_webhook_signature(order["order_code"], order["net_amount"], tx_ref, "PAID")
        with pytest.raises(ValueError):
            self.svc.process_payment_webhook(
                order_code=order["order_code"],
                amount=order["net_amount"],
                transaction_ref=tx_ref,
                status="PAID",
                signature=sig,
            )

    def test_admin_reconcile_requires_reason_for_under_review_and_writes_audit(self):
        admin_id = str(uuid.uuid4())
        order = self.svc.create_course_order(
            course_id=COURSE_ID,
            student_id=str(uuid.uuid4()),
            learning_mode="HYBRID",
            contact_email="recon@zimweb.vn",
        )
        with pytest.raises(ValueError):
            self.svc.admin_reconcile_order(
                order_id=order["order_id"],
                action="MARK_UNDER_REVIEW",
                discrepancy_reason="",
                admin_id=admin_id,
            )

        before_len = len(MEM_AUDIT_LOGS)
        res = self.svc.admin_reconcile_order(
            order_id=order["order_id"],
            action="APPROVE_PAID",
            received_amount=order["net_amount"],
            bank_tx_ref="FT26329000111",
            admin_id=admin_id,
        )
        assert res["payment_status"] == "PAID"
        assert res["course_activated"] is True
        assert len(MEM_AUDIT_LOGS) > before_len
        assert MEM_AUDIT_LOGS[-1]["action"] == "ADMIN_ORDER_APPROVE_PAID"
        assert MEM_AUDIT_LOGS[-1]["target_id"] == order["order_id"]

    def test_student_order_isolation(self):
        student_a = str(uuid.uuid4())
        student_b = str(uuid.uuid4())
        order_a = self.svc.create_course_order(course_id=COURSE_ID, student_id=student_a, contact_email="a@zimweb.vn")
        order_b = self.svc.create_course_order(course_id=COURSE_ID, student_id=student_b, contact_email="b@zimweb.vn")

        orders_a = self.svc.get_student_orders(student_a)
        ids_a = {o["id"] for o in orders_a}
        assert order_a["order_id"] in ids_a
        assert order_b["order_id"] not in ids_a


class TestZim075RbacApiEnforcement:
    def teardown_method(self):
        app.dependency_overrides.clear()

    def test_student_cannot_access_admin_payment_and_audit_endpoints(self):
        student = _make_user("student")
        app.dependency_overrides[get_current_user] = lambda: student
        client = TestClient(app)

        assert client.get("/api/v1/admin/orders").status_code == 403
        assert client.post(
            "/api/v1/admin/orders/00000000-0000-0000-0000-000000000001/reconcile",
            json={"action": "APPROVE_PAID"},
        ).status_code == 403
        assert client.get("/api/v1/admin/audit-logs").status_code == 403
        assert client.get("/api/v1/admin/users/email-verification").status_code == 403

    def test_teacher_cannot_access_admin_payment_operations(self):
        teacher = _make_user("teacher")
        app.dependency_overrides[get_current_user] = lambda: teacher
        client = TestClient(app)

        assert client.get("/api/v1/admin/orders").status_code == 403
        assert client.post(
            "/api/v1/admin/orders/00000000-0000-0000-0000-000000000001/reconcile",
            json={"action": "APPROVE_PAID"},
        ).status_code == 403

    def test_webhook_endpoint_returns_401_on_bad_signature(self):
        client = TestClient(app)
        resp = client.post(
            "/api/v1/payments/webhook",
            json={
                "order_code": "ZIM-FAKE-0001",
                "amount": 3490000,
                "transaction_ref": "TX-BAD-1",
                "status": "PAID",
                "signature": "bad-sig",
            },
        )
        assert resp.status_code == 401
