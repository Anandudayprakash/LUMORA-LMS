import frappe

from lumora.services.lesson_service import (
    get_lesson as get_lesson_service,
)


@frappe.whitelist()
def get_lesson(lesson_name):
    return get_lesson_service(lesson_name)