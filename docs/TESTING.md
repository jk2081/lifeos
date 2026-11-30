# Testing lifeos-v2

How lifeos-v2 is tested, and why. It is built on what v1 taught us. `docs/ARCHITECTURE.md` describes the layers this page refers to. `docs/TESTS.md` stays the index of tests by place.

## What v1 taught us

v1 has 996 unit tests and about 456 acceptance checks. Every feature has at least one of each. That was the right floor. It was not enough.

The numbers, from the last 100 CI runs on pull requests (to 30 November 2026):

- 37 passed, 43 failed, 19 were cancelled.
- A run took 17 minutes at the median and 21 at the 90th percentile.
- 71 of the 382 commits since 20 November were CI fixes. About one commit in five was repairing tests, not building.

The lessons:

1. **Tests checked that a thing existed, not that it was right.** The re-sort in #164 passed its tests and guessed "copied" for almost everything on live data. Accepting one guess dropped a real task. "Same as" showed a raw record ID. The owner found both, not CI.
2. **Judgment was tested on tidy examples.** The skills had recorded examples, but they were short and clean. Real mail is long, forwarded, half in Hindi and full of signatures. The Brain's mistakes lived there.
3. **Time broke tests.** TODAY.9 failed on a Sunday. Week, month and cycle logic read the real clock.
4. **Some checks were flaky.** TODAY.30 and TODAY.73 failed and passed on the same code. Each one stopped the runner and cost a human.
5. **Newer issues outdated older checks.** After #173, LIBRARY.17, .21, .26, .44, REVIEW.13 and PHONE.2 tested a design that no longer existed. Fixing them took CI rounds. Some of those rounds then found real bugs (LIBRARY.15 let an agent edit My notes; GOALS.18 Undo; GOALS.53 upload 403). A real bug and an outdated check looked the same.
6. **Checks were tied to layout.** TODAY.98 broke when the plate cut at eight rows. The check counted rows on screen, not records.
7. **Known failures became normal.** Four search-index unit tests failed on main for weeks and were accepted as "known". After that, a red run meant nothing.
8. **Test helpers had bugs.** `has_column` was cached, so one test added a column twice. Helpers are code and need the same care.
9. **The slow, broad layer carried too much.** The acceptance walk took most of CI time. It was also where most failures were, and the hardest place to see why.
10. **Patches met live data for the first time on the live site.** The Amit Mukherjee join was checked by a dry run only because the owner asked for one.

What worked, and stays: tests against a real database (`IntegrationTestCase`); the fake AI and fake mail; guards for copy-paste, raw controls and unused API; Frappe's semgrep scan; screenshots on failure; running only the changed places on the Mac; the bounded-query load test; permission tests that try to read another space through REST.

## The rules

1. **Test meaning, not presence.** A test states what the owner would see and why it is right. "The card exists" is not a test. "A forwarded invoice from Sarwan lands in BTW › Finance, not in Tea" is.
2. **Most tests sit at the narrowest layer that can catch the bug.** The registry, the gate, queries and connectors are tested in Python, fast. The browser walk proves only that screens are wired to them.
3. **Nothing reads the real clock.** Every test runs at a fixed time. Code asks `lifeos.core.clock.now()`, which tests set.
4. **No known failures on main.** A test that fails on main is fixed or deleted the same day. Skipping one needs an issue number in the skip reason and is removed within a week.
5. **A flaky check is a bug.** See the policy below.
6. **When an issue changes behaviour, it changes the checks for that behaviour in the same pull request.** The issue lists them. A CI-fix round may not edit a check's expectation; it may fix code, or stop and say the check looks outdated.
7. **Judgment is tested with evals, not unit tests.** Skills have examples, and examples are scored.
8. **Every change that touches stored data is tried on a copy of real data first.**
9. **Helpers and fakes are tested too.** A fake that drifts from the real service hides bugs.

## Tests by layer

| Layer | What is tested | How | Where |
| --- | --- | --- | --- |
| Records and memory | DocType rules, saving through `frappe.get_doc`, patches | Unit, real database | `lifeos/tests/` |
| Spaces and permissions | A user sees only their spaces; a guest sees only the items shared with them; personal sources never leak into a team space | Unit, plus a REST sweep (below) | `test_spaces.py` |
| Named queries | Each query returns the right rows for each role, stays within its query budget, and respects the slice | Unit, golden data | `test_queries.py` |
| Tool registry and gate | Every tool is registered with a tier; the gate checks permissions, then rules, then ask or go, then logs with Undo, then the cost cap | Unit, table-driven over every tool | `test_gate.py` |
| Connectors | Each connector meets the connector contract; the fake and the real one give the same shape | Contract tests run against the fake and against recorded replies | `test_connectors.py` |
| Skills (judgment) | The Brain, rules, filing, drafting | Evals: examples and replays, scored | `evals/` |
| Page recipes | A recipe is valid; each block binds to a named query; Undo restores the page | Unit | `test_pages.py` |
| Apps | Tasks and Goals register through the app contract only; the core runs with them removed | Unit in each app's repo, plus one install test | each repo |
| Design system | Components in `@lifeos/ui` in both themes; contrast | Component tests and screenshot diffs | `frontend/tests/` |
| Screens | A screen loads, calls only `queries.run` and `tools.call`, and the main path works | Short acceptance walk | `tools/acceptance/` |

### The gate

The gate is where a mistake costs most, so it has the strictest tests.

