"""The chat a record was made in (issue 162).

A page or note lists the chat in its Sources (a `Life Note Source` row of `Life Ask Thread`). A task, a person or an event has no sources table, so
Frappe's own link the app already uses, `Life Link`, records it: origin "Chat", from the record to the thread. One way each, the same for every kind
Chat makes. A deleted chat leaves both in place and they read "A chat (deleted)".
"""
import frappe

THREAD = "Life Ask Thread"
LINKED = ("Life Task", "Life Person", "Event")


def add(doctype: str, name: str, thread: str | None) -> bool:
	"""Record `thread` as a source of the record. Does nothing when it is there already or when there is no chat. Returns whether it added one."""
	if not thread or not name:
		return False
	if doctype == "Life Note":
		return _page(name, thread)
	if doctype in LINKED:
		return _link(doctype, name, thread)
	return False


def _page(name: str, thread: str) -> bool:
	doc = frappe.get_doc("Life Note", name)
	if any((r.source_doctype, r.source_name) == (THREAD, thread) for r in doc.sources):
		return False
	doc.append("sources", {"source_doctype": THREAD, "source_name": thread})
	frappe.flags.lifeos_wiki_api = True
	try:
		doc.save()
	finally:
		frappe.flags.lifeos_wiki_api = False
	return True


def _link(doctype: str, name: str, thread: str) -> bool:
	where = {"from_doctype": doctype, "from_name": name, "to_doctype": THREAD, "to_name": thread, "origin": "Chat"}
	if frappe.db.exists("Life Link", where):
		return False
	space = frappe.db.get_value(THREAD, thread, "space") or frappe.db.get_value(doctype, name, "space" if doctype != "Event" else "life_space")
	frappe.get_doc({"doctype": "Life Link", "space": space, **where}).insert(ignore_permissions=True)  # system: the write to the record was checked by the tool that made it
	return True


def of_records(doctype: str, names: list[str]) -> dict[str, dict]:
	"""The chat each record was made in: {name: {thread, title, date, deleted}} (the first chat, when there are several)."""
	if not names:
		return {}
	rows = frappe.get_all("Life Link", filters={"from_doctype": doctype, "from_name": ("in", names), "to_doctype": THREAD, "origin": "Chat"},  # system: the caller read the records
		fields=["from_name", "to_name", "creation"], order_by="creation asc", limit=0)
	out = {}
	for r in rows:
		if r.from_name in out:
			continue
		found = frappe.db.get_value(THREAD, r.to_name, ["title"], as_dict=True)
		out[r.from_name] = {"thread": r.to_name, "title": found.title if found else None, "date": str(r.creation)[:10], "deleted": not found}
	return out
