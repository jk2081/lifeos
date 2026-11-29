"""The Brain's page lives on its subject (issue 172). A person, organisation, area or goal has one record, and what the Brain knows about it is its
`brief_md` (with `brief_sources`, the records it cites). A wiki `Life Note` about the same subject is joined to it and archived: it stays only as the
name an agent already knows, and `wiki.get_page` and `wiki.update_page` on that name read and write the subject. Plumbing only: finding the subject,
moving text and links, the dry run. What a page says is the Brain's judgment."""
import json

import frappe
from frappe import _
from frappe.utils import now_datetime, today

TYPES = ("Life Person", "Life Area", "Life Goal")
TITLE = {"Life Person": "full_name", "Life Area": "area_name", "Life Goal": "title"}


def _norm(value) -> str:
	return " ".join((value or "").split()).lower()


def subject_of(note) -> tuple[str, str] | None:
	"""(doctype, name) of the subject a live Wiki page is about: the person that points at it (`Life Person.wiki_page`), the page's own `person`, or an exact
	title match inside the space (a person or organisation, a part or area, a goal). Never a guess beyond that."""
	if note.get("merged_into"):
		return note.merged_into_doctype, note.merged_into
	by_page = frappe.db.get_value("Life Person", {"wiki_page": note.name, "space": note.space})
	if by_page:
		return "Life Person", by_page
	if note.get("person") and frappe.db.exists("Life Person", note.person):
		return "Life Person", note.person
	title = _norm(note.title)
	if not title:
		return None
	for p in frappe.get_all("Life Person", filters={"space": note.space}, fields=["name", "full_name", "aliases"], order_by="creation asc", limit=20000):  # system: the patch and the Brain read the whole space
		if title in [_norm(p.full_name), *[_norm(a) for a in (p.aliases or "").replace("\n", ",").split(",")]]:
			return "Life Person", p.name
	for dt, extra in (("Life Area", {"is_focus": 0}), ("Life Goal", {})):
		for r in frappe.get_all(dt, filters={"space": note.space, **extra}, fields=["name", TITLE[dt]], order_by="creation asc", limit=20000):  # system: as above
			if _norm(r[TITLE[dt]]) == title:
				return dt, r.name
	return None


def stored(doctype: str, name: str) -> dict:
	"""The subject's page: {md, sources, on}."""
	row = frappe.db.get_value(doctype, name, ["brief_md", "brief_sources", "brief_on"], as_dict=True) or {}
	return {"md": row.get("brief_md") or "", "sources": json.loads(row.get("brief_sources") or "[]"), "on": row.get("brief_on")}


def write(doctype: str, name: str, md: str, add_sources: list | None = None) -> None:
	"""Replace the subject's page text; sources the writer cites are added as chips (never removed)."""
	have = stored(doctype, name)["sources"]
	seen = {(s.get("doctype"), s.get("name")) for s in have}
	for d, n in add_sources or []:
		if (d, n) not in seen:
			have.append({"n": len(have) + 1, "doctype": d, "name": n, "kind": d.replace("Life ", ""), "title": frappe.db.get_value(d, n, "title") or n, "date": None, "url": None,
				"ref": {"Life Inbox Item": "source:", "Life Chat Log": "chat:"}.get(d, "") + n})
			seen.add((d, n))
	frappe.db.set_value(doctype, name, {"brief_md": md, "brief_sources": json.dumps(have), "brief_on": now_datetime()}, update_modified=False)


def _note_sources(note) -> list:
	out = []
	for r in note.get("sources") or []:
		title = frappe.db.get_value(r.source_doctype, r.source_name, "title") if r.source_doctype in ("Life Inbox Item", "Life Chat Log") else None
		out.append((r.source_doctype, r.source_name, title))
	return out


def join(note, subject: tuple[str, str] | None = None, apply: bool = True) -> dict | None:
	"""Join a wiki page to its subject: its text becomes the subject's page unless the subject already has a longer one, links that pointed at the page now
	point at the subject, and the page is archived. Returns what it did (or would do) or None when there is no subject."""
	subject = subject or subject_of(note)
	if not subject:
		return None
	dt, name = subject
	have = stored(dt, name)
	text = note.content_md or ""
	takes = len(text) > len(have["md"])
	moved = frappe.db.count("Life Link", {"to_doctype": "Life Note", "to_name": note.name})
	did = {"page": note.name, "title": note.title, "doctype": dt, "name": name, "takes_text": takes, "links_moved": moved}
	if not apply:
		return did
	if takes:
		write(dt, name, text, [(d, n) for d, n, _t in _note_sources(note)])
	else:
		write(dt, name, have["md"], [(d, n) for d, n, _t in _note_sources(note)])
		frappe.db.set_value(dt, name, "brief_on", have["on"], update_modified=False)
	_move_links(note, dt, name)
	frappe.db.set_value("Life Note", note.name, {"merged_into_doctype": dt, "merged_into": name}, update_modified=False)
	if dt == "Life Person" and not frappe.db.get_value("Life Person", name, "wiki_page"):
		frappe.db.set_value("Life Person", name, "wiki_page", note.name, update_modified=False)
	_archive(note.name, dt, name)
	return did


def _move_links(note, dt: str, name: str) -> None:
	for row in frappe.get_all("Life Link", filters={"to_doctype": "Life Note", "to_name": note.name}, fields=["name", "from_doctype", "from_name"]):  # system: the patch moves links of every space
		if frappe.db.exists("Life Link", {"from_doctype": row.from_doctype, "from_name": row.from_name, "to_doctype": dt, "to_name": name}):
			frappe.db.delete("Life Link", {"name": row.name})
		else:
			frappe.db.set_value("Life Link", row.name, {"to_doctype": dt, "to_name": name}, update_modified=False)


def _archive(note: str, dt: str, name: str) -> None:
	doc = frappe.get_doc("Life Note", note)
	doc.is_archived = 1
	doc.archived_on = today()
	doc.archive_reason = "Manual"
	doc.flags.ignore_permissions = True  # system: the page is archived because its text now lives on the subject, whoever asked
	doc.flags.keep_touched = True
	frappe.flags.lifeos_wiki_api = True
	try:
		doc.save()
	finally:
		frappe.flags.lifeos_wiki_api = False


def merge_all(apply: bool = False, space: str | None = None) -> dict:
	"""The patch: join every live wiki page that has a subject. Prints nothing itself; the caller shows `joined` and `unmatched`. A second run finds nothing to join."""
	filters = {"collection": "Wiki", "is_archived": 0, "is_rules": 0}
	if space:
		filters["space"] = space
	joined, unmatched = [], []
	for n in frappe.get_all("Life Note", filters=filters, pluck="name", order_by="creation asc", limit=100000):  # system: the patch reads every space
		note = frappe.get_doc("Life Note", n)
		subject = subject_of(note)
		if not subject:
			unmatched.append({"page": note.name, "title": note.title})
			continue
		joined.append(join(note, subject, apply=apply))
	return {"applied": bool(apply), "joined": joined, "unmatched": unmatched}


def alias_of(note) -> tuple[str, str] | None:
	"""The subject a joined page now lives on, or None for a page that still stands on its own."""
	if note.get("merged_into") and note.get("merged_into_doctype") in TYPES and frappe.db.exists(note.merged_into_doctype, note.merged_into):
		return note.merged_into_doctype, note.merged_into
	return None


def join_new(note, subject_hint: tuple[str, str] | None = None) -> bool:
	"""A page the Brain or an agent has just made: if it is about a subject, it lives there from the start."""
	if note.collection != "Wiki" or note.is_rules:
		return False
	return bool(join(note, subject_hint))