- **Every registered tool is tested.** A test lists the registry and fails if any tool has no tier, no Undo for tier 2 and 3, or no test case.
- **Tier 4 never runs.** Not with a rule, not with the owner's yes, not from an outside agent.
- **Tier 2 and 3 ask unless a rule says go.** A test runs each one with no rule, with a matching rule, and with a rule for another person, area or space.
- **Order matters.** A test proves a rule cannot grant what Frappe permissions refuse, and the cost cap stops a tool the rules allowed.
- **Every action is logged and can be undone.** A test calls each tool, then Undo, and checks the record is back as it was.
- **Other Frappe sites stay read-only.** Connector tests prove the ERP and Raven connectors have no write path, and that submit, cancel and delete are never called.

### Spaces

Spaces are in v2 from the first issue, so isolation is tested from the first issue.

- A **REST sweep** logs in as a member of space A and tries every DocType and every whitelisted method against space B. Every one must refuse. It runs in CI on every pull request. A new DocType or method is in the sweep automatically.
- A **personal source** (the owner's mail) is never readable by another member, even through a page, a search result, a count or an AI answer. The AI test asks the chat agent, as a member, about the owner's mail and checks the answer and the model's input.
- A **guest** reads and comments on one item and nothing next to it.

### Connectors

Each source (Gmail, Outlook, Google Calendar, Microsoft calendar, Raven, ERP sites) has:

- **A fake** with the same interface as the real one, kept in `lifeos/connectors/<name>/fake.py`.
- **Recorded replies**: real responses, with names, addresses and content replaced, saved in `fixtures/<name>/`. The contract test runs against both the fake and the recordings. If they differ in shape, the test fails.
- **No real network in CI.** A test that reaches the internet fails.
- **A live check by hand**, only on the bench, only with a test account, before a connector ships. It is listed in the issue and never runs against the owner's accounts.

## Judgment: evals

A skill is tested by what it decides. v1 had examples; v2 scores them.

- **Each skill has an eval set** in `evals/<skill>/`: inputs and the right answer. Inputs are real in shape (long threads, forwards, signatures, mixed language, attachments) with personal details replaced.
- **The set grows from the owner's corrections.** When the owner changes a decision, that case is added (with details replaced). The same mistake should not come back.
- **Each run is scored** (for filing: right area, right part, right person, asked when it should have asked). The score is kept. A change to a skill may not lower it.
- **Evals run on a schedule and when a skill changes, not on every pull request.** They call a real model and cost money. The fake AI covers the plumbing on every pull request.
- **A replay** runs a skill over a month of anonymised real input and reports what it would have done. Before a skill change ships, the replay is compared with the last one. Big shifts are read by a person. This is how #164 would have been caught: "copied" on 90% of items is visible in one line.

## Time

- One clock, `lifeos.core.clock`. Tests set it with `freeze_time` or the clock's own helper.
- Week, month, cycle and review logic is tested at known hard dates: a Sunday, a Monday, the last day of a month, 29 February, the first and last week of a cycle, midnight in Kolkata, a calendar event across midnight.
- The acceptance walk runs at a fixed date, set on the bench before it starts.

## Real data: dry runs

Every patch and every bulk change (re-file, merge, join, delete) has a dry run that prints what it would change, and touches nothing.

- It runs first on the bench, over a copy of real data with personal details replaced.
- Before it runs on the live site, the owner runs the dry run there and reads it. Then the real run.
- A patch with no dry run does not merge.
- Bulk changes run in small batches and are undoable.

## Screens: a shorter walk

The v1 walk tested logic through the browser. In v2 the logic is tested below, so the walk gets short.

- **Each screen has a few checks:** it loads, its main path works, it has no console errors, and it calls only `queries.run` and `tools.call`.
- **Checks find things by role and label, not by position or count on screen.** "The plate shows Sarwan's task", not "row 3".
- **Two widths (390 and 1440) and two themes.** Screenshots of each screen are compared with the last accepted ones; a change over a small threshold is shown in the pull request for the owner to accept.
- **Target: under 10 minutes for the whole walk in CI.**

## Flaky checks

- CI reruns a failed check once (the runner already does this, #185).
- A check that passes on rerun is written to `flaky.log` with the run, and an issue is opened.
- It is fixed or deleted within three days. Until then it is quarantined: it runs, it is reported, it does not block.
- Common causes from v1, to rule out first: waiting on time instead of on the page; depending on test order; reading the real clock; shared records between tests.

## CI

The jobs stay: Guards, Scan, unit tests, the walk. The order changes so the cheap ones fail first.

1. **Guards and Scan.** Under 2 minutes.
2. **Unit tests**, split by layer. Under 8 minutes. Includes the REST sweep and the gate tests.
3. **Connector contract tests.** Under 2 minutes.
4. **The walk**, only if 1–3 pass. Under 10 minutes.

**Budget: under 15 minutes for a pull request.** A job over its time fails and says so. Evals and replays run on a schedule and post their score.

**A failure says what broke in one line**, with the check, the expected and the found value, and a screenshot for screens. The runner's CI-fix round gets that line first.

## On the Mac and in the runner

- `scripts/test.sh <layer>` runs one layer; `--changed` runs only the tests for the files changed.
- The runner runs the changed layers before pushing, so CI is a second look, not the first.
- The whole walk still refuses to run under the runner.

## What every issue carries

An issue lists, before it is built:

- the tests it adds, by layer;
- the checks it changes or deletes, and why (rule 6);
- eval cases, if it changes a skill;
- a dry run, if it changes stored data;
- the gate cases, if it adds a tool.

`docs/ISSUE_RULES.md` gets these as rules when v2 building starts.

## What we drop from v1

- Acceptance checks that test logic the unit tests already cover. They move down a layer or go.
- Counts of rows on screen.
- "Known" failures.
- Tests that only check a thing exists.
