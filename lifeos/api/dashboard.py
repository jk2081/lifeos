"""The Today dashboard (issue 123): four cards and two panels at the top of each Today view (Day, Week, Month, Year).

`get(view, date)` loads a whole view in one request; `list(kind, view, date)` is the list a count opens in the side pane. Every number here
is a door: the card carries `open`, the pane reference (`list:needs-you`, `goal:<name>`, ...) of what it counts. Plumbing only: numbers,
dates and counts. A sensitive item is counted and never named. Three modes (#135): Overview is the owner's real work (tasks, mail, people),
Goals the planning system (goals, the 12 Week Year, reviews, habits), Calendar the time. Goals is a mode only once a goal exists and never while
simple mode (#109) hides goals. A card is always a number, zero included; it never swaps for a sentence.
"""
import calendar as pycalendar

import frappe
from frappe import _
from frappe.query_builder import Field
from frappe.query_builder import functions as fn
from pypika.terms import Function
from frappe.utils import add_days, cint, flt, getdate, today

from lifeos import permissions
from lifeos.tasks import stars
from lifeos.api import brain as brain_api
from lifeos.api import goals as goals_api
from lifeos.api import rules as rules_api
from lifeos.api.utils import names_map
from lifeos.goals import areas, cycles, habits as habit_rules, readings, year_plan

VIEWS = ("day", "week", "month", "year")
LIST_KINDS = ("needs-you", "waiting", "waiting-overdue", "waiting-due", "rules", "filed-alone", "came-in", "done-day", "done-week", "done-month", "done-year", "active", "active-with", "score",
	"habits", "week-work", "cycle", "goals-due", "key-dates", "plate", "top-three", "goal-work", "waiting-on-me", "still-due")
OPEN = ("Open", "Doing", "Waiting")
MINE = ("Open", "Doing")  # the owner's own work: a task waiting on someone else is on the Waiting list
PANEL_ROWS = 6
ASKED_AMBER_DAYS = 3  # a request to the owner turns amber after this many days
LIST_MAX = 100


class MONTH(Function):
	def __init__(self, term, alias=None):
		super().__init__("MONTH", term, alias=alias)


SHORT = ["Jan", "Feb", "Mar", "Apr", "May", "Jun", "Jul", "Aug", "Sep", "Oct", "Nov", "Dec"]
LONG = ["January", "February", "March", "April", "May", "June", "July", "August", "September", "October", "November", "December"]


def _people_only(space):
	permissions.require_login()
	if permissions.is_agent():
		frappe.throw(_("The dashboard is for people."), frappe.PermissionError, title=_("People only"))
	return permissions.resolve_space(space)


# ---- the period a view covers ----
def bounds(view, on):
	"""First and last day of the period of `view` that holds `on`: the day, the week (Monday, or Sunday by Settings), the month, the year."""
	on = getdate(on)
	if view == "day":
		return on, on
	if view == "week":
		first = add_days(on, -on.weekday())
		if frappe.db.get_single_value("Life Settings", "week_starts_on") == "Sunday":
			first = add_days(on, -((on.weekday() + 1) % 7))
		return first, add_days(first, 6)
	if view == "month":
		return on.replace(day=1), on.replace(day=pycalendar.monthrange(on.year, on.month)[1])
	return on.replace(month=1, day=1), on.replace(month=12, day=31)


def _before(view, start):
	"""The same period one step earlier."""
	if view == "year":
		return bounds("year", start.replace(year=start.year - 1))
	if view == "month":
		return bounds("month", add_days(start, -1))
	return bounds(view, add_days(start, -(1 if view == "day" else 7)))


def _dt_range(start, end):
	return f"{start} 00:00:00", f"{add_days(end, 1)} 00:00:00"


# ---- numbers ----
def needs_you(space):
	"""Pending proposals of captures the user reads: how many and how old the oldest is."""
	i, p = frappe.qb.DocType("Life Inbox Item"), frappe.qb.DocType("Life Proposal")
	guard = brain_api.sees(space, i)
	q = (frappe.qb.get_query("Life Proposal", fields=[fn.Count("*"), fn.Min(i.received_on)], ignore_permissions=False).join(i).on(i.name == p.inbox_item)
		.where((p.status == "Pending") & (i.space == space) & (i.is_archived == 0)))
	if guard is not None:
		q = q.where(guard)
	n, oldest = q.run()[0]
	age = (getdate(today()) - getdate(oldest)).days if oldest else None
	return {"n": int(n or 0) + waiting(space)["looks_done"], "oldest_days": age}  # a reply that seems to answer a waiting task is one more decision


def waiting(space):
	"""The waiting pile: how many, how many are late (past their check-by date, not already settled by a reply), how many are due today or past it,
	and how many "look done" (a reply seems to have answered them; the owner confirms)."""
	t = frappe.qb.DocType("Life Task")
	now = getdate(today())
	case = frappe.query_builder.Case
	looks = fn.IfNull(t.looks_done_item, "") != ""
	row = (frappe.qb.get_query("Life Task", fields=[fn.Count("*"), fn.Sum(case().when((t.check_by < now) & ~looks, 1).else_(0)),
		fn.Sum(case().when(t.check_by <= now, 1).else_(0)), fn.Sum(case().when(looks, 1).else_(0))], ignore_permissions=False)
		.where((t.space == space) & (t.status == "Waiting") & (t.is_archived == 0))).run()[0]
	return {"n": int(row[0] or 0), "past": int(row[1] or 0), "due": int(row[2] or 0), "looks_done": int(row[3] or 0)}


def filed_alone(space, start, end):
	"""What the Brain did with the captures of a period: `came_in`, `filed` on its own, `waiting` for the owner, `decided` by the owner, `dropped`
	and `pct`, the share filed alone of those the Brain has finished with. An item the owner changed does not count as filed alone."""
	i = frappe.qb.DocType("Life Inbox Item")
	lo, hi = _dt_range(start, end)
	where = [i.space == space, i.is_archived == 0, i.received_on >= lo, i.received_on < hi]
	if (g := brain_api.sees(space, i)) is not None:
		where.append(g)
	inner = brain_api.captures([brain_api.outcome_term(i).as_("o")], where).as_("t")
	got = dict(frappe.qb.from_(inner).select(Field("o"), fn.Count("*")).groupby(Field("o")).run())  # system: wrapped query, permissions applied inside
	n = {k: int(got.get(k, 0)) for k in ("filed", "decided", "waiting", "dropped", "failed", "working")}
	done = n["filed"] + n["decided"] + n["waiting"] + n["dropped"]
	return {**n, "came_in": sum(n.values()), "pct": round(100.0 * n["filed"] / done) if done else None}


