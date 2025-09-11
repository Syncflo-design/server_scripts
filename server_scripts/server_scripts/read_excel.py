from io import BytesIO
import pandas as pd
import frappe
import os, sys, time

LOCK_FILE = "my_job.lock"

def acquire_lock():
    if os.path.exists(LOCK_FILE):
        # already running
        return False
    with open(LOCK_FILE, "w") as f:
        f.write(str(os.getpid()))
    return True

def release_lock():
    if os.path.exists(LOCK_FILE):
        os.remove(LOCK_FILE)


def read_excel():
    if not acquire_lock():
        print("Job already running. Exiting.")
        sys.exit(0)

    try:
        print("Job started...")
        items = frappe.get_all(
            "Item",                      
            fields=["name", "item_code"], 
        )
        file_doc = frappe.get_doc("File", {"file_url": "/private/files/add_item_info.xlsx_0.ods"})
        # Extract the file content
        file_contents = file_doc.get_content()
        # Wrap content in a BytesIO object for pandas to read from memory
        file_stream = BytesIO(file_contents)

        for item in items:
            item_doc = item
            # read spreadsheet file
            
            # Use pandas to read the Excel file directly from the byte stream
            df = pd.read_excel(file_stream, sheet_name="Ceramics")

            item_codes = df.iloc[:, 0].astype(str)
            matched_row = df[item_codes == item_doc.item_code]
            if not matched_row.empty:
                additional_item_info = matched_row.iloc[0].to_dict()
                item_doc.custom_size = additional_item_info['Size'] if str(additional_item_info['Size'])!="nan" else ''
                item_doc.custom_colour = additional_item_info['Type'] if str(additional_item_info['Type'])!="nan" else ''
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
    except Exception as e:
        print("Job failed:", e)
    finally:
        release_lock()

if __name__ == "__main__":
    read_excel()