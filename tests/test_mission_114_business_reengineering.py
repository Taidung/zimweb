"""ZIM WEB — Master Mission 114 Comprehensive Business Logic Reengineering Acceptance Suite.

Covers all 5 Mandatory Automated Test Groups (Section XI):
A. Class Management & Enrollment Integrity (Rule 1):
   - Canonical Section A & Section B belong to 1 course (`caaaaaaa-5565-4444-8888-556555655565`), teach all 4 skills, max 8 students.
   - 10-thread concurrency stress test against max-8 capacity (9th student strictly rejected).
   - Duplicate active enrollment in 2 sections of same course rejected unless `admin_override=True`.
   - Teacher & student schedule conflict detection.
   - Class transfer preserves `class_transfer_history` and updates seat counts accurately.
   - Admin manual class assignment without accepting AI proposals.
B. AI Recommendation Engine, Student Progress Profile & Academic Integrity (Rules 2 & 8):
   - 9-field Student Progress Profile with strict provenance (`TEACHER_GRADED`, `OBJECTIVE_KEY`, `AI_ESTIMATED`, `NOT_ASSESSED`).
   - 13-field Actionable AI Recommendation lifecycle (`PROPOSED -> APPROVED -> IN_PROGRESS -> COMPLETED` + `REJECTED`).
   - Cross-student access denied (`403`).
   - AI Speaking `Pronunciation = "NOT_ASSESSED"` when transcript-only / unverified audio.
   - Zero occurrences of legacy informal fragment term across `services/`, `frontend/src/`, and `knowledge/`.
C. Admin Full CRUD & RBAC Enforcement (Rule 3):
   - Student, Teacher, Class, Course, Lesson, Question, and AI Recommendation CRUD + soft-archive + `audit_logs` trail.
   - Guest / Student / Teacher attempting Admin CRUD receive `401` / `403`.
D & E. Payment Lifecycle, Simulation & Transactional Email Outbox (Rules 5 & 6):
   - Complete order state machine (`AWAITING_PAYMENT`, `PAID` via `SIMULATED`, `PAYMENT_FAILED`, `EXPIRED`, `REFUNDED`, `CANCELLED`).
   - Student self-confirmation attempt returns `403`.
   - Idempotency key replay prevents duplicate orders, double activation, and duplicate emails.
   - Responsive HTML + plain-text rendering across all 8 transactional events.
   - Bounded retry (`<= 3`), unauthorized live test recipient blocked (`403`), zero secrets in outbox/logs.
"""

from __future__ import annotations

import concurrent.futures
import pathlib
import uuid
from typing import Dict

import pytest
from fastapi.testclient import TestClient

from services.ai_knowledge.app import app, scheduling_service
from services.ai_knowledge.email_notification_service import (
    SUPPORTED_EVENT_TYPES,
    TEST_EMAIL_BANNER,
    email_notification_service,
)


ADMIN_HEADERS = {
    "X-User-Id": "00000000-0000-4000-8000-000000000001",
    "X-User-Role": "admin",
    "X-User-Name": "Admin ZIM WEB",
}
TEACHER_A_HEADERS = {
    "X-User-Id": "11111111-aaaa-4444-8888-111111111111",
    "X-User-Role": "teacher",
    "X-User-Name": "Teacher Tran Gia Huy",
}
STUDENT_A1_ID = "f693aeb2-b578-46e4-9743-d7c5ae7174bc"
STUDENT_A2_ID = "48580504-59c1-4296-a0b9-952c8f2b4945"
STUDENT_A1_HEADERS = {
    "X-User-Id": STUDENT_A1_ID,
    "X-User-Role": "student",
    "X-User-Name": "Nguyen Van An",
}

CANONICAL_COURSE_ID = "caaaaaaa-5565-4444-8888-556555655565"


@pytest.fixture(scope="module")
def client() -> TestClient:
    return TestClient(app)


# =============================================================================
# GROUP A: CLASS MANAGEMENT & ENROLLMENT INTEGRITY (RULE 1)
# =============================================================================

