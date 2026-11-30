# lifeos-v2: the architecture (owner, 30 November 2026)

This is the target shape of Life OS from 30 November 2026. Every issue for lifeos-v2 is checked against it. Where it differs from `docs/DIRECTION.md`, this file wins on structure (layers, apps, folders, rules); `docs/DIRECTION.md` wins on what the owner sees and why.

## What lifeos-v2 is

Life OS is an **AI-first life harness**: connected to email, calendar, other sources, people and goals, where the AI queries, builds pages and does the work, and the owner steers and approves. It is built like an agent harness: connectors, one set of tools with risk tiers, loops that call them, memory, a workspace of records, and artifacts (living pages) the AI keeps up to date.

It is **rebuilt in place**, not from scratch: the records, the Brain, skills, rules, the Google connector and the tests are kept; the tool layer and the front end are rebuilt, and each old part is deleted in the same change that replaces it. The live site keeps working throughout.

## The layers

```
You see and steer   Chat · Your day · Living pages · Calendar          (surfaces)
Agent loops         Brain (on arrival) · Chat agent (on demand) · Routines (on schedule) · Outside agents (Hermes, Claude over MCP)
                    ───────────── one tool registry and gate ─────────────
                    each tool: risk tier · the owner's rules · ask or go · log · Undo · AI cost cap
Records and memory  tasks, events, people, organisations, areas, pages, notes, files, links, search · named queries · charts (Frappe Insights)
Connectors          Google (mail, calendar) · Microsoft · Frappe sites (Raven, ERP-RMT, ERPNext Projects) · files and sheets
```

- **Surfaces** show records and queries and call tools. They hold no logic of their own.
- **Loops** decide when to act. All of them use the same registry, so a new tool reaches every loop at once.
- **The registry and gate** is the only way anything acts. Its checks run in this order for every caller: Frappe permissions, the owner's rules, approval (ask or go), the log with Undo, the AI cost cap.
- **Records and memory** are Life OS's own records. Pages and charts read them only through **named queries**, which are permission-checked and slice-aware.
- **Connectors** bring things in and expose reads and actions. Adding a source means writing one connector.

### Risk tiers

