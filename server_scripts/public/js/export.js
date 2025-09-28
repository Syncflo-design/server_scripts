


frappe.ui.form.on('Data Export', {
    reference_doctype: function(frm){
        if (frm.doc.reference_doctype=="Item"){
            const required_fields = [
                'is_stock_item'
            ]
            const unselect = document.querySelector('[data-fieldname="unselect_all"]');

            unselect.children[0].children[1].children[0].children[0].click();
            required_fields.forEach((field)=>{
            document.querySelector(`[data-unit="${field}"]`).click();

            })
        }
    }

});