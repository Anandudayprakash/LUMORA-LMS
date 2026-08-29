import frappe

from lumora.api.permissions import get_current_user


def enroll(course, student=None):
    """Enroll a student in a published course."""

    student = student or frappe.session.user

    if student == "Guest":
        frappe.throw(
            "Authentication required",
            frappe.PermissionError,
        )

    course_doc = frappe.db.get_value(
        "Lumora Course",
        course,
        ["name", "status"],
        as_dict=True,
    )

    if not course_doc:
        frappe.throw(
            "Course not found",
            frappe.DoesNotExistError,
        )

    if course_doc.status != "Published":
        frappe.throw(
            "Course is not published",
            frappe.ValidationError,
        )

    existing = frappe.db.exists(
        "Lumora Enrollment",
        {
            "student": student,
            "course": course_doc.name,
            "status": "Active",
        },
    )

    if existing:
        frappe.throw(
            "You are already enrolled in this course",
            frappe.ValidationError,
        )

    enrollment = frappe.get_doc(
        {
            "doctype": "Lumora Enrollment",
            "student": student,
            "course": course_doc.name,
            "status": "Active",
        }
    )

    enrollment.insert(ignore_permissions=True)

    return {
        "name": enrollment.name,
        "student": enrollment.student,
        "course": enrollment.course,
        "enrolled_on": enrollment.enrolled_on,
        "status": enrollment.status,
    }


def unenroll(course, student=None):
    """Revoke the current student's active enrollment."""

    student = student or frappe.session.user

    if student == "Guest":
        frappe.throw(
            "Authentication required",
            frappe.PermissionError,
        )

    enrollment = frappe.db.get_value(
        "Lumora Enrollment",
        {
            "student": student,
            "course": course,
            "status": "Active",
        },
        "name",
    )

    if not enrollment:
        frappe.throw(
            "Active enrollment not found",
            frappe.DoesNotExistError,
        )

    frappe.db.set_value(
        "Lumora Enrollment",
        enrollment,
        "status",
        "Revoked",
    )

    return {
        "success": True,
        "name": enrollment,
        "status": "Revoked",
    }


def list_my_enrollments(student=None):
    """Return all enrollments belonging to the current student."""

    student = student or frappe.session.user

    if student == "Guest":
        frappe.throw(
            "Authentication required",
            frappe.PermissionError,
        )

    return frappe.get_all(
        "Lumora Enrollment",
        filters={"student": student},
        fields=[
            "name",
            "student",
            "course",
            "enrolled_on",
            "status",
        ],
        order_by="enrolled_on desc",
    )


def verify_enrollment(course, user=None):
    """
    Verify that the user has an active enrollment in the course.

    This is the single enrollment guard that should be reused
    by enrollment-gated content APIs.
    """

    user = user or get_current_user()

    if user == "Guest":
        frappe.throw(
            "Authentication required",
            frappe.PermissionError,
        )

    enrollment = frappe.db.exists(
        "Lumora Enrollment",
        {
            "student": user,
            "course": course,
            "status": "Active",
        },
    )

    if not enrollment:
        frappe.throw(
            "Active enrollment required",
            frappe.PermissionError,
        )

    return True