def filed_by_month(space, year):
	"""The share filed alone for each month of a year, in one query: {month: pct}."""
	i = frappe.qb.DocType("Life Inbox Item")
	lo, hi = _dt_range(getdate(f"{year}-01-01"), getdate(f"{year}-12-31"))
	where = [i.space == space, i.is_archived == 0, i.received_on >= lo, i.received_on < hi]
	if (g := brain_api.sees(space, i)) is not None:
		where.append(g)
	inner = brain_api.captures([brain_api.outcome_term(i).as_("o"), MONTH(i.received_on).as_("m")], where).as_("t")
	by = {}
	for o, m, c in frappe.qb.from_(inner).select(Field("o"), Field("m"), fn.Count("*")).groupby(Field("o"), Field("m")).run():  # system: wrapped query, permissions applied inside
		if o in ("filed", "decided", "waiting", "dropped"):
			row = by.setdefault(int(m), [0, 0])
			row[1] += c
			row[0] += c if o == "filed" else 0
	return {m: round(100.0 * a / b) for m, (a, b) in by.items() if b}


def rules_learned(space, start, end):
	lo, hi = _dt_range(start, end)
	return frappe.get_list("Life Rule", filters={"space": space, "made_by": ("in", ("Brain", "Owner")), "learned_from": ("is", "set"), "creation": ("between", [lo, hi])},
		pluck="name", limit=LIST_MAX, order_by="creation desc")


def to_waiting(space, start, end):
	"""Tasks the Brain made from captures of the period that went to the waiting pile."""
	lo, hi = _dt_range(start, end)
	t = frappe.qb.DocType("Life Task")
	q = frappe.qb.get_query("Life Task", fields=[fn.Count("*")], ignore_permissions=False).where((t.space == space) & (fn.IfNull(t.inbox_item, "") != "")
		& (fn.IfNull(t.waiting_on, "") != "") & (t.creation >= lo) & (t.creation < hi))
	return int(q.run()[0][0] or 0)


def tasks_done(space, start, end):
	t = frappe.qb.DocType("Life Task")
	q = frappe.qb.get_query("Life Task", fields=[fn.Count("*")], ignore_permissions=False).where((t.space == space) & (t.status == "Done") & (t.completed_on >= start) & (t.completed_on <= end))
	return int(q.run()[0][0] or 0)


# What "most active" counts: the records the owner would recognise, once each. Never the Brain's own bookkeeping (sender sightings, proposals, actions, view states).
ACTIVE_DOCTYPES = ("Life Inbox Item", "Life Task", "Event", "Life Note", "Life Chat Log")
CAPTURE_WORD = {"Email": "email", "Email Digest": "email", "Voice Note": "voice note", "Journal Photo": "photo", "Upload": "upload", "Chat": "chat message", "Message": "message", "Web": "web clip",
	"Phone": "phone note"}
ACTIVE_GROUPS = ("emails", "captures", "tasks", "meetings", "notes", "chats")


def _active_group(doctype, word):
	return {"Life Task": "tasks", "Event": "meetings", "Life Note": "notes", "Life Chat Log": "chats"}.get(doctype) or ("emails" if word == "email" else "captures")


def _active_labels():
	return {"emails": _("Emails"), "captures": _("Captures"), "tasks": _("Tasks"), "meetings": _("Meetings"), "notes": _("Notes and pages"), "chats": _("Chats")}


def _active_records(space, start, end):
	"""{person: {(doctype, name): record}}: the records linked to each person or company in the period, of the kinds the owner knows, each once. A company also has the records of
	its people. A record the owner cannot see, or has archived, is not here."""
	lo, hi = _dt_range(start, end)
	link = frappe.qb.DocType("Life Link")
	rows = (frappe.qb.get_query("Life Link", fields=[link.to_name, link.from_doctype, link.from_name], ignore_permissions=False)
		.where((link.space == space) & (link.to_doctype == "Life Person") & (link.from_doctype.isin(ACTIVE_DOCTYPES)) & (link.creation >= lo) & (link.creation < hi)).limit(5000).run())
	if not rows:
		return {}
	per = {}
	for person, doctype, name in rows:
		per.setdefault(person, set()).add((doctype, name))
	members = frappe.get_list("Life Person", filters={"space": space, "organisation": ("is", "set")}, fields=["name", "organisation"], as_list=True, limit=0)
	for member, org in members:
		if member in per:
			per.setdefault(org, set()).update(per[member])
	known = _active_known(set().union(*per.values()))
	return {p: {k: known[k] for k in keys if k in known} for p, keys in per.items()}


def _active_known(keys):
	"""{(doctype, name): record} for the keys that exist, are visible and are not archived; each record has its group, word, title, when and the ref that opens it."""
	by = {}
	for doctype, name in keys:
		by.setdefault(doctype, []).append(name)
	out = {}
	names = lambda dt: {"name": ("in", by.get(dt) or [""])}  # noqa: E731
	if by.get("Life Inbox Item"):
		for r in frappe.get_list("Life Inbox Item", filters={**names("Life Inbox Item"), "is_archived": 0}, fields=["name", "title", "source_type", "received_on", "is_sensitive"], limit=0):
			word = CAPTURE_WORD.get(r.source_type) or "capture"
			out[("Life Inbox Item", r.name)] = {"group": _active_group("Life Inbox Item", word), "word": word, "title": _masked(r.title, r.is_sensitive), "when": str(r.received_on), "ref": f"inbox:{r.name}"}
	if by.get("Life Task"):
		for r in frappe.get_list("Life Task", filters=names("Life Task"), fields=["name", "title", "creation", "status"], limit=0):
			out[("Life Task", r.name)] = {"group": "tasks", "word": "task", "title": r.title, "when": str(r.creation), "ref": f"task:{r.name}", "done": r.status == "Done"}
	if by.get("Event"):
		for r in frappe.get_list("Event", filters=names("Event"), fields=["name", "subject", "starts_on"], limit=0):
			out[("Event", r.name)] = {"group": "meetings", "word": "meeting", "title": r.subject, "when": str(r.starts_on), "ref": f"event:{r.name}"}
	if by.get("Life Note"):
		for r in frappe.get_list("Life Note", filters={**names("Life Note"), "is_archived": 0}, fields=["name", "title", "creation", "is_sensitive"], limit=0):
			out[("Life Note", r.name)] = {"group": "notes", "word": "note", "title": _masked(r.title, r.is_sensitive), "when": str(r.creation), "ref": f"note:{r.name}"}
	if by.get("Life Chat Log"):
		for r in frappe.get_list("Life Chat Log", filters={**names("Life Chat Log"), "is_archived": 0}, fields=["name", "title", "date", "is_sensitive"], limit=0):
			out[("Life Chat Log", r.name)] = {"group": "chats", "word": "chat", "title": _masked(r.title, r.is_sensitive), "when": str(r.date), "ref": f"chat:{r.name}"}
	return out


