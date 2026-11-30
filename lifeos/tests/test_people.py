"""Tests for people."""
import frappe

from lifeos.library import people, subjects
from lifeos.api import people as people_api, tasks, tools as tools_api, vault, wiki
from lifeos.tests.base import AGENT, FAMILY, LifeTestCase, OWNER, PRIVATE
from lifeos.tests.helpers import task


class TestPeople(LifeTestCase):
	def setUp(self):
		super().setUp()
		for dt in ("Life Note", "Life Person", "Life Task", "Life Inbox Item", "Life Chat Log"):
			frappe.db.delete(dt, {"space": PRIVATE})
		frappe.db.delete("Life Index", {"space": PRIVATE})

	def persons(self):
		return frappe.get_all("Life Person", filters={"space": PRIVATE}, pluck="full_name")

	def test_1_a_wiki_page_made_as_an_organisation_creates_or_links_a_life_person(self):
		self.as_user(AGENT)
		page = wiki.create_page(space=PRIVATE, title="i25 Mehi Motors Pvt Ltd", summary="Honda dealer", content_md="Our dealer.", about="Organisation")
		person = frappe.get_doc("Life Person", frappe.db.get_value("Life Note", page["name"], "person"))
		self.assertEqual((person.kind, person.full_name, person.wiki_page), ("Organisation", "i25 Mehi Motors Pvt Ltd", page["name"]))
		# a person already called that is linked, not duplicated
		self.as_user("Administrator")
		existing = self.make("Life Person", full_name="i25 Mr Rao", aliases="Rao ji, R. Rao").name
		self.as_user(AGENT)
		page2 = wiki.create_page(space=PRIVATE, title="Rao ji", summary="Our manager", content_md="x", about="Person")
		self.assertEqual(frappe.db.get_value("Life Note", page2["name"], "person"), existing)
		self.assertEqual(frappe.db.get_value("Life Person", existing, "wiki_page"), page2["name"])
		self.assertEqual(len(self.persons()), 2)
		self.assertRaises(frappe.ValidationError, wiki.create_page, space=PRIVATE, title="i25 other", summary="s", about="Dog")

	def test_2_the_patch_links_matching_pages_and_makes_no_duplicates(self):
		rao = self.make("Life Person", full_name="i25 Mr Rao").name
		a = self.make("Life Note", title="i25 Mr Rao", collection="Wiki", summary="Person · manager", content_md="x").name
		b = self.make("Life Note", title="i25 Kunal Industries Ltd", collection="Wiki", summary="A supplier", content_md="x").name
		c = self.make("Life Note", title="i25 Someone Unknown", collection="Wiki", summary="Person · a neighbour", content_md="x").name
		d = self.make("Life Note", title="i25 A concept", collection="Wiki", summary="An idea", content_md="x").name
		out = people.link_existing(PRIVATE)
		self.assertEqual((set(out["linked"]), set(out["created"])), ({a}, {b}))
		self.assertEqual([u[0] for u in out["undecided"]], [c])
		self.assertEqual(frappe.db.get_value("Life Note", a, "person"), rao)
		kunal = frappe.db.get_value("Life Note", b, "person")
		self.assertEqual(frappe.db.get_value("Life Person", kunal, "kind"), "Organisation")
		self.assertFalse(frappe.db.get_value("Life Note", d, "person"))
		before = sorted(self.persons())
		again = people.link_existing(PRIVATE)
		self.assertEqual((again["linked"], again["created"]), ([], []))
		self.assertEqual(sorted(self.persons()), before)

	def test_3_list_filters_by_kind_and_shows_the_line_and_the_last_mention(self):
		org = self.make("Life Person", full_name="i25 Acme Ltd", kind="Organisation").name
		self.make("Life Person", full_name="i25 Asha", kind="Person", organisation=org, role="Buyer")
		self.make("Life Note", title="i25 call", content_md="spoke to Asha today")
		rows = {r["title"]: r for r in people_api.list(space=PRIVATE)["rows"]}
		self.assertEqual(set(rows), {"i25 Acme Ltd", "i25 Asha"})
		self.assertEqual(rows["i25 Asha"]["line"], "Buyer · i25 Acme Ltd")
		self.assertEqual(rows["i25 Acme Ltd"]["people_count"], 1)
		self.assertEqual(rows["i25 Acme Ltd"]["letter"], "O")
		orgs = people_api.list(space=PRIVATE, kind="Organisation")
		self.assertEqual([r["title"] for r in orgs["rows"]], ["i25 Acme Ltd"])
		self.assertEqual(orgs["counts"], {"Person": 1, "Organisation": 1})
		self.assertEqual([r["title"] for r in people_api.list(space=PRIVATE, q="buyer")["rows"]], ["i25 Asha"])
		self.assertEqual(rows["i25 Asha"]["last"], None)  # the note names "Asha", not "i25 Asha"
		self.assertRaises(frappe.ValidationError, people_api.list, space=PRIVATE, kind="Dog")

	def test_4_a_person_page_lists_what_mentions_them_newest_first(self):
		asha = self.make("Life Person", full_name="Asha Rao", aliases="Ashu").name
		old = self.make("Life Note", title="i25 old note", content_md="met Asha Rao in May")
		frappe.db.set_value("Life Note", old.name, "creation", "2026-05-01 10:00:00")
		frappe.db.sql("update `tabLife Index` set record_date = '2026-05-01' where ref_name = %s", old.name)
		new = self.make("Life Note", title="i25 new note", content_md="Ashu sent the papers")
		self.make("Life Note", title="i25 Karaoke night", content_md="nothing about her")
		task = self.make("Life Task", title="i25 chase papers", status="Waiting", waiting_on="the bank", waiting_on_person=asha).name
		delegated = self.make("Life Task", title="i25 file return", status="Waiting", waiting_on_person=asha).name
		page = people_api.get(asha)
		refs = [m["ref"] for m in page["mentioned"]]
		self.assertEqual(set(refs), {"note:" + new.name, "note:" + old.name, "task:" + task, "task:" + delegated})
		self.assertEqual(refs[-1], "note:" + old.name)
		dates = [m["date"] for m in page["mentioned"]]
		self.assertEqual(dates, sorted(dates, reverse=True))
		how = {m["name"]: m["how"] for m in page["mentioned"]}
		self.assertEqual((how[task], how[delegated]), ("Waiting", "Waiting"))
		self.assertEqual(page["mentioned_total"], 4)
		self.assertEqual(page["aliases"], ["Ashu"])

	def test_5_an_organisation_page_lists_its_people_and_the_wiki_text(self):
		wikipage = self.make("Life Note", title="i25 Acme", collection="Wiki", summary="Organisation · supplier", content_md="Acme makes tea chests.").name
		org = self.make("Life Person", full_name="i25 Acme", kind="Organisation", wiki_page=wikipage).name
		a = self.make("Life Person", full_name="i25 Asha", organisation=org, role="Buyer").name
		page = people_api.get(org)
		self.assertEqual([p["name"] for p in page["people"]], [a])
		self.assertEqual(page["text"], "Acme makes tea chests.")
		self.assertEqual(people_api.get(a)["organisation"]["name"], org)
		self.assertNotIn("note:" + wikipage, [m["ref"] for m in page["mentioned"]])  # its own page is not a mention

	def test_6_rules_a_person_cannot_be_an_organisations_organisation_or_cross_spaces(self):
		person = self.make("Life Person", full_name="i25 P").name
		self.assertRaises(frappe.ValidationError, self.make, "Life Person", full_name="i25 Q", organisation=person)
		org = self.make("Life Person", full_name="i25 Org", kind="Organisation").name
		self.assertRaises(frappe.ValidationError, self.make, "Life Person", space="Test Shared", full_name="i25 R", organisation=org)

	def test_7_a_task_can_wait_on_a_person(self):
		asha = self.make("Life Person", full_name="i25 Asha").name
		t = self.make("Life Task", title="i25 task").name
		out = tasks.update(t, {"status": "Waiting", "waiting_on_person": asha})
		self.assertEqual((out["waiting_on_person"], out["waiting_on"]), (asha, "i25 Asha"))
		other = self.make("Life Person", space="Test Shared", full_name="i25 Elsewhere").name
		self.assertRaises(frappe.ValidationError, tasks.update, t, {"waiting_on_person": other})

	def test_8_the_family_user_sees_nothing_of_the_private_space(self):
		self.make("Life Person", full_name="i25 Secret")
		self.as_user(FAMILY)
		self.assertRaises(frappe.PermissionError, people_api.list, space=PRIVATE)

	def test_9_options_are_people_only_with_their_company_and_search_by_company_or_email(self):
		linc = self.make("Life Person", full_name="i136 Linc pens", kind="Organisation").name
		self.make("Life Person", full_name="i136 Rungamattee Tea", kind="Organisation")
		ravi = self.make("Life Person", full_name="i136 Ravi Singh", organisation=linc, email="ravi@linc.example").name
		self.make("Life Person", full_name="i136 Asha", email="asha@else.example")
		out = people_api.options(space=PRIVATE)
		self.assertEqual({r["kind"] for r in out["rows"]}, {"Person"})
		self.assertFalse(out["more"])
		row = next(r for r in out["rows"] if r["value"] == ravi)
		self.assertEqual((row["organisation"], row["email"]), ("i136 Linc pens", "ravi@linc.example"))
		self.assertEqual([r["label"] for r in people_api.options(space=PRIVATE, q="Linc pens")["rows"]], ["i136 Ravi Singh"])
		self.assertEqual([r["label"] for r in people_api.options(space=PRIVATE, q="asha@else")["rows"]], ["i136 Asha"])
		self.assertEqual(people_api.options(space=PRIVATE, q="Rungamattee")["rows"], [])  # a company with no people lists no one
		self.assertEqual([r["label"] for r in people_api.options(space=PRIVATE, kind="Organisation", q="Linc")["rows"]], ["i136 Linc pens"])

	def test_10_options_put_name_matches_before_company_matches_and_recent_people_first(self):
		org = self.make("Life Person", full_name="i136 Zed Traders", kind="Organisation").name
		self.make("Life Person", full_name="i136 Amar", organisation=org)
		self.make("Life Person", full_name="i136 Zed Person")
		self.assertEqual([r["label"] for r in people_api.options(space=PRIVATE, q="Zed")["rows"]], ["i136 Zed Person", "i136 Amar"])
		bob = self.make("Life Person", full_name="i136 Bob").name
		t = self.make("Life Task", title="i136 task").name
		tasks.update(t, {"status": "Waiting", "waiting_on_person": bob})
		self.assertEqual(people_api.options(space=PRIVATE)["rows"][0]["value"], bob)

	def test_11_options_have_no_silent_cap(self):
		for i in range(55):
			self.make("Life Person", full_name=f"i136 P{i:02d}")
		out = people_api.options(space=PRIVATE)
		self.assertEqual((len(out["rows"]), out["more"]), (50, True))
		hit = people_api.options(space=PRIVATE, q="P54")
		self.assertEqual([r["label"] for r in hit["rows"]], ["i136 P54"])  # past the first 50, found by typing
		self.assertEqual(people_api.options(space=PRIVATE, include=frappe.db.get_value("Life Person", {"full_name": "i136 P54", "space": PRIVATE}))["rows"][-1]["label"], "i136 P54")

	def test_12_the_vault_adds_a_person_through_the_same_check_as_the_tool(self):
		a = vault.add_person(space=PRIVATE, full_name="i142 Meera Shah", relation="Wife")
		again = vault.add_person(space=PRIVATE, full_name="  i142 MEERA   shah ")  # any case, any spacing
		self.assertEqual(again["name"], a["name"])
		self.assertEqual(frappe.db.count("Life Person", {"space": PRIVATE, "full_name": ("like", "i142 %")}), 1)
		out = tools_api.people_add("i142 meera shah", space=PRIVATE, asked_by="owner", owner_message="add Meera")
		self.assertEqual(out["person"], a["name"])  # the tool finds the person the Vault added, and the Vault one the tool added
		made = tools_api.people_add("i142 Dev Rao", space=PRIVATE, asked_by="owner", owner_message="add Dev")["person"]
		self.assertEqual(vault.add_person(space=PRIVATE, full_name="i142 Dev Rao")["name"], made)
		self.assertRaises(frappe.ValidationError, vault.add_person, space=PRIVATE, full_name=" ")

	def test_13_one_method_returns_what_the_library_page_and_the_drawer_both_show(self):
		org = self.make("Life Person", full_name="i142 Acme", kind="Organisation").name
		asha = self.make("Life Person", full_name="i142 Asha", organisation=org, role="Buyer", email="asha@example.com", phone="555", aliases="Ashu").name
		self.make("Life Person", full_name="i142 Ravi", organisation=org, role="Sales")
		t = self.make("Life Task", title="i142 chase quote", status="Waiting", waiting_on="Asha", waiting_on_person=asha).name
		linked = self.make("Life Note", title="i142 linked note", content_md="nothing in it that names anyone")
		subjects.link(PRIVATE, "Life Note", linked.name, "Life Person", asha)
		page = people_api.get(asha)
		# the Library's page
		self.assertEqual((page["title"], page["kind"], page["role"], page["aliases"], page["organisation"]["name"]), ("i142 Asha", "Person", "Buyer", ["Ashu"], org))
		self.assertIn("task:" + t, [m["ref"] for m in page["mentioned"]])
		self.assertIn("note:" + linked.name, [m["ref"] for m in page["mentioned"]])  # what was linked to them counts as a mention
		# the Drawer's layer
		self.assertEqual((page["email"], page["phone"]), ("asha@example.com", "555"))
		self.assertIsNone(page["brief"])
		self.assertIn(t, [x["name"] for x in page["open"]["tasks"]])
		self.assertEqual(page["related"][0]["name"], org)  # their organisation first
		company = people_api.get(org)
		self.assertEqual({p["name"] for p in company["related"]}, {asha, frappe.db.get_value("Life Person", {"full_name": "i142 Ravi"})})
		self.assertEqual([p["name"] for p in company["people"]], [p["name"] for p in company["related"]])


