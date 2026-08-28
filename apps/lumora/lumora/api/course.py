import frappe

from lumora.services.course_service import (
    create_course as create_course_service,
    get_course_detail as get_course_detail_service,
    get_courses as get_courses_service,
    publish_course as publish_course_service,
    update_course as update_course_service,
)


@frappe.whitelist()
def get_courses(page=1, page_size=20, search=None, category=None):
    return get_courses_service(
        page=page,
        page_size=page_size,
        search=search,
        category=category,
    )


@frappe.whitelist()
def get_course_detail(slug):
    return get_course_detail_service(slug)


@frappe.whitelist()
def create_course(title, description, category, mentor=None):
    return create_course_service(
        title=title,
        description=description,
        category=category,
        mentor=mentor,
    )


@frappe.whitelist()
def update_course(course_name, title, description, category, mentor=None):
    return update_course_service(
        course_name=course_name,
        title=title,
        description=description,
        category=category,
        mentor=mentor,
    )


@frappe.whitelist()
def publish_course(course_name):
    return publish_course_service(course_name)
