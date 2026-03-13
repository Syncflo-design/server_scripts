# Copyright (c) 2025, Paul Christian Mata and contributors
# For license information, please see license.txt
from io import BytesIO
import pandas as pd
import frappe
from frappe.model.document import Document
from datetime import datetime
from server_scripts.server_scripts.read_excel import get_item_attribute_values
import traceback
import math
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
        file_path=file_path
    )
    return "Task has been enqueued successfully!"

@frappe.whitelist()
def import_items(file_path,company):
	current_row=0
	which_column=""
	try:
		file_doc = frappe.get_doc("File", {"file_url": file_path})
		file_contents = file_doc.get_content()
		file_stream = BytesIO(file_contents)
		file_stream.seek(0)
		sheet = pd.read_excel(file_stream, sheet_name="Kiln Sheet",header=1)

		def check_value(row,column,field,doctype,id):
			nonlocal which_column
			which_column=column
			currency_fields = [
				'custom_wholesesale_price_ex_vat','custom_wholesale_price_incl_vat','custom_retail_price_excl_vat','custom_retail_price_incl_vat','valuation_rate','custom_sculptor_rate',
				'custom_thrower_rate','custom_painter_rate','custom_item_cost','custom_overhead','price_list_rate'
			]
			return row[column] if str(row[column])!="nan" and frappe.db.get_value(doctype, id, field)!=row[column] else (frappe.db.get_value(doctype, id, field) if frappe.db.get_value(doctype, id, field) else ('' if field not in currency_fields else 0))
		company = frappe.get_doc("Company",company)
		for index,row in sheet.iterrows():
			if type(row['Code'])==float and math.isnan(row['Code']): break
			current_row=index
			which_column="Manufacture Date"
			row["Manufacture Date"] = datetime.strptime(row["Manufacture Date"], "%d/%m/%Y").strftime("%Y-%m-%d")
			which_column="STAFF CODE: Sculptor"
			if not frappe.db.exists("Manufacturer",{'full_name':row["STAFF CODE: Sculptor"]},"name"):
				row["STAFF CODE: Sculptor"]=''
			else:
				row["STAFF CODE: Sculptor"]=frappe.db.exists("Manufacturer",{'full_name':row["STAFF CODE: Sculptor"]},"name")

			which_column="STAFF CODE: Thrower"
			if not frappe.db.exists("Manufacturer",{'full_name':row["STAFF CODE: Thrower"]},"name"):
				row["STAFF CODE: Thrower"]=''
			else:
				row["STAFF CODE: Thrower"]=frappe.db.exists("Manufacturer",{'full_name':row["STAFF CODE: Thrower"]},"name")
			

			which_column="STAFF CODE: Painter"
			if not frappe.db.exists("Manufacturer",{'full_name':row["STAFF CODE: Painter"]},"name"):
				row["STAFF CODE: Painter"]=''
			else:
				row["STAFF CODE: Painter"]=frappe.db.exists("Manufacturer",{'full_name':row["STAFF CODE: Painter"]},"name")
			

			which_column="Purchases Account"
			account = frappe.db.exists("Account",{"account_name":row['Purchases Account']},"name")
			# if not account:
				# new_account = frappe.get_doc({
				# 	"doctype": "Account",
				# 	"account_name": row['Purchases Account'],
				# 	"parent_account": "Expenses - "+company.abbr,
				# 	"account_type": "Expense Account"
				# })
				# new_account.save()
			
			row['Purchases Account'] = account if account else ''
			
			which_column="Sales Account"
			account = frappe.db.exists("Account",{"account_name":row['Sales Account']},"name")
			
			# if not account:
				# new_account = frappe.get_doc({
				# 	"doctype": "Account",
				# 	"account_name": row['Sales Account'],
				# 	"parent_account": "Income - "+company.abbr,
				# 	"account_type": "Income Account"
				# })
				# new_account.save()
			
			row['Sales Account'] = account if account else ''
			

			custom_options_field = {
				'Category': 'custom_type',
				'Size': 'custom_size'
			}	

			for key,value in custom_options_field.items():
				which_column=key
				options = frappe.db.get_value("Custom Field",{"dt": "Item", "fieldname": value},"options")
				row[key] = row[key] if str(row[key]) in options else ''

			which_column="Code"
			if frappe.db.exists("Item", {"item_code": row['Code']}):
				frappe.db.set_value("Item", row['Code'],{
					"item_group": "All Item Groups", #temporary
					"item_name":  check_value(row,"Description","description","Item",row['Code']),
					"description":  check_value(row,"Description","description","Item",row['Code']),
					"custom_type": check_value(row,"Category","custom_type","Item",row['Code']),
					"custom_wholesesale_price_ex_vat": check_value(row,"Price exclusiveW","custom_wholesesale_price_ex_vat","Item",row['Code']),
					"custom_wholesale_price_incl_vat": check_value(row,"Price inclusiveW","custom_wholesale_price_incl_vat","Item",row['Code']),
					"custom_retail_price_excl_vat": check_value(row,"Price Exclusive R","custom_retail_price_excl_vat","Item",row['Code']),
					"custom_retail_price_incl_vat": check_value(row,"Price inclusiveR","custom_retail_price_incl_vat","Item",row['Code']),
					"custom_size":  check_value(row,"Size","custom_size","Item",row['Code']),
					"custom_created_date": datetime.now(),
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
					"custom_item_barcode": check_value(row,"Code","custom_item_barcode","Item",row['Code']),
					# "custom_item_height": check_value(row,"Height","custom_item_height","Item",row['Code']),
					# "custom_item_length": check_value(row,"Length","custom_item_length","Item",row['Code']),
					# "custom_item_width": check_value(row,"Width","custom_item_width","Item",row['Code']),
				})
				item = frappe.get_doc("Item", row['Code'])
				which_column='Unit'
				uom_row_name = frappe.db.exists(
					"UOM Conversion Detail",                    
					{"parent": row['Code'],"uom": row['Unit']}, 
					"name"  
				)

				if not uom_row_name:
					item.append("uoms", {
						"uom": row['Unit'],
						"conversion_factor": 1
					})
					item.save()
				
				
				accounts = frappe.db.exists(
					"Item Default",                    
					{"parent": row['Code'], "expense_account": row['Purchases Account'], "income_account": row['Sales Account'], "company": company.name}, 
					"name"  
				)
				if not accounts:
					if not item.item_defaults:

						item.append("item_defaults", {
							"expense_account": row['Purchases Account'],
							"income_account": row['Sales Account'],
							"company": company.name
						})
						
						item.save()
					else:
						item.item_defaults[0].expense_account =  row['Purchases Account']
						item.item_defaults[0].income_account = row['Sales Account']
						item.item_defaults[0].company = company.name

			else:
				which_column="Check Code,Purchases Account,Sales Account, or Unit"
				item = frappe.get_doc({
					"doctype": "Item",
					"item_code": row['Code'],
					"item_group": "All Item Groups",
					"description": check_value(row,"Description","description","Item",row['Code']),
					"item_name": check_value(row,"Description","description","Item",row['Code']),
					"custom_type": check_value(row,"Category","custom_type","Item",row['Code']),
					"uoms": [
						{
							"uom": row['Unit'], 
							"conversion_factor": 1
						}
					],
					"custom_wholesesale_price_ex_vat": check_value(row,"Price exclusiveW","custom_wholesesale_price_ex_vat","Item",row['Code']),
					"custom_wholesale_price_incl_vat": check_value(row,"Price inclusiveW","custom_wholesale_price_incl_vat","Item",row['Code']),
					"custom_retail_price_excl_vat": check_value(row,"Price Exclusive R","custom_retail_price_excl_vat","Item",row['Code']),
					"custom_retail_price_incl_vat": check_value(row,"Price inclusiveR","custom_retail_price_incl_vat","Item",row['Code']),
					"custom_size":  check_value(row,"Size","custom_size","Item",row['Code']),
					"custom_created_date": datetime.now(),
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
					"custom_item_barcode": check_value(row,"Code","custom_item_barcode","Item",row['Code']),
					"item_defaults": [{
						"expense_account": row['Purchases Account'] if row['Purchases Account']!="nan" else "",
						"income_account": row['Sales Account'] if row['Sales Account']!="nan" else ""
					}],
					# "custom_item_height": check_value(row,"Height","custom_item_height","Item",row['Code']),
					# "custom_item_length": check_value(row,"Length","custom_item_length","Item",row['Code']),
					# "custom_item_width": check_value(row,"Width","custom_item_width","Item",row['Code']),
				})
				item.insert()
				which_column="Cost"
				stock_entry = frappe.get_doc({
					"doctype": "Stock Entry",
					"stock_entry_type": "Material Receipt",
					"company": company.name,
					"items": [
						{
							"item_code": row["Code"],
							"t_warehouse": "Finished Goods - ACT",
							"qty": 1,
							"allow_zero_valuation_rate": 1 if not row["Cost"] else 0
						}
					]
				})
				stock_entry.insert()
				stock_entry.submit()
			prices = {
					'Exclusive' : {'Price exclusiveW': 'Wholesale','Price Exclusive R': 'Retail'},
					'Inclusive' : {'Price inclusiveW': 'Wholesale','Price inclusiveR': 'Retail'}
				}
			which_column="Price exclusiveW"
			if frappe.db.exists("Item Price",{"item_code": row['Code'],"price_list": "Wholesale","customer": "Price exclusiveW"},"name"):
				id = frappe.db.exists("Item Price",{"item_code": row['Code'],"price_list": "Wholesale","customer": "Price exclusiveW"},"name")
				frappe.db.set_value("Item Price",id,{
					"price_list_rate": check_value(row,"Price exclusiveW","price_list_rate","Item Price",id),
					"uom": check_value(row,"Unit","uom","Item Price",id)
				})
			else:
				doc=frappe.get_doc({
					"doctype": "Item Price",
					"item_code": row["Code"],
					"price_list": "Wholesale",
					"price_list_rate": row["Price exclusiveW"],
					"custom_type": "Exclusive",
					"uom": row['Unit'],
					"customer": "Price exclusiveW"
				})
				doc.insert()
			which_column="Price Exclusive R"
			if frappe.db.exists("Item Price",{"item_code": row['Code'],"price_list": "Retail","customer": "Price Exclusive R"},"name"):
				id = frappe.db.exists("Item Price",{"item_code": row['Code'],"price_list": "Retail","customer": "Price Exclusive R"},"name")
				frappe.db.set_value("Item Price",id,{
					"price_list_rate": check_value(row,"Price Exclusive R","price_list_rate","Item Price",id),
					"uom": check_value(row,"Unit","uom","Item Price",id)
				})
			else:
				doc=frappe.get_doc({
					"doctype": "Item Price",
					"item_code": row["Code"],
					"price_list": "Retail",
					"price_list_rate": row["Price Exclusive R"],
					"custom_type": "Exclusive",
					"uom": row['Unit'],
					"customer": "Price Exclusive R"
				})
				doc.insert()
			which_column="Price inclusiveW"
			if frappe.db.exists("Item Price",{"item_code": row['Code'],"price_list": "Wholesale","customer": "Price inclusiveW"},"name"):
				id = frappe.db.exists("Item Price",{"item_code": row['Code'],"price_list": "Wholesale","customer": "Price inclusiveW"},"name")
				frappe.db.set_value("Item Price",id,{
					"price_list_rate": check_value(row,"Price inclusiveW","price_list_rate","Item Price",id),
					"uom": check_value(row,"Unit","uom","Item Price",id)
				})
			else:
				doc=frappe.get_doc({
					"doctype": "Item Price",
					"item_code": row["Code"],
					"price_list": "Wholesale",
					"price_list_rate": row["Price inclusiveW"],
					"custom_type": "Inclusive",
					"uom": row['Unit'],
					"customer": "Price inclusiveW"
				})
				doc.insert()

			which_column="Price inclusiveR"
			if frappe.db.exists("Item Price",{"item_code": row['Code'],"price_list": "Retail","customer": "Price inclusiveR"},"name"):
				id = frappe.db.exists("Item Price",{"item_code": row['Code'],"price_list": "Retail","customer": "Price inclusiveR"},"name")
				frappe.db.set_value("Item Price",id,{
					"price_list_rate": check_value(row,"Price inclusiveR","price_list_rate","Item Price",id),
					"uom": check_value(row,"Unit","uom","Item Price",id)
				})
			else:
				doc=frappe.get_doc({
					"doctype": "Item Price",
					"item_code": row["Code"],
					"price_list": "Retail",
					"price_list_rate": row["Price inclusiveR"],
					"custom_type": "Inclusive",
					"uom": row['Unit'],
					"customer": "Price inclusiveR"
				})
				doc.insert()
				doc=frappe.get_doc({
					"doctype": "Item Price",
					"item_code": row["Code"],
					"price_list": "Standard Selling",
					"price_list_rate": row["Price inclusiveR"],
					"custom_type": "Inclusive",
					"uom": row['Unit'],
				})
				doc.insert()
			
			frappe.db.commit()	
	except Exception as e:
		frappe.throw(f'Error on row {current_row+3}<br>Column: {which_column}<br><br>Technical Error: <br>{traceback.format_exc()}')
		


			