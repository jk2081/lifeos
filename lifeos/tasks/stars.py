"""The star on a task (issue 164): Frappe's own Like (`_liked_by`), which is per user and already there. A person stars; agents and the Brain never do."""
import json

import frappe
from frappe import _
from frappe.desk.like import _toggle_like

from lifeos import permissions


def starred(names) -> set:
	"""Which of these tasks the current user starred."""
	names = [n for n in names if n]
	if not names:
		return set()
	user = frappe.session.user
	rows = frappe.get_all("Life Task", filters={"name": ("in", names)}, fields=["name", "_liked_by"], limit=0)  # system: the caller read these tasks
	out = set()
	for r in rows:
		try:
			if user in (json.loads(r.get("_liked_by") or "[]")):
				out.add(r.name)
		except ValueError:
			continue
	return out


def toggle(task: str, on: bool) -> dict:
	"""Star or unstar a task for the current user. Only a person does this."""
	if permissions.is_agent() or frappe.session.user == permissions.BRAIN_USER:
		frappe.throw(_("Only a person stars a task."), frappe.PermissionError, title=_("People only"))
	doc = permissions.get_doc_checked("Life Task", task, "write")
	_toggle_like("Life Task", doc.name, "Yes" if on else "No")
	return {"task": doc.name, "starred": bool(on)}
