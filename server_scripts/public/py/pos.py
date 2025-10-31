import frappe 


@frappe.whitelist()
def get_sales_reps():

    return frappe.get_all("POS User List",fields=['full_name'])
