import frappe
from frappe.tests.utils import FrappeTestCase

from lumora.utils.queries import get_children, paginate_query


class TestQueryHelpers(FrappeTestCase):
    def setUp(self):
        self.mentor = "day17.query.mentor@example.com"

        self._ensure_user(
            self.mentor,
            "Day17 Query Mentor",
            "Mentor",
        )

        frappe.set_user("Administrator")

        self.course = self._ensure_course()

        self._remove_chapters()

        self.chapter_one = self._create_chapter(
            "Day 17 Query Chapter One",
            1,
        )
        self.chapter_two = self._create_chapter(
            "Day 17 Query Chapter Two",
            2,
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

    def _ensure_course(self):
        existing = frappe.db.get_value(
            "Lumora Course",
            {"slug": "day17-query-course"},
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
                "title": "Day 17 Query Course",
                "slug": "day17-query-course",
                "status": "Published",
                "mentor": self.mentor,
            }
        )
        course.insert(ignore_permissions=True)

        return course.name

    def _remove_chapters(self):
        chapters = frappe.get_all(
            "Lumora Chapter",
            filters={"course": self.course},
            pluck="name",
        )

        for chapter in chapters:
            frappe.delete_doc(
                "Lumora Chapter",
                chapter,
                ignore_permissions=True,
            )

    def _create_chapter(self, title, idx):
        chapter = frappe.get_doc(
            {
                "doctype": "Lumora Chapter",
                "course": self.course,
                "title": title,
                "idx": idx,
            }
        )
        chapter.insert(ignore_permissions=True)

        return chapter.name

    def test_get_children_returns_ordered_children(self):
        result = get_children(
            "Lumora Chapter",
            "course",
            self.course,
            ["name", "course", "title", "idx"],
            "idx asc",
        )

        self.assertEqual(len(result), 2)

        self.assertEqual(
            [chapter["name"] for chapter in result],
            [self.chapter_one, self.chapter_two],
        )

        self.assertEqual(
            [chapter["title"] for chapter in result],
            [
                "Day 17 Query Chapter One",
                "Day 17 Query Chapter Two",
            ],
        )
    def test_paginate_query_returns_consistent_metadata(self):
        result = paginate_query(
            "Lumora Chapter",
            filters={"course": self.course},
            fields=["name", "course", "title", "idx"],
            order_by="idx asc",
            page=1,
            page_size=1,
        )

        self.assertEqual(result["total"], 2)
        self.assertEqual(result["page"], 1)
        self.assertEqual(result["page_size"], 1)
        self.assertEqual(len(result["records"]), 1)
        self.assertEqual(result["records"][0]["name"], self.chapter_one)

    def test_paginate_query_rejects_invalid_pagination(self):
        with self.assertRaises(frappe.ValidationError):
            paginate_query(
                "Lumora Chapter",
                page=0,
                page_size=10,
            )

        with self.assertRaises(frappe.ValidationError):
            paginate_query(
                "Lumora Chapter",
                page=1,
                page_size=0,
            )

        with self.assertRaises(frappe.ValidationError):
            paginate_query(
                "Lumora Chapter",
                page="invalid",
                page_size=10,
            )