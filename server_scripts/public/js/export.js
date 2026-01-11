frappe.ui.form.on('Data Export', {
    reference_doctype: function(frm){
        if (frm.doc.reference_doctype=="Item"){
            const required_fields = [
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
                'custom_sculptor_c',
                'custom_thrower_c',
                'custom_painter_c',
                'custom_condition',
                'description'
            ]
            const unselect = document.querySelector('[data-fieldname="unselect_all"]');
            document.querySelector(`input[data-fieldname="export_without_main_header"]`).click()
           
            unselect.children[0].children[1].children[0].children[0].click();
            Promise.all(required_fields.map(async (field)=>{
            document.querySelector(`[data-unit="${field}"]`).click();
             
            })).then(()=>{
                $('input[type="checkbox"]').prop('disabled',true);
                setTimeout(()=>{
                    $(`input[data-fieldname="export_without_main_header"]`).prop('disabled',true);
                },60)
            })
            
        }
    }

});