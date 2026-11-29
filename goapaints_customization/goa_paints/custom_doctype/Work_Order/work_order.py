import frappe
from frappe import _
from frappe.model.mapper import get_mapped_doc
from frappe.utils import today

SPEC_FIELDS = (
	"specification",
	"status",
	"value",
	"numeric",
	"manual_inspection",
	"min_value",
	"max_value",
	"formula_based_criteria",
	"acceptance_formula",
	"units",
	"test_standard",
	"is_process_parameter",
	"average_value",
)


def validate(doc, method):
	# batches with no reference also count (NULL != x is never true in SQL)
	last_batch = frappe.db.sql(
		"""select name from `tabBatch`
		where item = %s and (reference_name is null or reference_name != %s)
		order by creation desc limit 1""",
		(doc.production_item, doc.name),
	)
	if last_batch:
		doc.last_batch = last_batch[0][0]

	# copy specs from BOM only for a new Work Order, a changed BOM or an empty table,
	# so edits made on the Work Order are not wiped on every save
	if doc.bom_no and (doc.is_new() or doc.has_value_changed("bom_no") or not doc.table_of_specification):
		bom = frappe.get_doc("BOM", doc.bom_no)
		doc.set("table_of_specification", [])
		for row in bom.table_of_specification:
			doc.append("table_of_specification", {f: row.get(f) for f in SPEC_FIELDS})


@frappe.whitelist()
def create_batch(batch, production_item, doc, qty):
	if not batch or not production_item:
		frappe.throw(_("Item Code and Batch are required"))

	batch_doc = frappe.new_doc("Batch")
	batch_doc.batch_id = batch
	batch_doc.item = production_item
	batch_doc.item_name = frappe.db.get_value("Item", production_item, "item_name")
	batch_doc.manufacturing_date = today()
	batch_doc.reference_doctype = "Work Order"
	batch_doc.reference_name = doc
	batch_doc.qty_to_produce = qty
	batch_doc.insert()

	frappe.msgprint(_("Batch <b>{0}</b> created for item <b>{1}</b>").format(batch, production_item))
	return batch_doc.name


@frappe.whitelist()
def create_rp_from(source_name, target_doc=None):
	return get_mapped_doc(
		"Work Order",
		source_name,
		{
			"Work Order": {
				"doctype": "RP Work Order",
				"field_map": {
					"status": "status",
					"production_item": "production_item",
					"name": "work_order_reference",
				},
			},
			"Work Order Item": {
				"doctype": "Work Order Item",
				"field_map": {
					"item_code": "item_code",
					"item_name": "item_name",
				},
			},
		},
		target_doc,
	)
