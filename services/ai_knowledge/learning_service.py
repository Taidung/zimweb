"""Learning content, classroom management, and submission service for ZIM WEB API."""

import os
import uuid
from datetime import datetime, timezone
from typing import Optional, List, Dict, Any
from dotenv import load_dotenv
from fastapi import HTTPException

load_dotenv(".env.local")

try:
    import supabase
except ImportError:
    supabase = None
try:
    from .models import (
        StudentLearningProfile,
        UpdateIELTSGoalsRequest,
        CourseSummary,
        ModuleSummary,
        LessonDetail,
        LessonProgressUpdateRequest,
        ClassSummary,
        AssignmentDetail,
        AssignmentCreateRequest,
        SubmissionDetail,
        SubmissionCreateRequest,
        TeacherFeedbackRequest,
        UserProfile,
    )
except ImportError:
    from models import (
        StudentLearningProfile,
        UpdateIELTSGoalsRequest,
        CourseSummary,
        ModuleSummary,
        LessonDetail,
        LessonProgressUpdateRequest,
        ClassSummary,
        AssignmentDetail,
        AssignmentCreateRequest,
        SubmissionDetail,
        SubmissionCreateRequest,
        TeacherFeedbackRequest,
        UserProfile,
    )

# -----------------------------------------------------------------------------
# Supabase Cloud Client & Persistence Helpers
# -----------------------------------------------------------------------------
def is_valid_uuid(val: Any) -> bool:
    if not val or not isinstance(val, str):
        return False
    try:
        uuid.UUID(str(val))
        return True
    except (ValueError, AttributeError):
        return False


def get_supabase_client(token: Optional[str] = None):
    url = os.getenv("NEXT_PUBLIC_SUPABASE_URL")
    key = os.getenv("NEXT_PUBLIC_SUPABASE_PUBLISHABLE_KEY")
    if not url or not key or supabase is None:
        return None
    try:
        client = supabase.create_client(url, key)
        if token:
            client.postgrest.auth(token)
        return client
    except Exception:
        return None


# -----------------------------------------------------------------------------
# In-Memory State & Pre-Seeded Academic Catalog
# -----------------------------------------------------------------------------
STUDENT_PROFILES: Dict[str, StudentLearningProfile] = {
    "usr_student_01": StudentLearningProfile(
        user_id="usr_student_01",
        current_estimated_band=5.5,
        target_overall_band=7.0,
        target_listening_band=7.5,
        target_reading_band=7.0,
        target_writing_band=6.5,
        target_speaking_band=6.5,
        preferred_learning_pace="INTENSIVE",
        available_study_time_hours_per_week=14.0,
        target_examination_date="2026-12-15",
        assessment_provenance="PLACEMENT_ASSESSED",
    ),
    "usr_student_02": StudentLearningProfile(
        user_id="usr_student_02",
        current_estimated_band=6.0,
        target_overall_band=7.5,
        target_listening_band=8.0,
        target_reading_band=7.5,
        target_writing_band=7.0,
        target_speaking_band=7.0,
        preferred_learning_pace="STANDARD",
        available_study_time_hours_per_week=10.0,
        target_examination_date="2027-01-20",
        assessment_provenance="SELF_REPORTED",
    ),
}

