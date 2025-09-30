


frappe.ui.form.on('Data Export', {
    reference_doctype: function(frm){
        if (frm.doc.reference_doctype=="Item"){
            const required_fields = [
                'name',
                'item_code',
                'custom_category',
                'item_name',
                'custom_sub_category',
                'custom_collection',
                'custom_design',
                'custom_colour',
                'custom_size',
                'custom_base_cloth',
                'image',
                'custom_sculptor',
                'custom_thrower',
                'custom_painter',
                'custom_condition',
                'description'
            ]
            const unselect = document.querySelector('[data-fieldname="unselect_all"]');

            unselect.children[0].children[1].children[0].children[0].click();
            required_fields.forEach((field)=>{
            document.querySelector(`[data-unit="${field}"]`).click();
            
            })
            document.querySelector(`[data-fieldname="export_without_main_header"]`).click();
        }
    }

});