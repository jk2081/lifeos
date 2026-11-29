"""Issue 160: a simpler task card. `Carried` is no longer a task status (carrying only moves the date) and Hand off is the one way to give a task to someone
(`delegated_to` is gone; `waiting_on_person` is the one field). Safe to run again: a second run changes nothing."""
import frappe
from frappe.query_builder import Order
from pypika import Field


def execute():
	carried_to_open()
	if delegated_to_column():
		delegated_to_hand_off()


def carried_to_open():
	"""Every Carried task is To do again; the month's review reads carrying from the date's history."""
	t = frappe.qb.DocType("Life Task")
	frappe.qb.update(t).set(t.status, "Open").set(t.completed_on, None).where(t.status == "Carried").run()  # nosemgrep: frappe-semgrep-rules.rules.frappe-missing-permission-check -- a one-off patch over every space


def delegated_to_column() -> bool:
	"""Whether the old `delegated_to` column is still in the table. Read from the database each time: `frappe.db.has_column` caches the table's columns."""
	return bool(frappe.db.sql("show columns from `tabLife Task` like 'delegated_to'"))  # schema query: has_column caches, and qb has no SHOW COLUMNS


def delegated_to_hand_off():
	"""A task with `delegated_to` is a hand-off: Open, To do and Doing tasks are Waiting on that person, tracked with nothing sent, since the day the field
	was set (the version log) or else the task's `modified`; Done and Dropped tasks keep their status and only gain `waiting_on_person`."""
	t = frappe.qb.DocType("Life Task")
	rows = frappe.qb.from_(t).select(t.name, t.status, t.modified, t.waiting_on, t.waiting_on_person, Field("delegated_to")).where(Field("delegated_to").isnotnull() & (Field("delegated_to") != "")).run(as_dict=True)  # nosemgrep: frappe-semgrep-rules.rules.frappe-missing-permission-check -- a one-off patch over every space
	for r in rows:
		person = r["delegated_to"]
		live = r.status in ("Open", "Doing")
		who = r.waiting_on_person or person  # a task already waiting on someone keeps that person
		values = {} if r.waiting_on_person else {"waiting_on_person": person}
		if live:
			values.update(status="Waiting", waiting_on=r.waiting_on or frappe.db.get_value("Life Person", who, "full_name") or who, handed_off_how="track",
				handed_off_on=since(r.name, person) or str(r.modified)[:10], nudge_count=0)
		if values:
			frappe.db.set_value("Life Task", r.name, values, update_modified=False)


def since(task: str, person: str) -> str | None:
	"""The day `delegated_to` was set to `person`, from the task's version log; None when the log has no such change."""
	v = frappe.qb.DocType("Version")
	for row in frappe.qb.from_(v).select(v.data, v.creation).where((v.ref_doctype == "Life Task") & (v.docname == task) & v.data.like("%delegated_to%")).orderby(v.creation, order=Order.desc).run(as_dict=True):  # nosemgrep: frappe-semgrep-rules.rules.frappe-missing-permission-check -- a one-off patch
		for field, _old, new in frappe.parse_json(row.data).get("changed") or []:
			if field == "delegated_to" and new == person:
				return str(row.creation)[:10]
	return None
