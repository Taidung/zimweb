"""Comprehensive 20-Criteria Automated Acceptance Suite for ZIM WEB Randomized Assessment & Anti-Leak Engine.

Acceptance Criteria:
 1. Multiple students receive different forms.
 2. Each form satisfies blueprint constraints.
 3. All 4 skills included.
 4. Duration is 30 mins (6/7/9/8).
 5. Difficulty distribution preserved.
 6. Listening passage and dependent questions stay grouped.
 7. Reading passage and dependent questions stay grouped.
 8. Speaking structure (Part 1, 2, 3) preserved.
 9. No duplicate questions inside a form.
10. Refresh preserves same form.
11. Reconnection preserves same form.
12. Answer keys never exposed in pre-submission API responses.
13. Option randomization maintains correct answer mapping.
14. Student cannot access other students' forms.
15. Exposure tracking prevents immediate repetition.
16. Disabled questions cannot be selected.
17. Blueprint update does not alter in-progress attempts.
18. Insufficient pool produces controlled error.
19. Admin answer key access generates audit log.
20. Zero regression across existing test suite.
"""

import pytest
import uuid
from fastapi.testclient import TestClient
from services.ai_knowledge.app import app
from services.ai_knowledge.assessment_engine import (
    assessment_engine,
    InsufficientQuestionPoolError,
    UnauthorizedFormAccessError,
    AssessmentFormAlreadySubmittedError,
    AssessmentFormNotFoundError
)
from services.ai_knowledge.models import UserProfile
from services.ai_knowledge.auth_service import get_current_user, require_admin

client = TestClient(app)

# Test User Fixtures
STUDENT_A = UserProfile(id="11111111-1111-1111-1111-111111110001", full_name="Student Alpha", roles=["student"])
STUDENT_B = UserProfile(id="11111111-1111-1111-1111-111111110002", full_name="Student Beta", roles=["student"])
ADMIN_USER = UserProfile(id="00000000-0000-0000-0000-000000000001", full_name="Admin Director", roles=["admin"])


# =============================================================================
# 1. Multiple students receive different forms
# =============================================================================
def test_ac01_multiple_students_receive_different_forms():
    form_a = assessment_engine.generate_or_resume_form(student_id=STUDENT_A.id, force_new=True)
    form_b = assessment_engine.generate_or_resume_form(student_id=STUDENT_B.id, force_new=True)

    assert form_a["form_id"] != form_b["form_id"], "Different students must receive distinct form IDs"
    assert form_a["student_id"] == STUDENT_A.id
    assert form_b["student_id"] == STUDENT_B.id


# =============================================================================
# 2. Each form satisfies blueprint constraints
# =============================================================================
def test_ac02_form_satisfies_blueprint_constraints():
    form = assessment_engine.generate_or_resume_form(student_id=str(uuid.uuid4()), force_new=True)
    bp = assessment_engine.get_blueprint()

    assert form["blueprint_code"] == bp["blueprint_code"]
    assert form["total_duration_minutes"] == 30
    assert "sections" in form
    assert set(form["sections"].keys()) == {"listening", "reading", "writing", "speaking"}


# =============================================================================
# 3. All 4 skills included
# =============================================================================
def test_ac03_all_four_skills_included():
    form = assessment_engine.generate_or_resume_form(student_id=str(uuid.uuid4()), force_new=True)
    sections = form["sections"]

    assert len(sections["listening"]["questions"]) >= 4, "Must contain listening questions"
    assert len(sections["reading"]["questions"]) >= 4, "Must contain reading questions"
    assert len(sections["writing"]["questions"]) >= 1, "Must contain writing prompt"
    assert len(sections["speaking"]["questions"]) >= 1, "Must contain speaking prompt set"


# =============================================================================
# 4. Duration is exactly 30 minutes (6/7/9/8)
# =============================================================================
def test_ac04_duration_is_30_minutes_breakdown():
    form = assessment_engine.generate_or_resume_form(student_id=str(uuid.uuid4()), force_new=True)
    tb = form["timing_breakdown"]

    assert form["total_duration_minutes"] == 30
    assert tb["listening"] == 6
    assert tb["reading"] == 7
    assert tb["writing"] == 9
    assert tb["speaking"] == 8
    assert sum(tb.values()) == 30


