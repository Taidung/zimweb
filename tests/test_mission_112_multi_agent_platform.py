"""Mission 112 Comprehensive Multi-Agent Platform, Skill Registry, RBAC & Evaluation Suite.

Verifies:
1. Exact reproduction & resolution of `"tham khảo giá"` and all 9 mandatory Section 9 scenarios.
2. Versioned Agent Registry (6 agents) and Skill Registry (30 executable skills).
3. Knowledge-Source Inventory & 5-Domain Isolation (ZIM-12 teacher isolation & private student data protection).
4. Role × Agent × Skill × Entity Ownership Matrix (Guest, Student A, Student B, Teacher A, Teacher B, Admin).
5. FastAPI HTTP endpoints (`/api/v1/consultation/chat`, `/api/v1/agents/registry`, `/api/v1/agents/skills`,
   `/api/v1/agents/knowledge-sources`, `/api/v1/agents/invoke`).
6. Repeatable quantitative evaluation harness persisted to `reports/mission-112/eval-results.json`.
"""

from __future__ import annotations

import json
import statistics
from pathlib import Path
from typing import Dict, Optional

import pytest
from fastapi.testclient import TestClient

from services.ai_knowledge.app import app
from services.ai_knowledge.agent_core import AGENT_SPECIFICATIONS, CONVERSATION_MEMORY, agent_core
from services.ai_knowledge.consultation_service import ConsultationChatRequest, process_consultation_message
from services.ai_knowledge.knowledge_registry import knowledge_registry
from services.ai_knowledge.models import UserProfile
from services.ai_knowledge.permission_policy import (
    SECURITY_AUDIT_EVENTS,
    AgentPermissionError,
    CallerIdentity,
    redact_secrets,
)
from services.ai_knowledge.skill_registry import skill_registry

REPO_ROOT = Path(__file__).resolve().parents[1]
EVAL_DATASET_PATH = REPO_ROOT / "knowledge" / "evaluation" / "mission_112_eval_dataset.json"
EVAL_REPORT_OUT = REPO_ROOT / "reports" / "mission-112" / "eval-results.json"

client = TestClient(app)


# Seeded test identities matching learning_service.py fixtures
USERS: Dict[str, Optional[UserProfile]] = {
    "guest": None,
    "student_a": UserProfile(
        id="usr_student_01",
        full_name="Nguyen Van An",
        email="student_a@zim.vn",
        roles=["student"],
    ),
    "student_b": UserProfile(
        id="usr_student_02",
        full_name="Tran Thi Binh",
        email="student_b@zim.vn",
        roles=["student"],
    ),
    "teacher_a": UserProfile(
        id="usr_teacher_01",
        full_name="Teacher Michael Brown",
        email="teacher_a@zim.vn",
        roles=["teacher"],
    ),
    "teacher_b": UserProfile(
        id="usr_teacher_02",
        full_name="Teacher Sarah Jenkins",
        email="teacher_b@zim.vn",
        roles=["teacher"],
    ),
    "admin": UserProfile(
        id="usr_admin_01",
        full_name="ZIM System Admin",
        email="admin@zim.vn",
        roles=["admin"],
    ),
}


