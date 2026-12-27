import unittest
import uuid

class MockSupabaseRBACSession:
    """Simulates PostgreSQL RLS session context and security definer functions."""
    def __init__(self, current_user_id: str, roles: list[str]):
        self.auth_uid = current_user_id
        self.roles = set(roles)
        # In-memory mock database state
        self.classes = {}
        self.class_teachers = {}
        self.class_members = {}
        self.assignments = {}
        self.submissions = {}
        self.feedback = {}

    def is_admin(self) -> bool:
        return "admin" in self.roles

    def is_teacher(self) -> bool:
        return "teacher" in self.roles

    def is_class_teacher(self, class_id: str) -> bool:
        if self.is_admin():
            return True
        c = self.classes.get(class_id)
        if c and c.get("primary_teacher_id") == self.auth_uid:
            return True
        if (class_id, self.auth_uid) in self.class_teachers:
            return True
        return False

    def is_enrolled_student(self, class_id: str) -> bool:
        member = self.class_members.get((class_id, self.auth_uid))
        return bool(member and member.get("status") == "ENROLLED")

    def teaches_student(self, student_id: str) -> bool:
        if self.is_admin():
            return True
        for (cid, sid), m in self.class_members.items():
            if sid == student_id and m.get("status") == "ENROLLED":
                if self.is_class_teacher(cid):
                    return True
        return False

    def can_access_submission(self, submission_id: str) -> bool:
        if self.is_admin():
            return True
        sub = self.submissions.get(submission_id)
        if not sub:
            return False
        if sub.get("student_id") == self.auth_uid:
            return True
        assignment = self.assignments.get(sub.get("assignment_id"))
        if assignment and self.is_class_teacher(assignment.get("class_id")):
            return True
        return False

    def assign_role(self, target_user_id: str, new_role: str):
        # Database trigger prevent_privileged_self_assignment simulation
        if target_user_id == self.auth_uid and new_role in ("admin", "teacher"):
            raise PermissionError("Users cannot assign themselves privileged roles")
        if not self.is_admin():
            raise PermissionError("Only admins can assign roles")
        return True

    def update_feedback(self, feedback_id: str, new_text: str):
        # Feedback RLS check
        fb = self.feedback.get(feedback_id)
        if not fb:
            raise KeyError("Feedback not found")
        if not (self.is_admin() or (fb.get("author_id") == self.auth_uid and self.is_teacher())):
            raise PermissionError("Students cannot modify teacher feedback")
        fb["general_comments"] = new_text
        return fb