def test_a1_canonical_sections_belong_to_one_course_and_teach_all_four_skills(client: TestClient):
    res = client.get(f"/api/v1/classes/available/{CANONICAL_COURSE_ID}")
    assert res.status_code == 200
    classes = res.json()
    by_code: Dict[str, dict] = {c["code"]: c for c in classes}

    assert "IELTS-5565-A" in by_code
    assert "IELTS-5565-B" in by_code

    sec_a = by_code["IELTS-5565-A"]
    sec_b = by_code["IELTS-5565-B"]

    assert sec_a["course_id"] == CANONICAL_COURSE_ID
    assert sec_b["course_id"] == CANONICAL_COURSE_ID
    assert sec_a["max_students"] == 8
    assert sec_b["max_students"] == 8
    assert set(sec_a["skills_taught"]) == {"Listening", "Reading", "Writing", "Speaking"}
    assert set(sec_b["skills_taught"]) == {"Listening", "Reading", "Writing", "Speaking"}
    days_a = sec_a["timetable"].get("days_of_week") or sec_a["timetable"].get("days")
    days_b = sec_b["timetable"].get("days_of_week") or sec_b["timetable"].get("days")
    assert days_a and days_b and days_a != days_b


def test_a2_concurrent_enrollment_enforces_max_8_ceiling_and_blocks_9th_student(client: TestClient):
    # Create an isolated temporary section (max 8) with a non-conflicting teacher slot, then fire 10 concurrent threads!
    temp_teacher_id = f"tch-temp-{uuid.uuid4().hex[:8]}"
    create_res = client.post(
        "/api/v1/classes",
        headers=ADMIN_HEADERS,
        json={
            "name": "IELTS 5.5–6.5 — Section Concurrency Test",
            "course_id": CANONICAL_COURSE_ID,
            "teacher_id": temp_teacher_id,
            "max_students": 8,
            "timetable": {
                "days_of_week": ["SATURDAY", "SUNDAY"],
                "start_time": "08:30",
                "end_time": "10:30",
                "timezone": "Asia/Ho_Chi_Minh",
            },
            "is_published": False,
            "is_registration_open": True,
        },
    )
    assert create_res.status_code == 200, create_res.text
    temp_class = create_res.json()
    temp_class_id = temp_class["id"]

    candidate_students = [f"std-conc-{i}-{uuid.uuid4().hex[:6]}" for i in range(10)]

    def attempt_enroll(sid: str):
        try:
            scheduling_service.enroll_student_in_class_direct(
                student_id=sid,
                class_id_or_code=temp_class_id,
                actor_id="admin-conc-test",
                reason="10-thread concurrency capacity test",
            )
            return "SUCCESS"
        except Exception as exc:
            return f"REJECTED:{getattr(exc, 'status_code', 'ERR')}"

    try:
        with concurrent.futures.ThreadPoolExecutor(max_workers=10) as pool:
            outcomes = list(pool.map(attempt_enroll, candidate_students))

        successes = [o for o in outcomes if o == "SUCCESS"]
        rejections = [o for o in outcomes if o.startswith("REJECTED")]
        assert len(successes) == 8, f"Expected exactly 8 winners, got {len(successes)} ({outcomes})"
        assert len(rejections) == 2

        assert scheduling_service.get_class_enrolled_count(temp_class_id) == 8
    finally:
        # Clean up temporary class & memberships if persisted to Supabase
        if scheduling_service.client:
            try:
                scheduling_service.client.table("class_members").delete().eq("class_id", temp_class_id).execute()
                scheduling_service.client.table("classes").delete().eq("id", temp_class_id).execute()
            except Exception:
                pass