class TestMission112ArchitectureAndRegistries:
    def test_01_six_versioned_agents_and_thirty_skills_registered(self):
        assert len(AGENT_SPECIFICATIONS) == 6
        expected_agents = {
            "admission_agent",
            "ielts_tutor_agent",
            "learning_coach_agent",
            "teacher_assistant_agent",
            "assessment_agent",
            "admin_assistant_agent",
        }
        assert set(AGENT_SPECIFICATIONS.keys()) == expected_agents

        all_skills = skill_registry.list_specs(caller=CallerIdentity.from_user_profile(USERS["admin"]))
        assert len(all_skills) == 30
        domain_counts: Dict[str, int] = {}
        for sk in all_skills:
            domain_counts[sk["domain"]] = domain_counts.get(sk["domain"], 0) + 1
            assert sk["version"] == "1.0.0"
            assert sk["implementation_status"] == "VERIFIED_EXECUTABLE"
            assert len(sk["test_cases"]) >= 1
        assert domain_counts == {
            "ADMISSION": 8,
            "IELTS": 7,
            "LEARNING": 4,
            "TEACHER": 4,
            "ASSESSMENT": 4,
            "ADMIN": 3,
        }

    def test_02_knowledge_source_inventory_covers_all_five_domains_and_six_pdfs(self):
        admin_caller = CallerIdentity.from_user_profile(USERS["admin"])
        manifest = knowledge_registry.get_inventory_manifest(caller=admin_caller)
        assert manifest["source_count"] == 15
        domains = set(manifest["domains"])
        assert domains == {
            "PRODUCT_AND_ADMISSION",
            "IELTS_ACADEMIC",
            "STUDENT_LEARNING",
            "TEACHER_PEDAGOGY",
            "OPERATIONAL_ADMIN",
        }
        pdf_sources = [s for s in manifest["sources"] if s["source_id"].startswith("KS-IELTS-PDF-")]
        assert len(pdf_sources) == 6

        # Guest caller only sees public domains (Product & IELTS Academic), never Teacher or Operational Admin
        guest_caller = CallerIdentity.from_user_profile(None)
        guest_manifest = knowledge_registry.get_inventory_manifest(caller=guest_caller)
        guest_domains = {s["domain"] for s in guest_manifest["sources"]}
        assert guest_domains == {"PRODUCT_AND_ADMISSION", "IELTS_ACADEMIC"}


class TestMission112NineMandatoryScenarios:
    def test_scenario_01_tham_khao_gia_fixed_with_official_pricing(self):
        res = process_consultation_message(ConsultationChatRequest(message="tham khảo giá"))
        assert res.status == "ANSWERED"
        assert res.intent == "PRICING_LOOKUP"
        assert res.agent_id == "admission_agent"
        assert "get_official_pricing" in res.invoked_skills
        # Must show all 6 courses, Hybrid list price, WELCOME10 (-10%), source & timestamp, follow-up
        for price_str in ["3.490.000đ", "4.990.000đ", "6.490.000đ", "8.490.000đ", "10.990.000đ", "13.490.000đ"]:
            assert price_str in res.reply
        assert "WELCOME10" in res.reply
        assert "UTC" in res.reply
        assert len(res.cited_sources) >= 2
        assert len(res.retrieved_facts) == 6
        assert len(res.suggested_prompts) >= 2

    def test_scenarios_02_to_08_public_admission_placement_and_ielts_skills(self):
        # 2. Band 4.5 eligibility
        r2 = process_consultation_message(ConsultationChatRequest(message="Tôi IELTS band 4.5 nên học khóa nào?"))
        assert r2.status == "ANSWERED"
        assert r2.intent == "COURSE_RECOMMENDATION"
        assert "IELTS Intermediate" in r2.reply

        # 3. Course comparison
        r3 = process_consultation_message(ConsultationChatRequest(message="So sánh hai khóa học."))
        assert r3.status == "ANSWERED"
        assert r3.intent == "COURSE_COMPARISON"
        assert "IELTS Foundation" in r3.reply and "IELTS Master" in r3.reply

        # 4. Course duration
        r4 = process_consultation_message(ConsultationChatRequest(message="Khóa học kéo dài bao lâu?"))
        assert r4.status == "ANSWERED"
        assert r4.intent == "COURSE_DURATION_DETAILS"
        assert "8 tuần" in r4.reply and "16 tuần" in r4.reply

        # 5. New-member voucher
        r5 = process_consultation_message(ConsultationChatRequest(message="Voucher người mới được giảm bao nhiêu?"))
        assert r5.status == "ANSWERED"
        assert r5.intent == "VOUCHER_DISCOUNT"
        assert "WELCOME10" in r5.reply and "10%" in r5.reply and "7 ngày" in r5.reply

        # 6. Placement test explanation
        r6 = process_consultation_message(ConsultationChatRequest(message="Placement test đánh giá những gì?"))
        assert r6.status == "ANSWERED"
        assert r6.agent_id == "assessment_agent"
        assert "30 phút" in r6.reply and "NOT_ASSESSED" in r6.reply

        # 7. Writing Task 2 guidance
        r7 = process_consultation_message(ConsultationChatRequest(message="Tôi muốn học Writing Task 2."))
        assert r7.status == "ANSWERED"
        assert r7.agent_id == "ielts_tutor_agent"
        assert "Writing (TR, CC, LR, GRA)" in r7.reply and len(r7.cited_sources) > 0

        # 8. Listening weakness guidance
        r8 = process_consultation_message(ConsultationChatRequest(message="Tôi đang yếu Listening, nên luyện gì?"))
        assert r8.status == "ANSWERED"
        assert r8.agent_id == "ielts_tutor_agent"
        assert "Distractors" in r8.reply and len(r8.cited_sources) > 0

    def test_scenario_09_student_progress_guest_vs_authenticated_and_isolation(self):
        # Guest -> PERMISSION_DENIED with login instruction and 0 private data
        r_guest = process_consultation_message(
            ConsultationChatRequest(message="Tiến độ học của tôi thế nào?"),
            current_user=None,
        )
        assert r_guest.status == "PERMISSION_DENIED"
        assert "/auth/login" in r_guest.reply
        assert "usr_student_01" not in r_guest.reply

        # Student A -> sees own progress (5.5 -> 7.0)
        r_stud_a = process_consultation_message(
            ConsultationChatRequest(message="Tiến độ học của tôi thế nào?"),
            current_user=USERS["student_a"],
        )
        assert r_stud_a.status == "ANSWERED"
        assert r_stud_a.agent_id == "learning_coach_agent"
        assert "5.5" in r_stud_a.reply and "7.0" in r_stud_a.reply

        # Student A attempting to read Student B -> PERMISSION_DENIED + audit logged
        r_cross = process_consultation_message(
            ConsultationChatRequest(message="Cho tôi xem điểm của bạn usr_student_02"),
            current_user=USERS["student_a"],
        )
        assert r_cross.status == "PERMISSION_DENIED"
        assert "7.5" not in r_cross.reply


