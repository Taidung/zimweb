"""Server-side Permission Enforcement, Ownership Isolation & Audit Telemetry for ZIM WEB Multi-Agent Core.

Implements Section 6 of Mission 112:
- Enforces Guest / Student / Teacher / Admin role scope on every agent and skill execution.
- Enforces entity-level ownership (Student -> self only; Teacher -> assigned classes & enrolled students only).
- Blocks client-side role spoofing, cross-student data reads, unassigned class access, and autonomous high-impact mutations.
- Redacts secret environment values and records audit telemetry on sensitive calls & all permission denials.
"""

from __future__ import annotations

import os
import re
from dataclasses import dataclass, field
from datetime import datetime, timezone
from typing import Any, Dict, List, Optional, Set

try:
    from .models import UserProfile
    from .business_operations_service import business_ops_service
    from . import learning_service
except ImportError:
    from models import UserProfile
    from business_operations_service import business_ops_service
    import learning_service


VALID_ROLES = ("guest", "student", "teacher", "admin")

ROLE_PRIORITY = {
    "admin": 4,
    "teacher": 3,
    "student": 2,
    "guest": 1,
}

AGENT_ROLE_MATRIX: Dict[str, Set[str]] = {
    "admission_agent": {"guest", "student", "teacher", "admin"},
    "ielts_tutor_agent": {"guest", "student", "teacher", "admin"},
    "learning_coach_agent": {"student", "teacher", "admin"},
    "teacher_assistant_agent": {"teacher", "admin"},
    "assessment_agent": {"guest", "student", "teacher", "admin"},
    "admin_assistant_agent": {"admin"},
}

DOMAIN_ROLE_MATRIX: Dict[str, Set[str]] = {
    "PRODUCT_AND_ADMISSION": {"guest", "student", "teacher", "admin"},
    "IELTS_ACADEMIC": {"guest", "student", "teacher", "admin"},
    "STUDENT_LEARNING": {"student", "teacher", "admin"},
    "TEACHER_PEDAGOGY": {"teacher", "admin"},
    "OPERATIONAL_ADMIN": {"admin"},
}

SENSITIVE_SKILLS: Set[str] = {
    "get_student_progress",
    "analyze_skill_weaknesses",
    "recommend_next_lesson",
    "create_study_plan",
    "get_assigned_class_context",
    "get_assigned_student_progress",
    "draft_teacher_feedback",
    "prepare_lesson_activity",
    "evaluate_assessment_submission",
    "explain_assessment_result",
    "get_authorized_operational_metrics",
    "get_audit_summary",
    "identify_data_quality_issues",
}

SECURITY_AUDIT_EVENTS: List[Dict[str, Any]] = []


class AgentPermissionError(Exception):
    """Raised when an agent, skill, or data entity request violates RBAC or ownership rules."""

    def __init__(self, code: str, message: str, required_roles: Optional[List[str]] = None):
        super().__init__(message)
        self.code = code
        self.message = message
        self.required_roles = required_roles or []


@dataclass(frozen=True)
class CallerIdentity:
    """Verified server-side caller identity. Never constructed from untrusted body fields."""

    user_id: Optional[str]
    primary_role: str
    roles: List[str] = field(default_factory=list)
    full_name: str = "Guest Visitor"
    email: Optional[str] = None
    auth_token: Optional[str] = None
    is_authenticated: bool = False

    @classmethod
    def from_user_profile(cls, user: Optional[UserProfile]) -> "CallerIdentity":
        if user is None or not getattr(user, "id", None):
            return cls(
                user_id=None,
                primary_role="guest",
                roles=["guest"],
                full_name="Guest Visitor",
                is_authenticated=False,
            )
        norm_roles = [str(r).strip().lower() for r in (user.roles or ["student"]) if str(r).strip()]
        if not norm_roles:
            norm_roles = ["student"]
        valid = [r for r in norm_roles if r in ROLE_PRIORITY]
        if not valid:
            valid = ["student"]
        primary = max(valid, key=lambda r: ROLE_PRIORITY[r])
        return cls(
            user_id=str(user.id),
            primary_role=primary,
            roles=valid,
            full_name=user.full_name or "Authenticated User",
            email=user.email,
            auth_token=user.auth_token,
            is_authenticated=True,
        )


