// Copyright (c) 2026, Paul Christian Mata and contributors
// For license information, please see license.txt

frappe.ui.form.on("Stock Transfer", {
	refresh(frm) {
        if(frm.is_new()) frm.set_value("date_issued", frappe.datetime.now_datetime());
        frm.$wrapper.find('.form-section').css('border', 'none');
        if(window.innerWidth<=575){
            frm.set_df_property('html_hria', 'hidden', 1);
        }
        frm.set_query('source_warehouse', function() {
            return {
                filters: {
                    company: frm.doc.company,
                    is_group: 0
                }
            };
        });

        function show_scan(){
            frm.add_custom_button("Scan Barcode", () => {
            frm.set_df_property('scan_barcode', 'hidden', 0);
            frm.remove_custom_button("Scan Barcode");
            cur_frm.fields.forEach((field) => {
                frm.set_df_property(field.df.fieldname, "read_only", 1);
            });
            show_done_scan();
            setTimeout(() => {
                frm.set_df_property("scan_barcode", "read_only", 0);
                frm.fields_dict.scan_barcode.$input.focus();
            }, 300);
            
                
            });
        }
        function show_done_scan(){
            let done = frm.add_custom_button("Done Scanning", () => {
                frm.set_df_property('scan_barcode', 'hidden', 1);
                frm.remove_custom_button("Done Scanning");
                show_scan();
                
                cur_frm.fields.forEach((field) => {
                    if(field.df.fieldname!="date_issued" && field.df.fieldname!="date_received"){
                        frm.set_df_property(field.df.fieldname, "read_only", 0);
                    }
                });
                frm.enable_save();
            });
            $(done).css({
                "background-color": "red",
                "color": "white",
                "font-weight": "bold"
            });
        }
        if(frm.doc.workflow_state!="Received") show_scan();
        
        
	},
    company(frm){
        frm.set_query('source_warehouse', function() {
            return {
                filters: {
                    company: frm.doc.company,
                    is_group: 0
                }
            };
        });
        frm.set_query('target_warehouse', function() {
            return {
                filters: {
                    company: frm.doc.company,
                    is_group: 0
                }
            };
        });
        frm.set_value("source_warehouse","");
        frm.set_value("target_warehouse","");
    },
    source_warehouse(frm){
        if (!frm.doc.company) {
            frappe.msgprint("Company is required.") 
            frm.set_value("source_warehouse","");
            return;
        }
        if(frm.doc.source_warehouse==frm.doc.target_warehouse && frm.doc.target_warehouse && frm.doc.source_warehouse){
            frappe.msgprint("Source and target warehouse should not be the same.") 
            frm.set_value("source_warehouse","");
            return;
        }
        frm.set_query('target_warehouse', function() {
            return {
                filters: {
                    company: frm.doc.company,
                    is_group: 0,
                    name: ['!=',frm.doc.source_warehouse]
                }
            };
        });
        frm.set_query("item","items", function () {
            return {
                query: "server_scripts.server_scripts.doctype.stock_transfer.stock_transfer.in_stock_items",
                filters: { warehouse: frm.doc.source_warehouse },
            };
        });
    },
    target_warehouse(frm){
        if (!frm.doc.company ) {
            frappe.msgprint("Company is required.") 
            frm.set_value("target_warehouse","");
            return;
        }
        if(frm.doc.source_warehouse==frm.doc.target_warehouse && frm.doc.target_warehouse && frm.doc.source_warehouse){
            frappe.msgprint("Source and target warehouse should not be the same.") 
            frm.set_value("target_warehouse","");
            return;
        }
        frm.set_query('source_warehouse', function() {
            return {
                filters: {
                    company: frm.doc.company,
                    is_group: 0,
                    name: ['!=',frm.doc.target_warehouse]
                }
            };
        });
    },
    scan_barcode(frm) {
        if (!frm.doc.scan_barcode) return;
        if (!frm.doc.source_warehouse || !frm.doc.target_warehouse) {
            frappe.msgprint("Source and Target warehouse is required.") 
            frm.set_value("scan_barcode", "");
            frm.fields_dict.scan_barcode.$input.focus();
            return;
        }
        let scanned_code = frm.doc.scan_barcode;

        frappe.call({
            method: "frappe.client.get_value",
            args: {
                doctype: "Item",
                filters: { custom_item_barcode: scanned_code },
                fieldname: "name"
            },
            callback: async function(r) {
                if (Object.keys(r.message).length !== 0) {
                    let item_code = r.message.name;
                    // 🔥 Check if item already exists in table
                    let existing_row = frm.doc.items.find(row => row.item === item_code);
                    let stock_qty = await frm.events.stock_balance(item_code,frm.doc.source_warehouse);
                    if (!(stock_qty-1<=0)){
                        if (existing_row) {
                            existing_row.quantity += 1;
                            frm.refresh_field("items");
                        } else {
                            let row = frm.add_child("items");
                            row.item = item_code;
                            row.qty = 1;
                            frm.refresh_field("items");
                        }
                    }else{
                        frappe.msgprint(`Insufficient stock balance: ${stock_qty}.`);
                    }
                    

                } else {
                    frappe.msgprint("Item not found for barcode: " + scanned_code);
                }

                // 🔥 CLEAR FIELD for next scan
                frm.set_value("scan_barcode", "");
            }
        });
    },
    stock_balance: async function(item,warehouse){
        let stock=0;
        await frappe.call({
            method: "server_scripts.server_scripts.doctype.stock_transfer.stock_transfer.check_stock",
            args: {
                item_code: item,
                warehouse: warehouse
            },
            callback: function(r) {
                if (r.message !== undefined) {
                    console.log("Stock Available:", r.message);

                    if (r.message <= 0) {
                        frappe.msgprint("No stock available");
                    }
                    stock = r.message;
                }
            }
        });
        return stock
    }
});

frappe.ui.form.on("Stock Transfer Items", {
    item: async function(frm,cdt,cdn){
        let row = locals[cdt][cdn];
        
        if (!frm.doc.source_warehouse || !frm.doc.target_warehouse) {
            frappe.msgprint("Source and Target warehouse is required.");
            row.item="";
            return;
        }
        if(row.item){
            let stock_qty = await frm.events.stock_balance(row.item,frm.doc.source_warehouse);
            if (stock_qty-row.quantity<=0){
                row.item="";
                frappe.msgprint(`Insufficient stock balance: ${stock_qty}.`);
            }
        }
        
    },
    quantity: async function(frm,cdt,cdn) {
        let row = locals[cdt][cdn];
        if (!frm.doc.source_warehouse || !frm.doc.target_warehouse) {
            frappe.msgprint("Source and Target warehouse is required.") 
            row.quantity="";
            return;
        }
        
        if(row.item && row.quantity){
            let stock_qty = await frm.events.stock_balance(row.item,frm.doc.source_warehouse);
            if (stock_qty-row.quantity<0){
                row.quantity="";
                frappe.msgprint(`Insufficient stock balance: ${stock_qty}.`);
            }
        }
    }

});