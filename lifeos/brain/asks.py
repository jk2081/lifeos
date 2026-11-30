"""The summary of a capture, as data, and what comes of its "To act on" lines (issue 118).

The summarising skill answers in one shape (`SHAPE` below); `clean` keeps it tidy and drops anything sensitive, `render_md`
writes the Markdown copy that search and the older screens read, and `route_lines` sorts each line the Brain found four ways (issue 164):
`plate` (the owner's own to-do), `for` (someone asks him: a task on his plate that names who asked), `waiting` (he asked someone, or handed it
off: a Waiting task on that person) and `copied` (between other people: no task, a Brain link from the email to each person and company in it).
A line the Brain is unsure of is `ask`: one decision on Needs you (a Route proposal). The owner changes a line with `change`; moving a line between plate and pile twice for one
sender makes a Route rule (issue 117's rules), so the Brain gets it right the next time. A reply that says it is done closes
a waiting task: a close is a proposal ("Looks done") the owner confirms (`lifeos.tasks.handoff`). The Brain never sends anything.
"""
import json
import re

import frappe
from frappe import _
from frappe.utils import add_days, cint, getdate, now_datetime, today

from lifeos import permissions
from lifeos.brain import rules
from lifeos.tasks import handoff, stars

WORDS = 20  # the most words in one line
FACTS = 5
ROUTES = ("plate", "for", "waiting", "copied", "ask")
TASK_ROUTES = ("plate", "for", "waiting")
MOVES = ("plate", "waiting", "calendar", "not_needed")
DAYS = ["Monday", "Tuesday", "Wednesday", "Thursday", "Friday", "Saturday", "Sunday"]


def _words(text, n=WORDS) -> str:
	parts = str(text or "").split()
	return " ".join(parts[:n]) + ("…" if len(parts) > n else "")


def _date(value):
	try:
		return str(getdate(value)) if value else None
	except Exception:
		return None


def clean(summary) -> dict:
	"""The model's summary in its fixed shape: lines of at most 20 words, a sensitive line only counted, never kept."""
	s = summary if isinstance(summary, dict) else {}
	sensitive = cint(s.get("sensitive"))
	out = {"line": _words(s.get("line"), 30), "to_act_on": [], "updates": [], "reports": [], "facts": []}
	for r in s.get("to_act_on") or []:
		if not isinstance(r, dict) or not (r.get("what") or "").strip():
			continue
		if r.get("sensitive"):
			sensitive += 1
			continue
		out["to_act_on"].append({"who": _words(r.get("who"), 12), "what": _words(r.get("what")), "source": str(r.get("source") or "")[:500],
			"route": r.get("route") if r.get("route") in ROUTES else None, "waiting_on": _words(r.get("waiting_on"), 8) or None,
			"asked_by": _words(r.get("asked_by"), 8) or None, "names": [_words(n, 8) for n in (r.get("names") or [])[:8] if str(n or "").strip()],
			"due": _date(r.get("due")), "check_by": _date(r.get("check_by"))})
	for r in s.get("updates") or []:
		if isinstance(r, dict) and (r.get("what") or "").strip() and not r.get("sensitive"):
			out["updates"].append({"what": _words(r["what"]), "source": str(r.get("source") or "")[:500]})
		elif isinstance(r, dict) and r.get("sensitive"):
			sensitive += 1
	for r in s.get("reports") or []:
		if isinstance(r, dict) and (r.get("title") or "").strip() and not r.get("sensitive"):
			out["reports"].append({"title": _words(r["title"], 8), "source": str(r.get("source") or "")[:500]})
		elif isinstance(r, dict) and r.get("sensitive"):
			sensitive += 1
	out["facts"] = [_words(f) for f in (s.get("facts") or [])[:FACTS] if str(f or "").strip()]
	out["sensitive"] = sensitive
	return out


def render_md(s: dict) -> str:
	"""The summary as plain Markdown: for search, the Today card and anything that reads summary_md."""
	lines = [s.get("line") or ""]
	if s.get("to_act_on"):
		lines += ["", f"**To act on · {len(s['to_act_on'])}**"] + [f"- **{r['who']}** {r['what']}" if r.get("who") else f"- {r['what']}" for r in s["to_act_on"]]
	if s.get("updates"):
		lines += ["", f"**Updates · {len(s['updates'])}**"] + [f"- {r['what']}" for r in s["updates"]]
	if s.get("reports"):
		lines += ["", f"**Reports · {len(s['reports'])}**", " · ".join(r["title"] for r in s["reports"])]
	if s.get("facts"):
		lines += ["", "**Key facts**"] + [f"- {f}" for f in s["facts"]]
	if s.get("sensitive"):
		lines += ["", _("{0} sensitive item").format(s["sensitive"]) if s["sensitive"] == 1 else _("{0} sensitive items").format(s["sensitive"])]
	return "\n".join(lines).strip()