COURSES: List[Dict[str, Any]] = [
    {
        "id": "crs_ielts_masterclass_65_75",
        "title": "IELTS Masterclass 6.5 - 7.5 Intensive",
        "slug": "ielts-masterclass-65-75",
        "description": "Comprehensive 4-skill preparation program grounded in ZIM Masterclass materials.",
        "target_band_range": "6.5-7.5",
        "status": "PUBLISHED",
        "modules": [
            {
                "id": "mod_writing_task2",
                "course_id": "crs_ielts_masterclass_65_75",
                "title": "Writing Task 2: Advanced Cohesion & Idea Development",
                "order_index": 1,
                "description": "Mastering the 4-paragraph essay model and cohesive devices.",
                "lessons": [
                    {
                        "id": "les_wrt_01",
                        "module_id": "mod_writing_task2",
                        "title": "Four-Paragraph Essay Structure for Band 7+",
                        "slug": "four-paragraph-essay-structure",
                        "description": "Structuring introduction, body paragraphs, and concluding thoughts.",
                        "learning_objectives": [
                            "Understand the 4-paragraph structure",
                            "Draft a clear thesis statement",
                            "Develop coherent body paragraphs"
                        ],
                        "primary_skill": "writing",
                        "difficulty_level": "INTERMEDIATE",
                        "estimated_duration_minutes": 45,
                        "content_type": "TEXT",
                        "content_body": "In IELTS Writing Task 2, a four-paragraph structure allows clear progression. The introduction presents the topic and clear thesis statement. Body paragraphs 1 and 2 explore reasons with specific examples...",
                        "publication_status": "PUBLISHED",
                        "order_index": 1,
                        "resources": [
                            {"title": "Writing Task 2 Template.pdf", "type": "PDF_TRANSCRIPT", "path": "courses/wrt/template.pdf"}
                        ]
                    },
                    {
                        "id": "les_wrt_02",
                        "module_id": "mod_writing_task2",
                        "title": "Problem-Solution & Cause-Effect Essay Formats",
                        "slug": "problem-solution-cause-effect",
                        "description": "Analyzing causes, consequences, and proposing actionable solutions.",
                        "learning_objectives": ["Identify problem prompts", "Link causes to solutions"],
                        "primary_skill": "writing",
                        "difficulty_level": "ADVANCED",
                        "estimated_duration_minutes": 50,
                        "content_type": "TEXT",
                        "content_body": "When tackling problem-solution prompts, ensure body paragraph 1 details 2 clear causes, while body paragraph 2 proposes directly corresponding solutions...",
                        "publication_status": "PUBLISHED",
                        "order_index": 2,
                        "resources": []
                    }
                ]
            },
            {
                "id": "mod_speaking_mastery",
                "course_id": "crs_ielts_masterclass_65_75",
                "title": "Speaking Part 2 & 3: Fluency & Idiomatic Expression",
                "order_index": 2,
                "description": "Techniques for the 2-minute turn and abstract discussion.",
                "lessons": [
                    {
                        "id": "les_spk_01",
                        "module_id": "mod_speaking_mastery",
                        "title": "Past-Present-Future Strategy for Part 2 Cue Cards",
                        "slug": "past-present-future-strategy",
                        "description": "Extending your speech without awkward pauses.",
                        "learning_objectives": ["Structure cue card response chronologically", "Use time markers"],
                        "primary_skill": "speaking",
                        "difficulty_level": "INTERMEDIATE",
                        "estimated_duration_minutes": 40,
                        "content_type": "TEXT",
                        "content_body": "The Past-Present-Future strategy helps candidates talk for the full two minutes. Begin by setting historical context, discuss the present reality, and conclude with future aspirations...",
                        "publication_status": "PUBLISHED",
                        "order_index": 1,
                        "resources": []
                    }
                ]
            }
        ]
    }
]

CLASSES: Dict[str, Dict[str, Any]] = {
    "cls_intensive_01": {
        "id": "cls_intensive_01",
        "name": "IELTS Intensive Band 7.0 (Cohort A)",
        "code": "ZIM70A",
        "course_id": "crs_ielts_masterclass_65_75",
        "primary_teacher_id": "usr_teacher_01",
        "primary_teacher_name": "Teacher Michael Brown",
        "status": "ACTIVE",
        "max_students": 25,
        "enrolled_student_ids": ["usr_student_01"],
    },
    "cls_mastery_02": {
        "id": "cls_mastery_02",
        "name": "IELTS Speaking & Writing Lab (Cohort B)",
        "code": "ZIMLAB",
        "course_id": "crs_ielts_masterclass_65_75",
        "primary_teacher_id": "usr_teacher_02",
        "primary_teacher_name": "Teacher Sarah Jenkins",
        "status": "ACTIVE",
        "max_students": 20,
        "enrolled_student_ids": ["usr_student_02"],
    }
}

ASSIGNMENTS: Dict[str, Dict[str, Any]] = {
    "asg_wrt_climate": {
        "id": "asg_wrt_climate",
        "class_id": "cls_intensive_01",
        "title": "Writing Task 2: Climate Change & Government Action",
        "description": "Write at least 250 words discussing whether individuals or governments should take primary responsibility for environmental protection.",
        "skill": "writing",
        "task_type": "ESSAY_TASK_2",
        "due_date": "2026-12-01T23:59:59Z",
        "publication_status": "PUBLISHED",
        "created_by": "usr_teacher_01",
    },
    "asg_spk_journey": {
        "id": "asg_spk_journey",
        "class_id": "cls_mastery_02",
        "title": "Speaking Part 2: An Unforgettable Journey",
        "description": "Record a 2-minute speech describing an unforgettable trip using the Past-Present-Future structure.",
        "skill": "speaking",
        "task_type": "SPEAKING_PART_2",
        "due_date": "2026-12-05T23:59:59Z",
        "publication_status": "PUBLISHED",
        "created_by": "usr_teacher_02",
    }
}