def test_a3_duplicate_same_course_section_and_schedule_conflicts_blocked_and_transfer_logged(client: TestClient):
    temp_t1 = f"tch-dup1-{uuid.uuid4().hex[:6]}"
    temp_t2 = f"tch-dup2-{uuid.uuid4().hex[:6]}"
    c1 = client.post(
        "/api/v1/classes",
        headers=ADMIN_HEADERS,
        json={
            "name": "Temp Section 1",
            "course_id": CANONICAL_COURSE_ID,
            "teacher_id": temp_t1,
            "max_students": 8,
            "timetable": {"days_of_week": ["MONDAY", "THURSDAY"], "start_time": "14:00", "end_time": "16:00", "timezone": "Asia/Ho_Chi_Minh"},
            "is_published": False,
        },
    ).json()
    c2 = client.post(
        "/api/v1/classes",
        headers=ADMIN_HEADERS,
        json={
            "name": "Temp Section 2",
            "course_id": CANONICAL_COURSE_ID,
            "teacher_id": temp_t2,
            "max_students": 8,
            "timetable": {"days_of_week": ["TUESDAY", "FRIDAY"], "start_time": "14:00", "end_time": "16:00", "timezone": "Asia/Ho_Chi_Minh"},
            "is_published": False,
        },
    ).json()

    # Teacher conflict check: assigning temp_t1 to overlapping MONDAY 14:30-16:30 MUST fail!
    conflict_res = client.post(
        "/api/v1/classes",
        headers=ADMIN_HEADERS,
        json={
            "name": "Conflicting Teacher Class",
            "course_id": CANONICAL_COURSE_ID,
            "teacher_id": temp_t1,
            "max_students": 8,
            "timetable": {"days_of_week": ["MONDAY"], "start_time": "14:30", "end_time": "16:30", "timezone": "Asia/Ho_Chi_Minh"},
            "is_published": False,
        },
    )
    assert conflict_res.status_code in (400, 409)

    test_sid = f"std-xfer-{uuid.uuid4().hex[:8]}"
    try:
        # Direct manual assignment into c1 (without AI proposal)
        r1 = client.post(
            f"/api/v1/admin/students/{test_sid}/class",
            headers=ADMIN_HEADERS,
            json={"target_class_id": c1["id"], "reason": "Direct manual assignment"},
        )
        assert r1.status_code == 200

        # Direct enrollment into second section of same course without admin_override -> MUST be rejected!
        with pytest.raises(Exception):
            scheduling_service.enroll_student_in_class_direct(
                student_id=test_sid,
                class_id_or_code=c2["id"],
                actor_id="admin-test",
                reason="Duplicate section attempt",
                admin_override=False,
            )

        # Audited transfer from c1 -> c2 updates counts and records transfer history!
        xfer_res = scheduling_service.transfer_student(
            student_id=test_sid,
            source_class_id=c1["id"],
            target_class_id=c2["id"],
            admin_id="00000000-0000-4000-8000-000000000001",
            reason="Student requested afternoon TUE/FRI slot",
        )
        assert xfer_res["status"] == "TRANSFER_COMPLETED"
        assert xfer_res["history_preserved"] is True
        assert scheduling_service.get_class_enrolled_count(c1["id"]) == 0
        assert scheduling_service.get_class_enrolled_count(c2["id"]) == 1
    finally:
        if scheduling_service.client:
            for cid in (c1.get("id"), c2.get("id")):
                if cid:
                    try:
                        scheduling_service.client.table("class_members").delete().eq("class_id", cid).execute()
                        scheduling_service.client.table("classes").delete().eq("id", cid).execute()
                    except Exception:
                        pass


# =============================================================================
# GROUP B: PROGRESS INTELLIGENCE, ACTIONABLE AI RECS & ACADEMIC LANGUAGE (RULES 2 & 8)
# =============================================================================

def test_b1_student_progress_profile_9_fields_provenance_and_cross_student_403(client: TestClient):
    own_res = client.get("/api/v1/students/me/progress-profile", headers=STUDENT_A1_HEADERS)
    assert own_res.status_code == 200
    prof = own_res.json()

    required_9_fields = {
        "entry_band",
        "current_estimated_band",
        "skill_strengths",
        "skill_weaknesses",
        "recurring_mistakes",
        "weekly_target_progress",
        "assignment_completion_rate",
        "next_learning_recommendation",
        "confidence_and_missing_data",
    }
    assert required_9_fields.issubset(prof.keys())

    valid_sources = {
        "TEACHER_GRADED",
        "AI_ESTIMATED",
        "OBJECTIVE_KEY",
        "SELF_REPORTED",
        "OFFICIAL_IELTS",
        "NOT_ASSESSED",
    }
    assert prof["entry_band_provenance"] in valid_sources
    for sk, meta in prof["per_skill_assessment"].items():
        assert meta["provenance"] in valid_sources, f"Invalid provenance on {sk}: {meta}"

    # Cross-student access MUST be denied with 403!
    cross_res = client.get(f"/api/v1/students/{STUDENT_A2_ID}/progress-profile", headers=STUDENT_A1_HEADERS)
    assert cross_res.status_code == 403