def stored(item) -> dict | None:
	raw = item.get("summary_json")
	try:
		return json.loads(raw) if raw else None
	except ValueError:
		return None


def _save(item_name, summary):
	frappe.db.set_value("Life Inbox Item", item_name, {"summary_json": json.dumps(summary, ensure_ascii=False), "summary_md": render_md(summary)}, update_modified=False)


# ---- where the review is, and who the line is waiting on ----
def next_review_date() -> str:
	"""The next weekly review day after today."""
	day = frappe.db.get_single_value("Life Settings", "weekly_review_day") or "Sunday"
	now = getdate(today())
	return str(add_days(now, (DAYS.index(day) - now.weekday()) % 7 or 7))


def _person(name):
	if not name:
		return None
	rows = frappe.get_all("Life Person", filters={"full_name": name}, pluck="name", limit=1)  # system: names the owner's own people, to link a waiting task
	return rows[0] if rows else None


def route_rule(item):
	"""A Route rule for this capture's sender: "Plate" or "Waiting", or None. Rules come before the model."""
	f = rules.facts(item)
	for rule in rules.rules_of(item.space):
		if rule.action == "Route" and rule.asks_to in ("Plate", "Waiting") and rules.matches(rule, f):
			return rule
	return None


def _default_route(item, line) -> str:
	rule = route_rule(item)
	if rule:
		rules.used(rule)
		return rule.asks_to.lower()
	return line.get("route") or "ask"  # when unsure, one decision on Needs you


def _asked_on(item) -> str:
	return str(getdate(item.get("received_on") or today()))


def _make_task(item, line, route) -> str:
	values = {"doctype": "Life Task", "space": item.space, "title": (f"{line['who']}: {line['what']}" if line.get("who") else line["what"])[:140], "inbox_item": item.name,
		"area": item.get("area"), "goal": item.get("goal"), "notes_md": _("From “{0}”.").format(item.title)}
	if str(line.get("source") or "").startswith("http"):
		values["source_url"] = line["source"][:140]
	if route in ("plate", "for"):
		values.update(status="Open", due_date=line.get("due") or today())
		if route == "for":
			asker = line.get("asked_by") or line.get("who")
			values.update(asked_by=_person(asker), asked_on=_asked_on(item))
	else:
		who = line.get("waiting_on") or line.get("who") or _("someone")
		values.update(status="Waiting", waiting_on=who, waiting_on_person=_person(who), check_by=line.get("check_by") or next_review_date(), due_date=line.get("due"))
	return frappe.get_doc(values).insert(ignore_permissions=True).name  # system: the Brain files the asks of a capture on the owner's plate or in his waiting pile


def _people_of(line) -> list:
	"""The people and companies a copied line is about, as Life Person names, each once."""
	found = []
	names = line.get("names") or []
	for who in [line.get("who"), line.get("waiting_on"), line.get("asked_by"), *([names] if isinstance(names, str) else names)]:
		for part in re.split(r"\s*(?:\(|\)|,|;| and | & )\s*", who or ""):
			name = _person(part.strip())
			if name and name not in found:
				found.append(name)
	return found


def _make_copied(item, line, touched: list | None = None) -> int:
	"""A copied line makes no task: a Brain link from the email to each person and company in it, with the one line `what`.
	`touched` collects what each link was before, so an answer can be undone."""
	from lifeos.library import subjects

	made = 0
	for dt, name in subjects._with_organisations([("Life Person", n) for n in _people_of(line)]):
		where = {"from_doctype": "Life Inbox Item", "from_name": item.name, "to_doctype": dt, "to_name": name, "origin": ("in", ("Brain", "Owner"))}
		was = frappe.db.get_value("Life Link", where, ["name", "copied", "what"], as_dict=True)
		subjects.link(item.space, "Life Inbox Item", item.name, dt, name, "Brain")
		row = frappe.db.get_value("Life Link", where, "name")
		if touched is not None and row:
			touched.append({"name": row, "existed": bool(was), "copied": was.copied if was else 0, "what": was.what if was else None})
		if row:
			frappe.db.set_value("Life Link", row, {"copied": 1, "what": _words(line.get("what"))[:140]}, update_modified=False)
			made += 1
	return made


def _ask(item, line) -> str:
	"""One decision on Needs you for a line the Brain is unsure of: who needs to act, Me, Them or No one."""
	who = line.get("who") or _("Someone")
	guess = line.get("guess") if line.get("guess") in TASK_ROUTES + ("copied",) else None  # unsure: no choice is pre-set (issue 179)
	payload = {k: v for k, v in {"who": line.get("who"), "what": line["what"], "source": line.get("source"), "waiting_on": line.get("waiting_on"), "asked_by": line.get("asked_by") or line.get("who"),
		"names": ", ".join(line.get("names") or []) or None, "due": line.get("due"), "check_by": line.get("check_by"), "task": line.get("task"), "route": guess}.items() if v}  # `route` is only the suggestion
	return frappe.get_doc({"doctype": "Life Proposal", "space": item.space, "inbox_item": item.name, "kind": "Route", "payload": frappe.as_json(payload),
		"preview": _("{0}: {1}. Who needs to act?").format(who, line["what"])[:140], "confidence": 0.5, "reason": _("The Brain could not tell who this is for")[:200],
		"status": "Pending"}).insert(ignore_permissions=True).name  # system: the Brain asks; only the owner's answer makes the task


