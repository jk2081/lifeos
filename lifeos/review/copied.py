"""Copied on this week (issue 164): the exchanges between other people that only copied the owner. The Brain made no task for them: it linked the
email to each person and company in it (`Life Link`, origin Brain, `copied` 1, the one line in `what`). The weekly review skims them, grouped by company
(or by person when there is none), newest first; Make a task turns a line into a To do task with the email as its source."""
import frappe
from frappe import _
from frappe.utils import add_days, getdate, today

from lifeos import permissions

SHOWN = 3  # groups shown before "N more · show"


def lines(space, start=None, end=None) -> dict:
	"""{groups: [{key, name, kind, count, lines: [{link, what, item, title, task}]}], total}. A thread (an email) counts once in its group."""
	start = getdate(start or add_days(today(), -6))
	end = getdate(end or today())
	links = frappe.get_all("Life Link", filters={"space": space, "origin": "Brain", "copied": 1, "to_doctype": "Life Person", "from_doctype": "Life Inbox Item",
		"creation": ("between", [f"{start} 00:00:00", f"{end} 23:59:59"])}, fields=["name", "from_name", "to_name", "what", "task", "creation"], order_by="creation desc", limit=500)  # system: the caller checked the space
	people = {p.name: p for p in frappe.get_all("Life Person", filters={"name": ("in", list({l.to_name for l in links} or [""]))}, fields=["name", "full_name", "kind", "organisation"])}  # system: the owner's own people
	titles = {i.name: i.title for i in frappe.get_all("Life Inbox Item", filters={"name": ("in", list({l.from_name for l in links} or [""]))}, fields=["name", "title"])}  # system: the items the links start from
	groups = {}
	for l in links:
		p = people.get(l.to_name)
		if not p:
			continue
		org = p if p.kind == "Organisation" else people.get(p.organisation) or (frappe.db.get_value("Life Person", p.organisation, ["name", "full_name", "kind", "organisation"], as_dict=True) if p.organisation else None)
		head = org or p
		g = groups.setdefault(head.name, {"key": head.name, "name": head.full_name, "kind": head.kind or "Person", "items": set(), "lines": [], "seen": set(), "at": str(l.creation)})
		g["items"].add(l.from_name)
		if (l.from_name, l.what) in g["seen"]:
			continue
		g["seen"].add((l.from_name, l.what))
		g["lines"].append({"link": l.name, "what": l.what or titles.get(l.from_name) or "", "item": l.from_name, "title": titles.get(l.from_name), "task": l.task})
	out = sorted(groups.values(), key=lambda g: g["at"], reverse=True)
	return {"groups": [{"key": g["key"], "name": g["name"], "kind": g["kind"], "count": len(g["items"]), "lines": g["lines"]} for g in out],
		"total": len({i for g in out for i in g["items"]}), "shown": SHOWN}


def make_task(link: str) -> dict:
	"""Make a To do task of a copied line: the line is its title, the email its source."""
	row = permissions.get_doc_checked("Life Link", link, "write")
	if not row.copied or row.from_doctype != "Life Inbox Item":
		frappe.throw(_("This is not a line you were copied on."), title=_("Not a copied line"))
	if row.task and frappe.db.exists("Life Task", row.task):
		return {"task": row.task, "made": False}
	item = permissions.get_doc_checked("Life Inbox Item", row.from_name, "read")
	task = frappe.get_doc({"doctype": "Life Task", "space": row.space, "title": (row.what or item.title)[:140], "status": "Open", "inbox_item": item.name,
		"area": item.get("area"), "goal": item.get("goal"), "source_url": item.get("source_url"), "notes_md": _("From “{0}”, where you were copied.").format(item.title)}).insert()
	# every link of the same line (one per person) points at the task, so the line shows as made in each group
	for name in frappe.get_all("Life Link", filters={"from_doctype": "Life Inbox Item", "from_name": item.name, "copied": 1, "what": row.what}, pluck="name"):  # system: the links of the capture just read
		frappe.db.set_value("Life Link", name, "task", task.name, update_modified=False)
	return {"task": task.name, "made": True}
