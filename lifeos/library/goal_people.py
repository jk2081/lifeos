"""A goal's People and a person's Goals (issue 173), worked out from what is linked, never tagged by hand.

A person is *in* a goal when something filed under the goal is linked to them: a task (or a hand-off waiting on them), a page, a meeting or an email
or capture filed to the goal. The same edges read the other way give a person's goals. The one hand-made thing is a **pin**: a `Life Link` from the goal
to the person, origin Owner, `what` "pinned", for someone who has nothing linked yet. The Brain never pins. Plumbing only: counting and ordering.
"""
import frappe
from frappe import _

from lifeos import permissions

PIN = "pinned"
# the words of the line, in the order they are read: "1 meeting · 1 page · 2 tasks"
WORDS = (("meeting", "meetings"), ("page", "pages"), ("email", "emails"), ("capture", "captures"), ("hand-off", "hand-offs"), ("task", "tasks"))
KINDS = [w[0] for w in WORDS]
RECORDS = ("Life Task", "Life Note", "Life Inbox Item", "Event")


def _hidden(space) -> bool:
	return permissions.vault_hidden(space)


def _records_of_goal(space: str, goal: str) -> dict:
	"""{(doctype, name): kind} for everything filed under the goal that can involve a person."""
	out = {}
	events = set()
	for t in frappe.get_all("Life Task", filters={"space": space, "goal": goal, "is_archived": 0}, fields=["name", "event"], limit=2000):
		out[("Life Task", t.name)] = "task"
		if t.event:
			events.add(t.event)
	hide = {"is_sensitive": 0} if _hidden(space) else {}
	for n in frappe.get_all("Life Note", filters={"space": space, "goal": goal, "is_archived": 0, **hide}, pluck="name", limit=2000):
		out[("Life Note", n)] = "page"
	for i in frappe.get_all("Life Inbox Item", filters={"space": space, "goal": goal, "is_archived": 0, **hide}, fields=["name", "source_system"], limit=2000):
		out[("Life Inbox Item", i.name)] = "email" if (i.source_system or "").lower() == "gmail" else "capture"
	events |= set(frappe.get_all("Life Meeting Link", filters={"space": space, "record_doctype": "Life Goal", "record_name": goal, "removed": 0}, pluck="event", limit=500))
	for e in events:
		out[("Event", e)] = "meeting"
	return out


def _edges_of_records(space: str, records: dict) -> list:
	"""(doctype, name, person, kind) for the people linked to those records. A hand-off (a task waiting on someone) is a kind of its own."""
	if not records:
		return []
	names = {dt: [n for (d, n) in records if d == dt] for dt in RECORDS}
	out = []
	for dt, ns in names.items():
		if ns:
			for r in frappe.get_all("Life Link", filters={"space": space, "from_doctype": dt, "from_name": ("in", ns), "to_doctype": "Life Person", "origin": ("in", ("Brain", "Owner"))},
					fields=["from_name", "to_name", "what"], limit=20000):
				if r.what != PIN:
					out.append((dt, r.from_name, r.to_name, records[(dt, r.from_name)]))
	for t in frappe.get_all("Life Task", filters={"name": ("in", names["Life Task"] or [""])}, fields=["name", "waiting_on_person", "asked_by"], limit=5000):
		if t.waiting_on_person:
			out.append(("Life Task", t.name, t.waiting_on_person, "hand-off"))
		if t.asked_by:
			out.append(("Life Task", t.name, t.asked_by, "task"))
	for n in frappe.get_all("Life Note", filters={"name": ("in", names["Life Note"] or [""]), "person": ("is", "set")}, fields=["name", "person"], limit=5000):
		out.append(("Life Note", n.name, n.person, "page"))
	if names["Event"]:
		for m in frappe.get_all("Life Meeting Link", filters={"space": space, "event": ("in", names["Event"]), "record_doctype": "Life Person", "removed": 0}, fields=["event", "record_name"], limit=5000):
			out.append(("Event", m.event, m.record_name, "meeting"))
	return out