def most_active(space, start, end, limit=5):
	"""The people and companies with the most records in the period, each with what happened ("1 email · 1 task · 2 meetings"): distinct emails, captures, tasks, meetings, notes and
	chats linked to them (a company's include its people's), each counted once. Largest first; a person with nothing to count is left out."""
	per = _active_records(space, start, end)
	counted = {p: recs for p, recs in per.items() if recs}
	top = sorted(counted.items(), key=lambda kv: (-len(kv[1]), kv[0]))[:limit]
	names = names_map("Life Person", [p for p, _r in top], "full_name")
	out = []
	for p, recs in top:
		words = {}
		for rec in recs.values():
			words[rec["word"]] = words.get(rec["word"], 0) + 1
		what = " · ".join(f"{n} {w if n == 1 else w + 's'}" for w, n in sorted(words.items(), key=lambda kv: (-kv[1], kv[0])))
		out.append({"person": p, "title": names.get(p) or p, "n": len(recs), "what": what})
	return out


def habits_today(space, on):
	"""The habits with whether each is done on `on`; empty when there are none."""
	month = habit_rules.habits_month(space, on.year, on.month)
	return [{"habit": h["habit"], "title": h["title"], "done": on.day in h["done_days"]} for h in month["habits"] if not h["removed"]]


# ---- the cycle: scores, goals ----
def active_cycle(space):
	return frappe.db.get_value("Life Cycle", {"space": space, "status": "Active"}, ["name", "title", "start_date", "end_date"], as_dict=True)


def cycle_weeks(cycle):
	"""[(week number, monday, score)] for each week of the cycle up to this week."""
	actions, ticks = cycles._actions(cycle.name), cycles._ticks(cycle.name)
	upto = cycles.week_of(cycle)
	out = []
	for w in range(1, min(upto, cycles.WEEKS) + 1):
		s = cycles.week_score(cycle, w, actions, ticks)
		out.append({"week": w, "start": str(cycles.week_dates(cycle, w)[0]), "score": s["percent"] if s["planned"] else None, "done": s["done"], "planned": s["planned"]})
	return out


def _shown(rows, space):
	"""The goals left when those of an area that is off are taken out (the Year lanes leave them out too)."""
	hidden = set(areas.off(space))
	return [r for r in rows if r.get("area") not in hidden]


def goal_rows(space, now, limit=60):
	"""Each active goal as a bar: percent, and `behind` when it is behind its time and its date is close."""
	filters = {"space": space, "is_archived": 0, "is_someday": 0, "outcome": "In Progress"}
	rows = frappe.get_list("Life Goal", filters=filters, fields=["name", "title", "area", "horizon", "cycle", "target_date", "creation", "measure_kind", "start_value", "target_value",
		"current_value", "current_on", "unit", "measure"], order_by="sort_order asc, creation asc", limit=limit)
	rows = _shown(rows, space)
	counts = goals_api.task_counts([r.name for r in rows])
	cyc = {c.name: c for c in frappe.get_list("Life Cycle", filters={"space": space}, fields=["name", "start_date", "end_date", "status"], limit=200)}
	ticks_of = {}
	for r in rows:
		cycle = cyc.get(r.cycle) if r.horizon == "12 weeks" else None
		done, n = counts.get(r.name, (0, 0))
		percent = None
		if cycle:
			if cycle.name not in ticks_of:
				ticks_of[cycle.name] = (cycles._actions(cycle.name), cycles._ticks(cycle.name))
			actions, ticks = ticks_of[cycle.name]
			percent = cycles.goal_percent(cycle, [a for a in actions if a.goal == r.name], ticks)
		elif r.measure_kind == "Number" and r.target_value is not None:
			percent = readings.summary(r).get("percent")
		elif n:
			percent = round(100.0 * done / n, 1)
		first = getdate(cycle.start_date) if cycle else getdate(r.creation)
		last = getdate(cycle.end_date) if cycle else (getdate(r.target_date) if r.target_date else None)
		r["percent"] = None if percent is None else round(flt(percent))
		r["days_left"] = (last - now).days if last else None
		expected = 100.0 * (now - first).days / max((last - first).days, 1) if last and last > first else None
		r["behind"] = bool(percent is not None and expected is not None and r["days_left"] is not None and r["days_left"] <= 21 and flt(percent) < expected - 10)
		r["date"] = str(last) if last else None
	return rows


# ---- cards and panels ----
def card(key, label, value=None, sub=None, open=None, tone=None, parts=None, **extra):
	"""One card. `value` is the number as shown, 0 when there is nothing to count (a card never shows a sentence instead); `open` the pane
	reference it leads to. `parts` are extra doors inside the card: [{text, open, tone}]."""
	return {"key": key, "label": label, "value": 0 if value is None else value, "sub": sub, "open": open, "tone": tone, "parts": parts or [], **extra}


def row(title, sub=None, ref=None, **extra):
	return {"title": title, "sub": sub, "ref": ref, **extra}


def panel(key, title, rows, more=None, kind="rows", **extra):
	return {"key": key, "title": title, "rows": rows, "more": more, "kind": kind, **extra}


def _more(rows, open, limit=PANEL_ROWS):
	return len(rows) > limit and {"n": len(rows) - limit, "open": open}


def needs_card(space):
	n = needs_you(space)
	return card("needs", _("Needs you"), n["n"], _("oldest {0} d").format(n["oldest_days"]) if n["oldest_days"] else None, "list:needs-you" if n["n"] else None)


def waiting_card(space, label=None):
	w = waiting(space)
	parts = []
	if w["past"]:
		parts.append({"text": _("{0} late").format(w["past"]), "open": "list:waiting-overdue", "tone": "warn"})
	if w["looks_done"]:
		parts.append({"text": _("{0} looks done").format(w["looks_done"]), "open": "list:waiting", "tone": "ok"})
	return card("waiting", label or _("I'm waiting on"), w["n"], None if parts else (_("on someone else") if w["n"] else None), "list:waiting" if w["n"] else None, parts=parts)


def filed_card(space, view, start, end):
	"""Brain filed alone: this period's share, compared with the month before (Week and Month) or as a trend through the year (Year)."""
	f = filed_alone(space, start, end)
	if view == "year":
		by = filed_by_month(space, start.year)
		months = sorted(by)
		trend = f"{by[months[0]]}% → {by[months[-1]]}%, {SHORT[months[0] - 1]} to {SHORT[months[-1] - 1]}" if len(months) > 1 else None
		return card("filed", _("Brain filed alone"), None if f["pct"] is None else f"{f['pct']}%", trend or (_("filed alone") if f["pct"] is not None else None),
			"list:filed-alone" if f["filed"] else None)
	prev = filed_alone(space, *(bounds("month", add_days(start.replace(day=1), -1)) if view in ("week", "month") else _before(view, start)))
	sub = _("{0} of {1} done").format(f["filed"], f["came_in"] - f["working"] - f["failed"]) if f["pct"] is not None else None
	if f["pct"] is not None and prev["pct"] is not None:
		last = add_days(start.replace(day=1), -1) if view in ("week", "month") else None
		word = _("up from") if f["pct"] > prev["pct"] else _("down from") if f["pct"] < prev["pct"] else _("same as")
		sub = f"{word} {prev['pct']}% in {SHORT[last.month - 1] if last else _('the period before')}"
	return card("filed", _("Brain filed alone"), None if f["pct"] is None else f"{f['pct']}%", sub, "list:filed-alone" if f["filed"] else None)


