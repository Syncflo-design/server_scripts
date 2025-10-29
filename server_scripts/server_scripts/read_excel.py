from io import BytesIO
import pandas as pd
import frappe
from frappe.utils import getdate

@frappe.whitelist()
def read_excel():
    tracker = frappe.get_doc("Job Tracker")
    
    index = tracker.index
    last_date = tracker.lastdate
    total_items = frappe.db.count("Item")
    if getdate(last_date) != getdate() or index!="Done":
        is_it_done = index
        index = int(index) if index != "Done" and index else 0
        
        if index >= total_items-1 and getdate(last_date) == getdate():
            frappe.db.set_value("Scheduled Job Type", "update_item_add_info_cron", "stopped", 1)
            frappe.db.set_value("Server Script", "update-item-add-info", "disabled", 1)
            frappe.db.commit()

            return
        
        if is_it_done == "Done" and getdate(last_date) == getdate():
            frappe.db.set_value("Scheduled Job Type", "update_item_add_info_cron", "stopped", 1)
            frappe.db.set_value("Server Script", "update-item-add-info", "disabled", 1)
            frappe.db.commit()

            return
        
        
        items = frappe.get_all(
            "Item",                      
            fields=["name", "item_code"], 
            limit=200,
            limit_start=0 if index == "Done" else index
        )
        file_doc = frappe.get_doc("File", {"file_url": "/private/files/add_info.xlsx"})
        # Extract the file content
        file_contents = file_doc.get_content()
        # Wrap content in a BytesIO object for pandas to read from memory
        file_stream = BytesIO(file_contents)
        file_stream.seek(0)
        df_ceramics = pd.read_excel(file_stream, sheet_name="Ceramics")
        file_stream.seek(0)
        df_fashion = pd.read_excel(file_stream, sheet_name="Fashion")
        for item in items:
            item_doc = frappe.get_doc("Item",item['name'])
            frappe.db.set_value("Item",item_doc.name,{"custom_item_barcode": item_doc.item_code}) if not item_doc.custom_item_barcode else None
            # read spreadsheet file
            
            # Use pandas to read the Excel file directly from the byte stream
            

            item_codes = df_ceramics.iloc[:, 0].astype(str)
            matched_row = df_ceramics[item_codes == item_doc.item_code]
            if not matched_row.empty:
                additional_item_info = matched_row.iloc[0].to_dict()
                frappe.db.set_value("Item", item_doc.name, {
                    "custom_category": additional_item_info['Group'] if str(additional_item_info['Group'])!="nan" else frappe.db.get_value("Item", item_doc.name, "custom_category"),
                    "custom_size": additional_item_info['Size'] if str(additional_item_info['Size'])!="nan" else frappe.db.get_value("Item", item_doc.name, "custom_size"),
                    "custom_type": additional_item_info['Type'] if str(additional_item_info['Type'])!="nan" else frappe.db.get_value("Item", item_doc.name, "custom_type"),
                })
            else:
                
                item_codes = df_fashion.iloc[:, 0].astype(str)
                matched_row = df_fashion[item_codes == item_doc.item_code]
                if not matched_row.empty:

                    additional_item_info = matched_row.iloc[0].to_dict()
                    frappe.db.set_value("Item", item_doc.name, {
                        "custom_category": additional_item_info['Category'] if str(additional_item_info['Category'])!="nan" else frappe.db.get_value("Item", item_doc.name, "custom_category"),
                        "custom_size": additional_item_info['Size'] if str(additional_item_info['Size'])!="nan" else frappe.db.get_value("Item", item_doc.name, "custom_size"),
                        "custom_colour": additional_item_info['Colour']  if str(additional_item_info['Colour'])!="nan" else frappe.db.get_value("Item", item_doc.name, "custom_colour"),
                        "custom_sub_category": additional_item_info['Sub Category']  if str(additional_item_info['Sub Category'])!="nan" else frappe.db.get_value("Item", item_doc.name, "custom_sub_category"),
                        "custom_collection": additional_item_info['Collection']  if str(additional_item_info['Collection'])!="nan" else frappe.db.get_value("Item", item_doc.name, "custom_collection"),
                        "custom_design": additional_item_info['Design']  if str(additional_item_info['Design'])!="nan" else frappe.db.get_value("Item", item_doc.name, "custom_design"),
                        "custom_base_cloth": additional_item_info['Base Cloth']  if str(additional_item_info['Base Cloth'])!="nan" else frappe.db.get_value("Item", item_doc.name, "custom_base_cloth")
                    })
            
            index+=1
        frappe.db.set_value("Job Tracker", tracker.name, {
            "index": "Done" if index >= total_items-1 else index,
            "lastdate": getdate()
        })
        frappe.db.commit()
    else:
        frappe.db.set_value("Scheduled Job Type", "update_item_add_info_cron", "stopped", 1)
        frappe.db.set_value("Server Script", "update-item-add-info", "disabled", 1)
        frappe.db.commit()
        return
    

@frappe.whitelist()  # allow guests if needed
def get_item_attribute_values(attribute,field):
    options = frappe.get_all(
        "Item Attribute Value",
        filters={"parent": attribute},
        fields=["attribute_value"]
    )
    existing_options = frappe.db.get_value("Custom Field",{"dt": "Item", "fieldname": field},"options")
    new_options = "\n".join(d["attribute_value"] for d in options)
    if existing_options!=new_options:
        frappe.db.set_value(
            "Custom Field",
            {"dt": "Item", "fieldname": field},  # DocType name & fieldname
            "options",
            new_options
        )
        frappe.clear_cache(doctype="Custom Field")

    return options

def item_attribute_update(doc,event):
    
    custom_options_field = {
            'Design': 'custom_design',
            'Colour': 'custom_colour',
            'Collection': 'custom_collection',
            'Base Cloth': 'custom_base_cloth',
            'Type': 'custom_type',
            'Size': 'custom_size'

        }
    for key,value in custom_options_field.items():
        get_item_attribute_values(key,value)
    frappe.db.commit()
   