"""A missing email or phone, asked for where it is needed (issue 178): the hand-off dialog, the card's Nudge and Chat's message card.

`suggest` lists up to three likely addresses from the owner's own mail, best first: the sightings the Brain linked to the person, sightings whose sender name is the
person's name or an alias, and (when asked) a read-only look at the headers of the connected Gmail inboxes. `save` puts the address the owner typed on the person, once,
as a logged tool call with Undo ("Added Kunal Minotra's email"); an address the person already has is never overwritten. Plumbing only: ranking, checking, saving.
"""
import re
import time
from datetime import datetime, timezone
from email.utils import getaddresses

import frappe
from frappe import _

from lifeos import permissions

LIMIT = 3
LIVE_SECONDS = 6  # a look at the mailboxes stops after this long, with what it has
LIVE_THREADS = 8
NO_REPLY = re.compile(r"(^|[._+\-])(no-?reply|do-?not-?reply|donotreply|notifications?|mailer-daemon|bounces?|postmaster|newsletter|alerts?)([._+\-\d]|$)", re.I)
PHONE = re.compile(r"(?<![\w@.])(\+?\d[\d\s().\-]{7,17}\d)(?![\w@])")
WHERE_ORDER = {"From": 0, "To": 1, "Cc": 2}


# ---------------------------------------------------------------- checking

def clean(channel: str, value: str | None) -> str:
	"""The address as it will be saved: an email in lower case, or a phone number with its plus and digits; refused (nothing is saved) when it is not one."""
	value = " ".join((value or "").split())
	if channel == "whatsapp":
		digits = re.sub(r"\D", "", value)
		if not re.fullmatch(r"\+?[\d\s().\-]+", value) or not 8 <= len(digits) <= 15:
			frappe.throw(_("That does not look like a phone number. Write it with the country code, for example +91 98765 43210."), title=_("Phone number is not valid"))
		return ("+" if value.startswith("+") else "") + digits
	if not value or not frappe.utils.validate_email_address(value):
		frappe.throw(_("That does not look like an email address."), title=_("Email address is not valid"))
	return value.lower()


def field_of(channel: str) -> str:
	return "phone" if channel == "whatsapp" else "email"


def is_automatic(address: str) -> bool:
	"""A no-reply or notification address: never suggested."""
	return bool(NO_REPLY.search((address or "").split("@")[0]))


# ---------------------------------------------------------------- saving

def save(space: str, person, channel: str, value: str, asked_by: str = "owner", owner_message: str | None = None) -> dict | None:
	"""Give a person the email (or phone) they lack: checked, saved, and logged with Undo. None when they already have one (it is kept, whatever was typed)."""
	from lifeos.tools import actions

	field = field_of(channel)
	if person.get(field):
		return None
	value = clean(channel, value)
	return actions.write("people.add_address", space, {"person": person.name, "field": field, "value": value}, None, owner_message, asked_by)


def _add_address(space: str, person: str, field: str, value: str) -> tuple[str, dict, dict | None]:
	"""The logged tool: the address goes on the person (or organisation) and Undo takes it off again."""
	if field not in ("email", "phone"):
		frappe.throw(_("Only an email or a phone is added here."), title=_("Not an address"))
	doc = permissions.get_doc_checked("Life Person", person, "write")
	if doc.space != space:
		frappe.throw(_("That person is in another space."), title=_("Person is in another space"))
	if doc.get(field):  # never overwritten
		return _("{0} already has one").format(doc.full_name), {"person": doc.name, "added": 0}, None
	doc.set(field, value)
	doc.save()
	line = _("Added {0}'s email") if field == "email" else _("Added {0}'s phone")
	return line.format(doc.full_name), {"person": doc.name, "name": doc.full_name, "field": field, "added": 1}, {"restore": [["Life Person", doc.name, {field: None}]]}


# ---------------------------------------------------------------- suggesting

