"""Ask tool: save a page you write (issue 107; one kind of page from issue 173). `notes.save` is the old name of `pages_save`: both make the same page."""
import frappe
from frappe import _

from lifeos.tools import actions


def save(title: str, body: str, area: str | None = None, part: str | None = None, space: str | None = None, source_system: str | None = None, asked_by: str | None = None,
		owner_message: str | None = None, goal: str | None = None, person: str | None = None) -> dict:
	"""Save `body` (Markdown), for example a summary you wrote, as a page called `title`, filed under an `area` (and a `part`), a `goal` or a `person`, by their names.
	It is Private to the owner until they share it. At least one of area, goal or person is needed."""
	return actions.write("notes.save", space, {"title": title, "body": body, "area": area, "part": part, "goal": goal, "person": person}, source_system, owner_message, asked_by)


def _save(space: str, title: str, body: str, area: str | None = None, part: str | None = None, goal: str | None = None, person: str | None = None) -> tuple[str, dict, dict | None]:
	from lifeos.api import library

	if not (title or "").strip():
		frappe.throw(_("A page needs a title."), title=_("Page needs a title"))
	if not (area or goal or person):
		frappe.throw(_("File the page under an area, a goal or a person."), title=_("Page needs a place"))
	where = actions.area_of(space, area, part)
	goal_name = _find(space, "Life Goal", "title", goal) if goal else None
	person_name = _find(space, "Life Person", "full_name", person) if person else None
	if goal_name and not where:
		where = frappe.db.get_value("Life Goal", goal_name, "area")
	note = library.save(space=space, title=title, content_md=body or "", area=where, goal=goal_name, person=person_name)
	return (_("Saved page {0}").format(note["title"]), {"note": note["name"], "title": note["title"], "area": where, "goal": goal_name, "person": person_name},
		{"delete": [["Life Note", note["name"]]]})


def _find(space: str, doctype: str, field: str, value: str) -> str:
	name = frappe.db.get_value(doctype, {"space": space, "name": value}) or frappe.db.get_value(doctype, {"space": space, field: value}, order_by="creation asc")
	if not name:
		frappe.throw(_("There is no {0} called {1} in this space.").format(_(doctype.replace("Life ", "").lower()), value), frappe.DoesNotExistError, title=_("Not found"))
	return name