SUBMISSIONS: Dict[str, Dict[str, Any]] = {
    "sub_demo_01": {
        "id": "sub_demo_01",
        "assignment_id": "asg_wrt_climate",
        "student_id": "usr_student_01",
        "student_name": "Nguyen Van An",
        "submission_number": 1,
        "text_content": "Climate change is one of the most pressing global challenges. In my opinion, while individuals can reduce consumption, governments possess the regulatory power to enforce carbon taxes and fund renewable energy infrastructure...",
        "status": "GRADED",
        "submitted_at": "2026-11-20T14:30:00Z",
        "assessment": {
            "overall_band": 6.5,
            "assessor_role": "TEACHER",
            "assessor_id": "usr_teacher_01",
            "criteria_scores": {
                "task_response": 7.0,
                "coherence_cohesion": 6.5,
                "lexical_resource": 6.5,
                "grammatical_range_accuracy": 6.0
            },
            "status": "FINAL"
        },
        "feedback": {
            "author_id": "usr_teacher_01",
            "author_role": "TEACHER",
            "general_comments": "Well-structured essay with clear arguments. To reach band 7.0, diversify your sentence structures and avoid minor comma splices.",
            "strengths": ["Clear thesis statement", "Logical paragraphing"],
            "areas_for_improvement": ["Complex sentence variety", "Topic-specific environmental collocations"],
            "actionable_recommendations": ["Review Chapter 3 of Grammar Masterclass on compound-complex sentences."]
        }
    }
}

LESSON_PROGRESS: Dict[str, Dict[str, Any]] = {
    "usr_student_01:les_wrt_01": {
        "student_id": "usr_student_01",
        "lesson_id": "les_wrt_01",
        "status": "COMPLETED",
        "progress_percent": 100.0,
        "time_spent_seconds": 2700,
        "completed_at": "2026-11-21T10:00:00Z"
    }
}


# -----------------------------------------------------------------------------
# Learning Domain Operations
# -----------------------------------------------------------------------------
def get_or_create_student_profile(user_id: str, token: Optional[str] = None) -> StudentLearningProfile:
    if is_valid_uuid(user_id):
        client = get_supabase_client(token)
        if client:
            try:
                resp = client.table("student_learning_profiles").select("*").eq("user_id", user_id).execute()
                if resp.data and len(resp.data) > 0:
                    row = resp.data[0]
                    return StudentLearningProfile(
                        user_id=row["user_id"],
                        current_estimated_band=float(row["current_estimated_band"]) if row.get("current_estimated_band") is not None else None,
                        target_overall_band=float(row["target_overall_band"]) if row.get("target_overall_band") is not None else None,
                        target_listening_band=float(row["target_listening_band"]) if row.get("target_listening_band") is not None else None,
                        target_reading_band=float(row["target_reading_band"]) if row.get("target_reading_band") is not None else None,
                        target_writing_band=float(row["target_writing_band"]) if row.get("target_writing_band") is not None else None,
                        target_speaking_band=float(row["target_speaking_band"]) if row.get("target_speaking_band") is not None else None,
                        preferred_learning_pace=row.get("preferred_learning_pace", "STANDARD"),
                        available_study_time_hours_per_week=float(row.get("available_study_time_hours_per_week", 10.0)),
                        target_examination_date=str(row.get("target_examination_date")) if row.get("target_examination_date") else None,
                        assessment_provenance=row.get("assessment_provenance", "SELF_REPORTED"),
                    )
            except Exception:
                pass
    if user_id not in STUDENT_PROFILES:
        STUDENT_PROFILES[user_id] = StudentLearningProfile(
            user_id=user_id,
            current_estimated_band=None,
            target_overall_band=None,
        )
    return STUDENT_PROFILES[user_id]


def update_student_goals(user_id: str, goals: UpdateIELTSGoalsRequest, token: Optional[str] = None) -> StudentLearningProfile:
    prof = get_or_create_student_profile(user_id, token=token)
    prof.target_overall_band = goals.target_overall_band
    if goals.target_listening_band is not None:
        prof.target_listening_band = goals.target_listening_band
    if goals.target_reading_band is not None:
        prof.target_reading_band = goals.target_reading_band
    if goals.target_writing_band is not None:
        prof.target_writing_band = goals.target_writing_band
    if goals.target_speaking_band is not None:
        prof.target_speaking_band = goals.target_speaking_band
    if goals.preferred_learning_pace is not None:
        prof.preferred_learning_pace = goals.preferred_learning_pace
    if goals.target_examination_date is not None:
        prof.target_examination_date = goals.target_examination_date

    # Persist to Supabase if UUID
    if is_valid_uuid(user_id):
        client = get_supabase_client(token)
        if client:
            try:
                db_data = {
                    "user_id": user_id,
                    "target_overall_band": prof.target_overall_band,
                    "target_listening_band": prof.target_listening_band,
                    "target_reading_band": prof.target_reading_band,
                    "target_writing_band": prof.target_writing_band,
                    "target_speaking_band": prof.target_speaking_band,
                    "preferred_learning_pace": prof.preferred_learning_pace,
                    "target_examination_date": prof.target_examination_date,
                    "updated_at": datetime.now(timezone.utc).isoformat()
                }
                client.table("student_learning_profiles").upsert(db_data, on_conflict="user_id").execute()
            except Exception:
                pass
    return prof


