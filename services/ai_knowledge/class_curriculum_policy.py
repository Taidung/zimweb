"""Rule 3.7 Business Policy — One IELTS Class Must Teach All Four IELTS Skills.

Enforces:
- Every publishable IELTS class curriculum MUST cover all 4 skills: Listening, Speaking, Reading, Writing.
- Teacher specialization (Writing & Reading vs. Speaking & Listening) is a resource assignment within the SAME class,
  NEVER a split into separate skill-pair classes.
- One student enrollment in one class grants access to all 4 skills; max capacity is 8 students per class total.
"""

from __future__ import annotations

from dataclasses import dataclass, field
from typing import Any, Dict, List, Set

REQUIRED_IELTS_SKILLS: frozenset[str] = frozenset({"listening", "speaking", "reading", "writing"})
MAX_CLASS_CAPACITY = 8


@dataclass
class ClassSessionPlan:
    session_id: str
    phase: int
    week: int
    day: int
    skills: List[str]
    teacher_id: str
    time_slot: str  # e.g. "2026-12-01T19:00+07:00"
    lesson_title: str


@dataclass
class IeltsClassProgram:
    class_id: str
    course_id: str
    sessions: List[ClassSessionPlan] = field(default_factory=list)
    enrolled_student_ids: List[str] = field(default_factory=list)
    max_capacity: int = MAX_CLASS_CAPACITY


def validate_class_publishable(program: IeltsClassProgram) -> Dict[str, Any]:
    """Validate that a class curriculum covers all 4 IELTS skills and has no teacher time-slot conflicts."""
    covered: Set[str] = set()
    teacher_slots: Set[tuple[str, str]] = set()
    conflicts: List[str] = []

    for s in program.sessions:
        for sk in s.skills:
            norm = sk.strip().lower()
            if norm in REQUIRED_IELTS_SKILLS:
                covered.add(norm)
        slot_key = (s.teacher_id, s.time_slot)
        if slot_key in teacher_slots:
            conflicts.append(f"Teacher {s.teacher_id} has overlapping slot {s.time_slot}")
        teacher_slots.add(slot_key)

    missing = sorted(REQUIRED_IELTS_SKILLS - covered)
    can_publish = len(missing) == 0 and len(conflicts) == 0
    return {
        "can_publish": can_publish,
        "covered_skills": sorted(covered),
        "missing_skills": missing,
        "schedule_conflicts": conflicts,
        "error_code": None if can_publish else ("MISSING_REQUIRED_SKILLS" if missing else "TEACHER_SCHEDULE_CONFLICT"),
    }


def enroll_student_in_class(program: IeltsClassProgram, student_id: str) -> Dict[str, Any]:
    """Enroll a student into ONE complete 4-skill IELTS class (max 8 students per class total)."""
    pub = validate_class_publishable(program)
    if not pub["can_publish"]:
        return {"enrolled": False, "error_code": pub["error_code"], "accessible_skills": []}
    if student_id in program.enrolled_student_ids:
        return {"enrolled": True, "already_enrolled": True, "accessible_skills": sorted(REQUIRED_IELTS_SKILLS)}
    if len(program.enrolled_student_ids) >= program.max_capacity:
        return {"enrolled": False, "error_code": "CLASS_CAPACITY_FULL", "accessible_skills": []}

    program.enrolled_student_ids.append(student_id)
    return {
        "enrolled": True,
        "class_id": program.class_id,
        "course_id": program.course_id,
        "accessible_skills": sorted(REQUIRED_IELTS_SKILLS),
        "requires_second_skill_class": False,
        "class_occupancy": f"{len(program.enrolled_student_ids)}/{program.max_capacity}",
    }
