"""Space permissions. A user sees a record only if they are a member of its space."""
import frappe
from frappe import _
from frappe.utils.caching import request_cache

from lifeos.agents import limits
from lifeos.constants import NO_AGENT_DOCTYPES

BRAIN_USER = "brain@lifeos.local"  # the "Life Brain" user skills run as (lifeos/skills/runner.py)


def user_spaces(user=None) -> dict:
	"""Return {space: access} for the user. access is 'Read' or 'Write'. Kept for the request (Frappe's request cache)."""
	return _spaces_of(user or frappe.session.user)


@request_cache
def _spaces_of(user) -> dict:
	out = {}
	if user == BRAIN_USER:  # the built-in Brain works in every space, as an agent
		out = {name: "Write" for name in frappe.get_all("Life Space", pluck="name")}  # system: the Brain user sees every space
	elif user and user != "Guest":
		member = frappe.qb.DocType("Life Space Member")
		for row in frappe.qb.from_(member).select(member.parent, member.access).where((member.user == user) & (member.parenttype == "Life Space")).run():  # system: the permission layer itself
			if row[1] == "Write" or row[0] not in out:
				out[row[0]] = row[1]
		for name in frappe.get_all("Life Space", filters={"owner_user": user}, pluck="name"):  # system: the permission layer itself
			out[name] = "Write"
	return out


def clear_cache():
	"""Forget the cached spaces and Vault switches, after a membership or a switch changes in the same request."""
	for fn in (_spaces_of, _vault_open):
		getattr(frappe.local, "request_cache", {}).pop(fn.__wrapped__, None)


def is_agent(user=None) -> bool:
	"""True for a user who acts only as an agent."""
	roles = frappe.get_roles(user or frappe.session.user)
	return "Life Agent" in roles and "Life Admin" not in roles and "Life User" not in roles


def is_admin(user=None) -> bool:
	user = user or frappe.session.user
	return user == "Administrator" or "Life Admin" in frappe.get_roles(user)


def has_app_permission():
	return bool(set(frappe.get_roles()) & {"Life Admin", "Life User", "Life Agent"}) or frappe.session.user == "Administrator"


def _in_list(spaces) -> str:
	return ", ".join(frappe.db.escape(s) for s in spaces)


def query_conditions(user=None, doctype=None):
	user = user or frappe.session.user
	if user == "Administrator":
		return ""
	spaces = user_spaces(user)
	if doctype in NO_AGENT_DOCTYPES and is_agent(user):
		return "1=0"
	if doctype == VAULT and is_agent(user):
		spaces = [s for s in spaces if s in vault_open_spaces()]
	if not spaces:
		return "1=0"
	cond = f"`tab{doctype}`.`space` in ({_in_list(spaces)})"
	if doctype == "Life Review":  # a review is its reviewer's own (set 8), whoever else shares the space
		cond += f" and `tabLife Review`.`user` = {frappe.db.escape(user)}"
	if doctype == "Life Wiki Change" and is_agent(user):
		closed = [s for s in spaces if s not in vault_open_spaces()]
		if closed:  # the before and after text of a sensitive page (set 6)
			cond += (f" and not (`tabLife Wiki Change`.`space` in ({_in_list(closed)}) and exists (select 1 from `tabLife Note` sn"
				" where sn.name = `tabLife Wiki Change`.`note` and sn.is_sensitive = 1))")
	if is_agent(user) and (doctype == "Life Area" or doctype in limits.AREA_DOCTYPES):  # an area the owner switched off for the agent (issue 85)
		cond += limits.area_condition(doctype, limits.blocked(user=user))
	if doctype in ("Life Note", "Life Index") and not is_agent(user):  # an agent works for the owner, so it reads their pages (the Vault's rules still apply)
		cond += page_condition(doctype, user)
	if doctype in ("Life Index", *SENSITIVE_DOCTYPES) and is_agent(user):
		closed = [s for s in spaces if s not in vault_open_spaces()]
		if closed and doctype == "Life Index":
			# Vault documents, sources a Vault document was made from (UX fixes, set 4), and sensitive items (set 6)
			cond += f" and not (`tabLife Index`.`vault_locked` = 1 and `tabLife Index`.`space` in ({_in_list(closed)}))"
		elif closed:
			sensitive = f"`tab{doctype}`.`is_sensitive` = 1"
			if doctype == "Life Inbox Item":
				sensitive = f"({sensitive} or ifnull(`tabLife Inbox Item`.`vault_document`, '') != '')"
			cond += f" and not ({sensitive} and `tab{doctype}`.`space` in ({_in_list(closed)}))"
	return cond