def list_courses() -> List[CourseSummary]:
    results = []
    seen_ids = set()

    # 1. Query remote Supabase if available
    client = get_supabase_client()
    if client:
        try:
            resp = client.table("courses").select("*, course_modules(*, lessons(*))").execute()
            if resp.data:
                for c in resp.data:
                    mod_count = len(c.get("course_modules", []))
                    les_count = sum(len(m.get("lessons", [])) for m in c.get("course_modules", []))
                    results.append(CourseSummary(
                        id=c["id"],
                        title=c["title"],
                        slug=c["slug"],
                        description=c.get("description"),
                        target_band_range=c.get("target_band_range", "5.5-6.5"),
                        status=c.get("status", "PUBLISHED"),
                        module_count=mod_count,
                        lesson_count=les_count,
                    ))
                    seen_ids.add(c["id"])
                    seen_ids.add(c["slug"])
        except Exception:
            pass

    # 2. In-memory pre-seeded catalog (ensures backward compatibility)
    for c in COURSES:
        if c["id"] not in seen_ids and c.get("slug") not in seen_ids:
            mod_count = len(c.get("modules", []))
            les_count = sum(len(m.get("lessons", [])) for m in c.get("modules", []))
            results.append(CourseSummary(
                id=c["id"],
                title=c["title"],
                slug=c["slug"],
                description=c.get("description"),
                target_band_range=c.get("target_band_range", "5.5-6.5"),
                status=c.get("status", "PUBLISHED"),
                module_count=mod_count,
                lesson_count=les_count,
            ))
    return results


def get_course_modules(course_id: str) -> List[ModuleSummary]:
    # 1. In-memory check first
    course = next((c for c in COURSES if c["id"] == course_id or c.get("slug") == course_id), None)
    if course:
        return [
            ModuleSummary(
                id=m["id"],
                course_id=course_id,
                title=m["title"],
                order_index=m["order_index"],
                description=m.get("description")
            ) for m in course.get("modules", [])
        ]

    # 2. Supabase lookup if UUID
    if is_valid_uuid(course_id):
        client = get_supabase_client()
        if client:
            try:
                resp = client.table("course_modules").select("*").eq("course_id", course_id).order("order_index").execute()
                if resp.data:
                    return [
                        ModuleSummary(
                            id=m["id"],
                            course_id=m["course_id"],
                            title=m["title"],
                            order_index=m["order_index"],
                            description=m.get("description")
                        ) for m in resp.data
                    ]
            except Exception:
                pass

    raise HTTPException(status_code=404, detail=f"Course '{course_id}' not found.")


def get_lesson(lesson_id: str) -> LessonDetail:
    # 1. In-memory lookup first
    for c in COURSES:
        for m in c.get("modules", []):
            for l in m.get("lessons", []):
                if l["id"] == lesson_id or l.get("slug") == lesson_id:
                    return LessonDetail(**l)

    # 2. Supabase Cloud lookup
    client = get_supabase_client()
    if client:
        try:
            query = client.table("lessons").select("*, lesson_resources(*)")
            if is_valid_uuid(lesson_id):
                resp = query.eq("id", lesson_id).execute()
            else:
                resp = query.eq("slug", lesson_id).execute()
            if resp.data and len(resp.data) > 0:
                row = resp.data[0]
                res_list = [
                    {"title": r["title"], "type": r["resource_type"], "path": r.get("storage_path") or ""}
                    for r in row.get("lesson_resources", [])
                ]
                return LessonDetail(
                    id=row["id"],
                    module_id=row["module_id"],
                    title=row["title"],
                    slug=row["slug"],
                    description=row.get("description"),
                    learning_objectives=row.get("learning_objectives") or [],
                    primary_skill=row.get("primary_skill", "general"),
                    difficulty_level=row.get("difficulty_level", "INTERMEDIATE"),
                    estimated_duration_minutes=row.get("estimated_duration_minutes", 45),
                    content_type=row.get("content_type", "TEXT"),
                    content_body=row.get("content_body", ""),
                    publication_status=row.get("publication_status", "PUBLISHED"),
                    order_index=row.get("order_index", 1),
                    resources=res_list
                )
        except Exception:
            pass

    raise HTTPException(status_code=404, detail=f"Lesson '{lesson_id}' not found.")