def open_tasks(space, fields, due_from=None, due_to=None):
	"""The owner's own open tasks (not those waiting on someone else) with a due date from `due_from` to `due_to`, either end open."""
	t = frappe.qb.DocType("Life Task")
	q = frappe.qb.get_query("Life Task", fields=[getattr(t, f) if isinstance(f, str) else f for f in fields], ignore_permissions=False).where(
		(t.space == space) & t.status.isin(MINE) & (t.is_archived == 0) & t.due_date.isnotnull())
	if due_from is not None:
		q = q.where(t.due_date >= due_from)
	if due_to is not None:
		q = q.where(t.due_date <= due_to)
	return q


def count_open(space, due_from=None, due_to=None):
	return int(open_tasks(space, [fn.Count("*")], due_from, due_to).run()[0][0] or 0)


def _first_name(name):
	return (name or "").split(" (")[0]


def asked_of_me(space):
	"""The owner's open tasks that someone asked him for: [{name, title, asked_by, who, days}], the longest-waiting first."""
	rows = frappe.get_list("Life Task", filters={"space": space, "status": ("in", MINE), "is_archived": 0, "asked_by": ("is", "set")},
		fields=["name", "title", "asked_by", "asked_on", "creation"], limit=LIST_MAX * 5)
	names = names_map("Life Person", [r.asked_by for r in rows], "full_name")
	now = getdate(today())
	out = [{"name": r.name, "title": r.title, "asked_by": r.asked_by, "who": names.get(r.asked_by) or _("Someone"), "days": max((now - getdate(r.asked_on or r.creation)).days, 0),
		"on": str(getdate(r.asked_on or r.creation))} for r in rows]
	return sorted(out, key=lambda r: (r["on"], r["name"]))


def asked_card(space):
	"""Waiting on me: open tasks someone asked the owner for; the oldest one, amber after three days."""
	rows = asked_of_me(space)
	sub = _("oldest {0} days · {1}").format(rows[0]["days"], _first_name(rows[0]["who"]).split(" ")[0]) if rows else None
	return card("asked", _("People waiting on me"), len(rows), sub, "list:waiting-on-me" if rows else None, tone="warn" if rows and rows[0]["days"] > ASKED_AMBER_DAYS else None)


def waiting_on_others_card(space):
	w = waiting(space)
	sub = _("{0} to check today").format(w["due"]) if w["due"] else (_("on someone else") if w["n"] else None)
	return card("waiting", _("I'm waiting on"), w["n"], sub, ("list:waiting-due" if w["due"] else "list:waiting") if w["n"] else None, tone="warn" if w["due"] else None)


def plate_rows(space, on, limit=LIST_MAX):
	"""Your plate: open tasks due `on` or overdue. Starred first, then what someone waits on you for (the longest first), then a top-three task, then overdue before the rest, then in the order they were made."""
	rows = open_tasks(space, ["name", "title", "due_date", "area", "is_top_three", "creation", "asked_by", "asked_on"], None, on).run()
	starred = stars.starred([r[0] for r in rows])
	askers = names_map("Life Person", [r[6] for r in rows if r[6]], "full_name")
	now = getdate(today())
	rows = sorted(rows, key=lambda r: (r[0] not in starred, not r[6], str(getdate(r[7] or r[5])) if r[6] else "", not r[4], getdate(r[2]), r[5]))[:limit]
	names = names_map("Life Area", [r[3] for r in rows if r[3]], "area_name")
	out = []
	for name, title, due, area, top, created, asked_by, asked_on in rows:
		late = getdate(due) < getdate(on)
		sub = " · ".join(x for x in (_short(due) if late else None, names.get(area)) if x)
		mark = None
		if asked_by:
			days = max((now - getdate(asked_on or created)).days, 0)
			mark = _("for {0} · {1}").format(askers.get(asked_by) or _("someone"), _("1 day") if days == 1 else _("{0} days").format(days))
		out.append(row(title, sub or None, f"task:{name}", tone="warn" if late else None, accent=bool(top), task=name, checkable=True, starred=name in starred, mark=mark))
	return out


def check_rows(space, on):
	"""The end of the plate: a waiting task whose check-by is today or past, as a check row ("Check on Prerna: ..."), and a starred waiting task every day, as a quiet row."""
	rows = frappe.get_list("Life Task", filters={"space": space, "status": "Waiting", "is_archived": 0},
		fields=["name", "title", "waiting_on", "check_by", "handed_off_on", "creation"], order_by="check_by asc, creation asc", limit=300)
	starred = stars.starred([r.name for r in rows])
	out, quiet = [], []
	for r in rows:
		asked = _short(r.handed_off_on or r.creation)
		who = _first_name(r.waiting_on) or _("someone")
		if r.check_by and getdate(r.check_by) <= getdate(on):
			out.append(row(_("Check on {0}: {1}").format(who, r.title), _("You asked on {0} · they said by {1}").format(asked, _short(r.check_by)),
				f"task:{r.name}", kind="check", task=r.name, starred=r.name in starred))
		elif r.name in starred:
			quiet.append(row(_("Waiting on {0}: {1}").format(who, r.title), _("asked {0}").format(asked), f"task:{r.name}", kind="waiting", task=r.name, starred=True))
	return out + quiet


def done_card(space, view, start, end):
	"""Done in the period; under it what is still due (Week, Month), yesterday's count (Day) or a word (Year)."""
	n = tasks_done(space, start, end)
	if view == "day":
		last = tasks_done(space, *_before("day", start))
		sub = _("{0} yesterday").format(last)
	elif view == "year":
		sub = _("tasks")
	else:
		still = count_open(space, None, end)
		sub = (_("{0} still due") if view == "week" else _("{0} still open")).format(still)
	label = {"week": _("Done this week"), "month": _("Done this month"), "year": _("Done this year"), "day": _("Done today")}[view]
	return card("done", label, n, sub, f"list:done-{view}" if n else "list:still-due")  # always opens something: the done list, or the ones still due


def active_panel(space, view, start, end):
	people = most_active(space, start, end, 6)
	title = {"week": _("Most active this week"), "month": _("Most active this month"), "year": _("Most active this year")}[view]
	return panel("active", title, [row(p["title"], p["what"], f"list:active-with:{p['person']}") for p in people])


def habits_card(space, on):
	habits = habits_today(space, on)
	done = sum(1 for h in habits if h["done"])
	return card("habits", _("Habits"), f"{done} of {len(habits)}" if habits else None, _("done today") if habits else _("none yet"), "list:habits" if habits else None)


