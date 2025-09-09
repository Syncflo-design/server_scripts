from io import BytesIO
import pandas as pd
import frappe

@frappe.whitelist()
def read_excel(sheet):
    # read spreadsheet file
    file_doc = frappe.get_doc("File", {"file_url": "/private/files/additional_item_info.xlsx"})
    # Extract the file content
    file_content = file_doc.get_content()
    # Wrap content in a BytesIO object for pandas to read from memory
    file_stream = BytesIO(file_content)
    # Use pandas to read the Excel file directly from the byte stream
    df = pd.read_excel(file_stream, sheet_name=sheet)

    return df