def route_lines(item, summary: dict) -> dict:
	"""Sort each To act on line that is not yet sorted: a task (plate, for, waiting), links (copied) or one decision (ask). A line keeps where it went."""
	for line in summary.get("to_act_on", []):
		if line.get("task") and frappe.db.exists("Life Task", line["task"]) or line.get("proposal") or line.get("linked"):
			continue
		line["route"] = _default_route(item, line)
		if line["route"] == "copied":
			line["linked"] = _make_copied(item, line)
		elif line["route"] == "ask":
			line["proposal"] = _ask(item, line)
		else:
			line["task"] = _make_task(item, line, line["route"])
	return summary


def _carry_out(item, line, to, touched: list | None = None) -> dict:
	"""What a route makes for a line that was asked about: links (copied) or a task (for, waiting). A line that already has a Waiting task (the re-sort of
	issue 164) changes that task: for puts it on the plate naming who asked, copied drops it and links the email, waiting leaves it."""
	task = line.get("task") if line.get("task") and frappe.db.exists("Life Task", line["task"]) else None
	if not task:
		return {"route": to, "links": _make_copied(item, line, touched), "task": None} if to == "copied" else {"route": to, "links": 0, "task": _make_task(item, line, to), "created": True}
	doc = permissions.get_doc_checked("Life Task", task, "write")
	if to == "for":
		doc.update({"status": "Open", "waiting_on": None, "waiting_on_person": None, "check_by": None, "due_date": doc.due_date or today(),
			"asked_by": _person(line.get("asked_by") or line.get("who")), "asked_on": _asked_on(item)})
		doc.save()
	elif to == "copied":
		doc.status = "Dropped"
		doc.save()
		return {"route": to, "links": _make_copied(item, line, touched), "task": None, "dropped": doc.name}
	return {"route": to, "links": 0, "task": doc.name}


def keep_route(item, payload: dict) -> tuple:
	"""There is no Accept on "Who needs to act?": the owner answers Me, Them or No one (`answer_route`), so a blind accept is refused (issue 179)."""
	frappe.throw(_("Choose who needs to act: Me, Them or No one."), title=_("Choose an answer"))


AGENT_SOURCES = ("hermes", "chat", "agent", "claude", "assistant")


def _owner_user(item) -> str | None:
	return frappe.db.get_value("Life Space", item.space, "owner_user") if item.get("space") else None


def _owner_asked(item, task) -> bool:
	"""The task came from the owner's own instruction: one he gave through Chat, Hermes or another agent, or a task he made himself."""
	system = (item.get("source_system") or "").lower()
	if (item.get("instruction") or "").strip() or item.get("source_type") == "Chat" or any(w in system for w in AGENT_SOURCES):
		return True
	return bool(task.get("owner") and task.get("owner") == _owner_user(item) and item.get("source_type") not in ("Email", "Email Digest"))


def _only_copied(item) -> bool:
	"""The email's own To line is there and the owner is not on it: he was only copied. Without a To line the Brain does not know."""
	text = f"{item.get('raw_text') or ''}\n{item.get('transcript_md') or ''}"
	to = re.search(r"^\s*to:\s*(.+)$", text, re.I | re.M)
	user = _owner_user(item)
	if not to or not user:
		return False
	first, email = (frappe.db.get_value("User", user, ["first_name", "email"]) or (None, None))
	line = to.group(1).lower()
	return not any(m and m.lower() in line for m in (email, first, user))


def guess_route(item, task, line) -> str | None:
	"""Who needs to act, as the Brain's suggestion: "waiting" (Them) for a task the owner asked for, "for" (Me) when the sender asks the owner, "copied" (No one)
	only when the owner was clearly just copied, None when unsure, so no choice is pre-set (issue 179)."""
	if _owner_asked(item, task):
		return "waiting"
	sender = (item.get("sender") or "").lower()
	who = (line.get("asked_by") or line.get("who") or "").split(" (")[0].strip().lower()
	if who and sender and who in sender:
		return "for"
	if item.get("source_type") in ("Email", "Email Digest") and _only_copied(item):
		return "copied"
	return None


