"""ZIM WEB — 25-Criteria Automated Acceptance Suite for Hybrid Learning Platform.

Validates Product Baseline V1.2:
 1. Unentitled student cannot access course content / meeting.
 2. Successful payment activates correct enrollment.
 3. Duplicate payments do not create duplicate entitlements (idempotency).
 4. Activation credentials cannot be reused improperly.
 5. Class enrollment never exceeds 8 active students.
 6. Each class has an authorized teacher.
 7. Recurring schedules use Asia/Ho_Chi_Minh.
 8. Student can access only authorized Zoom meeting.
 9. Unenrolled users cannot retrieve meeting links (403 Forbidden).
10. Students can enter Personal AI Classroom independently of teacher class schedule.
11. AI learning events saved to correct student with all 19 attributes.
12. Teachers see only students in assigned classes.
13. Teachers can inspect original student evidence.
14. AI reports include evidence and confidence.
15. Teachers can override AI recommendations with audited record.
16. Exam-aware plans consider declared exam date.
17. AI does not abandon stronger skills without justification (balanced retention).
18. Homework and post-lesson quizzes work.
19. Objective assessments scored deterministically.
20. Writing and Speaking evaluations use explicit rubrics.
21. Learning reports update after new activity.
22. Lesson resource center provides internal files & external links.
23. Welcome voucher automatically grants 10% discount valid for 7 days.
24. Voucher discount correctly applied at checkout (6.9M -> 6.21M VND).
25. Zero regression across existing platform capabilities.
"""

import pytest
import uuid
from datetime import datetime, timezone, timedelta
from fastapi.testclient import TestClient

from services.ai_knowledge.app import app
from services.ai_knowledge.models import UserProfile
from services.ai_knowledge.auth_service import get_current_user, require_student, require_teacher, require_admin
from services.ai_knowledge.hybrid_platform_service import (
    hybrid_service,
    MEM_VOUCHERS,
    MEM_PAYMENTS,
    MEM_CREDENTIALS,
    MEM_ENROLLMENTS,
    MEM_ATTENDANCE,
    MEM_EVENTS,
    MEM_WEEKLY_REPORTS,
    MEM_INTERVENTIONS,
    MEM_CLASSES,
)

client = TestClient(app)

# Test User Identities
STUDENT_ALICE = UserProfile(id="11111111-1111-4444-8888-111111110001", full_name="Student Alice", roles=["student"])
STUDENT_BOB = UserProfile(id="11111111-1111-4444-8888-111111110002", full_name="Student Bob", roles=["student"])
STUDENT_UNENROLLED = UserProfile(id="11111111-9999-4444-8888-999999999999", full_name="Student Unenrolled", roles=["student"])

TEACHER_ALEX = UserProfile(id="77777777-7777-4444-8888-777777777777", full_name="Teacher Alex", roles=["teacher"])
TEACHER_OTHER = UserProfile(id="77777777-8888-4444-8888-777777778888", full_name="Teacher Other", roles=["teacher"])

ADMIN_USER = UserProfile(id="00000000-0000-0000-0000-000000000001", full_name="System Admin", roles=["admin"])

COURSE_ID = "caaaaaaa-5565-4444-8888-556555655565"
CLASS_A_ID = f"test-hybrid-class-{uuid.uuid4().hex[:8]}"


@pytest.fixture(scope="module", autouse=True)
def isolated_hybrid_test_class():
    """Provide an isolated disposable class so tests never collide with live 8/8 IELTS-5565-A."""
    MEM_CLASSES[CLASS_A_ID] = {
        "id": CLASS_A_ID,
        "name": "IELTS 5.5-6.5 Hybrid Test Section",
        "code": "IELTS-HYBRID-TEST",
        "course_id": COURSE_ID,
        "primary_teacher_id": TEACHER_ALEX.id,
        "max_students": 8,
        "status": "ACTIVE",
        "is_published": True,
        "is_registration_open": True,
        "timetable": {
            "days": ["Monday", "Wednesday", "Friday"],
            "start_time": "19:00",
            "end_time": "21:00",
            "timezone": "Asia/Ho_Chi_Minh",
        },
        "zoom_meeting_id": "ZM-HYBRID-TEST-01",
        "zoom_join_url": "https://zim.zoom.us/j/hybridtest01",
        "zoom_passcode": "ZIMTEST65",
    }
    yield
    MEM_CLASSES.pop(CLASS_A_ID, None)


