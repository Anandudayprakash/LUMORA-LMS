import frappe
from frappe.tests.utils import FrappeTestCase

from lumora.api.mentor_courses import get_my_authored_courses


class TestMentorCoursesAPI(FrappeTestCase):
    def setUp(self):
        self.mentor = "day16.authored.mentor@example.com"
        self.other_mentor = "day16.other.mentor@example.com"

        self._ensure_user(
            self.mentor,
            "Day16 Authored Mentor",
            "Mentor",
        )
        self._ensure_user(
            self.other_mentor,
            "Day16 Other Mentor",
            "Mentor",
        )

        frappe.set_user("Administrator")

        self.course_one = self._ensure_course(
            "day16-authored-course-one",
            "Day 16 Authored Course One",
            self.mentor,
        )
        self.course_two = self._ensure_course(
            "day16-authored-course-two",
            "Day 16 Authored Course Two",
            self.mentor,
        )
        self.other_course = self._ensure_course(
            "day16-other-mentor-course",
            "Day 16 Other Mentor Course",
            self.other_mentor,
        )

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

    def _ensure_course(self, slug, title, mentor):
        existing = frappe.db.get_value(
            "Lumora Course",
            {"slug": slug},
            "name",
        )

        if existing:
            frappe.db.set_value(
                "Lumora Course",
                existing,
                {
                    "title": title,
                    "mentor": mentor,
                },
            )
            return existing

        course = frappe.get_doc(
            {
                "doctype": "Lumora Course",
                "title": title,
                "slug": slug,
                "status": "Published",
                "mentor": mentor,
            }
        )
        course.insert(ignore_permissions=True)

        return course.name

    def test_returns_only_courses_authored_by_current_mentor(self):
        frappe.set_user(self.mentor)

        result = get_my_authored_courses()

        course_names = {
            course["name"]
            for course in result
        }

        self.assertIn(self.course_one, course_names)
        self.assertIn(self.course_two, course_names)
        self.assertNotIn(self.other_course, course_names)

    def test_guest_is_rejected(self):
        frappe.set_user("Guest")

        with self.assertRaises(frappe.PermissionError):
            get_my_authored_courses()
