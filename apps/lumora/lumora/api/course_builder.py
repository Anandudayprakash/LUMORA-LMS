import frappe

from lumora.services.course_builder_service import (
    create_chapter as create_chapter_service,
    create_lesson as create_lesson_service,
    delete_chapter as delete_chapter_service,
    delete_lesson as delete_lesson_service,
    list_chapters as list_chapters_service,
    list_lessons as list_lessons_service,
    reorder_chapters as reorder_chapters_service,
    reorder_lessons as reorder_lessons_service,
    update_chapter as update_chapter_service,
    update_lesson as update_lesson_service,
)


@frappe.whitelist()
def create_chapter(course, title, idx=1):
    return create_chapter_service(course, title, idx)


@frappe.whitelist()
def update_chapter(chapter_name, title=None):
    return update_chapter_service(chapter_name, title)


@frappe.whitelist()
def delete_chapter(chapter_name):
    return delete_chapter_service(chapter_name)


@frappe.whitelist()
def list_chapters(course):
    return list_chapters_service(course)


@frappe.whitelist()
def create_lesson(
    chapter,
    title,
    content=None,
    video_url=None,
    idx=1,
):
    return create_lesson_service(
        chapter,
        title,
        content,
        video_url,
        idx,
    )


@frappe.whitelist()
def update_lesson(
    lesson_name,
    title=None,
    content=None,
    video_url=None,
):
    return update_lesson_service(
        lesson_name,
        title,
        content,
        video_url,
    )


@frappe.whitelist()
def delete_lesson(lesson_name):
    return delete_lesson_service(lesson_name)


@frappe.whitelist()
def list_lessons(chapter):
    return list_lessons_service(chapter)


@frappe.whitelist()
def reorder_chapters(course, chapter_name, new_idx):
    return reorder_chapters_service(
        course,
        chapter_name,
        new_idx,
    )


@frappe.whitelist()
def reorder_lessons(chapter, lesson_name, new_idx):
    return reorder_lessons_service(
        chapter,
        lesson_name,
        new_idx,
    )
