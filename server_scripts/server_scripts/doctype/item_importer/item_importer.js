// Copyright (c) 2025, Paul Christian Mata and contributors
// For license information, please see license.txt

frappe.ui.form.on("Item Importer", {
	refresh(frm) {

        if (!frm.is_new()) {
            if(frm.doc.imported){
                frm.disable_save();
            }else if(frm.doc.company){
                // Add a single custom button
                frm.add_custom_button(__('📥 Import Data'), function() {
                    if(!frm.doc.attach_excel_file){
                        frappe.msgprint("Attach an Excel File!")
                        return
                    }
                    frappe.call({
                        method: "server_scripts.server_scripts.doctype.item_importer.item_importer.import_items",
                        args: {
                            file_path: frm.doc.attach_excel_file,
                            company: frm.doc.company
                        },
                        freeze: true,
                        freeze_message: __("Importing Items... please wait."),
                        callback: function(r) {
                            if (!r.exc) {
                                
                                cur_frm.set_value('imported',1);
                                frm.save();
                                setTimeout(function(){
                                    frappe.msgprint(__('Items imported successfully!'));
                                },500)
                                
                            }
                        }
                    });
                });
            }
            
        }
	},
});
