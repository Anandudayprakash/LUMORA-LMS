import frappe

from lumora.services.enrollment_service import (
    enroll as enroll_service,
    unenroll as unenroll_service,
    list_my_enrollments as list_my_enrollments_service,
)


@frappe.whitelist()
def enroll(course):
    return enroll_service(course=course)


@frappe.whitelist()
def unenroll(course):
    return unenroll_service(course=course)


@frappe.whitelist()
def list_my_enrollments():
    return list_my_enrollments_service()