def hidden_pages(user: str) -> list[str]:
	"""The pages (not the wiki's) that are Private or Shared and that this user neither owns nor was shared with: usually none, and always few."""
	rows = frappe.get_all("Life Note", filters={"collection": ("!=", "Wiki"), "visibility": ("in", ("Private", "Shared")), "owner": ("!=", user)}, pluck="name", limit=0)  # system: the permission layer itself
	if not rows:
		return []
	mine = set(frappe.get_all("DocShare", filters={"share_doctype": "Life Note", "user": user, "read": 1}, pluck="share_name", limit=0))  # system: the permission layer itself
	return [n for n in rows if n not in mine]


def page_condition(doctype: str, user: str) -> str:
	"""Your pages are Private unless shared (issue 173): a page someone else owns is hidden unless it is for Everyone, or Shared with this user by Frappe's own
	sharing. The Brain's wiki pages are the space's. Ends in the SQL to add to a list's conditions: the few hidden names are left out, so a list of thousands
	of captures carries no per-row subquery."""
	hidden = hidden_pages(user)
	if not hidden:
		return ""
	names = _in_list(hidden)
	if doctype == "Life Index":
		return f" and not (`tabLife Index`.`ref_doctype` = 'Life Note' and `tabLife Index`.`ref_name` in ({names}))"
	return f" and `tabLife Note`.`name` not in ({names})"


def page_visible(doc, user: str) -> bool:
	"""The same rule for one page: its owner, anyone when it is for Everyone, and the people it is Shared with."""
	if doc.get("collection") == "Wiki" or (doc.get("visibility") or "Everyone") == "Everyone" or doc.owner == user or doc.is_new() or is_agent(user):
		return True
	return doc.visibility == "Shared" and bool(frappe.db.exists("DocShare", {"share_doctype": "Life Note", "share_name": doc.name, "user": user, "read": 1}))


def file_has_permission(doc, ptype=None, user=None, debug=False):
	"""A file attached to a Vault document is closed to agents while that space's switch is off, whoever uploaded it.
	The original of an inbox item stays readable to the agent that processes it, even when a Vault document was made from it."""
	user = user or frappe.session.user
	if user == "Administrator" or not is_agent(user):
		return True
	if doc.get("attached_to_doctype") == VAULT and doc.get("attached_to_name"):
		space = frappe.db.get_value(VAULT, doc.attached_to_name, "space")
		if space and vault_hidden(space, user):
			return False
	if doc.get("attached_to_doctype") in SENSITIVE_DOCTYPES and doc.get("attached_to_name"):
		# a file of an item marked sensitive (set 6); the agent processing an inbox item claimed it before it was marked
		row = frappe.db.get_value(doc.attached_to_doctype, doc.attached_to_name, ["space", "is_sensitive"], as_dict=True)
		if row and row.is_sensitive and vault_hidden(row.space, user):
			return False
	return True


# ---- agents and the Vault ----
VAULT = "Life Vault Document"


def vault_open_spaces() -> set:
	"""Spaces whose switch lets agents open Vault documents (agents_can_read_vault). Kept for the request."""
	return _vault_open()


@request_cache
def _vault_open() -> set:
	return set(frappe.get_all("Life Space", filters={"agents_can_read_vault": 1}, pluck="name"))  # system: the switch is read for every space


def vault_hidden(space, user=None) -> bool:
	"""True when the Vault of this space is closed to this user: an agent, in a space whose switch is off."""
	return is_agent(user) and space not in vault_open_spaces()


# Captures and notes a person can mark sensitive (UX fixes, set 6); Vault documents always are
SENSITIVE_DOCTYPES = ("Life Note", "Life Inbox Item", "Life Chat Log")


def vault_locked(doc) -> bool:
	"""A sensitive item: a Vault document, an index row of one, a source a Vault document was made from (UX fixes,
	set 4), or a capture or note marked sensitive (set 6). Each follows the Vault rules."""
	if doc.doctype == VAULT:
		return True
	if doc.doctype == "Life Index":
		return bool(doc.get("vault_locked")) or doc.get("ref_doctype") == VAULT
	if doc.doctype in SENSITIVE_DOCTYPES and doc.get("is_sensitive"):
		return True
	if doc.doctype == "Life Inbox Item":
		return bool(doc.get("vault_document"))
	return False


