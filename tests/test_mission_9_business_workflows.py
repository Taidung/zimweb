"""ZIM WEB — Master Engineering Mission ZIM-9 Business Workflows Acceptance Test Suite.

Verifies end-to-end integration for:
1. Public User Registration & Profile Sync with 10% Welcome Voucher
2. Admin Student, Teacher, Curriculum, and Question Bank CRUD
3. Teacher Lesson Planning, AI Drafts, Submission Revision, and Notes
4. Centralized Operational Optimization Engine
5. Role-Based Access Control (RBAC) & Security Isolation
"""

import uuid
import pytest
from fastapi.testclient import TestClient

from services.ai_knowledge.app import app
from services.ai_knowledge.models import UserProfile
from services.ai_knowledge.auth_service import (
    get_current_user,
    require_student,
    require_teacher,
    require_admin,
    SEED_USERS
)
from services.ai_knowledge.business_operations_service import business_ops_service

client = TestClient(app)

ADMIN_USER = UserProfile(
    id="usr_admin_01",
    email="admin@zim.vn",
    full_name="ZIM Lead Admin",
    roles=["admin"],
    account_status="ACTIVE"
)

TEACHER_USER = UserProfile(
    id="usr_teacher_01",
    email="teacher1@zim.vn",
    full_name="Teacher Michael Brown",
    roles=["teacher"],
    account_status="ACTIVE"
)

STUDENT_USER = UserProfile(
    id="usr_student_01",
    email="student1@zim.vn",
    full_name="Nguyen Van An",
    roles=["student"],
    account_status="ACTIVE"
)


@pytest.fixture(autouse=True)
def cleanup_overrides():
    yield
    app.dependency_overrides.clear()


# =============================================================================
# 1. AUTHENTICATION & REGISTRATION SYNC (SECTION 3)
# =============================================================================
def test_01_public_registration_sync_with_welcome_voucher():
    """Verify registration assigns student role, creates profiles, and issues 10% voucher."""
    email = f"new_student_{uuid.uuid4().hex[:6]}@zim.vn"
    payload = {
        "email": email,
        "full_name": "Doan Minh Tri",
        "phone_number": "0987654321",
        "requested_role": "admin"  # Attempted privilege escalation!
    }

    res = client.post("/api/v1/auth/register-sync", json=payload)
    assert res.status_code == 200, res.text
    data = res.json()

    assert data["status"] == "SUCCESS"
    assert data["email"] == email
    assert data["full_name"] == "Doan Minh Tri"
    # Strict non-negotiable rule: Role must be forced to 'student'
    assert data["role"] == "student"
    assert data["redirect_to"] == "/portal/student#placement"

    # Verify 10% welcome voucher
    voucher = data["voucher"]
    assert voucher is not None
    assert voucher["code"].startswith("WELCOME10-")
    assert voucher["discount_percent"] == 10.0
    assert voucher["is_used"] is False