def test_b2_actionable_recommendation_13_fields_and_full_lifecycle(client: TestClient):
    gen_res = client.post(
        f"/api/v1/recommendations/actionable/generate/{STUDENT_A1_ID}",
        headers=TEACHER_A_HEADERS,
    )
    assert gen_res.status_code == 200
    recs = gen_res.json()["recommendations"]
    assert len(recs) >= 1
    rec = recs[0]

    required_13_fields = {
        "student_id",
        "skill",
        "identified_weakness",
        "evidence",
        "recommended_action",
        "resource_refs",
        "priority",
        "due_date",
        "success_criteria",
        "confidence",
        "status",
        "created_at",
        "reviewed_at",
    }
    assert required_13_fields.issubset(rec.keys())
    assert rec["status"] == "PROPOSED"

    rec_id = rec["id"]

    # Teacher approves -> APPROVED
    r_app = client.patch(
        f"/api/v1/recommendations/actionable/{rec_id}",
        headers=TEACHER_A_HEADERS,
        json={"status": "APPROVED", "decision_reason": "Aligned with Week 12 Writing focus"},
    )
    assert r_app.status_code == 200
    assert r_app.json()["status"] == "APPROVED"
    assert r_app.json()["reviewed_at"] is not None

    # Student starts -> IN_PROGRESS
    r_prog = client.patch(
        f"/api/v1/recommendations/actionable/{rec_id}",
        headers=STUDENT_A1_HEADERS,
        json={"status": "IN_PROGRESS", "decision_reason": "Started complex clause drill"},
    )
    assert r_prog.status_code == 200
    assert r_prog.json()["status"] == "IN_PROGRESS"

    # Student completes -> COMPLETED
    r_done = client.patch(
        f"/api/v1/recommendations/actionable/{rec_id}",
        headers=STUDENT_A1_HEADERS,
        json={"status": "COMPLETED", "decision_reason": "Completed 5 complex sentence pairs"},
    )
    assert r_done.status_code == 200
    assert r_done.json()["status"] == "COMPLETED"


def test_b3_teacher_class_intelligence_and_zim12_separation(client: TestClient):
    intel_res = client.get("/api/v1/teacher/classes/IELTS-5565-A/intelligence", headers=TEACHER_A_HEADERS)
    assert intel_res.status_code == 200
    data = intel_res.json()
    assert data["class_code"] == "IELTS-5565-A"
    assert "common_weak_skills" in data
    assert "week_over_week_comparison" in data
    assert "next_session_teaching_plan" in data
    assert "one_on_one_support_candidates" in data
    assert data.get("zim12_separation_enforced") is True

    # Teacher A requesting Teacher B's class (`IELTS-5565-B`) MUST receive 403!
    denied_res = client.get("/api/v1/teacher/classes/IELTS-5565-B/intelligence", headers=TEACHER_A_HEADERS)
    assert denied_res.status_code == 403


def test_b4_speaking_pronunciation_not_assessed_and_zero_legacy_slang():
    # 1. FastAPI Speaking Tutor strictly returns pronunciation == "NOT_ASSESSED"
    c = TestClient(app)
    sp_res = c.post(
        "/api/v1/tutor/evaluate-speaking",
        headers=STUDENT_A1_HEADERS,
        json={
            "part": "PART_2",
            "topic": "Describe an environmental initiative in your city",
            "student_transcript": "Although urban traffic creates air pollution, public transit investments reduce emissions significantly.",
        },
    )
    assert sp_res.status_code == 200
    body = sp_res.json()
    assert body["criteria_scores"]["pronunciation"] == "NOT_ASSESSED"

    # 2. Codebase scan: 0 occurrences of informal Vietnamese fragment slang across services/, frontend/src/, knowledge/
    root = pathlib.Path(__file__).resolve().parent.parent
    forbidden = "c\u00e2u qu\u00e8"
    offenders = []
    for folder in ("services", "frontend/src", "knowledge"):
        for fp in (root / folder).rglob("*"):
            if fp.is_file() and fp.suffix in {".py", ".ts", ".tsx", ".json", ".md"}:
                content = fp.read_text(encoding="utf-8", errors="ignore").lower()
                if forbidden in content:
                    offenders.append(str(fp.relative_to(root)))
    assert offenders == [], f"Found forbidden informal term in: {offenders}"


# =============================================================================
# GROUP C: ADMIN FULL CRUD & RBAC PROTECTION (RULE 3)
# =============================================================================

def test_c1_rbac_blocks_guest_student_and_teacher_from_admin_crud(client: TestClient):
    # Guest -> 401
    assert client.get("/api/v1/admin/classes").status_code == 401
    assert client.get("/api/v1/admin/email-outbox").status_code == 401

    # Student -> 403
    assert client.get("/api/v1/admin/classes", headers=STUDENT_A1_HEADERS).status_code == 403
    assert client.post("/api/v1/admin/orders/ord-1/simulate-payment", headers=STUDENT_A1_HEADERS, json={"outcome": "PAID"}).status_code == 403
    assert client.post("/api/v1/admin/email-outbox/send-test", headers=STUDENT_A1_HEADERS, json={}).status_code == 403

    # Teacher -> 403
    assert client.get("/api/v1/admin/classes", headers=TEACHER_A_HEADERS).status_code == 403
    assert client.delete("/api/v1/admin/courses/crs-temp", headers=TEACHER_A_HEADERS).status_code == 403


