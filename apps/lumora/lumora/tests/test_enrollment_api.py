import frappe
from frappe.tests.utils import FrappeTestCase

from lumora.api.enrollment import (
    enroll,
    list_my_enrollments,
    unenroll,
)
from lumora.services.enrollment_service import verify_enrollment


class TestEnrollmentAPI(FrappeTestCase):
    def setUp(self):
        self.student = "day16.student@example.com"
        self.mentor = "day16.mentor@example.com"

        self._ensure_user(
            self.student,
            "Day16 Student",
            "Student",
        )
        self._ensure_user(
            self.mentor,
            "Day16 Mentor",
            "Mentor",
        )

        frappe.set_user("Administrator")

        self.course = self._ensure_course()

        self._remove_enrollment()

    def tearDown(self):
        frappe.set_user("Administrator")

    def _ensure_user(self, email, first_name, role):
        if not frappe.db.exists("User", email):
            frappe.get_doc(
                {
                    "doctype": "User",
                    "email": email,
                    "first_name": first_name,
                    "roles": [{"role": role}],
                    "send_welcome_email": 0,
                }
            ).insert(ignore_permissions=True)

    def _ensure_course(self):
        existing = frappe.db.get_value(
            "Lumora Course",
            {"slug": "day16-enrollment-course"},
            "name",
        )

        if existing:
            frappe.db.set_value(
                "Lumora Course",
                existing,
                "status",
                "Published",
            )
            frappe.db.set_value(
                "Lumora Course",
                existing,
                "mentor",
                self.mentor,
            )
            return existing

        course = frappe.get_doc(
            {
                "doctype": "Lumora Course",
                "title": "Day 16 Enrollment Course",
                "slug": "day16-enrollment-course",
                "status": "Published",
                "mentor": self.mentor,
            }
        )
        course.insert(ignore_permissions=True)

        return course.name

    def _remove_enrollment(self):
        enrollments = frappe.get_all(
            "Lumora Enrollment",
            filters={
                "student": self.student,
                "course": self.course,
            },
            pluck="name",
        )

        for enrollment in enrollments:
            frappe.delete_doc(
                "Lumora Enrollment",
                enrollment,
                ignore_permissions=True,
            )

    def test_enroll_and_list_my_enrollments(self):
        frappe.set_user(self.student)

        result = enroll(self.course)

        self.assertEqual(result["student"], self.student)
        self.assertEqual(result["course"], self.course)
        self.assertEqual(result["status"], "Active")

        enrollments = list_my_enrollments()

        self.assertEqual(len(enrollments), 1)
        self.assertEqual(enrollments[0]["course"], self.course)
        self.assertEqual(enrollments[0]["status"], "Active")

    def test_verify_enrollment_allows_active_student(self):
        frappe.set_user(self.student)

        enroll(self.course)

        self.assertTrue(
            verify_enrollment(self.course)
        )

    def test_verify_enrollment_rejects_unenrolled_student(self):
        frappe.set_user(self.student)

        with self.assertRaises(frappe.PermissionError):
            verify_enrollment(self.course)

    def test_unenroll_revokes_enrollment(self):
        frappe.set_user(self.student)

        enroll(self.course)

        result = unenroll(self.course)

        self.assertTrue(result["success"])
        self.assertEqual(result["status"], "Revoked")

        with self.assertRaises(frappe.PermissionError):
            verify_enrollment(self.course)

    def test_guest_is_rejected(self):
        frappe.set_user("Guest")

        with self.assertRaises(frappe.PermissionError):
            list_my_enrollments()