def _line(counts: dict) -> str:
	parts = []
	for one, many in WORDS:
		n = counts.get(one, 0)
		if n:
			parts.append(f"{n} {one if n == 1 else many}")
	return " · ".join(parts)


def people_of(goal: str) -> list:
	"""The people and organisations of a goal, most involved first: [{name, title, kind, counts, line, total, pinned}]. A pinned person with nothing
	linked is listed too, with the line "pinned · nothing linked yet"."""
	doc = permissions.get_doc_checked("Life Goal", goal)
	records = _records_of_goal(doc.space, goal)
	seen, counts = set(), {}
	for dt, name, person, kind in _edges_of_records(doc.space, records):
		if (dt, name, person, kind) in seen:
			continue
		seen.add((dt, name, person, kind))
		counts.setdefault(person, {}).setdefault(kind, 0)
		counts[person][kind] += 1
	pinned = set(frappe.get_all("Life Link", filters={"space": doc.space, "from_doctype": "Life Goal", "from_name": goal, "to_doctype": "Life Person", "origin": "Owner", "what": PIN},
		pluck="to_name", limit=500))
	info = {p.name: p for p in frappe.get_all("Life Person", filters={"name": ("in", list(counts) + list(pinned) or [""])}, fields=["name", "full_name", "kind", "role", "organisation"], limit=5000)}
	rows = []
	for person in set(counts) | pinned:
		p = info.get(person)
		if not p:
			continue
		c = counts.get(person, {})
		total = sum(c.values())
		rows.append({"name": person, "title": p.full_name, "kind": p.kind or "Person", "counts": c, "total": total, "pinned": person in pinned,
			"line": _line(c) or _("pinned · nothing linked yet")})
	rows.sort(key=lambda r: (-r["total"], not r["pinned"], r["title"].lower()))
	return rows


def pin(goal: str, person: str) -> list:
	doc = permissions.get_doc_checked("Life Goal", goal, "write")
	who = permissions.get_doc_checked("Life Person", person)
	if who.space != doc.space:
		frappe.throw(_("Pin someone from the same space as the goal."), title=_("Cannot pin"))
	if not frappe.db.exists("Life Link", {"from_doctype": "Life Goal", "from_name": goal, "to_doctype": "Life Person", "to_name": person, "origin": "Owner", "what": PIN}):
		frappe.get_doc({"doctype": "Life Link", "space": doc.space, "from_doctype": "Life Goal", "from_name": goal, "to_doctype": "Life Person", "to_name": person,
			"origin": "Owner", "what": PIN, "link_text": who.full_name[:140]}).insert(ignore_permissions=True)  # system: the goal and the person were checked above
	return people_of(goal)


def unpin(goal: str, person: str) -> list:
	doc = permissions.get_doc_checked("Life Goal", goal, "write")
	frappe.db.delete("Life Link", {"space": doc.space, "from_doctype": "Life Goal", "from_name": goal, "to_doctype": "Life Person", "to_name": person, "origin": "Owner", "what": PIN})
	return people_of(goal)


def goals_of(person: str) -> list:
	"""A person's goals, worked out the same way: [{name, title, counts, line, total, pinned}], most involved first."""
	return _goals(permissions.get_doc_checked("Life Person", person))


