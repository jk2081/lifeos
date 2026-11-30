"""Tests for today."""
from unittest import mock

import frappe
from frappe.utils import add_days, add_to_date, getdate, now_datetime, today

from lifeos.calendar import calendar_data
from lifeos.goals import cycles as rules, rhythms, year_plan as plan
from lifeos.api import calendar as cal, dashboard as dash, goals, tasks, today as today_api
from lifeos import permissions
from lifeos.tools import seed
from lifeos.tests.base import AGENT, LifeTestCase, OWNER, PRIVATE
from lifeos.tests.helpers import task


class TestTodayViews(LifeTestCase):
	def setUp(self):
		super().setUp()
		frappe.db.delete("Life Review", {"user": OWNER})
		frappe.db.sql("update `tabLife Cycle` set status='Planned' where space=%s and status='Active'", PRIVATE)
		self.year = getdate(today()).year
		self.clear()

	def tearDown(self):
		self.clear()
		super().tearDown()

	def clear(self):
		frappe.db.delete("Life Task", {"space": PRIVATE, "title": ("like", "i16 %")})
		frappe.db.delete("Life Goal", {"space": PRIVATE})
		frappe.db.delete("Life Cycle", {"space": PRIVATE, "title": ("like", "i16 %")})
		frappe.db.delete("Event", {"life_space": PRIVATE, "subject": ("like", "i16 %")})
		frappe.db.delete("Life Review", {"user": OWNER})

	def cycle(self, status="Active", start=None, title="i16 cycle"):
		return self.make("Life Cycle", title=title, start_date=start or add_days(today(), -21), status=status)

	def goal(self, title, area, cycle=None, **values):
		return self.make("Life Goal", title=title, area=area, cycle=cycle.name if cycle else None, horizon="12 weeks" if cycle else "Year", **values)

	def lane(self, out, area):
		return next((lane for lane in out["lanes"] if lane["area"] == area), None)

	# acceptance 3: a bar for each goal, with dates, in its area's lane
	def test_a_goal_is_a_bar_in_its_areas_lane(self):
		cycle = self.cycle()
		g = self.goal("i16 tea goal", self.areas["Tea"], cycle)
		annual = self.goal("i16 career goal", self.life["Career"], target_date=f"{self.year}-12-31")
		out = cal.year_plan(PRIVATE)
		tea = self.lane(out, self.areas["Tea"])
		self.assertTrue(tea, "a part has its own row")
		self.assertEqual(tea["part_of"], "Career")
		bar = next(b for b in tea["goals"] if b["name"] == g.name)
		# the bar covers its cycle
		self.assertEqual((bar["start"], bar["end"]), (str(cycle.start_date), str(cycle.end_date)))
		career = self.lane(out, self.life["Career"])
		self.assertIn(annual.name, [b["name"] for b in career["goals"]])
		self.assertNotIn(g.name, [b["name"] for b in career["goals"]], "a part's goal is not in the parent's row")

	# acceptance 3: finished and carried goals are grey and say so
	def test_finished_and_carried_goals_are_grey(self):
		cycle = self.cycle()
		done = self.goal("i16 done", self.life["Career"], cycle, outcome="Achieved")
		carried = self.goal("i16 carried", self.life["Career"], cycle, outcome="Carried")
		open_ = self.goal("i16 open", self.life["Career"], cycle)
		bars = {b["name"]: b for b in self.lane(cal.year_plan(PRIVATE), self.life["Career"])["goals"]}
		self.assertTrue(bars[done.name]["grey"] and bars[carried.name]["grey"])
		self.assertFalse(bars[open_.name]["grey"])
		self.assertTrue(bars[carried.name]["label"].endswith("carried"))

	# acceptance 4: an area that is off has no lane
	def test_an_area_that_is_off_has_no_lane(self):
		cycle = self.cycle()
		mind = self.life["Mind"]
		frappe.db.set_value("Life Area", mind, "is_on", 0)
		g = self.goal("i16 mind goal", mind, cycle)
		out = cal.year_plan(PRIVATE)
		self.assertIsNone(self.lane(out, mind))
		self.assertNotIn(g.name, [b["name"] for lane in out["lanes"] for b in lane["goals"]])
		frappe.db.set_value("Life Area", mind, "is_on", 1)
		self.assertTrue(self.lane(cal.year_plan(PRIVATE), mind))

	def test_reviews_count_from_the_week_of_setup(self):
		monday = getdate(today()) - frappe.utils.datetime.timedelta(days=getdate(today()).weekday())
		for weeks_ago in (1, 2, 4):
			start = add_days(monday, -7 * weeks_ago)
			frappe.get_doc({"doctype": "Life Review", "space": PRIVATE, "user": OWNER, "kind": "Weekly", "status": "Locked", "period_start": start,
				"period_end": add_days(start, 6), "locked_on": now_datetime(), "title": "i16 review", "tab_state": "{}"}).insert(ignore_permissions=True)
		with mock.patch.object(plan, "setup_date", return_value=add_days(monday, -21)):  # set up three weeks ago: the review of 4 weeks ago is before it
			reviews = cal.year_plan(PRIVATE)["reviews"]
		self.assertEqual((reviews["done"], reviews["total"]), (2, 4))
		ticks = {w["start"]: w for w in reviews["weeks"]}
		self.assertNotIn(str(add_days(monday, -28)), ticks, "no tick for a week before setup")
		self.assertTrue(ticks[str(add_days(monday, -7))]["done"])
		self.assertFalse(ticks[str(add_days(monday, -21))]["done"] or ticks[str(add_days(monday, -21))]["future"], "a week with no review is a miss")
		self.assertTrue(ticks[str(monday)]["future"], "the week that is running is not a miss")

	# acceptance 3 of issue 100
	def test_a_site_set_up_on_23_november_says_of_1_on_the_24th(self):
		with mock.patch.object(plan, "today", return_value="2026-11-24"), mock.patch.object(plan, "setup_date", return_value=getdate("2026-11-23")):
			reviews = cal.year_plan(PRIVATE)["reviews"]
		self.assertEqual((reviews["done"], reviews["total"], reviews["since"]), (0, 1, "2026-11-23"))
		self.assertEqual(reviews["weeks"][0]["start"], "2026-11-23")

	def test_setup_is_the_day_the_guide_was_finished_else_the_first_space(self):
		frappe.defaults.clear_user_default("lifeos_onboarding", OWNER)
		first = min(getdate(c) for c in frappe.get_all("Life Space", filters={"name": ("in", list(permissions.user_spaces()))}, pluck="creation"))
		self.assertEqual(plan.setup_date(PRIVATE), first)
		frappe.defaults.set_user_default("lifeos_onboarding", "done", OWNER)
		self.assertEqual(plan.setup_date(PRIVATE), getdate(today()))
		frappe.defaults.clear_user_default("lifeos_onboarding", OWNER)

	# acceptance 1 of issue 100
	def test_four_cycles_around_today(self):
		self.cycle(start="2026-11-17")
		with mock.patch.object(plan, "today", return_value="2026-11-24"):
			out = cal.year_plan(PRIVATE)
			back = cal.year_plan(PRIVATE, shift=-1)
		self.assertEqual(out["kind"], "cycle")
		cols = out["columns"]
		self.assertEqual([c["when"] for c in cols], ["past", "current", "future", "future"])
		self.assertEqual([c["label"].split(" · ")[0] for c in cols], ["Last cycle", "This cycle", "Next cycle", "The cycle after"])
		self.assertEqual(cols[1]["label"], "This cycle · week 2")
		self.assertEqual((cols[1]["start"], cols[1]["end"]), ("2026-11-17", "2027-02-08"))
		self.assertEqual(cols[0]["end"], "2026-11-16")
		self.assertEqual(cols[2]["start"], "2027-02-15")
		self.assertEqual(cols[3]["start"], str(rules.next_monday(cols[2]["end"])))
		self.assertEqual([c["when"] for c in back["columns"]], ["past", "past", "current", "future"])
		self.assertEqual(back["columns"][2]["start"], "2026-11-17")

	# acceptance 2 of issue 100
	def test_with_no_cycle_the_columns_are_quarters(self):
		with mock.patch.object(plan, "today", return_value="2026-11-24"):
			out = cal.year_plan(PRIVATE)
			later = cal.year_plan(PRIVATE, shift=1)
		self.assertEqual(out["kind"], "quarter")
		self.assertEqual([(c["start"], c["end"]) for c in out["columns"]], [("2026-10-01", "2026-12-31"), ("2027-01-01", "2027-03-31"), ("2027-04-01", "2027-06-30"), ("2027-07-01", "2027-09-30")])
		self.assertEqual([c["label"] for c in out["columns"]][:2], ["This quarter", "Next quarter"])
		self.assertEqual(later["columns"][0]["start"], "2027-01-01")

	def test_a_goals_deadline_is_marked_and_the_score_of_a_finished_cycle_shown(self):
		cycle = self.cycle()
		goal = self.goal("i16 dated", self.life["Career"], target_date=add_days(today(), 20))
		out = cal.year_plan(PRIVATE)
		bar = next(b for b in self.lane(out, self.life["Career"])["goals"] if b["name"] == goal.name)
		self.assertEqual(bar["deadline"], str(add_days(today(), 20)))
		self.assertEqual(out["columns"][1]["cycle"], cycle.name)

	def test_key_dates_are_one_dot_a_week(self):
		soon = add_days(today(), 10)
		calendar_data.add_yearly_date(PRIVATE, "i16 Anya", getdate(soon).day, getdate(soon).month, kind="Birthday")
		for title in ("i16 trip", "i16 exam"):
			frappe.get_doc({"doctype": "Event", "subject": title, "starts_on": f"{soon} 00:00:00", "all_day": 1, "event_type": "Public", "life_space": PRIVATE}).insert()
		frappe.get_doc({"doctype": "Event", "subject": "i16 stand-up", "starts_on": f"{soon} 10:00:00", "ends_on": f"{soon} 10:30:00", "event_type": "Public", "life_space": PRIVATE}).insert()
		week = next(w for w in cal.year_plan(PRIVATE)["key_weeks"] if w["start"] == str(plan.monday_of(soon)))
		self.assertEqual(week["count"], 3)
		self.assertEqual(sorted(i["title"] for i in week["items"]), ["i16 Anya", "i16 exam", "i16 trip"])
		self.assertTrue(all(i["ref"].split(":")[0] in ("event", "date") for i in week["items"]))

	def test_the_week_plan_lists_goal_work_and_the_top_three(self):
		cycle = self.cycle()
		goal = self.goal("i16 week goal", self.life["Career"], cycle)
		monday = getdate(today()) - frappe.utils.datetime.timedelta(days=getdate(today()).weekday())
		self.make("Life Task", title="i16 block", status="Open", area=self.life["Career"], goal=goal.name, scheduled_at=f"{add_days(monday, 1)} 09:00:00", duration_min=90)
		self.make("Life Task", title="i16 top", status="Open", area=self.life["Career"], is_top_three=1)
		out = cal.week_plan(PRIVATE, str(monday))
		self.assertEqual(out["goal_minutes"], 90)
		self.assertEqual(out["goals"][0]["goal"], goal.name)
		self.assertIn("i16 top", [t["title"] for t in out["top"]])
		self.assertEqual(out["score"]["week"], plan.rules.week_of(cycle, monday))
		self.assertEqual(cal.week_plan(PRIVATE, str(add_days(monday, 140)))["score"], None)

	# the API's day items are what Week and Month draw: events, due tasks and slots on their own dates
	def test_calendar_items_are_on_their_dates(self):
		due = add_days(today(), 1)
		self.make("Life Task", title="i16 due", status="Open", area=self.life["Career"], due_date=due)
		items = cal.get(PRIVATE, today(), str(add_days(today(), 3)))["items"]
		self.assertEqual([i["date"] for i in items if i["title"] == "i16 due"], [str(due)])


