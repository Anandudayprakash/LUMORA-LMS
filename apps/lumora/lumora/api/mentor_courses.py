import frappe

from lumora.services.mentor_course_service import (
    get_my_authored_courses as get_my_authored_courses_service,
)


@frappe.whitelist()
def get_my_authored_courses():
    return get_my_authored_courses_service()
