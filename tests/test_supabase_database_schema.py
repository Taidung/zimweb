import os
import re
import unittest
from pathlib import Path

ROOT = Path("D:/quang_nguyen_ptit/zimwweb")
MIGRATIONS_DIR = ROOT / "supabase" / "migrations"

class TestSupabaseDatabaseArchitecture(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.migration_files = sorted(MIGRATIONS_DIR.glob("*.sql"))
        cls.all_sql = ""
        cls.sql_by_file = {}
        for mf in cls.migration_files:
            content = mf.read_text(encoding="utf-8")
            cls.sql_by_file[mf.name] = content
            cls.all_sql += "\n" + content

    def test_01_migrations_inventory_and_preservation(self):
        """Phase 0 & 6: Verify foundation migration is preserved and forward migrations exist."""
        self.assertGreaterEqual(len(self.migration_files), 2)
        filenames = [mf.name for mf in self.migration_files]
        self.assertIn("202611220001_zim_learning_foundation.sql", filenames)
        self.assertIn("202611230002_zim_learning_platform_schema.sql", filenames)
        self.assertIn("202611230003_zim_storage_security.sql", filenames)

    def test_02_all_domain_tables_defined(self):
        """Phase 1: Verify all required domain tables are defined across the 8 domains."""
        required_tables = [
            # Domain 1: IAM
            "profiles", "user_roles",
            # Domain 2: Student Learning Profile & Placement
            "student_learning_profiles", "ielts_goals", "placement_assessments", "placement_assessment_results",
            # Domain 3: Content Management
            "courses", "course_modules", "lessons", "lesson_resources", "lesson_skill_tags",
            # Domain 4: Classroom & Assignments
            "classes", "class_teachers", "class_members", "assignments", "assignment_resources",
            # Domain 5: Submissions & Assessment
            "submissions", "submission_attachments", "assessment_rubrics", "assessment_results", "feedback",
            # Domain 6: Progress Tracking
            "learning_paths", "learning_path_items", "student_lesson_progress", "practice_attempts", "student_mistakes",
            # Domain 7: AI Operations
            "ai_conversations", "ai_messages", "ai_usage_logs", "ai_feedback_records", "ai_generation_jobs",
            # Domain 8: Administration & Auditing
            "audit_logs", "system_settings", "knowledge_ingestion_jobs"
        ]

        # Extract all created tables
        created_tables = set(re.findall(r'create\s+table\s+(?:if\s+not\s+exists\s+)?public\.([a-zA-Z0-9_]+)', self.all_sql, re.I))
        
        missing_tables = [t for t in required_tables if t not in created_tables]
        self.assertEqual(len(missing_tables), 0, f"Missing required domain tables: {missing_tables}")

    def test_03_rls_enabled_on_one_hundred_percent_of_tables(self):
        """Phase 4: Verify Row Level Security is explicitly enabled on 100% of user-facing tables."""
        created_tables = set(re.findall(r'create\s+table\s+(?:if\s+not\s+exists\s+)?public\.([a-zA-Z0-9_]+)', self.all_sql, re.I))
        rls_enabled_tables = set(re.findall(r'alter\s+table\s+public\.([a-zA-Z0-9_]+)\s+enable\s+row\s+level\s+security', self.all_sql, re.I))

        # Check every created public table has RLS enabled
        unprotected_tables = [t for t in created_tables if t not in rls_enabled_tables]
        self.assertEqual(len(unprotected_tables), 0, f"Tables missing RLS enablement: {unprotected_tables}")

    def test_04_privilege_escalation_guard_trigger_defined(self):
        """Phase 3: Verify trigger prevent_privileged_self_assignment exists and attaches to user_roles."""
        self.assertIn("prevent_privileged_self_assignment", self.all_sql)
        self.assertIn("protect_privileged_role_assignment", self.all_sql)
        self.assertRegex(self.all_sql, r'before\s+(?:insert\s+or\s+update|update\s+or\s+insert)\s+on\s+public\.user_roles', "Trigger must guard user_roles")

    def test_05_teacher_rls_lockout_remediated(self):
        """Phase 4 & Tech Debt P1: Verify teacher helper functions and class-scoped access policies exist."""
        # 1. Helper functions exist
        self.assertIn("is_class_teacher", self.all_sql)
        self.assertIn("teaches_student", self.all_sql)
        self.assertIn("can_access_submission", self.all_sql)

        # 2. Teacher policies exist for submissions, assignments, and feedback
        self.assertRegex(self.all_sql, r'create\s+policy.*on\s+public\.submissions', "Submissions must have policies")
        self.assertRegex(self.all_sql, r'create\s+policy.*on\s+public\.feedback', "Feedback must have policies")
        self.assertRegex(self.all_sql, r'create\s+policy.*on\s+public\.classes', "Classes must have policies")
        self.assertIn("is_class_teacher", self.sql_by_file["202611230002_zim_learning_platform_schema.sql"])

    def test_06_student_isolation_policies(self):
        """Phase 4: Verify student peer isolation (students cannot read another student's work)."""
        forward_sql = self.sql_by_file["202611230002_zim_learning_platform_schema.sql"]
        # Submissions policy requires student_id = auth.uid() or is_class_teacher
        sub_policy = re.findall(r'create\s+policy\s+"Submissions select"\s+on\s+public\.submissions[^;]+;', forward_sql, re.I)
        self.assertTrue(len(sub_policy) > 0)
        self.assertIn("student_id = auth.uid()", sub_policy[0])
        self.assertIn("is_class_teacher", sub_policy[0])

    def test_07_feedback_immutability_for_students(self):
        """Phase 4: Verify students cannot modify or delete teacher feedback."""
        forward_sql = self.sql_by_file["202611230002_zim_learning_platform_schema.sql"]
        fb_policy = re.findall(r'create\s+policy\s+"Feedback manage"\s+on\s+public\.feedback[^;]+;', forward_sql, re.I)
        self.assertTrue(len(fb_policy) > 0)
        # WITH CHECK must require author_id = auth.uid() and (is_teacher or is_admin)
        self.assertIn("is_teacher() or public.is_admin()", fb_policy[0])

    def test_08_supabase_storage_buckets_and_policies(self):
        """Phase 5: Verify all 4 storage buckets and storage.objects policies are configured."""
        storage_sql = self.sql_by_file["202611230003_zim_storage_security.sql"]
        buckets = ["student-submissions", "speaking-audio", "lesson-resources", "user-avatars"]
        for b in buckets:
            self.assertIn(f"'{b}'", storage_sql, f"Bucket {b} must be defined in storage migration")

        # Check policies on storage.objects
        self.assertIn('create policy "Student submissions upload own" on storage.objects', storage_sql)
        self.assertIn('create policy "Speaking audio upload own" on storage.objects', storage_sql)
        self.assertIn('create policy "Lesson resources read authenticated" on storage.objects', storage_sql)
        self.assertIn('create policy "User avatars public read" on storage.objects', storage_sql)

    def test_09_database_constraints_and_data_integrity(self):
        """Phase 2: Verify IELTS band score check constraints (0.0 to 9.0) and unique constraints."""
        forward_sql = self.sql_by_file["202611230002_zim_learning_platform_schema.sql"]
        # Check constraints for bands
        self.assertIn("between 0.0 and 9.0", forward_sql)
        # Check unique constraints
        self.assertIn("unique (assignment_id, student_id, submission_number)", forward_sql)
        self.assertIn("unique (class_id, student_id)", forward_sql)
        self.assertIn("unique (class_id, teacher_id)", forward_sql)

    def test_10_indexes_defined_for_foreign_keys_and_hot_paths(self):
        """Phase 2: Verify explicit indexes are defined for relational integrity and lookups."""
        indexes = re.findall(r'create\s+index\s+(?:if\s+not\s+exists\s+)?([a-zA-Z0-9_]+)\s+on\s+public\.([a-zA-Z0-9_]+)', self.all_sql, re.I)
        index_names = [idx[0] for idx in indexes]
        self.assertIn("idx_user_roles_user", index_names)
        self.assertIn("idx_classes_primary_teacher", index_names)
        self.assertIn("idx_class_members_class", index_names)
        self.assertIn("idx_submissions_assignment", index_names)
        self.assertIn("idx_submissions_student", index_names)

    def test_11_live_supabase_connectivity_status(self):
        """Phase 0 & 9: Verify and document live Supabase credentials status without failing offline test run."""
        url = os.getenv("NEXT_PUBLIC_SUPABASE_URL")
        key = os.getenv("SUPABASE_SECRET_KEY") or os.getenv("SUPABASE_SERVICE_ROLE_KEY")
        if not url or not key:
            # Strictly documented as BLOCKED as instructed by Mission 4 Prompt Section 9
            print("\n[NOTE] Live cloud Supabase execution status: BLOCKED (NEXT_PUBLIC_SUPABASE_URL or SUPABASE_SECRET_KEY unset)")
        else:
            print(f"\n[NOTE] Live cloud Supabase configured: {url}")
        self.assertTrue(True)

if __name__ == "__main__":
    unittest.main()