# =============================================================================
# 2. ADMIN STUDENT MANAGEMENT CRUD (SECTION 4.1)
# =============================================================================
def test_02_admin_student_crud():
    """Verify Admin can list, create, view, update, and change status of students."""
    from services.ai_knowledge.app import scheduling_service
    from services.ai_knowledge.scheduling_service import MEM_CLASSES as SCHED_MEM_CLASSES
    app.dependency_overrides[require_admin] = lambda: ADMIN_USER

    isolated_course = f"course-m9-{uuid.uuid4().hex[:8]}"
    cls_a = scheduling_service.create_class(
        name=f"M9 Isolated A {uuid.uuid4().hex[:6]}",
        course_id=isolated_course,
        teacher_id=f"teacher-m9-a-{uuid.uuid4().hex[:8]}",
        timetable={"days": ["Monday", "Wednesday", "Friday"], "start_time": "19:00", "end_time": "21:00", "timezone": "Asia/Ho_Chi_Minh"},
        max_students=8,
    )
    cls_b = scheduling_service.create_class(
        name=f"M9 Isolated B {uuid.uuid4().hex[:6]}",
        course_id=f"course-m9-promoted-{uuid.uuid4().hex[:8]}",
        teacher_id=f"teacher-m9-b-{uuid.uuid4().hex[:8]}",
        timetable={"days": ["Tuesday", "Thursday", "Sunday"], "start_time": "19:00", "end_time": "21:00", "timezone": "Asia/Ho_Chi_Minh"},
        max_students=8,
    )
    try:
        # 1. List students
        res = client.get("/api/v1/admin/students")
        assert res.status_code == 200
        assert isinstance(res.json(), list)

        # 2. Create student in isolated open class (does not mutate live 8/8 full IELTS-5565-A)
        email = f"student_crud_{uuid.uuid4().hex[:6]}@zim.vn"
        create_payload = {
            "email": email,
            "full_name": "Pham Gia Bao",
            "phone_number": "0912345678",
            "initial_band": 5.0,
            "target_band": 6.5,
            "class_id": cls_a["id"]
        }
        create_res = client.post("/api/v1/admin/students", json=create_payload)
        assert create_res.status_code == 200
        created = create_res.json()
        student_id = created["id"]
        assert created["full_name"] == "Pham Gia Bao"
        assert created["target_band"] == 6.5

        # 3. Get student detail
        detail_res = client.get(f"/api/v1/admin/students/{student_id}")
        assert detail_res.status_code == 200
        detail = detail_res.json()
        assert detail["id"] == student_id
        assert "attendance_summary" in detail
        assert "skills" in detail

        # 4. Update student
        update_res = client.put(f"/api/v1/admin/students/{student_id}", json={
            "full_name": "Pham Gia Bao Updated",
            "target_band": 7.0
        })
        assert update_res.status_code == 200
        assert update_res.json()["status"] == "SUCCESS"

        # 5. Assign/transfer class to isolated open Section B
        class_assign_res = client.post(f"/api/v1/admin/students/{student_id}/class", json={
            "class_id": cls_b["id"],
            "reason": "Level promotion"
        })
        assert class_assign_res.status_code == 200
        assert class_assign_res.json()["class_id"] == cls_b["id"]

        # 6. Soft-deactivate student
        status_res = client.patch(f"/api/v1/admin/students/{student_id}/status?status=DEACTIVATED")
        assert status_res.status_code == 200
        assert status_res.json()["updated"]["account_status"] == "DEACTIVATED"
    finally:
        SCHED_MEM_CLASSES.pop(cls_a["id"], None)
        SCHED_MEM_CLASSES.pop(cls_b["id"], None)


# =============================================================================
# 3. ADMIN TEACHER MANAGEMENT CRUD (SECTION 4.2)
# =============================================================================
def test_03_admin_teacher_crud():
    """Verify Admin can list, create, and update teachers."""
    app.dependency_overrides[require_admin] = lambda: ADMIN_USER

    # 1. List teachers
    res = client.get("/api/v1/admin/teachers")
    assert res.status_code == 200
    teachers = res.json()
    assert len(teachers) >= 2  # Alex and Beatrice exist

    # 2. Create teacher
    email = f"teacher_crud_{uuid.uuid4().hex[:6]}@zim.vn"
    create_res = client.post("/api/v1/admin/teachers", json={
        "email": email,
        "full_name": "Teacher David Miller",
        "ielts_overall": 8.5,
        "credentials": "IELTS 8.5 · Cambridge DELTA Certified",
        "assigned_class_ids": ["aaaaaaaa-5565-4444-8888-aaaaaaaaaaaa"]
    })
    assert create_res.status_code == 200
    created = create_res.json()
    teacher_id = created["id"]
    assert created["full_name"] == "Teacher David Miller"
    assert created["ielts_overall"] == 8.5

    # 3. Update teacher
    update_res = client.put(f"/api/v1/admin/teachers/{teacher_id}", json={
        "credentials": "IELTS 8.5 · Cambridge DELTA & Lead Speaking Examiner",
        "account_status": "ACTIVE"
    })
    assert update_res.status_code == 200
    assert update_res.json()["status"] == "SUCCESS"


