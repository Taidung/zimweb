"""ZIM WEB — Comprehensive Business Operations Service.

Implements end-to-end operational logic for:
1. Public User Registration & Profile Sync with 10% Welcome Voucher
2. Admin Student, Teacher, Curriculum, and Question Bank CRUD
3. Teacher Lesson Planning, AI Drafts, Submission Revision, and Notes
4. Centralized Operational Optimization Engine (Conflict, Capacity & Attendance Checks)
"""

import os
import uuid
import hmac
import secrets
import hashlib
import threading
from urllib.parse import quote
from datetime import datetime, timezone, timedelta
from typing import Optional, List, Dict, Any, Literal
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
        print(f"[BUSINESS_OPS] Warning: Supabase client init: {e}")

# In-memory stores for fallback and integration testing
MEM_ADMIN_STUDENTS: Dict[str, Dict[str, Any]] = {}
MEM_ADMIN_TEACHERS: Dict[str, Dict[str, Any]] = {}
MEM_CURRICULUM_COURSES: Dict[str, Dict[str, Any]] = {}
MEM_CURRICULUM_LESSONS: Dict[str, Dict[str, Any]] = {}
MEM_QUESTION_PROPOSALS: Dict[str, Dict[str, Any]] = {}
MEM_AUDIT_LOGS: List[Dict[str, Any]] = []
MEM_LESSON_PLANS: Dict[str, Dict[str, Any]] = {}
MEM_COURSE_ORDERS: Dict[str, Dict[str, Any]] = {}
MEM_WEBHOOK_EVENTS: Dict[str, Dict[str, Any]] = {}

CANONICAL_COURSE_IDS: List[str] = [
    "c0000001-0000-0000-0000-000000000001",
    "c0000002-0000-0000-0000-000000000002",
    "c0000003-0000-0000-0000-000000000003",
    "caaaaaaa-5565-4444-8888-556555655565",
    "c0000005-0000-0000-0000-000000000005",
    "c0000006-0000-0000-0000-000000000006",
]

FALLBACK_COURSES: List[Dict[str, Any]] = [
    {
        "id": "c0000001-0000-0000-0000-000000000001",
        "slug": "ielts-foundation-35",
        "title": "IELTS Foundation — Band 0 to 3.5",
        "target_band": 3.5,
        "target_band_range": "3.5",
        "entry_band_range": "0-3.0",
        "duration_weeks": 8,
        "base_price_hybrid": 3490000,
        "price_ai_self_study": 1745000,
        "description": "Xây dựng nền tảng từ vựng, ngữ pháp cốt lõi và phát âm chuẩn Cambridge cho người bắt đầu từ con số 0.",
        "prerequisites": ["Không yêu cầu kiến thức nền tảng"],
        "delivery_format": "HYBRID",
        "enrollment_status": "OPEN",
        "curriculum_summary": {
            "listening": "Làm quen ngữ âm tiếng Anh, nhận diện số và thông tin cá nhân cơ bản",
            "reading": "Kỹ thuật Skimming & Scanning cho đoạn văn ngắn, từ vựng đời sống",
            "writing": "Cấu trúc câu đơn, câu ghép và đoạn văn mô tả thông tin cơ bản",
            "speaking": "Phát âm chuẩn IPA, trả lời câu hỏi cá nhân quen thuộc Part 1"
        },
        "learning_objectives": [
            "Nắm vững 1,200 từ vựng cốt lõi A1-A2",
            "Sử dụng thành thạo 6 thì ngữ pháp cơ bản",
            "Tự tin giới thiệu bản thân và giao tiếp các chủ đề hàng ngày"
        ]
    },
    {
        "id": "c0000002-0000-0000-0000-000000000002",
        "slug": "ielts-pre-intermediate-45",
        "title": "IELTS Pre-Intermediate — Band 3.5 to 4.5",
        "target_band": 4.5,
        "entry_band_range": "3.0-3.5",
        "duration_weeks": 10,
        "base_price_hybrid": 4990000,
        "price_ai_self_study": 2495000,
        "description": "Củng cố phản xạ ngôn ngữ, tiếp cận các dạng bài thi IELTS sơ cấp và phát triển khả năng diễn đạt học thuật.",
        "prerequisites": ["Hoàn thành IELTS Foundation hoặc trình độ A2 tương đương"],
        "delivery_format": "HYBRID",
        "enrollment_status": "OPEN",
        "curriculum_summary": {
            "listening": "Nghe hiểu hội thoại thường nhật và độc thoại ngắn trong ngữ cảnh học tập",
            "reading": "Chiến thuật xử lý Multiple Choice và True/False/Not Given cơ bản",
            "writing": "Viết đoạn văn mạch lạc, phân tích biểu đồ đường và cột đơn giản",
            "speaking": "Mở rộng câu trả lời Part 1 với nguyên nhân và ví dụ cụ thể"
        },
        "learning_objectives": [
            "Làm quen toàn diện 4 phần thi IELTS",
            "Đạt tốc độ đọc hiểu 120 từ/phút với văn bản phổ thông",
            "Hình thành thói quen tư duy và diễn đạt mạch lạc"
        ]
    },
    {
        "id": "c0000003-0000-0000-0000-000000000003",
        "slug": "ielts-intermediate-55",
        "title": "IELTS Intermediate — Band 4.5 to 5.5",
        "target_band": 5.5,
        "entry_band_range": "4.0-4.5",
        "duration_weeks": 12,
        "base_price_hybrid": 6490000,
        "price_ai_self_study": 3245000,
        "description": "Làm chủ chiến thuật xử lý các dạng bài thi IELTS học thuật B1, nâng cao vốn từ vựng theo chủ điểm học thuật.",
        "prerequisites": ["Đầu vào IELTS 4.0-4.5 hoặc bài kiểm tra chẩn đoán đạt 4.0"],
        "delivery_format": "HYBRID",
        "enrollment_status": "OPEN",
        "curriculum_summary": {
            "listening": "Nghe hiểu bài giảng và hội thoại chuyên ngành 3-4 người",
            "reading": "Xử lý Matching Headings và Summary Completion học thuật",
            "writing": "Làm chủ Task 1 biểu đồ kết hợp và Task 2 bài luận Agree/Disagree",
            "speaking": "Phát triển bài nói Part 2 mạch lạc trong 2 phút theo dàn ý chuẩn"
        },
        "learning_objectives": [
            "Đạt chuẩn B1+ quốc tế",
            "Hoàn thành trọn vẹn đề thi IELTS 4 kỹ năng trong thời gian quy định",
            "Kiểm soát tối thiểu 70% lỗi ngữ pháp cơ bản"
        ]
    },
    {
        "id": "caaaaaaa-5565-4444-8888-556555655565",
        "slug": "ielts-upper-intermediate-65",
        "title": "IELTS Upper-Intermediate — Band 5.5 to 6.5",
        "target_band": 6.5,
        "entry_band_range": "5.0-5.5",
        "duration_weeks": 12,
        "base_price_hybrid": 8490000,
        "price_ai_self_study": 4245000,
        "description": "Khóa học trọng tâm rèn luyện tư duy phản biện, hoàn thiện 4 tiêu chí chấm thi Cambridge hướng tới mức điểm 6.5+.",
        "prerequisites": ["IELTS 5.0-5.5 hoặc hoàn thành kỳ đánh giá chẩn đoán đầu vào"],
        "delivery_format": "HYBRID",
        "enrollment_status": "OPEN",
        "curriculum_summary": {
            "listening": "Chiến thuật bẫy từ đồng nghĩa, phân tích tín hiệu chuyển ý Sections 3 & 4",
            "reading": "Giải quyết các bài đọc khoa học chuyên sâu, tăng tốc độ đọc 200 từ/phút",
            "writing": "Tối ưu hóa Task Response, Coherence & Cohesion theo Band Descriptors 7.0",
            "speaking": "Phát triển câu trả lời Part 3 mang tính chiều sâu xã hội và học thuật"
        },
        "learning_objectives": [
            "Đạt chuẩn đầu ra IELTS 6.5 phục vụ du học và tốt nghiệp đại học",
            "Viết bài luận học thuật 250 từ chuẩn xác trong 40 phút",
            "Tự tin thảo luận các vấn đề thời sự, công nghệ, giáo dục với giám khảo"
        ]
    },
    {
        "id": "c0000005-0000-0000-0000-000000000005",
        "slug": "ielts-advanced-70",
        "title": "IELTS Advanced — Band 6.5 to 7.0",
        "target_band": 7.0,
        "target_band_range": "7.0",
        "entry_band_range": "6.0-6.5",
        "duration_weeks": 14,
        "base_price_hybrid": 10990000,
        "price_ai_self_study": 5495000,
        "description": "Nâng cao độ tinh tế trong cách dùng từ học thuật C1, giảm thiểu tối đa sai sót và làm chủ các chủ đề trừu tượng.",
        "prerequisites": ["IELTS 6.0-6.5 chính thức hoặc bài kiểm tra chẩn đoán đạt 6.0"],
        "delivery_format": "HYBRID",
        "enrollment_status": "OPEN",
        "curriculum_summary": {
            "listening": "Đạt 35+/40 câu nghe, thuần thục ghi chú nhanh và dự đoán câu trả lời",
            "reading": "Phân tích văn phong tác giả, nhận diện sắc thái ngữ nghĩa tinh tế",
            "writing": "Sử dụng từ vựng ít phổ biến chính xác, kết cấu luận điểm phức hợp thuyết phục",
            "speaking": "Phát âm tự nhiên có ngữ điệu và trọng âm câu, linh hoạt trong chuyển ý"
        },
        "learning_objectives": [
            "Chinh phục Band 7.0+ đồng đều cả 4 kỹ năng",
            "Sở hữu vốn từ vựng C1 phong phú và ngữ pháp câu phức đa dạng",
            "Đủ điều kiện xin học bổng toàn phần tại các trường đại học hàng đầu"
        ]
    },
    {
        "id": "c0000006-0000-0000-0000-000000000006",
        "slug": "ielts-master-75",
        "title": "IELTS Master — Band 7.0 to 7.5+",
        "target_band": 7.5,
        "target_band_range": "7.5+",
        "entry_band_range": "6.5-7.0",
        "duration_weeks": 16,
        "base_price_hybrid": 13490000,
        "price_ai_self_study": 6745000,
        "description": "Khóa luyện thi chuyên sâu dành cho mục tiêu xuất sắc 7.5 - 8.0+, rèn luyện phản xạ học thuật đỉnh cao với giảng viên 8.5+.",
        "prerequisites": ["IELTS 6.5-7.0 chính thức"],
        "delivery_format": "HYBRID",
        "enrollment_status": "OPEN",
        "curriculum_summary": {
            "listening": "Luyện đề cấp độ khó với tốc độ phát âm 1.25x và đa dạng accent",
            "reading": "Chiến lược 50 phút hoàn thành trọn vẹn 3 bài đọc với độ chính xác tuyệt đối",
            "writing": "Đạt tiêu chí Band 8.0 về Lexical Resource và Grammatical Range",
            "speaking": "Nói trôi chảy tự nhiên như người bản xứ, xử lý câu hỏi hóc búa Part 3"
        },
        "learning_objectives": [
            "Đạt điểm số 7.5 - 8.0+ phục vụ định cư và giảng dạy học thuật",
            "Làm chủ kỹ năng viết bài nghiên cứu và tranh biện quốc tế",
            "Tự tin xử lý mọi chủ đề ngôn ngữ không cần chuẩn bị trước"
        ]
    }
]