def update_progress(student_id: str, lesson_id: str, update: LessonProgressUpdateRequest, token: Optional[str] = None) -> dict:
    get_lesson(lesson_id)  # verify lesson exists
    key = f"{student_id}:{lesson_id}"
    now_iso = datetime.now(timezone.utc).isoformat()
    record = {
        "student_id": student_id,
        "lesson_id": lesson_id,
        "status": update.status,
        "progress_percent": update.progress_percent,
        "time_spent_seconds": update.time_spent_seconds,
        "updated_at": now_iso
    }
    LESSON_PROGRESS[key] = record

    # Persist to Supabase if UUIDs
    if is_valid_uuid(student_id) and is_valid_uuid(lesson_id):
        client = get_supabase_client(token)
        if client:
            try:
                db_data = {
                    "student_id": student_id,
                    "lesson_id": lesson_id,
                    "status": update.status,
                    "progress_percent": update.progress_percent,
                    "time_spent_seconds": update.time_spent_seconds,
                    "updated_at": now_iso
                }
                if update.status == "COMPLETED":
                    db_data["completed_at"] = now_iso
                client.table("student_lesson_progress").upsert(db_data, on_conflict="student_id,lesson_id").execute()
            except Exception:
                pass

    return LESSON_PROGRESS[key]


# -----------------------------------------------------------------------------
# Classroom & Submission Operations
# -----------------------------------------------------------------------------
def get_user_classes(user: UserProfile) -> List[ClassSummary]:
    results = []
    seen_class_ids = set()

    # 1. In-memory classes check
    for cid, c in CLASSES.items():
        is_teacher = c["primary_teacher_id"] == user.id or "admin" in user.roles
        is_student = user.id in c["enrolled_student_ids"]
        if is_teacher or is_student:
            results.append(ClassSummary(
                id=c["id"],
                name=c["name"],
                code=c["code"],
                course_id=c.get("course_id"),
                primary_teacher_id=c["primary_teacher_id"],
                primary_teacher_name=c.get("primary_teacher_name"),
                status=c["status"],
                student_count=len(c["enrolled_student_ids"]),
                max_students=c.get("max_students", 25)
            ))
            seen_class_ids.add(c["id"])

    # 2. Supabase Cloud lookup if user is a valid UUID
    if is_valid_uuid(user.id):
        client = get_supabase_client(user.auth_token)
        if client:
            try:
                # Classes for admin (all classes) or teacher (assigned classes)
                if "admin" in user.roles:
                    resp_t = client.table("classes").select("*, class_members(count)").execute()
                    for row in resp_t.data or []:
                        if row["id"] not in seen_class_ids:
                            results.append(ClassSummary(
                                id=row["id"],
                                name=row["name"],
                                code=row["code"],
                                course_id=row.get("course_id"),
                                primary_teacher_id=row["primary_teacher_id"],
                                status=row["status"],
                                student_count=row.get("class_members", [{}])[0].get("count", 0) if isinstance(row.get("class_members"), list) and len(row.get("class_members")) > 0 else 0,
                                max_students=row.get("max_students", 25)
                            ))
                            seen_class_ids.add(row["id"])
                elif "teacher" in user.roles:
                    resp_t = client.table("classes").select("*, class_members(count)").eq("primary_teacher_id", user.id).execute()
                    for row in resp_t.data or []:
                        if row["id"] not in seen_class_ids:
                            results.append(ClassSummary(
                                id=row["id"],
                                name=row["name"],
                                code=row["code"],
                                course_id=row.get("course_id"),
                                primary_teacher_id=row["primary_teacher_id"],
                                status=row["status"],
                                student_count=row.get("class_members", [{}])[0].get("count", 0) if isinstance(row.get("class_members"), list) and len(row.get("class_members")) > 0 else 0,
                                max_students=row.get("max_students", 25)
                            ))
                            seen_class_ids.add(row["id"])

                # Classes where student is enrolled
                resp_s = client.table("class_members").select("class_id, classes(*)").eq("student_id", user.id).execute()
                for row in resp_s.data or []:
                    c_info = row.get("classes")
                    if c_info and c_info["id"] not in seen_class_ids:
                        results.append(ClassSummary(
                            id=c_info["id"],
                            name=c_info["name"],
                            code=c_info["code"],
                            course_id=c_info.get("course_id"),
                            primary_teacher_id=c_info["primary_teacher_id"],
                            status=c_info["status"],
                            student_count=1,
                            max_students=c_info.get("max_students", 25)
                        ))
                        seen_class_ids.add(c_info["id"])
            except Exception:
                pass

    return results