def _goals(doc, check: bool = True) -> list:
	person, space = doc.name, doc.space
	hide = _hidden(space)
	found = {}  # (doctype, name) -> kind of record
	for dt in ("Life Task", "Life Note", "Life Inbox Item", "Event"):
		for r in frappe.get_all("Life Link", filters={"space": space, "from_doctype": dt, "to_doctype": "Life Person", "to_name": person, "origin": ("in", ("Brain", "Owner"))},
				fields=["from_name", "what"], limit=5000):
			if r.what != PIN:
				found[(dt, r.from_name)] = {"Life Task": "task", "Life Note": "page", "Life Inbox Item": "capture", "Event": "meeting"}[dt]
	for t in frappe.get_all("Life Task", filters={"space": space, "waiting_on_person": person}, pluck="name", limit=2000):
		found[("Life Task", t)] = "hand-off"
	for t in frappe.get_all("Life Task", filters={"space": space, "asked_by": person}, pluck="name", limit=2000):
		found.setdefault(("Life Task", t), "task")
	for n in frappe.get_all("Life Note", filters={"space": space, "person": person}, pluck="name", limit=2000):
		found[("Life Note", n)] = "page"
	for m in frappe.get_all("Life Meeting Link", filters={"space": space, "record_doctype": "Life Person", "record_name": person, "removed": 0}, pluck="event", limit=2000):
		found[("Event", m)] = "meeting"
	counts = {}

	def add(goal, kind):
		if goal:
			counts.setdefault(goal, {}).setdefault(kind, 0)
			counts[goal][kind] += 1
	pins = frappe.get_all("Life Link", filters={"space": space, "from_doctype": "Life Goal", "to_doctype": "Life Person", "to_name": person, "origin": "Owner", "what": PIN}, pluck="from_name", limit=500)
	for dt, ns in {d: [n for (x, n) in found if x == d] for d in RECORDS}.items():
		if not ns:
			continue
		if dt == "Event":
			for t in frappe.get_all("Life Task", filters={"event": ("in", ns), "is_archived": 0}, fields=["event", "goal"], limit=5000):
				add(t.goal, "meeting")
			for m in frappe.get_all("Life Meeting Link", filters={"event": ("in", ns), "record_doctype": "Life Goal", "removed": 0}, fields=["record_name"], limit=5000):
				add(m.record_name, "meeting")
			continue
		extra = {"is_sensitive": 0} if hide and dt != "Life Task" else {}
		for r in frappe.get_all(dt, filters={"name": ("in", ns), "is_archived": 0, **extra}, fields=["name", "goal"], limit=5000):
			kind = found[(dt, r.name)]
			if kind == "capture" and frappe.db.get_value("Life Inbox Item", r.name, "source_system") == "gmail":
				kind = "email"
			add(r.goal, kind)
	info = {g.name: g for g in frappe.get_all("Life Goal", filters={"name": ("in", list(counts) + list(pins) or [""]), "is_archived": 0}, fields=["name", "title", "outcome"], limit=1000)}
	rows = []
	for goal in set(counts) | set(pins):
		g = info.get(goal)
		if not g or (check and not frappe.has_permission("Life Goal", "read", goal)):
			continue
		c = counts.get(goal, {})
		rows.append({"name": goal, "title": g.title, "counts": c, "total": sum(c.values()), "pinned": goal in pins, "line": _line(c) or _("pinned")})
	rows.sort(key=lambda r: (-r["total"], r["title"].lower()))
	return rows


def clue_for(item) -> dict | None:
	"""A clue to which goal a capture belongs to (issue 173): the sender is a known person linked to exactly one open goal. {person, goal, title} or None. It is
	only a clue given to the Brain, never a rule: a person in two or more goals tells nothing, and the Brain never pins."""
	from lifeos.brain import asks
	from lifeos.library import subjects

	sender = item.get("sender") or ""
	if not item.get("space") or not sender:
		return None
	known = subjects.match_known(item.space, asks._address(sender) or "", sender)
	people = [n for dt, n in known if frappe.db.get_value("Life Person", n, "kind") != "Organisation"]
	if len(people) != 1:
		return None
	rows = _goals(frappe.get_doc("Life Person", people[0]), check=False)
	open_ = set(frappe.get_all("Life Goal", filters={"name": ("in", [r["name"] for r in rows] or [""]), "outcome": "In Progress", "is_archived": 0}, pluck="name", limit=1000))
	goals = [r for r in rows if r["name"] in open_]
	return {"person": people[0], "goal": goals[0]["name"], "title": goals[0]["title"]} if len(goals) == 1 else None
