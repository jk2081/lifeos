"""Issue 172: join each wiki page to the person, organisation, area or goal it is about.
`bench --site SITE execute lifeos.tools.join_brain_pages.run` prints a dry run and changes nothing; add `--kwargs "{'apply': True}"` to join. Safe to run twice."""
from lifeos.library import subject_pages


def run(apply=None):
	apply = bool(apply)
	out = subject_pages.merge_all(apply=apply)
	verb = "joined" if apply else "would join"
	for j in out["joined"]:
		print(f"{verb}: {j['title']} -> {j['doctype']} {j['name']} (links {j['links_moved']}, text {'taken' if j['takes_text'] else 'kept'})")
	for u in out["unmatched"]:
		print(f"no subject: {u['title']} ({u['page']})")
	if not apply:
		print("Dry run. Nothing changed. Add --kwargs \"{'apply': True}\" to join.")
	return out