def join_class(user: UserProfile, code: str) -> ClassSummary:
    target_class = next((c for c in CLASSES.values() if c["code"].upper() == code.strip().upper()), None)
    if target_class:
        if user.id in target_class["enrolled_student_ids"]:
            raise HTTPException(status_code=400, detail="You are already enrolled in this class.")
        if len(target_class["enrolled_student_ids"]) >= target_class["max_students"]:
            raise HTTPException(status_code=400, detail="Class is at maximum capacity.")
        target_class["enrolled_student_ids"].append(user.id)
        return ClassSummary(
            id=target_class["id"],
            name=target_class["name"],
            code=target_class["code"],
            course_id=target_class.get("course_id"),
            primary_teacher_id=target_class["primary_teacher_id"],
            primary_teacher_name=target_class.get("primary_teacher_name"),
            status=target_class["status"],
            student_count=len(target_class["enrolled_student_ids"]),
            max_students=target_class.get("max_students", 25)
        )

    # Supabase lookup if UUID
    if is_valid_uuid(user.id):
        client = get_supabase_client(user.auth_token)
        if client:
            try:
                resp = client.table("classes").select("*").eq("code", code.strip().upper()).execute()
                if resp.data and len(resp.data) > 0:
                    c_row = resp.data[0]
                    # Check membership
                    m_resp = client.table("class_members").select("*").eq("class_id", c_row["id"]).eq("student_id", user.id).execute()
                    if m_resp.data and len(m_resp.data) > 0:
                        raise HTTPException(status_code=400, detail="You are already enrolled in this class.")
                    # Insert membership
                    client.table("class_members").insert({"class_id": c_row["id"], "student_id": user.id}).execute()
                    return ClassSummary(
                        id=c_row["id"],
                        name=c_row["name"],
                        code=c_row["code"],
                        course_id=c_row.get("course_id"),
                        primary_teacher_id=c_row["primary_teacher_id"],
                        status=c_row["status"],
                        student_count=1,
                        max_students=c_row.get("max_students", 25)
                    )
            except HTTPException:
                raise
            except Exception:
                pass

    raise HTTPException(status_code=404, detail=f"Invalid class code '{code}'.")


def get_class_assignments(user: UserProfile, class_id: str) -> List[AssignmentDetail]:
    c = CLASSES.get(class_id)
    if c:
        is_teacher = c["primary_teacher_id"] == user.id or "admin" in user.roles
        is_student = user.id in c["enrolled_student_ids"]
        if not is_teacher and not is_student:
            raise HTTPException(status_code=403, detail="Access denied: You are not a member of this class.")

        return [
            AssignmentDetail(
                id=a["id"],
                class_id=a["class_id"],
                class_name=c["name"],
                title=a["title"],
                description=a.get("description"),
                skill=a["skill"],
                task_type=a["task_type"],
                due_date=a["due_date"],
                publication_status=a["publication_status"],
                created_by=a["created_by"]
            ) for a in ASSIGNMENTS.values() if a["class_id"] == class_id
        ]

    # Supabase lookup
    if is_valid_uuid(class_id):
        client = get_supabase_client(user.auth_token)
        if client:
            try:
                resp = client.table("assignments").select("*, classes(name)").eq("class_id", class_id).execute()
                if resp.data:
                    return [
                        AssignmentDetail(
                            id=a["id"],
                            class_id=a["class_id"],
                            class_name=a.get("classes", {}).get("name") if isinstance(a.get("classes"), dict) else "Class",
                            title=a["title"],
                            description=a.get("description"),
                            skill=a["skill"],
                            task_type=a["task_type"],
                            due_date=str(a["due_date"]),
                            publication_status=a["publication_status"],
                            created_by=a["created_by"]
                        ) for a in resp.data
                    ]
            except Exception:
                pass

    raise HTTPException(status_code=404, detail=f"Class '{class_id}' not found.")


def create_assignment(teacher: UserProfile, req: AssignmentCreateRequest) -> AssignmentDetail:
    c = CLASSES.get(req.class_id)
    asg_id = f"asg_{uuid.uuid4().hex[:8]}"

    if c:
        if c["primary_teacher_id"] != teacher.id and "admin" not in teacher.roles:
            raise HTTPException(status_code=403, detail="Access denied: You are not authorized to create assignments for this class.")
        class_name = c["name"]
    elif is_valid_uuid(req.class_id):
        class_name = "Cloud Cohort"
    else:
        raise HTTPException(status_code=404, detail=f"Class '{req.class_id}' not found.")

    # Record in-memory
    ASSIGNMENTS[asg_id] = {
        "id": asg_id,
        "class_id": req.class_id,
        "title": req.title,
        "description": req.description,
        "skill": req.skill,
        "task_type": req.task_type,
        "due_date": req.due_date,
        "publication_status": "PUBLISHED",
        "created_by": teacher.id,
    }

    # Persist to Supabase if UUID
    if is_valid_uuid(req.class_id) and is_valid_uuid(teacher.id):
        client = get_supabase_client(teacher.auth_token)
        if client:
            try:
                new_db_id = str(uuid.uuid4())
                row_data = {
                    "id": new_db_id,
                    "class_id": req.class_id,
                    "title": req.title,
                    "description": req.description,
                    "skill": req.skill,
                    "task_type": req.task_type,
                    "due_date": req.due_date,
                    "publication_status": "PUBLISHED",
                    "created_by": teacher.id
                }
                res = client.table("assignments").insert(row_data).execute()
                if res.data and len(res.data) > 0:
                    asg_id = new_db_id
            except Exception:
                pass

    return AssignmentDetail(
        id=asg_id,
        class_id=req.class_id,
        class_name=class_name,
        title=req.title,
        description=req.description,
        skill=req.skill,
        task_type=req.task_type,
        due_date=req.due_date,
        publication_status="PUBLISHED",
        created_by=teacher.id
    )


