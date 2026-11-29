# Copyright (c) 2022, Raj Tailor and contributors
# For license information, please see license.txt

import json
import math
from functools import reduce

import frappe
from frappe import _
from frappe.model.document import Document
from frappe.utils import flt


class PaintEstimationScheme(Document):
	def validate(self):
		for item in self.scheme_table:
			calculate_row(item)


def calculate_row(item):
	"""Same formula as paint_estimation_scheme.js, so the saved qty matches the screen."""
	if not flt(item.dft):
		frappe.throw(_("Row {0}: DFT cannot be zero").format(item.idx))

	item.tcc = flt(item.vs) / flt(item.dft) * 10
	item.pcc = item.tcc * (1 - flt(item.loss_factor) / 100)
	if not item.pcc:
		frappe.throw(_("Row {0}: Practical coverage is zero. Check Volume Solids and Loss Factor.").format(item.idx))

	# blank/0 touch-up treated as 100% (field default) so old rows don't become zero
	touch_up = flt(item.touch_up_percentage) or 100
	item.qty = flt(item.area) / item.pcc * (touch_up / 100)
	item.rounded_qty = round_up_to_pack(item.qty, item.bundle_size)


def round_up_to_pack(qty, bundle_size):
	"""Round up to whole packs. An exact multiple stays as it is (40 L in 20 L packs = 40, not 60)."""
	qty = flt(qty)
	bundle_size = flt(bundle_size)
	if bundle_size <= 0:
		return qty
	# small tolerance so 39.9999999 doesn't become an extra pack
	return math.ceil(round(qty / bundle_size, 6)) * bundle_size


@frappe.whitelist()
def make_quotation(doc):
	doc = json.loads(doc) if isinstance(doc, str) else doc

	if not doc.get("customer"):
		frappe.throw(_("Please select a Customer before creating the Quotation"))
	if not doc.get("scheme_table"):
		frappe.throw(_("Please add at least one row in the scheme table"))

	quotation = frappe.new_doc("Quotation")
	quotation.quotation_to = "Customer"
	quotation.party_name = doc["customer"]
	quotation.transaction_date = doc.get("date")
	quotation.subject = doc.get("subject")
	quotation.tc_name = doc.get("tc_name")
	quotation.terms = doc.get("terms")
	quotation.opportunity = doc.get("opportunity")

	round_off = frappe.db.get_single_value("Goa Paints Custom Settings", "round_of_qty")
	for item in group_by_item(doc["scheme_table"]):
		qty = round_up_to_pack(item["qty"], item["bundle_size"]) if round_off else item["qty"]
		quotation.append("items", {"item_code": item["item_code"], "qty": qty})

	quotation.insert()
	frappe.db.set_value("Paint Estimation Scheme", doc["name"], "quotation", quotation.name)
	frappe.msgprint(_("Quotation {0} created").format(quotation.name))
	return quotation.name


def group_by_item(items):
	"""Sum qty per item code; keeps the first row's bundle size."""

	def reduce_data(result, data):
		key = data["item_code"]
		if key in result:
			result[key]["qty"] += flt(data.get("qty"))
		else:
			result[key] = {
				"item_code": key,
				"qty": flt(data.get("qty")),
				"bundle_size": data.get("bundle_size"),
			}
		return result

	return list(reduce(reduce_data, items, {}).values())
