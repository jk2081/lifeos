"""Library > Files (issue 24): every stored file once, with where it is used.

Issue 7 stores a file once per space and gives each record that uses it its own File row, all with one `file_url`.
This groups those rows by `file_url`: one line per file, the records that use it under "Used in", the earlier versions
of it, and, for a reusable asset (an input that jobs link, as in `lifeos.api.jobs.file_job`), how many jobs used it.
Access follows the records: a record the user may not open (a Vault document, or a sensitive item, while the Vault
is closed to an agent) is left out of "Used in", and a file with no record left is not listed."""
import builtins
import os
import re

import frappe
from frappe import _
from frappe.query_builder import Case
from frappe.query_builder import functions as fn
from frappe.utils import add_days, getdate, nowdate
from pypika.terms import ValueWrapper

from lifeos import permissions
from lifeos.api.sources import agent_users
from lifeos.api.utils import descendants, page

TYPES = {
	"documents": (".pdf", ".doc", ".docx", ".txt", ".md", ".rtf", ".odt", ".xls", ".xlsx", ".csv", ".numbers", ".pages", ".json", ".html"),
	"images": (".jpg", ".jpeg", ".png", ".webp", ".gif", ".bmp", ".tif", ".tiff", ".heic", ".svg"),
	"slides": (".ppt", ".pptx", ".key", ".odp", ".potx"),
	"audio": (".mp3", ".m4a", ".wav", ".ogg", ".aac", ".flac", ".opus", ".amr"),
}
TYPE_LETTER = {"documents": "D", "images": "I", "slides": "S", "audio": "A", "other": "F"}
# the records whose files are listed, with the pane prefix each opens under
USERS = {"Life Inbox Item": "source:", "Life Note": "note:", "Life Vault Document": "vault:", "Life Chat Log": "chat:"}
ITEM = "Life Inbox Item"
VAULT = "Life Vault Document"
# the text Life OS read out of a file, kept on the record the file belongs to (extracted_text) and, for a voice note, its transcript
TEXT_FIELDS = {ITEM: ("extracted_text", "transcript_md"), VAULT: ("extracted_text",)}
NOT_FILES = ("preview_image", "thumbnail")
DATES = ("week", "month", "year", "range")


def file_type(file_name: str) -> str:
	ext = os.path.splitext((file_name or "").lower())[1]
	return next((t for t, exts in TYPES.items() if ext in exts), "other")


def _records(space, urls):
	"""The File rows of the space that hold these stored copies, with the record each is attached to, and the earlier versions of
	those rows, as a list. Only the page being shown is read, so the cost does not grow with the files kept."""
	rows = []
	for dt in USERS:
		files = frappe.get_all("File", filters={"attached_to_doctype": dt, "is_folder": 0, "attached_to_field": ["not in", NOT_FILES], "file_url": ["in", builtins.list(urls)], "life_version_of": ["is", "not set"]},  # system: a File has no space; only files whose record the person can read (get_list below) are kept
			fields=["name", "file_name", "file_url", "file_size", "creation", "owner", "life_version_of", "attached_to_name"], order_by="creation asc")
		if not files:
			continue
		files += frappe.get_all("File", filters={"attached_to_doctype": dt, "is_folder": 0, "life_version_of": ["in", [f.name for f in files]]},  # system: earlier versions of the rows above
			fields=["name", "file_name", "file_url", "file_size", "creation", "owner", "life_version_of", "attached_to_name"], order_by="creation asc")
		meta = frappe.get_meta(dt)
		fields = ["name", "space", meta.title_field or "name"] + [f for f in ("area", "source_system", "intent", "external_id", "is_sensitive") if meta.has_field(f)]
		recs = {r.name: r for r in frappe.get_list(dt, filters={"name": ["in", builtins.list({f.attached_to_name for f in files})], "space": space}, fields=fields)}
		for f in files:
			rec = recs.get(f.attached_to_name)
			if rec and f.file_url:
				f.doctype, f.record = dt, rec
				f.title = rec.get(meta.title_field or "name")
				rows.append(f)
	return rows


def _visible(doctype, name) -> bool:
	return permissions.file_has_permission(frappe._dict(attached_to_doctype=doctype, attached_to_name=name))


