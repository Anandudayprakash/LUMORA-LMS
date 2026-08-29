import re
import unicodedata

import frappe
from lumora.api.permissions import get_current_user, get_user_roles
from lumora.exceptions import ValidationException
from lumora.utils.queries import get_children

def _validate_course_fields(title, description, category):
    title = str(title or "").strip()
    description = str(description or "").strip()
    category = str(category or "").strip()

    if not title:
        frappe.throw("Course title is required", frappe.ValidationError)

    if not description:
        frappe.throw("Course description is required", frappe.ValidationError)

    if not category:
        frappe.throw("Course category is required", frappe.ValidationError)

    return title, description, category

def _generate_unique_slug(title, exclude_name=None):
    normalized = unicodedata.normalize("NFKD", title)
    normalized = normalized.encode("ascii", "ignore").decode("ascii")
    base_slug = re.sub(r"[^a-zA-Z0-9]+", "-", normalized).strip("-").lower()

    if not base_slug:
        frappe.throw(
            "Course title must contain valid characters",
            frappe.ValidationError,
        )

    slug = base_slug
    suffix = 1

    while True:
        filters = {"slug": slug}

        if exclude_name:
            filters["name"] = ["!=", exclude_name]

        if not frappe.db.exists("Lumora Course", filters):
            return slug

        slug = f"{base_slug}-{suffix}"
        suffix += 1

def create_course(title, description, category, mentor=None):
    title, description, category = _validate_course_fields(
        title,
        description,
        category,
    )

    mentor = mentor or frappe.session.user

    if not mentor or mentor == "Guest":
        frappe.throw(
            "Authenticated user is required to create a course",
            frappe.PermissionError,
        )

    slug = _generate_unique_slug(title)

    course = frappe.get_doc(
        {
            "doctype": "Lumora Course",
            "title": title,
            "description": description,
            "category": category,
            "slug": slug,
            "status": "Draft",
            "mentor": mentor,
        }
    )

    course.insert(ignore_permissions=True)

    return course


def update_course(course_name, title, description, category, mentor=None):
    title, description, category = _validate_course_fields(
        title,
        description,
        category,
    )

    course = frappe.get_doc("Lumora Course", course_name)

    if course.status == "Published":
        frappe.throw(
            "Published courses cannot be updated through the draft workflow",
            frappe.ValidationError,
        )

    course.title = title
    course.description = description
    course.category = category
    course.slug = _generate_unique_slug(title, exclude_name=course.name)

    if mentor:
        course.mentor = mentor

    course.save(ignore_permissions=True)

    return course


def publish_course(course_name):
    course = frappe.get_doc("Lumora Course", course_name)

    if course.status == "Published":
        frappe.throw(
            "Course is already published",
            frappe.ValidationError,
        )

    chapters = frappe.get_all(
        "Lumora Chapter",
        filters={"course": course.name},
        pluck="name",
    )

    if not chapters:
        raise ValidationException(
            "Course must contain at least one chapter before publishing."
        )

    lesson_count = frappe.db.count(
        "Lumora Lesson",
        {"chapter": ["in", chapters]},
    )

    if lesson_count < 1:
        raise ValidationException(
            "Course must contain at least one lesson before publishing."
        )

    course.status = "Published"
    course.save(ignore_permissions=True)

    return course
def get_courses(page=1, page_size=20, search=None, category=None):
    page = int(page)
    page_size = int(page_size)

    if page < 1:
        frappe.throw("Page must be at least 1", frappe.ValidationError)

    if page_size < 1:
        frappe.throw("Page size must be at least 1", frappe.ValidationError)

    filters = {"status": "Published"}

    if category:
        filters["category"] = category

    if search:
        search = str(search).strip()
        if search:
            filters["title"] = ["like", f"%{search}%"]

    total = frappe.db.count("Lumora Course", filters=filters)

    courses = frappe.get_all(
        "Lumora Course",
        filters=filters,
        fields=[
            "name",
            "title",
            "slug",
            "description",
            "category",
            "status",
            "mentor",
            "thumbnail",
        ],
        order_by="modified desc",
        start=(page - 1) * page_size,
        page_length=page_size,
    )

    return {
        "courses": courses,
        "total": total,
    }


def get_course_detail(slug):
    course = frappe.db.get_value(
        "Lumora Course",
        {"slug": slug},
        [
            "name",
            "title",
            "slug",
            "description",
            "category",
            "status",
            "mentor",
            "thumbnail",
            "owner",
        ],
        as_dict=True,
    )

    if not course:
        frappe.throw("Course not found", frappe.DoesNotExistError)

    current_user = frappe.session.user

    if current_user == "Guest":
        if course.status != "Published":
            frappe.throw("Course not found", frappe.DoesNotExistError)
    else:
        is_admin = "Admin" in get_user_roles(current_user)

        if course.status == "Draft" and course.owner != current_user and not is_admin:
            frappe.throw("Course not found", frappe.DoesNotExistError)

    chapters = get_children(
        "Lumora Chapter",
        "course",
        course.name,
        ["name", "title", "idx"],
        "idx asc",
    )

    for chapter in chapters:
        chapter["lessons"] = get_children(
            "Lumora Lesson",
            "chapter",
            chapter.name,
            ["name", "title", "idx"],
            "idx asc",
        )

    course.pop("owner", None)

    return {
        "course": course,
        "outline": chapters,
    }