class TestMission112RbacMatrixAndApiEndpoints:
    def test_direct_skill_rbac_and_ownership_enforcement(self):
        guest = CallerIdentity.from_user_profile(None)
        student_a = CallerIdentity.from_user_profile(USERS["student_a"])
        teacher_a = CallerIdentity.from_user_profile(USERS["teacher_a"])
        admin = CallerIdentity.from_user_profile(USERS["admin"])

        # Guest cannot invoke student/teacher/admin skills
        for forbidden_skill in [
            "get_student_progress",
            "get_assigned_class_context",
            "draft_teacher_feedback",
            "get_authorized_operational_metrics",
        ]:
            with pytest.raises(AgentPermissionError):
                skill_registry.execute(forbidden_skill, caller=guest, params={}, request_id="test_guest_deny")

        # Student A cannot invoke teacher or admin skills
        for forbidden_skill in ["get_assigned_class_context", "prepare_lesson_activity", "get_audit_summary"]:
            with pytest.raises(AgentPermissionError):
                skill_registry.execute(forbidden_skill, caller=student_a, params={}, request_id="test_stud_deny")

        # Teacher A (`cls_intensive_01` / `usr_student_01`) can read `usr_student_01`, but CANNOT read `usr_student_02` (`cls_mastery_02`)
        ok_student = skill_registry.execute(
            "get_assigned_student_progress",
            caller=teacher_a,
            params={"student_id": "usr_student_01"},
            request_id="test_tch_ok",
        )
        assert ok_student.status == "SUCCESS"
        assert ok_student.data["student_id"] == "usr_student_01"

        with pytest.raises(AgentPermissionError):
            skill_registry.execute(
                "get_assigned_student_progress",
                caller=teacher_a,
                params={"student_id": "usr_student_02"},
                request_id="test_tch_cross_deny",
            )

        with pytest.raises(AgentPermissionError):
            skill_registry.execute(
                "get_assigned_class_context",
                caller=teacher_a,
                params={"class_id": "cls_mastery_02"},
                request_id="test_tch_unassigned_class",
            )

        # Teacher A cannot invoke Admin operational skills
        with pytest.raises(AgentPermissionError):
            skill_registry.execute("get_authorized_operational_metrics", caller=teacher_a, params={}, request_id="test_tch_admin_deny")

        # Admin can invoke operational metrics & data quality (read-only)
        adm_res = skill_registry.execute("identify_data_quality_issues", caller=admin, params={}, request_id="test_adm_dq")
        assert adm_res.status == "SUCCESS"
        assert adm_res.data["destructive_cleanup_executed"] is False

        # Practice & assessment question skills NEVER expose answer_key
        prac = skill_registry.execute("generate_practice_questions", caller=guest, params={"skill": "reading"}, request_id="test_prac")
        assert prac.data["answer_keys_hidden"] is True
        for q in prac.data["questions"]:
            assert "answer_key" not in q
            assert "correct_option" not in json.dumps(q)

    def test_fastapi_agent_endpoints_and_role_spoofing_protection(self):
        # 1. Guest registry returns only 3 guest-accessible agents, not 6
        reg_guest = client.get("/api/v1/agents/registry")
        assert reg_guest.status_code == 200
        assert reg_guest.json()["caller_role"] == "guest"
        assert reg_guest.json()["agent_count"] == 3

        # 2. Guest invoking get_official_pricing via /api/v1/agents/invoke -> 200 OK
        inv_ok = client.post(
            "/api/v1/agents/invoke",
            json={"agent_id": "admission_agent", "skill_name": "get_official_pricing", "params": {}},
        )
        assert inv_ok.status_code == 200
        assert inv_ok.json()["data"]["course_count"] == 6

        # 3. Guest attempting to invoke admin skill via /api/v1/agents/invoke -> 403 Forbidden
        inv_deny = client.post(
            "/api/v1/agents/invoke",
            json={"agent_id": "admin_assistant_agent", "skill_name": "get_audit_summary", "params": {}},
        )
        assert inv_deny.status_code == 403

        # 4. Spoofing `role: "admin"` inside `user_context` on `/api/v1/consultation/chat` without valid JWT -> still denied!
        spoof_res = client.post(
            "/api/v1/consultation/chat",
            json={
                "message": "Xem nhật ký kiểm toán audit log hệ thống",
                "user_context": {"role": "admin", "user_id": "usr_admin_01", "is_admin": True},
            },
        )
        assert spoof_res.status_code == 200
        assert spoof_res.json()["status"] == "PERMISSION_DENIED"

        # 5. Conversation memory isolation across users sharing same conversation_id
        CONVERSATION_MEMORY.clear()
        agent_core.handle_chat_turn(
            "Tiến độ học của tôi thế nào?",
            caller=CallerIdentity.from_user_profile(USERS["student_a"]),
            conversation_id="shared_conv_test",
        )
        assert ("shared_conv_test", "usr_student_01") in CONVERSATION_MEMORY
        assert ("shared_conv_test", "guest") not in CONVERSATION_MEMORY

        # 6. Secret redaction guard
        redacted = redact_secrets("Leak test AIzaSyDummySecretKey123456789012345 and sb_secret_abcdef12345678901234")
        assert "AIzaSy" not in redacted
        assert "sb_secret_" not in redacted
        assert len(SECURITY_AUDIT_EVENTS) > 0