def resort(space: str | None = None) -> int:
	"""Issue 164's re-sort: each open task the Brain made from a capture and put in Waiting, which the owner did not hand off, becomes one question on Needs you
	with the Brain's guess (issue 179: a better guess, and none when unsure). It changes nothing itself. Safe to run again: a task already asked about is skipped.
	Returns the number of questions made."""
	made = 0
	asked = {json.loads(p or "{}").get("task") for p in frappe.get_all("Life Proposal", filters={"kind": "Route", "status": "Pending"}, pluck="payload", limit=0)}  # system: a one-off re-sort over every space
	filters = {"status": "Waiting", "is_archived": 0, "inbox_item": ("is", "set"), "handed_off_how": ("in", ("", None))}
	if space:
		filters["space"] = space
	for t in frappe.get_all("Life Task", filters=filters, fields=["name", "space", "title", "waiting_on", "inbox_item", "check_by", "owner"], limit=0):  # system: a one-off re-sort over every space
		if t.name in asked or not frappe.db.exists("Life Inbox Item", t.inbox_item):
			continue
		item = frappe.get_doc("Life Inbox Item", t.inbox_item)
		who, _sep, what = t.title.partition(": ")
		line = {"who": who if what else t.waiting_on, "what": what or t.title, "waiting_on": t.waiting_on, "asked_by": who if what else None, "task": t.name, "check_by": str(t.check_by) if t.check_by else None}
		line["guess"] = guess_route(item, t, line)
		_ask(item, line)
		made += 1
	return made


def reguess(space: str | None = None) -> int:
	"""The questions still pending from the re-sort get the better guess (issue 179): the suggestion is set again, or cleared when the Brain is unsure.
	Idempotent: a question that already has that suggestion is left as it is. Returns the number changed."""
	changed = 0
	filters = {"kind": "Route", "status": "Pending"}
	if space:
		filters["space"] = space
	for p in frappe.get_all("Life Proposal", filters=filters, fields=["name", "inbox_item", "payload"], limit=0):  # system: a one-off re-guess over every space
		data = json.loads(p.payload or "{}")
		if not data.get("task") or not frappe.db.exists("Life Task", data["task"]) or not frappe.db.exists("Life Inbox Item", p.inbox_item):
			continue
		item = frappe.get_doc("Life Inbox Item", p.inbox_item)
		task = frappe.db.get_value("Life Task", data["task"], ["owner"], as_dict=True)
		new = guess_route(item, task, data)
		if new == data.get("route"):
			continue
		data.pop("route", None)
		if new:
			data["route"] = new
		frappe.db.set_value("Life Proposal", p.name, "payload", frappe.as_json(data), update_modified=False)
		changed += 1
	return changed


UNDO_FIELDS = ("status", "waiting_on", "waiting_on_person", "check_by", "due_date", "asked_by", "asked_on", "completed_on")
LINE_KEYS = ("route", "task", "linked", "moved", "moved_on")


def answer_route(proposal: str, to: str) -> dict:
	"""The owner's answer to "Who needs to act?": `for` (Me), `waiting` (Them) or `copied` (No one). It makes what that route makes, closes the decision and keeps the
	answer as a correction of the skill, so the Brain learns. It keeps what it needs to undo the answer (`undo_route`)."""
	if to not in ("for", "copied", "waiting"):
		frappe.throw(_("Choose Me, Them or No one."), title=_("Choice is not valid"))
	doc = permissions.get_doc_checked("Life Proposal", proposal, "write")
	if doc.kind != "Route" or doc.status != "Pending":
		frappe.throw(_("This question is already answered."), title=_("Already answered"))
	item = permissions.get_doc_checked("Life Inbox Item", doc.inbox_item, "write")
	line = json.loads(doc.payload or "{}")
	task = line.get("task") if line.get("task") and frappe.db.exists("Life Task", line["task"]) else None
	undo = {"to": to, "task": task, "before": {k: (str(v) if v is not None else None) for k, v in frappe.db.get_value("Life Task", task, list(UNDO_FIELDS), as_dict=True).items()} if task else None}
	touched = []
	out = _carry_out(item, line, to, touched)
	if out.get("created"):
		undo.update(task=out["task"], created=True)
	undo["links"] = touched
	summary = stored(item)
	for l in (summary or {}).get("to_act_on", []):
		if l.get("proposal") == doc.name:
			undo["line"] = {k: l.get(k) for k in LINE_KEYS}
			l.update(route=to, task=out["task"], linked=out["links"] or None, moved=to, moved_on=str(now_datetime()))
			_save(item.name, summary)
	doc.update({"status": "Accepted", "decided_by": frappe.session.user, "decided_on": now_datetime(), "payload": frappe.as_json({**line, "route": to, "undo": undo})})
	if out["task"]:
		doc.update({"created_doctype": "Life Task", "created_name": out["task"]})
	doc.flags.via_review = True  # the owner's own answer
	doc.save()
	_correct_route(item, line, to)
	return out


