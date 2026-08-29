import frappe

from lumora.services.enrollment_service import verify_enrollment


def get_lesson(lesson_name):
    """Return lesson content for an actively enrolled student."""

    lesson = frappe.db.get_value(
        "Lumora Lesson",
        lesson_name,
        [
            "name",
            "chapter",
            "title",
            "content",
            "video_url",
        ],
        as_dict=True,
    )

    if not lesson:
        frappe.throw(
            "Lesson not found",
            frappe.DoesNotExistError,
        )

    chapter = frappe.db.get_value(
        "Lumora Chapter",
        lesson.chapter,
        ["name", "course"],
        as_dict=True,
    )

    if not chapter:
        frappe.throw(
            "Chapter not found",
            frappe.DoesNotExistError,
        )

    course = frappe.db.get_value(
        "Lumora Course",
        chapter.course,
        ["name", "status"],
        as_dict=True,
    )

    if not course:
        frappe.throw(
            "Course not found",
            frappe.DoesNotExistError,
        )

    if course.status != "Published":
        frappe.throw(
            "Lesson not found",
            frappe.DoesNotExistError,
        )

    verify_enrollment(course.name)

    return {
        "name": lesson.name,
        "title": lesson.title,
        "content": lesson.content,
        "video_url": lesson.video_url,
    }