class TestTodayTasksOnly(LifeTestCase):
	def setUp(self):
		super().setUp()
		frappe.db.sql("update `tabLife Cycle` set status='Planned' where space=%s and status='Active'", PRIVATE)
		frappe.db.delete("Life Task", {"space": PRIVATE})
		self.cycle = self.make("Life Cycle", title="i55 cycle", start_date=add_days(today(), -21), status="Active")
		self.goals = [self.make("Life Goal", cycle=self.cycle.name, title=f"i55 goal {i}", sort_order=i, area=self.areas["Tea"],
			actions=[{"title": f"i55 lead {i}", "per_week": 2}]) for i in range(3)]

	def rows(self):
		return [r for g in today_api.get(space=PRIVATE)["next"]["groups"] for r in g["rows"]]

	def test_goals_and_lead_actions_are_not_rows(self):
		data = today_api.get(space=PRIVATE)
		titles = {r["title"] for r in self.rows()}
		self.assertFalse(titles & {g.title for g in self.goals} | titles & {g.actions[0].title for g in self.goals})
		self.assertFalse([r for r in self.rows() if r.get("type") not in ("task", "event")])
		self.assertEqual(data["no_plan"], 3)

	def test_a_planned_task_shows_with_its_goal_and_ticks_the_lead_action(self):
		goal = self.goals[0]
		task = self.make("Life Task", title=goal.actions[0].title, goal=goal.name, due_date=add_days(today(), 1 if rules.week_of(self.cycle) else 0))
		rows = [r for r in self.rows() if r["name"] == task.name]
		if not rows:  # due tomorrow is next week on a Sunday: plan it for today instead
			task.due_date = today()
			task.save()
			rows = [r for r in self.rows() if r["name"] == task.name]
		self.assertEqual(len(rows), 1)
		self.assertEqual(rows[0]["goal_title"], goal.title)
		self.assertEqual(today_api.get(space=PRIVATE)["no_plan"], 2)
		tasks.set_status(task.name, "Done")
		week = rules.week_of(self.cycle)
		ticks = frappe.db.get_value("Life Action Log", {"action_id": goal.actions[0].name, "week": week}, "count")
		self.assertEqual(ticks, 1)
		self.assertEqual(goals.grid(cycle=self.cycle.name, space=PRIVATE)["goals"][0]["actions"][0]["name"], goal.actions[0].name)

	def test_a_task_with_no_matching_lead_action_ticks_nothing(self):
		task = self.make("Life Task", title="i55 something else", goal=self.goals[1].name, due_date=today())
		tasks.set_status(task.name, "Done")
		self.assertFalse(frappe.db.count("Life Action Log", {"goal": self.goals[1].name}))

	def test_the_insights_list_has_no_duplicates_and_at_most_three(self):
		rows = [{"title": t} for t in ["Board call", "board  call", "Foxin", "Board call", "A", "B", "C"]]
		out = today_api.unique_insights(rows)
		self.assertEqual([r["title"] for r in out["rows"]], ["Board call", "Foxin", "A"])
		self.assertEqual(out["total"], 5)
		self.assertEqual(len(today_api.get(space=PRIVATE)["rail"]["insights"]) <= 3, True)