def undo_route(proposal: str) -> dict:
	"""Undo an answered question: the task goes back as it was (or is removed when the answer made it), the links the answer made go, and the question is open again."""
	doc = permissions.get_doc_checked("Life Proposal", proposal, "write")
	data = json.loads(doc.payload or "{}")
	undo = data.get("undo")
	if doc.kind != "Route" or doc.status != "Accepted" or not undo:
		frappe.throw(_("This answer cannot be undone."), title=_("Nothing to undo"))
	item = permissions.get_doc_checked("Life Inbox Item", doc.inbox_item, "write")
	task = undo.get("task") if undo.get("task") and frappe.db.exists("Life Task", undo["task"]) else None
	if task and undo.get("created"):
		permissions.get_doc_checked("Life Task", task, "write").delete()
	elif task and undo.get("before"):
		t = permissions.get_doc_checked("Life Task", task, "write")
		t.update(undo["before"])
		t.save()
	for l in undo.get("links") or []:
		if not frappe.db.exists("Life Link", l["name"]):
			continue
		if l.get("existed"):
			frappe.db.set_value("Life Link", l["name"], {"copied": l.get("copied") or 0, "what": l.get("what")}, update_modified=False)
		else:
			frappe.delete_doc("Life Link", l["name"], ignore_permissions=True)  # system: the link this answer made
	summary = stored(item)
	for l in (summary or {}).get("to_act_on", []):
		if l.get("proposal") == doc.name:
			for k in LINE_KEYS:
				l.pop(k, None)
			l.update({k: v for k, v in (undo.get("line") or {}).items() if v is not None})
			_save(item.name, summary)
	data = frappe.parse_json(doc.guess) if doc.guess else {k: v for k, v in data.items() if k not in ("undo", "route")}  # as the Brain first asked it
	doc.update({"status": "Pending", "decided_by": None, "decided_on": None, "created_doctype": None, "created_name": None, "payload": frappe.as_json(data)})
	doc.flags.via_review = True  # the owner's own undo
	doc.save()
	return {"proposal": doc.name, "item": item.name}


def answers(item_name: str) -> list:
	"""What the owner answered on this capture's "Who needs to act?" questions, in plain words, for the Result tab: [{proposal, text, ref}]. Undo is offered
	on each (issue 179)."""
	out = []
	for p in frappe.get_all("Life Proposal", filters={"inbox_item": item_name, "kind": "Route", "status": "Accepted"}, fields=["name", "payload"], order_by="decided_on asc", limit=50):
		data = json.loads(p.payload or "{}")
		undo = data.get("undo")
		if not undo:
			continue
		task = undo.get("task") if undo.get("task") and frappe.db.exists("Life Task", undo["task"]) else None
		title = frappe.db.get_value("Life Task", task, "title") if task else None
		if undo["to"] == "copied":
			text = _("You answered: No one → Not doing") if undo.get("task") else _("You answered: No one")
		elif undo["to"] == "waiting":
			text = _("You answered: Them → Waiting: {0}").format(title or data.get("what"))
		else:
			text = _("You answered: Me → For me: {0}").format(title or data.get("what"))
		out.append({"proposal": p.name, "text": text, "ref": f"task:{task}" if task and undo["to"] != "copied" else None})
	return out


def _correct_route(item, line, to):
	"""The owner's answer is a correction of process-capture, as a key date is of key-date."""
	from lifeos.skills import lessons

	skill = "process-capture"
	if not frappe.db.exists("Life Skill", skill):
		return
	label = {"for": _("asked of the owner"), "copied": _("only copied to the owner, who needs to do nothing"), "waiting": _("something the owner is waiting on")}[to]
	frappe.get_doc({"doctype": "Life Skill Correction", "skill": skill, "skill_version": frappe.db.get_value("Life Skill", skill, "version"), "space": item.space,
		"correction_type": "Route", "key": f"route:{to}", "detail": _("The Brain was not sure about “{0}” from {1}; the owner said it is {2}.").format(line.get("what"), line.get("who") or _("someone"), label),
		"capture_title": (item.title or "")[:140], "capture_excerpt": (line.get("what") or "")[:300]}).insert(ignore_permissions=True)  # system: skills are shared system records; the owner's answer is kept for them
	lessons.ask_for_lesson(skill, item.space, f"route:{to}")


def apply(item, raw) -> dict:
	"""Clean the model's summary, make the tasks of its To act on lines, and store both the data and its Markdown."""
	summary = route_lines(item, clean(raw))
	_save(item.name, summary)
	return summary


# ---- the owner changes a line ----
def _line(item_name, index):
	doc = permissions.get_doc_checked("Life Inbox Item", item_name, "write")
	summary = stored(doc)
	lines = (summary or {}).get("to_act_on") or []
	if not 0 <= cint(index) < len(lines):
		frappe.throw(_("There is no such line."), title=_("Line not found"))
	return doc, summary, lines[cint(index)]