def brain_line(space, start, end):
	f = filed_alone(space, start, end)
	n_rules = len(rules_learned(space, start, end))
	parts = [{"text": _("{0} came in").format(f["came_in"]), "open": "list:came-in"}, {"text": _("{0} filed alone").format(f["filed"]), "open": "list:filed-alone"},
		{"text": _("{0} to waiting").format(to_waiting(space, start, end)), "open": "list:waiting"}, {"text": _("{0} to you").format(f["waiting"]), "open": "list:needs-you"},
		{"text": _("{0} rules learned").format(n_rules), "open": "list:rules"}]
	return {"parts": parts, "numbers": {"came_in": f["came_in"], "filed": f["filed"], "to_waiting": to_waiting(space, start, end), "to_you": f["waiting"], "rules": n_rules}}


def _goal_sub(percent, date):
	"""One way to write a goal's progress and date: "0% · by 1 Dec 2027", "by 31 Dec 2027", or just "40%"."""
	by = _("by {0}").format(_full(date)) if date else None
	if percent is None:
		return by
	return f"{percent}% · {by}" if by else f"{percent}%"


def goals_panel(space, now, title=None):
	"""Goals by area: one group for each top-level area (in the Goals page's order), each row with its path below the top area."""
	rows = goal_rows(space, now)
	tree = frappe.get_list("Life Area", filters={"space": space}, fields=["name", "area_name", "parent_area", "sort_order"], order_by="sort_order asc, area_name asc", limit=5000)
	info = {a.name: a for a in tree}
	order = {a.name: i for i, a in enumerate(a for a in tree if not a.parent_area)}

	def chain(area):  # the area's names from the top down
		out = []
		while area in info and len(out) < 20:
			out.append(info[area])
			area = info[area].parent_area
		return out[::-1]

	also = goals_api._also_in_of(rows)
	by = {}
	for r in rows:
		names = chain(r.area)
		top = names[0].name if names else None
		path = " › ".join(a.area_name for a in names[1:])
		others = [info[o].area_name for o in also.get(r.name, []) if o in info and o != r.area]
		by.setdefault(top, []).append((path, row(r.title, _goal_sub(r.percent, r.date), f"goal:{r.name}", percent=r.percent, tone="warn" if r.behind else None,
			path=path or None, also_in=(_("also in {0}").format(", ".join(others)) if others else None))))
	groups = [{"area": info[t].area_name if t else _("No area"), "rows": [x[1] for x in sorted(rs, key=lambda x: x[0].lower())]}
		for t, rs in sorted(by.items(), key=lambda kv: (kv[0] is None, order.get(kv[0], 9999)))]
	return panel("goals", title or _("Goals by area"), [], groups=groups, kind="goals")


def _full(d):
	d = getdate(d)
	return f"{d.day} {SHORT[d.month - 1]} {d.year}"


def _short(d):
	d = getdate(d)
	return f"{d.day} {SHORT[d.month - 1]}"


def needs_panel(space):
	"""Day: what waits for the owner's decision, the rows the Needs you card counts."""
	rows = _l_needs(space)["rows"]
	return panel("needs", _("Needs you"), rows[:PANEL_ROWS], more=_more(rows, "list:needs-you"))


def waiting_panel(space):
	"""Week and Month: the Waiting list's first rows (the list itself is `list:waiting`)."""
	rows = _l_waiting(space, "all")["rows"]
	shown = [row(f"{r['who']} · {r['title']}", _("late") if r.get("late") and r.get("group") != "looks_done" else (_short(r["check_by"]) if r.get("check_by") else None), r["ref"],
		tone="warn" if r.get("late") and r.get("group") != "looks_done" else None) for r in rows[:PANEL_ROWS]]
	return panel("waiting", _("I'm waiting on"), shown, more=_more(rows, "list:waiting"))


def goals_due_panel(space, start, end):
	"""Month: the goals whose date falls in the month."""
	rows = _l_goals_due(space, start, end)["rows"]
	return panel("goals-due", _("Goals due"), rows[:PANEL_ROWS], more=_more(rows, "list:goals-due"))


def top_rows(space):
	return frappe.get_list("Life Task", filters={"space": space, "is_top_three": 1, "is_archived": 0}, fields=["name", "title", "status"], order_by="creation asc", limit=3)


def top_card(space):
	top = top_rows(space)
	done = sum(1 for r in top if r.status == "Done")
	return card("top", _("Top three"), f"{done} of 3" if top else None, _("done this week") if top else _("not set"), "list:top-three" if top else None)


def goal_work(space, start, end):
	"""Tasks planned under a goal with a date in the period, open or done."""
	return frappe.get_list("Life Task", filters={"space": space, "is_archived": 0, "goal": ("is", "set"), "status": ("in", (*OPEN, "Done")), "due_date": ("between", [start, end])},
		fields=["name", "title", "status", "due_date"], order_by="due_date asc", limit=LIST_MAX)


def week_score_card(space, start, label):
	cycle = active_cycle(space)
	target = cint(frappe.db.get_single_value("Life Settings", "score_target")) or 85
	score = prev = None
	if cycle:
		wk = cycles.week_of(cycle, start)
		if 1 <= wk <= cycles.WEEKS:
			score = cycles.week_score(cycle, wk)
			prev = cycles.week_score(cycle, wk - 1)["percent"] if wk > 1 else None
	if score and score["planned"]:
		sub = _("target {0}%").format(target) + (" · " + _("last week {0}%").format(round(prev)) if prev is not None else "")
		return card("score", label, f"{round(score['percent'])}%", sub, "list:score", tone=None if score["percent"] >= target else "warn")
	return card("score", label, None, _("no plan this week"))


def reviews_card(space, start, end):
	locked = year_plan.reviews_since_setup(space, start, end, getdate(today()))
	return card("reviews", _("Reviews locked"), f"{locked['done']} of {locked['total']}" if locked["done"] else None, _("weeks so far") if locked["done"] else _("none yet"))


# ---- Overview: the owner's real work ----
def _day(space, on):
	start, end = bounds("week", on)
	due = count_open(space, None, on)
	later = count_open(space, add_days(on, 1), end)
	cards = [card("due", _("Due today"), due, _("{0} more this week").format(later) if later else _("none later this week"), "list:plate" if due else None),
		asked_card(space), waiting_on_others_card(space), done_card(space, "week", start, end)]
	rows = plate_rows(space, on)
	return cards, [panel("plate", _("Your plate"), [*rows[:8], *check_rows(space, on)], more=_more(rows, "list:plate", 8)), needs_panel(space)], None


def _week(space, on):
	start, end = bounds("week", on)
	cards = [done_card(space, "week", start, end), needs_card(space), waiting_card(space), filed_card(space, "week", start, end)]
	return cards, [active_panel(space, "week", start, end), waiting_panel(space)], brain_line(space, start, end)


