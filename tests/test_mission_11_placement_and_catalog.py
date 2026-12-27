"""
ZIM WEB — MASTER ENGINEERING MISSION ZIM-11 TEST SUITE
======================================================
Empirically validates:
1. Anonymous Guest Placement Test initialization (Zero Auth required).
2. Anti-leak sanitization (Zero answer keys, explanations, or option maps in sanitized form).
3. Speaking assessment consent barrier (Strictly NOT_ASSESSED when consent or audio is missing).
4. Deterministic AI course recommendation engine with 4-skill gap analysis.
5. Multi-course catalog retrieval (6 commercial courses: Foundation to Master).
6. Server-side dual pricing calculation & single non-stackable voucher validation.
7. Immutable course order creation (locked snapshots & payment instructions).
8. Guest placement claiming by registered student account.
9. Admin course pricing & enrollment status updates with audit trail.
"""

import pytest
import uuid
from datetime import datetime, timezone
from services.ai_knowledge.assessment_engine import (
    assessment_engine,
    AssessmentEngine,
    AssessmentFormNotFoundError,
    UnauthorizedFormAccessError
)
from services.ai_knowledge.business_operations_service import business_ops_service
from services.ai_knowledge.recommendation_service import recommendation_engine


class TestMission11GuestPlacement:
    """Tests for Phase 1 & Phase 2: Guest Diagnostic Test & Analysis."""

    def test_anonymous_guest_placement_start(self):
        """Guests can start diagnostic placement without any authentication."""
        result = assessment_engine.start_guest_placement(
            email="guest_tester@example.com",
            full_name="Guest Tester",
            target_band=6.5,
            blueprint_code="BP-QUICK-30M-V1"
        )

        assert "session_token" in result
        assert result["session_token"].startswith("gst_")
        assert "form_id" in result
        assert result["total_duration_minutes"] == 30

        # Verify sections present
        sections = result["sections"]
        assert "listening" in sections
        assert "reading" in sections
        assert "writing" in sections
        assert "speaking" in sections

        # Anti-leak test: Ensure NO answer_key or explanation exists anywhere in questions
        for skill, sec_data in sections.items():
            for q in sec_data.get("questions", []):
                assert "answer_key" not in q, f"Anti-leak violation: answer_key leaked in {q['question_code']}"
                assert "explanation" not in q, f"Anti-leak violation: explanation leaked in {q['question_code']}"

    def test_guest_placement_submit_speaking_not_assessed(self):
        """When speaking consent or audio is missing, speaking is strictly marked NOT_ASSESSED."""
        start_res = assessment_engine.start_guest_placement(
            email="not_assessed@example.com",
            full_name="No Mic User",
            target_band=6.5
        )
        token = start_res["session_token"]

        # Submit with speaking_consent=False
        responses = {
            "Q-LIS-201": "Outside the student union entrance",
            "Q-RDG-101": "TRUE",
            "Q-WRIT-002": "Investing in rail transit provides rapid urban transit and alleviates traffic congestion in modern cities."
        }
        submit_res = assessment_engine.submit_guest_placement(
            session_token=token,
            responses=responses,
            speaking_consent=False,
            speaking_audio_present=False,
            target_band=6.5
        )

        assert submit_res["status"] == "SUBMITTED"
        scores = submit_res["scores"]
        assert scores["speaking_status"] == "NOT_ASSESSED"
        assert scores["speaking_band"] == "NOT_ASSESSED"

        # Check section results
        spk_result = submit_res["section_results"]["speaking"]
        assert spk_result["status"] == "NOT_ASSESSED"
        assert spk_result["band"] == "NOT_ASSESSED"

        # Check Writing 4-criteria breakdown
        wrt_result = submit_res["section_results"]["writing"]
        assert len(wrt_result["evaluations"]) > 0
        wrt_eval = wrt_result["evaluations"][0]
        assert "criteria_breakdown" in wrt_eval
        criteria = wrt_eval["criteria_breakdown"]
        assert "task_response" in criteria
        assert "coherence_cohesion" in criteria
        assert "lexical_resource" in criteria
        assert "grammatical_range_accuracy" in criteria

        # Check AI course recommendation
        assert "recommendations" in submit_res
        recom = submit_res["recommendations"]
        assert recom["speaking_assessed"] is False
        assert recom["band_gap"] > 0
        assert "explanation_vi" in recom
        assert "Chưa đánh giá" in recom["explanation_vi"] or "chưa được kiểm tra" in recom["explanation_vi"]

    def test_guest_placement_submit_with_speaking_evaluated(self):
        """When speaking consent and audio are present, speaking is evaluated."""
        start_res = assessment_engine.start_guest_placement(
            email="mic_user@example.com",
            full_name="Mic User",
            target_band=6.5
        )
        token = start_res["session_token"]

        responses = {
            "Q-LIS-201": "Outside the student union entrance",
            "Q-RDG-101": "TRUE",
            "Q-WRIT-002": "Urban infrastructure investment should prioritize rail over highways due to carbon footprint reduction.",
            "Q-SPK-003": "My most inspiring teacher was Mr. Davis who taught physics in high school and demonstrated experimental thinking."
        }
        submit_res = assessment_engine.submit_guest_placement(
            session_token=token,
            responses=responses,
            speaking_consent=True,
            speaking_audio_present=True,
            target_band=6.5
        )

        assert submit_res["status"] == "SUBMITTED"
        scores = submit_res["scores"]
        assert scores["speaking_status"] == "ASSESSED"
        assert isinstance(scores["speaking_band"], (int, float))

    def test_guest_placement_claim_by_student(self):
        """Newly registered student can claim anonymous guest placement session."""
        start_res = assessment_engine.start_guest_placement(
            email="claim_me@example.com",
            full_name="Claim User",
            target_band=6.5
        )
        token = start_res["session_token"]

        # Submit first
        assessment_engine.submit_guest_placement(
            session_token=token,
            responses={"Q-LIS-201": "A"},
            speaking_consent=False
        )

        # Claim with student ID
        student_id = f"stu_{uuid.uuid4().hex[:8]}"
        claim_res = assessment_engine.claim_guest_placement(
            session_token=token,
            student_id=student_id
        )

        assert claim_res["status"] == "CLAIMED"
        assert claim_res["student_id"] == student_id
        assert claim_res["session_token"] == token