def change(item: str, index: int, to: str, waiting_on: str | None = None) -> dict:
	"""Move one To act on line: to the plate, the waiting pile (with who), the calendar, or not needed."""
	if to not in MOVES:
		frappe.throw(_("Choose Your plate, Waiting on, Add to calendar or Not needed."), title=_("Choice is not valid"))
	doc, summary, line = _line(item, index)
	task = permissions.get_doc_checked("Life Task", line["task"], "write") if line.get("task") and frappe.db.exists("Life Task", line["task"]) else None
	before = line.get("route")
	if to == "plate":
		if task:
			task.update({"status": "Open", "waiting_on": None, "waiting_on_person": None, "check_by": None, "due_date": task.due_date or today()})
			task.save()
		line["route"] = "plate"
	elif to == "waiting":
		who = (waiting_on or line.get("waiting_on") or line.get("who") or _("someone")).strip()
		if task:
			task.update({"status": "Waiting", "waiting_on": who, "waiting_on_person": _person(who), "check_by": task.check_by or next_review_date()})
			task.save()
		line.update(route="waiting", waiting_on=who)
	elif to == "calendar":
		start = line.get("due") or add_days(today(), 1)
		made = frappe.get_attr("lifeos.api.calendar.add_event")(space=doc.space, subject=(task.title if task else line["what"]), starts_on=f"{start} 09:00:00", all_day=1)
		line["event"] = made.get("name")  # so the line can say "→ calendar: …" and open it (issue 168)
		if task:
			task.status = "Dropped"
			task.save()
		line["route"] = "calendar"
	else:
		if task:
			task.status = "Dropped"
			task.save()
		line["route"] = "not_needed"
	if to in ("plate", "waiting") and before in TASK_ROUTES and before != to:
		line.update(moved=to, moved_on=str(now_datetime()))
		_save(doc.name, summary)
		learn_route(doc, to)
	else:
		_save(doc.name, summary)
	return {"summary": with_became(summary), "task": line.get("task")}


# ---- what a line became, and where a task came from (issue 168) ----
def with_became(summary):
	"""The summary with, on each To act on line that made a task or an event, `became`: {kind: task|waiting|calendar, title, ref, who}. Never stored."""
	if not summary:
		return summary
	out = {**summary, "to_act_on": [dict(l) for l in summary.get("to_act_on") or []]}
	tasks = {r.name: r for r in frappe.get_all("Life Task", filters={"name": ("in", [l["task"] for l in out["to_act_on"] if l.get("task")] or [""])},  # system: titles of the tasks this item made
		fields=["name", "title", "status", "waiting_on"])}
	events = {r.name: r.subject for r in frappe.get_all("Event", filters={"name": ("in", [l["event"] for l in out["to_act_on"] if l.get("event")] or [""])}, fields=["name", "subject"])}  # system: titles of the events this item made
	for l in out["to_act_on"]:
		task = tasks.get(l.get("task"))
		if l.get("route") == "calendar":
			if l.get("event") in events:
				l["became"] = {"kind": "calendar", "title": events[l["event"]], "ref": f"event:{l['event']}"}
			elif not task:
				l["became"] = {"kind": "calendar", "title": l["what"], "ref": None}
		elif task and l.get("route") in TASK_ROUTES:
			waiting = l["route"] == "waiting" or task.status == "Waiting"
			l["became"] = {"kind": "waiting" if waiting else "task", "title": task.title, "ref": f"task:{task.name}", "who": (task.waiting_on or l.get("waiting_on")) if waiting else None}
	return out


def _sender_name(who) -> str:
	""""Kunal Minotra (Rungamattee)" or "Kunal <kunal@x.com>" is Kunal Minotra."""
	return re.split(r"\s*[(<]", str(who or "").strip(), 1)[0].strip()


def task_source(task) -> dict | None:
	"""Where a task made from an email or a digest line came from: whose email, which email of the digest, which line, and the digest's name.
	It is read from the link the Brain already keeps: the line of the item's summary that names the task. A task made before this, or from another
	kind of capture, answers with the item alone (`line` None) or nothing."""
	if not task.get("inbox_item"):
		return None
	item = frappe.db.get_value("Life Inbox Item", task.inbox_item, ["name", "title", "source_type", "sender", "received_on", "summary_json"], as_dict=True)  # system: the item the task came from, which the caller may read the task of
	if not item or item.source_type not in ("Email", "Email Digest"):
		return None
	digest = item.source_type == "Email Digest"
	lines = (stored(item) or {}).get("to_act_on") or []
	n = next((i for i, l in enumerate(lines) if l.get("task") == task.name), None)
	line = lines[n] if n is not None else {}
	m = re.search(r"\d+", line.get("source") or "")
	who = _sender_name(line.get("who")) or (_sender_name(item.sender) if not digest else "")
	name = re.sub(r"\s*(email\s+)?digest\s*$", "", item.title or "", flags=re.I).strip()
	return {"item": item.name, "kind": "digest" if digest else "email", "who": who, "line": n + 1 if n is not None else None, "email": cint(m.group(0)) if m and digest else None,
		"digest": f"{name} digest" if name else _("the digest"), "date": str(item.received_on)[:10] if item.received_on else None}


