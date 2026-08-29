import frappe

from lumora.api.permissions import get_current_user


COURSE_FIELDS = [
    "name",
    "title",
    "slug",
    "description",
    "category",
    "status",
    "mentor",
    "thumbnail",
]


def get_my_authored_courses(mentor=None):
    """Return courses authored by the current mentor."""

    mentor = mentor or get_current_user()

    if mentor == "Guest":
        frappe.throw(
            "Authentication required",
            frappe.PermissionError,
        )

    return frappe.get_all(
        "Lumora Course",
        filters={"mentor": mentor},
        fields=COURSE_FIELDS,
        order_by="modified desc",
    )
