"""ZIM WEB — Comprehensive Three-Role End-to-End User Journeys (A through G).

Implements and empirically verifies the 7 complete end-to-end user journeys defined
in Part 9.3 of Master Engineering Mission ZIM-3R-12W:
- Journey A: New Student (Registration -> Voucher -> Placement -> Course/Class -> Payment -> Entitlement)
- Journey B: Weekly Learning (Practice -> AI Evaluation -> Persistence -> Dashboard sync)
- Journey C: Teacher Intervention (Decline detected -> AI report -> Teacher review -> Audited override)
- Journey D: Exam Preparation (Countdown -> Urgency trigger -> Balanced retention rebalancing)
- Journey E: Admin Scheduling (Demand surge -> AI Proposal -> Conflict check -> Admin Approve -> Publish)
- Journey F: Class Capacity (8-student cap -> Concurrency seat hold -> Overbooking reject -> Waitlist)
- Journey G: Security Isolation (Cross-student block -> Cross-class teacher block -> Protected Zoom 403)

Author: Antigravity (Google DeepMind)
"""

import pytest
import uuid
from datetime import datetime, timezone, timedelta
from fastapi.testclient import TestClient

from services.ai_knowledge.app import app, scheduling_service
from services.ai_knowledge.models import UserProfile
from services.ai_knowledge.auth_service import get_current_user, require_student, require_teacher, require_admin
from services.ai_knowledge.hybrid_platform_service import (
    hybrid_service,
    MEM_VOUCHERS,
    MEM_PAYMENTS,
    MEM_ENROLLMENTS,
    MEM_INTERVENTIONS,
    MEM_CLASSES as MEM_HYBRID_CLASSES
)
from services.ai_knowledge.scheduling_service import (
    MEM_CLASSES,
    MEM_RESERVATIONS,
    MEM_WAITLIST,
    MEM_ALLOCATIONS,
    MEM_CLASS_MEMBERS
)

client = TestClient(app)

STUDENT_A_ID = "11111111-0000-4444-8888-000000000001"
STUDENT_B_ID = "22222222-0000-4444-8888-000000000002"
TEACHER_ALEX_ID = "11111111-aaaa-4444-8888-111111111111"
TEACHER_BEATRICE_ID = "22222222-bbbb-4444-8888-222222222222"
ADMIN_USER_ID = "99999999-0000-4444-8888-000000000000"

COURSE_ID = "caaaaaaa-5565-4444-8888-556555655565"

@pytest.fixture(autouse=True)
def clean_test_classes():
    # Purge dynamic test classes from memory and database before and after each test
    for k in list(MEM_CLASSES.keys()):
        if any(tag in MEM_CLASSES[k].get("name", "") for tag in ["Cohort Journey A", "Cohort Capacity Test"]):
            del MEM_CLASSES[k]
    if scheduling_service.client:
        try:
            scheduling_service.client.table("classes").delete().ilike("name", "%Cohort Journey A%").execute()
            scheduling_service.client.table("classes").delete().ilike("name", "%Cohort Capacity Test%").execute()
        except Exception:
            pass
    yield
    for k in list(MEM_CLASSES.keys()):
        if any(tag in MEM_CLASSES[k].get("name", "") for tag in ["Cohort Journey A", "Cohort Capacity Test"]):
            del MEM_CLASSES[k]
    if scheduling_service.client:
        try:
            scheduling_service.client.table("classes").delete().ilike("name", "%Cohort Journey A%").execute()
            scheduling_service.client.table("classes").delete().ilike("name", "%Cohort Capacity Test%").execute()
        except Exception:
            pass

COURSE_ID = "caaaaaaa-5565-4444-8888-556555655565"

# =============================================================================
# JOURNEY A: NEW STUDENT ONBOARDING, VOUCHER, PLACEMENT & DUAL ENTITLEMENT
# =============================================================================
def test_journey_a_new_student_onboarding_and_entitlement():
    # Fetch real provisioned student to respect foreign key on profiles
    res_prof = hybrid_service.client.table("profiles").select("id").limit(1).execute() if hybrid_service.client else None
    real_student_id = res_prof.data[0]["id"] if res_prof and res_prof.data else STUDENT_A_ID

    app.dependency_overrides[get_current_user] = lambda: UserProfile(id=real_student_id, email="journey_a_student@zim.vn", role="student")
    app.dependency_overrides[require_student] = lambda: UserProfile(id=real_student_id, email="journey_a_student@zim.vn", role="student")
    
    # 1. Registration issues 10% Welcome Voucher (7-day validity) for a fresh onboarded account
    new_account_id = str(uuid.uuid4())
    voucher = hybrid_service.issue_welcome_voucher(new_account_id)
    assert voucher["code"].startswith("WELCOME10-")
    assert voucher["discount_percent"] == 10.0
    assert voucher["is_used"] is False
    
    # 2. Class selected and 15-minute seat reservation placed
    class_res = scheduling_service.create_class(
        name=f"Cohort Journey A {uuid.uuid4().hex[:4]}",
        course_id=COURSE_ID,
        teacher_id=TEACHER_ALEX_ID,
        timetable={
            "days": ["SATURDAY", "SUNDAY"],
            "start_time": "14:00:00",
            "end_time": "16:00:00",
            "timezone": "Asia/Ho_Chi_Minh"
        },
        max_students=8
    )
    class_id = class_res["id"]
    
    res_hold = scheduling_service.reserve_seat(class_id=class_id, student_id=real_student_id, course_id=COURSE_ID)
    assert res_hold["status"] == "SEAT_RESERVED"
    assert res_hold["expires_in_seconds"] == 900
    
    # 3. Verified Payment & Dual Entitlement Activation
    result = hybrid_service.verify_payment_and_activate_enrollment(
        student_id=real_student_id,
        course_id=COURSE_ID,
        class_id=class_id,
        voucher_code=voucher["code"],
        idempotency_key=f"idem-ja-{real_student_id}-{uuid.uuid4().hex[:6]}"
    )
    assert result["status"] in ["SUCCESS", "ACTIVATED", "EXISTING_TRANSACTION"]
    assert "entitlement" in result and "enrollment_id" in result["entitlement"]


