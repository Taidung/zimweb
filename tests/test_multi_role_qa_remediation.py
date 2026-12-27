"""Regression tests for the 5-Phase Multi-Role QA, UX Audit & Product Optimization remediation."""

from __future__ import annotations

import pytest
from fastapi.testclient import TestClient

import services.ai_knowledge.app as app_module
import services.ai_knowledge.practice_studio_service as practice_svc
from services.ai_knowledge.activation_service import ActivationService
from services.ai_knowledge.app import app
from services.ai_knowledge.assessment_engine import assessment_engine
from services.ai_knowledge.auth_service import get_current_user, require_admin, require_student, require_teacher
from services.ai_knowledge.business_operations_service import MEM_COURSE_ORDERS
from services.ai_knowledge.consultation_service import ConsultationChatRequest, process_consultation_message
from services.ai_knowledge.models import UserProfile
from services.ai_knowledge.permission_policy import AgentPermissionError

client = TestClient(app)

STUDENT_USER = UserProfile(
    id="qa_student_unit",
    email="qa_student@zimweb.vn",
    email_verified=True,
    full_name="QA Student",
    roles=["student"],
)
TEACHER_SYNTH = UserProfile(
    id="usr_teacher_qa",
    email="qa_teacher@zimweb.vn",
    email_verified=True,
    full_name="QA Teacher",
    roles=["teacher"],
)
TEACHER_UNASSIGNED_UUID = UserProfile(
    id="22222222-2222-4222-8222-222222222222",
    email="unassigned_teacher@zimweb.vn",
    email_verified=True,
    full_name="Unassigned Teacher",
    roles=["teacher"],
)
ADMIN_USER = UserProfile(
    id="33333333-3333-4333-8333-333333333333",
    email="qa_admin@zimweb.vn",
    email_verified=True,
    full_name="QA Admin",
    roles=["admin"],
)


@pytest.fixture(autouse=True)
def clean_overrides():
    app.dependency_overrides.clear()
    yield
    app.dependency_overrides.clear()


def test_01_listening_practice_sets_zero_leak_and_objective_scoring(monkeypatch):
    monkeypatch.setattr(practice_svc, "record_ai_practice_outcome", lambda **kwargs: True)
    app.dependency_overrides[get_current_user] = lambda: STUDENT_USER
    res = client.get("/api/v1/practice/listening/sets")
    assert res.status_code == 200
    sets = res.json()["sets"]
    assert len(sets) >= 2
    first = sets[0]
    assert "acceptable_answers" not in str(first)
    assert "correct_option" not in str(first)

    sub = client.post(
        "/api/v1/practice/listening/submit",
        json={
            "set_id": "lis-set-sec1-housing",
            "answers": {"lis1-q1": "195", "lis1-q2": "B", "lis1-q3": "C"},
            "duration_seconds": 180,
        },
    )
    assert sub.status_code == 200
    body = sub.json()
    assert body["score"] == 3
    assert body["total"] == 3
    assert body["provenance"] == "OBJECTIVE_KEY"
    assert len(body["results"]) == 3


def test_02_reading_practice_sets_and_evidence_after_submit(monkeypatch):
    monkeypatch.setattr(practice_svc, "record_ai_practice_outcome", lambda **kwargs: True)
    app.dependency_overrides[get_current_user] = lambda: STUDENT_USER
    res = client.get("/api/v1/practice/reading/sets")
    assert res.status_code == 200
    sets = res.json()["sets"]
    assert len(sets) >= 2
    assert "correct_option" not in str(sets[0])

    sub = client.post(
        "/api/v1/practice/reading/submit",
        json={
            "set_id": "rdg-set-green-roofs",
            "answers": {"rdg1-q1": "FALSE", "rdg1-q2": "NOT GIVEN", "rdg1-q3": "40", "rdg1-q4": "B"},
            "duration_seconds": 240,
        },
    )
    assert sub.status_code == 200
    body = sub.json()
    assert body["score"] == 4
    assert body["total"] == 4
    assert body["provenance"] == "OBJECTIVE_KEY"
    assert body["results"][0].get("evidence_quote")


def test_03_mistake_patch_rbac_and_response():
    res_unauth = client.patch("/api/v1/student/mistakes/mst-test-1", json={"resolved": True})
    assert res_unauth.status_code in (401, 403)

    app.dependency_overrides[require_student] = lambda: STUDENT_USER
    res = client.patch("/api/v1/student/mistakes/mst-test-1", json={"resolved": True})
    assert res.status_code == 200
    assert res.json()["id"] == "mst-test-1"
    assert res.json()["resolved"] is True


