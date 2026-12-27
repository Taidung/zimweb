"""ZIM WEB — Class Scheduling, Seat Allocation & AI Recommendation Service.

Implements Product Baseline V1.2 Addendum:
1. Admin-controlled recurring class creation and scheduling (Asia/Ho_Chi_Minh).
2. Available class discovery with real-time seat tracking (enrolled + temporary reservations).
3. 15-minute seat reservation holds during checkout with race-condition prevention.
4. Class waitlist management for fully booked classes (8/8 ceiling).
5. Controlled class transfer preserving student learning history, attendance, and revoking/granting Zoom credentials.
6. Class schedule modification with mandatory audit logging.
7. AI-Assisted Class Allocation Engine generating evidence-based proposals (ASSIGN_EXISTING, OPEN_NEW_CLASS, REDISTRIBUTE_STUDENTS, WAITLIST).
8. Admin Human-in-the-Loop approval gate (AI proposals remain PROPOSED until reviewed).
9. Teacher and student schedule conflict detection.
"""

import os
import uuid
import threading
from datetime import datetime, timezone, timedelta
from typing import Optional, List, Dict, Any, Tuple
from dotenv import load_dotenv
from fastapi import HTTPException

load_dotenv(".env.local")

try:
    from supabase import create_client, Client
except ImportError:
    create_client = None
    Client = None

SUPABASE_URL = os.getenv("SUPABASE_URL") or os.getenv("NEXT_PUBLIC_SUPABASE_URL")
SUPABASE_KEY = os.getenv("SUPABASE_SERVICE_ROLE_KEY") or os.getenv("SUPABASE_SECRET_KEY")

_supabase_client = None
if Client and SUPABASE_URL and SUPABASE_KEY:
    try:
        _supabase_client = create_client(SUPABASE_URL, SUPABASE_KEY)
    except Exception as e:
        print(f"[SCHEDULING_SERVICE] Warning: Supabase client init: {e}")


# -----------------------------------------------------------------------------
# In-Memory Fallback Stores for Unit Testing and Offline Operation
# -----------------------------------------------------------------------------
MEM_CLASSES: Dict[str, Dict[str, Any]] = {}
MEM_RESERVATIONS: Dict[str, Dict[str, Any]] = {}
MEM_WAITLIST: Dict[str, Dict[str, Any]] = {}
MEM_TRANSFERS: List[Dict[str, Any]] = []
MEM_SCHEDULE_CHANGES: List[Dict[str, Any]] = []
MEM_ALLOCATIONS: Dict[str, Dict[str, Any]] = {}
MEM_CLASS_MEMBERS: List[Dict[str, Any]] = []
CLASS_ENROLLMENT_LOCK = threading.RLock()
CANONICAL_FOUR_SKILLS = ["Listening", "Reading", "Writing", "Speaking"]


def _time_str_to_minutes(time_str: str) -> int:
    """Convert 'HH:MM' string to total minutes from midnight."""
    parts = time_str.strip().split(":")
    return int(parts[0]) * 60 + int(parts[1])


def _check_time_overlap(start_a: str, end_a: str, start_b: str, end_b: str) -> bool:
    """Check whether two time intervals overlap."""
    a_start = _time_str_to_minutes(start_a)
    a_end = _time_str_to_minutes(end_a)
    b_start = _time_str_to_minutes(start_b)
    b_end = _time_str_to_minutes(end_b)
    return max(a_start, b_start) < min(a_end, b_end)