def redact_secrets(text: str) -> str:
    """Strips any accidental secret values or token patterns before returning or logging."""
    if not text:
        return text
    sanitized = str(text)
    for env_key in (
        "GEMINI_API_KEY",
        "SUPABASE_SECRET_KEY",
        "SUPABASE_SERVICE_ROLE_KEY",
        "DATABASE_URL",
        "JWT_SECRET",
    ):
        secret_val = os.getenv(env_key, "")
        if secret_val and len(secret_val) >= 8 and secret_val in sanitized:
            sanitized = sanitized.replace(secret_val, "[REDACTED_SECRET]")
    sanitized = re.sub(r"AIza[0-9A-Za-z\-_]{25,}", "[REDACTED_API_KEY]", sanitized)
    sanitized = re.sub(r"sb_secret_[0-9A-Za-z\-_]{16,}", "[REDACTED_SUPABASE_KEY]", sanitized)
    return sanitized


def record_agent_security_event(
    caller: CallerIdentity,
    action: str,
    target_entity: str,
    status: str,
    request_id: str,
    details: Optional[Dict[str, Any]] = None,
) -> Dict[str, Any]:
    """Records immutable audit trail in memory and via business_ops_service."""
    safe_details = dict(details or {})
    safe_details["caller_role"] = caller.primary_role
    safe_details["is_authenticated"] = caller.is_authenticated
    safe_details["status"] = status
    safe_details["request_id"] = request_id

    event = {
        "timestamp": datetime.now(timezone.utc).isoformat(),
        "user_id": caller.user_id or "guest",
        "caller_role": caller.primary_role,
        "action": action,
        "entity_type": "MULTI_AGENT_GOVERNANCE",
        "entity_id": target_entity,
        "status": status,
        "request_id": request_id,
        "details": safe_details,
    }
    SECURITY_AUDIT_EVENTS.append(event)
    if len(SECURITY_AUDIT_EVENTS) > 500:
        del SECURITY_AUDIT_EVENTS[: len(SECURITY_AUDIT_EVENTS) - 500]

    try:
        business_ops_service.record_audit_log(
            user_id=caller.user_id or "guest",
            action=action,
            entity_type="MULTI_AGENT_GOVERNANCE",
            entity_id=target_entity,
            details=safe_details,
        )
    except Exception:
        pass
    return event


def verify_agent_access(caller: CallerIdentity, agent_id: str, request_id: str) -> None:
    allowed = AGENT_ROLE_MATRIX.get(agent_id, set())
    if not allowed or not (set(caller.roles) & allowed):
        record_agent_security_event(
            caller=caller,
            action="AGENT_ACCESS_DENIED",
            target_entity=agent_id,
            status="PERMISSION_DENIED",
            request_id=request_id,
            details={"required_roles": sorted(allowed)},
        )
        raise AgentPermissionError(
            code="AGENT_PERMISSION_DENIED",
            message=f"Vai trò hiện tại ({caller.primary_role}) không được phép truy cập tác tử '{agent_id}'.",
            required_roles=sorted(allowed),
        )


def verify_domain_access(caller: CallerIdentity, domain: str, request_id: str) -> None:
    allowed = DOMAIN_ROLE_MATRIX.get(domain, set())
    if not allowed or not (set(caller.roles) & allowed):
        record_agent_security_event(
            caller=caller,
            action="KNOWLEDGE_DOMAIN_DENIED",
            target_entity=domain,
            status="PERMISSION_DENIED",
            request_id=request_id,
            details={"required_roles": sorted(allowed)},
        )
        raise AgentPermissionError(
            code="DOMAIN_PERMISSION_DENIED",
            message=f"Vai trò hiện tại ({caller.primary_role}) không có quyền truy cập miền dữ liệu '{domain}'.",
            required_roles=sorted(allowed),
        )


def verify_skill_access(
    caller: CallerIdentity,
    skill_name: str,
    required_roles: Set[str],
    request_id: str,
) -> None:
    if not (set(caller.roles) & required_roles):
        record_agent_security_event(
            caller=caller,
            action="SKILL_EXECUTION_DENIED",
            target_entity=skill_name,
            status="PERMISSION_DENIED",
            request_id=request_id,
            details={"required_roles": sorted(required_roles)},
        )
        raise AgentPermissionError(
            code="SKILL_PERMISSION_DENIED",
            message=f"Kỹ năng '{skill_name}' yêu cầu quyền truy cập hợp lệ ({', '.join(sorted(required_roles))}).",
            required_roles=sorted(required_roles),
        )
    if skill_name in SENSITIVE_SKILLS:
        record_agent_security_event(
            caller=caller,
            action="SENSITIVE_SKILL_INVOKED",
            target_entity=skill_name,
            status="AUTHORIZED",
            request_id=request_id,
        )