def _organisation_domains(space: str, who) -> set[str]:
	"""The company domains of the person's organisation (or of an organisation's people): where an address most likely is."""
	from lifeos.library import subjects

	org = who.name if who.kind == "Organisation" else who.organisation
	if not org:
		return set()
	rows = frappe.get_all("Life Person", filters={"space": space, "email": ("is", "set"), "organisation": org}, pluck="email", limit=500)  # system: the person's own space; the caller read the person
	rows.append(frappe.db.get_value("Life Person", org, "email") or "")
	return {d for d in (subjects.domain_of(e) for e in rows) if d}


def _names(who) -> list[str]:
	from lifeos.library import people as library

	return library.names_of(who)


def _owners(space: str) -> set[str]:
	"""The owner's own addresses: never suggested for someone else."""
	return {(a or "").lower() for a in frappe.get_all("Life Mail Account", filters={"space": space}, pluck="address")}  # system: the addresses of the space's own inboxes


def _sightings(space: str, who) -> list[dict]:
	"""The sightings that linked to the person, and those sent under their name or an alias."""
	linked = frappe.get_all("Life Link", filters={"to_doctype": "Life Person", "to_name": who.name, "from_doctype": "Life Sender Sighting"}, pluck="from_name", limit=500)  # system: the Brain's own links
	fields = ["name", "address", "sender_name", "thread_id", "seen_on", "snippet"]
	rows = {r.name: r for r in frappe.get_all("Life Sender Sighting", filters={"name": ("in", linked)}, fields=fields, limit=500)} if linked else {}  # system: the Brain's own record of emails it saw
	names = [n.lower() for n in _names(who)]
	if names:
		for r in frappe.get_all("Life Sender Sighting", filters={"space": space, "sender_name": ("in", names)}, fields=fields, limit=500):  # system: as above
			rows.setdefault(r.name, r)
	return list(rows.values())


def _pool(rows, names: list[str]) -> dict:
	pool = {}
	for r in rows:
		address = (r.address or "").strip().lower()
		if not address or is_automatic(address):
			continue
		got = pool.setdefault(address, {"value": address, "threads": set(), "last": "", "where": set(), "exact": False})
		got["threads"].add(r.thread_id)
		got["last"] = max(got["last"], str(r.seen_on or ""))
		got["where"].add("From")
		got["exact"] = got["exact"] or (r.sender_name or "").strip().lower() in names
	return pool


def _live(space: str, names: list[str], pool: dict) -> None:
	"""Read-only: the headers of recent mail from, to or copying the name, in each connected Gmail inbox. Stops after a few seconds; an inbox that fails is passed over."""
	from lifeos import mail

	name = names[0]
	words = [w for w in re.findall(r"\w+", name.lower()) if len(w) > 1]
	if not words:
		return
	started = time.monotonic()
	for account in mail.accounts_for(frappe.session.user, space):
		if account.provider != "gmail" or time.monotonic() - started > LIVE_SECONDS:
			continue
		try:
			client = mail.adapter(frappe._dict(account)).client
			quoted = name.replace('"', "")
			listing = client.list_threads(f'from:"{quoted}" OR to:"{quoted}" OR cc:"{quoted}"', None, LIVE_THREADS)
			for ref in listing.get("threads") or []:
				if time.monotonic() - started > LIVE_SECONDS:
					break
				_read(client.get_thread(ref["id"], "metadata"), words, pool)
		except Exception:  # noqa: BLE001 - a mailbox that cannot answer only means fewer suggestions
			frappe.clear_messages()