class TestAddressSuggestions(LifeTestCase):
	"""Issue 178: likely addresses for a person with none, from the owner's mail."""

	def setUp(self):
		super().setUp()
		for dt in ("Life Sender Sighting", "Life Person", "Life Link"):
			frappe.db.delete(dt, {"space": PRIVATE} if dt != "Life Link" else {"to_doctype": "Life Person", "from_doctype": "Life Sender Sighting"})
		self.n = 0

	def sight(self, address, name="", link=None):
		self.n += 1
		row = self.make("Life Sender Sighting", address=address, sender_name=name, thread_id=f"i178-{self.n}", seen_on=frappe.utils.add_days(frappe.utils.nowdate(), -self.n))
		if link:
			subjects.link(PRIVATE, "Life Sender Sighting", row.name, "Life Person", link)
		return row

	def suggest(self, person, channel="email"):
		return [r["value"] for r in tasks.address_suggest(person, channel, PRIVATE)["rows"]]

	def test_the_more_frequent_address_comes_first_and_no_reply_addresses_never_show(self):
		kunal = self.make("Life Person", full_name="i178 Kunal Minotra").name
		for _i in range(2):
			self.sight("kunal@one.example", link=kunal)
		self.sight("kunal.m@two.example", link=kunal)
		self.sight("noreply@one.example", "i178 Kunal Minotra", link=kunal)
		self.sight("notifications@x.example", "i178 Kunal Minotra")
		self.assertEqual(self.suggest(kunal), ["kunal@one.example", "kunal.m@two.example"])
		row = tasks.address_suggest(kunal, "email", PRIVATE)["rows"][0]
		self.assertEqual((row["count"], row["where"]), (2, ["From"]))

	def test_sightings_under_the_name_or_an_alias_count_without_a_link_and_the_owners_own_address_never_shows(self):
		frappe.db.delete("Life Mail Account", {"space": PRIVATE})
		ravi = self.make("Life Person", full_name="i178 Ravi Shah", aliases="i178 Ravi S").name
		self.sight("ravi@shah.example", "i178 ravi shah")
		self.sight("rs@alias.example", "i178 Ravi S")
		self.sight("someone@else.example", "i178 Someone Else")
		self.make("Life Mail Account", user=OWNER, provider="gmail", address="owner178@example.com", label="x", is_default=1)
		self.sight("owner178@example.com", "i178 Ravi Shah")
		self.assertEqual(sorted(self.suggest(ravi)), ["ravi@shah.example", "rs@alias.example"])
		frappe.db.delete("Life Mail Account", {"space": PRIVATE})

	def test_an_address_at_the_organisations_domain_ranks_above_a_gmail_one_seen_as_often(self):
		org = self.make("Life Person", full_name="i178 Rawjute", kind="Organisation").name
		self.make("Life Person", full_name="i178 Colleague", organisation=org, email="c@rawjute.example")
		meena = self.make("Life Person", full_name="i178 Meena Rao", organisation=org).name
		self.sight("meena.rao@gmail.com", link=meena)
		self.sight("meena@rawjute.example", link=meena)
		self.assertEqual(self.suggest(meena), ["meena@rawjute.example", "meena.rao@gmail.com"])
		self.assertTrue(tasks.address_suggest(meena, "email", PRIVATE)["rows"][0]["organisation"])

	def test_a_phone_in_a_signature_is_suggested_only_from_mail_of_that_person_and_need_says_who_lacks_what(self):
		asha = self.make("Life Person", full_name="i178 Asha Iyer", email="asha@x.example").name
		row = self.sight("asha@x.example", "i178 Asha Iyer")
		frappe.db.set_value("Life Sender Sighting", row.name, "snippet", "Thanks, Asha\nMobile +91 98765 43210")
		other = self.sight("zed@x.example", "i178 Zed")
		frappe.db.set_value("Life Sender Sighting", other.name, "snippet", "Call +91 90000 11111")
		self.assertEqual(self.suggest(asha, "whatsapp"), ["+919876543210"])
		self.assertEqual(tasks.address_need(asha, "email", PRIVATE)["missing"], False)
		need = tasks.address_need(asha, "whatsapp", PRIVATE)
		self.assertEqual((need["missing"], need["field"], need["who"]), (True, "phone", "i178 Asha Iyer"))

	def test_a_live_look_in_the_inbox_reads_headers_only_and_notes_where_the_address_was_seen(self):
		from unittest import mock

		frappe.db.delete("Life Mail Account", {"space": PRIVATE})
		self.make("Life Mail Account", user=OWNER, provider="gmail", address="owner178b@example.com", label="x", is_default=1)
		person = self.make("Life Person", full_name="i178 Dev Kapoor").name
		self.as_user(OWNER)

		def message(**heads):
			return {"id": "m1", "internalDate": "1793491200000", "payload": {"headers": [{"name": k.title(), "value": v} for k, v in heads.items()]}}

		class Client:
			asked = []

			def list_threads(self, query, page_token=None, max_results=100):
				self.asked.append(query)
				return {"threads": [{"id": "t1"}]}

			def get_thread(self, thread_id, fmt="full"):
				self.asked.append(fmt)
				return {"id": thread_id, "messages": [message(**{"from": "Jai <owner178b@example.com>", "to": "i178 Dev Kapoor <dev@kapoor.example>", "cc": "Other <o@x.example>"})]}

		client = Client()
		with mock.patch("lifeos.mail.adapter", return_value=mock.Mock(client=client)):
			rows = tasks.address_suggest(person, "email", PRIVATE, 1)["rows"]
		self.assertEqual([(r["value"], r["where"]) for r in rows], [("dev@kapoor.example", ["To"])])
		self.assertIn("metadata", client.asked)  # headers only
		frappe.db.delete("Life Mail Account", {"space": PRIVATE})