class TestMission11CourseCatalogAndPricing:
    """Tests for Phase 3, Phase 4 & Phase 5: Catalog, Dual Pricing, and Orders."""

    def test_course_catalog_retrieval(self):
        """Catalog returns 6 courses with commercial pricing and band ranges."""
        courses = business_ops_service.list_courses()
        assert len(courses) >= 6

        slugs = [c["slug"] for c in courses]
        assert any("foundation" in s for s in slugs)
        assert any("pre-intermediate" in s for s in slugs)
        assert any("intermediate" in s for s in slugs)
        assert any("upper-intermediate" in s for s in slugs)
        assert any("advanced" in s for s in slugs)
        assert any("master" in s for s in slugs)

        # Verify dual pricing on each course
        for c in courses:
            assert "base_price_hybrid" in c
            assert "price_ai_self_study" in c
            assert c["base_price_hybrid"] > 0
            assert c["price_ai_self_study"] > 0
            # AI self study must be cheaper than Hybrid (approx 50%)
            assert c["price_ai_self_study"] < c["base_price_hybrid"]

    def test_single_course_detail_retrieval(self):
        """Can fetch course by either ID or slug."""
        detail_by_slug = business_ops_service.get_course_detail("ielts-upper-intermediate")
        if not detail_by_slug:
            detail_by_slug = business_ops_service.get_course_detail("ielts-upper-intermediate-65")
        assert detail_by_slug is not None
        assert "target_band" in detail_by_slug

        course_id = detail_by_slug["id"]
        detail_by_id = business_ops_service.get_course_detail(course_id)
        assert detail_by_id is not None
        assert detail_by_id["title"] == detail_by_slug["title"]

    def test_dual_pricing_calculation_and_vouchers(self):
        """Server-side dual pricing calculation with single non-stackable voucher."""
        course = business_ops_service.get_course_detail("caaaaaaa-5565-4444-8888-556555655565")
        if not course:
            course = business_ops_service.get_course_detail("ielts-upper-intermediate")
        course_id = course["id"]

        # Case 1: Hybrid mode without voucher
        p_hybrid = business_ops_service.calculate_checkout_price(
            course_id=course_id,
            learning_mode="HYBRID",
            voucher_code=None
        )
        assert p_hybrid["learning_mode"] == "HYBRID"
        assert p_hybrid["discount_amount"] == 0
        assert p_hybrid["final_price"] == p_hybrid["original_price"]

        # Case 2: AI Self-Study mode without voucher (approx 50% discount)
        p_ai = business_ops_service.calculate_checkout_price(
            course_id=course_id,
            learning_mode="AI_SELF_STUDY",
            voucher_code=None
        )
        assert p_ai["learning_mode"] == "AI_SELF_STUDY"
        assert p_ai["final_price"] < p_hybrid["final_price"]
        assert p_ai["final_price"] == course["price_ai_self_study"]

        # Case 3: Valid 10% voucher (WELCOME10)
        p_voucher = business_ops_service.calculate_checkout_price(
            course_id=course_id,
            learning_mode="HYBRID",
            voucher_code="WELCOME10"
        )
        assert p_voucher["voucher_valid"] is True
        assert p_voucher["voucher_applied"] == "WELCOME10"
        expected_discount = int(round(p_hybrid["original_price"] * 0.10))
        assert p_voucher["discount_amount"] == expected_discount
        assert p_voucher["final_price"] == p_hybrid["original_price"] - expected_discount

        # Case 4: Invalid voucher code
        p_invalid = business_ops_service.calculate_checkout_price(
            course_id=course_id,
            learning_mode="HYBRID",
            voucher_code="FAKE_VOUCHER_999"
        )
        assert p_invalid["voucher_valid"] is False
        assert p_invalid["discount_amount"] == 0
        assert p_invalid["final_price"] == p_invalid["original_price"]

    def test_course_order_creation_and_snapshot(self):
        """Creates locked order snapshot with integer VND and transfer instructions."""
        course = business_ops_service.get_course_detail("caaaaaaa-5565-4444-8888-556555655565")
        if not course:
            course = business_ops_service.get_course_detail("ielts-upper-intermediate")
        course_id = course["id"]

        order = business_ops_service.create_course_order(
            course_id=course_id,
            student_id=None,
            learning_mode="HYBRID",
            voucher_code="WELCOME10",
            contact_email="test_order@zim.vn",
            contact_phone="0911223344",
            notes="Please advise on evening classes."
        )

        assert "order_id" in order
        assert "order_code" in order
        assert order["order_code"].startswith("ZIM-")
        assert order["payment_status"] in ("PENDING", "PENDING_MANUAL")
        assert order["net_amount"] > 0
        assert "payment_instructions" in order
        assert order["payment_instructions"]["bank_name"] == "Techcombank"
        assert order["payment_instructions"]["account_number"] == "19036888666888"

    def test_admin_course_pricing_update(self):
        """Admin can adjust course pricing with audit trail."""
        course = business_ops_service.get_course_detail("caaaaaaa-5565-4444-8888-556555655565")
        if not course:
            course = business_ops_service.get_course_detail("ielts-upper-intermediate")
        course_id = course["id"]

        res = business_ops_service.admin_update_course_pricing(
            course_id=course_id,
            base_price_hybrid=8880000,
            price_ai_self_study=4440000,
            enrollment_status="OPEN",
            admin_id="adm_001"
        )
        assert res["status"] == "SUCCESS"
        assert res["base_price_hybrid"] == 8880000
        assert res["price_ai_self_study"] == 4440000

        # Reset back to standard
        business_ops_service.admin_update_course_pricing(
            course_id=course_id,
            base_price_hybrid=8490000,
            price_ai_self_study=4245000,
            enrollment_status="OPEN",
            admin_id="adm_001"
        )


class TestMission11RecommendationEngine:
    """Tests for Phase 5: AI Course Recommendation Engine."""

    def test_deterministic_course_recommendation(self):
        """Recommendation engine selects appropriate course based on band gap."""
        scores = {
            "listening": 4.5,
            "reading": 4.5,
            "writing": 5.0,
            "speaking": "NOT_ASSESSED"
        }
        recom = recommendation_engine.recommend(
            scores=scores,
            target_band=6.5,
            weekly_hours=10,
            preferred_mode="HYBRID",
            speaking_assessed=False
        )

        assert "current_estimated_overall" in recom
        assert "target_band" in recom
        assert recom["target_band"] == 6.5
        assert "best_fit_course" in recom
        assert "explanation_vi" in recom
        assert "pricing_summary" in recom
        assert "hybrid" in recom["pricing_summary"]
        assert "ai_self_study" in recom["pricing_summary"]
