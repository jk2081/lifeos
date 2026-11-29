"""Issue 163: people with a company address and no organisation join the one organisation whose people write from the same domain. Leaves alone anyone who
has an organisation or a public domain. Safe to run again: a second run changes nothing."""
from lifeos.library import subjects


def execute():
	subjects.join_known_domains()