def _moves(space, sender, to, since=None) -> int:
	n = 0
	for raw in frappe.get_all("Life Inbox Item", filters={"space": space, "sender": sender, "is_sensitive": 0, "summary_json": ("like", f'%"moved": "{to}"%')},  # system: the owner's own moves, counted for a rule
			pluck="summary_json", limit=30):
		for line in (json.loads(raw) or {}).get("to_act_on", []):
			if line.get("moved") == to and (not since or str(line.get("moved_on") or "") >= str(since)):
				n += 1
	return n


def learn_route(item, to):
	"""The same move twice for one sender makes a Route rule: this sender's asks go to the plate (or the pile). A rule that is there is
	flipped only by two moves the other way made after it. Nothing of a sensitive capture is learnt."""
	sender = (item.get("sender") or "").strip().lower()
	if not sender or item.get("is_sensitive") or item.get("vault_document") or frappe.session.user == permissions.BRAIN_USER:
		return None
	existing = frappe.get_all("Life Rule", filters={"space": item.space, "action": "Route", "sender": sender}, fields=["name", "asks_to", "creation"], limit=1)  # system: the owner's space rules
	since = existing[0].creation if existing else None
	if _moves(item.space, sender, to, since) < rules.SAME_CORRECTION:
		return None
	asks = to.capitalize()
	if existing:
		if existing[0].asks_to == asks:
			return None
		frappe.db.set_value("Life Rule", existing[0].name, {"asks_to": asks, "creation": now_datetime()}, update_modified=False)
		return existing[0].name
	return frappe.get_doc({"doctype": "Life Rule", "space": item.space, "made_by": "Brain", "enabled": 1, "action": "Route", "asks_to": asks, "sender": sender,
		"learned_from": item.name}).insert(ignore_permissions=True).name  # system: the Brain makes the rule from the owner's own moves


# ---- the waiting pile ----
def waiting_rows(space) -> list:
	"""Open waiting tasks, starred first, then by check-by (no date last), each with who, when it was asked, source and whether it is past its check-by."""
	rows = frappe.get_list("Life Task", filters={"space": space, "status": "Waiting", "is_archived": 0},
		fields=["name", "title", "waiting_on", "waiting_on_person", "check_by", "creation", "handed_off_on", "inbox_item"], order_by="creation asc", limit=200)
	titles = {r.name: r.title for r in frappe.get_all("Life Inbox Item", filters={"name": ("in", [r.inbox_item for r in rows if r.inbox_item] or [""])}, fields=["name", "title"])}  # system: titles of items the tasks came from
	starred = stars.starred([r.name for r in rows])
	rows = sorted(rows, key=lambda r: (r.name not in starred, r.check_by is None, str(r.check_by or "")))
	now = getdate(today())
	return [{"name": r.name, "title": r.title, "who": r.waiting_on or _("Someone"), "since": str(r.handed_off_on or r.creation)[:10], "from": titles.get(r.inbox_item), "starred": r.name in starred,
		"item": r.inbox_item, "check_by": str(r.check_by) if r.check_by else None, "past": bool(r.check_by and getdate(r.check_by) < now)} for r in rows]


def past_check(space) -> dict:
	"""The one line Today may show about the waiting pile: the most overdue item ("Vivek's ITR draft is a day late"), how many are late, and whose."""
	rows = [r for r in waiting_rows(space) if r["past"] and not frappe.db.get_value("Life Task", r["name"], "looks_done_item")]
	names = list(dict.fromkeys(r["who"] for r in rows))
	line = None
	if rows:
		first = min(rows, key=lambda r: r["check_by"])
		days = (getdate(today()) - getdate(first["check_by"])).days
		late = _("a day late") if days == 1 else _("{0} days late").format(days)
		line = _("{0}'s {1} is {2}").format(first["who"].split(" (")[0], first["title"], late) + (" · " + _("and {0} more").format(len(rows) - 1) if len(rows) > 1 else "")
	return {"count": len(rows), "names": names[:4], "line": line}


def waiting_change(task: str, to: str) -> dict:
	"""Weekly review › Waiting on others: Done, Move to my plate, Still waiting (check-by a week on) or Not needed."""
	doc = permissions.get_doc_checked("Life Task", task, "write")
	if doc.status != "Waiting":
		frappe.throw(_("{0} is not waiting any more.").format(doc.title), title=_("Task is not waiting"))
	item = frappe.get_doc("Life Inbox Item", doc.inbox_item) if doc.inbox_item and frappe.db.exists("Life Inbox Item", doc.inbox_item) else None
	if to == "done":
		doc.status = "Done"
	elif to == "plate":
		doc.update({"status": "Open", "waiting_on": None, "waiting_on_person": None, "check_by": None, "due_date": doc.due_date or today()})
	elif to == "still":
		doc.check_by = add_days(max(getdate(doc.check_by or today()), getdate(today())), 7)
	elif to == "not_needed":
		doc.status = "Dropped"
	else:
		frappe.throw(_("Choose Done, Move to my plate, Still waiting or Not needed."), title=_("Choice is not valid"))
	doc.save()
	if to in ("plate", "not_needed") and item:
		_mark_line(item, doc.name, "plate" if to == "plate" else "not_needed")
	return {"task": doc.name, "status": doc.status, "check_by": str(doc.check_by) if doc.check_by else None}