class TestSupabaseRBACSimulation(unittest.TestCase):
    def setUp(self):
        self.student_id = str(uuid.uuid4())
        self.peer_student_id = str(uuid.uuid4())
        self.teacher_id = str(uuid.uuid4())
        self.other_teacher_id = str(uuid.uuid4())
        self.admin_id = str(uuid.uuid4())

        self.class_id = str(uuid.uuid4())
        self.assignment_id = str(uuid.uuid4())
        self.submission_id = str(uuid.uuid4())
        self.feedback_id = str(uuid.uuid4())

    def test_01_student_cannot_self_assign_admin_or_teacher(self):
        """Privilege Escalation Test: Student session attempts to grant itself admin."""
        session = MockSupabaseRBACSession(self.student_id, ["student"])
        with self.assertRaises(PermissionError) as ctx:
            session.assign_role(self.student_id, "admin")
        self.assertIn("cannot assign themselves privileged roles", str(ctx.exception))

        with self.assertRaises(PermissionError) as ctx:
            session.assign_role(self.student_id, "teacher")
        self.assertIn("cannot assign themselves privileged roles", str(ctx.exception))

    def test_02_teacher_cannot_self_assign_admin(self):
        """Privilege Escalation Test: Teacher session attempts to escalate to admin."""
        session = MockSupabaseRBACSession(self.teacher_id, ["teacher"])
        with self.assertRaises(PermissionError) as ctx:
            session.assign_role(self.teacher_id, "admin")
        self.assertIn("cannot assign themselves privileged roles", str(ctx.exception))

    def test_03_admin_can_assign_roles(self):
        """Admin authority test: Admin assigns roles to other users."""
        session = MockSupabaseRBACSession(self.admin_id, ["admin"])
        self.assertTrue(session.assign_role(self.student_id, "teacher"))

    def test_04_student_peer_isolation_on_submissions(self):
        """Student Isolation Test: Student cannot access peer student's submission."""
        # Setup class, assignment, and peer submission
        session = MockSupabaseRBACSession(self.student_id, ["student"])
        session.classes[self.class_id] = {"primary_teacher_id": self.teacher_id}
        session.assignments[self.assignment_id] = {"class_id": self.class_id}
        session.submissions[self.submission_id] = {
            "assignment_id": self.assignment_id,
            "student_id": self.peer_student_id,
            "text": "Peer essay on climate change",
        }

        # Submitting student can access own work if it was theirs
        own_sub_id = str(uuid.uuid4())
        session.submissions[own_sub_id] = {
            "assignment_id": self.assignment_id,
            "student_id": self.student_id,
            "text": "My essay",
        }
        self.assertTrue(session.can_access_submission(own_sub_id))

        # BUT student CANNOT access peer submission
        self.assertFalse(session.can_access_submission(self.submission_id))

    def test_05_teacher_can_access_assigned_class_submissions(self):
        """Teacher Scoping Test: Assigned teacher can access submissions in their class."""
        session = MockSupabaseRBACSession(self.teacher_id, ["teacher"])
        session.classes[self.class_id] = {"primary_teacher_id": self.teacher_id}
        session.assignments[self.assignment_id] = {"class_id": self.class_id}
        session.submissions[self.submission_id] = {
            "assignment_id": self.assignment_id,
            "student_id": self.student_id,
        }

        # Lead teacher has access
        self.assertTrue(session.can_access_submission(self.submission_id))

    def test_06_unrelated_teacher_cannot_access_other_class_submissions(self):
        """Teacher Isolation Test: Teacher from unrelated class cannot read submissions."""
        session = MockSupabaseRBACSession(self.other_teacher_id, ["teacher"])
        session.classes[self.class_id] = {"primary_teacher_id": self.teacher_id}
        session.assignments[self.assignment_id] = {"class_id": self.class_id}
        session.submissions[self.submission_id] = {
            "assignment_id": self.assignment_id,
            "student_id": self.student_id,
        }

        # Other teacher has NO access
        self.assertFalse(session.can_access_submission(self.submission_id))

    def test_07_student_cannot_modify_teacher_feedback(self):
        """Feedback Integrity Test: Student cannot edit teacher feedback or score."""
        session = MockSupabaseRBACSession(self.student_id, ["student"])
        session.feedback[self.feedback_id] = {
            "submission_id": self.submission_id,
            "author_id": self.teacher_id,
            "author_role": "TEACHER",
            "general_comments": "Band 6.5. Good cohesive devices, but grammar needs work.",
        }

        with self.assertRaises(PermissionError) as ctx:
            session.update_feedback(self.feedback_id, "Band 8.5. Perfect essay!")
        self.assertIn("Students cannot modify teacher feedback", str(ctx.exception))

    def test_08_author_teacher_can_update_feedback(self):
        """Feedback Author Test: The author teacher can update their own feedback."""
        session = MockSupabaseRBACSession(self.teacher_id, ["teacher"])
        session.feedback[self.feedback_id] = {
            "submission_id": self.submission_id,
            "author_id": self.teacher_id,
            "author_role": "TEACHER",
            "general_comments": "Initial draft comments",
        }

        updated = session.update_feedback(self.feedback_id, "Updated final comments")
        self.assertEqual(updated["general_comments"], "Updated final comments")

if __name__ == "__main__":
    unittest.main()
