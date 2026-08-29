import frappe


def get_children(
    doctype,
    parent_field,
    parent_value,
    fields,
    order_by,
):
    """Return child records belonging to a parent document."""

    return frappe.get_all(
        doctype,
        filters={parent_field: parent_value},
        fields=fields,
        order_by=order_by,
    )


def paginate_query(
    doctype,
    filters=None,
    fields=None,
    order_by=None,
    page=1,
    page_size=20,
):
    """Return paginated records with consistent pagination metadata."""

    try:
        page = int(page)
        page_size = int(page_size)
    except (TypeError, ValueError):
        frappe.throw(
            "page and page_size must be valid numbers",
            frappe.ValidationError,
        )

    if page < 1:
        frappe.throw(
            "page must be at least 1",
            frappe.ValidationError,
        )

    if page_size < 1:
        frappe.throw(
            "page_size must be at least 1",
            frappe.ValidationError,
        )

    filters = filters or {}

    total = frappe.db.count(
        doctype,
        filters=filters,
    )

    start = (page - 1) * page_size

    records = frappe.get_all(
        doctype,
        filters=filters,
        fields=fields,
        order_by=order_by,
        limit_start=start,
        limit_page_length=page_size,
    )

    return {
        "records": records,
        "total": total,
        "page": page,
        "page_size": page_size,
    }