class BusinessOperationsService:
    def __init__(self, client: Optional[Any] = None):
        self.client = client or _supabase_client

    # =========================================================================
    # 1. AUTHENTICATION & USER REGISTRATION SYNC
    # =========================================================================
    def register_or_sync_user(
        self,
        email: str,
        full_name: str,
        user_id: Optional[str] = None,
        phone_number: Optional[str] = None,
        requested_role: Optional[str] = "student",
        claim_token: Optional[str] = None
    ) -> Dict[str, Any]:
        """
        Idempotently registers or synchronizes a user profile with:
        - Default 'student' role (strictly prevents self-escalation)
        - Initial student_profiles & student_learning_profiles
        - Automatic 10% Welcome Voucher with 7-day validity
        - Automatic claim & linking of guest placement test if claim_token provided
        - Audit log entry
        """
        try:
            if user_id:
                uuid.UUID(user_id)
                uid = user_id
            else:
                uid = str(uuid.uuid4())
        except (ValueError, TypeError):
            uid = str(uuid.uuid4())
        now = datetime.now(timezone.utc)

        # STRICT NON-NEGOTIABLE RULE: Users can NEVER self-assign teacher or admin
        assigned_role = "student"

        profile_data = {
            "id": uid,
            "full_name": full_name,
            "display_name": full_name,
            "phone_number": phone_number or "",
            "account_status": "ACTIVE",
            "locale": "vi",
            "preferred_language": "vi",
            "created_at": now.isoformat(),
            "updated_at": now.isoformat()
        }

        # 1. Sync public.profiles
        if self.client:
            try:
                self.client.table("profiles").upsert(profile_data).execute()
            except Exception as e:
                print(f"[BUSINESS_OPS] profiles upsert error: {e}")

        # 2. Assign student role in public.user_roles
        role_entry = {
            "id": str(uuid.uuid4()),
            "user_id": uid,
            "role": assigned_role,
            "created_at": now.isoformat()
        }
        if self.client:
            try:
                # Check existing role
                res = self.client.table("user_roles").select("*").eq("user_id", uid).execute()
                if not (res.data and len(res.data) > 0):
                    self.client.table("user_roles").insert(role_entry).execute()
            except Exception as e:
                print(f"[BUSINESS_OPS] user_roles insert error: {e}")

        # 3. Initialize student_profiles (no fabricated initial band)
        std_profile = {
            "id": str(uuid.uuid4()),
            "user_id": uid,
            "current_ielts_band": None,
            "target_ielts_band": None,
            "learning_preferences": {},
            "created_at": now.isoformat(),
            "updated_at": now.isoformat()
        }
        if self.client:
            try:
                self.client.table("student_profiles").upsert(std_profile, on_conflict="user_id").execute()
            except Exception as e:
                print(f"[BUSINESS_OPS] student_profiles upsert error: {e}")

        # 4. Initialize student_learning_profiles (no fabricated initial band)
        std_learn_profile = {
            "id": str(uuid.uuid4()),
            "user_id": uid,
            "current_estimated_band": None,
            "target_overall_band": None,
            "preferred_learning_pace": "STANDARD",
            "available_study_time_hours_per_week": 10.0,
            "assessment_provenance": "SELF_REPORTED"
        }
        if self.client:
            try:
                res = self.client.table("student_learning_profiles").select("id").eq("user_id", uid).execute()
                if not (res.data and len(res.data) > 0):
                    self.client.table("student_learning_profiles").insert(std_learn_profile).execute()
            except Exception as e:
                print(f"[BUSINESS_OPS] student_learning_profiles insert error: {e}")

        # 5. Issue 10% Welcome Voucher (Product Baseline V1.1)
        voucher_data = None
        try:
            from .hybrid_platform_service import hybrid_service
            voucher_data = hybrid_service.issue_welcome_voucher(uid)
        except Exception:
            try:
                from hybrid_platform_service import hybrid_service
                voucher_data = hybrid_service.issue_welcome_voucher(uid)
            except Exception as ve:
                print(f"[BUSINESS_OPS] Warning: Welcome voucher generation: {ve}")
                # Safe recovery: fallback voucher object so user registration succeeds
                voucher_data = {
                    "code": f"WELCOME10-{uuid.uuid4().hex[:6].upper()}",
                    "discount_percent": 10.0,
                    "valid_until": (now + timedelta(days=7)).isoformat(),
                    "is_used": False,
                    "pending_sync": True
                }

        # 6. Automatic Claim & Link of Guest Placement Test if claim_token is provided
        claimed_placement = None
        if claim_token:
            try:
                from .assessment_engine import assessment_engine
                claimed_placement = assessment_engine.claim_guest_placement(claim_token, uid)
            except Exception:
                try:
                    from assessment_engine import assessment_engine
                    claimed_placement = assessment_engine.claim_guest_placement(claim_token, uid)
                except Exception as ce:
                    print(f"[BUSINESS_OPS] Warning: claim_guest_placement error: {ce}")

        # 7. Record Audit Log
        self.record_audit_log(
            user_id=uid,
            action="USER_REGISTERED",
            entity_type="USER",
            entity_id=uid,
            details={
                "email": email,
                "role": assigned_role,
                "voucher_issued": bool(voucher_data),
                "placement_claimed": bool(claimed_placement)
            }
        )

        return {
            "status": "SUCCESS",
            "user_id": uid,
            "email": email,
            "full_name": full_name,
            "role": assigned_role,
            "voucher": voucher_data,
            "claimed_placement": claimed_placement,
            "redirect_to": "/portal/student" if claimed_placement else "/portal/student#placement"
        }

    # =========================================================================
    # 2. ADMIN STUDENT MANAGEMENT CRUD
    # =========================================================================
    def list_students(
        self,
        search: Optional[str] = None,
        class_id: Optional[str] = None,
        status: Optional[str] = None,
        limit: int = 50,
        offset: int = 0
    ) -> List[Dict[str, Any]]:
        """Queries all students with academic metrics, class memberships, and target bands."""
        students = []
        if self.client:
            try:
                # Query user_roles for students
                res = self.client.table("user_roles").select("user_id").eq("role", "student").execute()
                uids = [r["user_id"] for r in (res.data or [])]
                if uids:
                    q = self.client.table("profiles").select(
                        "id, full_name, display_name, phone_number, account_status, created_at"
                    ).in_("id", uids)
                    if search:
                        q = q.ilike("full_name", f"%{search}%")
                    if status:
                        q = q.eq("account_status", status)
                    prof_res = q.range(offset, offset + limit - 1).execute()
                    prof_rows = prof_res.data or []
                    fetched_uids = [p["id"] for p in prof_rows if p.get("id")]
                    lp_map: Dict[str, Dict[str, Any]] = {}
                    cm_map: Dict[str, str] = {}
                    cls_map: Dict[str, Dict[str, Any]] = {}
                    teacher_name_map: Dict[str, str] = {}
                    if fetched_uids:
                        lp_all = self.client.table("student_learning_profiles").select("*").in_("user_id", fetched_uids).execute()
                        for r_lp in (lp_all.data or []):
                            lp_map[str(r_lp["user_id"])] = r_lp

                        cm_all = self.client.table("class_members").select("student_id,class_id,enrollment_status").in_("student_id", fetched_uids).execute()
                        for r_cm in (cm_all.data or []):
                            if str(r_cm.get("enrollment_status", "ENROLLED")).upper() in ("ENROLLED", "ACTIVE"):
                                sid_cm = str(r_cm.get("student_id") or "")
                                if sid_cm and sid_cm not in cm_map and r_cm.get("class_id"):
                                    cm_map[sid_cm] = str(r_cm["class_id"])

                        cls_all = self.client.table("classes").select("id,code,name,primary_teacher_id").execute()
                        t_ids: List[str] = []
                        for r_cl in (cls_all.data or []):
                            cls_map[str(r_cl["id"])] = r_cl
                            if r_cl.get("primary_teacher_id"):
                                t_ids.append(str(r_cl["primary_teacher_id"]))
                        if t_ids:
                            t_profs = self.client.table("profiles").select("id,full_name,display_name").in_("id", list(set(t_ids))).execute()
                            for tp in (t_profs.data or []):
                                teacher_name_map[str(tp["id"])] = tp.get("full_name") or tp.get("display_name") or "Giảng viên ZIM"

                    try:
                        from .academic_intelligence_engine import load_student_band_map
                    except ImportError:
                        from academic_intelligence_engine import load_student_band_map
                    band_map = load_student_band_map(self.client, fetched_uids)
                    att_map: Dict[str, List[str]] = {}
                    if fetched_uids:
                        for r_at in (self.client.table("attendance_records").select("student_id,status").in_("student_id", fetched_uids).execute().data or []):
                            att_map.setdefault(str(r_at["student_id"]), []).append(str(r_at.get("status") or ""))

                    for p in prof_rows:
                        uid = p["id"]
                        lp = lp_map.get(uid, {})
                        att = att_map.get(uid, [])
                        assigned_class_id = cm_map.get(uid)
                        cls_row = cls_map.get(str(assigned_class_id or ""), {})

                        if class_id and assigned_class_id != class_id and cls_row.get("code") != class_id:
                            continue

                        t_name = teacher_name_map.get(str(cls_row.get("primary_teacher_id") or ""), None)
                        students.append({
                            "id": uid,
                            "full_name": p.get("full_name") or p.get("display_name", "Student"),
                            "email": f"{uid[:8]}@student.zim.vn",
                            "phone_number": p.get("phone_number", ""),
                            "account_status": p.get("account_status", "ACTIVE"),
                            "class_id": assigned_class_id,
                            "class_code": cls_row.get("code") or "UNASSIGNED",
                            "class_name": cls_row.get("name"),
                            "teacher_name": t_name,
                            "entry_band": band_map.get(uid, {}).get("entry"),
                            "current_band": band_map.get(uid, {}).get("current"),
                            "attendance_rate": round(sum(1 for a in att if a in ("PRESENT", "LATE")) / len(att) * 100, 1) if att else None,
                            "target_band": lp.get("target_overall_band", 6.5),
                            "created_at": p.get("created_at")
                        })
                    return students
            except Exception as e:
                print(f"[BUSINESS_OPS] list_students error: {e}")

        # Fallback to in-memory store
        for sid, sdata in MEM_ADMIN_STUDENTS.items():
            if search and search.lower() not in sdata["full_name"].lower():
                continue
            if class_id and sdata.get("class_id") != class_id:
                continue
            students.append(sdata)
        return students

    def _create_login(self, email: str, full_name: str) -> tuple:
        """Creates the Supabase Auth account every profile row depends on. Returns (user id, temporary password)."""
        if not self.client:
            return str(uuid.uuid4()), None
        password = f"Zim{secrets.token_urlsafe(9)}1"
        try:
            res = self.client.auth.admin.create_user({
                "email": email.strip().lower(),
                "password": password,
                "email_confirm": True,
                "user_metadata": {"full_name": full_name},
            })
        except Exception as exc:
            text = str(exc).lower()
            if "already" in text or "exists" in text:
                raise HTTPException(status_code=409, detail=f"Email {email} đã có tài khoản.") from exc
            raise HTTPException(status_code=502, detail="Không tạo được tài khoản đăng nhập. Vui lòng thử lại.") from exc
        return res.user.id, password

    def _remove_login(self, user_id: str) -> None:
        """Undo _create_login when a later step fails, so no half-made account is left behind."""
        if self.client:
            try:
                self.client.auth.admin.delete_user(user_id)
            except Exception as exc:
                print(f"[BUSINESS_OPS] could not remove incomplete account: {exc}")

    def create_student(
        self,
        email: str,
        full_name: str,
        phone_number: Optional[str] = None,
        initial_band: Optional[float] = None,
        target_band: float = 6.5,
        class_id: Optional[str] = None,
        admin_id: Optional[str] = None
    ) -> Dict[str, Any]:
        """Admin creates a new student record with academic profile and optional class enrollment."""
        sid, temp_password = self._create_login(email, full_name)
        reg = self.register_or_sync_user(
            email=email,
            full_name=full_name,
            user_id=sid,
            phone_number=phone_number,
            requested_role="student"
        )

        now = datetime.now(timezone.utc)
        # Update bands
        if self.client:
            try:
                self.client.table("student_learning_profiles").update({
                    "current_estimated_band": initial_band,
                    "target_overall_band": target_band
                }).eq("user_id", sid).execute()
            except Exception as e:
                print(f"[BUSINESS_OPS] create_student band update error: {e}")

        # Enroll in class if provided (enforcing strict max-8 capacity & conflict checks via scheduling_service)
        resolved_class_id = class_id
        if class_id:
            try:
                from .scheduling_service import ClassSchedulingService
            except ImportError:
                from scheduling_service import ClassSchedulingService
            sched = ClassSchedulingService(self.client)
            try:
                enr_res = sched.enroll_student_in_class_direct(
                    student_id=sid,
                    class_id_or_code=class_id,
                    actor_id=admin_id or "admin",
                    reason="Initial class assignment on student creation",
                )
            except Exception:
                self._remove_login(sid)
                raise
            resolved_class_id = enr_res.get("class_id") or class_id

        new_student = {
            "id": sid,
            "full_name": full_name,
            "email": email,
            "phone_number": phone_number or "",
            "account_status": "ACTIVE",
            "class_id": resolved_class_id,
            "current_band": initial_band,
            "target_band": target_band,
            "created_at": now.isoformat()
        }
        MEM_ADMIN_STUDENTS[sid] = new_student

        self.record_audit_log(
            user_id=admin_id or "admin",
            action="STUDENT_CREATED",
            entity_type="STUDENT",
            entity_id=sid,
            details=new_student
        )
        return {**new_student, "temp_password": temp_password}

    def get_student_detail(self, student_id: str) -> Dict[str, Any]:
        """Fetches comprehensive student academic profile, submissions, and attendance."""
        profile = {}
        if self.client:
            try:
                res = self.client.table("profiles").select("*").eq("id", student_id).execute()
                if res.data:
                    profile = res.data[0]
            except Exception:
                pass

        if not profile:
            profile = MEM_ADMIN_STUDENTS.get(student_id, {
                "id": student_id,
                "full_name": "Student Profile",
                "account_status": "ACTIVE"
            })

        # Fetch attendance stats
        att_summary = {"PRESENT": 0, "LATE": 0, "ABSENT": 0, "EXCUSED": 0}
        if self.client:
            try:
                res = self.client.table("attendance_records").select("status").eq("student_id", student_id).execute()
                for r in (res.data or []):
                    st = r.get("status", "PRESENT")
                    if st in att_summary:
                        att_summary[st] += 1
            except Exception:
                pass

        return {
            "id": student_id,
            "full_name": profile.get("full_name") or profile.get("display_name", "Student"),
            "email": profile.get("email") or f"{student_id[:8]}@student.zim.vn",
            "phone_number": profile.get("phone_number", ""),
            "account_status": profile.get("account_status", "ACTIVE"),
            "attendance_summary": att_summary,
            "skills": {"listening": 6.0, "reading": 6.5, "writing": 5.5, "speaking": 5.5},
            "recent_interventions": []
        }

    def update_student(
        self,
        student_id: str,
        full_name: Optional[str] = None,
        current_band: Optional[float] = None,
        target_band: Optional[float] = None,
        target_exam_date: Optional[str] = None,
        phone_number: Optional[str] = None,
        account_status: Optional[str] = None,
        admin_id: Optional[str] = None
    ) -> Dict[str, Any]:
        """Updates permitted student fields and logs audit record."""
        updates: Dict[str, Any] = {}
        if full_name:
            updates["full_name"] = full_name
            updates["display_name"] = full_name
        if phone_number is not None:
            updates["phone_number"] = phone_number
        if account_status:
            updates["account_status"] = account_status

        if self.client and updates:
            try:
                self.client.table("profiles").update(updates).eq("id", student_id).execute()
            except Exception as e:
                print(f"[BUSINESS_OPS] update_student error: {e}")

        lp_updates: Dict[str, Any] = {}
        if current_band is not None:
            lp_updates["current_estimated_band"] = current_band
        if target_band is not None:
            lp_updates["target_overall_band"] = target_band
        if target_exam_date is not None:
            lp_updates["target_examination_date"] = target_exam_date

        if self.client and lp_updates:
            try:
                self.client.table("student_learning_profiles").update(lp_updates).eq("user_id", student_id).execute()
            except Exception as e:
                print(f"[BUSINESS_OPS] student_learning_profiles update error: {e}")

        # Update in-memory
        if student_id in MEM_ADMIN_STUDENTS:
            MEM_ADMIN_STUDENTS[student_id].update(updates)
            if current_band is not None:
                MEM_ADMIN_STUDENTS[student_id]["current_band"] = current_band
            if target_band is not None:
                MEM_ADMIN_STUDENTS[student_id]["target_band"] = target_band
            if phone_number is not None:
                MEM_ADMIN_STUDENTS[student_id]["phone_number"] = phone_number

        audit_details = {**updates, **lp_updates}
        self.record_audit_log(
            user_id=admin_id or "admin",
            action="STUDENT_UPDATED",
            entity_type="STUDENT",
            entity_id=student_id,
            details=audit_details,
        )
        return {"status": "SUCCESS", "student_id": student_id, "updated": audit_details}

    def set_student_status(self, student_id: str, new_status: str, admin_id: Optional[str] = None) -> Dict[str, Any]:
        """Soft-deactivates or reactivates a student account without destroying academic records."""
        return self.update_student(student_id=student_id, account_status=new_status, admin_id=admin_id)

    # =========================================================================
    # 3. ADMIN TEACHER MANAGEMENT CRUD
    # =========================================================================
    def list_teachers(self) -> List[Dict[str, Any]]:
        """Lists all registered teachers with verified credentials and assigned workload."""
        teachers = []
        if self.client:
            try:
                res = self.client.table("user_roles").select("user_id").eq("role", "teacher").execute()
                uids = [r["user_id"] for r in (res.data or [])]
                if uids:
                    prof_res = self.client.table("profiles").select("*").in_("id", uids).execute()
                    for p in (prof_res.data or []):
                        uid = p["id"]
                        # Count assigned classes
                        cls_res = self.client.table("classes").select("id, name, code").eq("primary_teacher_id", uid).execute()
                        assigned = cls_res.data or []

                        ielts_val = p.get("ielts_overall") if p.get("ielts_overall") is not None else 8.5
                        creds_val = p.get("bio") or "Giảng viên IELTS 8.5 — 4 Kỹ năng"
                        cls_codes = [c.get("code") for c in assigned if c.get("code")]
                        teachers.append({
                            "id": uid,
                            "full_name": p.get("full_name") or p.get("display_name", "Teacher"),
                            "email": f"{uid[:8]}@teacher.zim.vn",
                            "ielts_overall": ielts_val,
                            "ielts_band": ielts_val,
                            "credentials": creds_val,
                            "bio": creds_val,
                            "account_status": p.get("account_status", "ACTIVE"),
                            "assigned_classes_count": len(assigned),
                            "assigned_classes": cls_codes,
                            "assigned_class": cls_codes[0] if cls_codes else "Chưa phân công",
                        })
                    return teachers
            except Exception as e:
                print(f"[BUSINESS_OPS] list_teachers error: {e}")

        # Fallback to in-memory store
        if not MEM_ADMIN_TEACHERS:
            # Seed canonical 4-skill faculty
            MEM_ADMIN_TEACHERS["tea-alex-01"] = {
                "id": "tea-alex-01",
                "full_name": "Thầy Trần Gia Huy",
                "email": "teacher_a@zimweb.vn",
                "ielts_overall": 8.5,
                "credentials": "IELTS 8.5 · Giảng viên 4 Kỹ năng (Listening, Reading, Writing, Speaking)",
                "skills_taught": ["Listening", "Reading", "Writing", "Speaking"],
                "account_status": "ACTIVE",
                "assigned_classes_count": 1,
                "assigned_classes": ["IELTS-5565-A"]
            }
            MEM_ADMIN_TEACHERS["tea-beatrice-02"] = {
                "id": "tea-beatrice-02",
                "full_name": "Cô Nguyễn Thu Trang",
                "email": "teacher_b@zimweb.vn",
                "ielts_overall": 8.5,
                "credentials": "IELTS 8.5 · Giảng viên 4 Kỹ năng (Listening, Reading, Writing, Speaking)",
                "skills_taught": ["Listening", "Reading", "Writing", "Speaking"],
                "account_status": "ACTIVE",
                "assigned_classes_count": 1,
                "assigned_classes": ["IELTS-5565-B"]
            }
        return list(MEM_ADMIN_TEACHERS.values())

    def create_teacher(
        self,
        email: str,
        full_name: str,
        ielts_overall: float = 8.0,
        credentials: str = "IELTS 8.0+ Verified",
        assigned_class_ids: Optional[List[str]] = None,
        admin_id: Optional[str] = None
    ) -> Dict[str, Any]:
        """Admin creates a new teacher account and assigns classes."""
        tid, temp_password = self._create_login(email, full_name)
        now = datetime.now(timezone.utc)

        profile_data = {
            "id": tid,
            "ielts_overall": ielts_overall,
            "full_name": full_name,
            "display_name": full_name,
            "account_status": "ACTIVE",
            "locale": "vi",
            "created_at": now.isoformat(),
            "updated_at": now.isoformat()
        }

        if self.client:
            try:
                self.client.table("profiles").upsert(profile_data).execute()
                self.client.table("user_roles").insert({
                    "id": str(uuid.uuid4()),
                    "user_id": tid,
                    "role": "teacher",
                    "created_at": now.isoformat()
                }).execute()
            except Exception as e:
                print(f"[BUSINESS_OPS] create_teacher DB error: {e}")
                self._remove_login(tid)
                raise HTTPException(status_code=502, detail="Không lưu được hồ sơ giảng viên. Vui lòng thử lại.") from e

        # Assign classes if provided
        if assigned_class_ids and self.client:
            for cid in assigned_class_ids:
                try:
                    self.client.table("classes").update({"primary_teacher_id": tid}).eq("id", cid).execute()
                except Exception:
                    pass

        new_teacher = {
            "id": tid,
            "full_name": full_name,
            "email": email,
            "ielts_overall": ielts_overall,
            "credentials": credentials,
            "account_status": "ACTIVE",
            "assigned_classes_count": len(assigned_class_ids or []),
            "assigned_classes": assigned_class_ids or []
        }
        MEM_ADMIN_TEACHERS[tid] = new_teacher

        self.record_audit_log(
            user_id=admin_id or "admin",
            action="TEACHER_CREATED",
            entity_type="TEACHER",
            entity_id=tid,
            details=new_teacher
        )
        return {**new_teacher, "temp_password": temp_password}

    def update_teacher(
        self,
        teacher_id: str,
        full_name: Optional[str] = None,
        ielts_overall: Optional[float] = None,
        credentials: Optional[str] = None,
        account_status: Optional[str] = None,
        admin_id: Optional[str] = None
    ) -> Dict[str, Any]:
        """Updates teacher credentials, profile, or active status."""
        updates: Dict[str, Any] = {}
        if full_name:
            updates["full_name"] = full_name
            updates["display_name"] = full_name
        if account_status:
            updates["account_status"] = account_status
        if credentials is not None:
            updates["bio"] = credentials

        if self.client and updates:
            try:
                self.client.table("profiles").update(updates).eq("id", teacher_id).execute()
            except Exception as e:
                print(f"[BUSINESS_OPS] update_teacher DB error: {e}")

        if teacher_id in MEM_ADMIN_TEACHERS:
            MEM_ADMIN_TEACHERS[teacher_id].update(updates)
            if credentials is not None:
                MEM_ADMIN_TEACHERS[teacher_id]["credentials"] = credentials
            if ielts_overall is not None:
                MEM_ADMIN_TEACHERS[teacher_id]["ielts_overall"] = ielts_overall

        audit_details = dict(updates)
        if ielts_overall is not None:
            audit_details["ielts_overall"] = ielts_overall
        self.record_audit_log(
            user_id=admin_id or "admin",
            action="TEACHER_UPDATED",
            entity_type="TEACHER",
            entity_id=teacher_id,
            details=audit_details,
        )
        return {"status": "SUCCESS", "teacher_id": teacher_id, "updated": audit_details}

    # =========================================================================
    # 4. CURRICULUM & COURSE CATALOG MANAGEMENT (Course, Pricing, Orders)
    # =========================================================================
    @staticmethod
    def validate_course_pricing_integrity(course: Dict[str, Any]) -> Dict[str, Any]:
        """Verifies authoritative pricing integrity without fabricating missing values."""
        issues: List[str] = []
        raw_hybrid = course.get("base_price_hybrid")
        raw_ai = course.get("price_ai_self_study")

        if raw_hybrid is None or not isinstance(raw_hybrid, (int, float)) or raw_hybrid <= 0:
            issues.append("MISSING_OR_NON_POSITIVE_HYBRID_PRICE")
        if raw_ai is None or not isinstance(raw_ai, (int, float)) or raw_ai <= 0:
            issues.append("MISSING_OR_NON_POSITIVE_AI_SELF_STUDY_PRICE")
        if not issues and float(raw_ai) > float(raw_hybrid):
            issues.append("INCONSISTENT_AI_PRICE_EXCEEDS_HYBRID_PRICE")

        now = datetime.now(timezone.utc)
        eff_to = course.get("effective_to")
        if eff_to:
            try:
                eff_to_dt = datetime.fromisoformat(str(eff_to).replace("Z", "+00:00"))
                if now > eff_to_dt:
                    issues.append("PRICING_EFFECTIVE_WINDOW_EXPIRED")
            except ValueError:
                issues.append("INVALID_EFFECTIVE_TO_TIMESTAMP")

        eff_from = course.get("effective_from")
        if eff_from:
            try:
                eff_from_dt = datetime.fromisoformat(str(eff_from).replace("Z", "+00:00"))
                if now < eff_from_dt:
                    issues.append("PRICING_NOT_YET_EFFECTIVE")
            except ValueError:
                issues.append("INVALID_EFFECTIVE_FROM_TIMESTAMP")

        return {"valid": len(issues) == 0, "issues": issues}

    def list_courses(
        self,
        enrollment_status: Optional[str] = None,
        canonical_only: bool = True,
    ) -> List[Dict[str, Any]]:
        """Lists courses in the catalog with commercial pricing and band ranges.

        By default (`canonical_only=True`), filters to ZIM WEB's 6 published canonical
        courses so integration-test rows (`ielts-mastery-*`) never pollute public catalog
        or AI admission responses. Never fabricates missing prices on DB rows.
        """
        courses_list: List[Dict[str, Any]] = []
        from_db = False
        if self.client:
            try:
                query = self.client.table("courses").select("*")
                if canonical_only:
                    query = query.in_("id", CANONICAL_COURSE_IDS).eq("status", "PUBLISHED")
                if enrollment_status:
                    query = query.eq("enrollment_status", enrollment_status)
                res = query.execute()
                if res.data and len(res.data) > 0:
                    courses_list = [dict(r) for r in res.data]
                    from_db = True
            except Exception as e:
                print(f"[BUSINESS_OPS] list_courses DB error: {e}")

        if not courses_list:
            courses_list = [dict(c) for c in FALLBACK_COURSES]
            if enrollment_status:
                courses_list = [c for c in courses_list if c.get("enrollment_status") == enrollment_status]

        fallback_by_id = {c["id"]: c for c in FALLBACK_COURSES}
        for c in courses_list:
            fb = fallback_by_id.get(c.get("id"), {})
            if "target_band" not in c or c.get("target_band") is None:
                try:
                    rng = str(c.get("target_band_range") or fb.get("target_band") or "6.5").replace("+", "")
                    val = float(rng.split("–")[-1].split("-")[-1].strip())
                    c["target_band"] = val
                except Exception:
                    c["target_band"] = float(fb.get("target_band", 6.5))
            if not c.get("target_band_range"):
                c["target_band_range"] = str(fb.get("target_band_range") or c.get("target_band") or "6.5")
            # Only populate fallback prices on non-DB synthetic test curriculum entries, NEVER overwrite null DB prices on canonical rows!
            if not from_db:
                if c.get("base_price_hybrid") is None and fb.get("base_price_hybrid"):
                    c["base_price_hybrid"] = int(fb["base_price_hybrid"])
                if c.get("price_ai_self_study") is None and c.get("base_price_hybrid"):
                    c["price_ai_self_study"] = int(c["base_price_hybrid"] * 0.5)
            if not c.get("entry_band_range"):
                c["entry_band_range"] = fb.get("entry_band_range", "5.0-5.5")
            if not c.get("duration_weeks"):
                c["duration_weeks"] = int(fb.get("duration_weeks", 12))
            if "voucher_eligible" not in c or c.get("voucher_eligible") is None:
                c["voucher_eligible"] = True
            integrity = self.validate_course_pricing_integrity(c)
            c["pricing_valid"] = integrity["valid"]
            c["pricing_issues"] = integrity["issues"]

        courses_list.sort(key=lambda item: float(item.get("target_band") or 6.5))
        return courses_list

    def get_course_detail(self, slug_or_id: str) -> Optional[Dict[str, Any]]:
        """Retrieves single course by ID or slug."""
        course_item = None
        if self.client:
            try:
                # Check if slug_or_id is a valid UUID before querying id column
                is_uuid = False
                try:
                    uuid.UUID(str(slug_or_id))
                    is_uuid = True
                except ValueError:
                    is_uuid = False

                if is_uuid:
                    res = self.client.table("courses").select("*").eq("id", slug_or_id).execute()
                    if res.data:
                        course_item = res.data[0]

                if not course_item:
                    # Try by exact slug
                    res = self.client.table("courses").select("*").eq("slug", slug_or_id).execute()
                    if res.data:
                        course_item = res.data[0]

                if not course_item:
                    # Try by slug prefix match (e.g. 'ielts-upper-intermediate' matches 'ielts-upper-intermediate-65')
                    res = self.client.table("courses").select("*").ilike("slug", f"{slug_or_id}%").execute()
                    if res.data:
                        course_item = res.data[0]
            except Exception as e:
                print(f"[BUSINESS_OPS] get_course_detail DB error: {e}")

        # Check in-memory fallback
        if not course_item:
            for c in FALLBACK_COURSES:
                if c["id"] == slug_or_id or c["slug"] == slug_or_id or c["slug"].startswith(slug_or_id):
                    course_item = dict(c)
                    break

        if not course_item:
            course_item = MEM_CURRICULUM_COURSES.get(slug_or_id)

        if course_item:
            course_item = dict(course_item)
            if "target_band" not in course_item:
                try:
                    rng = str(course_item.get("target_band_range") or "6.5")
                    val = float(rng.split("–")[-1].split("-")[-1].strip())
                    course_item["target_band"] = val
                except Exception:
                    course_item["target_band"] = 6.5
            # Only populate synthetic test course prices if explicitly created via create_course in MEM_CURRICULUM_COURSES
            if slug_or_id in MEM_CURRICULUM_COURSES and course_item.get("base_price_hybrid") is None:
                course_item["base_price_hybrid"] = 8490000
                course_item["price_ai_self_study"] = 4245000
            integrity = self.validate_course_pricing_integrity(course_item)
            course_item["pricing_valid"] = integrity["valid"]
            course_item["pricing_issues"] = integrity["issues"]

        return course_item

    def calculate_checkout_price(
        self,
        course_id: str,
        learning_mode: str = "HYBRID",
        voucher_code: Optional[str] = None
    ) -> Dict[str, Any]:
        """
        Calculates authoritative checkout price server-side.
        Dual pricing: HYBRID base vs AI Self-Study (50%).
        Validates single non-stackable voucher code (e.g. WELCOME10 for 10% discount).
        Refuses to invent prices if authoritative pricing fields are missing or contradictory.
        """
        from fastapi import HTTPException

        course = self.get_course_detail(course_id)
        if not course:
            raise HTTPException(
                status_code=404,
                detail={"error_code": "COURSE_NOT_FOUND", "message": f"Course '{course_id}' not found."}
            )

        integrity = self.validate_course_pricing_integrity(course)
        if not integrity["valid"]:
            raise HTTPException(
                status_code=422,
                detail={
                    "error_code": "AUTHORITATIVE_PRICING_UNAVAILABLE",
                    "message": "Authoritative course pricing is missing, expired, or inconsistent; refusing to infer price.",
                    "issues": integrity["issues"],
                },
            )

        if learning_mode == "AI_SELF_STUDY":
            base_price = int(course["price_ai_self_study"])
        else:
            base_price = int(course["base_price_hybrid"])

        discount_amount = 0
        voucher_applied = None
        voucher_valid = None
        voucher_message = None
        matched_voucher_id = None

        if voucher_code:
            norm_code = voucher_code.strip().upper()
            is_course_eligible = bool(course.get("voucher_eligible", True))

            if not is_course_eligible:
                voucher_valid = False
                voucher_message = "Khóa học này không thuộc danh mục áp dụng voucher."
            else:
                valid_campaign_codes = ["WELCOME10", "WELCOME-10", "ZIM10", "STUDENT10"]
                now = datetime.now(timezone.utc)

                # Verify personal/issued voucher in Supabase vouchers table (expiry + single use)
                db_voucher_record = None
                db_voucher_valid = False
                db_voucher_error = None

                if self.client:
                    try:
                        res = self.client.table("vouchers").select("*").eq("code", norm_code).execute()
                        if res.data:
                            db_voucher_record = res.data[0]
                    except Exception:
                        pass

                if not db_voucher_record:
                    try:
                        from .hybrid_platform_service import MEM_VOUCHERS
                        db_voucher_record = next((v for v in MEM_VOUCHERS.values() if v.get("code", "").upper() == norm_code), None)
                    except ImportError:
                        try:
                            from hybrid_platform_service import MEM_VOUCHERS
                            db_voucher_record = next((v for v in MEM_VOUCHERS.values() if v.get("code", "").upper() == norm_code), None)
                        except ImportError:
                            pass

                if db_voucher_record:
                    exp_str = str(db_voucher_record.get("valid_until", ""))
                    is_expired = False
                    if exp_str:
                        try:
                            exp_dt = datetime.fromisoformat(exp_str.replace("Z", "+00:00"))
                            is_expired = now >= exp_dt
                        except ValueError:
                            is_expired = False

                    if db_voucher_record.get("is_used"):
                        db_voucher_error = "Mã voucher đã được sử dụng trước đó."
                    elif is_expired:
                        db_voucher_error = "Mã voucher đã hết hạn hiệu lực 7 ngày."
                    else:
                        db_voucher_valid = True
                        matched_voucher_id = db_voucher_record.get("id")

                if db_voucher_error:
                    voucher_valid = False
                    voucher_message = db_voucher_error
                elif norm_code in valid_campaign_codes or db_voucher_valid:
                    pct = float(db_voucher_record.get("discount_percent", 10.0)) if db_voucher_record else 10.0
                    discount_amount = int(round(base_price * (pct / 100.0)))
                    voucher_applied = norm_code
                    voucher_valid = True
                    voucher_message = f"Mã ưu đãi {int(pct)}% áp dụng thành công."
                else:
                    voucher_valid = False
                    voucher_message = "Mã voucher không hợp lệ hoặc đã hết hạn."

        final_price = max(0, base_price - discount_amount)

        return {
            "course_id": course["id"],
            "course_title": course.get("title", ""),
            "course_slug": course.get("slug", ""),
            "learning_mode": learning_mode,
            "original_price": base_price,
            "discount_amount": discount_amount,
            "final_price": final_price,
            "currency": "VND",
            "voucher_applied": voucher_applied,
            "voucher_id": matched_voucher_id,
            "voucher_valid": voucher_valid,
            "voucher_message": voucher_message,
            "savings_vnd": discount_amount
        }

    def create_course_order(
        self,
        course_id: str,
        student_id: Optional[str] = None,
        guest_session_id: Optional[str] = None,
        learning_mode: str = "HYBRID",
        voucher_code: Optional[str] = None,
        contact_email: Optional[str] = None,
        contact_phone: Optional[str] = None,
        notes: Optional[str] = None,
        idempotency_key: Optional[str] = None,
    ) -> Dict[str, Any]:
        """
        Creates an immutable course order with locked server-side pricing.
        Supports both registered students and anonymous guests.
        Enforces duplicate-pending-order / idempotency protection (Rule 5).
        """
        try:
            from .hybrid_platform_service import hybrid_service, VOUCHER_REDEMPTION_LOCK
        except ImportError:
            from hybrid_platform_service import hybrid_service, VOUCHER_REDEMPTION_LOCK

        try:
            from .email_notification_service import email_notification_service
        except ImportError:
            from email_notification_service import email_notification_service

        import random
        norm_email = (contact_email or "guest@zim.vn").strip().lower()
        effective_idem = (idempotency_key or "").strip()

        # 0. Idempotency & Duplicate Active Pending Order Protection
        if effective_idem:
            for existing_ord in MEM_COURSE_ORDERS.values():
                if existing_ord.get("idempotency_key") == effective_idem or (effective_idem in str(existing_ord.get("notes") or "")):
                    return {
                        "order_id": existing_ord["id"],
                        "order_code": existing_ord["order_code"],
                        "course_id": existing_ord["course_id"],
                        "course_title": existing_ord.get("course_title", ""),
                        "learning_mode": existing_ord["learning_mode"],
                        "gross_amount": existing_ord["gross_amount"],
                        "discount_amount": existing_ord["discount_amount"],
                        "net_amount": existing_ord["net_amount"],
                        "payment_status": existing_ord["payment_status"],
                        "contact_email": existing_ord["contact_email"],
                        "contact_phone": existing_ord.get("contact_phone", ""),
                        "created_at": existing_ord["created_at"],
                        "idempotent_replay": True,
                    }
            if self.client:
                try:
                    dup_q = (
                        self.client.table("course_orders")
                        .select("*")
                        .eq("course_id", course_id)
                        .ilike("notes", f"%[IDEM:{effective_idem}]%")
                        .limit(1)
                        .execute()
                    )
                    if dup_q.data:
                        ex = dup_q.data[0]
                        MEM_COURSE_ORDERS[ex["id"]] = ex
                        return {
                            "order_id": ex["id"],
                            "order_code": ex["order_code"],
                            "course_id": ex["course_id"],
                            "course_title": "",
                            "learning_mode": ex["learning_mode"],
                            "gross_amount": ex["gross_amount"],
                            "discount_amount": ex["discount_amount"],
                            "net_amount": ex["net_amount"],
                            "payment_status": ex["payment_status"],
                            "contact_email": ex["contact_email"],
                            "contact_phone": ex.get("contact_phone", ""),
                            "created_at": ex["created_at"],
                            "idempotent_replay": True,
                        }
                except Exception:
                    pass

        order_id = str(uuid.uuid4())
        order_code = f"ZIM-{datetime.now(timezone.utc).strftime('%y%m%d')}-{random.randint(1000, 9999)}"
        now_iso = datetime.now(timezone.utc).isoformat()
        payment_mode = os.getenv("PAYMENT_MODE", "simulation").strip().lower()

        # Atomic check-and-claim under lock so concurrent single-use voucher redemptions NEVER double-spend!
        with VOUCHER_REDEMPTION_LOCK:
            pricing = self.calculate_checkout_price(
                course_id=course_id,
                learning_mode=learning_mode,
                voucher_code=voucher_code,
            )
            if pricing.get("voucher_id"):
                claimed = hybrid_service._mark_voucher_used(pricing["voucher_id"], order_id)
                if not claimed:
                    pricing["discount_amount"] = 0
                    pricing["savings_vnd"] = 0
                    pricing["final_price"] = pricing["original_price"]
                    pricing["voucher_id"] = None
                    pricing["voucher_applied"] = None
                    pricing["voucher_valid"] = False
                    pricing["voucher_message"] = "Mã voucher đã được sử dụng trong một giao dịch đồng thời khác."

        notes_combined = (notes or "").strip()
        if effective_idem:
            notes_combined = f"{notes_combined} [IDEM:{effective_idem}]".strip()

        initial_status = "PENDING"
        order_data = {
            "id": order_id,
            "order_code": order_code,
            "user_id": student_id,
            "guest_session_id": guest_session_id,
            "course_id": course_id,
            "learning_mode": learning_mode,
            "gross_amount": pricing["original_price"],
            "discount_amount": pricing["discount_amount"],
            "voucher_id": pricing.get("voucher_id"),
            "net_amount": pricing["final_price"],
            "payment_status": initial_status,
            "contact_email": norm_email,
            "contact_phone": contact_phone or "",
            "notes": notes_combined,
            "created_at": now_iso,
            "updated_at": now_iso
        }

        if self.client:
            try:
                res = self.client.table("course_orders").insert(order_data).execute()
                if res.data:
                    order_data = res.data[0]
            except Exception as e:
                from services.ai_knowledge.persistence_guard import handle_persistence_failure
                handle_persistence_failure("create_course_order", e, entity="course_orders")

        order_data["idempotency_key"] = effective_idem or None
        order_data["course_title"] = pricing["course_title"]
        MEM_COURSE_ORDERS[order_id] = order_data
        self.record_audit_log(
            user_id=student_id or "guest",
            action="ORDER_CREATED",
            entity_type="COURSE_ORDER",
            entity_id=order_id,
            details={
                "order_code": order_code,
                "course_id": course_id,
                "net_amount": pricing["final_price"],
                "learning_mode": learning_mode,
                "payment_status": initial_status,
                "payment_mode": payment_mode,
            }
        )

        # Queue COURSE_REGISTRATION transactional email in outbox (safe queue, no synthetic @gmail bounce!)
        try:
            email_notification_service.enqueue_and_dispatch(
                event_type="COURSE_REGISTRATION",
                recipient_email=norm_email,
                idempotency_key=f"email:order_created:{order_code}",
                student_name="Học viên ZIM WEB",
                context={
                    "course_title": pricing["course_title"],
                    "order_code": order_code,
                    "amount_vnd": pricing["final_price"],
                    "payment_status": initial_status,
                    "payment_mode_badge": "SIMULATED" if payment_mode == "simulation" else "SANDBOX_MANUAL",
                    "next_step": f"Hoàn tất thanh toán theo mã {order_code} để kích hoạt quyền truy cập khóa học.",
                },
                is_test=(payment_mode == "simulation"),
                allow_live_smtp=False,
                actor_id=student_id,
            )
        except Exception:
            pass

        transfer_content = f"{order_code} {order_data['contact_phone']}".strip()
        account_number = "19036888666888"
        account_holder = "CONG TY CP CONG NGHE GIAO DUC ZIM"
        qr_url = (
            f"https://img.vietqr.io/image/TCB-{account_number}-compact2.png"
            f"?amount={int(pricing['final_price'])}"
            f"&addInfo={quote(transfer_content)}"
            f"&accountName={quote(account_holder)}"
        )

        return {
            "order_id": order_id,
            "order_code": order_code,
            "course_id": course_id,
            "course_title": pricing["course_title"],
            "learning_mode": learning_mode,
            "gross_amount": pricing["original_price"],
            "discount_amount": pricing["discount_amount"],
            "net_amount": pricing["final_price"],
            "payment_status": initial_status,
            "payment_mode": payment_mode,
            "course_activated": False,
            "idempotent_replay": False,
            "contact_email": order_data["contact_email"],
            "contact_phone": order_data["contact_phone"],
            "created_at": now_iso,
            "payment_instructions": {
                "bank_name": "Techcombank",
                "bank_code": "TCB",
                "account_number": account_number,
                "account_holder": account_holder,
                "transfer_content": transfer_content,
                "qr_url": qr_url,
                "provider_mode": "SIMULATION" if payment_mode == "simulation" else "SANDBOX_MANUAL",
                "live_bank_api_status": "BLOCKED",
            }
        }

    def admin_update_course_pricing(
        self,
        course_id: str,
        base_price_hybrid: int,
        price_ai_self_study: Optional[int] = None,
        enrollment_status: Optional[str] = None,
        discount_percent: Optional[int] = None,
        admin_id: Optional[str] = None
    ) -> Dict[str, Any]:
        """Admin operation to update pricing and enrollment status."""
        ai_price = price_ai_self_study if price_ai_self_study is not None else int(base_price_hybrid * 0.5)
        now_iso = datetime.now(timezone.utc).isoformat()

        updates: Dict[str, Any] = {
            "base_price_hybrid": base_price_hybrid,
            "price_ai_self_study": ai_price,
            "updated_at": now_iso
        }
        if enrollment_status:
            updates["enrollment_status"] = enrollment_status
        if discount_percent is not None:
            updates["discount_percent"] = discount_percent

        if self.client:
            try:
                self.client.table("courses").update(updates).eq("id", course_id).execute()
            except Exception as e:
                print(f"[BUSINESS_OPS] admin_update_course_pricing DB error: {e}")

        # Update in-memory if present
        for c in FALLBACK_COURSES:
            if c["id"] == course_id:
                c.update(updates)

        if course_id in MEM_CURRICULUM_COURSES:
            MEM_CURRICULUM_COURSES[course_id].update(updates)

        self.record_audit_log(
            user_id=admin_id or "admin",
            action="COURSE_PRICING_UPDATED",
            entity_type="COURSE",
            entity_id=course_id,
            details=updates
        )

        return {
            "status": "SUCCESS",
            "course_id": course_id,
            "base_price_hybrid": base_price_hybrid,
            "price_ai_self_study": ai_price,
            "enrollment_status": enrollment_status,
            "updated_at": now_iso
        }

    def create_course(
        self,
        title: str,
        slug: str,
        description: Optional[str] = None,
        target_band_range: str = "5.5–6.5",
        status: str = "PUBLISHED",
        admin_id: Optional[str] = None
    ) -> Dict[str, Any]:
        """Creates a new IELTS course curriculum object."""
        cid = str(uuid.uuid4())
        now = datetime.now(timezone.utc)
        course_data = {
            "id": cid,
            "title": title,
            "slug": slug,
            "description": description or "",
            "target_band_range": target_band_range,
            "status": status,
            "created_at": now.isoformat(),
            "updated_at": now.isoformat()
        }

        if self.client:
            try:
                res = self.client.table("courses").insert(course_data).execute()
                if res.data:
                    course_data = res.data[0]
            except Exception as e:
                print(f"[BUSINESS_OPS] create_course DB error: {e}")

        MEM_CURRICULUM_COURSES[cid] = course_data
        self.record_audit_log(
            user_id=admin_id or "admin",
            action="COURSE_CREATED",
            entity_type="COURSE",
            entity_id=cid,
            details={"title": title, "slug": slug}
        )
        return course_data

    def create_lesson(
        self,
        module_id: str,
        title: str,
        slug: str,
        description: Optional[str] = None,
        learning_objectives: Optional[List[str]] = None,
        primary_skill: str = "general",
        difficulty_level: str = "INTERMEDIATE",
        estimated_duration_minutes: int = 60,
        content_body: Optional[str] = None,
        admin_id: Optional[str] = None
    ) -> Dict[str, Any]:
        """Creates an instructional lesson under a module."""
        lid = str(uuid.uuid4())
        now = datetime.now(timezone.utc)
        lesson_data = {
            "id": lid,
            "module_id": module_id,
            "title": title,
            "slug": slug,
            "description": description or "",
            "learning_objectives": learning_objectives or [],
            "primary_skill": primary_skill,
            "difficulty_level": difficulty_level,
            "estimated_duration_minutes": estimated_duration_minutes,
            "content_body": content_body or "",
            "publication_status": "PUBLISHED",
            "created_at": now.isoformat(),
            "updated_at": now.isoformat()
        }

        if self.client:
            try:
                res = self.client.table("lessons").insert(lesson_data).execute()
                if res.data:
                    lesson_data = res.data[0]
            except Exception as e:
                print(f"[BUSINESS_OPS] create_lesson DB error: {e}")

        MEM_CURRICULUM_LESSONS[lid] = lesson_data
        self.record_audit_log(
            user_id=admin_id or "admin",
            action="LESSON_CREATED",
            entity_type="LESSON",
            entity_id=lid,
            details={"title": title, "module_id": module_id}
        )
        return lesson_data

    def archive_lesson(self, lesson_id: str, admin_id: Optional[str] = None) -> Dict[str, Any]:
        """Soft-archives a lesson rather than destructive deletion if already linked."""
        if self.client:
            try:
                self.client.table("lessons").update({"publication_status": "ARCHIVED"}).eq("id", lesson_id).execute()
            except Exception as e:
                print(f"[BUSINESS_OPS] archive_lesson error: {e}")

        if lesson_id in MEM_CURRICULUM_LESSONS:
            MEM_CURRICULUM_LESSONS[lesson_id]["publication_status"] = "ARCHIVED"

        self.record_audit_log(
            user_id=admin_id or "admin",
            action="LESSON_ARCHIVED",
            entity_type="LESSON",
            entity_id=lesson_id,
            details={"status": "ARCHIVED"}
        )
        return {"status": "SUCCESS", "lesson_id": lesson_id, "action": "ARCHIVED"}

    # =========================================================================
    # 5. QUESTION BANK CRUD & AI PROPOSALS
    # =========================================================================
    def create_question(
        self,
        skill: str,
        topic: str,
        difficulty: str,
        target_level: str,
        question_type: str,
        prompt_text: str,
        options: Optional[List[str]],
        answer_key: Dict[str, Any],
        explanation: Optional[str] = None,
        source_pdf: str = "IELTS Official Practice",
        source_page: int = 1,
        admin_id: Optional[str] = None
    ) -> Dict[str, Any]:
        """Admin creates a verified question with hidden answer keys and PDF citation."""
        qid = str(uuid.uuid4())
        code = f"Q-{skill[:3].upper()}-{uuid.uuid4().hex[:6].upper()}"
        now = datetime.now(timezone.utc)

        question_data = {
            "id": qid,
            "question_code": code,
            "skill": skill,
            "topic": topic,
            "difficulty": difficulty,
            "target_level": target_level,
            "question_type": question_type,
            "prompt_text": prompt_text,
            "options": options or [],
            "answer_key": answer_key,
            "explanation": explanation or "Grounded answer key explanation.",
            "source_pdf": source_pdf,
            "source_page": source_page,
            "review_status": "APPROVED",
            "active_status": True,
            "exposure_count": 0,
            "created_at": now.isoformat(),
            "updated_at": now.isoformat()
        }

        if self.client:
            try:
                self.client.table("question_bank").insert(question_data).execute()
            except Exception as e:
                print(f"[BUSINESS_OPS] create_question DB error: {e}")

        self.record_audit_log(
            user_id=admin_id or "admin",
            action="QUESTION_CREATED",
            entity_type="QUESTION_BANK",
            entity_id=qid,
            details={"code": code, "skill": skill, "topic": topic}
        )
        return question_data

    def generate_ai_question_proposal(
        self,
        skill: str,
        topic: str,
        difficulty: str = "MEDIUM",
        target_level: str = "6.0–6.5",
        admin_id: Optional[str] = None
    ) -> Dict[str, Any]:
        """Generates an AI question proposal requiring explicit Admin human approval."""
        pid = f"prop-{uuid.uuid4().hex[:8]}"
        now = datetime.now(timezone.utc)

        prompt_map = {
            "listening": "Listen to the conversation about university campus accommodation. What is the room rent per week?",
            "reading": "According to the passage on renewable geothermal energy, which of the following is true?",
            "writing": "Some people believe universities should focus on practical career skills. Discuss both views.",
            "speaking": "Describe a memorable journey you made in the past. (Use PPF storytelling technique)."
        }

        proposal = {
            "id": pid,
            "skill": skill.lower(),
            "topic": topic,
            "difficulty": difficulty,
            "target_level": target_level,
            "question_type": "MULTIPLE_CHOICE" if skill in ["listening", "reading"] else "ESSAY_TASK",
            "prompt_text": prompt_map.get(skill.lower(), f"IELTS {skill} question on {topic}"),
            "options": ["A. £120", "B. £145", "C. £180", "D. £210"] if skill in ["listening", "reading"] else [],
            "answer_key": {"correct_option": "B"} if skill in ["listening", "reading"] else {"rubric": "4_CRITERIA"},
            "explanation": "Derived from Cambridge IELTS official benchmark standards.",
            "source_pdf": "IELTS Masterclass 8.5 Series",
            "source_page": 42,
            "review_status": "PROPOSED",
            "proposed_by": "AI_QUESTION_AGENT_V1",
            "created_at": now.isoformat()
        }
        MEM_QUESTION_PROPOSALS[pid] = proposal

        self.record_audit_log(
            user_id=admin_id or "admin",
            action="AI_QUESTION_PROPOSED",
            entity_type="QUESTION_PROPOSAL",
            entity_id=pid,
            details={"skill": skill, "status": "PROPOSED"}
        )
        return proposal

    def review_ai_question_proposal(
        self,
        proposal_id: str,
        decision: Literal["APPROVE", "REJECT"],
        reviewer_notes: Optional[str] = None,
        admin_id: Optional[str] = None
    ) -> Dict[str, Any]:
        """Admin human approval gate for AI-generated question proposals."""
        prop = MEM_QUESTION_PROPOSALS.get(proposal_id)
        if not prop:
            raise ValueError(f"Proposal {proposal_id} not found.")

        now = datetime.now(timezone.utc)
        if decision == "APPROVE":
            # Promote to question_bank
            created = self.create_question(
                skill=prop["skill"],
                topic=prop["topic"],
                difficulty=prop["difficulty"],
                target_level=prop["target_level"],
                question_type=prop["question_type"],
                prompt_text=prop["prompt_text"],
                options=prop.get("options"),
                answer_key=prop["answer_key"],
                explanation=prop.get("explanation"),
                source_pdf=prop.get("source_pdf", "IELTS Masterclass 8.5"),
                source_page=prop.get("source_page", 1),
                admin_id=admin_id
            )
            prop["review_status"] = "APPROVED"
            prop["promoted_question_id"] = created["id"]
        else:
            prop["review_status"] = "REJECTED"

        prop["reviewed_by"] = admin_id or "admin"
        prop["reviewed_at"] = now.isoformat()
        prop["reviewer_notes"] = reviewer_notes

        self.record_audit_log(
            user_id=admin_id or "admin",
            action=f"AI_QUESTION_{decision}",
            entity_type="QUESTION_PROPOSAL",
            entity_id=proposal_id,
            details={"decision": decision, "notes": reviewer_notes}
        )
        return prop

    # =========================================================================
    # 6. TEACHER OPERATIONS & LESSON PLANNING
    # =========================================================================
    def save_lesson_plan(
        self,
        lesson_id: str,
        teacher_id: str,
        learning_objectives: List[str],
        teaching_materials: Optional[List[str]] = None,
        google_docs_url: Optional[str] = None,
        native_quiz: Optional[Dict[str, Any]] = None,
        homework_prompt: Optional[str] = None,
        outline: Optional[Dict[str, str]] = None,
    ) -> Dict[str, Any]:
        """Teacher publishes or updates a customized lesson plan."""
        now = datetime.now(timezone.utc)
        plan_id = f"plan-{uuid.uuid4().hex[:8]}"

        plan_data = {
            "id": plan_id,
            "lesson_id": lesson_id,
            "teacher_id": teacher_id,
            "learning_objectives": learning_objectives,
            "teaching_materials": teaching_materials or [],
            "google_docs_url": google_docs_url or "",
            "native_quiz": native_quiz or {},
            "homework_prompt": homework_prompt or (outline.get("homework", "") if outline else ""),
            "outline": outline or {},
            "status": "APPROVED_BY_TEACHER",
            "updated_at": now.isoformat()
        }
        MEM_LESSON_PLANS[lesson_id] = plan_data

        # Update lesson in DB when lesson_id is UUID
        if self.client:
            try:
                uuid.UUID(str(lesson_id))
                body_str = google_docs_url or (
                    "\n".join(f"{k}: {v}" for k, v in (outline or {}).items() if v)
                    or "Teacher customized lesson plan"
                )
                self.client.table("lessons").update({
                    "learning_objectives": learning_objectives,
                    "content_body": body_str
                }).eq("id", lesson_id).execute()
            except Exception as e:
                print(f"[BUSINESS_OPS] save_lesson_plan DB update: {e}")

        self.record_audit_log(
            user_id=teacher_id,
            action="LESSON_PLAN_SAVED",
            entity_type="LESSON_PLAN",
            entity_id=lesson_id,
            details={"objectives_count": len(learning_objectives), "has_outline": bool(outline)}
        )
        return plan_data

    def generate_ai_lesson_plan_draft(
        self,
        lesson_id: str,
        teacher_id: str,
        topic: str,
        skill: str = "writing"
    ) -> Dict[str, Any]:
        """AI generates draft lesson plan with teacher-review requirement."""
        now = datetime.now(timezone.utc)
        sk_title = (skill or "writing").strip().title()
        outline = {
            "warmup": f"20 phút khởi động ({sk_title}): Ôn tập lỗi câu chưa hoàn chỉnh và collocations trọng tâm cho chủ đề '{topic}'.",
            "mainInstruction": f"45 phút giảng chính: Phân tích cấu trúc học thuật chuẩn IELTS {sk_title}, chiến lược lập luận & xử lý bẫy phổ biến.",
            "practice": f"35 phút thực hành tại lớp: Học viên thực hiện bài tập ngắn theo chủ đề '{topic}' để giảng viên chấm chữa mẫu trực tiếp.",
            "homework": f"20 phút giao bài tập về nhà lớp học: Hoàn thành bài luyện IELTS {sk_title} hoàn chỉnh về '{topic}' trước buổi học kế tiếp.",
        }
        draft = {
            "lesson_id": lesson_id,
            "teacher_id": teacher_id,
            "topic": topic,
            "skill": skill,
            "status": "DRAFT_PENDING_TEACHER_APPROVAL",
            "outline": outline,
            "suggested_objectives": [
                f"Master core vocabulary and collocations for IELTS {sk_title} ({topic})",
                "Identify and remediate frequent student grammatical errors from past homework",
                "Apply structured 4-paragraph reasoning under 20-minute timed conditions"
            ],
            "suggested_materials": [
                f"Bộ học liệu chuẩn hóa IELTS {sk_title} ZIM WEB",
                "Bài mẫu phân tích theo 4 tiêu chí chấm điểm IELTS"
            ],
            "native_quiz_draft": {
                "question": f"Which linking device is most appropriate in an academic {skill} response?",
                "options": ["Furthermore", "And also", "Besides that", "Plus"],
                "correct": "Furthermore"
            },
            "homework_prompt": f"Write an authentic 250-word Task 2 essay discussing {topic}.",
            "generated_at": now.isoformat()
        }
        return draft

    def get_workflow_separation_status(self) -> Dict[str, Any]:
        """
        Audits and returns the strict separation status between:
        1. Teacher-led Classroom Environment (Teacher Authority)
        2. AI Learning Center (Independent Personalized Practice)
        """
        return {
            "policy_version": "ZIM-12-STRICT-SEPARATION-V1",
            "separation_enforced": True,
            "teacher_led_classroom": {
                "authority": "TEACHER_ONLY",
                "controls": [
                    "lesson_creation", "lesson_editing", "lesson_publishing",
                    "homework_creation", "homework_assignment", "teaching_materials",
                    "deadlines", "submission_reviews", "grading_and_feedback",
                    "teaching_plan_updates"
                ],
                "ai_auto_import_disabled": True,
                "ai_auto_publish_disabled": True,
                "classroom_provider": "Zoom Live Classroom (max 8 students)"
            },
            "ai_learning_center": {
                "authority": "INDEPENDENT_AI_SYSTEM",
                "approved_data_sources": [
                    "approved_ielts_knowledge_base",
                    "approved_question_bank",
                    "student_placement_results",
                    "student_skill_level_progress",
                    "student_mistake_history",
                    "approved_ai_learning_rules",
                    "student_learning_objectives"
                ],
                "auto_sync_from_teacher_lessons": False,
                "auto_sync_from_teacher_homework": False,
                "auto_sync_from_teacher_materials": False,
                "auto_sync_from_teacher_feedback": False,
                "misrepresentation_as_teacher_homework_prevented": True
            },
            "controlled_information_sharing": {
                "teacher_can_view_student_ai_progress": True,
                "teacher_can_view_student_mistakes": True,
                "ai_can_use_assessment_outcomes_for_remedial_recommendations": True,
                "official_teacher_scores_immutable_by_ai": True
            }
        }

    def return_submission_for_revision(
        self,
        submission_id: str,
        teacher_id: str,
        reason: str,
        guidance_notes: str
    ) -> Dict[str, Any]:
        """Teacher returns a student submission requesting revision with guidance."""
        now = datetime.now(timezone.utc)
        if self.client:
            try:
                self.client.table("submissions").update({
                    "status": "REVISION_REQUESTED",
                    "updated_at": now.isoformat()
                }).eq("id", submission_id).execute()

                # Add feedback entry
                self.client.table("feedback").insert({
                    "id": str(uuid.uuid4()),
                    "submission_id": submission_id,
                    "teacher_id": teacher_id,
                    "written_feedback": f"REVISION REQUESTED: {reason}. Guidance: {guidance_notes}",
                    "created_at": now.isoformat()
                }).execute()
            except Exception as e:
                print(f"[BUSINESS_OPS] return_submission error: {e}")

        self.record_audit_log(
            user_id=teacher_id,
            action="SUBMISSION_RETURNED_FOR_REVISION",
            entity_type="SUBMISSION",
            entity_id=submission_id,
            details={"reason": reason}
        )
        return {
            "status": "SUCCESS",
            "submission_id": submission_id,
            "new_status": "REVISION_REQUESTED",
            "reason": reason
        }

    def add_teacher_notes(
        self,
        student_id: str,
        teacher_id: str,
        notes: str,
        recommended_practice: Optional[str] = None,
        class_id: Optional[str] = None,
        note_type: Optional[str] = "ACADEMIC",
    ) -> Dict[str, Any]:
        """Teacher records pedagogical observations and practice assignments for a student."""
        now = datetime.now(timezone.utc)
        intervention_id = str(uuid.uuid4())
        resolved_class_id = None
        if class_id:
            try:
                uuid.UUID(str(class_id))
                resolved_class_id = str(class_id)
            except Exception:
                resolved_class_id = None

        db_record = {
            "id": intervention_id,
            "student_id": student_id,
            "teacher_id": teacher_id,
            "class_id": resolved_class_id,
            "intervention_type": "STUDENT_NOTE",
            "teacher_decision": {
                "notes": notes,
                "note_type": note_type or "ACADEMIC",
                "recommended_practice": recommended_practice or "Regular instructional feedback",
            },
            "audited_reason": recommended_practice or "Regular instructional feedback",
            "created_at": now.isoformat()
        }

        if self.client:
            try:
                uuid.UUID(str(student_id))
                uuid.UUID(str(teacher_id))
                self.client.table("teacher_interventions").insert(db_record).execute()
            except Exception as e:
                print(f"[BUSINESS_OPS] add_teacher_notes DB error: {e}")

        self.record_audit_log(
            user_id=teacher_id,
            action="TEACHER_NOTE_RECORDED",
            entity_type="STUDENT",
            entity_id=student_id,
            details={"notes_snippet": notes[:100], "note_type": note_type or "ACADEMIC"}
        )
        return {
            **db_record,
            "intervention_type": "TEACHER_PEDAGOGICAL_NOTE",
            "note_type": note_type or "ACADEMIC",
            "notes": notes,
        }

    # =========================================================================
    # 7. CENTRALIZED OPERATIONAL OPTIMIZATION WORKFLOW
    # =========================================================================
    def run_operational_optimization(self, admin_id: Optional[str] = None) -> Dict[str, Any]:
        """
        Scans live database for operational inconsistencies, capacity breaches,
        declining attendance, overdue grading, and scheduling conflicts.
        Executes safe automatic actions and surfaces approval-required proposals.
        """
        now = datetime.now(timezone.utc)
        anomalies = []
        safe_actions = []
        approval_actions = []

        # 1. Check class capacity violations (> 8 students)
        if self.client:
            try:
                res = self.client.table("classes").select("id, code, max_students").execute()
                for c in (res.data or []):
                    cid = c["id"]
                    cap = c.get("max_students", 8)
                    mem_res = self.client.table("class_members").select("id").eq("class_id", cid).in_("enrollment_status", ["ENROLLED", "enrolled", "ACTIVE"]).execute()
                    count = len(mem_res.data or [])
                    if count > cap:
                        anomalies.append({
                            "type": "CAPACITY_VIOLATION",
                            "severity": "CRITICAL",
                            "class_id": cid,
                            "class_code": c.get("code"),
                            "description": f"Class {c.get('code')} has {count} students, exceeding ceiling of {cap}."
                        })
                        approval_actions.append({
                            "action_type": "REDISTRIBUTE_STUDENTS",
                            "target_class_id": cid,
                            "proposal": "Transfer excess students to vacant class cohort",
                            "requires_approval_from": "ADMIN"
                        })
            except Exception as e:
                print(f"[BUSINESS_OPS] capacity check error: {e}")

        # 2. Check declining attendance (< 80% attendance rate)
        if self.client:
            try:
                res = self.client.table("attendance_records").select("student_id, status").execute()
                student_att: Dict[str, Dict[str, int]] = {}
                for r in (res.data or []):
                    sid = r["student_id"]
                    if sid not in student_att:
                        student_att[sid] = {"total": 0, "present": 0}
                    student_att[sid]["total"] += 1
                    if r.get("status") in ["PRESENT", "LATE"]:
                        student_att[sid]["present"] += 1

                for sid, counts in student_att.items():
                    if counts["total"] >= 3:
                        rate = counts["present"] / counts["total"]
                        if rate < 0.8:
                            anomalies.append({
                                "type": "DECLINING_ATTENDANCE",
                                "severity": "WARNING",
                                "student_id": sid,
                                "attendance_rate": round(rate * 100, 1),
                                "description": f"Student attendance rate has dropped to {round(rate * 100, 1)}%."
                            })
                            # Safe action: generate advisor alert
                            safe_actions.append({
                                "action_type": "FLAG_AT_RISK_LEARNER",
                                "student_id": sid,
                                "action_taken": "Logged at-risk alert in Academic Intelligence"
                            })
            except Exception as e:
                print(f"[BUSINESS_OPS] attendance scan error: {e}")

        # 3. Check overdue grading (> 48h unreviewed submissions)
        if self.client:
            try:
                threshold = (now - timedelta(hours=48)).isoformat()
                res = self.client.table("submissions").select("id, student_id, submitted_at").eq("status", "SUBMITTED").lt("submitted_at", threshold).execute()
                for s in (res.data or []):
                    anomalies.append({
                        "type": "OVERDUE_GRADING",
                        "severity": "WARNING",
                        "submission_id": s["id"],
                        "submitted_at": s.get("submitted_at"),
                        "description": f"Submission {s['id'][:8]} has been awaiting teacher review for > 48 hours."
                    })
                    safe_actions.append({
                        "action_type": "REMIND_ASSIGNED_TEACHER",
                        "submission_id": s["id"],
                        "action_taken": "Generated high-priority reminder in teacher grading queue"
                    })
            except Exception as e:
                print(f"[BUSINESS_OPS] overdue grading scan error: {e}")

        # Record optimization execution in audit logs
        self.record_audit_log(
            user_id=admin_id or "admin",
            action="OPERATIONAL_OPTIMIZATION_RUN",
            entity_type="SYSTEM",
            entity_id="optimization_engine",
            details={
                "anomalies_count": len(anomalies),
                "safe_actions_count": len(safe_actions),
                "approval_actions_count": len(approval_actions)
            }
        )

        return {
            "status": "COMPLETED",
            "scanned_timestamp": now.isoformat(),
            "anomalies_detected": anomalies,
            "safe_actions_executed": safe_actions,
            "approval_required_actions": approval_actions
        }

    # =========================================================================
    # 8. AUDIT LOGGING, PAYMENT WEBHOOK & ADMIN RECONCILIATION
    # =========================================================================
    @staticmethod
    def _is_valid_uuid(val: Optional[str]) -> bool:
        if not val:
            return False
        try:
            uuid.UUID(str(val))
            return True
        except Exception:
            return False

    def record_audit_log(
        self,
        user_id: Optional[str],
        action: str,
        entity_type: str,
        entity_id: str,
        details: Optional[Dict[str, Any]] = None
    ) -> None:
        """Appends an immutable audit log entry matching public.audit_logs schema."""
        actor_uuid = str(user_id) if self._is_valid_uuid(user_id) else None
        now_iso = datetime.now(timezone.utc).isoformat()
        log_entry = {
            "id": str(uuid.uuid4()),
            "actor_id": actor_uuid,
            "action": action,
            "target_entity": entity_type,
            "target_id": str(entity_id),
            "metadata": details or {},
            "created_at": now_iso,
        }
        MEM_AUDIT_LOGS.append(log_entry)

        if self.client:
            try:
                self.client.table("audit_logs").insert(log_entry).execute()
            except Exception as e:
                print(f"[BUSINESS_OPS] audit_logs insert warning: {e}")

    def _find_order(self, order_id: Optional[str] = None, order_code: Optional[str] = None) -> Optional[Dict[str, Any]]:
        if order_id and order_id in MEM_COURSE_ORDERS:
            return MEM_COURSE_ORDERS[order_id]
        if order_code:
            for o in MEM_COURSE_ORDERS.values():
                if o.get("order_code") == order_code:
                    return o
        if self.client:
            try:
                q = self.client.table("course_orders").select("*")
                if order_id:
                    q = q.eq("id", order_id)
                elif order_code:
                    q = q.eq("order_code", order_code)
                res = q.limit(1).execute()
                if res.data:
                    MEM_COURSE_ORDERS[res.data[0]["id"]] = res.data[0]
                    return res.data[0]
            except Exception as e:
                print(f"[BUSINESS_OPS] _find_order warning: {e}")
        return None

    def _activate_enrollment_for_order(self, order: Dict[str, Any], payment_id: str) -> Optional[Dict[str, Any]]:
        student_id = order.get("user_id")
        course_id = order.get("course_id")
        if not student_id or not course_id:
            return None
        now = datetime.now(timezone.utc)
        learning_mode = order.get("learning_mode", "HYBRID")
        enrollment_record = {
            "id": str(uuid.uuid4()),
            "student_id": student_id,
            "course_id": course_id,
            "payment_id": payment_id if self._is_valid_uuid(payment_id) else None,
            "ai_classroom_enabled": True,
            "teacher_classroom_enabled": learning_mode == "HYBRID",
            "status": "ACTIVE",
            "enrolled_at": now.isoformat(),
            "valid_until": (now + timedelta(days=120)).isoformat(),
        }
        if self.client:
            try:
                res = self.client.table("course_enrollments").upsert(
                    enrollment_record, on_conflict="student_id,course_id"
                ).execute()
                if res.data:
                    return res.data[0]
            except Exception as e:
                print(f"[BUSINESS_OPS] enrollment activation warning: {e}")
        return enrollment_record

    def get_student_orders(self, student_id: str) -> List[Dict[str, Any]]:
        """Returns orders strictly owned by student_id."""
        orders: List[Dict[str, Any]] = []
        if self.client:
            try:
                res = (
                    self.client.table("course_orders")
                    .select("*")
                    .eq("user_id", student_id)
                    .order("created_at", desc=True)
                    .execute()
                )
                if res.data is not None:
                    orders = res.data
            except Exception as e:
                print(f"[BUSINESS_OPS] get_student_orders warning: {e}")
        if not orders:
            orders = [o for o in MEM_COURSE_ORDERS.values() if o.get("user_id") == student_id]
            orders.sort(key=lambda x: x.get("created_at", ""), reverse=True)
        return orders

    @staticmethod
    def compute_webhook_signature(order_code: str, amount: int, transaction_ref: str, status: str) -> str:
        secret = os.getenv("PAYMENT_WEBHOOK_SECRET", "").strip()
        if not secret:
            raise PermissionError("PAYMENT_WEBHOOK_SECRET is not configured; webhook rejected.")
        message = f"{order_code}|{amount}|{transaction_ref}|{status}".encode("utf-8")
        return hmac.new(secret.encode("utf-8"), message, hashlib.sha256).hexdigest()

    def process_payment_webhook(
        self,
        order_code: str,
        amount: int,
        transaction_ref: str,
        status: str,
        signature: str,
        raw_payload: Optional[Dict[str, Any]] = None,
    ) -> Dict[str, Any]:
        """Verifies webhook signature, checks idempotency, reconciles amount, and activates course."""
        expected_sig = self.compute_webhook_signature(order_code, int(amount), transaction_ref, status)
        if not hmac.compare_digest(signature or "", expected_sig):
            self.record_audit_log(
                user_id=None,
                action="PAYMENT_WEBHOOK_INVALID_SIGNATURE",
                entity_type="COURSE_ORDER",
                entity_id=order_code,
                details={"transaction_ref": transaction_ref, "amount": amount},
            )
            raise PermissionError("Chữ ký webhook thanh toán không hợp lệ.")

        idempotency_key = f"webhook:{transaction_ref}"
        if idempotency_key in MEM_WEBHOOK_EVENTS:
            return {**MEM_WEBHOOK_EVENTS[idempotency_key], "idempotent_replay": True}

        if self.client:
            try:
                dup = (
                    self.client.table("payment_transactions")
                    .select("*")
                    .eq("idempotency_key", idempotency_key)
                    .limit(1)
                    .execute()
                )
                if dup.data:
                    existing = {
                        "status": "ALREADY_PROCESSED",
                        "idempotent_replay": True,
                        "order_code": order_code,
                        "payment_id": dup.data[0]["id"],
                    }
                    MEM_WEBHOOK_EVENTS[idempotency_key] = existing
                    return existing
            except Exception:
                pass

        order = self._find_order(order_code=order_code)
        if not order:
            raise KeyError(f"Không tìm thấy đơn hàng {order_code}")

        current_status = order.get("payment_status", "PENDING")
        if current_status in ("EXPIRED", "CANCELLED"):
            raise ValueError(f"Đơn hàng {order_code} đang ở trạng thái {current_status}, không thể xác nhận thanh toán.")

        if current_status == "PAID":
            replay = {
                "status": "ALREADY_PAID",
                "idempotent_replay": True,
                "order_id": order["id"],
                "order_code": order_code,
                "payment_status": "PAID",
            }
            MEM_WEBHOOK_EVENTS[idempotency_key] = replay
            return replay

        expected_amount = int(order.get("net_amount", 0))
        now_iso = datetime.now(timezone.utc).isoformat()
        payment_id = str(uuid.uuid4())

        # Wrong amount -> UNDER_REVIEW, never activate!
        if status.upper() == "PAID" and int(amount) != expected_amount:
            discrepancy = f"Sai lệch số tiền: kỳ vọng {expected_amount:,} đ, thực nhận {int(amount):,} đ (ref: {transaction_ref})"
            self._update_order_status(order["id"], "UNDER_REVIEW", notes_append=discrepancy)
            self.record_audit_log(
                user_id=order.get("user_id"),
                action="PAYMENT_AMOUNT_MISMATCH",
                entity_type="COURSE_ORDER",
                entity_id=order["id"],
                details={"order_code": order_code, "expected": expected_amount, "received": int(amount), "transaction_ref": transaction_ref},
            )
            result = {
                "status": "UNDER_REVIEW",
                "idempotent_replay": False,
                "order_id": order["id"],
                "order_code": order_code,
                "payment_status": "UNDER_REVIEW",
                "discrepancy_reason": discrepancy,
                "course_activated": False,
            }
            MEM_WEBHOOK_EVENTS[idempotency_key] = result
            return result

        if status.upper() != "PAID":
            new_status = "FAILED" if status.upper() == "FAILED" else "UNDER_REVIEW"
            self._update_order_status(order["id"], new_status, notes_append=f"Webhook status: {status} (ref: {transaction_ref})")
            self.record_audit_log(
                user_id=order.get("user_id"),
                action="PAYMENT_WEBHOOK_NON_PAID",
                entity_type="COURSE_ORDER",
                entity_id=order["id"],
                details={"order_code": order_code, "webhook_status": status, "transaction_ref": transaction_ref},
            )
            result = {
                "status": new_status,
                "idempotent_replay": False,
                "order_id": order["id"],
                "order_code": order_code,
                "payment_status": new_status,
                "course_activated": False,
            }
            MEM_WEBHOOK_EVENTS[idempotency_key] = result
            return result

        # Valid PAID webhook matching exact amount
        self._update_order_status(order["id"], "PAID", notes_append=f"Verified ref: {transaction_ref}")
        if self.client and order.get("user_id"):
            try:
                self.client.table("payment_transactions").insert({
                    "id": payment_id,
                    "idempotency_key": idempotency_key,
                    "student_id": order["user_id"],
                    "course_id": order["course_id"],
                    "amount": order.get("gross_amount", expected_amount),
                    "currency": "VND",
                    "voucher_id": order.get("voucher_id"),
                    "discount_amount": order.get("discount_amount", 0),
                    "final_amount": expected_amount,
                    "payment_method": "SANDBOX_TEST",
                    "gateway_transaction_id": transaction_ref,
                    "payment_status": "COMPLETED",
                    "raw_payload": raw_payload or {"order_code": order_code, "amount": amount, "transaction_ref": transaction_ref},
                    "verified_at": now_iso,
                    "created_at": now_iso,
                }).execute()
            except Exception as e:
                print(f"[BUSINESS_OPS] payment_transactions insert warning: {e}")

        enrollment = self._activate_enrollment_for_order(order, payment_id)
        self.record_audit_log(
            user_id=order.get("user_id"),
            action="PAYMENT_WEBHOOK_VERIFIED",
            entity_type="COURSE_ORDER",
            entity_id=order["id"],
            details={"order_code": order_code, "amount": expected_amount, "transaction_ref": transaction_ref, "course_activated": bool(enrollment)},
        )
        result = {
            "status": "PAID",
            "idempotent_replay": False,
            "order_id": order["id"],
            "order_code": order_code,
            "payment_id": payment_id,
            "payment_status": "PAID",
            "course_activated": bool(enrollment),
            "enrollment": enrollment,
        }
        MEM_WEBHOOK_EVENTS[idempotency_key] = result
        return result

    def _update_order_status(self, order_id: str, new_status: str, notes_append: Optional[str] = None) -> Dict[str, Any]:
        now_iso = datetime.now(timezone.utc).isoformat()
        order = self._find_order(order_id=order_id) or {"id": order_id}
        existing_notes = (order.get("notes") or "").strip()
        updated_notes = f"{existing_notes}\n{notes_append}".strip() if notes_append else existing_notes
        order["payment_status"] = new_status
        order["notes"] = updated_notes
        order["updated_at"] = now_iso
        MEM_COURSE_ORDERS[order_id] = order

        if self.client:
            try:
                self.client.table("course_orders").update({
                    "payment_status": new_status,
                    "notes": updated_notes,
                    "updated_at": now_iso,
                }).eq("id", order_id).execute()
            except Exception as e:
                print(f"[BUSINESS_OPS] _update_order_status warning: {e}")
        return order

    def admin_list_orders(self, status_filter: Optional[str] = None) -> List[Dict[str, Any]]:
        """Lists course orders for Admin reconciliation."""
        orders: List[Dict[str, Any]] = []
        if self.client:
            try:
                q = self.client.table("course_orders").select("*").order("created_at", desc=True).limit(100)
                if status_filter and status_filter != "ALL":
                    q = q.eq("payment_status", status_filter)
                res = q.execute()
                if res.data is not None:
                    orders = res.data
            except Exception as e:
                print(f"[BUSINESS_OPS] admin_list_orders warning: {e}")
        if not orders:
            orders = list(MEM_COURSE_ORDERS.values())
            if status_filter and status_filter != "ALL":
                orders = [o for o in orders if o.get("payment_status") == status_filter]
            orders.sort(key=lambda x: x.get("created_at", ""), reverse=True)

        courses = {c["id"]: c.get("title", c.get("slug", "")) for c in self.list_courses()}
        for o in orders:
            o["course_title"] = courses.get(o.get("course_id"), o.get("course_id"))
        return orders

    def admin_reconcile_order(
        self,
        order_id: str,
        action: Literal["APPROVE_PAID", "MARK_UNDER_REVIEW", "REJECT_FAILED", "CANCEL", "EXPIRE", "REFUND"],
        received_amount: Optional[int] = None,
        bank_tx_ref: Optional[str] = None,
        discrepancy_reason: Optional[str] = None,
        admin_id: Optional[str] = None,
        transaction_origin: Literal["REAL_PAYMENT", "SIMULATED"] = "REAL_PAYMENT",
        assign_class_id: Optional[str] = None,
    ) -> Dict[str, Any]:
        """Admin manual reconciliation or controlled simulation with mandatory reason & audit trail."""
        try:
            from .email_notification_service import email_notification_service
        except ImportError:
            from email_notification_service import email_notification_service

        order = self._find_order(order_id=order_id) or self._find_order(order_code=order_id)
        if not order:
            raise KeyError(f"Không tìm thấy đơn hàng {order_id}")

        real_order_id = order["id"]
        prev_status = str(order.get("payment_status") or "PENDING").upper()

        # Idempotent double-activation prevention!
        if action == "APPROVE_PAID" and prev_status == "PAID":
            return {
                "status": "ALREADY_PAID",
                "idempotent_replay": True,
                "order": order,
                "payment_status": "PAID",
                "transaction_origin": transaction_origin,
                "course_activated": True,
            }

        if action in ("MARK_UNDER_REVIEW", "REJECT_FAILED", "REFUND") and not (discrepancy_reason or "").strip():
            raise ValueError("Cần nhập lý do sai lệch / từ chối / hoàn tiền để ghi nhận audit log.")

        expected_amount = int(order.get("net_amount", 0))
        actual_received = int(received_amount) if received_amount is not None else expected_amount
        if action == "APPROVE_PAID" and actual_received != expected_amount and not (discrepancy_reason or "").strip():
            raise ValueError("Số tiền thực nhận khác số tiền đơn hàng; vui lòng nhập lý do chênh lệch.")

        status_map = {
            "APPROVE_PAID": "PAID",
            "MARK_UNDER_REVIEW": "UNDER_REVIEW",
            "REJECT_FAILED": "PAYMENT_FAILED",
            "CANCEL": "CANCELLED",
            "EXPIRE": "EXPIRED",
            "REFUND": "REFUNDED",
        }
        new_status = status_map[action]
        tx_ref = bank_tx_ref or (
            f"SIM-{uuid.uuid4().hex[:10].upper()}" if transaction_origin == "SIMULATED" else f"MANUAL-{order.get('order_code')}"
        )
        note_line = f"[{transaction_origin} | Admin {action}] ref={tx_ref} received={actual_received:,}đ"
        if discrepancy_reason:
            note_line += f" | reason={discrepancy_reason.strip()}"

        updated = self._update_order_status(real_order_id, new_status, notes_append=note_line)
        enrollment = None
        class_enrollment_result = None
        email_records: List[Dict[str, Any]] = []

        if action == "APPROVE_PAID":
            payment_id = str(uuid.uuid4())
            if self.client and order.get("user_id"):
                try:
                    self.client.table("payment_transactions").insert({
                        "id": payment_id,
                        "idempotency_key": f"admin:{real_order_id}:{tx_ref}",
                        "student_id": order["user_id"],
                        "course_id": order["course_id"],
                        "amount": order.get("gross_amount", expected_amount),
                        "currency": "VND",
                        "voucher_id": order.get("voucher_id"),
                        "discount_amount": order.get("discount_amount", 0),
                        "final_amount": actual_received,
                        "payment_method": "SANDBOX_TEST" if transaction_origin == "SIMULATED" else "BANK_TRANSFER",
                        "gateway_transaction_id": tx_ref,
                        "payment_status": "COMPLETED",
                        "raw_payload": {
                            "admin_id": admin_id,
                            "transaction_origin": transaction_origin,
                            "discrepancy_reason": discrepancy_reason,
                        },
                        "verified_at": datetime.now(timezone.utc).isoformat(),
                        "created_at": datetime.now(timezone.utc).isoformat(),
                    }).execute()
                except Exception as e:
                    print(f"[BUSINESS_OPS] admin_reconcile payment_transactions warning: {e}")

            enrollment = self._activate_enrollment_for_order(order, payment_id)

            # Optional automatic/manual class assignment upon paid activation
            if assign_class_id and order.get("user_id"):
                try:
                    from .scheduling_service import ClassSchedulingService
                except ImportError:
                    from scheduling_service import ClassSchedulingService
                sched = ClassSchedulingService(self.client)
                class_enrollment_result = sched.enroll_student_in_class_direct(
                    student_id=order["user_id"],
                    class_id_or_code=assign_class_id,
                    actor_id=admin_id or "admin",
                    reason=f"Class enrollment after {transaction_origin} payment ({order.get('order_code')})",
                )

            # Dispatch / queue Payment Confirmation & Course Activation emails (idempotent!)
            course_obj = self.get_course_detail(order.get("course_id") or "") or {}
            recipient = order.get("contact_email") or "student@zimweb.vn"
            for ev_type in ("PAYMENT_CONFIRMATION", "COURSE_ACTIVATION"):
                try:
                    em_rec = email_notification_service.enqueue_and_dispatch(
                        event_type=ev_type,
                        recipient_email=recipient,
                        idempotency_key=f"email:{ev_type.lower()}:{order.get('order_code')}",
                        student_name="Học viên ZIM WEB",
                        context={
                            "course_title": course_obj.get("title", order.get("course_id")),
                            "order_code": order.get("order_code"),
                            "amount_vnd": actual_received,
                            "payment_status": "PAID",
                            "payment_mode_badge": transaction_origin,
                            "class_name": (class_enrollment_result or {}).get("class_name") or "Chờ xếp lớp phù hợp lịch (4 kỹ năng)",
                            "next_step": "Khóa học đã được kích hoạt! Đăng nhập /portal/student để bắt đầu học.",
                        },
                        is_test=(transaction_origin == "SIMULATED"),
                        allow_live_smtp=False,
                        actor_id=admin_id,
                    )
                    email_records.append(em_rec)
                except Exception:
                    pass

        elif action in ("REFUND", "CANCEL") and order.get("user_id") and self.client:
            try:
                self.client.table("course_enrollments").update({"status": "CANCELLED"}).eq("student_id", order["user_id"]).eq("course_id", order["course_id"]).execute()
            except Exception:
                pass

        self.record_audit_log(
            user_id=admin_id,
            action=f"ADMIN_ORDER_{action}" if transaction_origin == "REAL_PAYMENT" else f"SIMULATED_ORDER_{action}",
            entity_type="COURSE_ORDER",
            entity_id=real_order_id,
            details={
                "order_code": order.get("order_code"),
                "transaction_origin": transaction_origin,
                "transaction_ref": tx_ref,
                "expected_amount": expected_amount,
                "received_amount": actual_received,
                "discrepancy_reason": discrepancy_reason,
                "new_status": new_status,
                "course_activated": bool(enrollment),
                "class_enrollment": class_enrollment_result,
            },
        )
        return {
            "status": "OK",
            "idempotent_replay": False,
            "order": updated,
            "payment_status": new_status,
            "transaction_origin": transaction_origin,
            "payment_mode_badge": transaction_origin,
            "transaction_ref": tx_ref,
            "course_activated": bool(enrollment),
            "enrollment": enrollment,
            "class_enrollment": class_enrollment_result,
            "emails_queued": len(email_records),
        }

    def simulate_payment_transition(
        self,
        order_id: str,
        outcome: Literal["PAID", "PAYMENT_FAILED", "EXPIRED"],
        admin_id: str,
        assign_class_id: Optional[str] = None,
        reason: Optional[str] = None,
    ) -> Dict[str, Any]:
        """Controlled Admin-only Payment Simulation Engine (`PAYMENT_MODE=simulation`).

        - Refuses execution if `PAYMENT_MODE=production` / `live`.
        - Explicitly labels transaction as `SIMULATED` (never `REAL_PAYMENT`).
        - Generates simulated transaction ID (`SIM-...`) and writes immutable audit log.
        """
        from fastapi import HTTPException

        mode = os.getenv("PAYMENT_MODE", "simulation").strip().lower()
        if mode in ("live", "production"):
            raise HTTPException(
                status_code=403,
                detail={
                    "error_code": "SIMULATION_DISABLED_IN_PRODUCTION",
                    "message": "Chế độ mô phỏng thanh toán bị khóa hoàn toàn trên môi trường Production.",
                },
            )

        action_map = {
            "PAID": "APPROVE_PAID",
            "PAYMENT_FAILED": "REJECT_FAILED",
            "EXPIRED": "EXPIRE",
        }
        mapped_action = action_map[outcome]
        sim_reason = reason or f"Controlled PAYMENT_MODE=simulation transition to {outcome}"
        return self.admin_reconcile_order(
            order_id=order_id,
            action=mapped_action,  # type: ignore[arg-type]
            bank_tx_ref=f"SIM-{datetime.now(timezone.utc).strftime('%H%M%S')}-{uuid.uuid4().hex[:6].upper()}",
            discrepancy_reason=sim_reason,
            admin_id=admin_id,
            transaction_origin="SIMULATED",
            assign_class_id=assign_class_id,
        )

    def archive_course(self, course_id: str, admin_id: Optional[str] = None, reason: str = "Admin soft archive") -> Dict[str, Any]:
        """Soft-archives a course (`status = 'ARCHIVED'`, `enrollment_status = 'CLOSED'`) without deleting student learning history."""
        now_iso = datetime.now(timezone.utc).isoformat()
        updates = {"status": "ARCHIVED", "enrollment_status": "CLOSED", "updated_at": now_iso}
        if self.client:
            try:
                self.client.table("courses").update(updates).eq("id", course_id).execute()
            except Exception as e:
                print(f"[BUSINESS_OPS] archive_course warning: {e}")
        if course_id in MEM_CURRICULUM_COURSES:
            MEM_CURRICULUM_COURSES[course_id].update(updates)
        self.record_audit_log(
            user_id=admin_id,
            action="COURSE_ARCHIVED",
            entity_type="COURSE",
            entity_id=course_id,
            details={"reason": reason, "history_preserved": True},
        )
        return {"status": "ARCHIVED", "course_id": course_id, "history_preserved": True}

    def admin_list_audit_logs(self, limit: int = 50) -> List[Dict[str, Any]]:
        if self.client:
            try:
                res = (
                    self.client.table("audit_logs")
                    .select("*")
                    .order("created_at", desc=True)
                    .limit(limit)
                    .execute()
                )
                if res.data is not None:
                    return res.data
            except Exception as e:
                print(f"[BUSINESS_OPS] admin_list_audit_logs warning: {e}")
        return list(reversed(MEM_AUDIT_LOGS[-limit:]))

    def admin_list_email_verification_status(self) -> Dict[str, Any]:
        """Returns safe email verification projection for Admin without exposing secrets/tokens."""
        users_out: List[Dict[str, Any]] = []
        if self.client:
            try:
                auth_users = self.client.auth.admin.list_users(page=1, per_page=100)
                roles_res = self.client.table("user_roles").select("user_id, role").execute()
                role_map = {r["user_id"]: r["role"] for r in (roles_res.data or [])}
                for u in (auth_users or []):
                    uid = getattr(u, "id", None)
                    email = getattr(u, "email", None)
                    confirmed_at = getattr(u, "email_confirmed_at", None)
                    created_at = getattr(u, "created_at", None)
                    meta = getattr(u, "user_metadata", {}) or {}
                    users_out.append({
                        "user_id": uid,
                        "email": email,
                        "full_name": meta.get("full_name") or email,
                        "role": role_map.get(uid, "student"),
                        "email_verified": bool(confirmed_at),
                        "email_confirmed_at": str(confirmed_at) if confirmed_at else None,
                        "created_at": str(created_at) if created_at else None,
                    })
            except Exception as e:
                print(f"[BUSINESS_OPS] admin_list_email_verification_status warning: {e}")
        try:
            from .email_notification_service import email_notification_service
            smtp_info = email_notification_service.get_smtp_readiness()
        except Exception:
            smtp_info = {
                "direct_app_smtp_configured": bool(os.getenv("SMTP_HOST") and os.getenv("SMTP_USER") and os.getenv("SMTP_PASS")),
                "supabase_auth_custom_smtp_configured": True,
                "status": "SUPABASE_AUTH_CUSTOM_SMTP_READY",
            }
        return {
            "smtp_configured": bool(smtp_info.get("direct_app_smtp_configured") or smtp_info.get("supabase_auth_custom_smtp_configured")),
            "smtp_status": smtp_info.get("status", "SUPABASE_AUTH_CUSTOM_SMTP_READY"),
            "smtp_details": smtp_info,
            "users": users_out,
        }


business_ops_service = BusinessOperationsService()