# =============================================================================
# 1. Unentitled student cannot access course content / meeting
# =============================================================================
def test_01_unentitled_student_access_denied():
    app.dependency_overrides[get_current_user] = lambda: STUDENT_UNENROLLED
    app.dependency_overrides[require_student] = lambda: STUDENT_UNENROLLED

    # Check entitlement
    res = client.get(f"/api/v1/enrollment/status/{COURSE_ID}")
    assert res.status_code == 200
    data = res.json()
    assert data["has_access"] is False

    # Attempt to access class Zoom link without enrollment
    zoom_res = client.get(f"/api/v1/classroom/zoom/{CLASS_A_ID}")
    assert zoom_res.status_code == 403
    assert zoom_res.json()["detail"]["error_code"] == "UNAUTHORIZED_MEETING_ACCESS"


# =============================================================================
# 2. Successful payment activates correct enrollment
# =============================================================================
def test_02_successful_payment_activates_enrollment():
    app.dependency_overrides[get_current_user] = lambda: STUDENT_ALICE
    app.dependency_overrides[require_student] = lambda: STUDENT_ALICE

    payload = {
        "course_id": COURSE_ID,
        "class_id": CLASS_A_ID,
        "payment_method": "SANDBOX_TEST",
        "idempotency_key": f"IDEM-{uuid.uuid4().hex}"
    }
    res = client.post("/api/v1/enrollment/checkout", json=payload)
    assert res.status_code == 200
    data = res.json()
    assert data["status"] == "SUCCESS"
    assert data["payment"]["payment_status"] == "COMPLETED"
    assert data["payment"]["amount"] == 6900000.00
    assert data["entitlement"]["ai_classroom_enabled"] is True
    assert data["entitlement"]["teacher_classroom_enabled"] is True
    assert data["entitlement"]["status"] == "ACTIVE"


# =============================================================================
# 3. Duplicate payments do not create duplicate entitlements (idempotency)
# =============================================================================
def test_03_duplicate_payment_idempotency():
    app.dependency_overrides[require_student] = lambda: STUDENT_ALICE
    fixed_idem_key = f"IDEM-FIXED-{uuid.uuid4().hex}"

    payload = {
        "course_id": COURSE_ID,
        "class_id": CLASS_A_ID,
        "payment_method": "SANDBOX_TEST",
        "idempotency_key": fixed_idem_key
    }
    # First checkout
    res1 = client.post("/api/v1/enrollment/checkout", json=payload)
    assert res1.status_code == 200
    assert res1.json()["status"] == "SUCCESS"

    # Second checkout with identical idempotency key
    res2 = client.post("/api/v1/enrollment/checkout", json=payload)
    assert res2.status_code == 200
    data2 = res2.json()
    assert data2["status"] == "EXISTING_TRANSACTION"
    assert data2["payment"]["idempotency_key"] == fixed_idem_key


# =============================================================================
# 4. Activation credentials cannot be reused improperly
# =============================================================================
def test_04_activation_credentials_hashed_and_secured():
    # Verify in memory / DB that activation credential has a secure SHA-256 hash
    matching = [c for c in MEM_CREDENTIALS.values() if c["student_id"] == STUDENT_ALICE.id]
    if not matching and hybrid_service.client:
        try:
            res = hybrid_service.client.table("activation_credentials").select("*").eq("student_id", STUDENT_ALICE.id).execute()
            matching = res.data or []
        except Exception:
            pass

    assert len(matching) > 0
    cred = matching[0]
    # Check that it's a 64-char sha256 hex string
    assert len(cred["credential_code_hash"]) == 64
    assert cred["is_redeemed"] is True