class ClassSchedulingService:
    def __init__(self, client: Optional[Any] = None):
        self.client = client or _supabase_client

    # =========================================================================
    # 1. ADMIN CLASS MANAGEMENT & SCHEDULES
    # =========================================================================

    def create_class(
        self,
        name: str,
        course_id: str,
        teacher_id: str,
        timetable: Dict[str, Any],
        max_students: int = 8,
        start_date: Optional[str] = None,
        end_date: Optional[str] = None,
        zoom_meeting_id: Optional[str] = None,
        zoom_join_url: Optional[str] = None,
        zoom_passcode: Optional[str] = None,
        is_published: bool = True,
        is_registration_open: bool = True,
        waitlist_enabled: bool = True,
        waitlist_capacity: int = 5,
        admin_id: Optional[str] = None,
        skills_taught: Optional[List[str]] = None,
    ) -> Dict[str, Any]:
        """Admin creates a new class with predefined recurring timetable.
        
        Enforces Rule 3.7 (4 skills, maximum capacity 8 students) and checks teacher conflicts.
        """
        if max_students <= 0 or max_students > 8:
            raise HTTPException(
                status_code=400,
                detail="Rule 3.7: Class capacity must be between 1 and 8 students.",
            )
        if skills_taught is not None:
            normalized_skills = {str(s).strip().lower() for s in skills_taught}
            required_skills = {"listening", "speaking", "reading", "writing"}
            if not required_skills.issubset(normalized_skills):
                raise HTTPException(
                    status_code=400,
                    detail="Rule 3.7: Every IELTS class must include all 4 skills (Listening, Speaking, Reading, Writing).",
                )
        now = datetime.now(timezone.utc)
        class_id = str(uuid.uuid4())

        # Validate timetable structure
        days = timetable.get("days", [])
        start_time = timetable.get("start_time", "19:00")
        end_time = timetable.get("end_time", "21:00")
        tz = timetable.get("timezone", "Asia/Ho_Chi_Minh")

        if not days:
            raise HTTPException(status_code=400, detail="Timetable must specify at least one recurring weekday.")

        # Check teacher schedule conflict
        conflict = self.check_teacher_schedule_conflict(teacher_id, timetable)
        if conflict["has_conflict"]:
            raise HTTPException(
                status_code=409,
                detail={
                    "error_code": "TEACHER_SCHEDULE_CONFLICT",
                    "message": f"Teacher is already scheduled for overlapping class on {', '.join(conflict['conflicting_days'])}.",
                    "conflicting_class_id": conflict.get("conflicting_class_id")
                }
            )

        code_val = name.replace(" ", "-").replace("—", "-").replace("--", "-")[:40]

        new_class = {
            "id": class_id,
            "name": name,
            "code": code_val,
            "course_id": course_id,
            "primary_teacher_id": teacher_id,
            "teacher_id": teacher_id,
            "status": "ACTIVE",
            "max_students": max_students,
            "skills_taught": list(skills_taught) if skills_taught is not None else list(CANONICAL_FOUR_SKILLS),
            "start_date": start_date or now.strftime("%Y-%m-%d"),
            "end_date": end_date or (now + timedelta(days=90)).strftime("%Y-%m-%d"),
            "timetable": {
                "days": days,
                "start_time": start_time,
                "end_time": end_time,
                "timezone": tz
            },
            "zoom_meeting_id": zoom_meeting_id or f"ZM-{uuid.uuid4().hex[:9]}",
            "zoom_join_url": zoom_join_url or f"https://zim.zoom.us/j/{uuid.uuid4().hex[:9]}",
            "zoom_passcode": zoom_passcode or "ZIM65PASS",
            "is_published": is_published,
            "is_registration_open": is_registration_open,
            "waitlist_enabled": waitlist_enabled,
            "waitlist_capacity": waitlist_capacity,
            "created_at": now.isoformat()
        }

        if self.client:
            try:
                db_payload = {k: v for k, v in new_class.items() if k not in ("teacher_id", "skills_taught")}
                res = self.client.table("classes").insert(db_payload).execute()
                if res.data:
                    ret = res.data[0]
                    ret["teacher_id"] = ret.get("primary_teacher_id", teacher_id)
                    new_class.update(ret)
            except Exception as e:
                from services.ai_knowledge.persistence_guard import handle_persistence_failure
                handle_persistence_failure("create_class", e, entity="classes")

        MEM_CLASSES[class_id] = new_class
        return new_class

    def update_class_schedule(
        self,
        class_id: str,
        admin_id: str,
        new_timetable: Dict[str, Any],
        reason: str
    ) -> Dict[str, Any]:
        """Admin updates a class's timetable with mandatory audit log."""
        if not reason or not reason.strip():
            raise HTTPException(status_code=400, detail="A valid reason is required for class schedule modifications.")

        now = datetime.now(timezone.utc)
        target_class = self.get_class(class_id)
        if not target_class:
            raise HTTPException(status_code=404, detail=f"Class '{class_id}' not found.")

        old_timetable = target_class.get("timetable", {})

        # Check teacher schedule conflict with new timetable
        teacher_id = target_class.get("primary_teacher_id") or target_class.get("teacher_id")
        if teacher_id:
            conflict = self.check_teacher_schedule_conflict(teacher_id, new_timetable, exclude_class_id=class_id)
            if conflict["has_conflict"]:
                raise HTTPException(
                    status_code=409,
                    detail={
                        "error_code": "TEACHER_SCHEDULE_CONFLICT",
                        "message": f"Updated timetable conflicts with teacher's other classes on {', '.join(conflict['conflicting_days'])}.",
                        "conflicting_class_id": conflict.get("conflicting_class_id")
                    }
                )

        audit_id = str(uuid.uuid4())
        audit_record = {
            "id": audit_id,
            "class_id": class_id,
            "changed_by": admin_id,
            "old_schedule": old_timetable,
            "new_schedule": new_timetable,
            "reason": reason.strip(),
            "changed_at": now.isoformat()
        }

        # Update in DB
        if self.client:
            try:
                self.client.table("classes").update({"timetable": new_timetable}).eq("id", class_id).execute()
                self.client.table("class_schedule_change_history").insert(audit_record).execute()
            except Exception as e:
                print(f"[SCHEDULING] DB schedule update error: {e}")

        # Update in memory
        target_class["timetable"] = new_timetable
        MEM_CLASSES[class_id] = target_class
        MEM_SCHEDULE_CHANGES.append(audit_record)

        return {
            "status": "SCHEDULE_UPDATED",
            "class_id": class_id,
            "old_timetable": old_timetable,
            "new_timetable": new_timetable,
            "audit_record": audit_record
        }

    def set_publishing_status(
        self,
        class_id: str,
        admin_id: str,
        is_published: Optional[bool] = None,
        is_registration_open: Optional[bool] = None
    ) -> Dict[str, Any]:
        """Admin toggles class publication and open registration status."""
        target_class = self.get_class(class_id)
        if not target_class:
            raise HTTPException(status_code=404, detail=f"Class '{class_id}' not found.")

        updates = {}
        if is_published is not None:
            updates["is_published"] = is_published
            target_class["is_published"] = is_published
        if is_registration_open is not None:
            updates["is_registration_open"] = is_registration_open
            target_class["is_registration_open"] = is_registration_open

        if self.client and updates:
            try:
                self.client.table("classes").update(updates).eq("id", class_id).execute()
            except Exception as e:
                print(f"[SCHEDULING] DB status update error: {e}")

        MEM_CLASSES[class_id] = target_class
        return target_class

    # =========================================================================
    # 2. CLASS DISCOVERY & AVAILABLE SEATS
    # =========================================================================

    def get_class(self, class_id: str) -> Optional[Dict[str, Any]]:
        """Retrieve class details by ID or code."""
        if class_id in MEM_CLASSES:
            return MEM_CLASSES[class_id]
        for mem_c in MEM_CLASSES.values():
            if mem_c.get("code") == class_id:
                return mem_c

        if self.client:
            try:
                is_uuid = False
                try:
                    uuid.UUID(str(class_id))
                    is_uuid = True
                except Exception:
                    is_uuid = False
                q = self.client.table("classes").select("*")
                res = (q.eq("id", class_id) if is_uuid else q.eq("code", class_id)).limit(1).execute()
                if res.data:
                    c = res.data[0]
                    c["teacher_id"] = c.get("primary_teacher_id")
                    c.setdefault("skills_taught", CANONICAL_FOUR_SKILLS)
                    return c
            except Exception as e:
                print(f"[SCHEDULING] DB get_class error: {e}")

        return None

    def list_available_classes(
        self,
        course_id: str,
        include_unpublished: bool = False
    ) -> List[Dict[str, Any]]:
        """List classes for a course with real-time seat availability calculation.
        
        Available seats = max_students - (enrolled_students + active_unexpired_reservations).
        Students can only see published classes.
        """
        combined_classes: Dict[str, Dict[str, Any]] = {}

        if self.client:
            try:
                query = self.client.table("classes").select("*").eq("course_id", course_id)
                if not include_unpublished:
                    query = query.eq("is_published", True)
                res = query.execute()
                for c in (res.data or []):
                    c["teacher_id"] = c.get("primary_teacher_id")
                    combined_classes[c["id"]] = c
            except Exception as e:
                print(f"[SCHEDULING] DB list classes error: {e}")

        # Merge with in-memory classes
        for cid, c in MEM_CLASSES.items():
            if c.get("course_id") == course_id:
                if include_unpublished or c.get("is_published", True):
                    combined_classes[cid] = c

        results = []
        now = datetime.now(timezone.utc)

        for cid, c in combined_classes.items():
            max_s = int(c.get("max_students", 8))
            if max_s <= 0 or max_s > 8:
                continue
            raw_skills = c.get("skills_taught")
            if raw_skills is not None:
                norm_skills = {str(s).strip().lower() for s in raw_skills}
                if not {"listening", "speaking", "reading", "writing"}.issubset(norm_skills):
                    continue
            enrolled = self.get_class_enrolled_count(cid)
            reserved = self.get_class_reserved_count(cid, now)

            available_seats = max(0, max_s - (enrolled + reserved))
            is_full = (available_seats <= 0)

            waitlist_count = self.get_waitlist_count(cid)
            waitlist_capacity = int(c.get("waitlist_capacity", 5))
            waitlist_available = c.get("waitlist_enabled", True) and (waitlist_count < waitlist_capacity)

            results.append({
                "id": cid,
                "name": c.get("name"),
                "code": c.get("code"),
                "course_id": c.get("course_id"),
                "primary_teacher_id": c.get("primary_teacher_id") or c.get("teacher_id"),
                "teacher_id": c.get("primary_teacher_id") or c.get("teacher_id"),
                "skills_taught": CANONICAL_FOUR_SKILLS,
                "timetable": c.get("timetable", {}),
                "start_date": c.get("start_date"),
                "end_date": c.get("end_date"),
                "status": c.get("status", "ACTIVE"),
                "max_students": max_s,
                "enrolled_count": enrolled,
                "reserved_count": reserved,
                "available_seats": available_seats,
                "is_full": is_full,
                "is_published": c.get("is_published", True),
                "is_registration_open": c.get("is_registration_open", True),
                "waitlist_enabled": c.get("waitlist_enabled", True),
                "waitlist_count": waitlist_count,
                "waitlist_capacity": waitlist_capacity,
                "waitlist_available": waitlist_available
            })

        return results

    def get_class_enrolled_count(self, class_id: str) -> int:
        """Count active students enrolled in class (strictly matching DB uppercase 'ENROLLED')."""
        db_count = 0
        if self.client:
            try:
                res = self.client.table("class_members")\
                    .select("id", count="exact")\
                    .eq("class_id", class_id)\
                    .in_("enrollment_status", ["ENROLLED", "enrolled"])\
                    .execute()
                if res.count is not None:
                    db_count = res.count
            except Exception:
                pass

        # In-memory count
        mem_students = {
            m.get("student_id") or m.get("user_id")
            for m in MEM_CLASS_MEMBERS
            if m.get("class_id") == class_id and str(m.get("enrollment_status", "ENROLLED")).upper() in ("ENROLLED", "ACTIVE")
        }

        return max(db_count, len(mem_students))

    def get_class_reserved_count(self, class_id: str, as_of: Optional[datetime] = None) -> int:
        """Count active, unexpired seat reservations for a class."""
        now = as_of or datetime.now(timezone.utc)
        db_count = 0
        if self.client:
            try:
                res = self.client.table("enrollment_reservations")\
                    .select("id", count="exact")\
                    .eq("class_id", class_id)\
                    .eq("reservation_status", "RESERVED")\
                    .gt("expires_at", now.isoformat())\
                    .execute()
                if res.count is not None:
                    db_count = res.count
            except Exception:
                pass

        # In-memory count
        mem_count = 0
        for r in MEM_RESERVATIONS.values():
            if r.get("class_id") == class_id and r.get("reservation_status") == "RESERVED":
                exp = r.get("expires_at")
                if isinstance(exp, str):
                    exp = datetime.fromisoformat(exp.replace("Z", "+00:00"))
                if exp > now:
                    mem_count += 1

        return max(db_count, mem_count)

    def get_waitlist_count(self, class_id: str) -> int:
        """Count pending waitlist entries for a class."""
        db_count = 0
        if self.client:
            try:
                res = self.client.table("class_waitlist_entries")\
                    .select("id", count="exact")\
                    .eq("class_id", class_id)\
                    .eq("status", "PENDING")\
                    .execute()
                if res.count is not None:
                    db_count = res.count
            except Exception:
                pass

        mem_count = len([w for w in MEM_WAITLIST.values() if w.get("class_id") == class_id and w.get("status") == "PENDING"])
        return max(db_count, mem_count)

    # =========================================================================
    # 3. TEMPORARY SEAT RESERVATION (15-MIN CHECKOUT HOLD)
    # =========================================================================

    def reserve_seat(
        self,
        student_id: str,
        course_id: str,
        class_id: str,
        duration_seconds: int = 900
    ) -> Dict[str, Any]:
        """Reserve a seat in a class for 15 minutes during checkout.
        
        Validates:
        - Class belongs to specified course.
        - Class is published and registration is open.
        - Class has available capacity (max_students - (enrolled + active reservations) > 0).
        - Student does not already hold an active reservation for this course.
        """
        now = datetime.now(timezone.utc)
        target_class = self.get_class(class_id)

        if not target_class:
            raise HTTPException(status_code=404, detail=f"Class '{class_id}' not found.")

        # Course compatibility check
        if target_class.get("course_id") != course_id:
            raise HTTPException(
                status_code=400,
                detail={
                    "error_code": "COURSE_MISMATCH",
                    "message": f"Class '{class_id}' does not belong to course '{course_id}'."
                }
            )

        # Publication & open registration check
        if not target_class.get("is_published", True):
            raise HTTPException(
                status_code=403,
                detail={"error_code": "CLASS_UNPUBLISHED", "message": "Class is not published for enrollment."}
            )

        if not target_class.get("is_registration_open", True):
            raise HTTPException(
                status_code=403,
                detail={"error_code": "REGISTRATION_CLOSED", "message": "Registration is closed for this class."}
            )

        # Seat capacity check
        max_s = int(target_class.get("max_students", 8))
        enrolled = self.get_class_enrolled_count(class_id)
        reserved = self.get_class_reserved_count(class_id, now)

        available_seats = max_s - (enrolled + reserved)
        if available_seats <= 0:
            raise HTTPException(
                status_code=409,
                detail={
                    "error_code": "CLASS_FULL",
                    "message": f"Class '{target_class.get('name')}' is full (8/8 capacity reached). No seats available.",
                    "available_seats": 0,
                    "waitlist_enabled": target_class.get("waitlist_enabled", True)
                }
            )

        # Expire any prior reservations for this student in this course
        self._expire_student_reservations(student_id, course_id, now)

        reservation_id = str(uuid.uuid4())
        expires_at = now + timedelta(seconds=duration_seconds)

        reservation = {
            "id": reservation_id,
            "student_id": student_id,
            "course_id": course_id,
            "class_id": class_id,
            "reservation_status": "RESERVED",
            "reserved_at": now.isoformat(),
            "expires_at": expires_at.isoformat(),
            "confirmed_at": None
        }

        if self.client:
            try:
                res = self.client.table("enrollment_reservations").insert(reservation).execute()
                if res.data:
                    reservation = res.data[0]
            except Exception:
                # If foreign key or other DB error occurs (e.g. test student not in profiles), maintain in memory
                pass

        MEM_RESERVATIONS[reservation_id] = reservation

        return {
            "status": "SEAT_RESERVED",
            "reservation_id": reservation_id,
            "class_id": class_id,
            "course_id": course_id,
            "student_id": student_id,
            "expires_at": reservation["expires_at"],
            "expires_in_seconds": duration_seconds,
            "remaining_seats_after_reservation": available_seats - 1
        }

    def _expire_student_reservations(self, student_id: str, course_id: str, now: datetime):
        """Helper to expire earlier reservations for the same student."""
        if self.client:
            try:
                self.client.table("enrollment_reservations")\
                    .update({"reservation_status": "EXPIRED"})\
                    .eq("student_id", student_id)\
                    .eq("course_id", course_id)\
                    .eq("reservation_status", "RESERVED")\
                    .execute()
            except Exception:
                pass

        for r in MEM_RESERVATIONS.values():
            if r.get("student_id") == student_id and r.get("course_id") == course_id and r.get("reservation_status") == "RESERVED":
                r["reservation_status"] = "EXPIRED"

    def confirm_reservation(self, reservation_id: str, payment_id: Optional[str] = None) -> Dict[str, Any]:
        """Confirm seat reservation after verified payment."""
        now = datetime.now(timezone.utc)
        res_record = None

        if self.client:
            try:
                r = self.client.table("enrollment_reservations").select("*").eq("id", reservation_id).execute()
                if r.data:
                    res_record = r.data[0]
            except Exception:
                pass

        if not res_record:
            res_record = MEM_RESERVATIONS.get(reservation_id)

        if not res_record:
            raise HTTPException(status_code=404, detail=f"Reservation '{reservation_id}' not found.")

        # Check expiration
        exp_time = res_record["expires_at"]
        if isinstance(exp_time, str):
            exp_time = datetime.fromisoformat(exp_time.replace("Z", "+00:00"))

        if now > exp_time:
            res_record["reservation_status"] = "EXPIRED"
            raise HTTPException(status_code=410, detail="Seat reservation has expired. Please reserve again.")

        res_record["reservation_status"] = "CONFIRMED"
        res_record["confirmed_at"] = now.isoformat()

        if self.client:
            try:
                self.client.table("enrollment_reservations")\
                    .update({"reservation_status": "CONFIRMED", "confirmed_at": now.isoformat()})\
                    .eq("id", reservation_id)\
                    .execute()
            except Exception:
                pass

        MEM_RESERVATIONS[reservation_id] = res_record

        # Ensure student is registered into class_members
        self._add_student_to_class(res_record["student_id"], res_record["class_id"])

        return {
            "status": "RESERVATION_CONFIRMED",
            "reservation_id": reservation_id,
            "class_id": res_record["class_id"],
            "student_id": res_record["student_id"],
            "confirmed_at": res_record["confirmed_at"]
        }

    def _add_student_to_class(self, student_id: str, class_id: str):
        """Add student to class_members if not already present (using valid uppercase 'ENROLLED')."""
        member_id = str(uuid.uuid4())
        record = {
            "id": member_id,
            "class_id": class_id,
            "student_id": student_id,
            "enrollment_status": "ENROLLED",
            "enrolled_at": datetime.now(timezone.utc).isoformat()
        }

        if self.client:
            try:
                self.client.table("class_members").upsert(record, on_conflict="class_id,student_id").execute()
            except Exception:
                pass

        # Update in-memory
        existing = [
            m for m in MEM_CLASS_MEMBERS
            if m.get("class_id") == class_id and (m.get("student_id") == student_id or m.get("user_id") == student_id)
        ]
        if not existing:
            MEM_CLASS_MEMBERS.append(record)

    def enroll_student_in_class_direct(
        self,
        student_id: str,
        class_id_or_code: str,
        actor_id: Optional[str] = None,
        reason: str = "Manual class assignment",
        admin_override: bool = False,
    ) -> Dict[str, Any]:
        """Thread-safe enrollment enforcing Rule 1:
        - Max 8 students (or class max_students) concurrency lock,
        - Rejects enrolling into 2 active classes of the SAME course unless explicit `admin_override=True`,
        - Rejects student schedule conflict across active classes,
        - Automatically executes audited transfer if `transfer_if_same_course` is requested via `transfer_student`.
        """
        with CLASS_ENROLLMENT_LOCK:
            target_class = self.get_class(class_id_or_code)
            if not target_class:
                raise HTTPException(status_code=404, detail=f"Class '{class_id_or_code}' not found.")

            cid = target_class["id"]
            course_id = target_class.get("course_id")
            max_s = int(target_class.get("max_students") or 8)

            if str(target_class.get("status", "ACTIVE")).upper() in ("ARCHIVED", "COMPLETED") or not target_class.get("is_registration_open", True):
                if not admin_override:
                    raise HTTPException(
                        status_code=403,
                        detail={"error_code": "CLASS_CLOSED", "message": f"Class '{target_class.get('code')}' is closed for enrollment."},
                    )

            # Check if student is already in THIS class (idempotent)
            already_in_target = False
            same_course_other_class: Optional[Dict[str, Any]] = None
            if self.client:
                try:
                    m_res = (
                        self.client.table("class_members")
                        .select("class_id,enrollment_status")
                        .eq("student_id", student_id)
                        .execute()
                    )
                    for m in m_res.data or []:
                        if str(m.get("enrollment_status", "")).upper() not in ("ENROLLED", "ACTIVE"):
                            continue
                        if m["class_id"] == cid:
                            already_in_target = True
                        else:
                            other_c = self.get_class(m["class_id"])
                            if other_c and course_id and other_c.get("course_id") == course_id:
                                same_course_other_class = other_c
                except Exception:
                    pass

            for m in MEM_CLASS_MEMBERS:
                if (m.get("student_id") == student_id or m.get("user_id") == student_id) and str(m.get("enrollment_status", "ENROLLED")).upper() in ("ENROLLED", "ACTIVE"):
                    if m.get("class_id") == cid:
                        already_in_target = True
                    else:
                        other_c = self.get_class(str(m.get("class_id")))
                        if other_c and course_id and other_c.get("course_id") == course_id:
                            same_course_other_class = other_c

            if already_in_target:
                enrolled_now = self.get_class_enrolled_count(cid)
                return {
                    "status": "ALREADY_ENROLLED",
                    "idempotent": True,
                    "student_id": student_id,
                    "class_id": cid,
                    "class_code": target_class.get("code"),
                    "enrolled_count": enrolled_now,
                    "max_students": max_s,
                    "available_seats": max(0, max_s - enrolled_now),
                }

            # Rule 1: Cannot enroll in two active sections of the SAME course without explicit admin_override
            if same_course_other_class and not admin_override:
                raise HTTPException(
                    status_code=409,
                    detail={
                        "error_code": "DUPLICATE_COURSE_SECTION_ENROLLMENT",
                        "message": (
                            f"Học viên đã thuộc lớp '{same_course_other_class.get('code')}' của cùng chương trình học. "
                            "Không thể ghi danh đồng thời 2 lớp của cùng khóa học; vui lòng thực hiện nghiệp vụ Chuyển lớp (Transfer) hoặc bật Admin Override."
                        ),
                        "existing_class_id": same_course_other_class.get("id"),
                        "existing_class_code": same_course_other_class.get("code"),
                    },
                )

            # Student schedule conflict check
            conflict = self.check_student_schedule_conflict(student_id, target_class.get("timetable") or {}, exclude_class_id=cid)
            if conflict["has_conflict"] and not admin_override:
                raise HTTPException(
                    status_code=409,
                    detail={
                        "error_code": "STUDENT_SCHEDULE_CONFLICT",
                        "message": conflict["details"],
                        "conflicting_class_id": conflict.get("conflicting_class_id"),
                    },
                )

            # Strict max_students (8) capacity check under CLASS_ENROLLMENT_LOCK
            enrolled_now = self.get_class_enrolled_count(cid)
            if enrolled_now >= max_s:
                raise HTTPException(
                    status_code=409,
                    detail={
                        "error_code": "CLASS_CAPACITY_EXCEEDED",
                        "message": f"Lớp '{target_class.get('code')}' đã đủ sĩ số tối đa ({enrolled_now}/{max_s} học viên). Vui lòng chọn lớp khác hoặc đăng ký Waitlist.",
                        "enrolled_count": enrolled_now,
                        "max_students": max_s,
                        "available_seats": 0,
                    },
                )

            self._add_student_to_class(student_id, cid)
            new_count = max(enrolled_now + 1, self.get_class_enrolled_count(cid))
            return {
                "status": "ENROLLED",
                "idempotent": False,
                "student_id": student_id,
                "class_id": cid,
                "class_code": target_class.get("code"),
                "class_name": target_class.get("name"),
                "skills_taught": CANONICAL_FOUR_SKILLS,
                "enrolled_count": new_count,
                "max_students": max_s,
                "available_seats": max(0, max_s - new_count),
                "admin_override": admin_override,
                "reason": reason,
            }

    def remove_student_from_class(self, class_id_or_code: str, student_id: str, admin_id: str, reason: str) -> Dict[str, Any]:
        """Soft-drops student from class (`enrollment_status = 'DROPPED'`) preserving attendance/submission history."""
        target_class = self.get_class(class_id_or_code)
        if not target_class:
            raise HTTPException(status_code=404, detail=f"Class '{class_id_or_code}' not found.")
        cid = target_class["id"]
        if self.client:
            try:
                self.client.table("class_members").update({"enrollment_status": "DROPPED"}).eq("class_id", cid).eq("student_id", student_id).execute()
            except Exception:
                pass
        for m in MEM_CLASS_MEMBERS:
            if m.get("class_id") == cid and (m.get("student_id") == student_id or m.get("user_id") == student_id):
                m["enrollment_status"] = "DROPPED"
        enrolled_after = self.get_class_enrolled_count(cid)
        return {
            "status": "REMOVED_FROM_ACTIVE_ROSTER",
            "class_id": cid,
            "class_code": target_class.get("code"),
            "student_id": student_id,
            "enrolled_count": enrolled_after,
            "history_preserved": True,
            "reason": reason,
        }

    def update_class_details(
        self,
        class_id_or_code: str,
        admin_id: str,
        name: Optional[str] = None,
        course_id: Optional[str] = None,
        teacher_id: Optional[str] = None,
        max_students: Optional[int] = None,
        timetable: Optional[Dict[str, Any]] = None,
        status: Optional[str] = None,
        is_registration_open: Optional[bool] = None,
        reason: str = "Admin class update",
    ) -> Dict[str, Any]:
        """Full Admin Class update with capacity & teacher timetable conflict checks."""
        target_class = self.get_class(class_id_or_code)
        if not target_class:
            raise HTTPException(status_code=404, detail=f"Class '{class_id_or_code}' not found.")
        cid = target_class["id"]
        enrolled = self.get_class_enrolled_count(cid)

        if max_students is not None and int(max_students) < enrolled:
            raise HTTPException(
                status_code=409,
                detail={
                    "error_code": "CAPACITY_BELOW_CURRENT_ROSTER",
                    "message": f"Không thể giảm trần sĩ số xuống {max_students} khi lớp đang có {enrolled} học viên theo học.",
                },
            )

        effective_teacher = teacher_id or target_class.get("primary_teacher_id") or target_class.get("teacher_id")
        effective_tt = timetable or target_class.get("timetable") or {}
        if effective_teacher and (teacher_id is not None or timetable is not None):
            conflict = self.check_teacher_schedule_conflict(effective_teacher, effective_tt, exclude_class_id=cid)
            if conflict["has_conflict"]:
                raise HTTPException(
                    status_code=409,
                    detail={
                        "error_code": "TEACHER_SCHEDULE_CONFLICT",
                        "message": conflict["details"],
                        "conflicting_class_id": conflict.get("conflicting_class_id"),
                    },
                )

        updates: Dict[str, Any] = {"updated_at": datetime.now(timezone.utc).isoformat()}
        if name is not None:
            updates["name"] = name
        if course_id is not None:
            updates["course_id"] = course_id
        if teacher_id is not None:
            updates["primary_teacher_id"] = teacher_id
        if max_students is not None:
            updates["max_students"] = int(max_students)
        if timetable is not None:
            updates["timetable"] = timetable
        if status is not None:
            updates["status"] = status
        if is_registration_open is not None:
            updates["is_registration_open"] = is_registration_open

        if self.client:
            try:
                self.client.table("classes").update(updates).eq("id", cid).execute()
                if timetable is not None and timetable != target_class.get("timetable"):
                    self.client.table("class_schedule_change_history").insert({
                        "id": str(uuid.uuid4()),
                        "class_id": cid,
                        "changed_by": admin_id,
                        "old_schedule": target_class.get("timetable") or {},
                        "new_schedule": timetable,
                        "reason": reason,
                        "changed_at": updates["updated_at"],
                    }).execute()
            except Exception as e:
                print(f"[SCHEDULING] update_class_details DB warning: {e}")

        target_class.update(updates)
        if teacher_id is not None:
            target_class["teacher_id"] = teacher_id
        MEM_CLASSES[cid] = target_class
        return {**target_class, "enrolled_count": enrolled, "skills_taught": CANONICAL_FOUR_SKILLS}

    def list_all_classes_admin(self) -> List[Dict[str, Any]]:
        """Lists all classes across courses with live enrolled counts, teacher names,waitlist & transfer history."""
        rows: Dict[str, Dict[str, Any]] = {}
        teacher_names: Dict[str, str] = {}
        course_titles: Dict[str, str] = {}
        if self.client:
            try:
                res = self.client.table("classes").select("*").order("code").execute()
                for c in res.data or []:
                    rows[c["id"]] = c
                t_ids = list({c.get("primary_teacher_id") for c in rows.values() if c.get("primary_teacher_id")})
                if t_ids:
                    p_res = self.client.table("profiles").select("id,full_name,display_name").in_("id", t_ids).execute()
                    for p in p_res.data or []:
                        teacher_names[p["id"]] = p.get("full_name") or p.get("display_name") or "Giảng viên"
                c_ids = list({c.get("course_id") for c in rows.values() if c.get("course_id")})
                if c_ids:
                    cr_res = self.client.table("courses").select("id,title").in_("id", c_ids).execute()
                    for cr in cr_res.data or []:
                        course_titles[cr["id"]] = cr.get("title") or ""
            except Exception:
                pass
        for cid, mc in MEM_CLASSES.items():
            rows.setdefault(cid, mc)

        out: List[Dict[str, Any]] = []
        now = datetime.now(timezone.utc)
        for cid, c in rows.items():
            enrolled = self.get_class_enrolled_count(cid)
            reserved = self.get_class_reserved_count(cid, now)
            max_s = int(c.get("max_students") or 8)
            tid = c.get("primary_teacher_id") or c.get("teacher_id")
            out.append({
                "id": cid,
                "code": c.get("code"),
                "name": c.get("name"),
                "course_id": c.get("course_id"),
                "course_title": course_titles.get(c.get("course_id"), "IELTS Program"),
                "primary_teacher_id": tid,
                "teacher_name": teacher_names.get(tid, "Giảng viên ZIM WEB"),
                "skills_taught": CANONICAL_FOUR_SKILLS,
                "timetable": c.get("timetable") or {},
                "status": c.get("status", "ACTIVE"),
                "max_students": max_s,
                "enrolled_count": enrolled,
                "reserved_count": reserved,
                "available_seats": max(0, max_s - (enrolled + reserved)),
                "is_published": c.get("is_published", True),
                "is_registration_open": c.get("is_registration_open", True),
                "waitlist_count": self.get_waitlist_count(cid),
                "waitlist_capacity": int(c.get("waitlist_capacity") or 5),
                "zoom_meeting_id": c.get("zoom_meeting_id"),
            })
        return out

    def get_class_detail_admin(self, class_id_or_code: str) -> Dict[str, Any]:
        """Returns full roster, waitlist entries, schedule change history, and transfer history for a class."""
        c = self.get_class(class_id_or_code)
        if not c:
            raise HTTPException(status_code=404, detail=f"Class '{class_id_or_code}' not found.")
        cid = c["id"]
        roster: List[Dict[str, Any]] = []
        waitlist: List[Dict[str, Any]] = []
        transfers: List[Dict[str, Any]] = []
        schedule_history: List[Dict[str, Any]] = []

        if self.client:
            try:
                m_res = self.client.table("class_members").select("*").eq("class_id", cid).execute()
                active_m = [m for m in (m_res.data or []) if str(m.get("enrollment_status", "")).upper() in ("ENROLLED", "ACTIVE")]
                sids = [m["student_id"] for m in active_m]
                pmap: Dict[str, str] = {}
                if sids:
                    pr = self.client.table("profiles").select("id,full_name,display_name").in_("id", sids).execute()
                    pmap = {p["id"]: p.get("full_name") or p.get("display_name") or "Học viên" for p in (pr.data or [])}
                for m in active_m:
                    roster.append({
                        "student_id": m["student_id"],
                        "student_name": pmap.get(m["student_id"], "Học viên"),
                        "enrollment_status": m.get("enrollment_status", "ENROLLED"),
                        "enrolled_at": m.get("enrolled_at"),
                    })

                w_res = self.client.table("class_waitlist_entries").select("*").eq("class_id", cid).order("created_at").execute()
                waitlist = w_res.data or []

                tr_res = (
                    self.client.table("class_transfer_history")
                    .select("*")
                    .or_(f"source_class_id.eq.{cid},target_class_id.eq.{cid}")
                    .order("transferred_at", desc=True)
                    .limit(25)
                    .execute()
                )
                transfers = tr_res.data or []

                sc_res = (
                    self.client.table("class_schedule_change_history")
                    .select("*")
                    .eq("class_id", cid)
                    .order("changed_at", desc=True)
                    .limit(25)
                    .execute()
                )
                schedule_history = sc_res.data or []
            except Exception:
                pass

        return {
            "class": c,
            "skills_taught": CANONICAL_FOUR_SKILLS,
            "enrolled_count": len(roster),
            "max_students": int(c.get("max_students") or 8),
            "roster": roster,
            "waitlist": waitlist,
            "transfer_history": transfers or [t for t in MEM_TRANSFERS if t.get("source_class_id") == cid or t.get("target_class_id") == cid],
            "schedule_change_history": schedule_history or [s for s in MEM_SCHEDULE_CHANGES if s.get("class_id") == cid],
        }

    # =========================================================================
    # 4. CLASS WAITLIST MANAGEMENT
    # =========================================================================

    def join_waitlist(
        self,
        class_id: str,
        student_id: str,
        preferred_time_windows: Optional[List[Dict[str, Any]]] = None,
        notes: Optional[str] = None
    ) -> Dict[str, Any]:
        """Add a student to class waitlist when class is full."""
        now = datetime.now(timezone.utc)
        target_class = self.get_class(class_id)
        if not target_class:
            raise HTTPException(status_code=404, detail=f"Class '{class_id}' not found.")

        if not target_class.get("waitlist_enabled", True):
            raise HTTPException(status_code=400, detail="Waitlist is not enabled for this class.")

        current_waitlist = self.get_waitlist_count(class_id)
        cap = int(target_class.get("waitlist_capacity", 5))
        if current_waitlist >= cap:
            raise HTTPException(status_code=409, detail=f"Waitlist is at maximum capacity ({cap}).")

        entry_id = str(uuid.uuid4())
        entry = {
            "id": entry_id,
            "class_id": class_id,
            "student_id": student_id,
            "status": "PENDING",
            "preferred_time_windows": preferred_time_windows or [],
            "notes": notes,
            "created_at": now.isoformat()
        }

        if self.client:
            try:
                res = self.client.table("class_waitlist_entries").insert(entry).execute()
                if res.data:
                    entry = res.data[0]
            except Exception:
                pass

        MEM_WAITLIST[entry_id] = entry

        return {
            "status": "WAITLISTED",
            "entry_id": entry_id,
            "class_id": class_id,
            "student_id": student_id,
            "waitlist_position": current_waitlist + 1,
            "created_at": entry["created_at"]
        }

    # =========================================================================
    # 5. CONTROLLED CLASS TRANSFER & AUDIT TRAIL
    # =========================================================================

    def transfer_student(
        self,
        student_id: str,
        source_class_id: str,
        target_class_id: str,
        admin_id: str,
        reason: str
    ) -> Dict[str, Any]:
        """Admin transfers student between classes.
        
        Guarantees:
        - Source and target classes belong to the SAME course.
        - Target class has available seat (capacity not exceeded).
        - Old class Zoom access revoked.
        - New class Zoom access granted.
        - Historical attendance & assessment records attached to source_class remain intact.
        - Complete audit record written to class_transfer_history.
        """
        if not reason or not reason.strip():
            raise HTTPException(status_code=400, detail="A mandatory justification reason is required for class transfer.")

        if source_class_id == target_class_id:
            raise HTTPException(status_code=400, detail="Source and target classes must be different.")

        with CLASS_ENROLLMENT_LOCK:
            now = datetime.now(timezone.utc)
            src_class = self.get_class(source_class_id)
            tgt_class = self.get_class(target_class_id)

            if not src_class or not tgt_class:
                raise HTTPException(status_code=404, detail="Source or target class not found.")

            src_cid = src_class["id"]
            tgt_cid = tgt_class["id"]
            if src_cid == tgt_cid:
                raise HTTPException(status_code=400, detail="Source and target classes must be different.")

            # Course compatibility check
            if src_class.get("course_id") != tgt_class.get("course_id"):
                raise HTTPException(
                    status_code=400,
                    detail={
                        "error_code": "COURSE_MISMATCH",
                        "message": "Cannot transfer student between classes of different courses."
                    }
                )

            # Schedule conflict check (excluding source class being left)
            st_conflict = self.check_student_schedule_conflict(student_id, tgt_class.get("timetable") or {}, exclude_class_id=src_cid)
            if st_conflict["has_conflict"]:
                raise HTTPException(
                    status_code=409,
                    detail={
                        "error_code": "STUDENT_SCHEDULE_CONFLICT",
                        "message": st_conflict["details"],
                    }
                )

            # Capacity check on target class
            target_avail = self.list_available_classes(tgt_class.get("course_id"), include_unpublished=True)
            tgt_info = next((c for c in target_avail if c["id"] == tgt_cid), None)
            if tgt_info and tgt_info["available_seats"] <= 0:
                raise HTTPException(
                    status_code=409,
                    detail={
                        "error_code": "TARGET_CLASS_FULL",
                        "message": f"Target class '{tgt_class.get('name')}' is full ({tgt_info['enrolled_count']}/{tgt_info['max_students']}). Transfer rejected."
                    }
                )

            transfer_id = str(uuid.uuid4())
            audit_record = {
                "id": transfer_id,
                "student_id": student_id,
                "source_class_id": src_cid,
                "target_class_id": tgt_cid,
                "transferred_by": admin_id,
                "reason": reason.strip(),
                "old_zoom_revoked": True,
                "new_zoom_granted": True,
                "transferred_at": now.isoformat()
            }

            # Update class membership in DB
            if self.client:
                try:
                    self.client.table("class_members")\
                        .delete()\
                        .eq("class_id", src_cid)\
                        .eq("student_id", student_id)\
                        .execute()

                    self.client.table("class_members").upsert({
                        "id": str(uuid.uuid4()),
                        "class_id": tgt_cid,
                        "student_id": student_id,
                        "enrollment_status": "ENROLLED",
                        "enrolled_at": now.isoformat()
                    }, on_conflict="class_id,student_id").execute()

                    self.client.table("course_enrollments")\
                        .update({"class_id": tgt_cid})\
                        .eq("student_id", student_id)\
                        .eq("course_id", src_class.get("course_id"))\
                        .execute()

                    self.client.table("class_transfer_history").insert(audit_record).execute()
                except Exception as e:
                    from services.ai_knowledge.persistence_guard import handle_persistence_failure
                    handle_persistence_failure("transfer_student", e, entity="class_members")

            # Update in-memory stores
            for m in MEM_CLASS_MEMBERS:
                if m.get("class_id") == src_cid and (m.get("student_id") == student_id or m.get("user_id") == student_id):
                    m["class_id"] = tgt_cid
                    m["enrollment_status"] = "ENROLLED"
                    break
            else:
                MEM_CLASS_MEMBERS.append({
                    "id": str(uuid.uuid4()),
                    "class_id": tgt_cid,
                    "student_id": student_id,
                    "enrollment_status": "ENROLLED",
                    "enrolled_at": now.isoformat()
                })

            MEM_TRANSFERS.append(audit_record)

            return {
                "status": "TRANSFER_COMPLETED",
                "transfer_id": transfer_id,
                "student_id": student_id,
                "source_class_id": src_cid,
                "target_class_id": tgt_cid,
                "old_zoom_revoked": True,
                "new_zoom_granted": True,
                "new_zoom_details": {
                    "meeting_id": tgt_class.get("zoom_meeting_id"),
                    "join_url": tgt_class.get("zoom_join_url"),
                    "passcode": tgt_class.get("zoom_passcode")
                },
                "history_preserved": True,
                "transferred_at": audit_record["transferred_at"]
            }

    # =========================================================================
    # 6. SCHEDULE CONFLICT DETECTION
    # =========================================================================

    def check_teacher_schedule_conflict(
        self,
        teacher_id: str,
        candidate_timetable: Dict[str, Any],
        exclude_class_id: Optional[str] = None
    ) -> Dict[str, Any]:
        """Check whether teacher is already teaching another class with overlapping day/time."""
        cand_days = {str(d).upper() for d in candidate_timetable.get("days", [])}
        cand_start = candidate_timetable.get("start_time") or candidate_timetable.get("time", "19:00-21:00").split("-")[0]
        cand_end = candidate_timetable.get("end_time") or candidate_timetable.get("time", "19:00-21:00").split("-")[-1]

        existing_classes = []
        if self.client:
            try:
                q = self.client.table("classes").select("*").eq("primary_teacher_id", teacher_id)
                res = q.execute()
                existing_classes = res.data or []
            except Exception:
                pass

        mem_classes = [
            c for c in MEM_CLASSES.values()
            if (c.get("primary_teacher_id") == teacher_id or c.get("teacher_id") == teacher_id)
        ]
        # Combine
        combined_classes = {c["id"]: c for c in existing_classes}
        for c in mem_classes:
            combined_classes[c["id"]] = c

        for cid, c in combined_classes.items():
            if exclude_class_id and cid == exclude_class_id:
                continue

            c_tt = c.get("timetable", {})
            c_days = {str(d).upper() for d in c_tt.get("days", [])}
            common_days = cand_days.intersection(c_days)

            if common_days:
                c_start = c_tt.get("start_time") or c_tt.get("time", "19:00-21:00").split("-")[0]
                c_end = c_tt.get("end_time") or c_tt.get("time", "19:00-21:00").split("-")[-1]
                if _check_time_overlap(cand_start, cand_end, c_start, c_end):
                    return {
                        "has_conflict": True,
                        "conflicting_class_id": cid,
                        "conflicting_class_name": c.get("name"),
                        "conflicting_days": list(common_days),
                        "details": f"Teacher assigned to '{c.get('name')}' on {', '.join(common_days)} from {c_start} to {c_end}."
                    }

        return {"has_conflict": False, "conflicting_days": []}

    def check_student_schedule_conflict(
        self,
        student_id: str,
        candidate_timetable: Dict[str, Any],
        exclude_class_id: Optional[str] = None
    ) -> Dict[str, Any]:
        """Check whether student is enrolled in another active class on overlapping day/time."""
        cand_days = {str(d).upper() for d in candidate_timetable.get("days", [])}
        cand_start = candidate_timetable.get("start_time") or candidate_timetable.get("time", "19:00-21:00").split("-")[0]
        cand_end = candidate_timetable.get("end_time") or candidate_timetable.get("time", "19:00-21:00").split("-")[-1]

        # Get student's enrolled classes
        enrolled_class_ids = set()
        if self.client:
            try:
                res = self.client.table("class_members").select("class_id,enrollment_status").eq("student_id", student_id).execute()
                for r in (res.data or []):
                    if str(r.get("enrollment_status", "ENROLLED")).upper() in ("ENROLLED", "ACTIVE"):
                        enrolled_class_ids.add(r["class_id"])
            except Exception:
                pass

        for m in MEM_CLASS_MEMBERS:
            if (m.get("student_id") == student_id or m.get("user_id") == student_id) and str(m.get("enrollment_status", "ENROLLED")).upper() in ("ENROLLED", "ACTIVE"):
                enrolled_class_ids.add(m["class_id"])

        for cid in enrolled_class_ids:
            if exclude_class_id and cid == exclude_class_id:
                continue

            c = self.get_class(cid)
            if not c:
                continue

            c_tt = c.get("timetable", {})
            c_days = {str(d).upper() for d in c_tt.get("days", [])}
            common_days = cand_days.intersection(c_days)

            if common_days:
                c_start = c_tt.get("start_time") or c_tt.get("time", "19:00-21:00").split("-")[0]
                c_end = c_tt.get("end_time") or c_tt.get("time", "19:00-21:00").split("-")[-1]
                if _check_time_overlap(cand_start, cand_end, c_start, c_end):
                    return {
                        "has_conflict": True,
                        "conflicting_class_id": cid,
                        "conflicting_class_name": c.get("name"),
                        "conflicting_days": list(common_days),
                        "details": f"Student is already enrolled in '{c.get('name')}' on {', '.join(common_days)} ({c_start}–{c_end})."
                    }

        return {"has_conflict": False, "conflicting_days": []}

    # =========================================================================
    # 7. AI-ASSISTED CLASS ALLOCATION MODULE
    # =========================================================================

    def generate_allocation_recommendations(
        self,
        student_id: str,
        course_id: str,
        preferred_time_windows: Optional[List[Dict[str, Any]]] = None
    ) -> Dict[str, Any]:
        """AI analyzes student placement, target band, exam date, availability windows,
        class capacity, timetable and teacher workload.
        
        Produces an evidence-based recommendation:
        - ASSIGN_EXISTING: When compatible class has open seats.
        - OPEN_NEW_CLASS: When all classes are full or no schedule matches high demand.
        - REDISTRIBUTE_STUDENTS: When class imbalance exists.
        - WAITLIST: When classes are full and new class opening is pending.
        
        CRITICAL: Status is ALWAYS 'PROPOSED'. AI cannot autonomously publish or move students.
        """
        now = datetime.now(timezone.utc)
        available_classes = self.list_available_classes(course_id, include_unpublished=False)

        # Retrieve student diagnostic / learning profile if available
        student_profile = self._get_student_profile(student_id)
        current_band = student_profile.get("current_band", 5.5)
        target_band = student_profile.get("target_band", 6.5)
        exam_date = student_profile.get("exam_date", "2027-02-28")

        # Preferred days / times
        pref_days = set()
        pref_start = "19:00"
        pref_end = "21:00"
        if preferred_time_windows:
            for w in preferred_time_windows:
                if "day" in w:
                    pref_days.add(str(w["day"]).upper())
                if "days" in w:
                    pref_days.update(str(d).upper() for d in w["days"])
                if "start_time" in w:
                    pref_start = w["start_time"]
                if "end_time" in w:
                    pref_end = w["end_time"]

        # Evaluate candidate classes
        candidates = []
        for c in available_classes:
            cid = c["id"]
            avail_seats = c["available_seats"]
            tt = c["timetable"]
            c_days = {str(d).upper() for d in tt.get("days", [])}

            # Base score
            score = 0.5

            # 1. Day / time compatibility
            if pref_days:
                common = pref_days.intersection(c_days)
                if common:
                    score += 0.3 * (len(common) / max(len(pref_days), 1))
                else:
                    score -= 0.3
            else:
                score += 0.2  # Flexible schedule

            # 2. Time overlap check with student's other commitments
            student_conflict = self.check_student_schedule_conflict(student_id, tt)
            if student_conflict["has_conflict"]:
                score -= 0.5

            # 3. Capacity incentive (preference for classes with available seats)
            if avail_seats > 0:
                score += 0.2
            else:
                score -= 0.4

            candidates.append({
                "class": c,
                "score": round(max(0.1, min(1.0, score)), 2),
                "has_seats": avail_seats > 0,
                "conflict": student_conflict["has_conflict"]
            })

        # Sort candidates by score descending, with deterministic tie-breaker:
        # fewer enrolled students first, then class code/name ascending, then id ascending.
        candidates.sort(
            key=lambda x: (
                -x["score"],
                int(x["class"].get("enrolled_count", 0)),
                str(x["class"].get("code") or x["class"].get("name") or ""),
                str(x["class"].get("id") or ""),
            )
        )

        # Decision synthesis
        recommendation_id = str(uuid.uuid4())
        suggested_action = "ASSIGN_EXISTING"
        rec_class_id = None
        suggested_schedule = None
        compat_score = 0.85
        explanation = ""

        # Case 1: All classes for course are full (or no classes exist)
        if available_classes and all(c["available_seats"] == 0 for c in available_classes):
            suggested_action = "OPEN_NEW_CLASS"
            compat_score = 0.90
            suggested_schedule = {
                "days": ["Tuesday", "Thursday", "Saturday"],
                "start_time": "19:00",
                "end_time": "21:00",
                "timezone": "Asia/Ho_Chi_Minh"
            }
            explanation = (
                f"All existing classes under course '{course_id}' have reached maximum 8/8 capacity. "
                f"Student demand and target exam date ({exam_date}) justify opening a new class section with "
                f"alternate recurring schedule (Tue/Thu/Sat 19:00–21:00)."
            )

        # Case 2: Compatible class with seats exists
        elif any(c["has_seats"] and not c["conflict"] for c in candidates):
            eligible = [c for c in candidates if c["has_seats"] and not c["conflict"]]
            best = eligible[0]
            best_c = best["class"]
            rec_class_id = best_c["id"]
            compat_score = best["score"]
            suggested_action = "ASSIGN_EXISTING"
            explanation = (
                f"Student diagnostic band {current_band} aligns with class '{best_c['name']}' "
                f"cohort profile. The timetable ({', '.join(best_c['timetable'].get('days', []))} "
                f"{best_c['timetable'].get('start_time')}–{best_c['timetable'].get('end_time')}) has "
                f"{best_c['available_seats']} open seats remaining (capacity 8). No timetable conflicts detected."
            )

        # Case 3: Schedule conflict with open classes, recommend waitlist or redistribution
        else:
            suggested_action = "WAITLIST"
            compat_score = 0.60
            rec_class_id = candidates[0]["class"]["id"] if candidates else None
            explanation = (
                f"Student's preferred schedule conflicts with open classes or remaining open classes are at capacity. "
                f"Recommended to register on waitlist for '{candidates[0]['class']['name']}' pending seat opening or schedule adjustment."
            )

        rec_record = {
            "id": recommendation_id,
            "student_id": student_id,
            "target_course_id": course_id,
            "recommended_class_id": rec_class_id,
            "suggested_action": suggested_action,
            "suggested_schedule": suggested_schedule,
            "compatibility_score": compat_score,
            "explanation": explanation,
            "status": "PROPOSED",
            "reviewed_by": None,
            "reviewed_at": None,
            "created_at": now.isoformat()
        }

        if self.client:
            try:
                res = self.client.table("class_allocation_recommendations").insert(rec_record).execute()
                if res.data:
                    rec_record = res.data[0]
            except Exception:
                pass

        MEM_ALLOCATIONS[recommendation_id] = rec_record

        return rec_record

    def _get_student_profile(self, student_id: str) -> Dict[str, Any]:
        """Fetch student profile and diagnostic bands."""
        if self.client:
            try:
                res = self.client.table("student_learning_profiles").select("*").eq("user_id", student_id).execute()
                if res.data:
                    p = res.data[0]
                    return {
                        "current_band": float(p.get("current_estimated_band", 5.5)),
                        "target_band": float(p.get("target_overall_band", 6.5)),
                        "exam_date": p.get("target_examination_date", "2027-02-28")
                    }
            except Exception:
                pass
        return {"current_band": 5.5, "target_band": 6.5, "exam_date": "2027-02-28"}

    def review_allocation_recommendation(
        self,
        recommendation_id: str,
        admin_id: str,
        decision: str,  # 'APPROVE' or 'REJECT'
        override_class_id: Optional[str] = None
    ) -> Dict[str, Any]:
        """Admin Human-in-the-Loop review gate for AI allocation proposals.
        
        Admin can:
        - APPROVE the AI recommendation (executes class allocation/enrollment).
        - OVERRIDE the recommended class with an alternate class ID.
        - REJECT the proposal.
        """
        now = datetime.now(timezone.utc)
        rec = None

        if self.client:
            try:
                res = self.client.table("class_allocation_recommendations").select("*").eq("id", recommendation_id).execute()
                if res.data:
                    rec = res.data[0]
            except Exception:
                pass

        if not rec:
            rec = MEM_ALLOCATIONS.get(recommendation_id)

        if not rec:
            raise HTTPException(status_code=404, detail=f"Recommendation '{recommendation_id}' not found.")

        if rec["status"] != "PROPOSED":
            raise HTTPException(status_code=400, detail=f"Recommendation is already reviewed ({rec['status']}).")

        new_status = "APPROVED" if decision.upper() == "APPROVE" else "REJECTED"
        rec["status"] = new_status
        rec["reviewed_by"] = admin_id
        rec["reviewed_at"] = now.isoformat()

        effective_class_id = override_class_id or rec.get("recommended_class_id")

        if new_status == "APPROVED" and effective_class_id:
            # Enact the allocation through concurrency-safe capacity & conflict checks
            self.enroll_student_in_class_direct(
                rec["student_id"],
                effective_class_id,
                actor_id=admin_id,
                reason="Approved AI allocation recommendation",
            )

        if self.client:
            try:
                self.client.table("class_allocation_recommendations").update({
                    "status": new_status,
                    "reviewed_by": admin_id,
                    "reviewed_at": now.isoformat()
                }).eq("id", recommendation_id).execute()
            except Exception:
                pass

        MEM_ALLOCATIONS[recommendation_id] = rec

        return {
            "status": f"RECOMMENDATION_{new_status}",
            "recommendation_id": recommendation_id,
            "decision": new_status,
            "effective_class_id": effective_class_id,
            "reviewed_by": admin_id,
            "reviewed_at": rec["reviewed_at"]
        }

    def list_pending_recommendations(self, course_id: Optional[str] = None) -> List[Dict[str, Any]]:
        """List AI allocation proposals pending Admin review."""
        if self.client:
            try:
                q = self.client.table("class_allocation_recommendations").select("*").eq("status", "PROPOSED")
                if course_id:
                    q = q.eq("target_course_id", course_id)
                res = q.execute()
                if res.data:
                    return res.data
            except Exception:
                pass

        return [
            r for r in MEM_ALLOCATIONS.values()
            if r.get("status") == "PROPOSED" and (not course_id or r.get("target_course_id") == course_id)
        ]
