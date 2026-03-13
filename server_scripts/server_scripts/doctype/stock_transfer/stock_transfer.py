# Copyright (c) 2026, Paul Christian Mata and contributors
# For license information, please see license.txt

import frappe
from frappe.model.document import Document
from erpnext.stock.utils import get_stock_balance
from frappe.model.naming import make_autoname
class StockTransfer(Document):
    def autoname(self):
        company_abbr = frappe.db.get_value("Company", self.company, "abbr")
        
        date_part = frappe.utils.nowdate()

        self.name = make_autoname(f"{company_abbr}_{self.source_warehouse}_{self.target_warehouse}_{date_part}-.####")
        

    def on_submit(self):
        
        stock_entry = frappe.new_doc("Stock Entry")
        stock_entry.stock_entry_type = "Material Transfer"
        stock_entry.company = self.company
        stock_entry.posting_date = frappe.utils.nowdate()

        # Add Item Row
        for row in self.items:
            stock_entry.append("items", {
                "item_code": row.item,
                "qty": row.quantity,
                "s_warehouse": self.source_warehouse,
                "t_warehouse": self.target_warehouse
            })

        # Save & Submit
        stock_entry.insert()
        stock_entry.submit()
        frappe.db.sql("Update `tabStock Transfer` set date_received=%s,stock_entry=%s where name=%s",(str(frappe.utils.now_datetime()),stock_entry.name,self.name))
    def on_cancel(self):
        stock_entry = frappe.get_doc("Stock Entry",self.stock_entry)
        stock_entry.cancel()



@frappe.whitelist()
def check_stock(item_code, warehouse):
    qty = get_stock_balance(item_code, warehouse)
    return qty

@frappe.whitelist()
def in_stock_items(doctype, txt, searchfield, start, page_len, filters):
    bins = frappe.db.sql("""
        SELECT 
            b.item_code,
            i.item_name,
            b.actual_qty
        FROM `tabBin` b
        INNER JOIN `tabItem` i ON i.name = b.item_code
        WHERE 
            b.warehouse = %s
            AND b.actual_qty > 0
    """, (filters.get("warehouse"),), as_list=True)
    return bins