def _month(space, on):
	start, end = bounds("month", on)
	cards = [done_card(space, "month", start, end), needs_card(space), waiting_card(space), filed_card(space, "month", start, end)]
	return cards, [active_panel(space, "month", start, end), waiting_panel(space)], None


def _year(space, on):
	start, end = bounds("year", on)
	f = filed_alone(space, start, end)
	people = int(frappe.qb.get_query("Life Person", fields=[fn.Count("*")], ignore_permissions=False).where((frappe.qb.DocType("Life Person").space == space) & (frappe.qb.DocType("Life Person").is_archived == 0)).run()[0][0] or 0)
	by_month = filed_by_month(space, start.year)
	t = frappe.qb.DocType("Life Task")
	months = frappe.qb.get_query("Life Task", fields=[MONTH(t.completed_on), fn.Count("*")], ignore_permissions=False).where(
		(t.space == space) & (t.status == "Done") & (t.completed_on >= start) & (t.completed_on <= end)).groupby(MONTH(t.completed_on)).run()
	done_in = {int(m): int(n) for m, n in months}
	cards = [done_card(space, "year", start, end), card("came", _("Came in"), f["came_in"], _("captured and filed"), "list:came-in" if f["came_in"] else None),
		card("people", _("People"), people, _("with pages"), "/library/people" if people else None), filed_card(space, "year", start, end)]
	by = [row(LONG[m - 1], _("{0} done").format(done_in[m]), None) for m in sorted(done_in, reverse=True)]
	return cards, [active_panel(space, "year", start, end), panel("by-month", _("By month"), by, kind="months")], None


# ---- Goals: the planning system ----
def _goals_day(space, on):
	top = top_rows(space)
	habits = habits_today(space, on)
	work = goal_work(space, on, on)
	week_start, _end = bounds("week", on)
	score = week_score_card(space, week_start, _("Week score (so far)"))
	cards = [top_card(space), habits_card(space, on), score, card("work", _("Goal work today"), len(work), _("done {0}").format(sum(1 for r in work if r.status == "Done")) if work else _("none planned"), "list:goal-work" if work else None)]
	top_panel = panel("top", _("Top three"), [row(r.title, _("Done") if r.status == "Done" else None, f"task:{r.name}", done=r.status == "Done") for r in top])
	habit_panel = panel("habits", _("Habits"), [row(h["title"], _("done") if h["done"] else None, "list:habits", done=h["done"]) for h in habits])
	return cards, [top_panel, habit_panel], None


def _goals_week(space, on):
	start, end = bounds("week", on)
	now = getdate(today())
	rows = goal_rows(space, now)
	behind = sum(1 for r in rows if r.behind)
	track = card("track", _("Goals on track"), f"{len(rows) - behind} of {len(rows)}" if rows else None, _("{0} behind").format(behind) if behind else (_("none behind") if rows else _("no active goals")), tone="warn" if behind else None)
	cards = [week_score_card(space, start, _("Week score")), top_card(space), track, habits_card(space, now)]
	work = goal_work(space, start, end)
	work_panel = panel("goal-work", _("This week's goal work"), [row(r.title, _("Done") if r.status == "Done" else _short(r.due_date), f"task:{r.name}", done=r.status == "Done") for r in work[:PANEL_ROWS]],
		more=_more(work, "list:goal-work"))
	return cards, [goals_panel(space, now), work_panel], None


def _goals_month(space, on):
	start, end = bounds("month", on)
	cycle = active_cycle(space)
	scores = {w["start"]: w for w in cycle_weeks(cycle)} if cycle else {}
	weeks, day = [], bounds("week", start)[0]
	while day <= end:
		weeks.append(day)
		day = add_days(day, 7)
	in_month = [scores[str(w)]["score"] for w in weeks if str(w) in scores and scores[str(w)]["score"] is not None]
	avg = round(sum(in_month) / len(in_month)) if in_month else None
	mg = cycles.month_goals(space, start.year, start.month)
	met = sum(1 for g in mg if g["status"] == "Done")
	due = _shown(frappe.get_list("Life Goal", filters={"space": space, "is_archived": 0, "outcome": "In Progress", "target_date": ("between", [start, end])}, fields=["name", "target_date", "area"], limit=LIST_MAX), space)
	behind = sum(1 for g in due if getdate(g.target_date) < getdate(today()))
	cards = [card("score", _("Month score"), None if avg is None else f"{avg}%", _("average of {0} weeks").format(len(in_month)) if in_month else _("no weeks scored"), "list:score" if in_month else None),
		card("plan", _("Month plan"), f"{met} of {len(mg)}" if mg else None, _("outcomes met") if mg else _("no plan"), "list:goals-due" if mg else None),
		card("due", _("Goals due"), len(due), _("{0} behind").format(behind) if behind else None, "list:goals-due" if due else None, tone="warn" if behind else None), reviews_card(space, start, end)]
	rows = []
	for w in weeks:
		s = scores.get(str(w))
		rows.append(row(_("Week of {0}").format(_short(w)), f"{round(s['score'])}%" if s and s["score"] is not None else None, f"list:week-work:{w}", percent=s["score"] if s else None, accent=w <= getdate(today()) <= add_days(w, 6)))
	return cards, [panel("weeks", _("Weeks of the month"), rows, kind="weeks"), goals_due_panel(space, start, end)], None


def _goals_year(space, on):
	start, end = bounds("year", on)
	goals = _shown(frappe.get_list("Life Goal", filters={"space": space, "is_archived": 0, "horizon": "Year", "target_date": ("between", [start, end])}, fields=["name", "outcome", "title", "area"], limit=LIST_MAX), space)
	met = sum(1 for g in goals if g.outcome == "Achieved")
	cycle = active_cycle(space)
	wk = cycles.week_of(cycle) if cycle else 0
	if cycle and 1 <= wk <= cycles.WEEKS:
		avg = cycles.cycle_average(cycle, cycles._actions(cycle.name), cycles._ticks(cycle.name), wk)
		this = card("cycle", _("This cycle"), f"{round(avg)}%", _("week {0} of {1}").format(wk, cycles.WEEKS), f"list:cycle:{cycle.name}")
	else:
		this = card("cycle", _("This cycle"), None, _("no active cycle"))
	cards = [card("year-goals", _("Year goals"), f"{met} of {len(goals)}" if goals else None, _("achieved") if goals else _("none set"), "list:goals-due" if goals else None), this,
		reviews_card(space, start, end), habits_card(space, getdate(today()))]
	all_cycles = frappe.get_list("Life Cycle", filters={"space": space, "start_date": ("<=", end), "end_date": (">=", start)}, fields=["name", "title", "status", "final_score", "start_date", "end_date"], order_by="start_date asc", limit=12)
	rows = []
	for c in all_cycles:
		score = c.final_score
		if score is None and c.status == "Active":
			w = cycles.week_of(c)
			score = cycles.cycle_average(c, cycles._actions(c.name), cycles._ticks(c.name), min(max(w, 1), cycles.WEEKS))
		rows.append(row(c.title, f"{round(score)}%" if score is not None else None, f"list:cycle:{c.name}", percent=score, accent=c.status == "Active"))
	return cards, [goals_panel(space, getdate(today()), _("Year goals by area")), panel("cycles", _("Cycles"), rows, kind="cycles")], None


