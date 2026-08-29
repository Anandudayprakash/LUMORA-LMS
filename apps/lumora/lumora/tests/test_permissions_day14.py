import frappe
from frappe.tests.utils import FrappeTestCase

from lumora.api.permissions import verify_course_access
from lumora.exceptions import PermissionException


class TestCourseAccessDay14(FrappeTestCase):
    def setUp(self):
        self.mentor = "day14.mentor@example.com"
        self.student = "day14.student@example.com"
        self.other_student = "day14.other@example.com"

        users = [
            (
                self.mentor,
                "Day14 Mentor",
                [{"role": "Mentor"}],
            ),
            (
                self.student,
                "Day14 Student",
                [{"role": "Student"}],
            ),
            (
                self.other_student,
                "Day14 Other Student",
                [{"role": "Student"}],
            ),
        ]

        for email, first_name, roles in users:
            if not frappe.db.exists("User", email):
                frappe.get_doc({
                    "doctype": "User",
                    "email": email,
                    "first_name": first_name,
                    "roles": roles,
                    "send_welcome_email": 0,
                }).insert(ignore_permissions=True)

        frappe.set_user(self.mentor)

        self.published_course = frappe.get_doc({
            "doctype": "Lumora Course",
            "title": "Day 14 Published Course",
            "slug": "day-14-published-course",
            "status": "Published",
            "mentor": self.mentor,
        }).insert(ignore_permissions=True)

        self.draft_course = frappe.get_doc({
            "doctype": "Lumora Course",
            "title": "Day 14 Draft Course",
            "slug": "day-14-draft-course",
            "status": "Draft",
            "mentor": self.mentor,
        }).insert(ignore_permissions=True)

    def tearDown(self):
        frappe.set_user("Administrator")

        for course in [
            self.published_course,
            self.draft_course,
        ]:
            if frappe.db.exists("Lumora Enrollment", {"course": course.name}):
                enrollments = frappe.get_all(
                    "Lumora Enrollment",
                    filters={"course": course.name},
                    pluck="name",
                )

                for enrollment in enrollments:
                    frappe.delete_doc(
                        "Lumora Enrollment",
                        enrollment,
                        ignore_permissions=True,
                    )

            if frappe.db.exists("Lumora Course", course.name):
                frappe.delete_doc(
                    "Lumora Course",
                    course.name,
                    ignore_permissions=True,
                )

    def test_admin_can_access_any_course(self):
        frappe.set_user("Administrator")

        result = verify_course_access(
            self.draft_course.name,
        )

        self.assertTrue(result)

    def test_mentor_can_access_owned_course(self):
        frappe.set_user(self.mentor)

        result = verify_course_access(
            self.draft_course.name,
        )

        self.assertTrue(result)

    def test_enrolled_student_can_access_published_course(self):
        frappe.set_user(self.student)

        frappe.get_doc({
            "doctype": "Lumora Enrollment",
            "student": self.student,
            "course": self.published_course.name,
            "status": "Active",
        }).insert(ignore_permissions=True)

        result = verify_course_access(
            self.published_course.name,
        )

        self.assertTrue(result)

    def test_unenrolled_student_cannot_access_published_course(self):
        frappe.set_user(self.other_student)

        with self.assertRaises(PermissionException):
            verify_course_access(
                self.published_course.name,
            )

    def test_student_cannot_access_draft_course(self):
        frappe.set_user(self.student)

        with self.assertRaises(PermissionException):
            verify_course_access(
                self.draft_course.name,
            )