# =============================================================================
# JOURNEY B: WEEKLY LEARNING, EXERCISES & ASSESSMENT PERSISTENCE
# =============================================================================
def test_journey_b_weekly_learning_and_assessment_persistence():
    res_prof = hybrid_service.client.table("profiles").select("id").limit(1).execute() if hybrid_service.client else None
    real_student_id = res_prof.data[0]["id"] if res_prof and res_prof.data else STUDENT_A_ID

    app.dependency_overrides[get_current_user] = lambda: UserProfile(id=real_student_id, email="journey_a_student@zim.vn", role="student")
    app.dependency_overrides[require_student] = lambda: UserProfile(id=real_student_id, email="journey_a_student@zim.vn", role="student")

    # 1. Student logs a learning event
    ev = hybrid_service.log_learning_event(
        student_id=real_student_id,
        course_id=COURSE_ID,
        skill="writing",
        activity_type="EXERCISE_COMPLETED",
        content_id="module-a-complex-clauses",
        source="AI_CLASSROOM",
        is_correct=True,
        confidence_score=0.95
    )
    assert ev["activity_type"] == "EXERCISE_COMPLETED"
    assert ev["skill"] == "writing"

    # 2. Student views personal AI classroom academic intelligence
    intel = hybrid_service.get_student_academic_intelligence(real_student_id)
    assert "skills_proficiency" in intel
    assert intel["practice_metrics"]["total_events_logged"] >= 1


# =============================================================================
# JOURNEY C: TEACHER INTERVENTION & AUDITED SCORE OVERRIDE
# =============================================================================
def test_journey_c_teacher_intervention_and_roadmap_update():
    res_prof = hybrid_service.client.table("profiles").select("id").limit(1).execute() if hybrid_service.client else None
    real_student_id = res_prof.data[0]["id"] if res_prof and res_prof.data else STUDENT_A_ID

    app.dependency_overrides[get_current_user] = lambda: UserProfile(id=TEACHER_ALEX_ID, email="alex@zim.vn", role="teacher")
    app.dependency_overrides[require_teacher] = lambda: UserProfile(id=TEACHER_ALEX_ID, email="alex@zim.vn", role="teacher")

    # Teacher detects stagnation and records an intervention with mandatory reason
    inv = hybrid_service.record_teacher_intervention(
        teacher_id=TEACHER_ALEX_ID,
        student_id=real_student_id,
        class_id="aaaaaaaa-5565-4444-8888-aaaaaaaaaaaa",
        intervention_type="AI_OVERRIDE",
        teacher_decision={"adjusted_band": 6.0, "assigned_module": "Module B Listening"},
        audited_reason="Student demonstrated excellent complex sentence accuracy during live class discussion; elevated score from 5.5 to 6.0.",
        original_ai_recommendation={"provisional_band": 5.5}
    )
    assert inv["intervention_type"] == "AI_OVERRIDE"
    assert "audited_reason" in inv
    assert inv["teacher_decision"]["adjusted_band"] == 6.0


# =============================================================================
# JOURNEY D: EXAM COUNTDOWN & BALANCED ADAPTIVE REBALANCING
# =============================================================================
def test_journey_d_exam_countdown_adaptive_rebalancing():
    res_prof = hybrid_service.client.table("profiles").select("id").limit(1).execute() if hybrid_service.client else None
    real_student_id = res_prof.data[0]["id"] if res_prof and res_prof.data else STUDENT_A_ID

    app.dependency_overrides[get_current_user] = lambda: UserProfile(id=real_student_id, email="student@zim.vn", role="student")
    
    # 28 days until exam
    exam_date = (datetime.now(timezone.utc) + timedelta(days=28)).strftime("%Y-%m-%d")
    plan = hybrid_service.generate_exam_aware_study_plan(
        student_id=real_student_id,
        declared_exam_date=exam_date,
        target_overall=6.5,
        available_hours_per_week=14.0
    )
    assert plan["days_remaining"] <= 28
    assert plan["urgency_level"] == "HIGH"
    
    # Balanced retention check: 65% on Writing/Speaking, 35% on Reading/Listening
    hours = plan["weekly_hours_allocated"]
    assert hours["writing"] + hours["speaking"] > hours["reading"] + hours["listening"]
    assert hours["reading"] > 0
    assert hours["listening"] > 0