MODES = ("overview", "goals", "calendar")
MODE_KEY = "lifeos_today_mode"


def goals_available(space) -> bool:
	"""Goals is a mode only once a goal exists in the space, and never while simple mode hides goals."""
	return not simple_mode() and bool(frappe.db.exists("Life Goal", {"space": space, "is_archived": 0}))


def simple_mode() -> bool:
	"""Areas and goals switched off (#109's switch): Goals is then not a mode of Today."""
	return bool(cint(frappe.db.get_single_value("Life Settings", "simple_mode")))


def remembered_mode() -> str:
	"""The mode Today last opened in for this person (a user default; Overview until one is chosen)."""
	mode = frappe.defaults.get_user_default(MODE_KEY)
	return mode if mode in MODES else "overview"


@frappe.whitelist(methods=["POST"])
def set_mode(mode: str):
	"""Remember Overview, Goals or Calendar for this person, so Today opens in the last one used."""
	permissions.require_login()
	if mode not in MODES:
		frappe.throw(_("Mode must be overview, goals or calendar."), title=_("Not a mode"))
	frappe.defaults.set_user_default(MODE_KEY, mode)
	return {"mode": mode}


@frappe.whitelist(methods=["GET"])
def get(view: str = "week", date: str | None = None, space: str | None = None, mode: str = "overview"):
	"""One Today view's dashboard in a mode: `cards` (four), `panels` (two), and for Week Overview `brain_line`. `goals` says Goals is a mode here;
	asking for it when it is not gives Overview."""
	space = _people_only(space)
	view = view if view in VIEWS else "week"
	on = getdate(date or today())
	goals = goals_available(space)
	mode = "goals" if mode == "goals" and goals else "overview"
	build = {"overview": {"day": _day, "week": _week, "month": _month, "year": _year}, "goals": {"day": _goals_day, "week": _goals_week, "month": _goals_month, "year": _goals_year}}[mode][view]
	cards, panels, line = build(space, on)
	start, end = bounds(view, on)
	return {"view": view, "mode": mode, "date": str(on), "start": str(start), "end": str(end), "goals": goals, "cards": cards, "panels": panels, "brain_line": line}


# ---- the lists a count opens ----
def _task_rows(rows, sub=None):
	return [row(r.title, sub(r) if sub else None, f"task:{r.name}", done=r.status == "Done") for r in rows]


def _masked(title, sensitive):
	return _("A sensitive item") if sensitive else title


@frappe.whitelist(methods=["GET"])
def list(kind: str, view: str = "week", date: str | None = None, space: str | None = None):
	"""What a number counts: `{title, rows}`. Each row has `ref` (the record it opens in the pane) and the list is in the order the screen shows.
	The period is the view's, around `date`. `kind` may carry an argument after a colon (`week-work:2026-11-23`, `cycle:<name>`)."""
	space = _people_only(space)
	base, _s, arg = str(kind).partition(":")
	if base not in LIST_KINDS:
		frappe.throw(_("There is no list called {0}.").format(base), title=_("Unknown list"))
	view = view if view in VIEWS else "week"
	on = getdate(date or today())
	start, end = bounds(view, on)
	now = getdate(today())
	out = {"needs-you": lambda: _l_needs(space), "waiting": lambda: _l_waiting(space, "all"), "waiting-overdue": lambda: _l_waiting(space, "past"), "waiting-due": lambda: _l_waiting(space, "due"),
		"rules": lambda: _l_rules(space, start, end), "filed-alone": lambda: _l_items(space, start, end, "filed"), "came-in": lambda: _l_items(space, start, end, None),
		**{f"done-{p}": (lambda p=p: _l_done(space, *bounds(p, on))) for p in VIEWS}, "active": lambda: _l_active(space, start, end), "active-with": lambda: _l_active_with(space, arg, start, end, view), "score": lambda: _l_score(space, start, view),
		"habits": lambda: _l_habits(space, on if view == "day" else now), "week-work": lambda: _l_week_work(space, getdate(arg or start)), "cycle": lambda: _l_cycle(arg),
		"goals-due": lambda: _l_goals_due(space, start, end), "key-dates": lambda: _l_keys(space, start, end), "plate": lambda: _l_plate(space, on), "waiting-on-me": lambda: _l_asked(space), "still-due": lambda: _l_still_due(space, end), "top-three": lambda: _l_top(space, on), "goal-work": lambda: _l_goal_work(space, start, end)}[base]()
	return {"kind": kind, "view": view, "start": str(start), "end": str(end), **out}


def _l_needs(space):
	from lifeos.tasks import handoff

	rows = brain_api.needs_you(space, limit=50)["rows"]
	looks = [row(_("Looks done: {0}").format(x["looks_done_note"] or x["waiting_on"]), x["title"], f"task:{x['name']}", looks_done=1, task=x["name"]) for x in handoff.looks_done(space)]
	return {"title": _("Needs you"), "rows": looks + [row(_masked(r["title"], False), r["kind_label"], f"inbox:{r['item']}", proposal=r["proposal"]) for r in rows]}


def _l_waiting(space, which):
	"""The Waiting list: grouped Looks done, Late, This week, Later; each row has the person, what, the check date, how it went and at most one action."""
	from lifeos.tasks import handoff

	now = getdate(today())
	groups = handoff.waiting_list(space)
	flat = [r for g in handoff.GROUPS for r in groups[g]]
	if which == "past":
		flat = [r for r in flat if r["late"] and r["group"] != "looks_done"]
	elif which == "due":
		flat = [r for r in flat if r["check_by"] and getdate(r["check_by"]) <= now]
	title = {"all": _("I'm waiting on"), "past": _("Late"), "due": _("Check today")}[which]
	rows = [row(r["title"], _("{0} · check by {1}").format(r["who"], _short(r["check_by"])) if r["check_by"] else r["who"], f"task:{r['name']}", tone="warn" if r["late"] and r["group"] != "looks_done" else None,
		**{k: r[k] for k in ("who", "person", "check_by", "how", "group", "action", "note", "nudges", "late")}, task=r["name"]) for r in flat]
	return {"title": title, "rows": rows, "grouped": which == "all", "group_order": [*handoff.GROUPS]}


def _l_asked(space):
	return {"title": _("People waiting on me"), "rows": [row(r["title"], _("for {0} · {1}").format(r["who"], _("1 day") if r["days"] == 1 else _("{0} days").format(r["days"])), f"task:{r['name']}", task=r["name"],
		tone="warn" if r["days"] > ASKED_AMBER_DAYS else None) for r in asked_of_me(space)]}