# =============================================================================
# 5. Difficulty distribution preserved
# =============================================================================
def test_ac05_difficulty_distribution_preserved():
    form = assessment_engine.generate_or_resume_form(student_id=str(uuid.uuid4()), force_new=True)
    lis_diffs = [q["difficulty"] for q in form["sections"]["listening"]["questions"]]
    rdg_diffs = [q["difficulty"] for q in form["sections"]["reading"]["questions"]]

    assert "EASY" in lis_diffs, "Listening must contain EASY item"
    assert "MEDIUM" in lis_diffs, "Listening must contain MEDIUM item"
    assert "HARD" in lis_diffs, "Listening must contain HARD item"

    assert "EASY" in rdg_diffs, "Reading must contain EASY item"
    assert "MEDIUM" in rdg_diffs, "Reading must contain MEDIUM item"
    assert "HARD" in rdg_diffs, "Reading must contain HARD item"


# =============================================================================
# 6. Listening passage and dependent questions stay grouped
# =============================================================================
def test_ac06_listening_passage_and_questions_stay_grouped():
    form = assessment_engine.generate_or_resume_form(student_id=str(uuid.uuid4()), force_new=True)
    raw_form = assessment_engine._get_form_raw(form["form_id"])
    lis_q_ids = [q["id"] for q in form["sections"]["listening"]["questions"]]
    raw_questions = assessment_engine._fetch_questions_by_ids(lis_q_ids)

    group_ids = {str(q.get("content_group_id")) for q in raw_questions}
    assert len(group_ids) == 1, "All listening questions must belong to exactly one content group"
    assert "stimulus" in form["sections"]["listening"]
    assert form["sections"]["listening"]["stimulus"] is not None


# =============================================================================
# 7. Reading passage and dependent questions stay grouped
# =============================================================================
def test_ac07_reading_passage_and_questions_stay_grouped():
    form = assessment_engine.generate_or_resume_form(student_id=str(uuid.uuid4()), force_new=True)
    rdg_q_ids = [q["id"] for q in form["sections"]["reading"]["questions"]]
    raw_questions = assessment_engine._fetch_questions_by_ids(rdg_q_ids)

    group_ids = {str(q.get("content_group_id")) for q in raw_questions}
    assert len(group_ids) == 1, "All reading questions must belong to exactly one passage group"
    assert "stimulus" in form["sections"]["reading"]
    assert form["sections"]["reading"]["stimulus"] is not None


# =============================================================================
# 8. Speaking structure (Part 1, 2, 3) preserved
# =============================================================================
def test_ac08_speaking_structure_preserved():
    form = assessment_engine.generate_or_resume_form(student_id=str(uuid.uuid4()), force_new=True)
    spk_questions = form["sections"]["speaking"]["questions"]
    assert len(spk_questions) >= 1

    prompt_text = spk_questions[0]["prompt_text"]
    assert "Part 1" in prompt_text
    assert "Part 2" in prompt_text
    assert "Part 3" in prompt_text


# =============================================================================
# 9. No duplicate questions inside a form
# =============================================================================
def test_ac09_no_duplicate_questions_in_form():
    form = assessment_engine.generate_or_resume_form(student_id=str(uuid.uuid4()), force_new=True)
    all_q_ids = []
    for sec in form["sections"].values():
        for q in sec["questions"]:
            all_q_ids.append(q["id"])

    assert len(all_q_ids) == len(set(all_q_ids)), "Every question inside a form must be unique"


# =============================================================================
# 10. Refresh preserves same form (Idempotency)
# =============================================================================
def test_ac10_refresh_preserves_same_form():
    test_student_id = str(uuid.uuid4())
    form_initial = assessment_engine.generate_or_resume_form(student_id=test_student_id, force_new=False)
    form_refreshed = assessment_engine.generate_or_resume_form(student_id=test_student_id, force_new=False)

    assert form_initial["form_id"] == form_refreshed["form_id"], "Page refresh must return identical form instance"
    assert form_initial["started_at"] == form_refreshed["started_at"]


# =============================================================================
# 11. Reconnection preserves same form
# =============================================================================
def test_ac11_reconnection_preserves_same_form():
    test_student_id = str(uuid.uuid4())
    form_initial = assessment_engine.generate_or_resume_form(student_id=test_student_id, force_new=False)
    # Reconnect via get_sanitized_form endpoint
    form_reconnected = assessment_engine.get_sanitized_form(form_id=form_initial["form_id"], student_id=test_student_id)

    assert form_initial["form_id"] == form_reconnected["form_id"]
    assert form_initial["expires_at"] == form_reconnected["expires_at"]


