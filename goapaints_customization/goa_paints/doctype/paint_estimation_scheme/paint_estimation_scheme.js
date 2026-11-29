frappe.ui.form.on('Paint Estimation Scheme', {
	setup(frm) {
		// only active Selling terms (same rule ERPNext uses on Quotation)
		frm.set_query("tc_name", () => ({ filters: { selling: 1, disabled: 0 } }));
	},
	refresh(frm) {
		frm.set_query("item_code", "scheme_table", function(doc, cdt, cdn) {
    	var d = locals[cdt][cdn];
    	return{
    		filters: {
    			    'is_sales_item' : 1
    		    }
    	    }
        });
            frm.add_custom_button('Create Quotation', () => {
                if(frm.doc.quotation){
                    frappe.throw('Quotaion for this scheme is already created!');
                    }
                    else{
                        frappe.call({
            			'method': "goapaints_customization.goa_paints.doctype.paint_estimation_scheme.paint_estimation_scheme.make_quotation",
                        'args': {
                            'doc': frm.doc,
                        },
            			callback: function(res) {
            			    console.log(res);
            			    if(res.message){
            			        frm.set_value("quotation",res.message);
            			    }
            			    frm.reload_doc();
            			}
		            });
                    
                    
                }
                
            });
        
    }
});

// Keep in step with calculate_row() in paint_estimation_scheme.py
function calc_row(frm, cdt, cdn) {
	const d = locals[cdt][cdn];
	const tcc = d.dft ? (d.vs / d.dft) * 10 : 0;
	const pcc = tcc * (1 - (d.loss_factor || 0) / 100);
	const touch_up = d.touch_up_percentage || 100;
	const qty = pcc ? (d.area || 0) / pcc * (touch_up / 100) : 0;
	frappe.model.set_value(cdt, cdn, { tcc: tcc, pcc: pcc, qty: qty });
}

frappe.ui.form.on('Paint Estimation Scheme Table', {
	vs: calc_row,
	dft: calc_row,
	loss_factor: calc_row,
	touch_up_percentage: calc_row,
	area: calc_row
});
