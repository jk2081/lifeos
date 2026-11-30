# Tests by place

Unit tests are in `lifeos/tests/test_<place>.py` (run one with `scripts/test.sh test_goals`; the set-up several modules share is in `base.py` and `helpers.py`). Acceptance checks are in `tools/acceptance/<place>.mjs`, numbered by place (`TODAY.3`): `node tools/acceptance.mjs --only=TODAY` runs a place, `--only=TODAY.3` one check, `--part=today` a place with the clean-up (one job of CI). Every feature has at least one unit test and one acceptance check, listed here under its place. New tests go into the file of their place (`docs/ISSUE_RULES.md`); keep this page in step.

## Unit tests

| File | What it covers |
| --- | --- |
| `test_capture.py` | A capture arriving: items, claiming, results and review decisions, files stored once, re-filing, the item page, the phone's captures, email forwarded to the email-in address, the rules of a capture saved through `frappe.get_doc`, files read on the server before any model (`TestReadLocally`) |
| `test_chat.py` | Chat everywhere (issue 120: `TestChatEverywhere`: ID numbers found by patterns and only the last four kept, a PAN image saved to the Vault with the model's input holding no number, one question when whose card it is cannot be told, other files to the Brain, a file not the person's own refused, the mic turns speech into text on the server with no model, a note on the open event, "cancelled" deleting the event in Google after the owner's own message while an agent that asks first only waits, files saved with no model). an answer never shows a bracketed note `[word: …]` or a bare record ID (stripped once, one Error Log entry, links kept). Chat on Flow (issue 119): `chat.send` starts the thread's Flow Session and a run with the scope and the open record, writes one usage row and refuses at the cap; the tools' Vault ("1 sensitive document"), space and scope rules; the Done list with Undo; citations that keep their numbers; the patch that moves old Ask threads; the deleted modules |
| `test_brain.py` | The Brain (a task filed in an area is offered a goal also in that area): summaries as data, asks to the plate or the waiting pile, learnt routes, a close as a proposal (`TestSummaryLines`, issue 118; `TestLooksDone`, issue 130: Looks done, Confirm, Not yet, closing by itself after three confirmations, a new date moves the check date); who processes a capture, Needs you, Activity, Sources (one list of the five sources in use and the site setting for more, a calendar's count, a page each, a source's confidence and readers, Try it, videos over 500 MB), old items, Reset (now Settings > Data), Someday, the wiki and its rules, chat imports, task areas |
| `test_skills.py` | The skills engine and every built-in skill (a Task proposal has no priority, issue 160; `TestRules`, issue 117: recent decisions as examples, rules before any model, the same correction twice makes a rule, built-in rules, most specific first, the rules API, a source's page, Not needed twice and Always ask): runner, examples, lessons, versions, the source skills' one template (sections, base then channel then kind, Rules saved as versions), the one gateway for model calls (cost and caps), Ask, insights (and an insight's snooze rule) |
| `test_goals.py` | Goals (opening on All open with no cycle, Year goals and their 12-week goals in This cycle, counts rolling up the tree, goals also in other places; the goal page carries the cycle's weeks for its own grid; count labels in `frontend/tests/plural.test.js`): cycles, the grid, habits, Month goals, goals serving goals, readings, edit and "Done when", focuses, horizons, Someday, the Goals list on the shared query-builder machinery (filters, order, tabs, Group By), the rules of a goal saved through `frappe.get_doc`, the goals components in one folder that reach the server only through `frontend/src/data/goals.js` |
| `test_tasks.py` | Tasks: quick add, lists, filters and views, All tasks, No goal, the Outbox, tab counts, the Someday rule of a task saved through `frappe.get_doc`; handing off (`TestHandOff`, issue 130; a missing email or phone given in the hand-off is validated, saved once with Undo and never over an existing one, issue 178: track, draft and send with the fake Google, WhatsApp as a link, a person with a user in the space assigned, the default check date, nudges, the waiting list's groups and a person's owed items); a task refuses a company as Waiting on (person); the simpler task card (`TestSimpleTaskCardPatch`, issue 160: the patch that turns `delegated_to` into a tracked hand-off and `Carried` into Open, Take back, carrying only moves the date) |
| `test_today.py` | Today: tasks only, rhythm banners, the Week, Month and Year views; the dashboard (`TestDashboard`, issue 123: `dashboard.get` for each view with its cards and panels, the Brain line, coming up in six lines and the rest counted, the lists a number opens, a sensitive item counted and never named, filed alone against the month before and not counting what the owner changed, Overview's cards and Your plate on a seeded day (#135), Goals as a mode only once a goal exists and never in simple mode, Most active counting distinct real records once each and opening the week with them (#167), an empty space showing numbers and no empty text, a bounded number of queries, people only) |
| `test_review.py` | The weekly, monthly and 12-week reviews, the review components in one folder that reach the server only through `frontend/src/data/review.js` |
| `test_library.py` | Library (`TestPages`: pages that build themselves, issue 111: an email linked to a known person and their organisation, a page made on a reply thread with Undo, a proposal after three emails, no page for a promotion, "same company" merging and adding the alias, the daily briefs with sources and no Vault text, AI usage and the cap, per-user pins capped at seven, a wrong link taken off, Your notes kept): notes, the vault, search (Frappe's Global Search over the whole app: events, goals, people, comments, space rules, install), the graph, Everything, files, the sensitive mark, files searched by their text with the person and date filters, one file opened (`TestFilesSearch`, issue 177: text found with its line and names first, a transcript, a sensitive file's text unmatched for an agent, the person and date filters, 10,000 files in under a second), the item, Brain and Library components that reach the server only through `frontend/src/data/{item,brain,library}.js`, one item view for the pane |
| `test_people.py` | People and organisations (`TestAddressSuggestions`, issue 178: likely addresses from sightings and a read-only look at the inbox, most frequent first, no-reply and the owner's own never shown, the organisation's domain first, phones from signatures), the person page and its mentions, the person picker's options (people only, company and email search, name matches first, recent first, no silent cap), one way to add a person (the Vault and the tool share the duplicate check) and one read for a person that the Library page and the Drawer both use |
| `test_settings.py` | The data model, areas, rhythms, the first run and the guide, the setup ladder (seven levels, the AI key one of them, a source counts however it was connected), one space, the AI provider (another Anthropic-compatible service, real error reasons, unpriced models, Test connection), Google Calendar connected, read and written through `connections` |
| `test_updater.py` | Updates: who may ask, the check against a temporary repository, the runner's steps and rollback, a target not on the remote, one runner at a time, Update now; the checks before anything changes (restart and restore without a person), only the restart failing (Needs restart, Restart now), a failed step's command, exit code and output, the restore through the site's own user, the installed commit read from git and an update to it refused |
| `test_permissions.py` | Spaces and members, a REST read (`/api/v2/document/...`) of another space's task refused and its list cut to the user's space, what each kind of user sees, every read and every write refusing another space's records, the scan guard (`get_all` in the API, `ignore_permissions` anywhere with a `# system:` reason), no library or experimental folder kept without an import, no cache in `frappe.local`, input types, every `frappe.throw` titled, the conventions of every whitelisted method, navigation, the router, no old code left |
| `test_calendar.py` | The calendar, reading Google Calendar, writing events and goal blocks to it, notes on events (Comments), Hide in Life OS |
| `test_gmail.py` | Gmail and Microsoft through Life OS: connect (both providers, the return address to add, Google's error, an abandoned sign-in cleaned up, which case a search with no inbox is), Microsoft's adapter, merged search across providers, live search (one inbox or many, one query shape, the person's own inboxes only, the search log, attachments stored once), the daily digest, Ask's mail tools, Ask's tools (read a period page by page, the daily digests, save an attachment, make pages and people, save notes and tasks, each write logged with Undo, an agent's switches, a long read run in the background, a question with choices, File buttons named for what they file) |
| `test_agents.py` | What an agent calls: `file_job`, the context card and index, the weekly wiki check, the connector (report, pull, confirm), the owner's changes, an agent's switches and the areas it may read |
| `test_load.py` | The load test at the size of section 4b (each dashboard view under the target, issue 123); no loose module at the top of `lifeos/`; at most 30 raw `frappe.db.sql` calls, each with a reason, and at most 10 silenced SQL-injection findings; no component, page or `App.vue` calls `api(`; every `.vue` file is imported or routed |

## Skills

Every skill the app ships has a unit test, and `SETTINGS.38` opens Brain > Skills, finds the card of each built-in skill and runs Test on it: the recorded examples of the skills that have them must pass.

| Skill | Unit test | Acceptance |
| --- | --- | --- |
| `process-capture` | `test_brain.TestRouting`, `test_brain.TestLooksDone`, `test_skills.TestExamples` | `SETTINGS.38`, `TODAY.73` |
| `hand-off` | `test_tasks.TestHandOff`, `test_skills.TestExamples` | `BRAIN.77`, `TODAY.73` |
| `guess-area` | `test_brain` (task areas), `test_skills.TestNewSkillsExamples` | `SETTINGS.38` |
| `tidy-backlog` | `test_skills.TestTidyBacklog` | `SETTINGS.38` |
| `plan-week` | `test_skills.TestPlanWeek` | `SETTINGS.38` |
| `notice` | `test_skills.TestNotice` | `SETTINGS.38` |
| `define-goal` | `test_skills.TestDefineGoal` | `SETTINGS.38` |
| `key-date` | `test_calendar.TestKeyDates`, `test_skills` (examples) | `SETTINGS.38`, `TODAY.58` |
| `reflect` | `test_review` (Reflect), `test_skills.TestNewSkillsExamples` | `SETTINGS.38` |
| `ask` (shown as Chat) | `test_chat.TestChatTools`, `test_chat.TestChat` | `SETTINGS.38` |
| `check-wiki` | `test_agents.TestWeeklyCheck` | `SETTINGS.38` |
| `ingest-email` (was `triage-email`) | `test_gmail.TestDigest`, `test_skills.TestSourceSkills` | `SETTINGS.38`, `BRAIN.46` to `BRAIN.48` |
| one assistant: the owner's requests through an agent, the gate, `tasks_add`/`events_add`, Activity's Assistant rows, the name and the failed job | `test_agents.TestOneAssistant`, `test_permissions.TestOnlyTheOwnerIsTheOwner` | `BRAIN.73`, `SETTINGS.45`, `SETTINGS.46` |
| Chat finishes, reopens and merges tasks, each with Undo (`finish_task`, `reopen_task`, `merge_tasks`) | `test_agents.TestFlow` | `TODAY.82` |
| Chat writes a message to a person and sends it only on Send or yes (`message`, `send_message`, `edit_message`; the draft card) | `test_agents.TestMessageDrafts` | `TODAY.83` |
| Goals by area on Today groups by the top-level area, path on each row, "also in", one way to write progress and date | `test_today.TestDashboard` | `TODAY.108` |
| Chat about this starts a new chat about the record, earlier chats about it are one line above the composer, and a thread always opens at its last message | `test_chat.TestChat` | `TODAY.104`, `TODAY.105`, `TODAY.106` |
| What Chat makes lists the chat it came from: a page or note gets a Sources row, a task, person or event a Chat link; a deleted chat reads "A chat (deleted)"; the patch fills it in for earlier runs | `test_agents.TestMadeInChat` | `LIBRARY.59`, `TODAY.97` |
| A person with a company address joins the one organisation whose people write from that domain (new, seen again, added in Chat, by the patch), with Undo; Everything says Organisation and Person · organisation | `test_library.TestJoinByDomain` | `LIBRARY.60` |
| A request to the owner is sorted four ways (plate, for, waiting, copied) or asked about; `for` names who asked, `copied` makes links and no task, the owner's answer makes the record and a skill correction; stars (Frappe's Like); the People waiting on me and I'm waiting on cards (issue 179: Me, Them, No one; FYI; Not doing; no blind Accept; Undo); a waiting task on Today from its check-by or when starred; FYI in a person's Mentions | `test_brain.TestRoutes` (the better guesses, the re-guess patch, no blind Accept, Undo), `test_skills.TestRoutesOfCapture`, `test_today.TestDashboard` | `TODAY.98`, `REVIEW.24`, `REVIEW.30`, `LIBRARY.61` |
| the lifeos skill names every agent tool (`lifeos.api.tools`, `chats.relay`, `chats.report`) | `test_agents.TestSkillNamesAgentTools` | none (no screen) |
| Notes and pages are one kind: the patch (dry run, nothing lost, second run changes nothing), a page is Private until shared through Frappe's sharing, a shared page is read-only to the person it is shared with, your pages of a goal and a person, the old save names | `test_library.TestYourPages` | `LIBRARY.64`, `GOALS.85` |
| Files: search inside files (name first, then the text read from them and a transcript, one marked line), a sensitive file's text unmatched for an agent, open one in the Drawer, filters by type, area, person and date kept in the address, 10,000 files paged in the database | `test_library.TestFilesSearch` | `LIBRARY.65`, `LIBRARY.66` |
| A goal's People are worked out from tasks, hand-offs and filed emails, most involved first; a pin stands alone and un-pin removes it; a person's goals read the same links | `test_goals.TestGoalPeople` | `GOALS.85`, `LIBRARY.64` |
| A sender linked to exactly one goal is a clue for the Brain; one in three goals gives none; the Brain never pins | `test_brain.TestGoalClue` | |
| The Brain's page lives on its subject: the merge (dry run, links moved, note archived, second run changes nothing), the wiki pass and `wiki.get_page`/`update_page` on the one store, Correct this | `test_library.TestBrainPagesLiveOnSubjects` | `LIBRARY.62`, `LIBRARY.63`, `TODAY.107` |
| relayed conversations (`chats.relay`) in Chat's History | `test_library.TestRelayedChat` | `BRAIN.74` |
| the agent connector (`agent/connector/`) | `test_agents.TestConnector` | `BRAIN.49` to `BRAIN.51` |
| Google through Life OS: acts, switches, the log and undo | `test_agents.TestGoogleActs`, `test_gmail.TestMailSearch`, `test_gmail.TestMailSearch` | `BRAIN.52` to `BRAIN.54` |
| Microsoft inboxes: Graph adapter, merged search, attachments, replies, the digest, connect | `test_gmail.TestMicrosoftInbox`, `test_gmail.TestConnectMicrosoft` | `SETTINGS.41` |
| `ingest-document`, `ingest-photo`, `ingest-video`, `ingest-link`, `ingest-voice` | `test_skills.TestSourceSkills`, `test_brain.TestSourcePages` | `BRAIN.46` to `BRAIN.48` |
| `channel-upload`, `channel-phone`, `channel-gmail`, `channel-microsoft`, `channel-calendar`, `channel-email-in`, `channel-agent` | `test_skills.TestSourceSkills` | `BRAIN.46` to `BRAIN.48` |
| `improve-skill` | `test_skills.TestCorrections` | `SETTINGS.38` |
| `lifeos` | `test_skills.TestServing` | `SETTINGS.38` |
| `lifeos-file-work` | `test_skills.TestServing` | `SETTINGS.38` |
| `link-subjects`, `write-brief` (pages that build themselves) | `test_library.TestPages`, `test_skills.TestExamples` | `SETTINGS.38`, `LIBRARY.42` to `LIBRARY.47` |

## Acceptance checks by place

### Core: the Drawer and the cleanup guards (`tools/acceptance/core.mjs`, 9 checks)

What opens over every screen: layers, the URL that holds them, Back and Esc, the widths.

- `CORE.1` a task opened from Today shows in the Drawer and the screen stays; Back closes it; a reload reopens it
- `CORE.2` Chat is a layer (Cmd+K); a source in an answer opens on top of it with Back; Back returns to the same chat with its answer; Esc twice closes everything
- `CORE.3` a list, then a row, then Back returns to the list with its row marked; j moves to the next row's record
- `CORE.4` at 1440 px the Drawer is docked and the page narrows; at 1280 px it floats and the page keeps its width; at 390 px it is full screen with Back, in light and dark
- `CORE.5` the guard finds a link to a record route in a .vue file (a fixture fails), and the tree has none
- `CORE.6` G1: every whitelisted method is called (by a screen, the data layer's `group()`, a test, a file or a skill, or is in the allow list); a fixture with an unused one fails
- `CORE.7` G2: the copy-paste level of `frontend/src` and `lifeos/` is at or under its ceiling; a fixture with a pasted block fails
- `CORE.8` G3: no raw `<button>`, `<select>`, `<input>` or `<textarea>` outside `components/ui/`; a fixture with a raw `<select>` fails
- `CORE.9` G4: every file in `components/ui/` is listed in `COMPONENTS.md`; a hand-built row or heading in a file outside the baseline fails

### Today (`tools/acceptance/today.mjs`, 67 checks)

Day, Week, Month and Year, the numbers that open lists, Reset, rhythm banners, the first-run guide, Today's tasks.

Unit tests: `test_today.py` (Today's tasks, banners, the four cycle columns of the year, reviews since setup, key dates by week, the week's goal work); `test_calendar.py` (key dates: the rule without a key, the skill, the star); `test_settings.py` (first run, the guide: what to call the person, the AI key step, the first things and where they are filed); `test_tasks.py` (counts, Reset, Someday)

- `TODAY.1` Log in, open /life, Today is filled from seed data
- `TODAY.2` Add a birthday and see it on the calendar this year and next
- `TODAY.3` Vault document expiring in 30 days shows on its day of the month calendar
- `TODAY.4` every number is a door, and the list count equals the number clicked
- `TODAY.5` Today: no Open band; Day Calendar lists the task due today and never a Someday task
- `TODAY.6` counts: every number on Today, Reset, Someday and the sidebar opens a list with exactly that many rows
- `TODAY.7` Insights: rules make Stuck, 12 Week Year and Habit insights from seeded data; a dismissed one does not return; a snoozed one returns after its date; at most 12 new a day
- `TODAY.8` Reset: each rule batch finds its seeded items; a batch changes exactly those and Undo reverts; one by one with the keys; Delete then Restore from the trash; stuck task…
- `TODAY.9` 390 px: a rhythm banner shows on Today on its day and Skip hides it
- `TODAY.10` Rhythm banners: the weekly review, Plan <month>, Plan your next 12 weeks and Close this cycle each show on Today on their day (the clock moved with at=); Skip hides ea…
- `TODAY.11` Week shows this week's calendar events and due tasks on the right days, and a day opens Day
- `TODAY.12` Month shows key dates and due tasks on the right dates and counts meetings; next and previous months work
- `TODAY.13` Year's Goals shows a goal under its area and the weekly reviews locked since setup
- `TODAY.14` an area that is off has no goals on Year
- `TODAY.15` clicking a goal on Year's Overview opens the goal in the Drawer
- `TODAY.16` Week, Month and Year have no sideways scroll
- `TODAY.17` the first visit opens the guide; Start, Next, Skip and Done land on Today and the guide does not return
- `TODAY.18` the guide shows one screen at a time and each screen fits the phone
- `TODAY.19` Today, Brain, Goals and Library on a fresh site each show their empty state with one action
- `TODAY.20` going through the guide sets what to call the person and the time zone, switches on a third area, adds a part and turns three typed things into tasks with areas
- `TODAY.21` after the guide the ladder card shows level 1 of 7 and the AI key as the next step
- `TODAY.22` on an empty site Today shows its empty state and no Open band
- `TODAY.23` cycle goals with lead actions and no task this week are not on Day Calendar
- `TODAY.26` the Open band is gone from Today; the habits row shows today's habits by name and ticks them
- `TODAY.27` no link on Today goes to an old route, and each opens where it says
- `TODAY.29` each moved number is in its new place with the count the old card had (All tasks, Goals, Library, Brain Activity)
- `TODAY.30` with the fake AI failing on credit, Today shows "The Brain is off" with a link to Settings > AI, until a call works
- `TODAY.31` on every guide step the footer sits under the content, within 48 px
- `TODAY.32` every guide step has the same primary button colour, and every text box and select the same border and background
- `TODAY.33` the guide's primary button reads Start, Next, Next, Next, Next, Done, and nothing reads Continue
- `TODAY.34` Skip is shown only on the AI key step and on What's on your mind
- `TODAY.35` Welcome shades none of its three cards
- `TODAY.36` You: the call-me field holds the first word of the full name, saving it leaves the full name, the time zone reads "India — Kolkata (GMT+5:30)" and is not clipped
- `TODAY.37` Areas: switching Money on and off changes no text under the title, and each switch is right of its area's name
- `TODAY.38` Areas: a part is indented under its area with an ×, stays greyed as Kept when the area goes off, and there is no area drop-down
- `TODAY.39` What's on your mind: three empty boxes with no placeholder
- `TODAY.40` with a model that answers Money, the first thing shows Money, not Career
- `TODAY.41` with no AI key the first thing's label reads Not sure
- `TODAY.42` tapping the label and picking Health saves Health on the task and logs an area correction
- `TODAY.43` a model that answers an area that is off shows "Relationships (off)", and Switch on files the task there
- `TODAY.44` the microphone hint shows at 390 px and not at 1440 px
- `TODAY.45` You're set up: the summary counts the areas, parts and tasks made, no "level", and Done opens Today
- `TODAY.46` every guide step in light and dark: no script error and no clipped text
- `TODAY.47` with no key the AI key step comes between areas and first things, and Skip goes to first things
- `TODAY.48` a fake key is saved encrypted and shows "The Brain is on", and the first thing then gets the model's area
- `TODAY.49` with a key already set the AI key step shows "The Brain is on" and Next goes straight on
- `TODAY.50` an event in Week opens without "Open full page", the path reads "Week / Event", and a note shows at once (and can become a task, and be deleted)
- `TODAY.51` a Google event offers Hide here (not red, no Remove); hiding it takes it off the week and Show hidden events brings it back
- `TODAY.52` a Google all-day event reads "weekday, day month · all day"; a two-day one is one bar across its days
- `TODAY.53` with the drawer open all seven day headers of Week are visible (1440 px)
- `TODAY.54` the Week toolbar has no Reset and nothing cut off, the heading is the dates, and the chat's + offers Important date
- `TODAY.58` Month names a key date, counts the day's meetings, and the count opens Day
- `TODAY.60` Year and Month in Calendar, light and dark, have no script error and nothing cut off
- `TODAY.61` a waiting task is not on Today; past its check-by date it is one line naming who, with Look now to the review
- `TODAY.62` the chat panel stays open with its messages from Today to the Library to a goal, and its chip shows the goal (removing it makes the chat about everything; Expand widens the panel) (issue 120)
- `TODAY.63` "add a note: quote by Friday" with an event open adds a Comment on that event, and the Done list shows it with Change
- `TODAY.64` a PDF dropped on the page is attached to the chat and, sent, becomes a capture for the Brain, listed with Change
- `TODAY.65` the chat open in light and dark has no script error and nothing is cut off
- `TODAY.66` Calendar has the ruler directly above the calendar and Overview has none; the ruler is centred on today, nothing is clipped, and its clicks work
- `TODAY.67` Week: a goal row opens the goal in the pane and the dashboard stays on screen
- `TODAY.68` Needs you opens its rows in the pane, a row opens in the same pane with Back, j moves to the next row, a reload keeps the list open
- `TODAY.69` "past check date" opens only the overdue waiting items; "rules learned" opens the rules, each with Change
- `TODAY.70` Day, Week, Month and Year switch in place; Overview and Goals each have four cards and two panels; Open full page goes to the record's page
- `TODAY.72` every view, in Overview and in Calendar, in light and dark has no script error and nothing cut off
- `TODAY.73` the Waiting card shows the count, late and looks done and opens the list grouped Looks done, Late, This week, Later; Confirm closes a looks-done row and Needs you drops by one; Nudge opens the draft; By person regroups
- `TODAY.74` a waiting row opens the task layer with what was asked, the message and the reply; Back returns to the list
- `TODAY.75` the list and the task layer are full screen with Back at 390 px; the WhatsApp link has the phone and the text, URL-encoded, and a WhatsApp draft has no Send
- `TODAY.76` on an empty space the Waiting list says what will appear and offers + Hand off
- `TODAY.77` each of Day, Week, Month and Year has Overview · Goals · Calendar; switching keeps the period and sets `?mode=`, a reload keeps it, Today opens in the last mode used (Overview when never chosen); full width under the tabs on a phone
- `TODAY.78` Overview and Goals each have the four cards and two panels of their view and no calendar or ruler; Calendar has the ruler directly above the calendar and no cards
- `TODAY.79` Day Calendar lists an all-day event, a timed event, a task planned at 09:30 and a task due today in that order with the now line in place, each once
- `TODAY.80` Week Overview's Waiting panel lists the waiting items and a row opens in the Drawer
- `TODAY.90` under the place tabs of Day, Week, Month and Year there is exactly one full-width line, at 1440 and 390 px in light and dark
- `TODAY.92` the task card has a tick, an editable heading and a status line and none of the Title box, Status list, Priority or Delegated to; the tick marks Done and Undo brings it back; ⋯ › Hand off… makes it Waiting on a person and Take back makes it To do (390 and 1440 px)
- `TODAY.93` the heading is edited in place: Enter saves and the list row shows the new title
- `TODAY.94` an all-day event's Key date is a pressed, non-solid toggle saying "Shown on Month and Year · set automatically"; pressing it says "Only on Day and Week" and the event leaves Month
- `TODAY.95` a Google event's Hide here says "Stays in Google Calendar"; hidden, it reads Show here and "Hidden in Life OS", and the event leaves Day and Week
- `TODAY.96` Google is named only in the source line, under Hide here and in the Notes line; the empty Notes line is "No notes yet. Notes stay in Life OS; Google never sees them."
- `TODAY.97` a task made in Chat shows "From Chat, <date>" on its card
- `TODAY.104` Chat about this on a task opens a new empty chat with the About chip and focus; the chat is then on the task's Links, at 390 and 1440 px
- `TODAY.105` a task with two earlier chats shows "2 earlier chats about this" and open lists both
- `TODAY.106` a long thread opened from History lands on its last message
- `TODAY.109`, `TODAY.110`, `TODAY.111` The hand-off dialog asks for a missing email (Send) or phone (WhatsApp) with the button off until the address is valid, saves it to the person and leaves the task Waiting; a sighting is offered as a choice that fills the field
- `TODAY.108` Week › Goals: each heading is a top-level area appearing once, each row shows its path and a short date, at 390 and 1440 px
- `TODAY.107` a task's Related tab groups what is connected by kind and offers + Link something; a goal's Related does not repeat its tasks, at 390 and 1440 px
- `TODAY.98` (issue 179: the cards read "People waiting on me" and "I'm waiting on", and a dropped task reads "Not doing") a task someone asked for shows "for <name> · N days"; starring a task moves it to the top; a waiting task due a check shows Nudge, Got it and Take back, and Got it marks it Done, at 390 and 1440 px
- `TODAY.99` a Most active row opens "<name> · this week" with the records it counted, grouped by kind, and the header opens the person's page, at 390 and 1440 px
- `TODAY.100` a task made from a digest line says "From <name>'s email · in the <digest> digest"; the email link opens that email (tinted), the digest link opens the digest on that line (tinted, fading), and Back returns to the task, at 390 and 1440 px
- `TODAY.101` at 1440, 900, 760, 560 and 390 px, with the Drawer open or not, no two ruler labels overlap and today's label is shown
- `TODAY.102` at the same widths the place-tab row has no horizontal scroll and Day, Week, Month and Year are all visible
- `TODAY.103` the task pane's add-also-in control reads "also in" with one plus
- `TODAY.91` the chosen Overview, Goals or Calendar differs from an unchosen one by at least 1.5 to 1 and has the strongest text, in both themes
- `TODAY.81` in a task's pane the goal picker is searchable: typing part of a goal's title filters it
- `TODAY.82` Chat: "mark it done" on a task open in the Drawer: the Done list shows the line with Undo and the task leaves the open list
- `TODAY.83` Chat: "tell Subhangee it's done, email ok" shows a draft card with Send, Edit and Drop and sends nothing; Send sends it once and the Done list shows "Emailed …" with no Undo
- `TODAY.84` a new person's Today opens in Overview with a number on every card; with no goal the switch is Overview · Calendar and `?mode=goals` shows Overview; Calendar is remembered across a reload
- `TODAY.85` after a goal exists the switch is Overview · Goals · Calendar, and Goals on Week shows Goals by area with the goal, whose row opens in the Drawer
- `TODAY.86` no card on any view, in Overview or Goals, shows a paragraph or a Set a goal button; each shows a number; two by two on a phone; light and dark
- `TODAY.87` Day Overview counts what is due today (overdue included) and Your plate lists the overdue task first; a tick marks it Done, the count drops and Undo brings it back; a title opens the Drawer
- `TODAY.88` a task opened in the Drawer, closed and opened again shows its title before any request for it finishes (390 and 1440 px)
- `TODAY.89` with a task open, a change saved on the server shows in the pane within 3 seconds, without reopening (390 and 1440 px)

### Brain (`tools/acceptance/brain.mjs`, 65 checks)

Capture and the Brain's filing, Needs you, Activity, Sources, the item page, jobs from agents, Ask, and the checks that need the records of the first photo capture.

Unit tests: `test_capture.py`; `test_brain.py`; `test_gmail.py`; `test_agents.py`

- `BRAIN.1` Journal photo: agent submits 5 proposals; accept 3, edit 1, reject 1; records link back; the journal page is a note in Library > Notes
- `BRAIN.2` PDF with "summarise and extract to-dos" gives tasks through review
- `LIBRARY.1` Note with a [[link]]: the target shows the backlink, both are in the graph
- `BRAIN.3` Search for a word in a transcript finds the inbox item
- `BRAIN.4` A second user who is only in Shared sees nothing from Private, on any screen or in search
- `BRAIN.5` At review, change the area with one tap and add a second: the record is under both areas in the lens
- `TODAY.4` Timeline shows everything captured on one day
- `BRAIN.6` Security: the family and agent users land on /life from /app; the agent works without desk access and cannot read a closed Vault
- `BRAIN.7` Security: the PWA manifest and icons are served; an agent cannot decide or delete
- `BRAIN.8` Chat: from Today, Today under an area, a goal page and a record pane, the chip names the scope of the screen; the panel closes and the screen is as it was
- `BRAIN.10` streams: chats.log twice with one external_id leaves one log; importing the Claude and ChatGPT fixtures creates the expected logs, and again creates and updates none
- `BRAIN.11` an Email Digest renders its sections and Open in Gmail buttons; the proposed reply task shows Open in Gmail
- `BRAIN.12` The fake agent runs end to end with the goal-based API: tasks it proposes are filed under the open-ended goal of their area
- `BRAIN.13` an item filed twice with the same file shows one attachment; with two versions it shows "2 versions" and opens the older one
- `BRAIN.14` a job filed (twice) with the fake agent is one item in the Inbox; its page shows Inputs, Outputs, the summary and the proposals
- `BRAIN.15` an item with a file, a summary, 2 waiting proposals and 1 accepted task shows every section right
- `BRAIN.16` accepting a proposal on the item page moves it to Result without a reload
- `BRAIN.17` the item page opens from the Inbox list, from Library and from search
- `BRAIN.18` a user without access to the item's space gets "Not found" rather than its content
- `BRAIN.19` the item page is one column with no sideways scroll
- `BRAIN.20` on an empty space Needs you is one `EmptyState` that says what will appear and offers Chat
- `BRAIN.21` with 3 waiting captures (one with two possible areas) Needs you shows 3 rows with their best guesses and reasons
- `BRAIN.22` Done files a row that was not changed, with its guess, and the record exists with the guessed area
- `BRAIN.23` picking the second of two area chips files it there
- `BRAIN.24` Change, Not needed discards it and it appears in the Outbox as Discarded
- `BRAIN.25` Done, file all files every row in one go
- `BRAIN.26` with more than 7 waiting, 7 show and the rest come in as rows are cleared
- `BRAIN.27` the two numbers match the captures of the last 24 hours
- `BRAIN.28` each row stacks at 390 px, with Change and what is behind it reachable and no sideways scroll
- `BRAIN.29` an agent's proposal with alt_area shows two area chips; picking the second files it in that area
- `BRAIN.30` a Reading proposal shows as Read later
- `BRAIN.31` a capture that failed is listed under Unfiled with Retry, never lost
- `BRAIN.32` on a space with nothing captured Activity says what will appear and offers Chat
- `BRAIN.33` a capture filed on its own today shows under Today with its area and a link to the record
- `BRAIN.34` the source filter narrows the feed to that source
- `BRAIN.35` a failed capture shows its reason and Retry puts it back in the queue
- `BRAIN.36` the Outbox piles in Activity show the same numbers as the Outbox
- `BRAIN.37` the feed is one column and nothing scrolls sideways
- `BRAIN.38` with no source connected Sources is one `EmptyState` that says what will appear, shows Capture as always on and has no Add a source
- `BRAIN.39` connected sources show with this week's counts, matching the captures in the database
- `BRAIN.40` switching the assistant off makes create_item from hermes fail with a clear message; switching it on again works
- `BRAIN.41` a source that is not built cannot be switched on and shows no Coming tile
- `BRAIN.42` opening a source shows its default intent, area and goal, and saving changes what create_item uses
- `BRAIN.43` the cards sit in a grid and nothing scrolls sideways
- `BRAIN.44` Sources offers Connect Gmail (it says what it reads and may do, and that nothing is copied or deleted), a connected mailbox says it is a daily digest searched live and "Processed by: the Brain", every card has a Processed by line
- `BRAIN.45` a capture the Brain could not process is in Needs you with Retry and File it myself; File it myself takes it out
- `BRAIN.46` there are no Channels or Kinds tabs; a source page opens with the path Brain / Sources / <name>, the strip and the five tabs, and Capture's Rules link opens Upload's
- `BRAIN.47` Rules: add a Skip chip and save to see version n+1, go back restores it; Try it on a sample PDF (fake AI) shows the result and files nothing until File it for real
- `BRAIN.48` on a new site the sources say Nothing yet and how to connect each
- `BRAIN.49` an agent's page shows Waiting, Knows, Can, May read, Scheduled and Did from the connector's report; approving a waiting item moves it to Did
- `BRAIN.50` editing a fact, pausing a job and changing a switch show waiting until the connector confirms, then applied; a change it cannot apply is failed
- `BRAIN.51` an agent that has reported nothing says what will appear in each section
- `BRAIN.52` an agent's suggested reply waits in Needs you and on its page; approving sends it (fake Google) and moves it to Did, with who asked; the owner's own request is in Did with his words
- `BRAIN.55` a half-connected Gmail shows once, Waiting, with no switch ("Finish signing in first") and a Remove button; after Google's error the card says what happened and shows the address to add with Copy and Try again; Remove clears it with its Connected App
- `BRAIN.56` the Sources page and the assistant's page name neither Hermes nor OpenClaw, even with both connected
- `BRAIN.57` Sources lists exactly Capture, Google Calendar, Gmail, Your assistant and Claude, each not yet connected with a Connect button; no Coming tile, no tabs, no Add a source
- `BRAIN.58` Connect Gmail shows the return address with Copy and a Google Cloud link before leaving the site; "I've added it" goes on to Google's address; once an address has been confirmed the step is not shown
- `BRAIN.59` Gmail's Try it searches the (fake) inbox for a word and shows the matching messages, none for a word that matches nothing, and says "No inbox is connected" with no inbox
- `BRAIN.63` Settings > Brain > Rules lists the built-in rules in plain words; + Add a rule makes one through the form ("used 0 times"); Change > Switch off, Switch on, Delete
- `BRAIN.69` an Activity row opens the item in the side pane with the list beside it, j and k step between rows, Open full page opens `/item/<id>`
- `BRAIN.70` the pane's tabs are Summary, Emails 9, Decisions 0 and Result 0, open on Summary; `ptab=emails` opens Emails; the page has the same four tabs
- `BRAIN.71` the Summary tab shows To act on, Updates and Reports with counts and Reports as one line; Change moves a line and its task to the plate
- `BRAIN.72` at 390 px the pane fills the width, the tabs are there and nothing is cut off
- `BRAIN.73` Activity lists "Hermes · you asked" for an agent's act, its drawer shows the request, the Assistant chip shows only those rows and Undo removes the person; no sideways scroll at 390 px
- `BRAIN.74` Ask's History lists a relayed conversation "on Telegram"; it opens read only with its turns in order and no question box
- `BRAIN.75` Chat runs on Flow (a real Flow Server, the fake model of `tools/fake_openai.py`): the box reads "Search or chat", a question streams an answer in the Chat panel and writes a usage row, ⌘K opens the Chat panel, `/` the search palette, `/life/ask` goes to Today, and no visible text says Ask (screen, panel, ⌘K, Chat page, Settings)
- `BRAIN.77` in Chat "Vivek owes me the ITR draft by Friday" makes a waiting task and says nothing was sent; "Ask Vivek for the ITR draft by Friday" drafts, with Send on the task
- `BRAIN.78` a "What it did" row that changed a task opens it in the Drawer and the agent's page stays; a failed act stays plain; a reported skill that is also a Life OS skill links to its page
- `BRAIN.79` a "Recently" row on a source's Rules tab opens the capture in the Drawer
- `BRAIN.80` Activity's filters are the shared filter bar, and a chosen filter is in the address and survives a reload
- `BRAIN.81` in a digest's Summary a line that became a task shows "→ task: <title>" (or "→ waiting on <name>: <title>"), and clicking it opens the task
- `BRAIN.82` Needs you asks "Who needs to act?" with Me, Them and No one, the Brain's suggestion marked "suggested" and not chosen, and no Accept, at 390 and 1440 px
- `BRAIN.83` a capture's Result reads "You answered: No one → Not doing" with Undo and no "Route"; Undo puts the task back and reopens the question, at 390 and 1440 px
- `BRAIN.76` with no model in Flow, a question says "Chat needs an AI key" with its link to Settings › AI, and at the monthly cap Chat refuses and shows the spend
- `BRAIN.64` a Needs you row has exactly one button, Change; Change > Not needed twice for one sender makes a drop rule without asking, and Activity says "New rule … Change"
- `BRAIN.66` Gmail's Rules tab lists its sender rule and the two built-in rules in the order they are tried, with "used n times", marks an all-sources rule, leaves a Calendar rule off; Change > Switch off there shows off in Settings
- `BRAIN.67` Recently on Gmail's page says "Rule: …" for an item a rule filed and "The Brain" for one it guessed
- `BRAIN.68` a reason line on a Needs you row has no "Jai" and no "requested"
- `BRAIN.54` the daily email digest is one Brain item of the real people's mail by inbox, each line with Open in Gmail and File it; File it makes the thread's own item

### Goals (`tools/acceptance/goals.mjs`, 76 checks)

By area, All tasks, No goal, Cycles and the 12 Week Year, the goal page and its edit form, focuses, horizons, Someday.

Unit tests: `test_goals.py`; `test_tasks.py` (All tasks, No goal, task filters and views)

- `GOALS.1` Tick a habit at phone width and see the month count change
- `GOALS.2` Tick week cells in the 12 Week Year grid and see the week score change
- `GOALS.3` Carry an open October goal into November: the month card of Cycles shows it with where it came from
- `GOALS.4` Tea & Coffee in the lens: Plan and Library show its open-ended goals, tasks, notes and chats together
- `GOALS.5` Complete an open-ended goal: it and its records move to Archive. Restore it
- `GOALS.6` state tabs: each count equals the rows its tab shows, with and without another filter; links land on their tab
- `GOALS.7` a goal's page: each tab opens with its count, its list matches the main screen, reload stays, a row opens the pane in the tab
- `GOALS.8` goals of every type: task figure, archive keeps it, tabs, score blank, add to a cycle, family sees none
- `GOALS.9` Someday: a task, an open-ended goal with two tasks, a goal and an idea leave Today, Tasks and the Open counts and keep their creation dates; due for review after the d…
- `GOALS.10` ?area= narrows Today, Inbox, every Plan tab and every Library tab; each count matches its rows and the server; the chip and the URL show it; it survives a reload; clea…
- `GOALS.11` An open-ended goal opens with its tasks; a goal shows what it serves and what serves it, and cannot serve its own servant
- `GOALS.12` New goal asks "Done when…": a milestone goal and a number goal through the dialog; a frequency offers Make it a habit
- `GOALS.13` the fake agent submits a Reading; it waits in the weekly review; Confirm updates the goal's current value and result bar
- `GOALS.14` a 12-week goal serving a longer goal shows on both
- `GOALS.15` ticking a 4-a-week action once shows 1 of 4 and raises the week score
- `GOALS.16` completing, delegating, parking and dropping a task each add to the right Outbox pile; Bring back reverses; Brain > Activity's in and out match the Outbox lists
- `GOALS.17` goal work planned the way Lock the week plans it makes a scheduled task that shows on Day Calendar and in the week calendar, and a delegated one that shows as Waiting
- `GOALS.18` Inbox items left too long: on Suggest an old item gets a suggested decision and the batch confirms it; on Park and Discard the job acts and Today's Undo restores
- `GOALS.19` nothing in the goal dialog, readings, Outbox or old-items work scrolls sideways
- `GOALS.20` a quick-captured task shows its guessed area with ✦ and the confidence; one tap confirms it and the ✦ goes
- `GOALS.21` with no goals By area is one `EmptyState` that says what will appear and offers + Goal (All tasks and No goal the same, GOALS.27 and the No goal check)
- `GOALS.22` with eight goals over Career (two parts), Health, Money and Mind each appears under its area and part
- `GOALS.23` a goal's card shows its Done when, score, next action and open task count, matching the goal page
- `GOALS.24` an area that is off has no section; turning it on shows its goals
- `GOALS.25` + Goal in an empty area opens the new-goal form with that area set
- `GOALS.26` goal cards stack one to a row under area headings
- `GOALS.27` with no tasks All tasks says what will appear and offers a box to add one
- `GOALS.28` every open task appears once, under its area
- `GOALS.29` grouping by goal and by due date shows the same tasks
- `GOALS.30` quick add under Health creates a task in Health
- `GOALS.31` the Someday filter shows the tasks of the Someday page
- `GOALS.32` a task with a guessed area shows ✦
- `GOALS.33` a row has its task, goal and due date side by side
- `GOALS.34` with every task under a goal No goal says what will appear and offers a box to add one
- `GOALS.35` tasks without a goal are grouped by area; a task with a goal is not listed
- `GOALS.36` adding a task to a goal takes it off the list and it shows under that goal
- `GOALS.37` confirming a guessed area clears ✦
- `GOALS.38` Make it a goal creates one goal in that area with the tasks attached
- `GOALS.39` the tab count is the number of open tasks with no goal
- `GOALS.40` …
- `GOALS.41` Fine as is leaves the list and keeps the task without a goal
- `GOALS.42` a Month goal created with a parent 12-week goal shows under it on its page and in Goals > By area
- `GOALS.43` no screen shows a tag, a tag picker or Settings > Tags
- `GOALS.44` Cycles lists this month's Month goals in priority order, with the habits
- `GOALS.45` Goals shows four tabs, and Cycles opens at /life/goals/cycles
- `GOALS.46` the week bars show the scores of the grid, with this week marked "so far"
- `GOALS.47` ticking a lead action records the tick and the week's score so far changes
- `GOALS.48` each cycle goal shows its lead action and this week's ticks, as the goal page does
- `GOALS.49` Cycles lists the month goals in priority order with their status; a goal carried from last month says so
- `GOALS.50` a month goal marked Achieved shows Done on Cycles; its title opens the goal page
- `GOALS.51` on an empty space (an area with nothing in it) Cycles says what will appear and how to add it
- `GOALS.52` a closed cycle chosen from the picker is shown read-only
- `GOALS.53` a journal page is a note in Library > Notes and opens with its photo and its date
- `GOALS.54` the Month and Year headers link to Goals > Cycles
- `GOALS.55` two columns, the 12 Week Year beside the month goals
- `GOALS.56` Cycles on a space with no cycle shows what will appear and the one action
- `GOALS.57` the page of a 12 Week Year goal shows the cycle's name and its own grid (actions as rows, weeks as columns, three weeks on a phone), no Open grid
- `GOALS.58` progress on a 12 Week Year goal counts this week's actions and the cycle score, not tasks
- `GOALS.59` Edit renames the goal; its task, note and cycle still show it under the new name
- `GOALS.60` Edit changes the goal's area to a part of Career; Goals > By area shows it there
- `GOALS.61` Edit adds a weekly action and retires another; the cycle grid and Goals > Cycles show the same
- `GOALS.62` the Edit form works one field after another, actions included, with no sideways scroll
- `GOALS.63` an existing goal without Done when shows "Done when is missing" with Add, and By area marks it
- `GOALS.64` Suggest with the assistant faked fills a finish line from the goal's title; with no key it shows two examples
- `GOALS.65` the setting is on on a new site and can be switched off in Settings
- `GOALS.66` Goals > By area shows each focus as a heading in its part, its annual goal first, then 12 Week Year goals, then part-level goals
- `GOALS.67` a focus with no goal is one line, "no goal yet" and + Annual goal; adding an Annual goal clears it
- `GOALS.68` a focus page shows the standard, numbered principles (edit and reorder) and goals by horizon
- `GOALS.69` an existing Open goal shows To sort; Make it a focus creates the focus and an Annual goal holding the old goal's tasks
- `GOALS.70` Settings > Areas shows focuses under each part, with switches and + Add a focus
- `GOALS.71` focus headings and their goals stack on a phone and the focus page is one column
- `GOALS.76` focus: opens a focus in the Drawer (standard, principles, goals, review); Open full page goes to /focus/<id>
- `GOALS.72` ticking this week's cell on the goal page updates the week's score there and in Cycles
- `GOALS.73` a goal without Done when shows one prompt; once set, the finish line shows with Edit
- `GOALS.74` in Cycles a goal's name opens its goal in the Drawer and Cycles stays
- `GOALS.75` Cycles shows all 12 weekly scores without sideways scroll; the goal page shows three weeks and All 12 weeks on a phone
- `GOALS.78` an action row of a goal's grid opens its goal in the Drawer and the screen stays
- `GOALS.79` in New goal, typing part of an area's name filters the area picker to it
- `GOALS.80` with no 12 Week Year Goals opens on All open (This cycle is not offered, `?show=cycle` falls back), both goals show under their focuses, Career's chip says 1, and a focus with no goal is one line with + Annual goal
- `GOALS.81` adding Career to a goal's also in from its layer lists it under Career marked also in (counted once), and opening it there opens the same goal
- `GOALS.84` ⋯ › Drop removes a task from the Goals lists (there is no Archive on the card); it is still found in search and shows Dropped
- `GOALS.85` a goal's Pages show the Brain's page and then your pages with their visibility chip, + New page opens a page filed under the goal and its area; People shows who is linked ("1 hand-off") and Pin someone adds one with ★, at 390 and 1440 px
- `GOALS.83` Goals' place tabs show one line, at 390 and 1440 px in light and dark
- `GOALS.82` Goals with an also-in goal and a focus with no goal fits at 390 and 1440 px in light and dark

### Library (`tools/acceptance/library.mjs`, 55 checks)

Everything, Notes, Documents, People, Chats, files, search and the graph, and the list screens' panes, filters and remembered views.

Unit tests: `test_library.py`; `test_people.py`

- `LIBRARY.1` Security: rendered Markdown is sanitised
- `LIBRARY.2` a row opens a pane on every list screen and the list stays in the page
- `LIBRARY.3` the URL has open=, Back closes the pane, reload reopens it
- `LIBRARY.4` 390 px: the pane is a bottom sheet across the screen and closes with its close button
- `LIBRARY.5` 1440 px: pane widths, Esc, j and k, focus, Open full page, search opens in the pane
- `LIBRARY.6` filters on every ListView are in the URL and survive a reload
- `LIBRARY.7` no horizontal scrolling and no script errors on any converted screen
- `LIBRARY.8` a list remembers its view on every device, a link with a query wins, Clear clears
- `LIBRARY.9` the record pane shows the tabs of its kind; ptab= survives a reload; a pane with one tab has no tab bar
- `LIBRARY.10` no sideways scrolling and no script errors on the new screens
- `LIBRARY.11` intent (through the API, the Capture sheet is gone): Just keep is in Library > Captures, not the Inbox, with text and no proposals; Add to wiki writes pages and leaves no wiki proposals
- `LIBRARY.12` Captures: each tab's count matches its rows; Photos shows thumbnails; Made from this lists the task and the assistant's note; /chats lands on the Chats tab
- `LIBRARY.13` editor: headings, bold, checklists and [[links]] render; Cmd-B; the / menu inserts a table; a pasted image shows; Show Markdown; no Edit or Done
- `LIBRARY.14` conflict: an agent edits the open page; typing then saving shows the conflict and nothing is lost
- `LIBRARY.15` wiki rules: the agent cannot edit My notes or the rules page; a stale version is a conflict; Undo restores and logs Reverted; Keep in My notes stops the agent
- `LIBRARY.16` Health lists a broken [[link]] and an orphan page
- `LIBRARY.17` Library's tabs are Everything, Notes, Documents, People and Chats; each opens from its tab and its path
- `LIBRARY.18` Library > Notes: the assistant's notes carry "Kept by the assistant" with the rules on top; Written by me leaves them out; the Changes view shows a diff and Undo resto…
- `LIBRARY.19` A Vault document is a capture of kind Document, marked sensitive, with its expiry; the agent cannot read it, nor a note marked sensitive, while the switch is off; only…
- `LIBRARY.20` on an empty space the Library says what will appear and offers + Capture; People says the same
- `LIBRARY.21` Everything shows notes, documents, people and chats together, newest first, with the right kind and line
- `LIBRARY.22` each tab shows only its kind
- `LIBRARY.23` search finds a note by a word in its body and the Area filter narrows the list
- `LIBRARY.24` a sensitive document shows 🔒 and opens for the owner; the agent, with the Vault closed, never gets it
- `LIBRARY.25` Trash and archive opens the old archive
- `LIBRARY.26` a row has its title, area and date side by side; the tabs fit
- `LIBRARY.27` a file used by two items is listed once, with both under Used in
- `LIBRARY.28` a file with 2 versions shows "2 versions" and opens either
- `LIBRARY.29` the type filter shows only slides when Slides is chosen
- `LIBRARY.30` a user who cannot see any record using a file does not see the file
- `LIBRARY.31` a row has its name, Used in and the buttons side by side
- `LIBRARY.32` with no files the screen says what will appear and offers + Capture; a search with no match says so
- `LIBRARY.33` People lists persons and organisations; filtering by kind works
- `LIBRARY.34` a person page lists the notes and tasks that mention them, newest first
- `LIBRARY.35` an organisation page lists its people
- `LIBRARY.36` the facts sit beside the text and mentions
- `LIBRARY.37` with no people the screen says what will appear and offers + Capture
- `LIBRARY.38` a photo of a journal page sent from the phone's chat bar becomes a note with the photo, the transcript and its date; search finds it and its goal shows it
- `LIBRARY.39` search finds a calendar event by the start of a word, under Events, and Enter opens its drawer
- `LIBRARY.40` "ai key" offers Settings › AI and Enter opens it
- `LIBRARY.41` with no AI key, Ask says it needs one, links to Settings › AI and shows what search finds for the same words
- `LIBRARY.42` a company page shows its header with the status and part, the brief with source numbers, Open, People, Files, Timeline and Your notes; a source number opens its email
- `LIBRARY.43` Pin puts the page in the sidebar with the company icon; a new link shows "· 1" until the page is opened; dragging reorders the pins
- `LIBRARY.44` Library > Pages is the first section, filters by kind and by status, and lists the seeded pages
- `LIBRARY.45` Your notes takes text, and a brief rewrite afterwards leaves it unchanged
- `LIBRARY.46` the page, the list and a pin in light and dark: no script error, nothing cut off; on a phone the pins are at the top of Library
- `LIBRARY.47` on an empty space Pages says what will appear and offers + Capture
- `LIBRARY.55` on an empty space every Library list (Everything, Pages, People, Files) shows `[data-empty]` with one line and at most one action
- `LIBRARY.56` Everything and People use the shared filter bar; a chosen filter is in the address and survives a reload
- `LIBRARY.58` Library's place tabs show one line, at 390 and 1440 px in light and dark
- `LIBRARY.59` a page made in Chat shows Sources 1 as "Chat · date · title" and the row opens that chat in the Drawer, at 390 and 1440 px
- `LIBRARY.60` in Everything an organisation reads "Organisation · n people" and a person "Person · <their organisation>", at 390 and 1440 px
- `LIBRARY.61` a person's Mentions show the lines they were copied on, marked "copied", at 390 and 1440 px
- `LIBRARY.62` a person joined to their wiki page appears once in Everything; their pane says "Kept by the Brain" with source chips, offers no editor, and Correct this adds a note, at 390 and 1440 px
- `LIBRARY.64` the Library has no Notes tab (Everything, Pages, People, Documents, Chats, Files); a page's visibility chip goes Private, Shared with a person, and back; a person's pane lists their goals ("1 hand-off") and your pages about them with + New page, at 390 and 1440 px
- `LIBRARY.65` a word only inside a file finds it with the matching line marked; clicking opens the Drawer with a preview, where it came from, the person it is filed under and Download; Open there opens the source, at 390 and 1440 px
- `LIBRARY.66` the person and date filters narrow the Files list and survive a reload, at 390 and 1440 px
- `LIBRARY.63` People: the Organisation filter shows only organisations with their count of people, a person's row shows their organisation, and the waiting, this-month and last-contact columns are there, at 390 and 1440 px
- `LIBRARY.57` a vault document opened in the Drawer is never kept in IndexedDB, a task is, and logging out leaves nothing there
- `LIBRARY.54` the person picker is readable in light and dark, and nothing scrolls sideways
- `LIBRARY.53` ⋯ › Hand off… opens the same dialog and person picker
- `LIBRARY.52` a new name offers "Add '…' as a person"; choosing it makes the person and selects them
- `LIBRARY.51` Hand off's Who is a searchable list of people only with the company under each name; Linc leaves Linc pens' people; picking selects, × clears (a sheet with the search focused on a phone)
- `LIBRARY.50` a person's layer shows "What they owe you" with the ITR draft, and "What you owe them"
- `LIBRARY.49` person: shows a company's people and mentions, a person opens on top of it with Back, and an empty person says what will appear
- `LIBRARY.48` a scanned bill is read on the server (OCRmyPDF) and found by a word from its contents

### Review (`tools/acceptance/review.mjs`, 24 checks)

The weekly review (Library, Tasks, Goals, Reflect and Lock), the monthly and 12-week reviews.

Unit tests: `test_review.py`

- `REVIEW.1` Archive job archives done tasks; a stale open task waits in the weekly review's list of stale tasks
- `REVIEW.2` an inbox item's pane and full review page are tabbed (Summary, the original, Decisions, Result), the tab in the URL
- `REVIEW.3` the review opens from Today's banner on Library, with its period in the header; Goals cannot open before Tasks is done
- `REVIEW.4` a meeting that matters with a linked voice note; a task made from its follow-up leaves the meeting's layer and the Revelations list
- `REVIEW.5` a reading confirmed from Revelations shows its value on the goal's row in Goals
- `REVIEW.6` the Tasks tab lists each stale task once with Keep, Someday and Drop; each button does what it says; the Outbox counts match
- `REVIEW.7` every stale task decided (the empty list says what will appear here); Next: Goals opens
- `REVIEW.8` every cycle goal gets a next action or a skip with a reason; exactly three stars; more than the free time shows the warning
- `REVIEW.9` Pause and reopen: everything is where it was left; no tab scrolls the page at 1440 x 900 or sideways at 390
- `REVIEW.10` what went well; Lock; the done screen; Today's Top three panel lists them; the scheduled tasks are on Today and in Plan > Week
- `REVIEW.11` the weekly review renders on data like the owner's (a goal migrated from a project, a number goal with a Suggested reading, a milestone goal without "done when", a goa…
- `REVIEW.12` a screen forced to fail shows "This screen could not be shown." with Reload and a reference, logs it, and navigation keeps working
- `REVIEW.13` every place, every Plan and Library tab and every view of Plan's rhythms opens by clicking, and navigation works afterwards
- `REVIEW.14` the monthly review's Look back shows the month's goals, habits and weekly scores
- `REVIEW.15` Decide: carry one goal and drop another with a reason; after Lock the plan holds the carried goal and the dropped one is dropped
- `REVIEW.16` the goals made in Plan are in the order given, and Goals > Cycles shows them
- `REVIEW.17` with no month to look back on, the monthly review says nothing is due
- `REVIEW.18` the 12-week review's Score shows the twelve weekly scores and the cycle view's average; a goal row opens its goal in the Drawer and the review stays
- `REVIEW.19` Goals > Cycles offers the 12-week review, and there is no Close cycle pop-up (its link opens the review)
- `REVIEW.20` both reviews show numbered tabs, and nothing scrolls sideways
- `REVIEW.21` when a weekly and a monthly review are both due, Review shows the weekly first, then the monthly
- `REVIEW.22` a review left after step 2 resumes at step 2 with its decisions kept
- `REVIEW.23` deciding each goal and locking closes the cycle with cycles.close_cycle's score and makes the next cycle with the carried goals and their lead actions
- `REVIEW.24` I'm waiting on lists each waiting task, starred first, with who, when asked and check-by; Still waiting, Got it and Drop each do what they say, at 390 and 1440 px
- `REVIEW.25` a meeting in the weekly review's week at a glance opens the event in the Drawer and the review stays
- `REVIEW.26` in the weekly review a goal opens as the goal's Drawer layer (`?open=` names it, 480 px, full screen with Back at 390 px), Back closes it, the review stays; no SideSheet is ever in the page
- `REVIEW.27` the same for a meeting (`?open=meeting:<event>`)
- `REVIEW.29` on an empty space the weekly and monthly reviews show `[data-empty]` on every empty list, each with at most one action
- `REVIEW.30` FYI this week groups the week's copied lines by organisation (3 groups, then "N more · show"), and Make a task makes a To do task with the email as its source, at 390 and 1440 px
- `REVIEW.28` the meetings list and Other goals open as dialogs, and a meeting opened from the list is a Drawer layer

### Settings (`tools/acceptance/settings.mjs`, 42 checks)

Profile, Areas, Rhythms, Members, Sources, Rules, Skills, Cost, the setup ladder, the calendar connection and the one-space site.

Unit tests: `test_settings.py`; `test_permissions.py` (who sees and changes what); `test_skills.py` (skills, lessons, the gateway and cost); `test_calendar.py` (Google Calendar read and write)

- `SETTINGS.1` Settings: every section from the menu and the URL, old links to their new homes, rename a tag and a part, archive a part (its open task moved) and restore it, members,…
- `SETTINGS.2` access: the family user sees no Private sources, pages or changes; the agent cannot see a source behind a Vault document while the switch is off
- `SETTINGS.3` an agent added with Add member shows in Members with its badge and in Agents; access changed in one view shows in the other; a user with no role is offered one
- `SETTINGS.4` Ask and agents' sensitive-item access switch from Spaces
- `SETTINGS.5` ?tab=agents and the old names land on Members; Rules and Advanced list no members or agents
- `SETTINGS.6` the area picker on a task shows the seven areas that are on with their parts indented, and no area that is off
- `SETTINGS.7` switching Money on shows it in the task area picker; off hides it; its goals come back when it is on again
- `SETTINGS.8` adding a part "CIS Board" under Career shows it in the list and in the pickers
- `SETTINGS.9` archiving a part with open tasks asks where to move them, and they end up there
- `SETTINGS.10` a Life User who is not Life Admin sees Settings > Areas read-only
- `SETTINGS.11` the screen matches the mockup: intro, one card of the seven, switches, On by default on Career and Health, parts with Edit, the footer
- `SETTINGS.12` the setup card shows the level and the next step, and links to How it works
- `SETTINGS.13` How it works marks the current level as next, and shows the flow
- `SETTINGS.14` dismissing the card hides it for that user, and Settings still reaches How it works
- `SETTINGS.15` Cost shows this month's spend by feature, matching the recorded calls
- `SETTINGS.16` Skills lists process-capture, Test shows pass for each example, saving an edit makes version 2
- `SETTINGS.17` a skill with no examples and no runs says what will appear
- `SETTINGS.18` with no lessons Needs you has no lessons section and the skill page says what will appear
- `SETTINGS.19` a lesson shows in Needs you and on the skill page; Edit then Accept saves the edited words
- `SETTINGS.20` removing an accepted lesson makes a new version without it
- `SETTINGS.21` Settings > Calendar lists the account's calendars and saves the one to write to
- `SETTINGS.22` the owner's menu is Profile, Calendar, Areas, Rhythms, Habits, Sources, Rules, Members in four groups, and Advanced at the bottom
- `SETTINGS.23` Rhythms holds the weekly review, old items, working hours and the 12 Week Year, and each saves the same setting
- `SETTINGS.24` Profile shows Look and Reminders, and the theme takes effect
- `SETTINGS.25` every old ?tab= value lands on its new place
- `SETTINGS.26` Members lists people and agents with filters and a Spaces view that still switches Ask and sensitive-item access
- `SETTINGS.27` Settings has no Tags page; Library's Trash and archive is where ?tab=tags goes
- `SETTINGS.28` a person who is not a Life Admin at level 1 sees Profile, Areas and Sources and the footer line; Rhythms appears at level 5
- `SETTINGS.29` a person who is not a Life Admin does not see Advanced; the owner's Advanced opens AI key and cost, Import and export and Backups
- `SETTINGS.30` the menu is the first screen on a phone and every page opens with Back
- `SETTINGS.31` on a one-space site no space picker, chip or Spaces view appears on any screen
- `SETTINGS.32` on a one-space site Ask is switched in Advanced and "Agents may open sensitive items" in Rules, and each takes effect
- `SETTINGS.33` a capture sent without a space on a one-space site lands in that space
- `SETTINGS.34` the sidebar has no lens and no pinned areas; ?area= on Goals and Library is that page's area filter
- `SETTINGS.35` on the acceptance site, which keeps two spaces, the space is picked in the … and Settings still shows Spaces
- `SETTINGS.36` Settings, Rules shows "What agents know about you" with the current card
- `SETTINGS.37` a contradiction in Needs you, once decided, leaves the page with the chosen fact and its source
- `SETTINGS.38` Skills: every built-in skill has its card, and Test passes the examples of each
- `SETTINGS.39` Settings > Data holds the Reset section; /today/reset lands on Today and says that page moved
- `SETTINGS.40` Settings > Sources shows the email-in address and the allowed senders, and the onboarding guide says nothing about forwarding
- `SETTINGS.41` Sources offers Connect Gmail, and with more sources on Connect Microsoft; a connected (fake) Microsoft inbox shows with its label and an on/off switch; Connect Microsoft says what it reads and sends
- `SETTINGS.42` Settings > Advanced > AI offers the provider; Another service shows the address, key, models and the data line
- `SETTINGS.43` Test connection says Working with the fake AI, and the provider's own reason when it fails on credit
- `SETTINGS.44` Settings > Advanced > Updates shows the installed commit; with no heartbeat it shows the set-up command and no Update now; with a heartbeat Update now queues a request
- `SETTINGS.48` on an empty space the Settings lists show `[data-empty]` with one line and at most one action
- `SETTINGS.47` Updates shows Ready to update with a tick or cross for each check and Update now off while one has a cross; a Needs restart request shows in the warning colour with its command and Restart now (390 px: no sideways scroll)
- `SETTINGS.45` naming the agent in Settings shows the name in Needs you; `pull` returns `assistant_name`; the failed job shows in red with its error
- `SETTINGS.46` an act shows under the new name in Activity; the safety switch holds the owner's request in Needs you as "You asked"

### Phone (`tools/acceptance/phone.mjs`, 25 checks)

The sidebar and bottom bar, the router, keyboard keys, the PWA, offline capture and sharing to Life OS.

Unit tests: `test_capture.py` (the phone's captures, sent once); `test_permissions.py` (navigation, the router's routes)

- `PHONE.1` navigation: the sidebar is the lens, Chat, Today, Brain, Goals, Library and Settings; the active item; the place tabs; the Brain count; the chat panel and what + adds
- `PHONE.2` a place's tabs: the path holds the tab, the view switch is in the URL, [ and ] move, the phone row scrolls
- `PHONE.3` no screen scrolls sideways: every place, Plan and Library tab and view, Settings section, a goal and a note page, with and without an area
- `PHONE.4` Keyboard: G then T, I, O or L opens a place; the older G letters open their new homes
- `PHONE.5` the sidebar shows Chat, Today, Brain, Goals, Library and Settings, in that order, and no other place
- `PHONE.6` Review is hidden for a user who has never locked a review, and shown between Goals and Library after one is locked
- `PHONE.7` Brain shows the Needs you count, the same number as the Inbox count
- `PHONE.8` an old address lands on Today with the moved note, and every route of the router loads without an error
- `PHONE.9` Archive, Outbox, Graph, Timeline, Reset and Vault are reached from their new homes
- `PHONE.10` the chat bar is above the tabs on every screen with +, the camera and the mic, there is no + Capture, and "buy rakhi thread", with no question, makes a capture
- `PHONE.11` tabs are routes: each tab has its own path, and reloading /life/goals/tasks lands on Goals > All tasks
- `PHONE.12` Today > Day, Calendar lists today's tasks and the day's events once each, and Overview has the top three
- `PHONE.14` the Needs you line shows the waiting count and opens Brain > Needs you
- `PHONE.15` the switch moves to Week, Month and Year routes
- `PHONE.16` the layout matches the mockups (Overview: cards then two panels; Calendar: the ruler then the timeline), with no sideways scroll
- `PHONE.17` The manifest is valid and the service worker is registered (phone profile)
- `PHONE.18` The service worker's cache holds only static app files, never an /api/ response
- `PHONE.19` Posting to the share target with a photo and text opens the share screen; Save puts it in the chat, which keeps the file as a capture
- `PHONE.20` Offline, two captures are queued ("2 waiting to send"); back online both are sent, once each
- `PHONE.21` the mic on the chat bar records (fake microphone) and the recording is turned into text on the server and not kept; nothing is captured
- `PHONE.22` Logging out empties the offline queue
- `PHONE.23` The share target while logged out goes to login and sends nothing
- `PHONE.24` every route in the router loads without an error; an unknown address lands on Today with "That page moved"
- `PHONE.25` the dashboard at 390 px: only today and the month labelled on the ruler (Calendar), the cards two by two, the list full screen with Back and Esc, nothing cut off in light and dark

### Tooling (`tools/acceptance/tooling.mjs`, 5 checks)

The test tools themselves: the setup switches, CI and the screenshots a failed check saves.

Unit tests: none: these check the tools, not the app

- `TOOLING.1` Without the switches the tooling uses the Docker bench, Chrome and .env; with them, a local bench, Playwright's Chromium and the environment
- `TOOLING.2` CI has an acceptance job that builds the front end, makes acceptance.localhost, serves it and runs every check
- `TOOLING.3` A failed check saves screenshots, and CI uploads them with the logs as an artifact
- `TOOLING.4` No password or key in the workflow file or in the logs a failed run uploads
- `TOOLING.9` With the browser offline, /life/today shows the offline page saying "this device", in dark mode too
- `TOOLING.10` Online but the server gives no answer: "not responding", Today loads by itself once it answers; dark in dark mode
- `TOOLING.11` The bench cache is saved on main only, uncancelled; pull-request jobs restore it, say hit or miss, and share one Frappe version
- `TOOLING.12` the monthly cleanup workflow runs on the 1st and the guards run on every pull request; by hand over a fixture finding it opens one issue labelled `audit`, over none it opens none
- `TOOLING.13` speed: Today (each mode), Goals and a record pane stay within the `lifeos.api` call numbers of `tools/speed-baseline.json`, no GET takes over a second, and a second opening of a pane shows its title before any request finishes
- `TOOLING.14` the speed check fails on a screen that makes an extra call or a slow one

### End of every run (`tools/acceptance/end.mjs`)

- `END.1` this run's records are removed from the acceptance site; `END.2` no test debris is left on `lifeos.localhost`; `END.3` Frappe's semgrep rules find nothing (`tools/scan.sh`).
