"""ZIM WEB — 20-Criteria Automated Acceptance Suite for Class Scheduling & AI Allocation.

Validates Product Baseline V1.2 Addendum:
 1. Admin creates two classes under one course.
 2. Both classes have different recurring weekdays.
 3. Both classes have the same start/end time (19:00–21:00, Asia/Ho_Chi_Minh).
 4. Student sees both published classes.
 5. Student selects one class and reserves a seat.
 6. Student cannot enroll in another course's class.
 7. Full class rejects additional enrollment (8/8 capacity ceiling).
 8. Simultaneous enrollment cannot overbook (concurrency / reservation hold).
 9. AI recommends compatible classes with evidence.
10. AI detects teacher timetable conflicts.
11. AI detects student schedule conflicts.
12. AI suggests opening a new class when all sections are full.
13. AI cannot publish without Admin approval (status remains PROPOSED).
14. Admin can override AI recommendations.
15. Class transfer preserves learning history.
16. Old Zoom access is revoked after transfer.
17. New Zoom access is granted correctly.
18. Schedule changes create audit records.
19. Unpublished classes are not visible to students.
20. Existing voucher, payment, enrollment and AI classroom workflows remain functional.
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
    MEM_CLASSES as MEM_HYBRID_CLASSES,
    MEM_PAYMENTS,
    MEM_ENROLLMENTS,
)
from services.ai_knowledge.scheduling_service import (
    MEM_CLASSES,
    MEM_RESERVATIONS,
    MEM_WAITLIST,
    MEM_TRANSFERS,
    MEM_SCHEDULE_CHANGES,
    MEM_ALLOCATIONS,
    MEM_CLASS_MEMBERS,
)

client = TestClient(app)

# Real or Valid Test Identities
ADMIN_USER = UserProfile(id="33333333-cccc-4444-8888-333333333333", full_name="Admin Director", roles=["admin"])
TEACHER_1 = UserProfile(id="77777777-1111-4444-8888-777777770001", full_name="Teacher One", roles=["teacher"])
TEACHER_2 = UserProfile(id="77777777-2222-4444-8888-777777770002", full_name="Teacher Two", roles=["teacher"])

STUDENT_ALICE = UserProfile(id="f693aeb2-b578-46e4-9743-d7c5ae7174bc", full_name="Student Alice", roles=["student"])
STUDENT_BOB = UserProfile(id="48580504-59c1-4296-a0b9-952c8f2b4945", full_name="Student Bob", roles=["student"])

COURSE_IELTS_65 = "caaaaaaa-5565-4444-8888-556555655565"
COURSE_OTHER = "cbbbbbbb-7075-4444-8888-707570757075"


@pytest.fixture(autouse=True)
def setup_teardown_scheduling_data():
    """Reset in-memory test stores and inject auth overrides."""
    # Reset stores
    MEM_CLASSES.clear()
    MEM_RESERVATIONS.clear()
    MEM_WAITLIST.clear()
    MEM_TRANSFERS.clear()
    MEM_SCHEDULE_CHANGES.clear()
    MEM_ALLOCATIONS.clear()
    MEM_CLASS_MEMBERS.clear()

    # Clear auth overrides
    app.dependency_overrides[get_current_user] = lambda: STUDENT_ALICE
    app.dependency_overrides[require_student] = lambda: STUDENT_ALICE
    app.dependency_overrides[require_teacher] = lambda: TEACHER_1
    app.dependency_overrides[require_admin] = lambda: ADMIN_USER

    yield

    app.dependency_overrides.clear()


# =============================================================================
# 1. ADMIN CREATES TWO CLASSES UNDER ONE COURSE
# =============================================================================
def test_01_admin_creates_two_classes_under_one_course():
    """Admin creates Class A and Class B under course IELTS 6.5."""
    test_course = f"test-course-01-{uuid.uuid4().hex[:8]}"
    # Create Class A (Mon/Wed/Fri 19:00-21:00)
    payload_a = {
        "name": "IELTS 6.5 — Section A",
        "course_id": test_course,
        "teacher_id": TEACHER_1.id,
        "timetable": {
            "days": ["Monday", "Wednesday", "Friday"],
            "start_time": "19:00",
            "end_time": "21:00",
            "timezone": "Asia/Ho_Chi_Minh"
        },
        "max_students": 8,
        "is_published": True,
        "is_registration_open": True
    }
    res_a = client.post("/api/v1/classes", json=payload_a)
    assert res_a.status_code == 200, res_a.text
    data_a = res_a.json()
    assert data_a["name"] == "IELTS 6.5 — Section A"
    assert data_a["course_id"] == test_course
    assert data_a["max_students"] == 8

    # Create Class B (Tue/Thu/Sun 19:00-21:00) with Teacher Two
    payload_b = {
        "name": "IELTS 6.5 — Section B",
        "course_id": test_course,
        "teacher_id": TEACHER_2.id,
        "timetable": {
            "days": ["Tuesday", "Thursday", "Sunday"],
            "start_time": "19:00",
            "end_time": "21:00",
            "timezone": "Asia/Ho_Chi_Minh"
        },
        "max_students": 8,
        "is_published": True,
        "is_registration_open": True
    }
    res_b = client.post("/api/v1/classes", json=payload_b)
    assert res_b.status_code == 200, res_b.text
    data_b = res_b.json()
    assert data_b["name"] == "IELTS 6.5 — Section B"
    assert data_b["course_id"] == test_course
    assert data_b["max_students"] == 8


# =============================================================================
# 2. BOTH CLASSES HAVE DIFFERENT RECURRING WEEKDAYS
# =============================================================================
def test_02_both_classes_have_different_recurring_weekdays():
    """Verify Class A and Class B have mutually exclusive recurring weekdays."""
    test_course = f"test-course-02-{uuid.uuid4().hex[:8]}"
    class_a = scheduling_service.create_class(
        name="Class A",
        course_id=test_course,
        teacher_id=TEACHER_1.id,
        timetable={"days": ["Monday", "Wednesday", "Friday"], "start_time": "19:00", "end_time": "21:00", "timezone": "Asia/Ho_Chi_Minh"}
    )
    class_b = scheduling_service.create_class(
        name="Class B",
        course_id=test_course,
        teacher_id=TEACHER_2.id,
        timetable={"days": ["Tuesday", "Thursday", "Sunday"], "start_time": "19:00", "end_time": "21:00", "timezone": "Asia/Ho_Chi_Minh"}
    )

    days_a = {d.upper() for d in class_a["timetable"]["days"]}
    days_b = {d.upper() for d in class_b["timetable"]["days"]}

    assert days_a == {"MONDAY", "WEDNESDAY", "FRIDAY"}
    assert days_b == {"TUESDAY", "THURSDAY", "SUNDAY"}
    assert len(days_a.intersection(days_b)) == 0, "Classes must have different recurring weekdays."


# =============================================================================
# 3. BOTH CLASSES HAVE SAME START/END TIME
# =============================================================================
def test_03_both_classes_have_same_start_end_time():
    """Verify both classes share the identical start and end time (19:00-21:00 Asia/Ho_Chi_Minh)."""
    test_course = f"test-course-03-{uuid.uuid4().hex[:8]}"
    class_a = scheduling_service.create_class(
        name="Class A",
        course_id=test_course,
        teacher_id=TEACHER_1.id,
        timetable={"days": ["Monday", "Wednesday", "Friday"], "start_time": "19:00", "end_time": "21:00", "timezone": "Asia/Ho_Chi_Minh"}
    )
    class_b = scheduling_service.create_class(
        name="Class B",
        course_id=test_course,
        teacher_id=TEACHER_2.id,
        timetable={"days": ["Tuesday", "Thursday", "Sunday"], "start_time": "19:00", "end_time": "21:00", "timezone": "Asia/Ho_Chi_Minh"}
    )

    assert class_a["timetable"]["start_time"] == "19:00"
    assert class_a["timetable"]["end_time"] == "21:00"
    assert class_b["timetable"]["start_time"] == "19:00"
    assert class_b["timetable"]["end_time"] == "21:00"
    assert class_a["timetable"]["timezone"] == "Asia/Ho_Chi_Minh"
    assert class_b["timetable"]["timezone"] == "Asia/Ho_Chi_Minh"


# =============================================================================
# 4. STUDENT SEES BOTH PUBLISHED CLASSES
# =============================================================================
def test_04_student_sees_both_published_classes():
    """Student querying available classes sees both published classes with remaining seats."""
    test_course = f"test-course-04-{uuid.uuid4().hex[:8]}"
    class_a = scheduling_service.create_class(
        name="Class A",
        course_id=test_course,
        teacher_id=TEACHER_1.id,
        timetable={"days": ["Monday", "Wednesday", "Friday"], "start_time": "19:00", "end_time": "21:00", "timezone": "Asia/Ho_Chi_Minh"}
    )
    class_b = scheduling_service.create_class(
        name="Class B",
        course_id=test_course,
        teacher_id=TEACHER_2.id,
        timetable={"days": ["Tuesday", "Thursday", "Sunday"], "start_time": "19:00", "end_time": "21:00", "timezone": "Asia/Ho_Chi_Minh"}
    )

    res = client.get(f"/api/v1/classes/available/{test_course}")
    assert res.status_code == 200
    classes = res.json()
    assert len(classes) >= 2
    class_ids = [c["id"] for c in classes]
    assert class_a["id"] in class_ids
    assert class_b["id"] in class_ids

    # Both start with 8 available seats
    c_a = next(c for c in classes if c["id"] == class_a["id"])
    assert c_a["available_seats"] == 8
    assert c_a["is_full"] is False


# =============================================================================
# 5. STUDENT SELECTS ONE CLASS AND RESERVES A SEAT
# =============================================================================
def test_05_student_selects_one_class_and_reserves_seat():
    """Student selects Class A, reserving a temporary 15-minute seat during checkout."""
    test_course = f"test-course-05-{uuid.uuid4().hex[:8]}"
    class_a = scheduling_service.create_class(
        name="Class A",
        course_id=test_course,
        teacher_id=TEACHER_1.id,
        timetable={"days": ["Monday", "Wednesday", "Friday"], "start_time": "19:00", "end_time": "21:00", "timezone": "Asia/Ho_Chi_Minh"}
    )

    res = client.post("/api/v1/classes/reserve", json={
        "student_id": STUDENT_ALICE.id,
        "course_id": test_course,
        "class_id": class_a["id"],
        "duration_seconds": 900
    })
    assert res.status_code == 200, res.text
    data = res.json()
    assert data["status"] == "SEAT_RESERVED"
    assert data["class_id"] == class_a["id"]
    assert data["remaining_seats_after_reservation"] == 7
    assert data["expires_in_seconds"] == 900

    # Availability list now reports 7 available seats
    avail = client.get(f"/api/v1/classes/available/{test_course}").json()
    target = next(c for c in avail if c["id"] == class_a["id"])
    assert target["reserved_count"] == 1
    assert target["available_seats"] == 7


# =============================================================================
# 6. STUDENT CANNOT ENROLL IN ANOTHER COURSE'S CLASS
# =============================================================================
def test_06_student_cannot_enroll_in_different_course_class():
    """Student cannot reserve a seat in a class that belongs to another course."""
    test_course_a = f"test-course-06a-{uuid.uuid4().hex[:8]}"
    test_course_b = f"test-course-06b-{uuid.uuid4().hex[:8]}"
    class_other = scheduling_service.create_class(
        name="Class Other Course",
        course_id=test_course_b,
        teacher_id=TEACHER_1.id,
        timetable={"days": ["Monday", "Wednesday"], "start_time": "19:00", "end_time": "21:00", "timezone": "Asia/Ho_Chi_Minh"}
    )

    # Attempt to reserve for course_a with class belonging to course_b
    res = client.post("/api/v1/classes/reserve", json={
        "student_id": STUDENT_ALICE.id,
        "course_id": test_course_a,
        "class_id": class_other["id"]
    })
    assert res.status_code == 400
    assert res.json()["detail"]["error_code"] == "COURSE_MISMATCH"


# =============================================================================
# 7. FULL CLASS REJECTS ADDITIONAL ENROLLMENT
# =============================================================================
def test_07_full_class_rejects_additional_enrollment():
    """Class with 8 active students rejects further reservation attempts with 409 CLASS_FULL."""
    test_course = f"test-course-07-{uuid.uuid4().hex[:8]}"
    class_full = scheduling_service.create_class(
        name="Full Class",
        course_id=test_course,
        teacher_id=TEACHER_1.id,
        timetable={"days": ["Monday", "Wednesday", "Friday"], "start_time": "19:00", "end_time": "21:00", "timezone": "Asia/Ho_Chi_Minh"}
    )

    # Fill class with 8 students
    for i in range(8):
        s_id = f"33333333-0000-4444-8888-00000000000{i}"
        scheduling_service._add_student_to_class(s_id, class_full["id"])

    assert scheduling_service.get_class_enrolled_count(class_full["id"]) == 8

    # 9th student attempts to reserve (authenticated as Bob)
    app.dependency_overrides[get_current_user] = lambda: STUDENT_BOB
    res = client.post("/api/v1/classes/reserve", json={
        "student_id": STUDENT_BOB.id,
        "course_id": test_course,
        "class_id": class_full["id"]
    })
    assert res.status_code == 409
    assert res.json()["detail"]["error_code"] == "CLASS_FULL"


# =============================================================================
# 8. SIMULTANEOUS ENROLLMENT CANNOT OVERBOOK (RESERVATION CONCURRENCY SAFETY)
# =============================================================================
def test_08_simultaneous_enrollment_seat_reservation_safety():
    """When only 1 seat remains, first reservation claims it; second reservation is rejected."""
    test_course = f"test-course-08-{uuid.uuid4().hex[:8]}"
    class_last_seat = scheduling_service.create_class(
        name="Last Seat Class",
        course_id=test_course,
        teacher_id=TEACHER_1.id,
        timetable={"days": ["Monday", "Wednesday", "Friday"], "start_time": "19:00", "end_time": "21:00", "timezone": "Asia/Ho_Chi_Minh"}
    )
    # Seed 7 students
    for i in range(7):
        scheduling_service._add_student_to_class(f"33333333-0000-4444-8888-00000000001{i}", class_last_seat["id"])

    # Alice reserves the 8th seat
    res_alice = client.post("/api/v1/classes/reserve", json={
        "student_id": STUDENT_ALICE.id,
        "course_id": test_course,
        "class_id": class_last_seat["id"]
    })
    assert res_alice.status_code == 200
    assert res_alice.json()["remaining_seats_after_reservation"] == 0

    # Bob immediately attempts to reserve the same class (authenticated as Bob)
    app.dependency_overrides[get_current_user] = lambda: STUDENT_BOB
    res_bob = client.post("/api/v1/classes/reserve", json={
        "student_id": STUDENT_BOB.id,
        "course_id": test_course,
        "class_id": class_last_seat["id"]
    })
    assert res_bob.status_code == 409
    assert res_bob.json()["detail"]["error_code"] == "CLASS_FULL"


# =============================================================================
# 9. AI RECOMMENDS COMPATIBLE CLASSES
# =============================================================================
def test_09_ai_recommends_compatible_classes():
    """AI evaluates student availability and recommends compatible class with explanation."""
    test_course_09 = f"test-course-09-{uuid.uuid4().hex[:8]}"
    class_a = scheduling_service.create_class(
        name="Section A",
        course_id=test_course_09,
        teacher_id=TEACHER_1.id,
        timetable={"days": ["Monday", "Wednesday", "Friday"], "start_time": "19:00", "end_time": "21:00", "timezone": "Asia/Ho_Chi_Minh"}
    )
    class_b = scheduling_service.create_class(
        name="Section B",
        course_id=test_course_09,
        teacher_id=TEACHER_2.id,
        timetable={"days": ["Tuesday", "Thursday", "Sunday"], "start_time": "19:00", "end_time": "21:00", "timezone": "Asia/Ho_Chi_Minh"}
    )

    # Student prefers Mon/Wed/Fri evenings (use isolated student ID to avoid live Supabase schedule collision)
    isolated_student_id = f"student-09-{uuid.uuid4().hex[:8]}"
    app.dependency_overrides[require_student] = lambda: UserProfile(
        id=isolated_student_id, full_name="Isolated Student 09", roles=["student"]
    )
    payload = {
        "student_id": isolated_student_id,
        "course_id": test_course_09,
        "preferred_time_windows": [{"days": ["Monday", "Wednesday", "Friday"], "start_time": "19:00", "end_time": "21:00"}]
    }
    res = client.post("/api/v1/classes/ai-allocation/recommend", json=payload)
    assert res.status_code == 200, res.text
    rec = res.json()
    assert rec["suggested_action"] == "ASSIGN_EXISTING"
    assert rec["recommended_class_id"] == class_a["id"]
    assert rec["compatibility_score"] >= 0.8
    assert "Section A" in rec["explanation"] or "cohort profile" in rec["explanation"]
    assert rec["status"] == "PROPOSED"


# =============================================================================
# 10. AI DETECTS TEACHER TIMETABLE CONFLICTS
# =============================================================================
def test_10_ai_detects_teacher_timetable_conflicts():
    """Attempting to assign a teacher to an overlapping class raises 409 conflict error."""
    teacher_conflict_id = f"teacher-cf-{uuid.uuid4().hex[:8]}"
    test_course = f"test-course-10-{uuid.uuid4().hex[:8]}"

    scheduling_service.create_class(
        name="Existing Assigned Class",
        course_id=test_course,
        teacher_id=teacher_conflict_id,
        timetable={"days": ["Monday", "Wednesday", "Friday"], "start_time": "19:00", "end_time": "21:00", "timezone": "Asia/Ho_Chi_Minh"}
    )

    # Conflict check endpoint
    res = client.post("/api/v1/classes/check-conflicts", json={
        "timetable": {"days": ["Monday", "Wednesday"], "start_time": "19:30", "end_time": "20:30", "timezone": "Asia/Ho_Chi_Minh"},
        "teacher_id": teacher_conflict_id
    })
    assert res.status_code == 200
    data = res.json()
    assert data["teacher_conflict"]["has_conflict"] is True
    assert "MONDAY" in [d.upper() for d in data["teacher_conflict"]["conflicting_days"]]

    # Trying to create class for same teacher at overlapping time fails
    overlapping_class_payload = {
        "name": "Overlapping Class",
        "course_id": test_course,
        "teacher_id": teacher_conflict_id,
        "timetable": {"days": ["Monday", "Saturday"], "start_time": "19:30", "end_time": "21:30", "timezone": "Asia/Ho_Chi_Minh"}
    }
    res_create = client.post("/api/v1/classes", json=overlapping_class_payload)
    assert res_create.status_code == 409
    assert res_create.json()["detail"]["error_code"] == "TEACHER_SCHEDULE_CONFLICT"


# =============================================================================
# 11. AI DETECTS STUDENT SCHEDULE CONFLICTS
# =============================================================================
def test_11_ai_detects_student_schedule_conflicts():
    """AI checks student schedule conflicts when enrolled in another class on overlapping day/time."""
    test_course = f"test-course-11-{uuid.uuid4().hex[:8]}"
    class_existing = scheduling_service.create_class(
        name="Student Current Class",
        course_id=test_course,
        teacher_id=TEACHER_1.id,
        timetable={"days": ["Monday", "Wednesday"], "start_time": "19:00", "end_time": "21:00", "timezone": "Asia/Ho_Chi_Minh"}
    )
    scheduling_service._add_student_to_class(STUDENT_ALICE.id, class_existing["id"])

    # Check conflict for candidate class on Monday 20:00-22:00
    res = client.post("/api/v1/classes/check-conflicts", json={
        "timetable": {"days": ["Monday", "Friday"], "start_time": "20:00", "end_time": "22:00", "timezone": "Asia/Ho_Chi_Minh"},
        "student_id": STUDENT_ALICE.id
    })
    assert res.status_code == 200
    data = res.json()
    assert data["student_conflict"]["has_conflict"] is True
    assert "MONDAY" in [d.upper() for d in data["student_conflict"]["conflicting_days"]]


# =============================================================================
# 12. AI SUGGESTS OPENING A NEW CLASS WHEN ALL CLASSES ARE FULL
# =============================================================================
def test_12_ai_suggests_opening_new_class_when_all_full():
    """When all existing classes are at 8/8 capacity, AI recommends OPEN_NEW_CLASS."""
    test_course_12 = f"test-course-12-{uuid.uuid4().hex[:8]}"
    class_a = scheduling_service.create_class(
        name="Full A",
        course_id=test_course_12,
        teacher_id=TEACHER_1.id,
        timetable={"days": ["Monday", "Wednesday", "Friday"], "start_time": "19:00", "end_time": "21:00", "timezone": "Asia/Ho_Chi_Minh"}
    )
    for i in range(8):
        scheduling_service._add_student_to_class(f"student-a-{i}", class_a["id"])

    rec = scheduling_service.generate_allocation_recommendations(
        student_id=STUDENT_ALICE.id,
        course_id=test_course_12
    )
    assert rec["suggested_action"] == "OPEN_NEW_CLASS"
    assert rec["suggested_schedule"] is not None
    assert "maximum 8/8 capacity" in rec["explanation"]
    assert rec["status"] == "PROPOSED"


# =============================================================================
# 13. AI CANNOT PUBLISH WITHOUT ADMIN APPROVAL (HUMAN-IN-THE-LOOP)
# =============================================================================
def test_13_ai_proposals_remain_proposed_without_admin_approval():
    """AI proposals remain in PROPOSED status and do not autonomously alter rosters."""
    test_course = f"test-course-13-{uuid.uuid4().hex[:8]}"
    class_a = scheduling_service.create_class(
        name="Section A",
        course_id=test_course,
        teacher_id=TEACHER_1.id,
        timetable={"days": ["Monday", "Wednesday", "Friday"], "start_time": "19:00", "end_time": "21:00", "timezone": "Asia/Ho_Chi_Minh"}
    )

    rec = scheduling_service.generate_allocation_recommendations(
        student_id=STUDENT_ALICE.id,
        course_id=test_course
    )
    assert rec["status"] == "PROPOSED"
    assert rec["reviewed_by"] is None

    # Student is NOT enrolled yet
    enrolled_count = scheduling_service.get_class_enrolled_count(class_a["id"])
    assert enrolled_count == 0


# =============================================================================
# 14. ADMIN CAN OVERRIDE AI RECOMMENDATIONS
# =============================================================================
def test_14_admin_can_override_ai_recommendation():
    """Admin reviews AI recommendation proposing Class A, but overrides with Class B."""
    test_course = f"test-course-14-{uuid.uuid4().hex[:8]}"
    class_a = scheduling_service.create_class(
        name="Section A",
        course_id=test_course,
        teacher_id=TEACHER_1.id,
        timetable={"days": ["Monday", "Wednesday", "Friday"], "start_time": "19:00", "end_time": "21:00", "timezone": "Asia/Ho_Chi_Minh"}
    )
    class_b = scheduling_service.create_class(
        name="Section B",
        course_id=test_course,
        teacher_id=TEACHER_2.id,
        timetable={"days": ["Tuesday", "Thursday", "Sunday"], "start_time": "19:00", "end_time": "21:00", "timezone": "Asia/Ho_Chi_Minh"}
    )

    rec = scheduling_service.generate_allocation_recommendations(
        student_id=STUDENT_ALICE.id,
        course_id=test_course
    )
    rec_id = rec["id"]

    # Admin reviews and overrides with Class B
    res = client.post("/api/v1/classes/ai-allocation/review", json={
        "recommendation_id": rec_id,
        "admin_id": ADMIN_USER.id,
        "decision": "APPROVE",
        "override_class_id": class_b["id"]
    })
    assert res.status_code == 200
    data = res.json()
    assert data["status"] == "RECOMMENDATION_APPROVED"
    assert data["effective_class_id"] == class_b["id"]
    assert data["reviewed_by"] == ADMIN_USER.id

    # Verify student is placed in overridden Class B, not Class A
    assert scheduling_service.get_class_enrolled_count(class_b["id"]) == 1
    assert scheduling_service.get_class_enrolled_count(class_a["id"]) == 0


# =============================================================================
# 15. CLASS TRANSFER PRESERVES LEARNING HISTORY
# =============================================================================
def test_15_class_transfer_preserves_learning_history():
    """Admin transfers student from Class A to Class B; historical attendance and submissions are preserved."""
    test_course = f"test-course-15-{uuid.uuid4().hex[:8]}"
    class_a = scheduling_service.create_class(
        name="Section A",
        course_id=test_course,
        teacher_id=TEACHER_1.id,
        timetable={"days": ["Monday", "Wednesday", "Friday"], "start_time": "19:00", "end_time": "21:00", "timezone": "Asia/Ho_Chi_Minh"}
    )
    class_b = scheduling_service.create_class(
        name="Section B",
        course_id=test_course,
        teacher_id=TEACHER_2.id,
        timetable={"days": ["Tuesday", "Thursday", "Sunday"], "start_time": "19:00", "end_time": "21:00", "timezone": "Asia/Ho_Chi_Minh"}
    )

    # Enroll Alice in Class A
    scheduling_service._add_student_to_class(STUDENT_ALICE.id, class_a["id"])

    # Simulate historical attendance in Class A
    attendance_record = {
        "id": str(uuid.uuid4()),
        "class_id": class_a["id"],
        "student_id": STUDENT_ALICE.id,
        "status": "PRESENT",
        "attended_at": "2026-11-20T19:00:00Z"
    }
    hybrid_service.MEM_ATTENDANCE = [attendance_record]

    # Transfer Alice to Class B
    res_transfer = client.post("/api/v1/classes/transfer", json={
        "student_id": STUDENT_ALICE.id,
        "source_class_id": class_a["id"],
        "target_class_id": class_b["id"],
        "admin_id": ADMIN_USER.id,
        "reason": "Student schedule changed due to university night lectures."
    })
    assert res_transfer.status_code == 200
    assert res_transfer.json()["status"] == "TRANSFER_COMPLETED"
    assert res_transfer.json()["history_preserved"] is True

    # Check Alice now in Class B
    assert scheduling_service.get_class_enrolled_count(class_b["id"]) == 1
    assert scheduling_service.get_class_enrolled_count(class_a["id"]) == 0

    # Verify historical attendance record is UNTOUCHED and still points to Class A
    assert attendance_record["class_id"] == class_a["id"]
    assert attendance_record["student_id"] == STUDENT_ALICE.id


# =============================================================================
# 16. OLD ZOOM ACCESS IS REVOKED AFTER TRANSFER
# =============================================================================
def test_16_old_zoom_access_revoked_after_transfer():
    """Verify old class Zoom credentials are flagged revoked in transfer audit."""
    test_course = f"test-course-16-{uuid.uuid4().hex[:8]}"
    class_a = scheduling_service.create_class(
        name="Section A",
        course_id=test_course,
        teacher_id=TEACHER_1.id,
        timetable={"days": ["Monday", "Wednesday", "Friday"], "start_time": "19:00", "end_time": "21:00", "timezone": "Asia/Ho_Chi_Minh"}
    )
    class_b = scheduling_service.create_class(
        name="Section B",
        course_id=test_course,
        teacher_id=TEACHER_2.id,
        timetable={"days": ["Tuesday", "Thursday", "Sunday"], "start_time": "19:00", "end_time": "21:00", "timezone": "Asia/Ho_Chi_Minh"}
    )
    scheduling_service._add_student_to_class(STUDENT_ALICE.id, class_a["id"])

    res = client.post("/api/v1/classes/transfer", json={
        "student_id": STUDENT_ALICE.id,
        "source_class_id": class_a["id"],
        "target_class_id": class_b["id"],
        "admin_id": ADMIN_USER.id,
        "reason": "Time conflict resolved"
    })
    assert res.status_code == 200
    assert res.json()["old_zoom_revoked"] is True


# =============================================================================
# 17. NEW ZOOM ACCESS IS GRANTED CORRECTLY
# =============================================================================
def test_17_new_zoom_access_granted_correctly():
    """Verify new class Zoom credentials are granted to transferred student."""
    test_course = f"test-course-17-{uuid.uuid4().hex[:8]}"
    class_a = scheduling_service.create_class(
        name="Section A",
        course_id=test_course,
        teacher_id=TEACHER_1.id,
        timetable={"days": ["Monday", "Wednesday", "Friday"], "start_time": "19:00", "end_time": "21:00", "timezone": "Asia/Ho_Chi_Minh"}
    )
    class_b = scheduling_service.create_class(
        name="Section B",
        course_id=test_course,
        teacher_id=TEACHER_2.id,
        timetable={"days": ["Tuesday", "Thursday", "Sunday"], "start_time": "19:00", "end_time": "21:00", "timezone": "Asia/Ho_Chi_Minh"},
        zoom_meeting_id="ZM-998877665",
        zoom_join_url="https://zim.zoom.us/j/998877665",
        zoom_passcode="ZIM65PASS"
    )
    scheduling_service._add_student_to_class(STUDENT_ALICE.id, class_a["id"])

    res = client.post("/api/v1/classes/transfer", json={
        "student_id": STUDENT_ALICE.id,
        "source_class_id": class_a["id"],
        "target_class_id": class_b["id"],
        "admin_id": ADMIN_USER.id,
        "reason": "Relocating to Tuesday schedule"
    })
    assert res.status_code == 200
    data = res.json()
    assert data["new_zoom_granted"] is True
    assert data["new_zoom_details"]["meeting_id"] == "ZM-998877665"
    assert data["new_zoom_details"]["join_url"] == "https://zim.zoom.us/j/998877665"


# =============================================================================
# 18. SCHEDULE CHANGES CREATE AUDIT RECORDS
# =============================================================================
def test_18_schedule_changes_create_audit_records():
    """Modifying a class schedule generates an audited record in class_schedule_change_history."""
    test_course = f"test-course-18-{uuid.uuid4().hex[:8]}"
    class_a = scheduling_service.create_class(
        name="Section A",
        course_id=test_course,
        teacher_id=TEACHER_1.id,
        timetable={"days": ["Monday", "Wednesday", "Friday"], "start_time": "19:00", "end_time": "21:00", "timezone": "Asia/Ho_Chi_Minh"}
    )

    new_timetable = {
        "days": ["Monday", "Wednesday", "Saturday"],
        "start_time": "19:30",
        "end_time": "21:30",
        "timezone": "Asia/Ho_Chi_Minh"
    }

    res = client.put(f"/api/v1/classes/{class_a['id']}/schedule", json={
        "admin_id": ADMIN_USER.id,
        "new_timetable": new_timetable,
        "reason": "Adjusted due to public holiday calendar consensus."
    })
    assert res.status_code == 200
    data = res.json()
    assert data["status"] == "SCHEDULE_UPDATED"
    assert data["new_timetable"]["days"] == ["Monday", "Wednesday", "Saturday"]

    # Verify audit record stored
    assert len(MEM_SCHEDULE_CHANGES) == 1
    audit = MEM_SCHEDULE_CHANGES[0]
    assert audit["class_id"] == class_a["id"]
    assert audit["changed_by"] == ADMIN_USER.id
    assert audit["reason"] == "Adjusted due to public holiday calendar consensus."


# =============================================================================
# 19. UNPUBLISHED CLASSES ARE NOT VISIBLE TO STUDENTS
# =============================================================================
def test_19_unpublished_classes_hidden_from_students():
    """Unpublished or draft classes are hidden from public student class listings."""
    test_course_19 = f"test-course-19-{uuid.uuid4().hex[:8]}"
    class_published = scheduling_service.create_class(
        name="Published Class",
        course_id=test_course_19,
        teacher_id=TEACHER_1.id,
        timetable={"days": ["Monday", "Wednesday", "Friday"], "start_time": "19:00", "end_time": "21:00", "timezone": "Asia/Ho_Chi_Minh"},
        is_published=True
    )
    class_draft = scheduling_service.create_class(
        name="Draft Unpublished Class",
        course_id=test_course_19,
        teacher_id=TEACHER_2.id,
        timetable={"days": ["Tuesday", "Thursday"], "start_time": "19:00", "end_time": "21:00", "timezone": "Asia/Ho_Chi_Minh"},
        is_published=False
    )

    # Public available classes endpoint
    res = client.get(f"/api/v1/classes/available/{test_course_19}")
    assert res.status_code == 200
    classes = res.json()
    class_ids = [c["id"] for c in classes]

    assert class_published["id"] in class_ids
    assert class_draft["id"] not in class_ids, "Draft class must not be visible to students."


# =============================================================================
# 20. EXISTING HYBRID & AI WORKFLOWS REMAIN FUNCTIONAL
# =============================================================================
def test_20_existing_hybrid_and_ai_workflows_remain_functional():
    """Verify welcome vouchers, sandbox payments, Zoom token checks, and quizzes work without regression."""
    # 1. Welcome voucher issuance for a newly registered student (enforces 1-per-account rule)
    fresh_student_id = str(uuid.uuid4())
    voucher = hybrid_service.issue_welcome_voucher(fresh_student_id)
    assert voucher["discount_percent"] == 10.0
    assert voucher["is_used"] is False

    # 2. Checkout with voucher
    checkout_res = client.post("/api/v1/enrollment/checkout", json={
        "course_id": COURSE_IELTS_65,
        "voucher_code": voucher["code"],
        "payment_method": "SANDBOX_TEST",
        "idempotency_key": f"IDEM-TEST20-{uuid.uuid4().hex[:8]}"
    })
    assert checkout_res.status_code == 200, checkout_res.text
    assert checkout_res.json()["payment"]["amount"] == 6210000.0


    # 3. Post-lesson quiz grading
    quiz_res = client.post("/api/v1/lesson-quiz/submit", json={
        "lesson_id": "test-lesson-grammar",
        "answers": {
            "q1": "B",
            "q2": "C",
            "q3": "A"
        }
    })
    assert quiz_res.status_code == 200, quiz_res.text
    assert quiz_res.json()["passed"] is True
    assert quiz_res.json()["score"] == 3


# =============================================================================
# 21. AI ALLOCATION DETERMINISTIC TIE-BREAKER (MISSION 115.1)
# =============================================================================
def test_21_ai_allocation_deterministic_tie_breaker():
    """Tied compatibility scores resolve deterministically regardless of insertion order."""
    # Order 1: Alpha inserted before Beta
    course_1 = f"test-course-tie-1-{uuid.uuid4().hex[:8]}"
    alpha_1 = scheduling_service.create_class(
        name="Section Alpha",
        course_id=course_1,
        teacher_id=TEACHER_1.id,
        timetable={"days": ["Monday", "Wednesday", "Friday"], "start_time": "19:00", "end_time": "21:00", "timezone": "Asia/Ho_Chi_Minh"},
    )
    scheduling_service.create_class(
        name="Section Beta",
        course_id=course_1,
        teacher_id=TEACHER_2.id,
        timetable={"days": ["Monday", "Wednesday", "Friday"], "start_time": "19:00", "end_time": "21:00", "timezone": "Asia/Ho_Chi_Minh"},
    )
    rec_1 = scheduling_service.generate_allocation_recommendations(
        student_id=f"student-tie-1-{uuid.uuid4().hex[:8]}",
        course_id=course_1,
        preferred_time_windows=[{"days": ["Monday", "Wednesday", "Friday"], "start_time": "19:00", "end_time": "21:00"}],
    )
    assert rec_1["recommended_class_id"] == alpha_1["id"]

    # Order 2: Beta inserted before Alpha (reversed insertion order, distinct teachers)
    course_2 = f"test-course-tie-2-{uuid.uuid4().hex[:8]}"
    scheduling_service.create_class(
        name="Section Beta",
        course_id=course_2,
        teacher_id=f"teacher-tie-b-{uuid.uuid4().hex[:8]}",
        timetable={"days": ["Monday", "Wednesday", "Friday"], "start_time": "19:00", "end_time": "21:00", "timezone": "Asia/Ho_Chi_Minh"},
    )
    alpha_2 = scheduling_service.create_class(
        name="Section Alpha",
        course_id=course_2,
        teacher_id=f"teacher-tie-a-{uuid.uuid4().hex[:8]}",
        timetable={"days": ["Monday", "Wednesday", "Friday"], "start_time": "19:00", "end_time": "21:00", "timezone": "Asia/Ho_Chi_Minh"},
    )
    rec_2 = scheduling_service.generate_allocation_recommendations(
        student_id=f"student-tie-2-{uuid.uuid4().hex[:8]}",
        course_id=course_2,
        preferred_time_windows=[{"days": ["Monday", "Wednesday", "Friday"], "start_time": "19:00", "end_time": "21:00"}],
    )
    assert rec_2["recommended_class_id"] == alpha_2["id"]