| Tier | What | Default |
| --- | --- | --- |
| 0 | Read | Goes ahead |
| 1 | Sensitive read (another site's records, private documents) | Goes ahead, logged |
| 2 | Communicate (send email, post a message, answer an invitation) | Asks, unless the owner made a rule or asked for it in his own words |
| 3 | Draft a record on another site (docstatus 0) | Asks |
| 4 | Submit, cancel or delete on another site; pay; delete the owner's data | Never done by Life OS |

## The core and the apps

lifeos-v2 is one **core harness** plus **apps** that plug into it. Each is its own Frappe app in its own repo, installed on the same site.

| Part | Repo | Holds | Needs |
| --- | --- | --- | --- |
| Core harness | `lifeos` | connectors, the registry and gate, the loops, memory (people, organisations, areas, the Brain's pages), captures, links, search, living pages and slices, the calendar, rules, skills, AI costs, the shell and the design layer | — |
| Tasks | `lifeos-tasks` | tasks, repeats (including N days after done), reminders, waiting-on and hand-offs, quick add | core |
| Goals & Reviews | `lifeos-goals` | goals, 12-week cycles, weekly reviews, habits, the journal, the Goal slice, the Sunday plan routine | core, Tasks |
| Charts | Frappe Insights | queries and charts behind chart blocks | core |

Work tasks from ERPNext Projects come in through a connector, read-only, as "assigned to me" and "waiting on". The calendar is in the core: time is a slice on every page and events arrive through connectors.

### The app contract

An app declares in its `hooks.py` what it adds, and the core discovers whatever is installed. The core never imports an app.

| An app brings | Through | Used by |
| --- | --- | --- |
| Records | its doctypes | everything below |
| Tools | `lifeos_tools`: each with inputs, a risk tier and Undo | the registry, so every loop |
| Skills | `lifeos_skills`: instructions and examples | the Brain and the routines |
| Blocks and queries | `lifeos_blocks`, `lifeos_queries` | living pages and slices |
| Routines | `lifeos_routines` | the scheduler |
| A screen (optional) | `lifeos_surfaces`: a sidebar entry and its components | the shell |

Uninstalling an app removes its menu item, slice, blocks, tools and routines. Its records stay on the site.

## How the code is organised (core repo)

```
lifeos/
├── life/doctype/      records
├── core/              plumbing, no AI: permissions, search, queries/, costs.py
├── connectors/        base.py (sign-in · sync · reads · actions), google/, microsoft/, frappe_site/, files/, fake/
├── tools/             registry.py, gate.py, builtin/
├── loops/             brain/, chat/, routines/, agents/
├── skills/            judgment: instructions plus examples
├── pages/             living pages: recipe, slices, versions, block data
├── insights/          bridge to Frappe Insights: author, verify, show
├── api/               thin endpoints only: tools.call, queries.run, pages, chat, connections
├── patches/
└── tests/             by layer
frontend/src/
├── shell/             sidebar, routes, peek panel, docked chat, ⌘K
├── surfaces/          chat/, your-day/, pages/, calendar/
├── items/             one peek pane per record kind
├── blocks/            page blocks, one component each
├── ui/                the design layer (@lifeos/ui), listed in COMPONENTS.md
└── data/              one client: queries.run, tools.call, live updates
```

| Today | Goes to |
| --- | --- |
| `mail/` | `connectors/google`, `connectors/microsoft` |
| `calendar/` | `connectors/google` (sync), `core/queries` (views) |
| `ai/tools.py`, `agents/acts.py`, `tools/work.py` | `tools/builtin`, behind the registry |
| `ai/chat.py`, `ai/flow.py` | `loops/chat` |
| `ai/client.py` | `core/costs.py`, and a model client in `loops/` |
| `brain/` | `loops/brain` |
| `agents/` | `loops/agents` |
| `review/`, `goals/`, `tasks/` | the Goals & Reviews and Tasks apps; screen-only code deleted with its screen |
| `library/` | `core` (memory, pages) |
| `api/` | thin `api/`; the rest becomes queries or tools, or is deleted |
| `frontend/src/pages` | `surfaces/` and `blocks/`, one screen at a time |

The moves happen inside the issues that need them; there is no separate reshuffle.

## Five rules

1. **Imports point down only:** surfaces → api → loops → tools → connectors and core. A connector never imports a loop; core imports nothing above it; the core never imports an app. A guard fails CI on an upward import.
2. **Nothing acts except through the registry.** No loop, screen or agent calls Google or writes a record on its own.
3. **Screens call only `queries.run` and `tools.call`,** plus the pages and chat endpoints. A screen-specific endpoint becomes a named query or a tool.
4. **Judgment stays in skills; plumbing stays code** (as in `CLAUDE.md`).
5. **Every step has a deletion line:** the code, routes and tests it removes. A step that only adds does not merge.

## The design layer

The look is the **lifeos-v2 design system** (Linear-inspired: dense, quiet, keyboard-first): https://claude.ai/artifact/LME7r9iUzkcL7CLpYMSUbo. Its `tokens.json` is the single source of colours (dark and light), type, spacing, radii and sizes.

- **On frappe-ui.** The Tailwind theme of every Life OS front end is generated from the design system's tokens. frappe-ui supplies the primitives (buttons, menus, dialogs, inputs, the calendar, the command palette).
- **`@lifeos/ui`** is a small package in the core repo: the composite components that make the look (status ring, list row and group header, area label, peek panel, property list, activity timeline, result card, question card, slice bar, key hint, block frame, docked chat). Each is listed in `frontend/COMPONENTS.md` and previewed in the design system.
- **The core owns the shell** (sidebar, peek panel, ⌘K, docked chat). Apps contribute mostly declarative things the core renders; an app's own screen or block is built against `@lifeos/ui` only, and the shell loads it from the app's assets. An app never ships its own buttons or colours; the UI guards (G3, G4) run in every app repo.
- **No library-first step.** The theme and the first components come with the first screen issue; each later screen adds only what it needs.

## Pages, slices and charts

- **A living page is a recipe, not code:** its slice (time, area, sources, goal) and a list of blocks from a fixed set (the Brain's read, area sections, list, count, chart, calendar, timeline, table), each bound to a named query. The AI never writes code for a page, so a page cannot break or reach data the owner cannot see.
- **Chat builds and changes pages** with tools in the registry: make a page, change a block, set the slice, pin. Each change shows as a result card with Undo.
- **Numbers are live, sentences are AI.** Counts and lists come from queries; the Brain rewrites a sentence only when something under it changes, which keeps pages within the AI cost cap.
- **Charts come from Frappe Insights** (v16-compatible): Chat authors the chart through Insights' APIs, checks it with Insights' verify, and a chart block shows it. Public links are off for Life OS data.
- **Frappe Studio** (AI-built screens) is part of the Frappe version after v16; it is reconsidered when Life OS moves to that version.

## Build order

1. **One tool registry and gate:** Chat's tools and the agents' acts move behind it, each with a risk tier; the import guard lands.
2. **The connector contract,** with Google refitted as the reference.
3. **The working calendar:** two-way with Google, drag to create and move, tasks into slots, invitations.
4. **The slice bar.**
5. **Living pages,** with Life, This week and Stuck built in, and Chat building pages.
6. **Charts through Insights.**
7. **Extract the Tasks app** (`lifeos-tasks`).
8. **Extract the Goals & Reviews app** (`lifeos-goals`).
9. **New connectors:** Frappe sites (Raven, ERP-RMT, ERPNext Projects), Microsoft calendar, sheets.
10. **Chat first:** Your day beside Chat, question cards.

These follow what is already queued (#179 to #184, the Needs you follow-up, rules from Chat and Stuck).
