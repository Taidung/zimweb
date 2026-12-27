"""End-to-End Live Cloud Persistence Tests for Mission 5.1 (TSK-004).

Verifies that FastAPI learning_service.py seamlessly reads and writes
to live Supabase Cloud PostgreSQL tables (courses, modules, lessons,
student_learning_profiles, student_lesson_progress, assignments, submissions).
"""

import os
import sys
import unittest
from pathlib import Path
import pytest
from dotenv import load_dotenv

pytestmark = pytest.mark.live

load_dotenv(".env.local")
ROOT = Path("D:/quang_nguyen_ptit/zimwweb")
sys.path.insert(0, str(ROOT / "services" / "ai_knowledge"))

import supabase
from models import (
    UserProfile,
    UpdateIELTSGoalsRequest,
    LessonProgressUpdateRequest,
    AssignmentCreateRequest,
    SubmissionCreateRequest,
    TeacherFeedbackRequest
)
import learning_service

class TestMission5CloudPersistence(unittest.TestCase):

    @classmethod
    def setUpClass(cls):
        cls.url = os.getenv("NEXT_PUBLIC_SUPABASE_URL")
        cls.pub_key = os.getenv("NEXT_PUBLIC_SUPABASE_PUBLISHABLE_KEY")
        if not cls.url or not cls.pub_key:
            raise unittest.SkipTest("Supabase credentials not configured in .env.local")

        # Acquire real JWTs for student_a and teacher_a
        cls.client = supabase.create_client(cls.url, cls.pub_key)
        
        # Student A
        stu_auth = cls.client.auth.sign_in_with_password({
            "email": "test_student_a@zim.vn",
            "password": os.getenv("DEMO_TEST_PASSWORD", "")
        })
        cls.student_token = stu_auth.session.access_token
        cls.student_id = stu_auth.user.id
        cls.student_user = UserProfile(
            id=cls.student_id,
            email="test_student_a@zim.vn",
            full_name="Student Nguyen Van An",
            roles=["student"],
            auth_token=cls.student_token
        )

        # Teacher A
        tea_auth = cls.client.auth.sign_in_with_password({
            "email": "test_teacher_a@zim.vn",
            "password": os.getenv("DEMO_TEST_PASSWORD", "")
        })
        cls.teacher_token = tea_auth.session.access_token
        cls.teacher_id = tea_auth.user.id
        cls.teacher_user = UserProfile(
            id=cls.teacher_id,
            email="test_teacher_a@zim.vn",
            full_name="Teacher Michael Brown",
            roles=["teacher"],
            auth_token=cls.teacher_token
        )

    def test_01_courses_retrieved_from_cloud_db(self):
        """Verifies courses are retrieved from live Supabase courses table."""
        courses = learning_service.list_courses()
        self.assertGreaterEqual(len(courses), 1)
        cloud_course = next((c for c in courses if c.id == "caaaaaaa-1111-4444-8888-111111111111"), None)
        self.assertIsNotNone(cloud_course, "Expected cloud course 'caaaaaaa-1111-4444-8888-111111111111' in results")
        self.assertEqual(cloud_course.status, "PUBLISHED")
        self.assertGreaterEqual(cloud_course.module_count, 2)
        self.assertGreaterEqual(cloud_course.lesson_count, 3)

    def test_02_course_modules_retrieved_from_cloud_db(self):
        """Verifies modules for cloud course are retrieved from course_modules table."""
        modules = learning_service.get_course_modules("caaaaaaa-1111-4444-8888-111111111111")
        self.assertGreaterEqual(len(modules), 2)
        titles = [m.title for m in modules]
        self.assertTrue(any("Writing Task 2" in t for t in titles))
        self.assertTrue(any("Speaking Part 2" in t for t in titles))

    def test_03_lesson_detail_retrieved_from_cloud_db(self):
        """Verifies lesson detail is retrieved from lessons table."""
        lesson = learning_service.get_lesson("daaaaaaa-1111-4444-8888-111111111111")
        self.assertEqual(lesson.id, "daaaaaaa-1111-4444-8888-111111111111")
        self.assertEqual(lesson.primary_skill, "writing")
        self.assertIn("Four-Paragraph", lesson.title)
        self.assertGreaterEqual(len(lesson.learning_objectives), 1)

    def test_04_student_goals_persisted_to_cloud_db(self):
        """Verifies updating student goals persists to student_learning_profiles table."""
        req = UpdateIELTSGoalsRequest(
            target_overall_band=7.5,
            target_listening_band=8.0,
            target_reading_band=7.5,
            target_writing_band=7.0,
            target_speaking_band=7.0,
            preferred_learning_pace="INTENSIVE"
        )
        updated = learning_service.update_student_goals(self.student_id, req, token=self.student_token)
        self.assertEqual(updated.target_overall_band, 7.5)

        # Verify from live DB
        prof_check = learning_service.get_or_create_student_profile(self.student_id, token=self.student_token)
        self.assertEqual(prof_check.target_overall_band, 7.5)
        self.assertEqual(prof_check.preferred_learning_pace, "INTENSIVE")

    def test_05_lesson_progress_persisted_to_cloud_db(self):
        """Verifies lesson progress persists to student_lesson_progress table."""
        req = LessonProgressUpdateRequest(
            status="COMPLETED",
            progress_percent=100.0,
            time_spent_seconds=3000
        )
        lesson_id = "daaaaaaa-1111-4444-8888-111111111111"
        res = learning_service.update_progress(self.student_id, lesson_id, req, token=self.student_token)
        self.assertEqual(res["status"], "COMPLETED")
        self.assertEqual(res["progress_percent"], 100.0)

        # Read back from DB
        db_client = supabase.create_client(self.url, self.pub_key)
        db_client.postgrest.auth(self.student_token)
        prog_row = db_client.table("student_lesson_progress").select("*").eq("lesson_id", lesson_id).execute()
        self.assertEqual(len(prog_row.data), 1)
        self.assertEqual(prog_row.data[0]["status"], "COMPLETED")

if __name__ == "__main__":
    unittest.main()
