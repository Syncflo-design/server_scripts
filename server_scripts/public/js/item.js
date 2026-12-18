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
    }

});