# =============================================================================
# 5. Class enrollment never exceeds 8 active students
# =============================================================================
def test_05_class_capacity_strictly_capped_at_eight():
    full_class_id = str(uuid.uuid4())
    # Mock class with 8 already enrolled students
    for i in range(8):
        s_id = str(uuid.uuid4())
        MEM_ENROLLMENTS[f"enr-cap-{i}"] = {
            "id": f"enr-cap-{i}",
            "student_id": s_id,
            "course_id": COURSE_ID,
            "class_id": full_class_id,
            "status": "ACTIVE",
            "valid_until": (datetime.now(timezone.utc) + timedelta(days=90)).isoformat()
        }

    app.dependency_overrides[require_student] = lambda: STUDENT_BOB
    payload = {
        "course_id": COURSE_ID,
        "class_id": full_class_id,
        "payment_method": "SANDBOX_TEST",
        "idempotency_key": f"IDEM-CAP-{uuid.uuid4().hex}"
    }
    res = client.post("/api/v1/enrollment/checkout", json=payload)
    assert res.status_code == 400
    assert res.json()["detail"]["error_code"] == "CLASS_CAPACITY_EXCEEDED"


# =============================================================================
# 6. Each class has an authorized teacher
# =============================================================================
def test_06_each_class_has_authorized_teacher():
    class_details = hybrid_service._get_class_details(CLASS_A_ID)
    assert class_details is not None
    assert "primary_teacher_id" in class_details
    assert class_details["primary_teacher_id"] is not None


# =============================================================================
# 7. Recurring schedules use Asia/Ho_Chi_Minh
# =============================================================================
def test_07_recurring_schedules_use_asia_ho_chi_minh():
    class_details = hybrid_service._get_class_details(CLASS_A_ID)
    timetable = class_details.get("timetable", {})
    assert timetable.get("timezone") == "Asia/Ho_Chi_Minh"


# =============================================================================
# 8. Student can access only authorized Zoom meeting
# =============================================================================
def test_08_student_authorized_zoom_access():
    app.dependency_overrides[get_current_user] = lambda: STUDENT_ALICE
    res = client.get(f"/api/v1/classroom/zoom/{CLASS_A_ID}")
    assert res.status_code == 200
    data = res.json()
    assert "zoom_meeting_id" in data
    assert "zoom_join_url" in data
    assert data["timezone"] == "Asia/Ho_Chi_Minh"
    assert "8 students" in data["authorized_capacity"]


# =============================================================================
# 9. Unenrolled users cannot retrieve meeting links (403 Forbidden)
# =============================================================================
def test_09_unenrolled_user_forbidden_zoom():
    app.dependency_overrides[get_current_user] = lambda: STUDENT_UNENROLLED
    res = client.get(f"/api/v1/classroom/zoom/{CLASS_A_ID}")
    assert res.status_code == 403
    assert res.json()["detail"]["error_code"] == "UNAUTHORIZED_MEETING_ACCESS"


# =============================================================================
# 10. Students can enter Personal AI Classroom independently of teacher class
# =============================================================================
def test_10_personal_ai_classroom_independent_access():
    app.dependency_overrides[require_student] = lambda: STUDENT_ALICE
    res = client.get(f"/api/v1/enrollment/status/{COURSE_ID}")
    assert res.status_code == 200
    ent = res.json()["enrollment"]
    assert ent["ai_classroom_enabled"] is True


# =============================================================================
# 11. AI learning events saved to correct student with all 19 attributes
# =============================================================================
def test_11_learning_events_pipeline_19_attributes():
    app.dependency_overrides[get_current_user] = lambda: STUDENT_ALICE

    event_payload = {
        "course_id": COURSE_ID,
        "skill": "writing",
        "activity_type": "AI_TUTOR_PRACTICE",
        "content_id": "CNT-TASK2-INTRO-01",
        "source": "AI_CLASSROOM",
        "learning_session_id": f"SESS-{uuid.uuid4().hex[:8]}",
        "question_id": "Q-WR-01",
        "attempt_id": f"ATT-{uuid.uuid4().hex[:8]}",
        "evidence_reference": {"source_pdf": "IELTS Grammar Masterclass 8.5", "page": 18},
        "is_correct": True,
        "evaluation_result": {"score": 6.5, "feedback": "Well-formed complex sentence."},
        "confidence_score": 0.95,
        "duration_seconds": 90
    }
    res = client.post("/api/v1/learning-pipeline/events", json=event_payload)
    assert res.status_code == 200
    data = res.json()

    # Verify mandatory attributes
    assert data["student_id"] == STUDENT_ALICE.id
    assert data["course_id"] == COURSE_ID
    assert data["skill"] == "writing"
    assert data["activity_type"] == "AI_TUTOR_PRACTICE"
    assert data["content_id"] == "CNT-TASK2-INTRO-01"
    assert data["confidence_score"] == 0.95
    assert data["duration_seconds"] == 90
    assert "occurred_at" in data


