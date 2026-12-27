"""
ZIM WEB — Mission ZIM-19 Backend Regression Suite:
Validates voucher security rules (eligibility, 7-day validity, 1 per account, single-use redemption)
and workflow separation integrity.
"""

import uuid
from datetime import datetime, timedelta, timezone
from fastapi.testclient import TestClient

from services.ai_knowledge.app import app
from services.ai_knowledge.business_operations_service import business_ops_service
from services.ai_knowledge.hybrid_platform_service import hybrid_service, MEM_VOUCHERS

client = TestClient(app)


class TestMission19VoucherPolicyAndSeparation:
    def test_01_welcome_voucher_one_per_account_even_if_used(self):
        student_id = str(uuid.uuid4())
        first = hybrid_service.issue_welcome_voucher(student_id)
        assert first["discount_percent"] == 10.00
        assert first["is_used"] is False

        # Second call returns the exact same voucher idempotently
        second = hybrid_service.issue_welcome_voucher(student_id)
        assert second["id"] == first["id"]
        assert second["code"] == first["code"]

        # Mark used and call again -> does NOT mint a second voucher
        hybrid_service._mark_voucher_used(first["id"], "order-sim-1")
        third = hybrid_service.issue_welcome_voucher(student_id)
        assert third["id"] == first["id"]
        assert third["eligible"] is False
        assert third.get("already_redeemed") is True

    def test_02_voucher_single_use_and_expiry_enforced_in_checkout(self):
        course = business_ops_service.get_course_detail("ielts-upper-intermediate-65")
        course_id = course["id"]

        # Fresh issued voucher -> valid once
        student_id = str(uuid.uuid4())
        issued = hybrid_service.issue_welcome_voucher(student_id)
        code = issued["code"]

        calc_valid = business_ops_service.calculate_checkout_price(
            course_id=course_id,
            learning_mode="HYBRID",
            voucher_code=code,
        )
        assert calc_valid["voucher_valid"] is True
        assert calc_valid["discount_amount"] == 849000
        assert calc_valid["final_price"] == 7641000

        # Order consumes voucher -> subsequent use rejected
        order = business_ops_service.create_course_order(
            course_id=course_id,
            student_id=student_id,
            learning_mode="HYBRID",
            voucher_code=code,
            contact_email="voucher_once@zim.vn",
            contact_phone="0900001111",
        )
        assert order["net_amount"] == 7641000

        calc_reused = business_ops_service.calculate_checkout_price(
            course_id=course_id,
            learning_mode="HYBRID",
            voucher_code=code,
        )
        assert calc_reused["voucher_valid"] is False
        assert calc_reused["discount_amount"] == 0

        # Expired voucher rejected
        expired_id = str(uuid.uuid4())
        expired_code = f"EXP10-{uuid.uuid4().hex[:5].upper()}"
        MEM_VOUCHERS[expired_id] = {
            "id": expired_id,
            "code": expired_code,
            "discount_percent": 10.0,
            "issued_to": str(uuid.uuid4()),
            "valid_until": (datetime.now(timezone.utc) - timedelta(days=1)).isoformat(),
            "is_used": False,
        }
        calc_expired = business_ops_service.calculate_checkout_price(
            course_id=course_id,
            learning_mode="HYBRID",
            voucher_code=expired_code,
        )
        assert calc_expired["voucher_valid"] is False
        assert calc_expired["discount_amount"] == 0

    def test_03_course_voucher_ineligible_blocks_discount(self, monkeypatch):
        original_get = business_ops_service.get_course_detail

        def patched_get(slug_or_id: str):
            item = dict(original_get(slug_or_id))
            item["voucher_eligible"] = False
            return item

        monkeypatch.setattr(business_ops_service, "get_course_detail", patched_get)
        res = business_ops_service.calculate_checkout_price(
            course_id="ielts-upper-intermediate-65",
            learning_mode="HYBRID",
            voucher_code="WELCOME10",
        )
        assert res["voucher_valid"] is False
        assert res["discount_amount"] == 0
        assert res["final_price"] == 8490000

    def test_04_workflow_separation_still_enforced(self):
        res = client.get("/api/v1/workflow-separation/status")
        assert res.status_code == 200
        data = res.json()
        assert data["separation_enforced"] is True
        assert data["teacher_led_classroom"]["ai_auto_import_disabled"] is True
        assert data["ai_learning_center"]["auto_sync_from_teacher_lessons"] is False
