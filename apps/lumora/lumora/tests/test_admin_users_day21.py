import frappe
from frappe.tests.utils import FrappeTestCase

from lumora.api.admin_users import list_users


class TestAdminUsersDay21(FrappeTestCase):
    def setUp(self):
        self.admin = "day21.admin@example.com"
        self.student_one = "day21.user.one@example.com"
        self.student_two = "day21.user.two@example.com"

        self._ensure_user(
            self.admin,
            "Day21 Admin",
            "System Manager",
        )
        self._ensure_user(
            self.student_one,
            "Day21 User One",
            "Student",
        )
        self._ensure_user(
            self.student_two,
            "Day21 User Two",
            "Student",
        )

        frappe.set_user(self.admin)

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

    def test_list_users_returns_pagination_metadata(self):
        result = list_users(
            page=1,
            page_size=2,
        )

        self.assertIn("users", result)
        self.assertIn("total", result)
        self.assertEqual(result["page"], 1)
        self.assertEqual(result["page_size"], 2)
        self.assertLessEqual(len(result["users"]), 2)

    def test_list_users_supports_enabled_filter(self):
        frappe.db.set_value(
            "User",
            self.student_one,
            "enabled",
            1,
        )

        result = list_users(
            page=1,
            page_size=20,
            enabled=1,
        )

        self.assertTrue(
            all(user["enabled"] == 1 for user in result["users"])
        )

    def test_list_users_supports_role_filter(self):
        result = list_users(
            page=1,
            page_size=20,
            role="Student",
        )

        user_names = {user["name"] for user in result["users"]}

        self.assertIn(self.student_one, user_names)
        self.assertIn(self.student_two, user_names)

    def test_list_users_rejects_invalid_pagination(self):
        with self.assertRaises(frappe.ValidationError):
            list_users(
                page="invalid",
                page_size=20,
            )

    def test_list_users_requires_system_manager(self):
        frappe.set_user(self.student_one)

        with self.assertRaises(frappe.PermissionError):
            list_users(
                page=1,
                page_size=20,
            )