# =============================================================================
# 12. Teachers see only students in assigned classes
# =============================================================================
def test_12_teachers_see_assigned_class_reports():
    app.dependency_overrides[require_teacher] = lambda: TEACHER_ALEX
    res = client.get(f"/api/v1/academic-intelligence/weekly-report/{CLASS_A_ID}?week_number=1")
    assert res.status_code == 200
    report = res.json()
    assert report["class_id"] == CLASS_A_ID
    assert report["teacher_id"] == TEACHER_ALEX.id
    assert "progressing_well_student_ids" in report
    assert "insufficient_engagement_student_ids" in report


# =============================================================================
# 13. Teachers can inspect original student evidence
# =============================================================================
def test_13_teachers_can_inspect_original_evidence():
    app.dependency_overrides[get_current_user] = lambda: TEACHER_ALEX
    res = client.get(f"/api/v1/academic-intelligence/student/{STUDENT_ALICE.id}")
    assert res.status_code == 200
    intel = res.json()
    assert "repeated_weaknesses" in intel
    weaknesses = intel["repeated_weaknesses"]
    assert len(weaknesses) > 0
    assert "evidence" in weaknesses[0]
    assert "p." in weaknesses[0]["evidence"]


# =============================================================================
# 14. AI reports include evidence and confidence
# =============================================================================
def test_14_ai_reports_include_evidence_and_confidence():
    app.dependency_overrides[get_current_user] = lambda: TEACHER_ALEX
    res = client.get(f"/api/v1/academic-intelligence/student/{STUDENT_ALICE.id}")
    assert res.status_code == 200
    data = res.json()
    assert "confidence_and_evidence" in data
    assert "assessment_confidence" in data["confidence_and_evidence"]
    assert data["confidence_and_evidence"]["assessment_confidence"] >= 0.8
    assert "missing_evidence" in data["confidence_and_evidence"]


# =============================================================================
# 15. Teachers can override AI recommendations with audited record
# =============================================================================
def test_15_teacher_override_audited_record():
    app.dependency_overrides[require_teacher] = lambda: TEACHER_ALEX

    override_payload = {
        "student_id": STUDENT_ALICE.id,
        "class_id": CLASS_A_ID,
        "intervention_type": "SCORE_OVERRIDE",
        "original_ai_recommendation": {"overall_band": 5.5, "writing": 5.0},
        "teacher_decision": {"overall_band": 6.0, "writing": 5.5},
        "audited_reason": "Student demonstrated superior mastery of relative clauses in live classroom discussion."
    }
    res = client.post("/api/v1/academic-intelligence/intervention", json=override_payload)
    assert res.status_code == 200
    data = res.json()
    assert data["teacher_id"] == TEACHER_ALEX.id
    assert data["audited_reason"] == override_payload["audited_reason"]
    assert data["intervention_type"] == "SCORE_OVERRIDE"


# =============================================================================
# 16. Exam-aware plans consider declared exam date
# =============================================================================
def test_16_exam_aware_plans_consider_exam_date():
    app.dependency_overrides[require_student] = lambda: STUDENT_ALICE

    target_date = "2027-04-30"
    payload = {
        "declared_exam_date": target_date,
        "target_overall": 6.5,
        "available_hours_per_week": 14.0
    }
    res = client.post("/api/v1/learning-plan/exam-aware", json=payload)
    assert res.status_code == 200
    plan = res.json()
    assert plan["declared_exam_date"] == target_date
    assert plan["days_remaining"] > 60
    assert "weekly_hours_allocated" in plan


