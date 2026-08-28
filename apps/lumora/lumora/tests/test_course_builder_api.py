import frappe
from frappe.tests.utils import FrappeTestCase

from lumora.api.course_builder import (
    create_chapter,
    create_lesson,
    delete_chapter,
    delete_lesson,
    list_chapters,
    list_lessons,
    reorder_chapters,
    reorder_lessons,
    update_chapter,
    update_lesson,
)


class TestCourseBuilderAPI(FrappeTestCase):
    def setUp(self):
        self.mentor = "task14.mentor@example.com"
        self.student = "task14.student@example.com"

        self._ensure_user(
            self.mentor,
            "Task14 Mentor",
            "Mentor",
        )
        self._ensure_user(
            self.student,
            "Task14 Student",
            "Student",
        )

        frappe.set_user("Administrator")

        self.course = self._ensure_course(
            "task14-course",
            "Task 14 Course",
            self.mentor,
        )

        self.chapter_one = self._ensure_chapter(
            "Task 14 Chapter One",
            self.course,
            1,
        )
        self.chapter_two = self._ensure_chapter(
            "Task 14 Chapter Two",
            self.course,
            2,
        )
        self.chapter_three = self._ensure_chapter(
            "Task 14 Chapter Three",
            self.course,
            3,
        )

        self.lesson_one = self._ensure_lesson(
            "Task 14 Lesson One",
            self.chapter_one,
            1,
        )
        self.lesson_two = self._ensure_lesson(
            "Task 14 Lesson Two",
            self.chapter_one,
            2,
        )
        self.lesson_three = self._ensure_lesson(
            "Task 14 Lesson Three",
            self.chapter_one,
            3,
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
            return existing

        course = frappe.get_doc(
            {
                "doctype": "Lumora Course",
                "title": title,
                "slug": slug,
                "status": "Draft",
                "mentor": mentor,
            }
        )
        course.insert(ignore_permissions=True)

        return course.name

    def _ensure_chapter(self, title, course, idx):
        existing = frappe.db.get_value(
            "Lumora Chapter",
            {
                "course": course,
                "title": title,
            },
            "name",
        )

        if existing:
            frappe.db.set_value(
                "Lumora Chapter",
                existing,
                "idx",
                idx,
            )
            return existing

        chapter = frappe.get_doc(
            {
                "doctype": "Lumora Chapter",
                "course": course,
                "title": title,
                "idx": idx,
            }
        )
        chapter.insert(ignore_permissions=True)

        return chapter.name

    def _ensure_lesson(self, title, chapter, idx):
        existing = frappe.db.get_value(
            "Lumora Lesson",
            {
                "chapter": chapter,
                "title": title,
            },
            "name",
        )

        if existing:
            frappe.db.set_value(
                "Lumora Lesson",
                existing,
                "idx",
                idx,
            )
            return existing

        lesson = frappe.get_doc(
            {
                "doctype": "Lumora Lesson",
                "chapter": chapter,
                "title": title,
                "idx": idx,
            }
        )
        lesson.insert(ignore_permissions=True)

        return lesson.name

    def _chapter_indexes(self):
        rows = frappe.get_all(
            "Lumora Chapter",
            filters={"course": self.course},
            fields=["name", "idx"],
            order_by="idx asc",
        )
        return [row.idx for row in rows]

    def _lesson_indexes(self):
        rows = frappe.get_all(
            "Lumora Lesson",
            filters={"chapter": self.chapter_one},
            fields=["name", "idx"],
            order_by="idx asc",
        )
        return [row.idx for row in rows]

    def test_student_cannot_manage_chapters(self):
        frappe.set_user(self.student)

        with self.assertRaises(frappe.PermissionError):
            create_chapter(
                self.course,
                "Student Chapter",
                1,
            )

    def test_mentor_can_create_update_and_delete_chapter(self):
        frappe.set_user(self.mentor)

        chapter = create_chapter(
            self.course,
            "CRUD Chapter",
            4,
        )

        self.assertEqual(chapter["title"], "CRUD Chapter")
        self.assertEqual(chapter["idx"], 4)

        updated = update_chapter(
            chapter["name"],
            "Updated CRUD Chapter",
        )

        self.assertEqual(
            updated["title"],
            "Updated CRUD Chapter",
        )

        result = delete_chapter(chapter["name"])

        self.assertTrue(result["success"])

    def test_mentor_can_create_update_and_delete_lesson(self):
        frappe.set_user(self.mentor)

        lesson = create_lesson(
            self.chapter_one,
            "CRUD Lesson",
            content="Test content",
            video_url="https://example.com/video",
            idx=4,
        )

        self.assertEqual(
            lesson["title"],
            "CRUD Lesson",
        )

        updated = update_lesson(
            lesson["name"],
            "Updated CRUD Lesson",
            content="Updated content",
            video_url="https://example.com/new-video",
        )

        self.assertEqual(
            updated["title"],
            "Updated CRUD Lesson",
        )
        self.assertEqual(
            updated["content"],
            "Updated content",
        )

        result = delete_lesson(lesson["name"])

        self.assertTrue(result["success"])

    def test_chapter_reorder_has_no_duplicate_indexes(self):
        frappe.set_user(self.mentor)

        result = reorder_chapters(
            self.course,
            self.chapter_three,
            1,
        )

        indexes = [row["idx"] for row in result]

        self.assertEqual(len(indexes), len(set(indexes)))
        self.assertEqual(indexes, sorted(indexes))
        self.assertEqual(indexes[:3], [1, 2, 3])

    def test_lesson_reorder_has_no_duplicate_indexes(self):
        frappe.set_user(self.mentor)

        result = reorder_lessons(
            self.chapter_one,
            self.lesson_three,
            1,
        )

        indexes = [row["idx"] for row in result]

        self.assertEqual(len(indexes), len(set(indexes)))
        self.assertEqual(indexes, sorted(indexes))
        self.assertEqual(indexes[:3], [1, 2, 3])

    def test_list_chapters_and_lessons(self):
        frappe.set_user(self.mentor)

        chapters = list_chapters(self.course)
        lessons = list_lessons(self.chapter_one)

        self.assertTrue(
            any(
                chapter["name"] == self.chapter_one
                for chapter in chapters
            )
        )

        self.assertTrue(
            any(
                lesson["name"] == self.lesson_one
                for lesson in lessons
            )
        )

    def test_partial_failure_rolls_back_chapter_reorder(self):
        frappe.set_user(self.mentor)

        before = {
            row["name"]: row["idx"]
            for row in frappe.get_all(
                "Lumora Chapter",
                filters={"course": self.course},
                fields=["name", "idx"],
            )
        }

        original_set_value = frappe.db.set_value
        calls = {"count": 0}

        def failing_set_value(doctype, name, fieldname, value, *args, **kwargs):
            if doctype == "Lumora Chapter" and fieldname == "idx":
                calls["count"] += 1

                if calls["count"] == 2:
                    raise RuntimeError("simulated reorder failure")

            return original_set_value(
                doctype,
                name,
                fieldname,
                value,
                *args,
                **kwargs,
            )

        frappe.db.set_value = failing_set_value

        try:
            with self.assertRaises(RuntimeError):
                reorder_chapters(
                    self.course,
                    self.chapter_three,
                    1,
                )
        finally:
            frappe.db.set_value = original_set_value

        after = {
            row["name"]: row["idx"]
            for row in frappe.get_all(
                "Lumora Chapter",
                filters={"course": self.course},
                fields=["name", "idx"],
            )
        }

        self.assertEqual(after, before)

        indexes = list(after.values())

        self.assertEqual(
            len(indexes),
            len(set(indexes)),
        )
