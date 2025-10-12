# Copyright (c) 2025, Paul Christian Mata and contributors
# For license information, please see license.txt
from io import BytesIO
import pandas as pd
import frappe
from frappe.model.document import Document


class ItemImporter(Document):
	pass

@frappe.whitelist()
def start_long_process(file_path):
    # immediately enqueue background job
    frappe.enqueue(
        method=import_items,  # dotted path to function
        queue="long",                   # queue for heavy jobs
        timeout=3600,                   # 1 hour max
        job_name=f"process_{frappe.generate_hash()}", 
        data=file_path
    )
    return "Task has been enqueued successfully!"
@frappe.whitelist()
def import_items(file_path):
	file_doc = frappe.get_doc("File", {"file_url": file_path})
	file_contents = file_doc.get_content()
	file_stream = BytesIO(file_contents)
	file_stream.seek(0)
	sheet = pd.read_excel(file_stream, sheet_name="Kiln Sheet",header=1)
	print(sheet.columns)
	def check_value(row,column,field,doctype,id):
		return row[column] if str(row[column])!="nan" and frappe.db.get_value(doctype, id, field)!=row[column] else frappe.db.get_value(doctype, id, field)
	for index,row in sheet.iterrows():
		if frappe.db.exists("Item",row['Code']):
			item = frappe.get_doc("Item", row['Code'])
			frappe.db.set_value("Item", row['Code'],{
				"description":  check_value(row,"Description","description","Item",row['Code']) ,
				"custom_category": check_value(row,"Category","custom_category","Item",row['Code']),
				"custom_wholesesale_price_ex_vat": check_value(row,"Price exclusiveW","custom_wholesesale_price_ex_vat","Item",row['Code']),
				"custom_wholesale_price_incl_vat": check_value(row,"Price inclusiveW","custom_wholesale_price_incl_vat","Item",row['Code']),
				"custom_retail_price_excl_vat": check_value(row,"Price Exclusive R","custom_retail_price_excl_vat","Item",row['Code']),
				"custom_retail_price_incl_vat": check_value(row,"Price inclusiveR","custom_retail_price_incl_vat","Item",row['Code']),
				"custom_size":  check_value(row,"Size","custom_size","Item",row['Code']),
				"custom_created_date": check_value(row,"Manufacture Date","custom_created_date","Item",row['Code']),
				"valuation_rate": check_value(row,"Cost","valuation_rate","Item",row['Code']),
				"custom_quantity_on_hand": check_value(row,"Quantity","custom_quantity_on_hand","Item",row['Code']),
				"custom_sculptor_c": check_value(row,"STAFF CODE: Sculptor","custom_sculptor_c","Item",row['Code']),
				"custom_sculptor_rate": check_value(row,"AMOUNT.1","custom_sculptor_rate","Item",row['Code']),
				"custom_thrower_c": check_value(row,"STAFF CODE: Thrower","custom_thrower_c","Item",row['Code']),
				"custom_thrower_rate": check_value(row,"AMOUNT","custom_thrower_rate","Item",row['Code']),
				"custom_painter_c": check_value(row,"STAFF CODE: Painter","custom_painter_c","Item",row['Code']),
				"custom_painter_rate": check_value(row,"AMOUNT.2","custom_painter_rate","Item",row['Code']),
				"custom_item_cost": check_value(row,"Item Cost","custom_item_cost","Item",row['Code']),
				"custom_overhead": check_value(row,"Overhead","custom_overhead","Item",row['Code']),
				"custom_item_cost": check_value(row,"Item Cost","custom_item_cost","Item",row['Code']),
			})
			uom_row_name = frappe.db.get_value(
				"Item UOM",                    
				{"parent": row['Code']}, 
				"name"  
			)
			if uom_row_name:
				frappe.db.set_value("Item UOM", uom_row_name, "conversion_factor", 1)
				frappe.db.set_value("Item UOM", uom_row_name, "uom", row['Unit'])
			else:
				
				item.append("uoms", {
					"uom": row['Unit'],
					"conversion_factor": 1
				})
				item.save()
				

			
			
			accounts = frappe.db.get_value(
				"Item Defaults",                    
				{"parent": row['Code']}, 
				"name"  
			)
			if accounts:
				frappe.db.set_value("Item Defaults", accounts, "expense_account", row['Purchases Account'])
				frappe.db.set_value("Item Defaults", accounts, "income_account", row['Sales Account'])
			else:
				item.append("item_defaults", {
					"expense_account": row['Purchases Account'],
					"income_account": row['Sales Account']
				})
				item.save()

		else:
			item = frappe.get_doc({
				"doctype": "Item",
				"item_code": row['Code'],
				"description": row['Description'],
				"custom_category": row['Category'],
				"uoms": [
					{
						"uom": row['Unit'], 
						"conversion_factor": 1
					}
				],
				"custom_wholesesale_price_ex_vat": row['Price exclusiveW'],
				"custom_wholesale_price_incl_vat": row['Price inclusiveW'],
				"custom_retail_price_excl_vat": row['Price Exclusive R'],
				"custom_retail_price_incl_vat": row['Price inclusiveR'],
				"custom_size":  row['Size'],
				"custom_created_date": row['Manufacture Date'],
				"valuation_rate": row['Cost'],
				"custom_quantity_on_hand": row['Quantity'],
				"custom_sculptor_c": row['STAFF CODE: Sculptor'],
				"custom_sculptor_rate": row['AMOUNT.1"'],
				"custom_thrower_c": row['STAFF CODE: Thrower'],
				"custom_thrower_rate": row['AMOUNT'],
				"custom_painter_c": row['STAFF CODE: Painter'],
				"custom_painter_rate": row['AMOUNT.2'],
				"custom_item_cost": row['Item Cost'],
				"custom_overhead": row['Overhead'],
				"custom_item_cost": row['Item Cost'],
				"item_defaults": [{
					"expense_account": row['Purchases Account'],
					"income_account": row['Sales Account']
				}]
			})
		prices = {
				'Exclusive' : {'Price exclusiveW': 'Wholesale','Price Exclusive R': 'Retail'},
				'Inclusive' : {'Price inclusiveW': 'Wholesale','Price inclusiveR': 'Retail'}
			}
		for key,value in prices.items():
			for keyy,valuee in value.items():
				if frappe.db.exists("Item Price",{"item_code": row['Code'],"price_list": valuee,"custom_type": key}):
					id = frappe.db.exists("Item Price",{"item_code": row['Code'],"price_list": valuee,"custom_type": key})
					frappe.db.set_value("Item Price",id,{
						"price_list_rate": check_value(row,keyy,"price_list_rate","Item Price",id),
						"uom": check_value(row,"Unit","uom","Item Price",id)
					})
				else:
					frappe.db.insert({
						"doctype": "Item Price",
						"item_code": row["Code"],
						"price_list": valuee,
						"price_list_rate": row[keyy],
						"custom_type": key,
						"uom": row['Unit']
					})
		frappe.db.commit()	
			