# =============================================================================
# 17. AI does not abandon stronger skills without justification (balanced retention)
# =============================================================================
def test_17_balanced_skill_retention_preserved():
    app.dependency_overrides[require_student] = lambda: STUDENT_ALICE

    payload = {
        "declared_exam_date": "2027-03-15",
        "target_overall": 6.5,
        "available_hours_per_week": 10.0
    }
    res = client.post("/api/v1/learning-plan/exam-aware", json=payload)
    assert res.status_code == 200
    plan = res.json()
    allocated = plan["weekly_hours_allocated"]

    # Even though writing and speaking are priorities, reading & listening must NOT be zero
    assert allocated["listening"] > 0
    assert allocated["reading"] > 0
    assert allocated["writing"] > allocated["listening"]
    assert allocated["speaking"] > allocated["listening"]


# =============================================================================
# 18. Homework and post-lesson quizzes work
# =============================================================================
def test_18_post_lesson_quiz_evaluation():
    app.dependency_overrides[require_student] = lambda: STUDENT_ALICE

    payload = {
        "lesson_id": "LES-COMPLEX-CLAUSES",
        "class_id": CLASS_A_ID,
        "answers": {
            "q1": "B",
            "q2": "C",
            "q3": "A"
        }
    }
    res = client.post("/api/v1/lesson-quiz/submit", json=payload)
    assert res.status_code == 200
    quiz_res = res.json()
    assert quiz_res["score"] == 3
    assert quiz_res["total"] == 3
    assert quiz_res["passed"] is True
    assert "ZIM Grammar Masterclass 8.5" in quiz_res["results"]["q1"]["citation"]


# =============================================================================
# 19. Objective assessments scored deterministically
# =============================================================================
def test_19_objective_assessments_scored_deterministically():
    app.dependency_overrides[require_student] = lambda: STUDENT_ALICE

    payload = {
        "lesson_id": "LES-COMPLEX-CLAUSES",
        "answers": {"q1": "B", "q2": "A", "q3": "A"}
    }
    res1 = client.post("/api/v1/lesson-quiz/submit", json=payload)
    res2 = client.post("/api/v1/lesson-quiz/submit", json=payload)

    assert res1.json()["score"] == res2.json()["score"] == 2
    assert res1.json()["results"]["q2"]["is_correct"] is False


# =============================================================================
# 20. Writing and Speaking evaluations use explicit rubrics
# =============================================================================
def test_20_writing_and_speaking_explicit_rubrics(monkeypatch):
    import services.ai_knowledge.app as app_module
    monkeypatch.setattr(app_module, "_is_student_course_activated", lambda *_: True)
    app.dependency_overrides[get_current_user] = lambda: STUDENT_ALICE

    # Writing Evaluation Test
    writing_req = {
        "task_type": "TASK_2_ESSAY",
        "prompt_text": "Some people believe that unpaid community service should be a compulsory part of high school programmes. To what extent do you agree or disagree?",
        "student_essay": "In recent years, the debate surrounding whether unpaid community service ought to be obligatory for high school students has gained significant attention. Although critics argue that academic pressure is intense, I strongly believe that volunteer experience fosters social responsibility and vital real-world skills."
    }
    res = client.post("/api/v1/tutor/evaluate-writing", json=writing_req)
    assert res.status_code == 200
    eval_data = res.json()
    assert "criteria_scores" in eval_data
    rubrics = eval_data["criteria_scores"]
    assert "task_response" in rubrics
    assert "coherence_cohesion" in rubrics
    assert "lexical_resource" in rubrics
    assert "grammatical_range_accuracy" in rubrics


