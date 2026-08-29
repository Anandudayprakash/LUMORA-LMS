import frappe

from lumora.exceptions import PermissionException


def get_current_user():
    """Return the currently logged-in user."""

    user = frappe.session.user

    if user == "Guest":
        frappe.throw(
            "Authentication required",
            frappe.PermissionError,
        )

    return user


def get_user_roles(user=None):
    """Return user roles using request-level caching."""

    user = user or get_current_user()

    if not hasattr(frappe.local, "lumora_role_cache"):
        frappe.local.lumora_role_cache = {}

    role_cache = frappe.local.lumora_role_cache

    if user not in role_cache:
        role_cache[user] = frappe.get_roles(user)

    return role_cache[user]


def get_current_user_roles():
    """Return cached roles for the currently logged-in user."""

    return get_user_roles()


def require_role(role):
    """Ensure the current user has the required role."""

    user = get_current_user()
    roles = get_user_roles(user)

    if role not in roles:
        frappe.local.response["code"] = "PERMISSION_DENIED"
        frappe.throw(
            "You don't have permission to access this resource.",
            frappe.PermissionError,
        )

    return True


def require_any_role(required_roles):
    """Ensure the current user has at least one required role."""

    user = get_current_user()
    roles = get_user_roles(user)

    if any(role in roles for role in required_roles):
        return True

    frappe.throw(
        "You don't have permission to access this resource.",
        frappe.PermissionError,
    )


def require_admin():
    """Ensure the current user has administrator privileges."""

    user = get_current_user()

    if user == "Administrator":
        return True

    return require_role("System Manager")


def require_course_builder():
    """
    Allows course structure management for mentors and administrators.
    """

    return require_any_role(["Mentor", "System Manager"])


def verify_owner(doctype, name, owner_field="owner", user=None):
    """Ensure the user owns the specified document."""

    user = user or get_current_user()

    if "Admin" in get_user_roles(user):
        return True

    owner = frappe.db.get_value(
        doctype,
        name,
        owner_field,
    )

    if owner != user:
        frappe.throw(
            "You don't have permission to access this resource.",
            frappe.PermissionError,
        )

    return True


def is_enrolled(user, course_name):
    """Return True when the user has an active enrollment."""

    return frappe.db.exists(
        "Lumora Enrollment",
        {
            "student": user,
            "course": course_name,
            "status": "Active",
        },
    )


def verify_course_access(course_name, user=None):
    """
    Verify whether a user can access a course.

    Access is allowed when the user is:
    - an Admin
    - the course mentor
    - enrolled in a published course
    """

    user = user or get_current_user()

    roles = get_user_roles(user)

    # Admin can access every course.
    if "Admin" in roles:
        return True

    course = frappe.get_doc("Lumora Course", course_name)

    # Course mentor can access their own course.
    if course.mentor == user:
        return True

    # Enrolled students can access published courses.
    if course.status == "Published" and is_enrolled(user, course_name):
        return True

    raise PermissionException(
        "You don't have permission to access this course."
    )