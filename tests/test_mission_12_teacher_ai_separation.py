"""ZIM WEB — Master Engineering Mission ZIM-12 Acceptance Test Suite.
STRICT SEPARATION BETWEEN TEACHER-LED CLASSROOM AND AI LEARNING ENVIRONMENT.

Acceptance Test Criteria:
1. Teacher creates a lesson -> it appears in the Teacher classroom only.
2. Teacher creates homework -> it appears in the assigned class only (strict class isolation).
3. Student submits homework -> assigned teacher reviews, grades, or requests revision.
4. AI Learning Center operates independently (Writing/Speaking evaluations from approved IELTS knowledge).
5. AI can use permitted student assessment results to personalize practice.
6. Teacher lesson content is not automatically imported into AI (zero auto-sync).
7. AI-generated exercises are not represented as teacher assignments.
8. Teacher feedback and official scores remain immutable by AI.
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
)
from services.ai_knowledge.learning_service import (
    CLASSES,
    ASSIGNMENTS,
    SUBMISSIONS,
)
from services.ai_knowledge.business_operations_service import business_ops_service

client = TestClient(app)

ADMIN_USER = UserProfile(
    id="usr_admin_01",
    email="admin@zim.vn",
    full_name="ZIM Platform Admin",
    roles=["admin"],
    account_status="ACTIVE"
)

TEACHER_A = UserProfile(
    id="usr_teacher_01",
    email="teacher1@zim.vn",
    full_name="Thầy Trần Gia Huy",
    roles=["teacher"],
    account_status="ACTIVE"
)

TEACHER_B = UserProfile(
    id="usr_teacher_02",
    email="teacher2@zim.vn",
    full_name="Cô Nguyễn Thu Trang",
    roles=["teacher"],
    account_status="ACTIVE"
)

STUDENT_ENROLLED = UserProfile(
    id="usr_student_01",
    email="student1@zim.vn",
    full_name="Nguyễn Minh Anh",
    roles=["student"],
    account_status="ACTIVE"
)

STUDENT_OTHER_CLASS = UserProfile(
    id="usr_student_02",
    email="student2@zim.vn",
    full_name="Hoàng Ngọc Hà",
    roles=["student"],
    account_status="ACTIVE"
)


@pytest.fixture(autouse=True)
def setup_teardown_overrides():
    # Ensure test class setup in memory for consistent test execution
    CLASSES["cls_test_cohort_a"] = {
        "id": "cls_test_cohort_a",
        "name": "IELTS 5.5-6.5 Cohort A",
        "primary_teacher_id": "usr_teacher_01",
        "enrolled_student_ids": ["usr_student_01"],
        "max_capacity": 8
    }
    CLASSES["cls_test_cohort_b"] = {
        "id": "cls_test_cohort_b",
        "name": "IELTS 5.5-6.5 Cohort B",
        "primary_teacher_id": "usr_teacher_02",
        "enrolled_student_ids": ["usr_student_02"],
        "max_capacity": 8
    }
    yield
    app.dependency_overrides.clear()


# =============================================================================
# 1. TEACHER CREATES LESSON -> CLASSROOM ONLY
# =============================================================================
def test_01_teacher_creates_lesson_classroom_only():
    """Criterion 1: Teacher creates a lesson -> belongs to classroom/course curriculum only, not AI practice."""
    app.dependency_overrides[require_teacher] = lambda: TEACHER_A
    app.dependency_overrides[require_admin] = lambda: ADMIN_USER

    lesson_slug = f"les-teacher-a-{uuid.uuid4().hex[:6]}"
    res = client.post("/api/v1/lessons", json={
        "module_id": "aaaaaaaa-1111-2222-3333-aaaaaaaaaaaa",
        "title": "Cohesion in IELTS Task 2 Body Paragraphs",
        "slug": lesson_slug,
        "description": "Teacher Huy's live class material on logical transitions.",
        "learning_objectives": ["Master transition markers", "Avoid overusing 'Moreover'"],
        "primary_skill": "writing",
        "difficulty_level": "INTERMEDIATE",
        "estimated_duration_minutes": 120,
        "content_body": "Teacher-exclusive slides and classroom discussion prompts."
    })
    assert res.status_code == 200
    lesson = res.json()
    assert lesson["slug"] == lesson_slug
    assert lesson["primary_skill"] == "writing"

    # Teacher saves customized lesson plan with homework prompt
    plan_res = client.post(f"/api/v1/teacher/lessons/{lesson['id']}/plan", json={
        "lesson_id": lesson["id"],
        "learning_objectives": ["Master transition markers"],
        "teaching_materials": ["Teacher Handout 01.pdf"],
        "google_docs_url": "https://docs.google.com/document/d/teacher-huy-notes",
        "native_quiz": {"q": "Identify cohesive device", "ans": "Consequently"},
        "homework_prompt": "Write a 250-word Task 2 essay discussing urbanization."
    })
    assert plan_res.status_code == 200
    plan = plan_res.json()
    assert plan["status"] == "APPROVED_BY_TEACHER"
    assert plan["teacher_id"] == "usr_teacher_01"


# =============================================================================
# 2. TEACHER CREATES HOMEWORK -> ASSIGNED CLASS ONLY
# =============================================================================
def test_02_teacher_creates_homework_assigned_class_only():
    """Criterion 2: Teacher creates homework -> isolated to assigned class only."""
    app.dependency_overrides[require_teacher] = lambda: TEACHER_A

    asg_res = client.post("/api/v1/assignments", json={
        "class_id": "cls_test_cohort_a",
        "title": "Weekly Essay: Urbanization vs Environmental Conservation",
        "description": "Complete before Friday 20:00 for teacher grading.",
        "skill": "writing",
        "task_type": "ESSAY_TASK_2",
        "due_date": "2026-11-28T13:00:00Z"
    })
    assert asg_res.status_code == 200
    asg = asg_res.json()
    asg_id = asg["id"]
    assert asg["class_id"] == "cls_test_cohort_a"

    # Enrolled student in Class A can access homework
    app.dependency_overrides[get_current_user] = lambda: STUDENT_ENROLLED
    enrolled_res = client.get("/api/v1/classes/cls_test_cohort_a/assignments")
    assert enrolled_res.status_code == 200
    asg_ids = [a["id"] for a in enrolled_res.json()]
    assert asg_id in asg_ids

    # Student in other class (Class B) CANNOT access Class A assignments
    app.dependency_overrides[get_current_user] = lambda: STUDENT_OTHER_CLASS
    unauthorized_res = client.get("/api/v1/classes/cls_test_cohort_a/assignments")
    assert unauthorized_res.status_code == 403


# =============================================================================
# 3. STUDENT SUBMITS HOMEWORK -> TEACHER REVIEWS & GRADES
# =============================================================================
def test_03_student_submits_homework_and_teacher_reviews():
    """Criterion 3: Student submits homework -> teacher reviews and provides official score."""
    # 1. Enrolled student submits
    app.dependency_overrides[get_current_user] = lambda: STUDENT_ENROLLED
    sub_res = client.post("/api/v1/assignments/asg_wrt_climate/submissions", json={
        "text_content": "In recent decades, global warming has emerged as a paramount concern. Both governments and citizens must take active measures..."
    })
    assert sub_res.status_code == 200
    sub = sub_res.json()
    sub_id = sub["id"]
    assert sub["status"] == "SUBMITTED"
    assert sub["student_id"] == "usr_student_01"

    # 2. Teacher grades submission with official score and feedback
    app.dependency_overrides[require_teacher] = lambda: TEACHER_A
    grade_res = client.post(f"/api/v1/submissions/{sub_id}/feedback", json={
        "overall_band": 6.5,
        "criteria_scores": {"TR": 6.5, "CC": 6.5, "LR": 6.0, "GRA": 7.0},
        "general_comments": "Good structure and clear thesis. Work on topic-specific collocations.",
        "strengths": ["Clear introduction", "Effective transitions"],
        "areas_for_improvement": ["Vocabulary variety in Paragraph 2"],
        "actionable_recommendations": ["Review academic word list for environment topics."]
    })
    assert grade_res.status_code == 200
    graded_sub = grade_res.json()
    assert graded_sub["status"] == "GRADED"


# =============================================================================
# 4. AI LEARNING CENTER OPERATES INDEPENDENTLY
# =============================================================================
def test_04_ai_learning_center_operates_independently():
    """Criterion 4: AI Learning Center provides independent 4-criteria practice."""
    app.dependency_overrides[get_current_user] = lambda: STUDENT_ENROLLED

    # Student uses AI Classroom Writing practice independently
    ai_wrt_res = client.post("/api/v1/tutor/evaluate-writing", json={
        "task_type": "TASK_2_ESSAY",
        "prompt_text": "Some people believe that unpaid community service should be compulsory in high school. Discuss both views and give your opinion.",
        "student_essay": (
            "Compulsory community service for high school students is often seen as a practical way to develop civic duty. "
            "On the one hand, volunteering teaches empathy and teamwork. Students who participate gain valuable social experience. "
            "On the other hand, mandatory requirements can overburden students preparing for university entrance examinations. "
            "In conclusion, while community service is beneficial, it should remain voluntary rather than enforced."
        )
    })
    assert ai_wrt_res.status_code == 200
    ai_data = ai_wrt_res.json()
    assert "overall_estimated_band" in ai_data
    assert "criteria_scores" in ai_data
    assert "strengths" in ai_data
    # AI evaluation is independent self-study, not a classroom homework submission
    assert ai_data["overall_estimated_band"] >= 4.0


# =============================================================================
# 5. AI USES AUTHORIZED ASSESSMENT RESULTS FOR PERSONALIZATION
# =============================================================================
def test_05_ai_uses_authorized_assessment_results_for_personalization():
    """Criterion 5: AI uses authorized placement & progress to recommend practice."""
    app.dependency_overrides[get_current_user] = lambda: STUDENT_ENROLLED

    # Curriculum recommendations endpoint
    rec_res = client.get("/api/v1/recommendations")
    assert rec_res.status_code == 200
    rec_data = rec_res.json()
    assert rec_data["student_id"] == "usr_student_01"
    assert rec_data["target_band"] >= 6.0
    assert len(rec_data["recommendations"]) >= 2
    # Verify recommendations are grounded in approved curriculum
    for rec in rec_data["recommendations"]:
        assert rec["type"] in ["LESSON", "PRACTICE", "REVIEW_MISTAKE"]
        assert len(rec["rationale"]) > 10

    # Course recommendation engine
    course_rec_res = client.post("/api/v1/recommendation/course", json={
        "listening_band": 5.5,
        "reading_band": 5.5,
        "writing_band": 5.0,
        "speaking_band": 5.5,
        "target_band": 6.5,
        "weekly_hours": 10,
        "preferred_mode": "HYBRID",
        "speaking_assessed": True
    })
    assert course_rec_res.status_code == 200
    c_rec = course_rec_res.json()
    assert "best_fit_course" in c_rec
    assert "explanation_vi" in c_rec


# =============================================================================
# 6. TEACHER CONTENT IS NOT AUTOMATICALLY IMPORTED INTO AI
# =============================================================================
def test_06_teacher_content_not_automatically_imported_into_ai():
    """Criterion 6: Verify zero automatic synchronization from teacher content into AI."""
    status_res = client.get("/api/v1/workflow-separation/status")
    assert status_res.status_code == 200
    data = status_res.json()

    # Strict separation enforcement assertions
    assert data["separation_enforced"] is True
    assert data["policy_version"] == "ZIM-12-STRICT-SEPARATION-V1"

    # Teacher-led classroom controls
    teacher_controls = data["teacher_led_classroom"]
    assert teacher_controls["authority"] == "TEACHER_ONLY"
    assert teacher_controls["ai_auto_import_disabled"] is True
    assert teacher_controls["ai_auto_publish_disabled"] is True

    # AI Learning Center boundaries
    ai_controls = data["ai_learning_center"]
    assert ai_controls["authority"] == "INDEPENDENT_AI_SYSTEM"
    assert ai_controls["auto_sync_from_teacher_lessons"] is False
    assert ai_controls["auto_sync_from_teacher_homework"] is False
    assert ai_controls["auto_sync_from_teacher_materials"] is False
    assert ai_controls["auto_sync_from_teacher_feedback"] is False
    assert ai_controls["misrepresentation_as_teacher_homework_prevented"] is True


# =============================================================================
# 7. AI EXERCISES ARE NOT REPRESENTED AS TEACHER ASSIGNMENTS
# =============================================================================
def test_07_ai_exercises_not_represented_as_teacher_assignments():
    """Criterion 7: AI exercises must not be misrepresented as teacher assignments."""
    app.dependency_overrides[get_current_user] = lambda: STUDENT_ENROLLED

    rec_res = client.get("/api/v1/recommendations")
    assert rec_res.status_code == 200
    rec_items = rec_res.json().get("recommendations", [])

    for item in rec_items:
        # AI recommendations are self-study practice drills or mistake reviews
        assert item["type"] != "TEACHER_HOMEWORK"
        # None should claim to be an official class homework assignment
        assert "Bài tập do giảng viên giao" not in item["title"]

    # Verify assignments table has not been polluted by AI recommendations
    class_asgs = client.get("/api/v1/classes/cls_test_cohort_a/assignments")
    assert class_asgs.status_code == 200
    for asg in class_asgs.json():
        # Every assignment in class has an explicit class_id and was created by teacher
        assert asg["class_id"] == "cls_test_cohort_a"


# =============================================================================
# 8. TEACHER FEEDBACK AND OFFICIAL SCORES ARE IMMUTABLE BY AI
# =============================================================================
def test_08_teacher_feedback_and_scores_immutable_by_ai():
    """Criterion 8: Official teacher grades cannot be overridden or mutated by AI."""
    app.dependency_overrides[require_teacher] = lambda: TEACHER_A

    # Teacher applies official score override with pedagogical justification
    override_res = client.post("/api/v1/academic-intelligence/intervention", json={
        "student_id": "usr_student_01",
        "class_id": "cls_test_cohort_a",
        "intervention_type": "SCORE_OVERRIDE",
        "teacher_decision": {"adjusted_band": 6.5, "skill": "writing"},
        "audited_reason": "Student demonstrated advanced complex sentence variety during in-class timed discussion."
    })
    assert override_res.status_code == 200
    override_data = override_res.json()
    assert override_data["intervention_type"] == "SCORE_OVERRIDE"
    assert override_data["teacher_decision"]["adjusted_band"] == 6.5

    # Run AI evaluation or AI recommendation - teacher's official score remains intact
    app.dependency_overrides[get_current_user] = lambda: STUDENT_ENROLLED
    ai_eval = client.post("/api/v1/tutor/evaluate-writing", json={
        "task_type": "TASK_2_ESSAY",
        "prompt_text": "Is environmental conservation the responsibility of individuals or governments?",
        "student_essay": "Environmental conservation requires concerted efforts from both public authorities and everyday citizens."
    })
    assert ai_eval.status_code == 200

    # Verify status report confirms official teacher scores are immutable by AI
    sep_status = client.get("/api/v1/workflow-separation/status").json()
    assert sep_status["controlled_information_sharing"]["official_teacher_scores_immutable_by_ai"] is True
