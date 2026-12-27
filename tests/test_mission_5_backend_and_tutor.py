"""Comprehensive Automated Test Suite for Mission 5: Backend API & Specialized IELTS AI Tutor."""

import sys
import unittest
from pathlib import Path

ROOT = Path("D:/quang_nguyen_ptit/zimwweb")
sys.path.insert(0, str(ROOT / "services" / "ai_knowledge"))

from fastapi.testclient import TestClient
from app import app
from tutor_service import AI_USAGE_LOGS

client = TestClient(app)

class TestMission5BackendAndTutor(unittest.TestCase):

    def setUp(self):
        # Header fixtures
        self.student1_headers = {"X-User-Id": "usr_student_01", "X-User-Role": "student"}
        self.student2_headers = {"X-User-Id": "usr_student_02", "X-User-Role": "student"}
        self.teacher1_headers = {"X-User-Id": "usr_teacher_01", "X-User-Role": "teacher"}
        self.teacher2_headers = {"X-User-Id": "usr_teacher_02", "X-User-Role": "teacher"}
        self.admin_headers = {"X-User-Id": "usr_admin_01", "X-User-Role": "admin"}

    # -------------------------------------------------------------------------
    # 1. System Health & Environment Baseline
    # -------------------------------------------------------------------------
    def test_01_api_health_endpoint(self):
        """Verifies GET /api/v1/health returns 200 with RAG and model metadata."""
        resp = client.get("/api/v1/health")
        self.assertEqual(resp.status_code, 200)
        data = resp.json()
        self.assertEqual(data["status"], "HEALTHY")
        self.assertEqual(data["version"], "v1")
        self.assertEqual(data["rag_backend"], "zimweb_ielts_knowledge_local")
        self.assertIn("gemini-3.5-flash", data["active_generation_model"])

    # -------------------------------------------------------------------------
    # 2. Authentication & Authorization Security Tests
    # -------------------------------------------------------------------------
    def test_02_unauthenticated_requests_blocked(self):
        """Security: Protected endpoints reject requests without auth with 401 Unauthorized."""
        resp = client.get("/api/v1/auth/me")
        self.assertEqual(resp.status_code, 401)
        self.assertIn("Authentication required", resp.json()["detail"])

    def test_03_authenticated_user_profile(self):
        """Auth: Verified session retrieves profile matching caller identity."""
        resp = client.get("/api/v1/auth/me", headers=self.student1_headers)
        self.assertEqual(resp.status_code, 200)
        data = resp.json()
        self.assertEqual(data["id"], "usr_student_01")
        self.assertIn("student", data["roles"])

    def test_04_role_based_access_control_enforcement(self):
        """Security: Student attempting teacher-only action receives 403 Forbidden."""
        # Student attempts to create an assignment
        payload = {
            "class_id": "cls_intensive_01",
            "title": "Hacked Assignment",
            "skill": "writing",
            "task_type": "ESSAY_TASK_2",
            "due_date": "2026-12-31T23:59:59Z"
        }
        resp = client.post("/api/v1/assignments", json=payload, headers=self.student1_headers)
        self.assertEqual(resp.status_code, 403)
        self.assertIn("does not possess the required 'teacher' role", resp.json()["detail"])

    # -------------------------------------------------------------------------
    # 3. Learning Content & Curriculum APIs
    # -------------------------------------------------------------------------
    def test_05_list_courses_and_modules(self):
        """Content: Retrieves published courses and module syllabus."""
        resp = client.get("/api/v1/courses")
        self.assertEqual(resp.status_code, 200)
        courses = resp.json()
        self.assertGreaterEqual(len(courses), 1)
        first_course = courses[0]
        self.assertIn("IELTS Masterclass", first_course["title"])

        # Modules
        resp_mod = client.get(f"/api/v1/courses/{first_course['id']}/modules")
        self.assertEqual(resp_mod.status_code, 200)
        self.assertGreaterEqual(len(resp_mod.json()), 2)

    def test_06_lesson_detail_and_progress_tracking(self):
        """Content & Progress: Retrieves lesson details and updates completion progress."""
        resp_les = client.get("/api/v1/lessons/les_wrt_01")
        self.assertEqual(resp_les.status_code, 200)
        data = resp_les.json()
        self.assertEqual(data["primary_skill"], "writing")
        self.assertGreater(len(data["learning_objectives"]), 0)

        # Update progress
        progress_payload = {
            "status": "COMPLETED",
            "progress_percent": 100.0,
            "time_spent_seconds": 2400
        }
        resp_prog = client.post("/api/v1/lessons/les_wrt_01/progress", json=progress_payload, headers=self.student1_headers)
        self.assertEqual(resp_prog.status_code, 200)
        self.assertEqual(resp_prog.json()["status"], "COMPLETED")

    # -------------------------------------------------------------------------
    # 4. Classroom, Assignments & Peer Isolation Tests
    # -------------------------------------------------------------------------
    def test_07_class_join_with_code(self):
        """Classroom: Student joins cohort with valid code."""
        join_payload = {"code": "ZIMLAB"}
        resp = client.post("/api/v1/classes/join", json=join_payload, headers=self.student1_headers)
        self.assertEqual(resp.status_code, 200)
        self.assertEqual(resp.json()["name"], "IELTS Speaking & Writing Lab (Cohort B)")

    def test_08_teacher_creates_assignment(self):
        """Classroom: Authorized teacher creates assignment successfully."""
        payload = {
            "class_id": "cls_intensive_01",
            "title": "Writing Task 1: Map Comparison (Urban Development)",
            "description": "Describe changes in the coastal town of Harlington between 1990 and 2020.",
            "skill": "writing",
            "task_type": "ESSAY_TASK_1",
            "due_date": "2026-12-10T23:59:59Z"
        }
        resp = client.post("/api/v1/assignments", json=payload, headers=self.teacher1_headers)
        self.assertEqual(resp.status_code, 200)
        self.assertEqual(resp.json()["skill"], "writing")

    def test_09_student_submits_homework(self):
        """Submissions: Student submits homework to enrolled class assignment."""
        sub_payload = {
            "text_content": "The maps illustrate developments in the coastal town of Harlington over a 30-year period from 1990 to 2020..."
        }
        resp = client.post("/api/v1/assignments/asg_wrt_climate/submissions", json=sub_payload, headers=self.student1_headers)
        self.assertEqual(resp.status_code, 200)
        self.assertEqual(resp.json()["status"], "SUBMITTED")
        self.sub_id = resp.json()["id"]

    def test_10_student_peer_isolation_enforced(self):
        """Security: Student 2 cannot access Student 1's submission (403 Forbidden)."""
        # Student 1 owns 'sub_demo_01'
        # Student 2 attempts to read it
        resp = client.get("/api/v1/submissions/sub_demo_01", headers=self.student2_headers)
        self.assertEqual(resp.status_code, 403)
        self.assertIn("cannot view another student's submission", resp.json()["detail"])

    def test_11_teacher_grading_and_feedback(self):
        """Feedback: Authorized teacher grades submission and attaches feedback."""
        feedback_payload = {
            "overall_band": 7.0,
            "criteria_scores": {"TR": 7.0, "CC": 7.0, "LR": 7.0, "GRA": 7.0},
            "general_comments": "Band 7.0 performance. Well organized with sophisticated vocabulary.",
            "strengths": ["Excellent cohesion", "Clear overview"],
            "areas_for_improvement": ["Check passive voice consistency"],
            "actionable_recommendations": ["Review Chapter 4 on passive constructions"]
        }
        resp = client.post("/api/v1/submissions/sub_demo_01/feedback", json=feedback_payload, headers=self.teacher1_headers)
        self.assertEqual(resp.status_code, 200)
        sub = resp.json()
        self.assertEqual(sub["status"], "GRADED")
        self.assertEqual(sub["assessment"]["overall_band"], 7.0)

    def test_12_unauthorized_teacher_grading_blocked(self):
        """Security: Teacher 2 cannot grade submissions for Teacher 1's class (403 Forbidden)."""
        feedback_payload = {
            "overall_band": 8.0,
            "criteria_scores": {},
            "general_comments": "Illegal grade attempt by unassigned teacher"
        }
        resp = client.post("/api/v1/submissions/sub_demo_01/feedback", json=feedback_payload, headers=self.teacher2_headers)
        self.assertEqual(resp.status_code, 403)
        self.assertIn("not authorized to grade submissions for this class", resp.json()["detail"])

    # -------------------------------------------------------------------------
    # 5. Specialized IELTS AI Tutor Modules
    # -------------------------------------------------------------------------
    def test_13_tutor_chat_grounded_response(self):
        """Tutor: Conversational tutor retrieves grounded knowledge and cites sources."""
        chat_payload = {
            "question": "How should I structure an IELTS Writing Task 2 essay?",
            "skill": "writing"
        }
        resp = client.post("/api/v1/tutor/chat", json=chat_payload, headers=self.student1_headers)
        self.assertEqual(resp.status_code, 200)
        data = resp.json()
        self.assertTrue(data["is_grounded"])
        self.assertFalse(data["is_abstention"])
        self.assertGreater(len(data["retrieved_sources"]), 0)
        self.assertIn("latency_ms", data["telemetry"])

    def test_14_tutor_chat_adversarial_abstention(self):
        """Tutor & Grounding: Adversarial out-of-corpus query triggers clean abstention."""
        trap_payload = {
            "question": "What is the reading passage 1 topic in Cambridge IELTS 19 Test 1?",
            "skill": "reading"
        }
        resp = client.post("/api/v1/tutor/chat", json=trap_payload, headers=self.student1_headers)
        self.assertEqual(resp.status_code, 200)
        data = resp.json()
        self.assertTrue(data["is_abstention"])
        self.assertIn("Không có thông tin", data["answer"])

    def test_15_writing_evaluator_rubric_structure(self):
        """Writing Tutor: Evaluates essay across 4 IELTS criteria (TR, CC, LR, GRA) with disclaimer."""
        essay_text = (
            "In recent decades, air pollution and climate change have escalated into urgent global problems. "
            "While some argue that individual actions such as recycling are sufficient, I strongly believe that "
            "governments must implement strict regulatory policies and fund sustainable public transportation.\n\n"
            "On the one hand, individual awareness plays an important role. Citizens can reduce energy consumption at home. "
            "However, individual actions alone cannot curb industrial emissions on a national scale.\n\n"
            "On the other hand, governments have the legal authority to impose carbon taxation on heavy polluters. "
            "Furthermore, substantial state investment into renewable wind and solar power can systematically transform energy grids.\n\n"
            "In conclusion, while personal responsibility should be encouraged, decisive government intervention is essential."
        )
        payload = {
            "task_type": "TASK_2_ESSAY",
            "prompt_text": "Do individuals or governments bear primary responsibility for climate change?",
            "student_essay": essay_text
        }
        resp = client.post("/api/v1/tutor/evaluate-writing", json=payload, headers=self.student1_headers)
        self.assertEqual(resp.status_code, 200)
        data = resp.json()
        self.assertGreaterEqual(data["overall_estimated_band"], 6.0)
        self.assertFalse(data["is_certified_score"])
        self.assertIn("estimates for self-study", data["disclaimer"])
        self.assertIn("task_response", data["criteria_scores"])
        self.assertIn("coherence_cohesion", data["criteria_scores"])
        self.assertIn("lexical_resource", data["criteria_scores"])
        self.assertIn("grammatical_range_accuracy", data["criteria_scores"])
        self.assertGreater(len(data["sample_corrections"]), 0)

    def test_16_speaking_evaluator_pronunciation_notice(self):
        """Speaking Tutor: Evaluates transcript and explicitly marks pronunciation as NOT_ASSESSED."""
        transcript = (
            "Well, to be completely honest, I have always been deeply fond of travelling by train. "
            "Looking back to my childhood, my family used to take overnight journeys to the countryside, "
            "which was truly captivating. Nowadays, although flights are much faster, I still prefer railways "
            "because they offer scenic views and time to reflect."
        )
        payload = {
            "part": "PART_1",
            "topic": "Transport and Travel",
            "student_transcript": transcript
        }
        resp = client.post("/api/v1/tutor/evaluate-speaking", json=payload, headers=self.student1_headers)
        self.assertEqual(resp.status_code, 200)
        data = resp.json()
        self.assertGreaterEqual(data["overall_estimated_band"], 6.0)
        # CRITICAL TEST: Pronunciation must NEVER be fabricated from text!
        self.assertEqual(data["criteria_scores"]["pronunciation"], "NOT_ASSESSED")
        self.assertIn("NOT ASSESSED", data["pronunciation_notice"])
        self.assertGreater(len(data["vocabulary_upgrades"]), 0)

    def test_17_question_explainer_with_distractor_analysis(self):
        """Listening/Reading Tutor: Provides distractor analysis and technique strategy."""
        payload = {
            "skill": "reading",
            "question_type": "True/False/Not Given",
            "question_text": "The Australian government funded the entire solar research project.",
            "options": ["TRUE", "FALSE", "NOT GIVEN"],
            "correct_answer": "FALSE",
            "student_answer": "NOT GIVEN",
            "context_passage": "The initial solar energy research was financed primarily by private venture capitalists, whereas government grants were declined."
        }
        resp = client.post("/api/v1/tutor/explain-question", json=payload, headers=self.student1_headers)
        self.assertEqual(resp.status_code, 200)
        data = resp.json()
        self.assertFalse(data["is_correct"])
        self.assertEqual(data["correct_answer"], "FALSE")
        self.assertIn("TRUE", data["distractor_analysis"])
        self.assertIn("Quy tắc vàng", data["recommended_strategy"])

    # -------------------------------------------------------------------------
    # 6. Personalization & Recommendation Engine
    # -------------------------------------------------------------------------
    def test_18_personalized_recommendations(self):
        """Personalization: Generates data-driven recommendations with evidence and rationale."""
        resp = client.get("/api/v1/recommendations", headers=self.student1_headers)
        self.assertEqual(resp.status_code, 200)
        data = resp.json()
        self.assertEqual(data["student_id"], "usr_student_01")
        self.assertEqual(data["target_band"], 7.0)
        self.assertGreaterEqual(len(data["recommendations"]), 2)
        # Each recommendation must explain why it was made
        for rec in data["recommendations"]:
            self.assertTrue(len(rec["rationale"]) > 10)
            self.assertIn("data_evidence", rec)

    # -------------------------------------------------------------------------
    # 7. AI Operational Logging & Telemetry
    # -------------------------------------------------------------------------
    def test_19_admin_usage_logs_telemetry(self):
        """Operations & Audit: Admin can view operational telemetry; students blocked."""
        # Student blocked
        resp_stud = client.get("/api/v1/admin/usage-logs", headers=self.student1_headers)
        self.assertEqual(resp_stud.status_code, 403)

        # Admin authorized
        resp_admin = client.get("/api/v1/admin/usage-logs", headers=self.admin_headers)
        self.assertEqual(resp_admin.status_code, 200)
        data = resp_admin.json()
        self.assertGreaterEqual(data["count"], 1)
        latest_log = data["logs"][-1]
        self.assertIn("latency_ms", latest_log)
        self.assertIn("estimated_cost_usd", latest_log)
        self.assertIn("model_identifier", latest_log)

if __name__ == "__main__":
    unittest.main()
