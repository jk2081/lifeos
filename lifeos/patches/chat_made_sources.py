"""Issue 162: what Chat already made lists the chat it came from. Every run of a chat records what it wrote in the tool results of its Flow Session (the
`done_list`, each line with its Life Agent Action); the page, note, task, person or event of a line that made or changed one gets the chat as its source.
Safe to run again: a source that is there is not added twice."""
import json

import frappe

from lifeos.ai import chat
from lifeos.library import chat_source

MADE = {"pages.create": ("Life Note", "page"), "pages.update": ("Life Note", "page"), "notes.save": ("Life Note", "note"), "tasks.add": ("Life Task", "task"),
	"people.add": ("Life Person", "person"), "events.add": ("Event", "event")}  # the tool of the log row -> the record it made and the key of its name in the result


def execute():
	for thread in frappe.get_all("Life Ask Thread", filters={"flow_session": ("is", "set")}, fields=["name", "flow_session"], limit=0):  # system: a one-off patch over every space
		for run in frappe.get_all("Flow Run", filters={"session": thread.flow_session}, pluck="name", order_by="creation asc", limit=0):  # system: a one-off patch
			for line in chat._done_lines(run, thread.flow_session):
				add_line(thread.name, line)


def _load(text: str | None) -> dict:
	try:
		return json.loads(text or "{}")
	except ValueError:  # a result cut at 900 characters
		return {}


def add_line(thread: str, line: dict) -> bool:
	"""The chat becomes a source of the record a done line names, when the line was a write Chat makes. Returns whether it added one."""
	row = frappe.db.get_value("Life Agent Action", line["undo"], ["params", "result"], as_dict=True) if line.get("undo") else None
	if not row:
		return False
	made = MADE.get(_load(row.params).get("tool"))
	name = made and _load(row.result).get(made[1])
	if not name or not frappe.db.exists(made[0], name):
		return False
	try:
		return chat_source.add(made[0], name, thread)
	except frappe.ValidationError:  # a page that no longer saves is left as it is
		frappe.clear_messages()
		return False