DAYS = ["Monday", "Tuesday", "Wednesday", "Thursday", "Friday", "Saturday", "Sunday"]


class TestBanners(LifeTestCase):
	@classmethod
	def setUpClass(cls):
		super().setUpClass()
		frappe.set_user("Administrator")
		s = frappe.get_single("Life Settings")
		cls.saved = (s.weekly_review_day, s.weekly_review_time)
		s.weekly_review_day, s.weekly_review_time = "Sunday", "18:00:00"
		s.save()
		frappe.conf.lifeos_test_clock = 1
		# a cycle whose week 11 starts on 2027-03-15 (it started on 2027-01-04)
		cls.cycle = frappe.get_doc({"doctype": "Life Cycle", "space": PRIVATE, "title": "ux6 cycle", "start_date": "2027-01-04",
			"end_date": "2027-03-28", "status": "Planned"}).insert().name

	@classmethod
	def tearDownClass(cls):
		frappe.set_user("Administrator")
		frappe.conf.lifeos_test_clock = 0
		s = frappe.get_single("Life Settings")
		s.weekly_review_day, s.weekly_review_time = cls.saved
		s.save()
		super().tearDownClass()

	def setUp(self):
		super().setUp()
		frappe.db.delete("Life View State", {"screen": rhythms.SCREEN})

	def banner(self, at):
		return rhythms.banner(PRIVATE, at)

	def test_weekly_review_from_its_time_until_skipped_or_done(self):
		self.assertIsNone(self.banner("2027-02-14 17:00:00"))  # a Sunday, before 18:00
		b = self.banner("2027-02-14 18:30:00")
		self.assertEqual((b["key"], b["occurrence"]), ("review", "review:2027-02-08"))
		self.assertIsNone(self.banner("2027-02-13 19:00:00"))  # Saturday
		rhythms.dismiss(b["occurrence"])
		self.assertIsNone(self.banner("2027-02-14 19:00:00"))
		self.assertEqual(self.banner("2027-02-21 19:00:00")["occurrence"], "review:2027-02-15")  # next week it is back
		# set 8: done once a review covering that week is locked
		frappe.get_doc({"doctype": "Life Review", "space": PRIVATE, "user": frappe.session.user, "status": "Locked", "period_start": "2027-02-15",
			"period_end": "2027-02-21", "locked_on": "2027-02-21 18:40:00", "went_well": "done"}).insert()
		self.assertIsNone(self.banner("2027-02-21 19:00:00"))

	def test_cycle_weeks_and_precedence(self):
		frappe.db.set_value("Life Cycle", self.cycle, "status", "Active")
		other = frappe.get_all("Life Cycle", filters={"space": PRIVATE, "status": "Active", "name": ("!=", self.cycle)}, pluck="name")
		for c in other:
			frappe.db.set_value("Life Cycle", c, "status", "Closed")
		self.assertEqual(self.banner("2027-03-16 10:00:00")["key"], "plan-next")  # week 11, a Tuesday
		self.assertEqual(self.banner("2027-03-23 10:00:00")["key"], "close")  # week 12
		self.assertEqual(self.banner("2027-03-21 19:00:00")["key"], "review")  # Sunday of week 11: the review comes first
		frappe.get_doc({"doctype": "Life Cycle", "space": PRIVATE, "title": "ux6 next", "start_date": "2027-04-05", "end_date": "2027-06-27",
			"status": "Planned"}).insert()
		self.assertIsNone(self.banner("2027-03-16 10:00:00"))

	def test_skip_through_the_api_and_agents_get_none(self):
		frappe.set_user(self.owner_user())
		self.assertIsNotNone(rhythms.banner(PRIVATE, "2027-02-14 18:30:00"))
		today_api.skip_banner("review:2027-02-08")
		self.assertIsNone(rhythms.banner(PRIVATE, "2027-02-14 18:30:00"))
		self.assertRaises(frappe.ValidationError, today_api.skip_banner, "anything")
		self.as_user(AGENT)
		self.assertIsNone(today_api.get(space=PRIVATE, at="2027-02-14 18:30:00")["banner"])

	def test_the_clock_moves_only_on_a_test_site(self):
		frappe.conf.lifeos_test_clock = 0
		try:
			self.assertEqual(getdate(rhythms.clock("2000-01-01 10:00:00")), getdate())
		finally:
			frappe.conf.lifeos_test_clock = 1
		self.assertEqual(str(rhythms.clock("2000-01-01 10:00:00"))[:10], "2000-01-01")
		self.assertEqual(add_days(getdate("2027-02-14"), 0).weekday(), DAYS.index("Sunday"))

	def owner_user(self):
		from lifeos.tests.base import OWNER

		return OWNER


