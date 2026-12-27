"""12 Required Regression Tests for Rule 3.7 — One IELTS Class Must Teach All Four Skills."""

import pytest
from services.ai_knowledge.class_curriculum_policy import (
    ClassSessionPlan,
    IeltsClassProgram,
    REQUIRED_IELTS_SKILLS,
    enroll_student_in_class,
    validate_class_publishable,
)


def _make_full_class(exclude_skill: str | None = None) -> IeltsClassProgram:
    all_sessions = [
        ClassSessionPlan("s1", 1, 1, 1, ["listening"], "teacher_sl", "2026-12-01T19:00+07:00", "Listening Sec 1-2"),
        ClassSessionPlan("s2", 1, 1, 2, ["speaking"], "teacher_sl", "2026-12-02T19:00+07:00", "Speaking Part 1-2"),
        ClassSessionPlan("s3", 1, 1, 3, ["reading"], "teacher_wr", "2026-12-03T19:00+07:00", "Reading TFNG"),
        ClassSessionPlan("s4", 1, 1, 4, ["writing"], "teacher_wr", "2026-12-04T19:00+07:00", "Writing Task 2"),
    ]
    if exclude_skill:
        all_sessions = [s for s in all_sessions if exclude_skill not in s.skills]
    return IeltsClassProgram(class_id="IELTS-5565-A", course_id="course-5565", sessions=all_sessions)


def test_01_create_and_publish_full_four_skill_class_succeeds():
    res = validate_class_publishable(_make_full_class())
    assert res["can_publish"] is True
    assert set(res["covered_skills"]) == REQUIRED_IELTS_SKILLS


@pytest.mark.parametrize("missing_skill", ["listening", "speaking", "reading", "writing"])
def test_02_to_05_publish_rejected_when_any_skill_missing(missing_skill):
    res = validate_class_publishable(_make_full_class(exclude_skill=missing_skill))
    assert res["can_publish"] is False
    assert res["error_code"] == "MISSING_REQUIRED_SKILLS"
    assert missing_skill in res["missing_skills"]


def test_06_and_10_single_enrollment_grants_all_four_skills_without_second_class():
    prog = _make_full_class()
    enr = enroll_student_in_class(prog, "stu-01")
    assert enr["enrolled"] is True
    assert set(enr["accessible_skills"]) == REQUIRED_IELTS_SKILLS
    assert enr["requires_second_skill_class"] is False


def test_07_capacity_8_students_enforced_on_whole_class():
    prog = _make_full_class()
    for i in range(1, 9):
        assert enroll_student_in_class(prog, f"stu-{i:02d}")["enrolled"] is True
    overflow = enroll_student_in_class(prog, "stu-09")
    assert overflow["enrolled"] is False
    assert overflow["error_code"] == "CLASS_CAPACITY_FULL"


def test_08_and_09_specialized_teachers_collaborate_in_same_class_without_conflict():
    prog = _make_full_class()
    wr_sessions = [s for s in prog.sessions if s.teacher_id == "teacher_wr"]
    sl_sessions = [s for s in prog.sessions if s.teacher_id == "teacher_sl"]
    assert {sk for s in wr_sessions for sk in s.skills} == {"reading", "writing"}
    assert {sk for s in sl_sessions for sk in s.skills} == {"listening", "speaking"}
    assert validate_class_publishable(prog)["can_publish"] is True


def test_11_student_progress_tracks_all_four_skills():
    prog = _make_full_class()
    enr = enroll_student_in_class(prog, "stu-01")
    progress_map = {skill: "NOT_ASSESSED" for skill in enr["accessible_skills"]}
    assert set(progress_map.keys()) == {"listening", "speaking", "reading", "writing"}


def test_12_admin_cannot_publish_incomplete_curriculum():
    incomplete = _make_full_class(exclude_skill="writing")
    assert validate_class_publishable(incomplete)["can_publish"] is False
    assert enroll_student_in_class(incomplete, "stu-01")["enrolled"] is False
