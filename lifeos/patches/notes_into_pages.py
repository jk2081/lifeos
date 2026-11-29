"""Notes and pages become one kind (issue 173): a page you write.

A `Life Note` was already the record of both a note ("My notes") and a page, so no record moves. What a page gains is an owner (the record's own) and a
`visibility`. Every page older than this change is set to Everyone, which is what it was: the people of its space could read it. Text, filing, links,
sources, versions, comments and files are not touched (the value is set without a new version or a new `modified`). `run()` is the dry run: it
lists what it would set and changes nothing. `run(apply=True)` sets it; running it twice changes nothing the second time. Migrate runs `execute`.
"""
import frappe


def run(apply: bool = False) -> list[str]:
	"""The pages with no visibility yet; with `apply` they are set to Everyone. Returns their names."""
	names = frappe.get_all("Life Note", filters=[["visibility", "in", ["", None]]], pluck="name", limit=0)
	if apply:
		for name in names:
			frappe.db.set_value("Life Note", name, "visibility", "Everyone", update_modified=False)
			frappe.db.set_value("Life Index", {"ref_doctype": "Life Note", "ref_name": name}, "visibility", "Everyone", update_modified=False)
	return names


def execute():
	frappe.reload_doc("life", "doctype", "life_note")
	frappe.reload_doc("life", "doctype", "life_index")
	run(apply=True)