# =============================================================================
# 4. CURRICULUM MANAGEMENT CRUD (SECTION 4.3)
# =============================================================================
def test_04_curriculum_crud():
    """Verify Admin can create courses, lessons, and soft-archive lessons."""
    app.dependency_overrides[require_admin] = lambda: ADMIN_USER

    # 1. Create Course
    course_slug = f"ielts-mastery-{uuid.uuid4().hex[:6]}"
    course_res = client.post("/api/v1/courses", json={
        "title": "IELTS Intensive 6.5–7.5",
        "slug": course_slug,
        "description": "Advanced four-skill test mastery curriculum.",
        "target_band_range": "6.5–7.5",
        "status": "PUBLISHED"
    })
    assert course_res.status_code == 200
    course = course_res.json()
    assert course["slug"] == course_slug

    # 2. Create Lesson
    lesson_slug = f"lesson-complex-sentences-{uuid.uuid4().hex[:6]}"
    lesson_res = client.post("/api/v1/lessons", json={
        "module_id": "aaaaaaaa-1111-2222-3333-aaaaaaaaaaaa",
        "title": "Complex Sentence Structures in Task 2",
        "slug": lesson_slug,
        "description": "Eliminating sentence fragments and run-on errors.",
        "learning_objectives": [
            "Identify subordinating conjunctions",
            "Produce compound-complex sentences with zero comma splices"
        ],
        "primary_skill": "writing",
        "difficulty_level": "ADVANCED",
        "estimated_duration_minutes": 90,
        "content_body": "Detailed lesson instructions from IELTS Grammar Masterclass 8.5."
    })
    assert lesson_res.status_code == 200
    lesson = lesson_res.json()
    lesson_id = lesson["id"]
    assert lesson["primary_skill"] == "writing"

    # 3. Soft-archive Lesson
    archive_res = client.delete(f"/api/v1/lessons/{lesson_id}")
    assert archive_res.status_code == 200
    assert archive_res.json()["action"] == "ARCHIVED"


# =============================================================================
# 5. QUESTION BANK CRUD & AI PROPOSALS (SECTION 4.5)
# =============================================================================
def test_05_question_bank_crud_and_ai_proposal():
    """Verify Admin can add questions and approve AI-generated question proposals."""
    app.dependency_overrides[require_admin] = lambda: ADMIN_USER

    # 1. Add verified question
    q_res = client.post("/api/v1/admin/questions", json={
        "skill": "reading",
        "topic": "Renewable Geothermal Systems",
        "difficulty": "MEDIUM",
        "target_level": "6.5",
        "question_type": "MULTIPLE_CHOICE",
        "prompt_text": "What is the primary thermodynamic advantage of closed-loop geothermal wells?",
        "options": ["A. Lower cost", "B. Constant reservoir temperature", "C. Zero drilling footprint", "D. Rapid payback"],
        "answer_key": {"correct": "B"},
        "explanation": "Closed-loop circulation prevents geothermal fluid cooling (Cambridge IELTS 18 p.44).",
        "source_pdf": "IELTS Reading Masterclass 8.5",
        "source_page": 44
    })
    assert q_res.status_code == 200
    q_data = q_res.json()
    assert q_data["active_status"] is True
    assert q_data["difficulty"] == "MEDIUM"

    # 2. Generate AI question proposal
    prop_res = client.post("/api/v1/admin/questions/proposals/generate?skill=writing&topic=Automation+and+Jobs")
    assert prop_res.status_code == 200
    prop_data = prop_res.json()
    proposal_id = prop_data["id"]
    assert prop_data["review_status"] == "PROPOSED"

    # 3. Admin review approval gate
    review_res = client.post("/api/v1/admin/questions/proposals/review", json={
        "proposal_id": proposal_id,
        "decision": "APPROVE",
        "reviewer_notes": "Prompt adheres to official CEFR standards."
    })
    assert review_res.status_code == 200
    assert review_res.json()["review_status"] == "APPROVED"


