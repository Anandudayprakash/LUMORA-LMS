import frappe

from lumora.api.permissions import require_course_builder
from lumora.utils.queries import get_children


def _get_course(course_name):
    course = frappe.db.get_value(
        "Lumora Course",
        course_name,
        ["name", "mentor", "owner"],
        as_dict=True,
    )

    if not course:
        frappe.throw("Course not found", frappe.DoesNotExistError)

    return course


def _get_chapter(chapter_name):
    chapter = frappe.db.get_value(
        "Lumora Chapter",
        chapter_name,
        ["name", "course", "title", "idx"],
        as_dict=True,
    )

    if not chapter:
        frappe.throw("Chapter not found", frappe.DoesNotExistError)

    return chapter


def _get_lesson(lesson_name):
    lesson = frappe.db.get_value(
        "Lumora Lesson",
        lesson_name,
        ["name", "chapter", "title", "content", "video_url", "idx"],
        as_dict=True,
    )

    if not lesson:
        frappe.throw("Lesson not found", frappe.DoesNotExistError)

    return lesson


def _require_course_access(course):
    require_course_builder()

    current_user = frappe.session.user

    if (
        "System Manager" in frappe.get_roles(current_user)
        or course.mentor == current_user
        or course.owner == current_user
    ):
        return True

    frappe.throw(
        "You are not authorized to manage this course.",
        frappe.PermissionError,
    )


def _require_chapter_access(chapter):
    course = _get_course(chapter.course)
    _require_course_access(course)
    return course


def _require_lesson_access(lesson):
    chapter = _get_chapter(lesson.chapter)
    course = _get_course(chapter.course)
    _require_course_access(course)
    return chapter, course


def _validate_idx(idx):
    try:
        idx = int(idx)
    except (TypeError, ValueError):
        frappe.throw("Idx must be an integer", frappe.ValidationError)

    if idx < 1:
        frappe.throw("Idx must be at least 1", frappe.ValidationError)

    return idx


def _shift_siblings(doctype, parent_field, parent_value, start_idx, delta, exclude_name=None):
    filters = {
        parent_field: parent_value,
        "idx": [">=", start_idx],
    }

    if exclude_name:
        filters["name"] = ["!=", exclude_name]

    siblings = frappe.get_all(
        doctype,
        filters=filters,
        fields=["name", "idx"],
        order_by="idx desc" if delta > 0 else "idx asc",
    )

    for sibling in siblings:
        frappe.db.set_value(
            doctype,
            sibling.name,
            "idx",
            sibling.idx + delta,
        )


def create_chapter(course, title, idx):
    course_doc = _get_course(course)
    _require_course_access(course_doc)

    idx = _validate_idx(idx)

    _shift_siblings(
        "Lumora Chapter",
        "course",
        course,
        idx,
        1,
    )

    chapter = frappe.get_doc(
        {
            "doctype": "Lumora Chapter",
            "course": course,
            "title": title,
            "idx": idx,
        }
    )
    chapter.insert(ignore_permissions=True)

    return {
        "name": chapter.name,
        "course": chapter.course,
        "title": chapter.title,
        "idx": chapter.idx,
    }


def update_chapter(chapter_name, title=None):
    chapter = _get_chapter(chapter_name)
    _require_chapter_access(chapter)

    chapter_doc = frappe.get_doc("Lumora Chapter", chapter_name)

    if title is not None:
        chapter_doc.title = title

    chapter_doc.save(ignore_permissions=True)

    return {
        "name": chapter_doc.name,
        "course": chapter_doc.course,
        "title": chapter_doc.title,
        "idx": chapter_doc.idx,
    }


def delete_chapter(chapter_name):
    chapter = _get_chapter(chapter_name)
    _require_chapter_access(chapter)

    deleted_idx = chapter.idx

    frappe.delete_doc(
        "Lumora Chapter",
        chapter_name,
        ignore_permissions=True,
    )

    _shift_siblings(
        "Lumora Chapter",
        "course",
        chapter.course,
        deleted_idx + 1,
        -1,
    )

    return {"success": True}


def list_chapters(course):
    course_doc = _get_course(course)
    _require_course_access(course_doc)

    return get_children(
        "Lumora Chapter",
        "course",
        course,
        ["name", "course", "title", "idx"],
        "idx asc",
    )


