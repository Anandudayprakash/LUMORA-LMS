import frappe
from frappe.tests.utils import FrappeTestCase

from lumora.services.course_service import (
    create_course,
    publish_course,
    update_course,
)


class TestCourseServiceDay13(FrappeTestCase):
    def tearDown(self):
        frappe.set_user("Administrator")

    def _delete_course(self, name):
        if name and frappe.db.exists("Lumora Course", name):
            frappe.delete_doc(
                "Lumora Course",
                name,
                ignore_permissions=True,
            )

    def test_create_course_validates_required_fields(self):
        frappe.set_user("Administrator")

        with self.assertRaises(frappe.ValidationError):
            create_course(
                title="",
                description="Course description",
                category="Python",
            )

        with self.assertRaises(frappe.ValidationError):
            create_course(
                title="Python Basics",
                description="",
                category="Python",
            )

        with self.assertRaises(frappe.ValidationError):
            create_course(
                title="Python Basics",
                description="Course description",
                category="",
            )

    def test_create_course_generates_unique_slug_and_draft_status(self):
        frappe.set_user("Administrator")

        first = create_course(
            title="Day 13 Python Basics",
            description="Learn Python basics.",
            category="Python",
        )

        second = create_course(
            title="Day 13 Python Basics",
            description="Learn Python basics again.",
            category="Python",
        )

        try:
            self.assertEqual(first.status, "Draft")
            self.assertEqual(second.status, "Draft")

            self.assertEqual(first.slug, "day-13-python-basics")
            self.assertEqual(second.slug, "day-13-python-basics-1")

            self.assertNotEqual(first.slug, second.slug)
        finally:
            self._delete_course(first.name)
            self._delete_course(second.name)

    def test_update_course_keeps_course_in_draft(self):
        frappe.set_user("Administrator")

        course = create_course(
            title="Day 13 Update Course",
            description="Original description.",
            category="Python",
        )

        try:
            updated = update_course(
                course_name=course.name,
                title="Day 13 Updated Course",
                description="Updated description.",
                category="Backend",
            )

            self.assertEqual(updated.title, "Day 13 Updated Course")
            self.assertEqual(updated.description, "Updated description.")
            self.assertEqual(updated.category, "Backend")
            self.assertEqual(updated.slug, "day-13-updated-course")
            self.assertEqual(updated.status, "Draft")
        finally:
            self._delete_course(course.name)

    def test_publish_course_is_separate_state_transition(self):
        frappe.set_user("Administrator")

        course = create_course(
            title="Day 13 Publish Course",
            description="Course ready for publishing.",
            category="Backend",
        )

        chapter = None
        lesson = None

        try:
            chapter = frappe.get_doc(
                {
                    "doctype": "Lumora Chapter",
                    "course": course.name,
                    "title": "Day 13 Publish Chapter",
                    "idx": 1,
                }
            ).insert(ignore_permissions=True)

            lesson = frappe.get_doc(
                {
                    "doctype": "Lumora Lesson",
                    "chapter": chapter.name,
                    "title": "Day 13 Publish Lesson",
                    "content": "Publish test lesson.",
                    "idx": 1,
                }
            ).insert(ignore_permissions=True)

            self.assertEqual(course.status, "Draft")

            published = publish_course(course.name)

            self.assertEqual(published.status, "Published")
        finally:
            if lesson and frappe.db.exists("Lumora Lesson", lesson.name):
                frappe.delete_doc(
                    "Lumora Lesson",
                    lesson.name,
                    ignore_permissions=True,
                )

            if chapter and frappe.db.exists("Lumora Chapter", chapter.name):
                frappe.delete_doc(
                    "Lumora Chapter",
                    chapter.name,
                    ignore_permissions=True,
                )

            self._delete_course(course.name)