def _jobs_by_asset(asset_items):
	"""{asset item: [the items whose jobs used it]} from the jobs' input tables."""
	if not asset_items:
		return {}
	out = {}
	ji = frappe.qb.DocType("Life Job Input")
	for asset, parent in frappe.qb.from_(ji).select(ji.asset, ji.parent).where((ji.parenttype == "Life Inbox Item") & ji.asset.isin(builtins.list(asset_items))).orderby(ji.idx).run():  # system: the items were read by the caller
		out.setdefault(asset, [])
		if parent not in out[asset] and parent != asset:
			out[asset].append(parent)
	return out


def _group(rows):
	"""One group per stored copy: its current rows, and the earlier versions of those rows."""
	current = [r for r in rows if not r.life_version_of]
	by_row = {r.name: r for r in current}
	groups = {}
	for r in current:
		groups.setdefault(r.file_url, {"rows": [], "earlier": {}})["rows"].append(r)
	for r in rows:
		parent = by_row.get(r.life_version_of)
		if parent is not None and r.file_url != parent.file_url:
			groups[parent.file_url]["earlier"].setdefault(r.file_url, r)
	return groups


def _build(space, rows):
	groups = _group(rows)
	assets = {r.attached_to_name for g in groups.values() for r in g["rows"] if r.doctype == ITEM}
	jobs = _jobs_by_asset(assets)
	titles = {n: t for n, t in frappe.get_list(ITEM, filters={"name": ["in", builtins.list({j for js in jobs.values() for j in js})]}, fields=["name", "title"], as_list=True)} if jobs else {}
	agents = set(agent_users())
	out = []
	for url, g in groups.items():
		used, areas, systems, owners = [], [], set(), set()
		for r in g["rows"]:
			if not _visible(r.doctype, r.attached_to_name):
				continue
			ref = USERS[r.doctype] + r.attached_to_name
			if all(u["ref"] != ref for u in used):
				used.append({"ref": ref, "doctype": r.doctype, "name": r.attached_to_name, "title": r.title or r.attached_to_name})
			areas.append(r.record.get("area") or "")
			owners.add(r.owner)
			if r.doctype == ITEM:
				systems.add((r.record.get("source_system") or "").lower())
		if not used:
			continue
		job_items = []
		for r in g["rows"]:
			if r.doctype == ITEM:
				job_items += [j for j in jobs.get(r.attached_to_name, []) if j not in job_items]
		job_items = [j for j in job_items if _visible(ITEM, j)]
		for j in job_items:
			ref = "source:" + j
			if all(u["ref"] != ref for u in used):
				used.append({"ref": ref, "doctype": ITEM, "name": j, "title": titles.get(j) or j, "job": True})
		top = max(g["rows"], key=lambda r: str(r.creation))
		versions = sorted([top, *g["earlier"].values()], key=lambda r: str(r.creation), reverse=True)
		kind = file_type(top.file_name)
		out.append({
			"key": url, "id": top.name, "name": top.file_name, "url": url, "size": top.file_size or 0, "type": kind, "letter": TYPE_LETTER[kind], "date": str(top.creation.date()),
			"_at": str(top.creation), "version_count": len(versions),
			"versions": [{"name": v.file_name, "url": v.file_url, "size": v.file_size or 0, "date": str(v.creation.date()), "current": v is top} for v in versions],
			"used_in": used, "reusable": bool(job_items), "jobs": len(job_items), "areas": [a for a in areas if a], "no_area": not any(areas),
			"systems": sorted(s for s in systems if s), "by_brain": bool(owners & agents), "by_me": bool(owners - agents),
		})
	return out


def _like(q):
	return "%" + q.replace("\\", "\\\\").replace("%", "\\%").replace("_", "\\_") + "%"


def _type_term(f, kind):
	name = fn.Lower(f.file_name)
	if kind == "other":
		terms = [name.like("%" + e) for exts in TYPES.values() for e in exts]
		term = terms[0]
		for t in terms[1:]:
			term = term | t
		return ~term
	terms = [name.like("%" + e) for e in TYPES[kind]]
	term = terms[0]
	for t in terms[1:]:
		term = term | t
	return term