class TestDashboard(LifeTestCase):
	"""Issue 123: the Today dashboard, one request for each view."""

	def setUp(self):
		super().setUp()
		self.clear()
		self.now = getdate(today())
		self.monday = add_days(self.now, -self.now.weekday())
		frappe.db.set_single_value("Life Settings", "week_starts_on", "Monday")
		frappe.db.set_single_value("Life Settings", "simple_mode", 0)
		frappe.db.sql("update `tabLife Cycle` set status='Planned' where space=%s and status='Active'", PRIVATE)  # the seeded cycle is out of the way
		self.cycle = self.make("Life Cycle", title="i123 cycle", start_date=add_days(self.monday, -21), status="Active")
		self.goal = self.make("Life Goal", title="i123 fit", cycle=self.cycle.name, area=self.areas["Tea"], horizon="12 weeks", sort_order=1,
			actions=[{"title": "Walk", "per_week": 2}], target_date=add_days(self.now, 10))
		goals.tick(self.goal.actions[0].name, 4, 1)  # this is week 4: half done
		goals.tick(self.goal.actions[0].name, 3, 2)

	def tearDown(self):
		self.clear()
		frappe.db.set_single_value("Life Settings", "simple_mode", 0)
		super().tearDown()

	def clear(self):
		frappe.set_user("Administrator")
		for dt in ("Life Proposal", "Life Inbox Item", "Life Rule", "Life Link", "Life Task", "Life Goal", "Life Cycle", "Life Habit", "Life Person"):
			frappe.db.delete(dt, {"space": PRIVATE})
		frappe.db.delete("Life Note", {"space": PRIVATE, "title": ("like", "i167 %")})
		frappe.set_user(OWNER)

	def capture(self, title, status="Done", hours=1, **kw):
		return frappe.get_doc({"doctype": "Life Inbox Item", "space": PRIVATE, "title": title, "source_type": "Email", "status": status,
			"received_on": add_to_date(now_datetime(), hours=-hours), **kw}).insert()

	def proposal(self, item, status="Pending", **kw):
		made = frappe.get_doc({"doctype": "Life Proposal", "space": PRIVATE, "inbox_item": item.name, "kind": "Note", "preview": "x", "payload": "{}", "status": "Pending", **kw}).insert()
		if status != "Pending":
			frappe.db.set_value("Life Proposal", made.name, "status", status)  # a decision goes through review.decide; this sets what it leaves
		return made

	def seed_brain(self):
		for i in range(3):
			self.capture(f"i123 own {i}")
		changed = self.capture("i123 changed")
		self.proposal(changed, "Accepted")  # the owner accepted it: it is not filed alone
		self.capture("i123 secret", is_sensitive=1)
		asks_you = self.capture("i123 asks", status="To Review")
		self.proposal(asks_you)
		self.proposal(asks_you)
		for check in (add_days(self.now, -2), add_days(self.now, 3), self.now):
			self.make("Life Task", title=f"i123 wait {check}", status="Waiting", waiting_on="Ekta", check_by=check)
		self.make("Life Rule", made_by="Brain", enabled=1, sender="a@b.com", action="Ask", learned_from="seed")
		for i in range(2):
			self.make("Life Task", title=f"i123 done {i}", status="Done", completed_on=self.now)

	def test_week_overview_has_the_four_cards_and_the_panels(self):  # acceptance 3
		self.seed_brain()
		self.make("Life Task", title="i135 later", status="Open", due_date=add_days(self.now, 2))
		out = dash.get("week", space=PRIVATE)
		cards = {c["key"]: c for c in out["cards"]}
		self.assertEqual(list(cards), ["done", "needs", "waiting", "filed"])
		self.assertEqual(cards["done"]["value"], 2)  # done counts tasks marked Done in the period
		self.assertEqual(cards["done"]["open"], "list:done-week")
		self.assertIn("still due", cards["done"]["sub"])
		self.assertEqual((cards["needs"]["value"], cards["needs"]["open"]), (2, "list:needs-you"))
		self.assertEqual((cards["waiting"]["value"], cards["waiting"]["parts"][0]["text"], cards["waiting"]["parts"][0]["open"]), (3, "1 late", "list:waiting-overdue"))
		self.assertEqual(cards["filed"]["value"], "67%")  # 4 of the 6 the Brain finished with: the changed one and the one asking are not alone
		line = {p["open"]: p["text"] for p in out["brain_line"]["parts"]}
		self.assertEqual(line["list:came-in"], "6 came in")
		self.assertEqual(line["list:filed-alone"], "4 filed alone")  # the sensitive one is counted, as the Activity list counts it
		self.assertEqual(line["list:needs-you"], "1 to you")
		self.assertEqual(line["list:rules"], "1 rules learned")
		self.assertEqual([p["key"] for p in out["panels"]], ["active", "waiting"])
		waiting = out["panels"][1]
		self.assertEqual(len(waiting["rows"]), 3)
		self.assertTrue(all(r["ref"].startswith("task:") for r in waiting["rows"]))
		self.assertEqual(waiting["more"], False)

	def test_most_active_ranks_pages_by_links_in_the_period(self):  # acceptance 3
		people = [frappe.get_doc({"doctype": "Life Person", "space": PRIVATE, "full_name": n, "kind": "Person"}).insert() for n in ("Ekta Jalan", "Ruchi")]
		for person, n in ((people[0], 1), (people[1], 3)):
			for i in range(n):
				task = self.make("Life Task", title=f"i135 link {person.name} {i}", status="Open")
				self.make("Life Link", from_doctype="Life Task", from_name=task.name, to_doctype="Life Person", to_name=person.name, link_text="x", origin="Brain")
		for view in ("week", "month", "year"):
			rows = {p["key"]: p for p in dash.get(view, space=PRIVATE)["panels"]}["active"]["rows"]
			self.assertEqual([(r["title"], r["sub"]) for r in rows], [("Ruchi", "3 tasks"), ("Ekta Jalan", "1 task")], view)

	def _link(self, person, doctype, name):
		self.make("Life Link", from_doctype=doctype, from_name=name, to_doctype="Life Person", to_name=person.name, link_text="x", origin="Brain")

	def _person(self, name, kind="Person", **kw):
		return self.make("Life Person", full_name=name, kind=kind, **kw)

	def test_most_active_counts_real_records_once_each(self):  # issue 167
		busy = self._person("I167 Busy")
		steady = self._person("I167 Steady")
		for i in range(9):
			self._link(busy, "Life Sender Sighting", f"sighting-{i}")  # bookkeeping: never counted
		self._link(busy, "Life Inbox Item", self.capture("i167 mail", status="Done").name)
		mails = [self.capture(f"i167 steady mail {i}", status="Done") for i in range(2)]
		for m in mails:
			self._link(steady, "Life Inbox Item", m.name)
		self._link(steady, "Life Inbox Item", mails[0].name)  # a record linked twice counts once
		self._link(steady, "Life Task", self.make("Life Task", title="i167 steady task", status="Open").name)
		rows = dash.most_active(PRIVATE, self.monday, add_days(self.monday, 6))
		self.assertEqual([(r["title"], r["what"]) for r in rows], [("I167 Steady", "2 emails · 1 task"), ("I167 Busy", "1 email")])

	def test_most_active_company_counts_its_peoples_records_once(self):  # issue 167
		org = self._person("I167 Org", kind="Organisation")
		a, b = self._person("I167 A", organisation=org.name), self._person("I167 B", organisation=org.name)
		shared = self.capture("i167 shared", status="Done")
		for p in (a, b, org):
			self._link(p, "Life Inbox Item", shared.name)
		self._link(a, "Life Task", self.make("Life Task", title="i167 a task", status="Open").name)
		by = {r["title"]: r["what"] for r in dash.most_active(PRIVATE, self.monday, add_days(self.monday, 6), 10)}
		self.assertEqual(by["I167 Org"], "1 email · 1 task")
		self.assertEqual(by["I167 A"], "1 email · 1 task")
		self.assertEqual(by["I167 B"], "1 email")

	def test_active_with_lists_the_records_by_kind_and_nothing_internal(self):  # issue 167
		person = self._person("I167 Pat")
		mail = self.capture("i167 pat mail", status="Done")
		task = self.make("Life Task", title="i167 pat task", status="Open")
		note = self.make("Life Note", title="i167 pat note", content_md="x")
		for dt, n in (("Life Inbox Item", mail.name), ("Life Task", task.name), ("Life Note", note.name), ("Life Sender Sighting", "none-1"), ("Life Proposal", "none-2")):
			self._link(person, dt, n)
		out = dash.list(f"active-with:{person.name}", "week", space=PRIVATE)
		self.assertEqual(out["title"], "I167 Pat · this week")
		self.assertEqual([g["key"] for g in out["groups"]], ["emails", "tasks", "notes"])
		self.assertEqual([(r["group"], r["ref"]) for r in out["rows"]], [("emails", f"inbox:{mail.name}"), ("tasks", f"task:{task.name}"), ("notes", f"note:{note.name}")])
		self.assertEqual(out["full_page"], f"/library/pages/Life Person/{person.name}")
		full = dash.list("active", "week", space=PRIVATE)
		self.assertEqual(full["rows"][0]["ref"], f"list:active-with:{person.name}")

	def test_week_goals_has_its_cards_and_panels(self):  # acceptance 3
		self.make("Life Task", title="i135 top", is_top_three=1, top_three_week=self.monday, status="Open", due_date=add_days(self.now, 2))
		self.make("Life Habit", title="i135 walk", days_per_week=7, tracked_from=add_days(self.now, -30))
		out = dash.get("week", space=PRIVATE, mode="goals")
		cards = {c["key"]: c for c in out["cards"]}
		self.assertEqual(list(cards), ["score", "top", "track", "habits"])
		self.assertEqual(cards["score"]["value"], "50%")
		self.assertIn("target 85%", cards["score"]["sub"])
		self.assertIn("last week 100%", cards["score"]["sub"])
		self.assertEqual([p["key"] for p in out["panels"]], ["goals", "goal-work"])
		self.assertEqual(out["panels"][0]["groups"][0]["rows"][0]["ref"], f"goal:{self.goal.name}")

	def goal_groups(self):
		return dash.get("week", space=PRIVATE, mode="goals")["panels"][0]["groups"]

	def test_goals_group_by_the_top_level_area_with_the_path_on_each_row(self):  # issue 174
		extra = seed.make_areas(PRIVATE, ["BTW", "Learn"], under={"Learn": "Mind"})
		focus = self.make("Life Area", area_name="i174 Ghillidary", parent_area=self.areas["Tea"], is_focus=1)
		self.make("Life Goal", title="i174 profit", area=focus.name, horizon="Year", sort_order=2, target_date=add_days(self.now, 100))
		self.make("Life Goal", title="i174 btw", area=extra["BTW"], horizon="Year", sort_order=3, target_date=add_days(self.now, 100))
		self.make("Life Goal", title="i174 learn", area=extra["Learn"], horizon="Year", sort_order=4, target_date=add_days(self.now, 100))
		self.make("Life Goal", title="i174 career itself", area=self.life["Career"], horizon="Year", sort_order=5, target_date=add_days(self.now, 100),
			also_in=[{"area": self.life["Mind"]}])
		groups = self.goal_groups()
		self.assertEqual([g["area"] for g in groups], ["Career", "Mind"])
		career = {r["title"]: r for r in groups[0]["rows"]}
		self.assertEqual(career["i174 profit"]["path"], "Tea › i174 Ghillidary")
		self.assertEqual(career["i174 btw"]["path"], "BTW")
		self.assertIsNone(career["i174 career itself"]["path"])
		self.assertEqual(career["i174 career itself"]["also_in"], "also in Mind")
		self.assertEqual([r["title"] for r in groups[0]["rows"]][0], "i174 career itself", "no path sorts first")
		self.assertEqual([r["title"] for r in groups[1]["rows"]], ["i174 learn"], "a goal also in Mind shows once, under Career")

	def test_a_goal_reads_progress_and_date_the_same_way_everywhere(self):  # issue 174
		self.make("Life Goal", title="i174 no progress", area=self.areas["Tea"], horizon="Year", sort_order=2, target_date="2027-12-31")
		rows = {r["title"]: r for g in self.goal_groups() for r in g["rows"]}
		self.assertEqual(rows["i174 no progress"]["sub"], "by 31 Dec 2027")
		self.assertRegex(rows["i123 fit"]["sub"], r"^\d+% · by \d{1,2} [A-Z][a-z]{2} \d{4}$")
		for r in rows.values():
			self.assertNotRegex(r["sub"] or "", r"\d{4}-\d{2}-\d{2}")

	def test_waiting_on_me_counts_tasks_someone_asked_for_and_names_the_oldest(self):  # issue 164
		sarwan = self.make("Life Person", full_name="Sarwan Rao", kind="Person")
		kunal = self.make("Life Person", full_name="Kunal Minotra", kind="Person")
		self.make("Life Task", title="i164 pay", status="Open", due_date=self.now, asked_by=sarwan.name, asked_on=add_days(self.now, -6))
		self.make("Life Task", title="i164 order", status="Open", due_date=self.now, asked_by=kunal.name, asked_on=add_days(self.now, -2))
		self.make("Life Task", title="i164 own", status="Open", due_date=self.now)
		card = {c["key"]: c for c in dash.get("day", space=PRIVATE)["cards"]}["asked"]
		self.assertEqual((card["label"], card["value"], card["sub"], card["tone"]), ("People waiting on me", 2, "oldest 6 days · Sarwan", "warn"))
		plate = dash.get("day", space=PRIVATE)["panels"][0]["rows"]
		self.assertEqual([r["mark"] for r in plate[:2]], ["for Sarwan Rao · 6 days", "for Kunal Minotra · 2 days"])  # those others wait on, oldest first, then the rest
		self.assertIsNone(plate[2]["mark"])

	def test_waiting_on_me_is_not_amber_before_four_days(self):
		sarwan = self.make("Life Person", full_name="Sarwan Rao", kind="Person")
		self.make("Life Task", title="i164 pay", status="Open", due_date=self.now, asked_by=sarwan.name, asked_on=add_days(self.now, -3))
		card = {c["key"]: c for c in dash.get("day", space=PRIVATE)["cards"]}["asked"]
		self.assertIsNone(card["tone"])

	def test_the_done_card_always_opens_a_list(self):
		self.make("Life Task", title="i164 due", status="Open", due_date=self.now)
		for view in ("day", "week", "month", "year"):
			card = {c["key"]: c for c in dash.get(view, space=PRIVATE)["cards"]}["done"]
			self.assertEqual(card["value"], 0)
			self.assertTrue(card["open"], view)
		opened = dash.list("still-due", "week", space=PRIVATE)
		self.assertIn("i164 due", [r["title"] for r in opened["rows"]])

	def test_a_waiting_task_is_on_the_plate_from_its_check_by_or_every_day_when_starred(self):
		from lifeos.tasks import stars

		later = self.make("Life Task", title="i164 later", status="Waiting", waiting_on="Prerna", check_by=add_days(self.now, 3))
		due = self.make("Life Task", title="i164 due", status="Waiting", waiting_on="Prerna", check_by=self.now)
		rows = dash.get("day", space=PRIVATE)["panels"][0]["rows"]
		self.assertEqual([(r["kind"], r["title"]) for r in rows if r.get("kind")], [("check", "Check on Prerna: i164 due")])
		stars.toggle(later.name, True)
		rows = dash.get("day", space=PRIVATE)["panels"][0]["rows"]
		self.assertEqual([(r["kind"], r["title"]) for r in rows if r.get("kind")], [("check", "Check on Prerna: i164 due"), ("waiting", "Waiting on Prerna: i164 later")])
		stars.toggle(later.name, False)
		self.assertNotIn(later.name, [r.get("task") for r in dash.get("day", space=PRIVATE)["panels"][0]["rows"]])
		self.assertTrue(due.name)

	def test_a_starred_task_comes_first_on_the_plate_and_an_agent_cannot_star(self):
		from lifeos.tasks import stars

		a = self.make("Life Task", title="i164 a", status="Open", due_date=self.now)
		b = self.make("Life Task", title="i164 b", status="Open", due_date=self.now)
		stars.toggle(b.name, True)
		plate = dash.get("day", space=PRIVATE)["panels"][0]["rows"]
		self.assertEqual([r["task"] for r in plate[:2]], [b.name, a.name])
		self.assertTrue(plate[0]["starred"])
		frappe.set_user(AGENT)
		with self.assertRaises(frappe.PermissionError):
			stars.toggle(a.name, True)
		frappe.set_user(OWNER)

	def test_the_waiting_panel_is_six_lines_and_the_rest_counted(self):
		for i in range(9):
			self.make("Life Task", title=f"i123 wait {i}", status="Waiting", waiting_on="Ekta", check_by=add_days(self.now, 1 + i % 5))
		waiting = dash.get("week", space=PRIVATE)["panels"][1]
		self.assertEqual((len(waiting["rows"]), waiting["more"]["n"]), (6, 3))
		self.assertEqual(waiting["more"]["open"], "list:waiting")

	def test_the_lists_hold_what_the_numbers_count(self):
		self.seed_brain()
		needs = dash.list("needs-you", "week", space=PRIVATE)["rows"]
		self.assertEqual(len(needs), 2)
		past = dash.list("waiting-overdue", "week", space=PRIVATE)["rows"]
		self.assertEqual(len(past), 1)
		self.assertEqual(len(dash.list("waiting", "week", space=PRIVATE)["rows"]), 3)
		self.assertEqual(len(dash.list("waiting-due", "day", space=PRIVATE)["rows"]), 2)  # check-by today or past
		self.assertEqual(len(dash.list("rules", "week", space=PRIVATE)["rules"]), 1)
		filed = dash.list("filed-alone", "week", space=PRIVATE)["rows"]
		self.assertEqual(len(filed), 4)
		self.assertTrue(all(r["ref"].startswith("inbox:") for r in filed))
		self.assertEqual(len(dash.list("done-week", "week", space=PRIVATE)["rows"]), 2)
		self.assertRaises(frappe.ValidationError, dash.list, "nonsense", "week", space=PRIVATE)

	def test_a_sensitive_item_is_counted_and_never_named(self):
		self.capture("i123 payslip", is_sensitive=1)
		rows = dash.list("filed-alone", "week", space=PRIVATE)["rows"]
		self.assertEqual([r["title"] for r in rows], ["A sensitive item"])
		self.assertNotIn("payslip", frappe.as_json(dash.get("week", space=PRIVATE)))

	def test_filed_alone_compares_with_the_month_before(self):
		last_month = getdate(add_days(self.now.replace(day=1), -3))
		for i in range(2):
			self.capture(f"i123 old {i}", received_on=f"{last_month} 10:00:00")
		self.proposal(self.capture("i123 old changed", received_on=f"{last_month} 10:00:00"), "Accepted")
		self.capture("i123 now")
		sub = {c["key"]: c for c in dash.get("week", space=PRIVATE)["cards"]}["filed"]["sub"]
		self.assertEqual(sub, "up from 67% in " + dash.SHORT[last_month.month - 1])

	def test_day_overview_counts_the_real_tasks_and_lists_your_plate(self):  # acceptance 1
		from frappe.utils import getdate as gd

		on = gd(self.now)
		end = dash.bounds("week", on)[1]
		overdue = self.make("Life Task", title="i135 overdue", status="Open", due_date=add_days(on, -2))
		today_tasks = [self.make("Life Task", title=f"i135 today {i}", status="Open", due_date=on) for i in range(5)]
		later = [add_days(on, 1), add_days(on, 1)] if end > on else []  # Sunday has no days left in the week
		for d in later:
			self.make("Life Task", title="i135 later", status="Open", due_date=d)
		self.make("Life Task", title="i135 waits", status="Waiting", waiting_on="Ekta", due_date=on)  # not the owner's to do
		day = dash.get("day", space=PRIVATE)
		cards = {c["key"]: c for c in day["cards"]}
		self.assertEqual(list(cards), ["due", "asked", "waiting", "done"])
		self.assertEqual(cards["due"]["value"], 6)  # the overdue one counts
		self.assertEqual(cards["due"]["open"], "list:plate")
		if later:
			self.assertEqual(cards["due"]["sub"], "2 more this week")
		for c in day["cards"]:
			self.assertNotIn("empty", c)
		plate = day["panels"][0]
		self.assertEqual([p["key"] for p in day["panels"]], ["plate", "needs"])
		self.assertEqual(plate["rows"][0]["task"], overdue.name)  # overdue first
		self.assertEqual({r["task"] for r in plate["rows"][1:]}, {t.name for t in today_tasks})
		self.assertTrue(all(r["checkable"] for r in plate["rows"]))
		self.assertEqual(len(dash.list("plate", "day", space=PRIVATE)["rows"]), 6)

	def test_your_plate_puts_the_top_three_first_and_stops_at_eight(self):
		for i in range(9):
			self.make("Life Task", title=f"i135 p{i}", status="Open", due_date=self.now)
		top = self.make("Life Task", title="i135 top", is_top_three=1, top_three_week=self.monday, status="Open", due_date=self.now)
		plate = dash.get("day", space=PRIVATE)["panels"][0]
		self.assertEqual((len(plate["rows"]), plate["more"]["n"], plate["more"]["open"]), (8, 2, "list:plate"))
		self.assertEqual((plate["rows"][0]["task"], plate["rows"][0]["accent"]), (top.name, True))

	def test_done_counts_for_the_period_and_the_lists_open(self):
		self.seed_brain()
		day = {c["key"]: c for c in dash.get("day", space=PRIVATE)["cards"]}
		self.assertEqual((day["done"]["value"], day["done"]["open"]), (2, "list:done-week"))  # Day shows Done this week (issue 164)
		self.assertEqual(len(dash.list("done-day", "day", space=PRIVATE)["rows"]), 2)
		self.assertEqual(len(dash.list("done-year", "day", space=PRIVATE)["rows"]), 2)

	def test_month_and_year_overview_have_their_cards_and_panels(self):  # acceptance 3
		self.seed_brain()
		person = frappe.get_doc({"doctype": "Life Person", "space": PRIVATE, "full_name": "Ekta Jalan", "kind": "Person"}).insert()
		month = dash.get("month", space=PRIVATE)
		self.assertEqual([c["key"] for c in month["cards"]], ["done", "needs", "waiting", "filed"])
		self.assertEqual([p["key"] for p in month["panels"]], ["active", "waiting"])
		year = dash.get("year", space=PRIVATE)
		cards = {c["key"]: c for c in year["cards"]}
		self.assertEqual(list(cards), ["done", "came", "people", "filed"])
		self.assertEqual(cards["came"]["value"], 6)  # inbox items captured in the year
		self.assertEqual((cards["people"]["value"], cards["people"]["open"]), (1, "/library/people"))
		self.assertEqual([p["key"] for p in year["panels"]], ["active", "by-month"])
		self.assertEqual(year["panels"][1]["rows"][0]["sub"], "2 done")
		self.assertTrue(person.name)

	def test_goals_day_month_and_year_have_their_cards_and_panels(self):  # acceptance 3
		self.seed_brain()
		self.make("Life Task", title="i123 top", is_top_three=1, top_three_week=self.monday, status="Done", completed_on=self.now)
		day = dash.get("day", space=PRIVATE, mode="goals")
		self.assertEqual([c["key"] for c in day["cards"]], ["top", "habits", "score", "work"])
		self.assertEqual([p["key"] for p in day["panels"]], ["top", "habits"])
		self.assertEqual(day["cards"][0]["value"], "1 of 3")
		month = dash.get("month", space=PRIVATE, mode="goals")
		self.assertEqual([c["key"] for c in month["cards"]], ["score", "plan", "due", "reviews"])
		self.assertEqual([p["key"] for p in month["panels"]], ["weeks", "goals-due"])
		self.assertTrue(any(r["accent"] for r in month["panels"][0]["rows"]))  # the current week
		year = dash.get("year", space=PRIVATE, mode="goals")
		self.assertEqual([c["key"] for c in year["cards"]], ["year-goals", "cycle", "reviews", "habits"])
		self.assertEqual([p["key"] for p in year["panels"]], ["goals", "cycles"])
		self.assertEqual(year["cards"][1]["sub"], "week 4 of 12")
		self.assertEqual(year["panels"][1]["rows"][0]["ref"], f"list:cycle:{self.cycle.name}")
		self.assertEqual(len(dash.list(f"cycle:{self.cycle.name}", "year", space=PRIVATE)["rows"]), 1)
		self.assertEqual(dash.list(f"week-work:{self.monday}", "month", space=PRIVATE)["title"], f"Week of {dash._short(self.monday)}")

	def test_goals_is_a_mode_only_once_a_goal_exists(self):  # acceptance 2
		self.clear()
		out = dash.get("week", space=PRIVATE, mode="goals")
		self.assertEqual((out["goals"], out["mode"]), (False, "overview"))  # no goal: back to Overview
		self.assertEqual([c["key"] for c in out["cards"]], ["done", "needs", "waiting", "filed"])
		self.make("Life Goal", title="i135 goal", area=self.areas["Tea"], horizon="Year", target_date=add_days(self.now, 30))
		out = dash.get("week", space=PRIVATE, mode="goals")
		self.assertEqual((out["goals"], out["mode"]), (True, "goals"))
		self.assertEqual([p["key"] for p in out["panels"]], ["goals", "goal-work"])
		frappe.db.set_single_value("Life Settings", "simple_mode", 1)
		out = dash.get("week", space=PRIVATE, mode="goals")
		self.assertEqual((out["goals"], out["mode"]), (False, "overview"))  # simple mode hides goals

	def test_the_dashboard_has_no_schedule_coming_up_or_key_dates_panel(self):  # #132
		for view in dash.VIEWS:
			keys = [p["key"] for p in dash.get(view, space=PRIVATE)["panels"]]
			for gone in ("schedule", "coming", "key-dates"):
				self.assertNotIn(gone, keys, view)
		self.assertRaises(frappe.ValidationError, dash.list, "coming-up", "week", space=PRIVATE)

	def test_the_mode_is_remembered_for_each_person(self):  # #132
		frappe.defaults.clear_user_default(dash.MODE_KEY)
		self.assertEqual(dash.remembered_mode(), "overview")  # Overview opens by default (#135)
		dash.set_mode("goals")
		self.assertEqual(dash.remembered_mode(), "goals")
		self.assertEqual(frappe.defaults.get_user_default(dash.MODE_KEY), "goals")
		dash.set_mode("calendar")
		self.assertEqual(dash.remembered_mode(), "calendar")
		frappe.set_user("family@lifeos.test")
		self.assertEqual(dash.remembered_mode(), "overview")  # another person has their own
		frappe.set_user(OWNER)
		self.assertRaises(frappe.ValidationError, dash.set_mode, "sideways")
		frappe.defaults.clear_user_default(dash.MODE_KEY)

	def test_year_months_count_key_dates_and_name_the_next_ones(self):  # #132
		from lifeos.api import calendar as cal

		cal.add_important_date(space=PRIVATE, title="i132 key", day=self.now.day, month=self.now.month)
		out = cal.year_months(space=PRIVATE, year=self.now.year)
		self.assertEqual(len(out["months"]), 12)
		m = out["months"][self.now.month - 1]
		self.assertGreaterEqual(m["count"], 1)
		self.assertTrue(any("i132 key" in k["title"] for k in m["next"]))

	def test_an_empty_space_shows_every_card_as_a_number(self):
		self.clear()
		for mode in ("overview", "goals"):
			for view in dash.VIEWS:
				out = dash.get(view, space=PRIVATE, mode=mode)
				for c in out["cards"]:
					self.assertNotIn("empty", c, f"{view} {c['key']}")
					self.assertIsNotNone(c["value"], f"{view} {c['key']}")
				for p in out["panels"]:
					self.assertNotIn("empty", p, f"{view} {p['key']}")

	def test_the_dashboard_is_for_people_and_reads_a_bounded_number_of_queries(self):
		self.seed_brain()
		for view in dash.VIEWS:
			with self.assertQueryCount(90):
				dash.get(view, space=PRIVATE)
		self.as_user(AGENT)
		self.assertRaises(frappe.PermissionError, dash.get, "week", space=PRIVATE)