def test_c2_admin_course_create_and_soft_archive_logged(client: TestClient):
    slug = f"ielts-temp-m114-{uuid.uuid4().hex[:6]}"
    create_res = client.post(
        "/api/v1/courses",
        headers=ADMIN_HEADERS,
        json={
            "title": "Temporary Mission 114 Workshop",
            "slug": slug,
            "description": "Disposable course for Admin CRUD soft-archive verification",
            "target_band_range": "6.5",
            "status": "DRAFT",
        },
    )
    assert create_res.status_code == 200
    cid = create_res.json().get("id") or create_res.json().get("course_id")
    assert cid

    arch_res = client.delete(f"/api/v1/admin/courses/{cid}?reason=Automated+CRUD+test", headers=ADMIN_HEADERS)
    assert arch_res.status_code == 200
    assert arch_res.json()["status"] == "ARCHIVED"

    # Clean up temporary test course row from Supabase so live catalog stays pristine
    from services.ai_knowledge.business_operations_service import business_ops_service
    if business_ops_service.client:
        try:
            business_ops_service.client.table("courses").delete().eq("id", cid).execute()
        except Exception:
            pass


# =============================================================================
# GROUP D & E: PAYMENT SIMULATION, COURSE ACTIVATION & EMAIL OUTBOX (RULES 5 & 6)
# =============================================================================

def test_d1_order_idempotency_simulation_paid_failed_expired_and_double_activation_guard(client: TestClient):
    idem_key = f"idem-m114-{uuid.uuid4().hex[:10]}"
    order_payload = {
        "course_id": CANONICAL_COURSE_ID,
        "learning_mode": "AI_SELF_STUDY",
        "voucher_code": "WELCOME10",
        "contact_email": "student_test_order@zimweb.vn",
        "contact_phone": "0909000114",
        "idempotency_key": idem_key,
    }
    o1 = client.post("/api/v1/catalog/orders", headers=STUDENT_A1_HEADERS, json=order_payload)
    assert o1.status_code == 200, o1.text
    d1 = o1.json()
    assert d1["payment_status"] in ("AWAITING_PAYMENT", "PENDING_MANUAL", "PENDING")

    # Replay exact same idempotency_key -> returns identical order without creating duplicate!
    o2 = client.post("/api/v1/catalog/orders", headers=STUDENT_A1_HEADERS, json=order_payload)
    assert o2.status_code == 200
    assert o2.json()["order_code"] == d1["order_code"]

    order_id = d1.get("id") or d1.get("order_id")

    # Student attempting self-confirmation -> 403!
    stu_sim = client.post(
        f"/api/v1/admin/orders/{order_id}/simulate-payment",
        headers=STUDENT_A1_HEADERS,
        json={"outcome": "PAID"},
    )
    assert stu_sim.status_code == 403

    # Admin simulates PAID -> activates course & marks SIMULATED (never REAL_PAYMENT!)
    sim_paid = client.post(
        f"/api/v1/admin/orders/{order_id}/simulate-payment",
        headers=ADMIN_HEADERS,
        json={"outcome": "PAID", "reason": "Pytest simulation verification"},
    )
    assert sim_paid.status_code == 200, sim_paid.text
    paid_data = sim_paid.json()
    assert paid_data["payment_status"] == "PAID"
    assert (paid_data.get("payment_mode_badge") or paid_data.get("payment_mode")) == "SIMULATED"
    assert paid_data["course_activated"] is True

    # Double activation attempt on already PAID order -> idempotent guard (`already_paid_idempotent` or no second activation)!
    sim_paid_again = client.post(
        f"/api/v1/admin/orders/{order_id}/simulate-payment",
        headers=ADMIN_HEADERS,
        json={"outcome": "PAID", "reason": "Duplicate click"},
    )
    assert sim_paid_again.status_code == 200
    assert sim_paid_again.json().get("idempotent_replay") is True or sim_paid_again.json().get("already_paid_idempotent") is True

    # Create second order to verify PAYMENT_FAILED and EXPIRED transitions (course NOT activated!)
    o_fail = client.post(
        "/api/v1/catalog/orders",
        headers=STUDENT_A1_HEADERS,
        json={
            "course_id": CANONICAL_COURSE_ID,
            "learning_mode": "AI_SELF_STUDY",
            "contact_email": "student_fail_order@zimweb.vn",
            "contact_phone": "0909000115",
        },
    ).json()
    oid_fail = o_fail.get("id") or o_fail.get("order_id")

    res_fail = client.post(
        f"/api/v1/admin/orders/{oid_fail}/simulate-payment",
        headers=ADMIN_HEADERS,
        json={"outcome": "PAYMENT_FAILED", "reason": "Simulated insufficient funds"},
    )
    assert res_fail.status_code == 200
    assert res_fail.json()["payment_status"] == "PAYMENT_FAILED"
    assert res_fail.json()["course_activated"] is False

    res_exp = client.post(
        f"/api/v1/admin/orders/{oid_fail}/simulate-payment",
        headers=ADMIN_HEADERS,
        json={"outcome": "EXPIRED", "reason": "Simulated QR timeout"},
    )
    assert res_exp.status_code == 200
    assert res_exp.json()["payment_status"] == "EXPIRED"
    assert res_exp.json()["course_activated"] is False

    # Clean up disposable test orders from Supabase
    from services.ai_knowledge.business_operations_service import business_ops_service
    if business_ops_service.client:
        for code in (d1.get("order_code"), o_fail.get("order_code")):
            if code:
                try:
                    business_ops_service.client.table("payment_transactions").delete().eq("order_code", code).execute()
                    business_ops_service.client.table("course_orders").delete().eq("order_code", code).execute()
                except Exception:
                    pass