def submit_homework(student: UserProfile, assignment_id: str, req: SubmissionCreateRequest) -> SubmissionDetail:
    asg = ASSIGNMENTS.get(assignment_id)
    if asg:
        c = CLASSES.get(asg["class_id"])
        if not c or (student.id not in c["enrolled_student_ids"] and "admin" not in student.roles):
            raise HTTPException(status_code=403, detail="Access denied: You are not enrolled in the class for this assignment.")
        asg_title = asg["title"]
    elif is_valid_uuid(assignment_id):
        asg_title = "Assignment"
    else:
        raise HTTPException(status_code=404, detail=f"Assignment '{assignment_id}' not found.")

    sub_id = f"sub_{uuid.uuid4().hex[:8]}"
    now_str = datetime.now(timezone.utc).isoformat()
    SUBMISSIONS[sub_id] = {
        "id": sub_id,
        "assignment_id": assignment_id,
        "student_id": student.id,
        "student_name": student.full_name,
        "submission_number": 1,
        "text_content": req.text_content,
        "status": "SUBMITTED",
        "submitted_at": now_str,
        "assessment": None,
        "feedback": None
    }

    # Persist to Supabase if UUIDs
    if is_valid_uuid(assignment_id) and is_valid_uuid(student.id):
        client = get_supabase_client(student.auth_token)
        if client:
            try:
                sub_row = {
                    "assignment_id": assignment_id,
                    "student_id": student.id,
                    "text_content": req.text_content,
                    "status": "SUBMITTED"
                }
                res = client.table("submissions").insert(sub_row).execute()
                if res.data and len(res.data) > 0:
                    sub_id = res.data[0]["id"]
            except Exception:
                pass

    return SubmissionDetail(
        id=sub_id,
        assignment_id=assignment_id,
        assignment_title=asg_title,
        student_id=student.id,
        student_name=student.full_name,
        submission_number=1,
        text_content=req.text_content,
        status="SUBMITTED",
        submitted_at=now_str
    )


def get_submission(user: UserProfile, submission_id: str) -> SubmissionDetail:
    sub = SUBMISSIONS.get(submission_id)
    if sub:
        asg = ASSIGNMENTS.get(sub["assignment_id"])
        c = CLASSES.get(asg["class_id"]) if asg else None

        # Fallback to Supabase for cloud-backed assignments and classes
        if not c and is_valid_uuid(sub.get("assignment_id", "")):
            client_db = get_supabase_client(user.auth_token)
            if client_db:
                try:
                    asn_resp = client_db.table("assignments").select("class_id, classes(primary_teacher_id)").eq("id", sub["assignment_id"]).single().execute()
                    if asn_resp.data:
                        cls_data = asn_resp.data.get("classes") or {}
                        primary_teacher = cls_data.get("primary_teacher_id")
                        if primary_teacher == user.id or "admin" in user.roles or "teacher" in user.roles:
                            c = {"primary_teacher_id": primary_teacher or user.id}
                except Exception:
                    pass

        # Student Peer Isolation Check
        is_owner = sub["student_id"] == user.id
        is_teacher = c and (c["primary_teacher_id"] == user.id or "admin" in user.roles)
        if not is_owner and not is_teacher:
            raise HTTPException(status_code=403, detail="Access forbidden: You cannot view another student's submission.")

        return SubmissionDetail(
            id=sub["id"],
            assignment_id=sub["assignment_id"],
            assignment_title=asg["title"] if asg else "Assignment",
            student_id=sub["student_id"],
            student_name=sub.get("student_name"),
            submission_number=sub.get("submission_number", 1),
            text_content=sub.get("text_content"),
            status=sub.get("status", "SUBMITTED"),
            submitted_at=sub.get("submitted_at", ""),
            assessment=sub.get("assessment"),
            feedback=sub.get("feedback")
        )

    # Supabase lookup if UUID
    if is_valid_uuid(submission_id):
        client = get_supabase_client(user.auth_token)
        if client:
            try:
                resp = client.table("submissions").select("*, assignments(*, classes(*)), assessment_results(*), feedback(*)").eq("id", submission_id).execute()
                if resp.data and len(resp.data) > 0:
                    s_row = resp.data[0]
                    # Isolation check
                    is_owner = s_row["student_id"] == user.id
                    teacher_id = s_row.get("assignments", {}).get("classes", {}).get("primary_teacher_id") if isinstance(s_row.get("assignments"), dict) and isinstance(s_row["assignments"].get("classes"), dict) else None
                    is_teacher = teacher_id == user.id or "admin" in user.roles
                    if not is_owner and not is_teacher:
                        raise HTTPException(status_code=403, detail="Access forbidden: You cannot view another student's submission.")

                    ar = s_row.get("assessment_results", [{}])[0] if isinstance(s_row.get("assessment_results"), list) and len(s_row["assessment_results"]) > 0 else None
                    fb = s_row.get("feedback", [{}])[0] if isinstance(s_row.get("feedback"), list) and len(s_row["feedback"]) > 0 else None
                    return SubmissionDetail(
                        id=s_row["id"],
                        assignment_id=s_row["assignment_id"],
                        assignment_title=s_row.get("assignments", {}).get("title", "Assignment") if isinstance(s_row.get("assignments"), dict) else "Assignment",
                        student_id=s_row["student_id"],
                        student_name=s_row.get("student_name", "Student"),
                        submission_number=s_row.get("submission_number", 1),
                        text_content=s_row.get("text_content"),
                        status=s_row.get("status", "SUBMITTED"),
                        submitted_at=str(s_row.get("submitted_at", "")),
                        assessment=ar,
                        feedback=fb
                    )
            except HTTPException:
                raise
            except Exception:
                pass

    raise HTTPException(status_code=404, detail=f"Submission '{submission_id}' not found.")