def _read(thread: dict, words: list[str], pool: dict) -> None:
	from lifeos.mail.gmail import headers_of

	for message in thread.get("messages") or []:
		head = headers_of(message)
		day = datetime.fromtimestamp(int(message.get("internalDate") or 0) // 1000, tz=timezone.utc).strftime("%Y-%m-%d") if message.get("internalDate") else ""
		for where, key in (("From", "from"), ("To", "to"), ("Cc", "cc")):
			for display, address in getaddresses([head.get(key, "")]):
				address = address.strip().lower()
				if not address or "@" not in address or is_automatic(address) or not all(w in display.lower() for w in words):
					continue
				got = pool.setdefault(address, {"value": address, "threads": set(), "last": "", "where": set(), "exact": False})
				got["threads"].add(thread.get("id") or message.get("threadId") or message.get("id"))
				got["last"] = max(got["last"], day)
				got["where"].add(where)
				got["exact"] = got["exact"] or display.strip().lower() in [" ".join(words)]


def _phones(space: str, rows) -> dict:
	"""Phone numbers written in the text of mail from the person (a signature)."""
	pool = {}
	for r in rows:
		for found in PHONE.findall(r.snippet or ""):
			digits = re.sub(r"\D", "", found)
			if not 10 <= len(digits) <= 15:
				continue
			value = ("+" if found.strip().startswith("+") else "") + digits
			got = pool.setdefault(value, {"value": value, "threads": set(), "last": "", "where": {"From"}, "exact": False})
			got["threads"].add(r.thread_id)
			got["last"] = max(got["last"], str(r.seen_on or ""))
	return pool


def suggest(space: str, person: str, channel: str = "email", live: bool = False) -> list[dict]:
	"""Up to three likely addresses for a person, best first: [{value, count, last, where}]. `person` is a name or an id; no one by that name means no suggestions
	except those sent under the name. Most emails first, then the most recent; an exact name and an address at the organisation's domain count for more. No-reply
	addresses and the owner's own never show. `live` adds a read-only look at the connected inboxes."""
	from lifeos.library import people as library
	from lifeos.library import subjects

	permissions.require_space(space)
	person = " ".join((person or "").split())
	if frappe.db.exists("Life Person", {"name": person, "space": space}):
		who = frappe.get_doc("Life Person", person)
	else:
		found = library.find(space, person)
		who = frappe.get_doc("Life Person", found.name) if found else frappe._dict({"name": None, "full_name": person, "aliases": "", "kind": "Person", "organisation": None})
	if who.name:
		permissions.get_doc_checked("Life Person", who.name, "read")
	names = [n.lower() for n in _names(who)] or [person.lower()]
	rows = _sightings(space, who) if who.name else frappe.get_all("Life Sender Sighting", filters={"space": space, "sender_name": ("in", names)},
		fields=["name", "address", "sender_name", "thread_id", "seen_on", "snippet"], limit=500)  # system: the Brain's own record of emails it saw, read for someone who may read this space
	if channel == "whatsapp":
		pool = _phones(space, rows)
	else:
		pool = _pool(rows, names)
		if live and names[0]:
			_live(space, [(who.get("full_name") or person)], pool)
	domains = _organisation_domains(space, who) if who.name and channel != "whatsapp" else set()
	mine = _owners(space)
	out = []
	for got in pool.values():
		if got["value"] in mine:
			continue
		at_org = bool(domains and subjects.domain_of(got["value"]) in domains)
		score = len(got["threads"]) + (1 if got["exact"] else 0) + (2 if at_org else 0)
		out.append((score, got["last"], {"value": got["value"], "count": len(got["threads"]), "last": got["last"] or None,
			"where": sorted(got["where"], key=WHERE_ORDER.get), "organisation": at_org}))
	out.sort(key=lambda t: (t[0], t[1]), reverse=True)
	return [row for _s, _l, row in out[:LIMIT]]


def need(space: str, person: str, channel: str = "email") -> dict:
	"""What the dialog asks about a person: {who, kind, field, missing}. A name that is not a person yet is missing both."""
	from lifeos.library import people as library

	permissions.require_space(space)
	person = " ".join((person or "").split())
	name = person if frappe.db.exists("Life Person", {"name": person, "space": space}) else (library.find(space, person) or frappe._dict()).get("name")
	field = field_of(channel)
	if not name:
		return {"person": None, "who": person, "kind": "Person", "field": field, "missing": bool(person)}
	row = permissions.get_doc_checked("Life Person", name, "read")
	return {"person": row.name, "who": row.full_name, "kind": row.kind or "Person", "field": field, "missing": not row.get(field)}

