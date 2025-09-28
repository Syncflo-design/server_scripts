frappe.ui.form.on('Item', {
    refresh: function(frm){
        
        custom_options_field = {
            'Design': 'custom_design',
            'Colour': 'custom_colour',
            'Collection': 'custom_collection',
            'Base Cloth': 'custom_base_cloth',
            'Type': 'custom_type'

        }
        Object.entries(custom_options_field).forEach(([key, value]) => {
            frappe.call({
                method: "server_scripts.server_scripts.read_excel.get_item_attribute_values",
                args: { attribute: key },
                callback: function(r) {
                    if (r.message) {
                        frm.fields_dict[value].df.options = "";

                        r.message.forEach(option => {
                            frm.fields_dict[value].df.options += "\n" + option.attribute_value;
                            frm.fields_dict[value].refresh();
                        });
                        
                        frm.refresh_field(value);
                    }
                }
            });
        });
        
    }

});