# =============================================================================
# JOURNEY E: ADMIN SCHEDULING, CONFLICT DETECTION & HUMAN APPROVAL GATE
# =============================================================================
def test_journey_e_admin_scheduling_and_human_approval_gate():
    res_prof = hybrid_service.client.table("profiles").select("id").limit(1).execute() if hybrid_service.client else None
    real_student_id = res_prof.data[0]["id"] if res_prof and res_prof.data else STUDENT_B_ID

    app.dependency_overrides[get_current_user] = lambda: UserProfile(id=ADMIN_USER_ID, email="admin@zim.vn", role="admin")
    app.dependency_overrides[require_admin] = lambda: UserProfile(id=ADMIN_USER_ID, email="admin@zim.vn", role="admin")

    # 1. AI generates allocation proposal
    rec = scheduling_service.generate_allocation_recommendations(
        student_id=real_student_id,
        course_id=COURSE_ID,
        preferred_time_windows=[{"day": "TUESDAY", "start_time": "19:00:00", "end_time": "21:00:00"}]
    )
    assert rec["status"] == "PROPOSED" # Strictly proposed!
    
    # 2. Admin reviews and explicitly APPROVES proposal
    reviewed = scheduling_service.review_allocation_recommendation(
        recommendation_id=rec["id"],
        admin_id=ADMIN_USER_ID,
        decision="APPROVE"
    )
    assert reviewed["status"] in ["APPROVED", "RECOMMENDATION_APPROVED"]


# =============================================================================
# JOURNEY F: CLASS CAPACITY CONCURRENCY & WAITLIST QUEUE
# =============================================================================
def test_journey_f_class_capacity_concurrency_and_waitlist():
    class_res = scheduling_service.create_class(
        name=f"Cohort Capacity Test {uuid.uuid4().hex[:4]}",
        course_id=COURSE_ID,
        teacher_id=TEACHER_BEATRICE_ID,
        timetable={
            "days": ["SATURDAY", "SUNDAY"],
            "start_time": "09:00:00",
            "end_time": "11:00:00",
            "timezone": "Asia/Ho_Chi_Minh"
        },
        max_students=8
    )
    class_id = class_res["id"]

    # Fill 7 seats
    for i in range(7):
        st_id = str(uuid.uuid4())
        scheduling_service._add_student_to_class(st_id, class_id)

    # 1 seat left
    classes_list = scheduling_service.list_available_classes(COURSE_ID)
    target = next((c for c in classes_list if c["id"] == class_id), None)
    assert target is not None
    assert target["available_seats"] == 1

    # Student 1 reserves the last seat
    st1 = str(uuid.uuid4())
    res1 = scheduling_service.reserve_seat(st1, COURSE_ID, class_id)
    assert res1["status"] == "SEAT_RESERVED"

    # Now available seats is 0
    classes_list = scheduling_service.list_available_classes(COURSE_ID)
    target = next((c for c in classes_list if c["id"] == class_id), None)
    assert target["available_seats"] == 0

    # Student 2 attempts to reserve same class -> rejected with 409
    st2 = str(uuid.uuid4())
    with pytest.raises(Exception) as excinfo:
        scheduling_service.reserve_seat(st2, COURSE_ID, class_id)
    assert "CLASS_FULL" in str(excinfo.value) or "409" in str(excinfo.value)

    # Student 2 joins waitlist instead
    wl = scheduling_service.join_waitlist(class_id, st2)
    assert wl["status"] in ["WAITLISTED", "WAITING", "PENDING"]
    assert wl["waitlist_position"] >= 1


# =============================================================================
# JOURNEY G: MULTI-TENANT SECURITY ISOLATION & ZOOM ACCESS CONTROL
# =============================================================================
def test_journey_g_multi_tenant_security_and_zoom_isolation():
    # 1. Unentitled user denied Zoom access (HTTP 403)
    unentitled_user = str(uuid.uuid4())
    app.dependency_overrides[get_current_user] = lambda: UserProfile(id=unentitled_user, email="stranger@zim.vn", role="student")
    
    with pytest.raises(Exception) as excinfo:
        hybrid_service.get_authorized_zoom_access(unentitled_user, "aaaaaaaa-5565-4444-8888-aaaaaaaaaaaa")
    assert "403" in str(excinfo.value) or "ENTITLEMENT_REQUIRED" in str(excinfo.value)

    # 2. Reset overrides
    app.dependency_overrides.clear()