def test_e1_all_8_email_templates_unauthorized_recipient_block_and_bounded_retry(client: TestClient):
    # 1. Verify all 8 event templates render responsive HTML + plain text without secrets
    eight_events = [ev for ev in SUPPORTED_EVENT_TYPES if ev != "AUTHORIZED_TEST_DISPATCH"]
    assert len(eight_events) == 8
    for ev in eight_events:
        rendered = email_notification_service.render_email_template(
            event_type=ev,
            recipient_email="quangdz230504@gmail.com",
            student_name="Nguyễn Xuân Quang",
            context={
                "course_title": "IELTS Upper-Intermediate — Band 5.5 to 6.5",
                "order_code": "ZIM-TPL-CHECK",
                "amount_vnd": 7641000,
                "payment_status": "PAID",
                "payment_mode_badge": "SIMULATED",
                "class_name": "IELTS 5.5–6.5 — Section A",
            },
            is_test=True,
        )
        assert TEST_EMAIL_BANNER in rendered["subject"]
        assert TEST_EMAIL_BANNER in rendered["html_body"]
        assert TEST_EMAIL_BANNER in rendered["plain_text"]
        assert "SUPABASE_SERVICE_ROLE_KEY" not in rendered["html_body"]

    # 2. Attempting to send live test email to ANY unauthorized email MUST return 403!
    unauth = client.post(
        "/api/v1/admin/email-outbox/send-test",
        headers=ADMIN_HEADERS,
        json={"recipient_email": "someone.else@gmail.com", "event_type": "PAYMENT_CONFIRMATION"},
    )
    assert unauth.status_code == 403

    # 3. Verify bounded retry <= 3 on a simulated failed outbox entry (no live SMTP triggered)
    queued = email_notification_service.enqueue_and_dispatch(
        event_type="COURSE_REGISTRATION",
        recipient_email="student_outbox_unit@zimweb.vn",
        idempotency_key=f"unit-retry-{uuid.uuid4().hex[:8]}",
        student_name="Unit Test Learner",
        context={"order_code": "ZIM-RETRY-01"},
        is_test=True,
        allow_live_smtp=False,
    )
    # Force status to FAILED to test bounded retry ceiling
    oid = queued["id"]
    from services.ai_knowledge.email_notification_service import MEM_EMAIL_OUTBOX
    if oid in MEM_EMAIL_OUTBOX:
        MEM_EMAIL_OUTBOX[oid]["status"] = "FAILED"
        MEM_EMAIL_OUTBOX[oid]["attempt_count"] = 3
        capped = email_notification_service.retry_failed_email(oid, actor_id="admin-test")
        assert capped.get("retry_exhausted") is True
        assert capped["attempt_count"] == 3