def sensitive_criterion(space, table, user=None):
	"""A criterion that leaves sensitive rows of a capture or note table out when the space's switch keeps them from the user
	(an agent); None when they are open."""
	return (table.is_sensitive == 0) if vault_hidden(space, user) else None


def vault_criterion(space, table, user=None):
	"""A criterion over a table of Life Index rows (`frappe.qb.DocType("Life Index")`) that leaves Vault rows, and sources of Vault
	documents, out when the Vault is closed to the user; None when it is open. Use it with a space on the same query."""
	if not vault_hidden(space, user):
		return None
	return (table.vault_locked == 0) & (table.ref_doctype != "Life Vault Document")


def _area_off(doc, user) -> bool:
	"""A record under an area the owner switched off for this agent (issue 85)."""
	if doc.doctype != "Life Area" and doc.doctype not in limits.AREA_DOCTYPES:
		return False
	area = doc.get("name") if doc.doctype == "Life Area" else doc.get("area")
	return bool(area) and area in limits.blocked(doc.get("space"), user)


def has_permission(doc, ptype=None, user=None, debug=False):
	user = user or frappe.session.user
	if user == "Administrator":
		return True
	if ptype == "delete" and is_agent(user):
		return False
	if doc.doctype in NO_AGENT_DOCTYPES and is_agent(user):
		return False
	if doc.doctype == "Life Review" and doc.get("user") and doc.user != user:
		return False  # a review is its reviewer's own (set 8)
	if doc.doctype == "Life Note" and not page_visible(doc, user):
		return False
	if doc.doctype == "Life Note" and ptype in ("write", "delete") and doc.get("collection") != "Wiki" and (doc.get("visibility") or "Everyone") != "Everyone" \
			and doc.owner != user and not doc.is_new():
		return False  # a page shared with you is yours to read, not to change
	if doc.doctype == "Life Wiki Change" and doc.get("note") and vault_hidden(doc.get("space"), user) \
			and frappe.db.get_value("Life Note", doc.note, "is_sensitive"):
		return False
	if doc.get("space") and vault_locked(doc) and vault_hidden(doc.space, user):
		return False
	space = doc.get("space")
	if not space:
		return True  # a new record with no space yet; validate requires one
	if is_agent(user) and ptype in (None, "read") and _area_off(doc, user):
		return False
	access = user_spaces(user).get(space)
	if not access:
		return False
	if ptype in ("write", "create", "delete", "submit", "cancel", "amend") and access != "Write":
		return False
	return True


def space_query_conditions(user=None, doctype=None):
	user = user or frappe.session.user
	if is_admin(user):
		return ""
	spaces = user_spaces(user)
	if not spaces:
		return "1=0"
	return f"`tabLife Space`.`name` in ({_in_list(spaces)})"


def space_has_permission(doc, ptype=None, user=None, debug=False):
	user = user or frappe.session.user
	if is_admin(user):
		return True
	if ptype not in ("read", "select", "report", "print", "email", "export"):
		return False
	return doc.name in user_spaces(user)


def event_query_conditions(user=None, doctype=None):
	user = user or frappe.session.user
	if user == "Administrator":
		return ""
	spaces = user_spaces(user)
	free = "ifnull(`tabEvent`.`life_space`, '') = ''"
	if not spaces:
		return f"({free})"
	return f"({free} or `tabEvent`.`life_space` in ({_in_list(spaces)}))"


def event_has_permission(doc, ptype=None, user=None, debug=False):
	user = user or frappe.session.user
	if user == "Administrator" or not doc.get("life_space"):
		return True
	if ptype == "delete" and is_agent(user):
		return False
	access = user_spaces(user).get(doc.life_space)
	if not access:
		return False
	if ptype in ("write", "create", "delete") and access != "Write":
		return False
	return True


def view_state_query_conditions(user=None, doctype=None):
	"""A saved list state belongs to one person. Nobody else lists it, the owner of the site included."""
	user = user or frappe.session.user
	if user == "Administrator":
		return ""
	if is_agent(user):
		return "1=0"
	return f"`tabLife View State`.`user` = {frappe.db.escape(user)}"


def view_state_has_permission(doc, ptype=None, user=None, debug=False):
	user = user or frappe.session.user
	if user == "Administrator":
		return True
	if is_agent(user):
		return False
	return not doc.get("user") or doc.user == user


def ask_query_conditions(user=None, doctype=None):
	"""Chat's threads are private to the person who asked, the site owner included. Agents see none."""
	user = user or frappe.session.user
	if user == "Administrator":
		return ""
	if is_agent(user):
		return "1=0"
	return f"`tabLife Ask Thread`.`user` = {frappe.db.escape(user)}"