def _mark_line(item, task, to):
	"""Keep the item's summary in step when its task is moved elsewhere, and learn from a move to the plate."""
	summary = stored(item)
	for line in (summary or {}).get("to_act_on", []):
		if line.get("task") == task:
			line["route"] = to
			if to == "plate":
				line.update(moved="plate", moved_on=str(now_datetime()))
			_save(item.name, summary)
			if to == "plate":
				learn_route(item, "plate")
			return


# ---- a reply that says it is done ----
WAITING_CAP = 10  # the waiting tasks offered to the model for one capture


def _address(text) -> str:
	"""The email address in a sender such as "Vivek <vivek@x.com>"; "" when there is none."""
	m = re.search(r"[\w.+'-]+@[\w-]+(?:\.[\w-]+)+", text or "")
	return m.group(0).lower() if m else ""


def waiting_for(item) -> list:
	"""The open waiting tasks the Brain may close or move from this capture: those of the person who wrote it (the sender's address is the person's email,
	or the task was handed off or came in on the same thread), at most 10, newest first. They are given to the model."""
	sender = _address(item.get("sender")) or (item.get("sender") or "").strip().lower()
	thread = item.get("external_id")
	emails = {p.name: (p.email or "").strip().lower() for p in frappe.get_all("Life Person", filters={"space": item.space, "email": ("is", "set")}, fields=["name", "email"], limit=5000)} if sender else {}  # system: the owner's own people, to match the sender
	rows = []
	for t in frappe.get_all("Life Task", filters={"space": item.space, "status": "Waiting", "is_archived": 0}, fields=["name", "title", "waiting_on", "waiting_on_person", "inbox_item", "handed_off_thread"],  # system: the owner's own waiting pile
			order_by="creation desc", limit=200):
		origin = frappe.db.get_value("Life Inbox Item", t.inbox_item, ["sender", "external_id"], as_dict=True) if t.inbox_item else None
		same_thread = thread and (t.handed_off_thread == thread or (origin and origin.external_id == thread))
		same_person = sender and (emails.get(t.waiting_on_person) == sender or (origin and t.inbox_item != item.name and sender in ((origin.sender or "").lower(), _address(origin.sender))))
		if (same_thread or same_person) and t.inbox_item != item.name:
			rows.append({"task": t.name, "title": t.title, "waiting_on": t.waiting_on})
		if len(rows) >= WAITING_CAP:
			break
	return rows


def close_waiting(item, closes, moves=None) -> dict:
	"""What the model says about the waiting tasks it was offered: `closes` are proposals ("Looks done", for the owner to confirm; closed straight away only for a
	person whose answers the owner has taught it to close), `moves` give a new check date. Only tasks it was offered count."""
	offered = {r["task"] for r in waiting_for(item)}
	out = {"closed": [], "proposed": [], "moved": []}
	for c in closes or []:
		name = c.get("task") if isinstance(c, dict) else None
		if name in offered and frappe.db.get_value("Life Task", name, "status") == "Waiting":
			out["closed" if handoff.propose_close(item, name, c.get("reason")) else "proposed"].append(name)
	for m in moves or []:
		name = m.get("task") if isinstance(m, dict) else None
		if name in offered and name not in out["closed"] + out["proposed"] and frappe.db.get_value("Life Task", name, "status") == "Waiting" and handoff.move_check(item, name, m.get("check_by"), m.get("reason")):
			out["moved"].append(name)
	return out


def closed_by_itself(space, since) -> list:
	rows = frappe.get_all("Life Task", filters={"space": space, "closed_by_brain": 1, "completed_on": (">=", since)},  # system: the owner's own tasks the Brain closed
		fields=["name", "title", "waiting_on", "completed_on", "closed_by_item", "status"], order_by="completed_on desc", limit=50)
	return [{**r, "completed_on": str(r.completed_on)} for r in rows]


def reopen(task: str) -> dict:
	"""Change on a task the Brain closed by itself: it goes back to the waiting pile."""
	doc = permissions.get_doc_checked("Life Task", task, "write")
	doc.update({"status": "Waiting", "completed_on": None, "closed_by_brain": 0, "closed_by_item": None, "check_by": next_review_date()})
	doc.save()
	if doc.waiting_on_person:
		handoff.forget_rule(doc.space, doc.waiting_on_person)  # Change on a close it made by itself is a Not yet: the rule goes
	return {"task": doc.name, "status": doc.status}
