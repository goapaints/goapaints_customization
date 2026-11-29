from functools import reduce

import frappe


# Used only as a Jinja method in print formats (see hooks.py). Not whitelisted:
# it does no permission check, so it must not be callable from the API.
def get_print_scheme_data(doc):
	estimate_doc = frappe.get_doc("Paint Estimation Scheme", doc.name)
	doc_scheme = get_grouped_data(estimate_doc.scheme_table)
	return frappe.render_template(
		"templates/print_estimation_scheme.html", {"doc": estimate_doc, "scheme": doc_scheme}
	)


def get_grouped_data(rows):
	def reduce_data(result, data):
		key = data.location
		data_to_add = {
			"item_code": data.item_code,
			"item_name": data.item_name,
			"vs": data.vs,
			"dft": data.dft,
			"tcc": data.tcc,
			"loss_factor": data.loss_factor,
			"pcc": data.pcc,
			"touch_up_percentage": data.touch_up_percentage,
			"qty": data.qty,
			"rounded_qty": data.rounded_qty,
		}
		if key in result:
			result[key]["data_detail_list"].append(data_to_add)
		else:
			result[key] = {
				"location": data.location,
				"surface_preparation": data.surface_preparation,
				"area": data.area,
				"data_detail_list": [data_to_add],
			}
		return result

	return list(reduce(reduce_data, rows, {}).values())