def ask_has_permission(doc, ptype=None, user=None, debug=False):
	user = user or frappe.session.user
	if user == "Administrator":
		return True
	if is_agent(user):
		return False
	owner = doc.get("user")
	return not owner or owner == user


def mail_query_conditions(user=None, doctype=None):
	"""A person's mail accounts and searches are theirs alone, the site owner included. Agents read none: an agent reaches an inbox only through
	`lifeos.mail`, which names the person it acts for."""
	user = user or frappe.session.user
	if user == "Administrator":
		return ""
	if is_agent(user):
		return "1=0"
	return f"`tab{doctype}`.`user` = {frappe.db.escape(user)}"


def mail_has_permission(doc, ptype=None, user=None, debug=False):
	user = user or frappe.session.user
	if user == "Administrator":
		return True
	return not is_agent(user) and (not doc.get("user") or doc.get("user") == user)


# ---- helpers for API methods ----

def require_login():
	if frappe.session.user == "Guest":
		frappe.throw(_("Please log in."), frappe.PermissionError, title=_("Login required"))


def require_space(space, write=False):
	"""Stop unless the session user is a member of the space (with Write access when asked)."""
	require_login()
	if not space or not frappe.db.exists("Life Space", space):
		frappe.throw(_("Space not found."), frappe.PermissionError, title=_("Space not found"))
	if frappe.session.user == "Administrator":
		return space
	access = user_spaces().get(space)
	if not access or (write and access != "Write"):
		frappe.throw(_("You do not have access to this space."), frappe.PermissionError, title=_("No access to this space"))
	return space


def default_space(user=None):
	"""The user's own private space if they own one, else the site default if they belong to it, else any."""
	user = user or frappe.session.user
	spaces = user_spaces(user)
	if user == "Administrator" and not spaces:
		return frappe.db.get_single_value("Life Settings", "default_space")
	owned = frappe.db.get_value("Life Space", {"owner_user": user, "name": ("in", list(spaces) or [""])}, "name", order_by="creation asc")
	if owned:
		return owned
	default = frappe.db.get_single_value("Life Settings", "default_space")
	if default in spaces:
		return default
	return next(iter(spaces), None)


def resolve_space(space=None, write=False):
	"""Return the given space, or the user's default one, after checking membership."""
	space = space or default_space()
	if not space:
		frappe.throw(_("You are not a member of any space."), frappe.PermissionError, title=_("Not in any space"))
	return require_space(space, write=write)


def get_doc_checked(doctype, name, ptype="read", user=None):
	"""Load a record and stop unless the user (the session user by default) may `ptype` it. A Vault document closed to
	an agent is answered as if it did not exist. Jobs pass `user` instead of switching the session to it."""
	if user is None:
		require_login()
	doc = frappe.get_doc(doctype, name)
	if doctype == VAULT and vault_hidden(doc.space, user):
		raise frappe.DoesNotExistError(_("{0} {1} not found").format(_(doctype), name))
	if user is None:
		doc.check_permission(ptype)
	elif not frappe.has_permission(doctype, ptype, doc=doc, user=user):
		raise frappe.PermissionError(_("{0} may not {1} {2} {3}").format(user, _(ptype), _(doctype), name))
	return doc


# ---- the back office ----

def no_desk_redirect():
	"""before_request: a signed-in user without desk access (only Life User or Life Agent) who opens /app or /desk lands on /life.
	API and MCP calls are not pages and are not affected."""
	if not getattr(frappe.local, "request", None) or frappe.session.user in ("Guest", "Administrator"):
		return
	path = frappe.local.request.path or ""
	if not (path == "/app" or path.startswith("/app/") or path == "/desk" or path.startswith("/desk/")):
		return
	if frappe.get_cached_value("User", frappe.session.user, "user_type") == "System User":
		return
	from werkzeug.exceptions import HTTPException
	from werkzeug.utils import redirect

	raise HTTPException(response=redirect("/life", 302))


def validate_user_roles(doc, method=None):
	"""User.validate: an agent account stays an agent. Life Agent with Life User or Life Admin is refused."""
	roles = {r.role for r in doc.get("roles") or []}
	if "Life Agent" in roles and roles & {"Life User", "Life Admin"}:
		frappe.throw(_("A user cannot have Life Agent together with Life User or Life Admin. Agents and people are separate accounts: "
			"remove Life Agent, or remove the other Life role."), frappe.ValidationError, title=_("Agent role conflict"))
