import frappe

# Keeps the Item form's Select options (Size, Colour, Type, Design, Base Cloth)
# in step with the Item Attribute records that define them.
#
# NOTE: the one-off `read_excel()` backfill that used to live here was removed on
# 2026-08-18. It read /private/files/add_info.xlsx once to seed these fields, then
# disabled its own scheduled job. Both the job and the `update-item-add-info`
# Server Script are long gone, and dropping it also drops the pandas dependency.

CUSTOM_OPTIONS_FIELD = {
    "Design": "custom_design",
    "Colour": "custom_colour",
    "Collection": "custom_collection",
    "Base Cloth": "custom_base_cloth",
    "Type": "custom_type",
    "Size": "custom_size",
}


@frappe.whitelist()
def get_item_attribute_values(attribute, field):
    options = frappe.get_all(
        "Item Attribute Value",
        filters={"parent": attribute},
        fields=["attribute_value"],
        order_by="idx",
    )

    existing_options = frappe.db.get_value(
        "Custom Field", {"dt": "Item", "fieldname": field}, "options"
    )
    new_options = "\n".join(d["attribute_value"] for d in options)

    if existing_options != new_options:
        frappe.db.set_value(
            "Custom Field",
            {"dt": "Item", "fieldname": field},
            "options",
            new_options,
        )
        # Clear the cache for ITEM, not for Custom Field. Item's meta is what
        # validates a Select value on save, and it is built from the Custom Field
        # row + property setters and then cached. Clearing "Custom Field" left the
        # stale option list in place, so an item holding a newly-added value could
        # not be saved at all - 865 items were stuck like that on 2026-08-18, all
        # reporting 'Size cannot be "50X50"'. The data was already correct; only
        # the cache disagreed.
        frappe.clear_cache(doctype="Item")

    return options


def item_attribute_update(doc, event):
    for attribute, field in CUSTOM_OPTIONS_FIELD.items():
        get_item_attribute_values(attribute, field)
    frappe.db.commit()
