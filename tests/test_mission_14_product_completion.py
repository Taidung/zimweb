"""
ZIM WEB — Master Autonomous Mission ZIM-14 Test Suite: Product Completion & Integration
======================================================================================
Validates:
1. User registration with claim_token automatically links guest assessment session to student.
2. Standalone claim endpoint supports explicit student_id and JWT authentication.
3. Pricing calculation engine accurately computes 50% discount for AI Self-Study and 10% for WELCOME10.
4. Immutable course order creation stores price snapshot and Techcombank payment instructions.
5. Atomic class seat reservation enforces 15-minute countdown and maximum 8 students ceiling.
6. Workflow separation status is maintained with zero auto-synchronization.
"""

import uuid
import pytest
from fastapi.testclient import TestClient
from services.ai_knowledge.app import app
from services.ai_knowledge.assessment_engine import assessment_engine
from services.ai_knowledge.business_operations_service import business_ops_service
from services.ai_knowledge.auth_service import get_current_user, require_student
from services.ai_knowledge.models import UserProfile

client = TestClient(app)

MOCK_STUDENT = UserProfile(
    id="f693aeb2-b578-46e4-9743-d7c5ae7174bc",
    email="student.an@zim.vn",
    role="student",
    full_name="Nguyen Van An"
)


class TestMission14ProductCompletion:
    """End-to-End Validation for Product Completion and Integration (ZIM-14)."""

    def test_01_register_sync_with_claim_token(self):
        """User registration with claim_token links guest diagnostic test to student account."""
        # 1. Start anonymous guest placement
        guest = assessment_engine.start_guest_placement(
            email="guest_claim_test@zim.vn",
            full_name="Guest Claim Test",
            target_band=6.5
        )
        session_token = guest["session_token"]
        assert session_token.startswith("gst_")

        # 2. Register new student passing a valid UUID and claim_token
        student_uid = str(uuid.uuid4())
        reg_payload = {
            "user_id": student_uid,
            "email": f"registered_{uuid.uuid4().hex[:6]}@zim.vn",
            "full_name": "Nguyen Van Claimed",
            "phone_number": "0988776655",
            "requested_role": "student",
            "claim_token": session_token
        }
        res = client.post("/api/v1/auth/register-sync", json=reg_payload)
        assert res.status_code == 200
        data = res.json()
        assert data["status"] == "SUCCESS"
        assert data["user_id"] == student_uid
        assert data["role"] == "student"
        assert "claimed_placement" in data
        assert data["claimed_placement"] is not None
        assert data["claimed_placement"]["status"] == "CLAIMED"
        assert data["claimed_placement"]["session_token"] == session_token
        assert data["claimed_placement"]["student_id"] == student_uid

    def test_02_standalone_guest_claim_with_explicit_student_id(self):
        """Standalone claim endpoint supports explicit student_id when called by onboarding service."""
        # 1. Start guest placement
        guest = assessment_engine.start_guest_placement(
            email="standalone_claim@zim.vn",
            full_name="Standalone Tester",
            target_band=6.5
        )
        session_token = guest["session_token"]

        # 2. Claim using explicit student_id (valid UUID)
        target_student_id = str(uuid.uuid4())
        claim_res = client.post(
            "/api/v1/assessment/placement/guest/claim",
            json={"session_token": session_token, "student_id": target_student_id}
        )
        assert claim_res.status_code == 200
        claim_data = claim_res.json()
        assert claim_data["status"] == "CLAIMED"
        assert claim_data["student_id"] == target_student_id
        assert claim_data["session_token"] == session_token

    def test_03_dual_pricing_and_voucher_calculation(self):
        """Calculates exact integer VND prices for Hybrid and AI Self-Study with WELCOME10 voucher."""
        course = business_ops_service.get_course_detail("caaaaaaa-5565-4444-8888-556555655565")
        if not course:
            course = business_ops_service.get_course_detail("ielts-upper-intermediate-65")
        course_id = course["id"]

        # 1. Hybrid calculation with WELCOME10
        calc_payload = {
            "course_id": course_id,
            "learning_mode": "HYBRID",
            "voucher_code": "WELCOME10"
        }
        res = client.post("/api/v1/catalog/pricing/calculate", json=calc_payload)
        assert res.status_code == 200
        pricing = res.json()
        assert pricing["original_price"] == 8490000
        assert pricing["discount_amount"] == 849000
        assert pricing["final_price"] == 7641000
        assert pricing["voucher_valid"] is True

        # 2. AI Self-Study calculation (50% off base)
        calc_self = {
            "course_id": course_id,
            "learning_mode": "AI_SELF_STUDY",
            "voucher_code": "WELCOME10"
        }
        res_self = client.post("/api/v1/catalog/pricing/calculate", json=calc_self)
        assert res_self.status_code == 200
        pricing_self = res_self.json()
        assert pricing_self["original_price"] == 4245000
        assert pricing_self["discount_amount"] == 424500
        assert pricing_self["final_price"] == 3820500

    def test_04_course_order_creation_and_snapshot_immutability(self):
        """Creates locked immutable course order with ZIM-* code and payment instructions."""
        course = business_ops_service.get_course_detail("caaaaaaa-5565-4444-8888-556555655565")
        if not course:
            course = business_ops_service.get_course_detail("ielts-upper-intermediate-65")
        course_id = course["id"]

        order_payload = {
            "course_id": course_id,
            "learning_mode": "HYBRID",
            "voucher_code": "WELCOME10",
            "contact_email": "student_order_test@zim.vn",
            "contact_phone": "0901234567",
            "notes": "Testing order snapshot creation"
        }
        res = client.post("/api/v1/catalog/orders", json=order_payload)
        assert res.status_code == 200
        order = res.json()
        assert "order_id" in order
        assert "order_code" in order
        assert order["order_code"].startswith("ZIM-")
        assert order["net_amount"] == 7641000
        assert order["payment_instructions"]["bank_name"] == "Techcombank"
        assert order["payment_instructions"]["account_number"] == "19036888666888"

    def test_05_class_seat_reservation_and_capacity_ceiling(self):
        """Enforces 15-minute seat reservation countdown and maximum 8 students capacity."""
        from services.ai_knowledge.app import scheduling_service
        from services.ai_knowledge.scheduling_service import MEM_CLASSES as SCHED_MEM_CLASSES
        app.dependency_overrides[get_current_user] = lambda: MOCK_STUDENT
        isolated_course_id = f"course-m14-{uuid.uuid4().hex[:8]}"
        isolated_class = scheduling_service.create_class(
            name=f"M14 Isolated Class {uuid.uuid4().hex[:6]}",
            course_id=isolated_course_id,
            teacher_id=f"teacher-m14-{uuid.uuid4().hex[:8]}",
            timetable={"days": ["Monday", "Wednesday", "Friday"], "start_time": "19:00", "end_time": "21:00", "timezone": "Asia/Ho_Chi_Minh"},
            max_students=8,
            is_published=True,
            is_registration_open=True,
        )
        try:
            # 1. Live full class (8/8 pilot students) MUST reject with 409 CLASS_FULL
            live_reserve = client.post("/api/v1/classes/reserve", json={
                "student_id": MOCK_STUDENT.id,
                "class_id": "aaaaaaaa-5565-4444-8888-aaaaaaaaaaaa",
                "course_id": "caaaaaaa-5565-4444-8888-556555655565",
                "duration_seconds": 900
            })
            assert live_reserve.status_code == 409
            assert live_reserve.json()["detail"]["error_code"] == "CLASS_FULL"

            # 2. Isolated class with open seats reserves 15-minute hold (900s)
            isolated_student_id = f"student-m14-{uuid.uuid4().hex[:8]}"
            app.dependency_overrides[get_current_user] = lambda: UserProfile(
                id=isolated_student_id, full_name="M14 Student", roles=["student"]
            )
            res = client.post("/api/v1/classes/reserve", json={
                "student_id": isolated_student_id,
                "class_id": isolated_class["id"],
                "course_id": isolated_course_id,
                "duration_seconds": 900
            })
            assert res.status_code == 200
            data = res.json()
            assert data["status"] in ["SEAT_RESERVED", "RESERVED", "HOLD"]
        finally:
            SCHED_MEM_CLASSES.pop(isolated_class["id"], None)
            app.dependency_overrides.pop(get_current_user, None)

    def test_06_workflow_separation_remains_active(self):
        """Workflow separation status returns true and auto-sync flags are all false."""
        res = client.get("/api/v1/workflow-separation/status")
        assert res.status_code == 200
        data = res.json()
        assert data["separation_enforced"] is True
        assert data["teacher_led_classroom"]["ai_auto_import_disabled"] is True
        assert data["ai_learning_center"]["auto_sync_from_teacher_lessons"] is False
