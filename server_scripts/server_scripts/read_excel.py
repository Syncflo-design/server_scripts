from io import BytesIO
import pandas as pd
import frappe

@frappe.whitelist()
def read_excel(http_method,item):
    http_method = http_method
    item_doc = item
    # read spreadsheet file
    file_doc = frappe.get_doc("File", {"file_url": "/private/files/add_item_info.xlsx"})
    # Extract the file content
    file_contents = file_doc.get_content()
    # Wrap content in a BytesIO object for pandas to read from memory
    file_stream = BytesIO(file_contents)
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
    frappe.logger().info(f"Doing something in background with: {item}")