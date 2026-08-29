import frappe


def get_admin_dashboard(user):
    """
    Returns dashboard data for the administrator.
    """

    courses = frappe.get_all(
        "Lumora Course",
        fields=[
            "name",
            "title",
            "slug",
            "status",
            "category",
            "mentor",
        ],
    )

    batches = frappe.get_all(
        "Lumora Batch",
        fields=[
            "name",
            "batch_name",
            "course",
            "mentor",
        ],
    )

    return {
        "success": True,
        "message": "Admin dashboard fetched successfully.",
        "user": user,
        "role": "System Manager",
        "courses": courses,
        "batches": batches,
    }
