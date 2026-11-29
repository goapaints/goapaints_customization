import frappe
from frappe.utils import flt


def validate(self, method):
	attendance_days_count(self)


def attendance_days_count(self):
	"""Present = 1 day, Half Day = 0.5 day (submitted Attendance in the slip period)."""
	filters = {
		"employee": self.employee,
		"docstatus": 1,
		"attendance_date": ["between", [self.start_date, self.end_date]],
	}
	present = frappe.db.count("Attendance", {**filters, "status": "Present"})
	half_day = frappe.db.count("Attendance", {**filters, "status": "Half Day"})

	# always set, so a stale value is cleared when there is no attendance
	self.custom_present_days = flt(present) + flt(half_day) * 0.5