def _l_still_due(space, end):
	"""What the Done card opens when nothing is done yet: the tasks still due by the end of the period."""
	rows = open_tasks(space, ["name", "title", "due_date"], None, end).run()
	return {"title": _("Still due"), "rows": [row(r[1], _short(r[2]), f"task:{r[0]}", task=r[0]) for r in sorted(rows, key=lambda r: (getdate(r[2]), r[0]))[:LIST_MAX]]}


def _l_rules(space, start, end):
	names = rules_learned(space, start, end)
	return {"title": _("Rules learned"), "rules": [rules_api.card(frappe.get_doc("Life Rule", n)) for n in names], "rows": []}


def _l_items(space, start, end, outcome):
	i = frappe.qb.DocType("Life Inbox Item")
	lo, hi = _dt_range(start, end)
	where = [i.space == space, i.is_archived == 0, i.received_on >= lo, i.received_on < hi]
	if (g := brain_api.sees(space, i)) is not None:
		where.append(g)
	inner = brain_api.captures([i.name.as_("item"), i.title, i.source_type, i.received_on, i.is_sensitive, brain_api.outcome_term(i).as_("o")], where).as_("t")
	q = frappe.qb.from_(inner).select(inner.star)
	if outcome:
		q = q.where(Field("o") == outcome)
	rows = q.orderby(Field("received_on"), order=frappe.query_builder.Order.desc).limit(LIST_MAX).run(as_dict=True)  # system: wrapped query, permissions applied inside
	return {"title": _("Filed alone") if outcome else _("Came in"), "rows": [row(_masked(r.title, r.is_sensitive), f"{r.source_type} · {str(r.received_on)[:16]}", f"inbox:{r.item}") for r in rows]}


def _l_done(space, start, end):
	rows = frappe.get_list("Life Task", filters={"space": space, "status": "Done", "completed_on": ("between", [start, end])}, fields=["name", "title", "status", "completed_on"], order_by="completed_on desc", limit=LIST_MAX)
	return {"title": _("Done"), "rows": _task_rows(rows, lambda r: _short(r.completed_on))}


def _l_active(space, start, end):
	return {"title": _("Most active"), "rows": [row(p["title"], p["what"], f"list:active-with:{p['person']}") for p in most_active(space, start, end, 20)]}


def _l_active_with(space, person, start, end, view):
	"""The week with one person or company: what Most active counted for them, grouped by kind, newest first. The header opens their page."""
	if not person or not frappe.db.exists("Life Person", {"name": person, "space": space}):
		frappe.throw(_("There is no such person."), title=_("Unknown list"))
	recs = [*_active_records(space, start, end).get(person, {}).values()]  # `list` is this module's whitelisted method
	labels = _active_labels()
	groups = [g for g in ACTIVE_GROUPS if any(r["group"] == g for r in recs)]
	rows = [row(r["title"], f"{r['word']} · {r['when'][:16]}", r["ref"], group=g, done=r.get("done") or None) for g in groups for r in sorted((r for r in recs if r["group"] == g), key=lambda r: r["when"], reverse=True)[:LIST_MAX]]
	period = {"day": _("today"), "week": _("this week"), "month": _("this month"), "year": _("this year")}[view]
	title = frappe.db.get_value("Life Person", person, "full_name") or person
	return {"title": f"{title} · {period}", "rows": rows, "groups": [{"key": g, "label": labels[g]} for g in groups], "full_page": f"/library/pages/Life Person/{person}"}


def _l_score(space, start, view):
	cycle = active_cycle(space)
	if not cycle:
		return {"title": _("Score"), "rows": []}
	wk = min(max(cycles.week_of(cycle, start), 1), cycles.WEEKS)
	ticks = cycles._ticks(cycle.name)
	rows = []
	for a in cycles._actions(cycle.name):
		p = cycles.planned_in_week(cycle, a, wk)
		if p:
			rows.append(row(a.title, _("{0} of {1} this week").format(min(ticks.get(a.name, {}).get(wk, 0), p), p), f"goal:{a.goal}"))
	return {"title": _("Week {0} score").format(wk), "rows": rows}


def _l_habits(space, on):
	return {"title": _("Habits"), "habits": habits_today(space, on), "date": str(on), "rows": []}


def _l_week_work(space, monday):
	end = add_days(monday, 6)
	planned = frappe.get_list("Life Task", filters={"space": space, "status": ("in", (*OPEN, "Done")), "due_date": ("between", [monday, end])}, fields=["name", "title", "status", "due_date"], order_by="due_date asc", limit=LIST_MAX)
	done = frappe.get_list("Life Task", filters={"space": space, "status": "Done", "completed_on": ("between", [monday, end]), "name": ("not in", [r.name for r in planned] or [""])}, fields=["name", "title", "status", "completed_on"], limit=LIST_MAX)
	return {"title": _("Week of {0}").format(_short(monday)), "rows": [*_task_rows(planned, lambda r: _("Done") if r.status == "Done" else _("planned {0}").format(_short(r.due_date))), *_task_rows(done, lambda r: _("done {0}").format(_short(r.completed_on)))]}


def _l_cycle(name):
	cycle = permissions.get_doc_checked("Life Cycle", name, "read")
	wk = min(max(cycles.week_of(cycle), 1), cycles.WEEKS)
	actions, ticks = cycles._actions(cycle.name), cycles._ticks(cycle.name)
	goals = frappe.get_list("Life Goal", filters={"cycle": cycle.name, "is_archived": 0}, fields=["name", "title", "final_score"], order_by="sort_order asc, creation asc", limit=LIST_MAX)
	rows = []
	for g in goals:
		pct = g.final_score if g.final_score is not None else cycles.goal_percent(cycle, [a for a in actions if a.goal == g.name], ticks, wk)
		rows.append(row(g.title, f"{round(pct)}%", f"goal:{g.name}", percent=pct))
	return {"title": cycle.title, "rows": rows}


def _l_goals_due(space, start, end):
	rows = frappe.get_list("Life Goal", filters={"space": space, "is_archived": 0, "target_date": ("between", [start, end])}, fields=["name", "title", "target_date", "outcome", "area"], order_by="target_date asc", limit=LIST_MAX)
	rows = _shown(rows, space)
	return {"title": _("Goals due"), "rows": [row(r.title, f"{_short(r.target_date)} · {r.outcome}", f"goal:{r.name}") for r in rows]}


def _l_keys(space, start, end):
	return {"title": _("Key dates"), "rows": [row(k["title"], _short(k["date"]), k["ref"]) for k in year_plan.key_dates(space, start, end)]}


def _l_plate(space, on):
	return {"title": _("Your plate"), "rows": plate_rows(space, on)}


def _l_goal_work(space, start, end):
	return {"title": _("Goal work"), "rows": _task_rows(goal_work(space, start, end), lambda r: _("Done") if r.status == "Done" else _short(r.due_date))}


def _l_top(space, on):
	return {"title": _("Top three"), "rows": _task_rows(top_rows(space))}
