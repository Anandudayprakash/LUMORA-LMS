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