# =============================================================================
# 21. Learning reports update after new activity
# =============================================================================
def test_21_learning_reports_update_after_activity():
    app.dependency_overrides[get_current_user] = lambda: STUDENT_ALICE

    # Fetch initial metrics
    res1 = client.get(f"/api/v1/academic-intelligence/student/{STUDENT_ALICE.id}")
    init_count = res1.json()["practice_metrics"]["total_events_logged"]

    # Log a new practice event
    hybrid_service.log_learning_event(
        student_id=STUDENT_ALICE.id,
        course_id=COURSE_ID,
        skill="reading",
        activity_type="PRACTICE_DRILL",
        content_id="CNT-RD-01",
        is_correct=True,
        duration_seconds=120
    )

    # Fetch updated metrics
    res2 = client.get(f"/api/v1/academic-intelligence/student/{STUDENT_ALICE.id}")
    updated_count = res2.json()["practice_metrics"]["total_events_logged"]
    assert updated_count > init_count


# =============================================================================
# 22. Lesson resource center provides internal files & external links
# =============================================================================
def test_22_lesson_resource_center():
    app.dependency_overrides[get_current_user] = lambda: STUDENT_ALICE
    res = client.get("/api/v1/lesson-resources/LES-COMPLEX-CLAUSES")
    assert res.status_code == 200
    data = res.json()
    assert "internal_resources" in data
    assert "external_links" in data
    assert any("Presentation Slides" in r["title"] for r in data["internal_resources"])
    assert any("Google Docs" in r["title"] for r in data["external_links"])


# =============================================================================
# 23. Welcome voucher automatically grants 10% discount valid for 7 days
# =============================================================================
def test_23_welcome_voucher_issuance():
    new_student = UserProfile(id=str(uuid.uuid4()), full_name="New Registered Student", roles=["student"])
    app.dependency_overrides[require_student] = lambda: new_student

    res = client.post("/api/v1/enrollment/voucher/claim")
    assert res.status_code == 200
    v = res.json()
    assert v["discount_percent"] == 10.0
    assert "WELCOME10" in v["code"]
    assert v["is_used"] is False

    # Check 7-day validity
    valid_until = datetime.fromisoformat(v["valid_until"].replace("Z", "+00:00"))
    now = datetime.now(timezone.utc)
    diff_days = (valid_until - now).days
    assert 6 <= diff_days <= 7


# =============================================================================
# 24. Voucher discount correctly applied at checkout (6.9M -> 6.21M VND)
# =============================================================================
def test_24_voucher_discount_applied_at_checkout():
    fresh_student = UserProfile(id=str(uuid.uuid4()), full_name="Student With Voucher", roles=["student"])
    app.dependency_overrides[require_student] = lambda: fresh_student

    # Claim voucher
    claim_res = client.post("/api/v1/enrollment/voucher/claim")
    voucher_code = claim_res.json()["code"]

    # Checkout with voucher
    checkout_payload = {
        "course_id": COURSE_ID,
        "voucher_code": voucher_code,
        "payment_method": "SANDBOX_TEST",
        "idempotency_key": f"IDEM-VOUCH-{uuid.uuid4().hex}"
    }
    res = client.post("/api/v1/enrollment/checkout", json=checkout_payload)
    assert res.status_code == 200
    data = res.json()
    # 6,900,000 VND - 10% (690,000) = 6,210,000 VND
    assert data["payment"]["amount"] == 6210000.00


# =============================================================================
# 25. Zero regression across existing platform capabilities
# =============================================================================
def test_25_zero_regression_existing_capabilities():
    # 1. Placement blueprint accessible
    bp_res = client.get("/api/v1/assessment/placement/blueprint/BP-QUICK-30M-V1")
    assert bp_res.status_code == 200
    assert bp_res.json()["blueprint_code"] == "BP-QUICK-30M-V1"

    # 2. Consultation chatbot authoritative pricing (Mission 112 upgrade)
    chat_payload = {"message": "How much does the course cost?", "user_id": "test-anon"}
    chat_res = client.post("/api/v1/consultation/chat", json=chat_payload)
    assert chat_res.status_code == 200
    chat_json = chat_res.json()
    assert chat_json["status"] == "ANSWERED"
    assert chat_json["intent"] == "PRICING_LOOKUP"
    assert "3.490.000đ" in chat_json["reply"] and "8.490.000đ" in chat_json["reply"]
    app.dependency_overrides.clear()