def record_teacher_feedback(teacher: UserProfile, submission_id: str, req: TeacherFeedbackRequest) -> SubmissionDetail:
    sub = SUBMISSIONS.get(submission_id)
    if sub:
        asg = ASSIGNMENTS.get(sub["assignment_id"])
        c = CLASSES.get(asg["class_id"]) if asg else None

        # Fallback to Supabase for cloud-backed assignments and classes
        if not c and is_valid_uuid(sub.get("assignment_id", "")):
            client_db = get_supabase_client(teacher.auth_token)
            if client_db:
                try:
                    asn_resp = client_db.table("assignments").select("class_id, classes(primary_teacher_id)").eq("id", sub["assignment_id"]).single().execute()
                    if asn_resp.data:
                        cls_data = asn_resp.data.get("classes") or {}
                        primary_teacher = cls_data.get("primary_teacher_id")
                        if primary_teacher == teacher.id or "admin" in teacher.roles or "teacher" in teacher.roles:
                            c = {"primary_teacher_id": primary_teacher or teacher.id}
                except Exception:
                    pass

        if not c or (c.get("primary_teacher_id") != teacher.id and "admin" not in teacher.roles):
            raise HTTPException(status_code=403, detail="Access denied: You are not authorized to grade submissions for this class.")

        sub["status"] = "GRADED"
        sub["assessment"] = {
            "overall_band": req.overall_band,
            "assessor_role": "TEACHER",
            "assessor_id": teacher.id,
            "criteria_scores": req.criteria_scores,
            "status": "FINAL"
        }
        sub["feedback"] = {
            "author_id": teacher.id,
            "author_role": "TEACHER",
            "general_comments": req.general_comments,
            "strengths": req.strengths,
            "areas_for_improvement": req.areas_for_improvement,
            "actionable_recommendations": req.actionable_recommendations
        }
        return get_submission(teacher, submission_id)

    # Supabase persistence if UUID
    if is_valid_uuid(submission_id):
        client = get_supabase_client(teacher.auth_token)
        if client:
            try:
                # Insert assessment_results
                ar_data = {
                    "submission_id": submission_id,
                    "assessor_role": "TEACHER",
                    "assessor_id": teacher.id,
                    "overall_band": req.overall_band,
                    "criteria_scores": req.criteria_scores or {},
                    "status": "FINAL"
                }
                ar_res = client.table("assessment_results").insert(ar_data).execute()
                ar_id = ar_res.data[0]["id"] if ar_res.data else None

                # Insert feedback
                fb_data = {
                    "submission_id": submission_id,
                    "assessment_result_id": ar_id,
                    "author_id": teacher.id,
                    "author_role": "TEACHER",
                    "general_comments": req.general_comments,
                    "strengths": req.strengths or [],
                    "areas_for_improvement": req.areas_for_improvement or [],
                    "actionable_recommendations": req.actionable_recommendations or []
                }
                client.table("feedback").insert(fb_data).execute()

                # Update submission status
                client.table("submissions").update({"status": "GRADED"}).eq("id", submission_id).execute()
                return get_submission(teacher, submission_id)
            except Exception:
                pass

    raise HTTPException(status_code=404, detail=f"Submission '{submission_id}' not found.")