def create_lesson(chapter, title, content=None, video_url=None, idx=1):
    chapter_doc = _get_chapter(chapter)
    _require_chapter_access(chapter_doc)

    idx = _validate_idx(idx)

    _shift_siblings(
        "Lumora Lesson",
        "chapter",
        chapter,
        idx,
        1,
    )

    lesson = frappe.get_doc(
        {
            "doctype": "Lumora Lesson",
            "chapter": chapter,
            "title": title,
            "content": content,
            "video_url": video_url,
            "idx": idx,
        }
    )
    lesson.insert(ignore_permissions=True)

    return {
        "name": lesson.name,
        "chapter": lesson.chapter,
        "title": lesson.title,
        "content": lesson.content,
        "video_url": lesson.video_url,
        "idx": lesson.idx,
    }


def update_lesson(lesson_name, title=None, content=None, video_url=None):
    lesson = _get_lesson(lesson_name)
    _require_lesson_access(lesson)

    lesson_doc = frappe.get_doc("Lumora Lesson", lesson_name)

    if title is not None:
        lesson_doc.title = title

    if content is not None:
        lesson_doc.content = content

    if video_url is not None:
        lesson_doc.video_url = video_url

    lesson_doc.save(ignore_permissions=True)

    return {
        "name": lesson_doc.name,
        "chapter": lesson_doc.chapter,
        "title": lesson_doc.title,
        "content": lesson_doc.content,
        "video_url": lesson_doc.video_url,
        "idx": lesson_doc.idx,
    }


def delete_lesson(lesson_name):
    lesson = _get_lesson(lesson_name)
    _require_lesson_access(lesson)

    deleted_idx = lesson.idx

    frappe.delete_doc(
        "Lumora Lesson",
        lesson_name,
        ignore_permissions=True,
    )

    _shift_siblings(
        "Lumora Lesson",
        "chapter",
        lesson.chapter,
        deleted_idx + 1,
        -1,
    )

    return {"success": True}


def list_lessons(chapter):
    chapter_doc = _get_chapter(chapter)
    _require_chapter_access(chapter_doc)

    return get_children(
        "Lumora Lesson",
        "chapter",
        chapter,
        ["name", "chapter", "title", "content", "video_url", "idx"],
        "idx asc",
    )

def _reorder_items(doctype, parent_field, parent_value, item_name, new_idx):
    new_idx = _validate_idx(new_idx)

    items = frappe.get_all(
        doctype,
        filters={parent_field: parent_value},
        fields=["name", "idx"],
        order_by="idx asc",
    )

    item = next((item for item in items if item.name == item_name), None)

    if not item:
        frappe.throw(
            f"{doctype} not found",
            frappe.DoesNotExistError,
        )

    max_idx = len(items)
    new_idx = min(new_idx, max_idx)

    old_idx = item.idx

    if old_idx == new_idx:
        return items

    savepoint = f"reorder_{doctype.lower().replace(' ', '_')}"

    frappe.db.savepoint(savepoint)

    try:
        frappe.db.set_value(
            doctype,
            item_name,
            "idx",
            -1,
        )

        if new_idx < old_idx:
            for sibling in items:
                if sibling.name != item_name and new_idx <= sibling.idx < old_idx:
                    frappe.db.set_value(
                        doctype,
                        sibling.name,
                        "idx",
                        sibling.idx + 1,
                    )
        else:
            for sibling in items:
                if sibling.name != item_name and old_idx < sibling.idx <= new_idx:
                    frappe.db.set_value(
                        doctype,
                        sibling.name,
                        "idx",
                        sibling.idx - 1,
                    )

        frappe.db.set_value(
            doctype,
            item_name,
            "idx",
            new_idx,
        )

    except Exception:
        frappe.db.rollback(save_point=savepoint)
        raise

    return frappe.get_all(
        doctype,
        filters={parent_field: parent_value},
        fields=["name", parent_field, "title", "idx"],
        order_by="idx asc",
    )


def reorder_chapters(course, chapter_name, new_idx):
    course_doc = _get_course(course)
    _require_course_access(course_doc)

    chapter = _get_chapter(chapter_name)

    if chapter.course != course:
        frappe.throw(
            "Chapter does not belong to this course.",
            frappe.ValidationError,
        )

    return _reorder_items(
        "Lumora Chapter",
        "course",
        course,
        chapter_name,
        new_idx,
    )


def reorder_lessons(chapter, lesson_name, new_idx):
    chapter_doc = _get_chapter(chapter)
    _require_chapter_access(chapter_doc)

    lesson = _get_lesson(lesson_name)

    if lesson.chapter != chapter:
        frappe.throw(
            "Lesson does not belong to this chapter.",
            frappe.ValidationError,
        )

    return _reorder_items(
        "Lumora Lesson",
        "chapter",
        chapter,
        lesson_name,
        new_idx,
    )
