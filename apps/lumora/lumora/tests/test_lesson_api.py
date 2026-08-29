import frappe
from frappe.tests.utils import FrappeTestCase

from lumora.api.lesson import get_lesson
from lumora.services.file_service import save_private_file


class TestLessonAPI(FrappeTestCase):
    def setUp(self):
        self.student = "day19.student@example.com"
        self.other_student = "day19.other@example.com"
        self.mentor = "day19.mentor@example.com"

        self._ensure_user(
            self.student,
            "Day19 Student",
            "Student",
        )
        self._ensure_user(
            self.other_student,
            "Day19 Other Student",
            "Student",
        )
        self._ensure_user(
            self.mentor,
            "Day19 Mentor",
            "Mentor",
        )

        frappe.set_user("Administrator")

        self.course = self._ensure_course()
        self.chapter = self._ensure_chapter()
        self.lesson = self._ensure_lesson()

        self._remove_enrollments()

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
            {"slug": "day19-lesson-course"},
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
                "title": "Day 19 Lesson Course",
                "slug": "day19-lesson-course",
                "description": "Day 19 lesson content test course",
                "status": "Published",
                "mentor": self.mentor,
            }
        )
        course.insert(ignore_permissions=True)

        return course.name

    def _ensure_chapter(self):
        existing = frappe.db.get_value(
            "Lumora Chapter",
            {
                "course": self.course,
                "title": "Day 19 Chapter",
            },
            "name",
        )

        if existing:
            return existing

        chapter = frappe.get_doc(
            {
                "doctype": "Lumora Chapter",
                "course": self.course,
                "title": "Day 19 Chapter",
                "idx": 1,
            }
        )
        chapter.insert(ignore_permissions=True)

        return chapter.name

    def _ensure_lesson(self):
        existing = frappe.db.get_value(
            "Lumora Lesson",
            {
                "chapter": self.chapter,
                "title": "Day 19 Lesson",
            },
            "name",
        )

        if existing:
            return existing

        lesson = frappe.get_doc(
            {
                "doctype": "Lumora Lesson",
                "chapter": self.chapter,
                "title": "Day 19 Lesson",
                "content": "Private Day 19 lesson content",
                "video_url": "https://example.com/day19-video",
                "idx": 1,
            }
        )
        lesson.insert(ignore_permissions=True)

        return lesson.name

    def _remove_enrollments(self):
        enrollments = frappe.get_all(
            "Lumora Enrollment",
            filters={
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

    def _enroll_student(self, student):
        frappe.get_doc(
            {
                "doctype": "Lumora Enrollment",
                "student": student,
                "course": self.course,
                "status": "Active",
            }
        ).insert(ignore_permissions=True)

    def test_enrolled_student_can_access_lesson_content(self):
        self._enroll_student(self.student)

        frappe.set_user(self.student)

        result = get_lesson(self.lesson)

        self.assertEqual(result["name"], self.lesson)
        self.assertEqual(result["title"], "Day 19 Lesson")
        self.assertEqual(
            result["content"],
            "Private Day 19 lesson content",
        )
        self.assertEqual(
            result["video_url"],
            "https://example.com/day19-video",
        )

    def test_unenrolled_authenticated_student_is_rejected(self):
        frappe.set_user(self.other_student)

        with self.assertRaises(frappe.PermissionError):
            get_lesson(self.lesson)

    def test_guest_is_rejected(self):
        frappe.set_user("Guest")

        with self.assertRaises(frappe.PermissionError):
            get_lesson(self.lesson)

    def test_missing_lesson_is_rejected(self):
        self._enroll_student(self.student)

        frappe.set_user(self.student)

        with self.assertRaises(frappe.DoesNotExistError):
            get_lesson("does-not-exist-day19")

    def test_draft_course_lesson_is_not_exposed(self):
        self._enroll_student(self.student)

        frappe.db.set_value(
            "Lumora Course",
            self.course,
            "status",
            "Draft",
        )

        frappe.set_user(self.student)

        with self.assertRaises(frappe.DoesNotExistError):
            get_lesson(self.lesson)

    def test_lesson_attachment_is_saved_as_private_file(self):
        self._enroll_student(self.student)

        frappe.set_user(self.mentor)

        result = save_private_file(
            file_name="day19-test.txt",
            content=b"Day 19 private lesson attachment",
            attached_to_doctype="Lumora Lesson",
            attached_to_name=self.lesson,
        )

        self.assertTrue(result["is_private"])
        self.assertTrue(
            result["file_url"].startswith("/private/files/")
        )