def _range(date, start, end):
	"""The first and last day a date filter means (this week from Monday, this month, this year, or a range), as strings or None."""
	today = getdate(nowdate())
	if date == "week":
		return str(add_days(today, -today.weekday())), None
	if date == "month":
		return str(today.replace(day=1)), None
	if date == "year":
		return str(today.replace(month=1, day=1)), None
	if date == "range":
		try:
			return (str(getdate(start)) if start else None), (str(getdate(end)) if end else None)
		except Exception:
			frappe.throw(_("A date range needs real dates."), title=_("Unknown date"))
	return None, None


def _one_record_kind(dt, space, q, type, area_ids, source, agents, person, hidden):
	"""Every current file row of one kind of record in this space that passes the filters, as a query with the same columns for each kind
	(file_url, made, file_name, name_hit, has_area), or None when no row of this kind can."""
	if dt == VAULT and hidden:
		return None
	meta = frappe.get_meta(dt)
	if source not in (None, "me", "brain") and not (dt == ITEM):
		return None
	f, r = frappe.qb.DocType("File"), frappe.qb.DocType(dt)
	has_area = meta.has_field("area")
	area_col = fn.IfNull(r.area, "") if has_area else ValueWrapper("")
	name_hit = ValueWrapper(0)
	query = frappe.qb.from_(f).join(r).on(r.name == f.attached_to_name)  # system: a File has no space; the record's space and the agent rules below keep what the person may see
	where = [f.attached_to_doctype == dt, f.is_folder == 0, fn.IfNull(f.attached_to_field, "").notin(NOT_FILES), fn.IfNull(f.life_version_of, "") == "",
		fn.IfNull(f.file_url, "") != "", r.space == space]
	if hidden and dt in permissions.SENSITIVE_DOCTYPES and meta.has_field("is_sensitive"):
		where.append(fn.IfNull(r.is_sensitive, 0) == 0)
	if type:
		where.append(_type_term(f, type))
	if area_ids:
		if not has_area:
			return None
		where.append(r.area.isin(area_ids))
	if source == "me" and agents:
		where.append(f.owner.notin(agents))
	elif source == "brain":
		if not agents:
			return None
		where.append(f.owner.isin(agents))
	elif source not in (None, "me", "brain"):
		where.append(fn.Lower(fn.IfNull(r.source_system, "")) == source.lower())
	if person:
		ln = frappe.qb.DocType("Life Link")
		linked = r.name.isin(frappe.qb.from_(ln).select(ln.from_name).where((ln.from_doctype == dt) & (ln.to_doctype == "Life Person") & (ln.to_name == person) & (ln.space == space))) \
			| r.name.isin(frappe.qb.from_(ln).select(ln.to_name).where((ln.to_doctype == dt) & (ln.from_doctype == "Life Person") & (ln.from_name == person) & (ln.space == space)))
		where.append(linked | (r.holder == person) if dt == VAULT else linked)
	if q:
		pattern = _like(q)
		name_term = f.file_name.like(pattern)
		text_terms = [getattr(r, c).like(pattern) for c in TEXT_FIELDS.get(dt, ())]
		hit = name_term
		for t in text_terms:
			hit = hit | t
		where.append(hit)
		name_hit = Case().when(name_term, 1).else_(0)
	for w in where:
		query = query.where(w)
	return query.select(f.file_url, f.creation.as_("made"), name_hit.as_("name_hit"),
		(Case().when(area_col != "", 1).else_(0) if has_area else ValueWrapper(0)).as_("has_area"))


def _candidates(space, q, type, area_ids, no_area, source, person, date_from, date_to):
	"""The grouped query: one row per stored copy that passes the filters, newest first, names before contents. Everything is
	filtered in the database, so a page costs the same however many files are kept."""
	agents = builtins.list(agent_users())
	hidden = permissions.vault_hidden(space)
	parts = [_one_record_kind(dt, space, q, type, area_ids, source, agents, person, hidden) for dt in USERS]
	parts = [p for p in parts if p is not None]
	if not parts:
		return None
	union = parts[0]
	for p in parts[1:]:
		union = union.union_all(p)
	u = union.as_("u")
	grouped = frappe.qb.from_(u).select(u.file_url, fn.Max(u.made).as_("made"), fn.Max(u.name_hit).as_("name_hit")).groupby(u.file_url)
	if no_area:
		grouped = grouped.having(fn.Max(u.has_area) == 0)
	if date_from:
		grouped = grouped.having(fn.Max(u.made) >= date_from)
	if date_to:
		grouped = grouped.having(fn.Max(u.made) < str(add_days(getdate(date_to), 1)))
	return grouped