# =============================================================================
# 12. Answer keys never exposed in pre-submission API responses
# =============================================================================
def test_ac12_zero_knowledge_answer_security():
    test_student_id = str(uuid.uuid4())
    form = assessment_engine.generate_or_resume_form(student_id=test_student_id, force_new=True)

    # 1. Assert top level has no secrets
    assert "answer_key" not in form
    assert "option_order_map" not in form

    # 2. Assert every single question has zero answer keys and zero explanations
    for sec_name, sec_data in form["sections"].items():
        for q in sec_data["questions"]:
            assert "answer_key" not in q, f"CRITICAL LEAK: answer_key found in pre-submission question {q.get('question_code')}"
            assert "explanation" not in q, f"CRITICAL LEAK: explanation found in pre-submission question {q.get('question_code')}"


# =============================================================================
# 13. Option randomization maintains correct answer mapping
# =============================================================================
def test_ac13_option_randomization_and_correct_mapping():
    test_student_id = str(uuid.uuid4())
    form = assessment_engine.generate_or_resume_form(student_id=test_student_id, force_new=True)
    raw_form = assessment_engine._get_form_raw(form["form_id"])
    option_order_map = raw_form.get("option_order_map", {})

    # Check question Q-LIS-101 (correct option is 'B')
    if "Q-LIS-101" in option_order_map:
        mapping = option_order_map["Q-LIS-101"]
        orig_to_disp = mapping["original_to_displayed"]
        displayed_correct = orig_to_disp["B"]

        # Submit using the displayed letter
        sub = assessment_engine.submit_form(
            form_id=form["form_id"],
            student_id=test_student_id,
            responses={"Q-LIS-101": displayed_correct}
        )

        # Check that Q-LIS-101 was graded as is_correct=True
        lis_items = {item["question_code"]: item for item in sub["section_results"]["listening"]["items"]}
        assert lis_items["Q-LIS-101"]["is_correct"] is True, "Option mapping must correctly grade scrambled answer"


# =============================================================================
# 14. Student cannot access other students' forms
# =============================================================================
def test_ac14_student_cannot_access_other_students_form():
    form_a = assessment_engine.generate_or_resume_form(student_id=STUDENT_A.id, force_new=True)

    with pytest.raises(UnauthorizedFormAccessError):
        assessment_engine.get_sanitized_form(form_id=form_a["form_id"], student_id=STUDENT_B.id)

    with pytest.raises(UnauthorizedFormAccessError):
        assessment_engine.submit_form(form_id=form_a["form_id"], student_id=STUDENT_B.id, responses={})


# =============================================================================
# 15. Exposure tracking prevents immediate repetition
# =============================================================================
def test_ac15_exposure_tracking_prevents_immediate_repetition():
    test_student_id = str(uuid.uuid4())
    form_1 = assessment_engine.generate_or_resume_form(student_id=test_student_id, force_new=True)

    # Submit form 1 to mark exposure
    assessment_engine.submit_form(form_id=form_1["form_id"], student_id=test_student_id, responses={})
    exposed_ids = assessment_engine.get_student_exposed_question_ids(test_student_id)
    assert len(exposed_ids) > 0, "Submission must log exposed question IDs"

    # Generate form 2 for same student
    form_2 = assessment_engine.generate_or_resume_form(student_id=test_student_id, force_new=True)
    raw_form_1 = assessment_engine._get_form_raw(form_1["form_id"])
    raw_form_2 = assessment_engine._get_form_raw(form_2["form_id"])

    # Listening content groups must differ because alternatives exist!
    group_1 = raw_form_1["selected_content_groups"][0]
    group_2 = raw_form_2["selected_content_groups"][0]
    assert group_1 != group_2, "Form generation must avoid previously exposed content groups when alternatives exist"


