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
            cron = frappe.get_doc("Scheduled Job Type","update_item_add_info_cron")
            cron.reload()
            cron.stopped = 1
            cron.save()
            server_script = frappe.get_doc("Server Script", "update-item-add-info")
            server_script.reload()
            server_script.disabled = 1
            server_script.save()

            return
        
        if is_it_done == "Done" and getdate(last_date) == getdate():
            cron = frappe.get_doc("Scheduled Job Type","update_item_add_info_cron")
            cron.reload()
            cron.stopped = 1
            cron.save()
            server_script = frappe.get_doc("Server Script", "update-item-add-info")
            server_script.reload()
            server_script.disabled = 1
            server_script.save()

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

        for item in items:
            item_doc = frappe.get_doc("Item",item['name'])
            # read spreadsheet file
            
            # Use pandas to read the Excel file directly from the byte stream
            df = pd.read_excel(file_stream, sheet_name="Ceramics")

            item_codes = df.iloc[:, 0].astype(str)
            matched_row = df[item_codes == item_doc.item_code]
            if not matched_row.empty:
                additional_item_info = matched_row.iloc[0].to_dict()
                item_doc.custom_size = additional_item_info['Size'] if str(additional_item_info['Size'])!="nan" else ''
                item_doc.custom_type = additional_item_info['Type'] if str(additional_item_info['Type'])!="nan" else ''
                item_doc.save(ignore_permissions=True)
                frappe.db.commit()      
            else:
                df = pd.read_excel(file_stream, sheet_name="Fashion")
                
                item_codes = df.iloc[:, 0].astype(str)
                matched_row = df[item_codes == item_doc.item_code]
                if not matched_row.empty:
                    additional_item_info = matched_row.iloc[0].to_dict()
                    item_doc.custom_size = additional_item_info['Size'] if str(additional_item_info['Size'])!="nan" else ''
                    item_doc.custom_colour = additional_item_info['Colour']  if str(additional_item_info['Colour'])!="nan" else ''
                    item_doc.custom_sub_category = additional_item_info['Sub Category']  if str(additional_item_info['Sub Category'])!="nan" else ''
                    item_doc.custom_collection = additional_item_info['Collection']  if str(additional_item_info['Collection'])!="nan" else ''
                    item_doc.custom_design = additional_item_info['Design']  if str(additional_item_info['Design'])!="nan" else ''
                    item_doc.custom_base_cloth = additional_item_info['Base Cloth']  if str(additional_item_info['Base Cloth'])!="nan" else ''
                    item_doc.save(ignore_permissions=True)
                    frappe.db.commit()
            
            tracker.index = "Done" if index >= total_items-1 else index
            tracker.lastdate = getdate()
            tracker.save()
            index+=1
    else:
        cron = frappe.get_doc("Scheduled Job Type","update_item_add_info_cron")
        cron.reload()
        server_script = frappe.get_doc("Server Script", "update-item-add-info")
        server_script.reload()
        server_script.disabled = 1
        server_script.save()
        cron.stopped = 1
        cron.save()
        return
    