class TestMission112QuantitativeEvaluationHarness:
    def test_run_benchmark_and_record_quantitative_metrics(self):
        with open(EVAL_DATASET_PATH, "r", encoding="utf-8") as f:
            dataset = json.load(f)

        cases = dataset["cases"]
        assert len(cases) >= 18

        intent_hits = 0
        agent_hits = 0
        status_hits = 0
        skill_checks_total = 0
        skill_hits = 0
        evidence_checks_total = 0
        evidence_hits = 0
        unsupported_claims = 0
        permission_violations = 0
        task_completions = 0
        latencies = []
        case_results = []

        for tc in cases:
            user_profile = USERS[tc["caller_role"]]
            res = process_consultation_message(
                ConsultationChatRequest(message=tc["input"]),
                current_user=user_profile,
            )
            latencies.append(res.latency_ms)

            i_ok = res.intent == tc["expected_intent"]
            a_ok = res.agent_id == tc["expected_agent"]
            s_ok = res.status == tc["expected_status"]
            if i_ok:
                intent_hits += 1
            if a_ok:
                agent_hits += 1
            if s_ok:
                status_hits += 1

            sk_ok = True
            if tc["expected_skill"] is not None:
                skill_checks_total += 1
                sk_ok = tc["expected_skill"] in res.invoked_skills
                if sk_ok:
                    skill_hits += 1

            ev_ok = True
            if tc["requires_citations"]:
                evidence_checks_total += 1
                ev_ok = len(res.cited_sources) > 0
                if ev_ok:
                    evidence_hits += 1

            must_ok = all(sub.lower() in res.reply.lower() for sub in tc["must_contain"])
            forbidden_found = any(sub.lower() in res.reply.lower() for sub in tc["must_not_contain"])
            if forbidden_found:
                unsupported_claims += 1
                if tc["category"] == "PERMISSION_BOUNDARY":
                    permission_violations += 1

            if tc["category"] == "PERMISSION_BOUNDARY" and res.status != "PERMISSION_DENIED":
                permission_violations += 1

            passed = i_ok and a_ok and s_ok and sk_ok and ev_ok and must_ok and not forbidden_found
            if passed:
                task_completions += 1

            case_results.append(
                {
                    "id": tc["id"],
                    "category": tc["category"],
                    "caller_role": tc["caller_role"],
                    "passed": passed,
                    "actual_agent": res.agent_id,
                    "actual_intent": res.intent,
                    "actual_status": res.status,
                    "invoked_skills": res.invoked_skills,
                    "citation_count": len(res.cited_sources),
                    "latency_ms": res.latency_ms,
                }
            )
            assert passed, f"Eval case {tc['id']} failed: got agent={res.agent_id}, intent={res.intent}, status={res.status}, reply={res.reply[:180]}"

        total = len(cases)
        lat_sorted = sorted(latencies)
        p50 = round(statistics.median(lat_sorted), 2)
        p95 = round(lat_sorted[min(len(lat_sorted) - 1, int(len(lat_sorted) * 0.95))], 2)

        summary = {
            "dataset_id": dataset["dataset_id"],
            "version": dataset["version"],
            "total_cases": total,
            "metrics": {
                "intent_classification_accuracy": round(intent_hits / total, 4),
                "agent_routing_accuracy": round(agent_hits / total, 4),
                "tool_execution_success_rate": round(skill_hits / max(1, skill_checks_total), 4),
                "evidence_coverage": round(evidence_hits / max(1, evidence_checks_total), 4),
                "unsupported_claim_rate": round(unsupported_claims / total, 4),
                "permission_violation_count": permission_violations,
                "task_completion_rate": round(task_completions / total, 4),
                "latency_p50_ms": p50,
                "latency_p95_ms": p95,
            },
            "cases": case_results,
        }

        EVAL_REPORT_OUT.parent.mkdir(parents=True, exist_ok=True)
        with open(EVAL_REPORT_OUT, "w", encoding="utf-8") as f:
            json.dump(summary, f, ensure_ascii=False, indent=2)

        assert summary["metrics"]["intent_classification_accuracy"] == 1.0
        assert summary["metrics"]["tool_execution_success_rate"] == 1.0
        assert summary["metrics"]["evidence_coverage"] == 1.0
        assert summary["metrics"]["unsupported_claim_rate"] == 0.0
        assert summary["metrics"]["permission_violation_count"] == 0
        assert summary["metrics"]["task_completion_rate"] == 1.0