def _sources(space):
	"""The systems (gmail and so on) the files in this space came from."""
	f, r = frappe.qb.DocType("File"), frappe.qb.DocType(ITEM)
	q = (frappe.qb.from_(f).join(r).on(r.name == f.attached_to_name).select(r.source_system).distinct()  # system: a File has no space; the item's space limits it
		.where((f.attached_to_doctype == ITEM) & (r.space == space) & (f.is_folder == 0) & (fn.IfNull(r.source_system, "") != "")))
	if permissions.vault_hidden(space):
		q = q.where(fn.IfNull(r.is_sensitive, 0) == 0)
	return sorted({(s or "").lower() for (s,) in q.run()})


WORD = re.compile(r"\s+")


def _line(text, q):
	"""The first line of the text that holds q, cut to about 200 characters around it; None when no line does."""
	low = q.lower()
	for line in (text or "").splitlines():
		i = line.lower().find(low)
		if i < 0:
			continue
		line = WORD.sub(" ", line).strip()
		i = line.lower().find(low)
		if len(line) <= 200:
			return line
		start = max(i - 80, 0)
		return ("… " if start else "") + line[start:start + 200].strip() + (" …" if start + 200 < len(line) else "")
	return None


def _matches(rows, q):
	"""Add `match` (one line of the text that holds q, with where it was read) to each row. Only the records the person may see are read."""
	wanted = {}
	for r in rows:
		for u in r["used_in"]:
			if u["doctype"] in TEXT_FIELDS and not u.get("job"):
				wanted.setdefault(u["doctype"], set()).add(u["name"])
	texts = {}
	for dt, names in wanted.items():
		for rec in frappe.get_all(dt, filters={"name": ["in", builtins.list(names)]}, fields=["name", *TEXT_FIELDS[dt]]):  # system: the names came from the rows this person may see
			texts[(dt, rec.name)] = rec
	for r in rows:
		r["match"] = None
		for u in r["used_in"]:
			rec = texts.get((u["doctype"], u["name"]))
			if not rec:
				continue
			for field in TEXT_FIELDS[u["doctype"]]:
				line = _line(rec.get(field), q)
				if line:
					r["match"] = {"line": line, "from": _("Transcript") if field == "transcript_md" else _("Text read from the file")}
					break
			if r["match"]:
				break


@frappe.whitelist(methods=["GET"])
def list(space: str | None = None, q: str | None = None, type: str | None = None, area: str | None = None, source: str | None = None,
		person: str | None = None, date: str | None = None, date_from: str | None = None, date_to: str | None = None,
		start: int | None = 0, page_length: int | None = 50):
	"""Every file of a space once, newest first, with where it is used.
	q: a word in the file's name or in the text read from it (a transcript too); names come first. type: documents, images, slides, audio or other.
	area (with its parts, or "none"), person (a person or organisation linked to the file's record), source: me, brain (sent by an agent), or a system
	such as gmail. date: week, month, year (this one) or range (with date_from and date_to).
	Each row has: id, name, url, size, type, letter, date, version_count, versions (newest first, each with a url), used_in (ref, title, job),
	reusable and jobs (how many jobs used it), and match ({line, from}) for a search of contents. `total` is what the filters match; `sources` lists the systems files came from."""
	space = permissions.resolve_space(space)
	start, page_length = page(start, page_length)
	type = (type or "").strip().lower()
	if type and type not in (*TYPES, "other"):
		frappe.throw(_("type must be one of: {0}.").format(", ".join((*TYPES, "other"))), title=_("Unknown file type"))
	date = (date or "").strip().lower()
	if date and date not in DATES:
		frappe.throw(_("date must be one of: {0}.").format(", ".join(DATES)), title=_("Unknown date"))
	if person and not frappe.db.exists("Life Person", {"name": person, "space": space}):
		frappe.throw(_("That person is not in this space."), title=_("Unknown person"))
	d_from, d_to = _range(date, date_from, date_to)
	q = (q or "").strip()[:200]
	area_ids = [] if not area or area == "none" else descendants(space, area)
	grouped = _candidates(space, q, type, area_ids, area == "none", (source or "").strip() or None, person or None, d_from, d_to)
	out = {"space": space, "rows": [], "total": 0, "start": start, "page_length": page_length, "sources": _sources(space)}
	if grouped is None:
		return out
	g = grouped.as_("g")
	out["total"] = frappe.qb.from_(g).select(fn.Count("*")).run()[0][0]  # system: the rows are the ones the filters above allow
	page_rows = grouped.orderby("name_hit", order=frappe.qb.desc).orderby("made", order=frappe.qb.desc).orderby("file_url").limit(page_length).offset(start).run(as_dict=True)  # system: as above
	urls = [r.file_url for r in page_rows]
	if not urls:
		return out
	built = {r["key"]: r for r in _build(space, _records(space, urls))}
	rows = [built[u] for u in urls if u in built]
	if q:
		_matches(rows, q)
	for r in rows:
		for k in ("_at", "areas", "no_area", "systems", "by_me"):
			r.pop(k, None)
	out["rows"] = rows
	return out


