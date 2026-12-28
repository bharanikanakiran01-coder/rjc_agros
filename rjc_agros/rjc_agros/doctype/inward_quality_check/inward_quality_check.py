import frappe
from frappe.model.document import Document

from rjc_agros import flow


class InwardQualityCheck(Document):
	def validate(self):
		flow.quality_validate(self)
		self.tested_by_name = frappe.db.get_value("Employee", self.tested_by, "employee_name") if self.tested_by else None

	def on_update(self):
		before = self.get_doc_before_save()
		if before and before.gate_entry and before.gate_entry != self.gate_entry:
			# the check moved to another vehicle: the old gate entry lets go of it
			flow.refresh_gate_entry(before.gate_entry)
		flow.refresh_gate_entry(self.gate_entry)
		flow.quality_ticket_stamp(self)

	def on_trash(self):
		flow.quality_on_trash(self)

	def after_delete(self):
		flow.refresh_gate_entry(self.gate_entry)
		flow.quality_ticket_stamp(self, clear=True)
