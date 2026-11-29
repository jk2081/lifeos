# Mockup 36: the phone app, all screens

The live canvas, which you can click through with Play on Welcome:
https://claude.ai/artifact/A5eKR8SZ5kHqHCNZUsA4k3

23 screens, in three rows:

1. Sign-up: Welcome, what I'll read, the provider's consent screen (a stand-in), accounts, then straight to Today. Reading the last month carries on in the background. A one-screen review covers areas, people and open loops. Goals are offered after the first week.
2. Every day: Today (drafts open with Look first), approve a draft, Done for you (Undo), Tell me anything, Questions, a task, Week, Month, a person, goals, Chat, search.
3. You and settings: the You menu, what the AI may do on its own (Ask me / Tell me after / Quietly), your data and usage, and accounts (including a sign-in that has expired).

Counts, dates, drafts and the Microsoft address are examples. People and areas are from Life OS.

## Files

- `screens/`: the canvas files as published (`canvas.json` and one `.dc.html` per screen).
- `gen.py` and `overrides.py`: the script that writes `screens/`. `overrides.py` holds the simplified flow of 29 November 2026.
- `lifeos-phone.css`: the shared stylesheet. The canvas loads it as an uploaded asset; its URL is in `gen.py`.

## Still open

- The sign-in permissions. Reading and sending Gmail needs Google's verification and a paid security check before the public can sign in. Work Microsoft accounts often need their IT admin's approval. One option: launch with calendar and contacts, and add email once verified.
- Next step: issues for the sign-up flow. Microsoft sign-in (OAuth) and reading the last month in the background are the big ones.