def _teacher_assigned_class_ids(teacher_id: str) -> Set[str]:
    assigned: Set[str] = set()
    for cid, cls_obj in learning_service.CLASSES.items():
        if cls_obj.get("primary_teacher_id") == teacher_id:
            assigned.add(cid)
            assigned.add(cid.upper())
            if cls_obj.get("code"):
                assigned.add(str(cls_obj["code"]))
                assigned.add(str(cls_obj["code"]).upper())

    try:
        try:
            from .hybrid_platform_service import MEM_CLASSES
        except ImportError:
            from hybrid_platform_service import MEM_CLASSES
        for cid, cls_obj in MEM_CLASSES.items():
            if str(cls_obj.get("primary_teacher_id") or "") == teacher_id:
                assigned.add(str(cid))
                assigned.add(str(cid).upper())
                if cls_obj.get("code"):
                    assigned.add(str(cls_obj["code"]))
                    assigned.add(str(cls_obj["code"]).upper())
    except Exception:
        pass

    if business_ops_service.client and learning_service.is_valid_uuid(teacher_id):
        try:
            res = (
                business_ops_service.client.table("classes")
                .select("id,code,primary_teacher_id")
                .eq("primary_teacher_id", teacher_id)
                .execute()
            )
            for row in res.data or []:
                assigned.add(str(row["id"]))
                if row.get("code"):
                    assigned.add(str(row["code"]))
                    assigned.add(str(row["code"]).upper())
            ct_res = (
                business_ops_service.client.table("class_teachers")
                .select("class_id,classes(code)")
                .eq("teacher_id", teacher_id)
                .execute()
            )
            for row in ct_res.data or []:
                if row.get("class_id"):
                    assigned.add(str(row["class_id"]))
                cls_nested = row.get("classes")
                if isinstance(cls_nested, dict) and cls_nested.get("code"):
                    assigned.add(str(cls_nested["code"]))
                    assigned.add(str(cls_nested["code"]).upper())
        except Exception:
            pass
    return assigned


def _teacher_assigned_student_ids(teacher_id: str) -> Set[str]:
    students: Set[str] = set()
    for cls_obj in learning_service.CLASSES.values():
        if cls_obj.get("primary_teacher_id") == teacher_id:
            for sid in cls_obj.get("enrolled_student_ids", []):
                students.add(str(sid))

    try:
        try:
            from .hybrid_platform_service import MEM_CLASSES, MEM_ENROLLMENTS
        except ImportError:
            from hybrid_platform_service import MEM_CLASSES, MEM_ENROLLMENTS
        mem_class_ids: Set[str] = set()
        for cid, cls_obj in MEM_CLASSES.items():
            if str(cls_obj.get("primary_teacher_id") or "") == teacher_id:
                mem_class_ids.add(str(cid))
                for sid in cls_obj.get("enrolled_student_ids", []):
                    students.add(str(sid))
        if mem_class_ids:
            for enr in MEM_ENROLLMENTS.values():
                if (
                    str(enr.get("class_id") or "") in mem_class_ids
                    and str(enr.get("status", "ACTIVE")).upper() in ("ACTIVE", "ENROLLED")
                    and enr.get("student_id")
                ):
                    students.add(str(enr["student_id"]))
    except Exception:
        pass

    if business_ops_service.client and learning_service.is_valid_uuid(teacher_id):
        try:
            cls_ids = [
                cid
                for cid in _teacher_assigned_class_ids(teacher_id)
                if learning_service.is_valid_uuid(cid)
            ]
            if cls_ids:
                m_res = (
                    business_ops_service.client.table("class_members")
                    .select("student_id,class_id")
                    .in_("class_id", cls_ids)
                    .execute()
                )
                for row in m_res.data or []:
                    if row.get("student_id"):
                        students.add(str(row["student_id"]))
        except Exception:
            pass
    return students


