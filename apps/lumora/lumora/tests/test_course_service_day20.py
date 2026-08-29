import frappe
from frappe.tests.utils import FrappeTestCase

from lumora.exceptions import ValidationException
from lumora.services.course_service import create_course, publish_course


class TestCourseServiceDay20(FrappeTestCase):
    def tearDown(self):
        frappe.set_user("Administrator")

    def _delete_course(self, name):
        if name and frappe.db.exists("Lumora Course", name):
            frappe.delete_doc(
                "Lumora Course",
                name,
                ignore_permissions=True,
            )

    def _create_chapter(self, course_name):
        chapter = frappe.get_doc(
            {
                "doctype": "Lumora Chapter",
                "course": course_name,
                "title": "Day 20 Chapter",
                "idx": 1,
            }
        )
        chapter.insert(ignore_permissions=True)
        return chapter

    def _create_lesson(self, chapter_name):
        lesson = frappe.get_doc(
            {
                "doctype": "Lumora Lesson",
                "chapter": chapter_name,
                "title": "Day 20 Lesson",
                "content": "Day 20 lesson content",
                "idx": 1,
            }
        )
        lesson.insert(ignore_permissions=True)
        return lesson

    def test_publish_course_rejects_course_without_chapters(self):
        frappe.set_user("Administrator")

        course = create_course(
            title="Day 20 Empty Course",
            description="Course without chapters.",
            category="Backend",
        )

        try:
            with self.assertRaises(ValidationException) as context:
                publish_course(course.name)

            self.assertIn(
                "at least one chapter",
                str(context.exception),
            )

            self.assertEqual(
                frappe.db.get_value(
                    "Lumora Course",
                    course.name,
                    "status",
                ),
                "Draft",
            )
        finally:
            self._delete_course(course.name)

    def test_publish_course_rejects_course_without_lessons(self):
        frappe.set_user("Administrator")

        course = create_course(
            title="Day 20 Chapter Without Lesson",
            description="Course with a chapter but no lessons.",
            category="Backend",
        )

        chapter = None

        try:
            chapter = self._create_chapter(course.name)

            with self.assertRaises(ValidationException) as context:
                publish_course(course.name)

            self.assertIn(
                "at least one lesson",
                str(context.exception),
            )

            self.assertEqual(
                frappe.db.get_value(
                    "Lumora Course",
                    course.name,
                    "status",
                ),
                "Draft",
            )
        finally:
            if chapter and frappe.db.exists("Lumora Chapter", chapter.name):
                frappe.delete_doc(
                    "Lumora Chapter",
                    chapter.name,
                    ignore_permissions=True,
                )

            self._delete_course(course.name)

    def test_publish_course_allows_complete_course(self):
        frappe.set_user("Administrator")

        course = create_course(
            title="Day 20 Complete Course",
            description="Course with chapter and lesson.",
            category="Backend",
        )

        chapter = None
        lesson = None

        try:
            chapter = self._create_chapter(course.name)
            lesson = self._create_lesson(chapter.name)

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

    def test_publish_course_rejects_already_published_course(self):
        frappe.set_user("Administrator")

        course = create_course(
            title="Day 20 Already Published Course",
            description="Course for state transition validation.",
            category="Backend",
        )

        chapter = None
        lesson = None

        try:
            chapter = self._create_chapter(course.name)
            lesson = self._create_lesson(chapter.name)

            publish_course(course.name)

            with self.assertRaises(frappe.ValidationError):
                publish_course(course.name)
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