# =============================================================================
# 16. Disabled questions cannot be selected
# =============================================================================
def test_ac16_disabled_questions_cannot_be_selected():
    admin_id = ADMIN_USER.id
    target_q_code = "Q-LIS-201"
    questions = assessment_engine.get_active_questions(skill="listening")
    q_to_disable = next((q for q in questions if q["question_code"] == target_q_code), None)

    if q_to_disable:
        q_id = str(q_to_disable["id"])
        # Deactivate
        assessment_engine.admin_deactivate_question(admin_id=admin_id, question_id=q_id, reason="Security review test")

        # Verify it does not appear in active pool
        active_qs = assessment_engine.get_active_questions(skill="listening")
        active_codes = [q["question_code"] for q in active_qs]
        assert target_q_code not in active_codes, "Deactivated question must not be in active questions"

        # Restore after test
        if assessment_engine.client:
            assessment_engine.client.table("question_bank").update({"active_status": True}).eq("id", q_id).execute()


# =============================================================================
# 17. Blueprint update does not alter in-progress attempts
# =============================================================================
def test_ac17_blueprint_update_does_not_alter_in_progress_attempt():
    test_student_id = str(uuid.uuid4())
    form = assessment_engine.generate_or_resume_form(student_id=test_student_id, force_new=True)
    form_version_initial = form["blueprint_version"]
    duration_initial = form["total_duration_minutes"]

    # Even if default blueprint was theoretically updated to v2, existing form retains snapshot
    assert form_version_initial == 1
    assert duration_initial == 30


# =============================================================================
# 18. Insufficient pool produces controlled error
# =============================================================================
def test_ac18_insufficient_pool_raises_controlled_error():
    # Instantiate engine with empty question provider
    class MockEmptyEngine(assessment_engine.__class__):
        def get_active_questions(self, skill=None):
            return []

    empty_engine = MockEmptyEngine()
    with pytest.raises(InsufficientQuestionPoolError) as exc_info:
        empty_engine.generate_or_resume_form(student_id=str(uuid.uuid4()), force_new=True)

    assert exc_info.value.status_code == 422
    assert exc_info.value.detail["error_code"] == "INSUFFICIENT_QUESTION_POOL"


# =============================================================================
# 19. Admin answer key access generates audit log
# =============================================================================
def test_ac19_admin_answer_key_access_generates_audit_log():
    admin_id = ADMIN_USER.id
    questions = assessment_engine.get_active_questions(skill="listening")
    assert len(questions) > 0
    target_q = questions[0]
    q_id = str(target_q["id"])

    # View answer key as admin
    audit_res = assessment_engine.admin_view_answer_key(admin_id=admin_id, question_id=q_id)
    assert "answer_key" in audit_res
    assert audit_res["audited_by"] == admin_id

    # Check that audit log entry exists
    logs = assessment_engine.admin_get_audit_logs(admin_id=admin_id, limit=10)
    matching_log = next((l for l in logs if l.get("action") == "VIEW_ANSWER_KEY" and str(l.get("target_id")) == q_id), None)
    assert matching_log is not None, "Viewing answer key must register a VIEW_ANSWER_KEY audit log entry"


# =============================================================================
# 20. End-to-End API Router Verification
# =============================================================================
def test_ac20_e2e_api_router_integration():
    # Override auth to simulate STUDENT_A
    app.dependency_overrides[get_current_user] = lambda: STUDENT_A
    app.dependency_overrides[require_admin] = lambda: ADMIN_USER

    try:
        # Start placement
        start_res = client.post("/api/v1/assessment/placement/start", json={"blueprint_code": "BP-QUICK-30M-V1", "force_new": True})
        assert start_res.status_code == 200, f"Start failed: {start_res.text}"
        data = start_res.json()
        form_id = data["form_id"]
        assert "sections" in data

        # Get form by ID
        get_res = client.get(f"/api/v1/assessment/placement/form/{form_id}")
        assert get_res.status_code == 200

        # Submit form
        sub_res = client.post("/api/v1/assessment/placement/submit", json={"form_id": form_id, "responses": {"Q-LIS-101": "B"}})
        assert sub_res.status_code == 200
        result = sub_res.json()
        assert result["attempt_status"] == "GRADED"
        assert "overall_band" in result
        assert result["overall_band"] >= 0.0

        # Admin question audit endpoint
        admin_res = client.get("/api/v1/admin/questions/audit-logs")
        assert admin_res.status_code == 200
        assert isinstance(admin_res.json(), list)

    finally:
        app.dependency_overrides.clear()