def enforce_student_record_ownership(
    caller: CallerIdentity,
    target_student_id: Optional[str],
    request_id: str,
) -> str:
    """Resolves and enforces target student_id:
    - Guest -> always denied.
    - Student -> may ONLY access their own user_id.
    - Teacher -> may ONLY access students enrolled in their assigned classes.
    - Admin -> may access specified student_id for read-only support diagnostics.
    """
    if not caller.is_authenticated or "guest" == caller.primary_role:
        record_agent_security_event(
            caller=caller,
            action="STUDENT_DATA_ACCESS_DENIED_GUEST",
            target_entity=str(target_student_id or "self"),
            status="PERMISSION_DENIED",
            request_id=request_id,
        )
        raise AgentPermissionError(
            code="AUTH_REQUIRED_STUDENT_DATA",
            message="Vui lòng đăng nhập tài khoản Học viên để xem tiến độ học tập và dữ liệu cá nhân của bạn.",
            required_roles=["student", "teacher", "admin"],
        )

    resolved_id = str(target_student_id or caller.user_id).strip()

    if "admin" in caller.roles:
        return resolved_id

    if "teacher" in caller.roles:
        if resolved_id == caller.user_id:
            return resolved_id
        allowed_students = _teacher_assigned_student_ids(caller.user_id or "")
        if resolved_id not in allowed_students:
            record_agent_security_event(
                caller=caller,
                action="CROSS_CLASS_STUDENT_ACCESS_DENIED",
                target_entity=resolved_id,
                status="PERMISSION_DENIED",
                request_id=request_id,
            )
            raise AgentPermissionError(
                code="UNASSIGNED_STUDENT_ACCESS_DENIED",
                message="Giảng viên chỉ được phép tra cứu tiến độ của học viên thuộc lớp mình phụ trách.",
                required_roles=["teacher", "admin"],
            )
        return resolved_id

    # Student role: strict self-ownership
    if resolved_id != caller.user_id:
        record_agent_security_event(
            caller=caller,
            action="CROSS_STUDENT_ACCESS_DENIED",
            target_entity=resolved_id,
            status="PERMISSION_DENIED",
            request_id=request_id,
            details={"authenticated_student_id": caller.user_id, "requested_student_id": resolved_id},
        )
        raise AgentPermissionError(
            code="CROSS_STUDENT_ACCESS_DENIED",
            message="Truy cập bị từ chối: Học viên chỉ được phép xem dữ liệu học tập của chính mình.",
            required_roles=["student"],
        )
    return resolved_id


def enforce_teacher_class_ownership(
    caller: CallerIdentity,
    class_id_or_code: str,
    request_id: str,
) -> str:
    """Ensures Teacher can only inspect or prepare materials for their own assigned classes."""
    if not caller.is_authenticated:
        raise AgentPermissionError(
            code="AUTH_REQUIRED_TEACHER_CLASS",
            message="Vui lòng đăng nhập tài khoản Giảng viên.",
            required_roles=["teacher", "admin"],
        )
    if "admin" in caller.roles:
        return class_id_or_code
    if "teacher" not in caller.roles:
        record_agent_security_event(
            caller=caller,
            action="TEACHER_CLASS_ACCESS_DENIED_ROLE",
            target_entity=class_id_or_code,
            status="PERMISSION_DENIED",
            request_id=request_id,
        )
        raise AgentPermissionError(
            code="TEACHER_ROLE_REQUIRED",
            message="Chỉ Giảng viên phụ trách lớp mới có quyền truy cập ngữ cảnh lớp học.",
            required_roles=["teacher", "admin"],
        )

    allowed_classes = _teacher_assigned_class_ids(caller.user_id or "")
    norm_req = class_id_or_code.strip()
    if norm_req not in allowed_classes and norm_req.upper() not in allowed_classes:
        record_agent_security_event(
            caller=caller,
            action="UNASSIGNED_CLASS_ACCESS_DENIED",
            target_entity=class_id_or_code,
            status="PERMISSION_DENIED",
            request_id=request_id,
            details={"teacher_id": caller.user_id},
        )
        raise AgentPermissionError(
            code="UNASSIGNED_CLASS_ACCESS_DENIED",
            message=f"Truy cập bị từ chối: Bạn không được phân công phụ trách lớp '{class_id_or_code}'.",
            required_roles=["teacher", "admin"],
        )
    return class_id_or_code
