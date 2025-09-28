frappe.ui.form.on('Item', {
    refresh: function(frm){
        
        custom_options_field = {'Design': 'custom_design'}
        Object.entries(custom_options_field).forEach(([key, value]) => {
            frappe.call({
                method: "server_scripts.server_scripts.read_excel.get_item_attribute_values",
                args: { attribute: key },
                callback: function(r) {
                    if (r.message) {
                        console.log("Filtered results:", r.message);
                        frm.fields_dict[value].df.options = "";

                        r.message.forEach(row => {
                            frm.fields_dict[value].df.options += "\n" + row.attribute_value;
                        });

                        frm.refresh_field(value);
                    }
                }
            });
        });
        
    }

});