PREVIEW = {"images": "image", "audio": "audio"}


@frappe.whitelist(methods=["GET"])
def get(file: str, space: str | None = None):
	"""One file for the Drawer: the row `list` gives (looked up by its `id`), how to preview it (`preview`: pdf, image, audio or other), a voice
	note's `transcript`, where it came from (`came_from`: one entry per record that holds it, with its ref, kind, system and sender) and what it is
	filed under (`areas`, `goals`, `people`, each with a title and a ref where one opens)."""
	space = permissions.resolve_space(space)
	url = frappe.db.get_value("File", file, "file_url")
	built = _build(space, _records(space, [url])) if url else []
	if not built:
		frappe.throw(_("That file was not found."), frappe.DoesNotExistError, title=_("No such file"))
	row = built[0]
	for k in ("_at", "areas", "no_area", "systems", "by_me"):
		row.pop(k, None)
	ext = os.path.splitext((row["name"] or "").lower())[1]
	row["preview"] = "pdf" if ext == ".pdf" else PREVIEW.get(row["type"], "other")
	records = [u for u in row["used_in"] if not u.get("job")]
	came, areas, goals, person_ids, transcript = [], {}, {}, set(), ""
	for u in records:
		meta = frappe.get_meta(u["doctype"])
		fields = ["name", *[x for x in ("source_type", "source_system", "sender", "received_on", "area", "goal", "holder", "transcript_md", "extracted_text") if meta.has_field(x)]]
		rec = frappe.get_list(u["doctype"], filters={"name": u["name"], "space": space}, fields=fields)
		if not rec:
			continue
		rec = rec[0]
		came.append({"ref": u["ref"], "kind": meta.name.replace("Life ", ""), "title": u["title"], "source_type": rec.get("source_type") or "",
			"system": rec.get("source_system") or "", "sender": rec.get("sender") or "", "date": str(rec.get("received_on") or "")[:10]})
		if rec.get("area"):
			areas[rec.area] = None
		if rec.get("goal"):
			goals[rec.goal] = None
		if rec.get("holder"):
			person_ids.add(rec.holder)
		if row["preview"] == "audio" and not transcript:
			transcript = rec.get("transcript_md") or rec.get("extracted_text") or ""
		person_ids.update(frappe.get_list("Life Link", filters={"space": space, "from_doctype": u["doctype"], "from_name": u["name"], "to_doctype": "Life Person"}, pluck="to_name"))
	row["came_from"] = came
	row["transcript"] = transcript
	row["areas"] = [{"name": n, "title": t} for n, t in frappe.get_list("Life Area", filters={"name": ["in", builtins.list(areas)]}, fields=["name", "area_name"], as_list=True)] if areas else []
	row["goals"] = [{"name": n, "title": t, "ref": "goal:" + n} for n, t in frappe.get_list("Life Goal", filters={"name": ["in", builtins.list(goals)]}, fields=["name", "title"], as_list=True)] if goals else []
	row["people"] = [{"name": n, "title": t, "ref": "person:" + n} for n, t in frappe.get_list("Life Person", filters={"name": ["in", builtins.list(person_ids)], "space": space}, fields=["name", "full_name"], as_list=True)] if person_ids else []
	return row