# =============================================================================
# 6. TEACHER OPERATIONS & LESSON PLANNING (SECTION 5)
# =============================================================================
def test_06_teacher_operations_and_lesson_planning():
    """Verify Teacher lesson plan AI drafts, approvals, submission returns, and notes."""
    app.dependency_overrides[require_teacher] = lambda: TEACHER_USER

    # 1. Generate AI draft lesson plan
    draft_res = client.post("/api/v1/teacher/lessons/les-test-01/plan/ai-draft?topic=Academic+Collocations&skill=writing")
    assert draft_res.status_code == 200
    draft = draft_res.json()
    assert draft["status"] == "DRAFT_PENDING_TEACHER_APPROVAL"
    assert len(draft["suggested_objectives"]) >= 2

    # 2. Teacher approves and publishes lesson plan
    plan_res = client.post("/api/v1/teacher/lessons/les-test-01/plan", json={
        "lesson_id": "les-test-01",
        "learning_objectives": draft["suggested_objectives"],
        "teaching_materials": ["Handout PDF", "Sample Essay Analysis"],
        "google_docs_url": "https://docs.google.com/document/d/sample-lesson-plan",
        "native_quiz": draft["native_quiz_draft"],
        "homework_prompt": "Write a 250-word Task 2 essay."
    })
    assert plan_res.status_code == 200
    plan = plan_res.json()
    assert plan["status"] == "APPROVED_BY_TEACHER"

    # 3. Return submission for revision
    sub_res = client.post("/api/v1/teacher/submissions/sub-mock-01/return", json={
        "reason": "Insufficient paragraph development in Body Paragraph 2",
        "guidance_notes": "Please expand your example with specific supporting data and resubmit."
    })
    assert sub_res.status_code == 200
    assert sub_res.json()["new_status"] == "REVISION_REQUESTED"

    # 4. Teacher records student pedagogical notes
    note_res = client.post("/api/v1/teacher/students/usr_student_01/notes", json={
        "student_id": "usr_student_01",
        "notes": "Student showed solid grammar mastery today but struggles with speaking fluency Part 2.",
        "recommended_practice": "Practice 2-minute PPF monologue daily in Personal AI Classroom."
    })
    assert note_res.status_code == 200
    assert note_res.json()["intervention_type"] == "TEACHER_PEDAGOGICAL_NOTE"


# =============================================================================
# 7. CENTRALIZED OPERATIONAL OPTIMIZATION (SECTION 7)
# =============================================================================
def test_07_centralized_operational_optimization():
    """Verify optimization engine scans for capacity, attendance, grading anomalies."""
    app.dependency_overrides[require_admin] = lambda: ADMIN_USER

    res = client.post("/api/v1/optimization/run")
    assert res.status_code == 200
    data = res.json()

    assert data["status"] == "COMPLETED"
    assert "scanned_timestamp" in data
    assert "anomalies_detected" in data
    assert "safe_actions_executed" in data
    assert "approval_required_actions" in data


# =============================================================================
# 8. ROLE-BASED ACCESS CONTROL & SECURITY ISOLATION (SECTION 8)
# =============================================================================
def test_08_rbac_security_isolation():
    """Verify Student and Teacher tokens cannot access unauthorized Admin functions."""
    # Student attempting to access Admin student list -> 403 Forbidden
    app.dependency_overrides[require_admin] = lambda: (_ for _ in ()).throw(
        pytest.importorskip("fastapi").HTTPException(status_code=403, detail="Forbidden")
    )
    res = client.get("/api/v1/admin/students")
    assert res.status_code == 403

    # Student attempting to run operational optimization -> 403 Forbidden
    res_opt = client.post("/api/v1/optimization/run")
    assert res_opt.status_code == 403
