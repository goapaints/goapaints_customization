frappe.ui.form.on('RND Project', {
	refresh(frm) {
		if (frm.is_new()) return;
		frm.add_custom_button(__('Create RND Task'), () => {
			frappe.new_doc('RND Task', { rnd_project: frm.doc.name });
		});
	},
	setup(frm) {
		frm.set_query('product', () => {
			if (frm.doc.task_type == 'Raw Material') {
				return { filters: [['Item', 'is_purchase_item', '=', 1]] };
			}
		});
	}
});
