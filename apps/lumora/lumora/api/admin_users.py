import frappe

from lumora.api.permissions import require_role


@frappe.whitelist()
def list_users(page=1, page_size=20, role=None, enabled=None):
    """
    List users with pagination and optional role/status filters.
    Accessible only by System Managers.
    """

    require_role("System Manager")

    try:
        page = int(page)
        page_size = int(page_size)
    except (TypeError, ValueError):
        frappe.throw(
            "page and page_size must be valid numbers",
            frappe.ValidationError
        )

    page = max(page, 1)
    page_size = max(1, min(page_size, 100))

    filters = {}

    if enabled is not None:
        filters["enabled"] = int(enabled)

    if role:
        user_names = frappe.get_all(
            "Has Role",
            filters={"role": role},
            pluck="parent"
        )

        if not user_names:
            return {
                "users": [],
                "total": 0,
                "page": page,
                "page_size": page_size
            }

        filters["name"] = ["in", user_names]

    total = frappe.db.count("User", filters=filters)

    start = (page - 1) * page_size

    users = frappe.get_all(
        "User",
        filters=filters,
        fields=[
            "name",
            "full_name",
            "email",
            "enabled"
        ],
        limit_start=start,
        limit_page_length=page_size
    )

    return {
        "users": users,
        "total": total,
        "page": page,
        "page_size": page_size
    }


@frappe.whitelist()
def set_user_role(user, role):
    """
    Replace the user's application role.
    Accessible only by System Managers.
    """

    require_role("System Manager")

    if not frappe.db.exists("User", user):
        frappe.throw(
            "User not found",
            frappe.DoesNotExistError
        )     

    allowed_roles = ["LMS Student", "System Manager"]

    if role not in allowed_roles:
        frappe.throw(
            "Invalid role",
            frappe.ValidationError
        )

    user_doc = frappe.get_doc("User", user)

    user_doc.roles = [
        user_role
        for user_role in user_doc.roles
        if user_role.role not in allowed_roles
    ]

    user_doc.append(
        "roles",
        {"role": role}
    )

    user_doc.save()

    return {
        "message": "User role updated successfully",
        "user": user,
        "role": role
    }


@frappe.whitelist()
def set_user_status(user, enabled):
    """
    Enable or disable a user.
    Accessible only by System Managers.
    """

    require_role("System Manager")

    if not frappe.db.exists("User", user):
        frappe.throw(
            "User not found",
            frappe.DoesNotExistError
        )

    try:
        enabled = int(enabled)
    except (TypeError, ValueError):
        frappe.throw(
            "enabled must be 0 or 1",
            frappe.ValidationError
        )

    if enabled not in (0, 1):
        frappe.throw(
            "enabled must be 0 or 1",
            frappe.ValidationError
        )

    frappe.db.set_value(
        "User",
        user,
        "enabled",
        enabled
    )

    return {
        "message": "User status updated successfully",
        "user": user,
        "enabled": enabled
    }