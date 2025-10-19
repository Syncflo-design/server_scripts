frappe.ui.form.on('Item', {
    refresh: function(frm){
        frm.set_query("custom_sculptor_c", function() {
            return {
                filters: {
                    custom_role: "Sculptor"
                }
            };
        });
        frm.set_query("custom_thrower_c", function() {
            return {
                filters: {
                    custom_role: "Thrower"
                }
            };
        });
        frm.set_query("custom_painter_c", function() {
            return {
                filters: {
                    custom_role: "Painter"
                }
            };
        });
        custom_options_field = {
            'Design': 'custom_design',
            'Colour': 'custom_colour',
            'Collection': 'custom_collection',
            'Base Cloth': 'custom_base_cloth',
            'Type': 'custom_type',
            'Size': 'custom_size'

        }
        Object.entries(custom_options_field).forEach(([key, value]) => {
            frappe.call({
                method: "server_scripts.server_scripts.read_excel.get_item_attribute_values",
                args: { attribute: key, field: value },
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