def test_04_speaking_placement_honesty_never_fabricates_transcript():
    form = assessment_engine.generate_or_resume_form(student_id="qa_spk_guest", force_new=True)
    spk_questions = form["sections"]["speaking"]["questions"]
    assert len(spk_questions) >= 1
    q_code = spk_questions[0]["question_code"]

    # Too-short placeholder with audio flag must remain NOT_ASSESSED
    short_eval = assessment_engine.submit_form(
        form_id=form["form_id"],
        student_id="qa_spk_guest",
        responses={q_code: "Audio recorded"},
        speaking_consent=True,
        speaking_audio_present=True,
    )
    assert short_eval["scores"]["speaking_status"] == "NOT_ASSESSED"
    assert short_eval["section_results"]["speaking"]["band"] == "NOT_ASSESSED"

    # Real >= 8 word response scores non-pronunciation rubrics while keeping pronunciation NOT_ASSESSED
    form2 = assessment_engine.generate_or_resume_form(student_id="qa_spk_guest_2", force_new=True)
    spk_q2 = form2["sections"]["speaking"]["questions"][0]
    long_eval = assessment_engine.submit_form(
        form_id=form2["form_id"],
        student_id="qa_spk_guest_2",
        responses={
            spk_q2["question_code"]: (
                "I live in Hanoi with my family and I really enjoy reading books in quiet cafes "
                "near Hoan Kiem Lake on Sunday mornings because it helps me relax."
            )
        },
        speaking_consent=True,
        speaking_audio_present=True,
    )
    spk_sec = long_eval["section_results"]["speaking"]
    assert spk_sec["status"] == "ASSESSED"
    assert spk_sec["evaluations"][0]["rubric_breakdown"]["pronunciation"] == "NOT_ASSESSED"


def test_05_progress_profile_contract_and_valid_provenances():
    app.dependency_overrides[get_current_user] = lambda: STUDENT_USER
    res = client.get("/api/v1/students/me/progress-profile")
    assert res.status_code == 200
    data = res.json()

    assert not isinstance(data.get("current_estimated_band"), dict)
    assert not isinstance(data.get("entry_band"), dict)
    assert not isinstance(data.get("assignment_completion_rate"), dict)
    per_skill = data["per_skill_assessment"]
    valid_provs = {"TEACHER_GRADED", "AI_ESTIMATED", "OBJECTIVE_KEY", "SELF_REPORTED", "OFFICIAL_IELTS", "NOT_ASSESSED"}
    for sk in ("listening", "reading", "writing", "speaking"):
        assert sk in per_skill
        assert per_skill[sk]["provenance"] in valid_provs

    assert "Chapter 1, p. 18" not in str(data)


def test_06_teacher_classes_interventions_and_grading_rbac():
    # Unassigned real UUID teacher must be isolated from another cohort (403)
    app.dependency_overrides[require_teacher] = lambda: TEACHER_UNASSIGNED_UUID
    denied_res = client.get("/api/v1/teacher/classes/IELTS-5565-A/interventions")
    assert denied_res.status_code == 403

    # Synthetic unit test teacher validates endpoints end-to-end
    app.dependency_overrides[require_teacher] = lambda: TEACHER_SYNTH
    cls_res = client.get("/api/v1/teacher/classes")
    assert cls_res.status_code == 200
    assert "classes" in cls_res.json()

    iv_res = client.get("/api/v1/teacher/classes/IELTS-5565-A/interventions")
    assert iv_res.status_code == 200
    assert "interventions" in iv_res.json()

    grade_res = client.post(
        "/api/v1/teacher/submissions/sub-qa-1/grade",
        json={
            "student_id": STUDENT_USER.id,
            "class_id": "IELTS-5565-A",
            "approved_band": 6.5,
            "audited_reason": "QA Teacher verified rubric",
            "teacher_comment": "Good Task Response.",
        },
    )
    assert grade_res.status_code == 200
    assert grade_res.json()["status"] == "GRADED"
    assert grade_res.json()["approved_band"] == 6.5


def test_07_admin_paid_gate_and_operations_summary(tmp_path, monkeypatch):
    svc = ActivationService(db_path=tmp_path / "qa_act.sqlite3")
    monkeypatch.setattr(app_module, "activation_service", svc)
    app.dependency_overrides[require_admin] = lambda: ADMIN_USER

    unpaid_code = "ZIM-QA-UNPAID-1"
    paid_code = "ZIM-QA-PAID-1"
    MEM_COURSE_ORDERS[unpaid_code] = {"order_code": unpaid_code, "payment_status": "PENDING_MANUAL"}
    MEM_COURSE_ORDERS[paid_code] = {"order_code": paid_code, "payment_status": "PAID"}
    try:
        bad_res = client.post(
            f"/api/v1/admin/orders/{unpaid_code}/issue-activation-code",
            json={"student_email": "unpaid@zimweb.vn", "course_id": "caaaaaaa-5565-4444-8888-556555655565"},
        )
        assert bad_res.status_code == 400
        assert "PAID" in bad_res.json()["detail"]

        ok_res = client.post(
            f"/api/v1/admin/orders/{paid_code}/issue-activation-code",
            json={"student_email": "paid@zimweb.vn", "course_id": "caaaaaaa-5565-4444-8888-556555655565"},
        )
        assert ok_res.status_code == 200
        assert ok_res.json()["activation_code"].startswith("ZIM-ACT-")
    finally:
        MEM_COURSE_ORDERS.pop(unpaid_code, None)
        MEM_COURSE_ORDERS.pop(paid_code, None)

    sum_res = client.get("/api/v1/admin/operations/summary")
    assert sum_res.status_code == 200
    summary = sum_res.json()
    assert summary["rls_tables_total"] == 61
    assert summary["rls_tables_enabled"] == 61
    assert summary["rls_policies_total"] == 111
    assert summary["storage_buckets_total"] == 4


def test_08_admission_agent_has_no_deprecated_ai_self_study_in_pricing():
    res = process_consultation_message(ConsultationChatRequest(message="Học phí khóa IELTS 5.5-6.5 bao nhiêu?"))
    assert "AI Self-Study" not in (res.reply or "")
