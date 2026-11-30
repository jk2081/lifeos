import json, os, datetime

CSS = "/_blob/34db61dc633f8246fde3d961b28e4192"
OUT = "/home/claude/web/out/project"
os.makedirs(OUT, exist_ok=True)

ICON = {
 "today": '<path d="M12 4v2M12 18v2M4 12h2M18 12h2M6.3 6.3l1.4 1.4M16.3 16.3l1.4 1.4M6.3 17.7l1.4-1.4M16.3 7.7l1.4-1.4"></path><circle cx="12" cy="12" r="3.5"></circle>',
 "brain": '<path d="M12 3l1.8 4.6L18 9l-4.2 1.4L12 15l-1.8-4.6L6 9l4.2-1.4zM18 15l.9 2.1L21 18l-2.1.9L18 21l-.9-2.1L15 18l2.1-.9z"></path>',
 "goals": '<circle cx="12" cy="12" r="8"></circle><circle cx="12" cy="12" r="4"></circle><circle cx="12" cy="12" r="1"></circle>',
 "library": '<path d="M5 4v16M9 4v16M13 5l4 15"></path>',
 "settings": '<circle cx="12" cy="12" r="3"></circle><path d="M12 3v3M12 18v3M3 12h3M18 12h3M5.6 5.6l2.1 2.1M16.3 16.3l2.1 2.1M5.6 18.4l2.1-2.1M16.3 7.7l2.1-2.1"></path>',
 "chat": '<path d="M4 5h16v11H9l-5 4z"></path>',
 "search": '<circle cx="11" cy="11" r="6"></circle><path d="M20 20l-4.5-4.5"></path>',
}
def ic(k, s=18):
    return f'<svg width="{s}" height="{s}" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.7" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true">{ICON[k]}</svg>'

def side(on):
    nav = "".join(f'<a class="nav{" on" if on == k else ""}" href="{h}">{ic(k)}<span>{t}</span></a>' for k, t, h in
                  [("today", "Today", "W5-Today.dc.html"), ("brain", "Brain", "Main.dc.html"), ("goals", "Goals", "W8-ByArea.dc.html"), ("library", "Library", "Main.dc.html")])
    return f'''<nav class="side" aria-label="Main">
<div class="logo"><i>L</i>Life OS</div>
<a class="chatbtn" href="W4-ChatRule.dc.html">{ic("chat")}<span>Chat</span></a>
{nav}
<div class="sfoot">
<a class="nav{" on" if on == "settings" else ""}" href="W9-Rules.dc.html">{ic("settings")}<span>Settings</span></a>
<div class="nav"><span class="dot" style="width:22px;height:22px;background:#333;display:flex;align-items:center;justify-content:center;font-size:12px">J</span><span>Jai</span></div>
</div>
</nav>'''

def head(title, sub, extra=""):
    return f'''<div class="head"><div><h1 class="h1">{title}</h1><p class="sub">{sub}</p></div>{extra}<div class="search">{ic("search", 16)}<span>Search or chat</span><span style="margin-left:auto">/</span></div></div>'''

def tabs(items, on):
    return '<div class="tabs">' + "".join(f'<a href="{h}"{" class=\"on\"" if t == on else ""}>{t}{f"<b>{n}</b>" if n else ""}</a>' for t, n, h in items) + "</div>"

def page(body, drawer=""):
    return f'<div class="app">{body}{drawer}</div>'

# ---------------- Brain > Needs you ----------------
ASKS = [
 ("Sarwan Rao", "asks you to confirm and pay the solar monitoring repair estimate", "Email · 27 Nov · Tea &amp; Coffee › Ghatia", "Me"),
 ("Kunal Minotra", "asks for the purchase order for sharpening of segment, Chandighat", "Email digest · 27 Nov · Tea &amp; Coffee › Chandighat", "Me"),
 ("Subhangee", "asks Reshma to make the Salasar One credit policy exhaustive", "Email digest · 27 Nov · BTW › Salasar · you're in Cc", "No one"),
 ("Dipak Agarwal", "asks for the Clapgrow quotation for IRDA compliance", "Email digest · 27 Nov · BTW › Clapgrow", "Them"),
 ("Charity auction", ": transfer of funds to the Chief Minister's Relief Fund, Assam", "Email · 28 Nov · Tea &amp; Coffee › Industry", ""),
 ("ProfitEdge and Clapgrow", ": auto debit activation", "Email · 29 Nov · Money", "No one"),
]

def needs_rows(menu_on=None, sel=None, compact=False):
    rows = []
    for i, (who, what, meta, sug) in enumerate(ASKS):
        if compact and i > 3:
            break
        chip = f'<span class="sug">suggests {sug}</span>' if sug else '<span class="m">no guess</span>'
        menu = ""
        if menu_on == i:
            menu = f'''<div class="menu" role="menu" aria-label="Who acts?">
<a href="Main.dc.html" class="hi" role="menuitem"><span><b style="font-weight:600">Me</b> <span class="sug" style="margin-left:4px">suggested</span><span class="d">A task on your plate, "for Sarwan"</span></span><span class="k">1</span></a>
<a href="Main.dc.html" role="menuitem"><span><b style="font-weight:600">Them</b><span class="d">You're waiting on them; checked in 3 days</span></span><span class="k">2</span></a>
<a href="Main.dc.html" role="menuitem"><span><b style="font-weight:600">No one</b><span class="d">FYI: kept on the person, no task</span></span><span class="k">3</span></a>
<div style="border-top:1px solid #3F3F3F;margin:4px 0"></div>
<a href="W3-Email.dc.html" role="menuitem"><span>Open the email</span><span class="k">↵</span></a>
</div>'''
        rows.append(f'''<div class="row{" sel" if sel == i else ""}">
<div class="x"><a href="W3-Email.dc.html" class="t" style="color:#EDEDED;text-decoration:none"><b>{who}</b> {what}</a><div class="m">{meta}</div></div>
{"" if compact else chip}
<a class="btn" href="{"Main.dc.html" if menu_on == i else "W2-WhoActs.dc.html"}" aria-haspopup="menu">Who acts? <span aria-hidden="true">▾</span></a>
{menu}
</div>''')
    return "".join(rows)

def needs_main(menu_on=None, sel=None, compact=False):
    stats = '' if compact else '''<div class="stats">
<div class="stat"><span class="k">Came in since yesterday</span><span class="v">2</span><span class="d">from 2 sources</span></div>
<a class="stat" href="Main.dc.html"><span class="k">Filed on its own</span><span class="v">1</span><span class="d">see in Activity</span></a>
<div class="stat on"><span class="k">Needs you</span><span class="v">7</span><span class="d">about 2 minutes</span></div>
<a class="stat" href="W6-Stuck.dc.html"><span class="k">Stuck</span><span class="v" style="color:#E0A33B">4</span><span class="d">oldest 9 days</span></a>
</div>'''
    filed = '' if compact else '''<div class="m" style="font-weight:600;color:#A3A3A3">Filed as below unless you change it · 1</div>
<div class="box"><div class="row"><div class="x"><span class="t"><b>Parcon Guwahati</b> confirms your teas are in Sale 2026/51</span><div class="m">Email digest · 27 Nov · filed under Tea &amp; Coffee › Sales</div></div><a class="btn" href="Main.dc.html">Change <span aria-hidden="true">▾</span></a></div></div>
<div class="foot"><span>Every answer has Undo, in Activity. Keys 1, 2 and 3 answer the row you're on.</span><a class="btn p" href="Main.dc.html">File the other 1</a></div>'''
    return f'''<main class="main">
{head("Brain", "Reads everything that comes in and files it. Here it asks only what it couldn't decide.")}
{tabs([("Needs you", "7", "Main.dc.html"), ("Activity", "", "Main.dc.html"), ("Sources", "", "Main.dc.html")], "Needs you")}
{stats}
<div class="m" style="font-weight:600;color:#A3A3A3">Who acts? · 6</div>
<div class="box" style="overflow:visible">{needs_rows(menu_on, sel, compact)}</div>
{filed}
</main>'''

S = {}
S["Main"] = ("Brain: Needs you, one button per row", page(side("brain") + needs_main()))
S["W2-WhoActs"] = ("Who acts? menu open", page(side("brain") + needs_main(menu_on=0, sel=0)))

EMAIL_DRAWER = '''<aside class="drawer" aria-label="The email">
<div class="dtop"><a class="btn g" href="W4-ChatRule.dc.html">Chat about this</a><a class="btn g" href="W3-Email.dc.html">Open full page</a><a class="btn g" href="Main.dc.html" aria-label="Close">✕</a></div>
<div class="crumb">Brain › Needs you › Email</div>
<h2 class="h2">Solar monitoring repair estimate</h2>
<div class="m">Sarwan Rao · 27 Nov, 11:42 · to you · Tea &amp; Coffee › Ghatia</div>
<div class="ask"><span class="q">Sarwan asks you to confirm the estimate and release the payment. Who acts?</span>
<div style="display:flex;gap:8px;align-items:center"><a class="btn p" href="Main.dc.html">Me <span class="sug" style="background:#DCE8FA;color:#1C2433">suggested</span></a><a class="btn" href="Main.dc.html">Them</a><a class="btn" href="Main.dc.html">No one</a></div></div>
<div class="mail">
<div class="h"><b>From</b> Sarwan Rao &lt;[sarwan's address]&gt;<br><b>To</b> you · <b>Cc</b> Ghatia office<br><b>Subject</b> Solar monitoring repair estimate</div>
<div>Dear Sir,</div>
<div>The monitoring system at the Ghatia solar plant has been down since 19 November. The vendor's estimate for the repair is attached: [amount].</div>
<div>Please confirm, so we can release the advance and book the visit this week.</div>
<div>Regards,<br>Sarwan</div>
<div><span class="badge">Repair estimate.pdf · 2 pages</span></div>
</div>
<div class="m">From the <a href="W3-Email.dc.html">email digest of 27 Nov</a> (24 emails) · <a href="W9-Rules.dc.html">Always ask about Sarwan Rao</a></div>
</aside>'''
S["W3-Email"] = ("Click a row: the drawer opens that email", page(side("brain") + needs_main(sel=0, compact=True), EMAIL_DRAWER))

# ---------------- Today ----------------
def today_main(compact=False):
    cal = '' if compact else '''<div style="width:330px;flex:none;display:flex;flex-direction:column;gap:8px">
<div class="m" style="font-weight:600;color:#A3A3A3">Calendar</div>
<div class="box">
<div class="row"><span class="m" style="width:60px">11:00</span><div class="x">BTW weekly<div class="m">45 min · Meet</div></div></div>
<div class="row"><span class="m" style="width:60px">16:00</span><div class="x">SAP B1 proof of concept demo<div class="m">with Subhangee</div></div></div>
<div class="row"><span class="m" style="width:60px">18:30</span><div class="x">CIS finance committee</div></div>
</div></div>'''
    return f'''<main class="main">
{head("Today", "Monday 30 November", "")}
{tabs([("Day", "", "W5-Today.dc.html"), ("Week", "", "W5-Today.dc.html"), ("Month", "", "W5-Today.dc.html"), ("Year", "", "W5-Today.dc.html")], "Day")}
<div class="stats">
<a class="stat" href="W5-Today.dc.html"><span class="k">People waiting on me</span><span class="v">3</span><span class="d">oldest 4 days</span></a>
<a class="stat" href="W5-Today.dc.html"><span class="k">I'm waiting on</span><span class="v">8</span><span class="d">2 to check today</span></a>
<a class="stat on" href="W6-Stuck.dc.html" style="border-color:#6B5426"><span class="k">Stuck</span><span class="v" style="color:#E0A33B">4</span><span class="d">oldest 9 days · see them</span></a>
<a class="stat" href="W5-Today.dc.html"><span class="k">Done this week</span><span class="v">12</span><span class="d">5 by the Brain</span></a>
</div>
<div style="display:flex;gap:20px;min-height:0">
<div style="flex:1;min-width:0;display:flex;flex-direction:column;gap:8px">
<div class="m" style="font-weight:600;color:#A3A3A3">Your plate · 5</div>
<div class="box">
<div class="row"><span class="dot" style="border:1.5px solid #8E8E8E;width:16px;height:16px;border-radius:5px"></span><div class="x">Review the SAP B1 demo deck <span class="badge" style="color:#E0A33B;background:#2A2418">for Subhangee</span><div class="m">BTW · before 16:00</div></div></div>
<div class="row"><span class="dot" style="border:1.5px solid #8E8E8E;width:16px;height:16px;border-radius:5px"></span><div class="x">Drainage review, Ghillidary<div class="m">Goal step · Make Ghillidary profitable</div></div></div>
<div class="row"><span class="dot" style="border:1.5px solid #8E8E8E;width:16px;height:16px;border-radius:5px"></span><div class="x">Answer Amit on the proposal date <span class="badge" style="color:#E0A33B;background:#2A2418">for Amit</span><div class="m">BTW · asked 26 Nov</div></div></div>
<div class="row"><span class="dot" style="border:1.5px solid #8E8E8E;width:16px;height:16px;border-radius:5px"></span><div class="x">Check: Prerna and Anindita's stock check<div class="m">Waiting since 24 Nov · check day today</div></div></div>
<div class="row"><span class="dot" style="border:1.5px solid #8E8E8E;width:16px;height:16px;border-radius:5px"></span><div class="x">Read: Assam land ceiling amendment note<div class="m">Read later</div></div></div>
</div></div>
{cal}
</div>
</main>'''

S["W5-Today"] = ("Today: the Stuck card", page(side("today") + today_main()))

CHAT = '''<aside class="drawer" aria-label="Chat">
<div class="dtop"><span class="crumb" style="margin-right:auto">Chat</span><a class="btn g" href="W5-Today.dc.html" aria-label="Close">✕</a></div>
<div class="me">When Sarwan Rao emails me for a decision, or anything waiting on my decision sits for days, put it in Stuck.</div>
<div class="ai" style="display:flex;flex-direction:column;gap:10px">
<span>Here's the rule I'll keep. Check it reads right:</span>
<div class="rule">
<div><span class="k">When it comes in</span>Sarwan Rao asks you to decide something → note it as a decision waiting on you</div>
<div><span class="k">If it sits</span>Any decision waiting on you, not made in 5 days → Stuck, under its area</div>
</div>
<span>It already matches 2 things: Sarwan's solar repair estimate (9 days) and Kunal's purchase order (6 days).</span>
<div style="display:flex;gap:8px"><a class="btn p" href="W6-Stuck.dc.html">Keep the rule</a><a class="btn" href="W4-ChatRule.dc.html">Change</a></div>
</div>
<div class="me">Make it 3 days for Sarwan.</div>
<div class="ai">Done: Sarwan's decisions after 3 days, everything else after 5. <a href="W9-Rules.dc.html" style="color:#C7DEFF">See it in Rules</a></div>
<div style="flex:1"></div>
<label class="in" for="chatin" style="cursor:text"><span id="chatin">Tell me a rule, ask anything</span></label>
</aside>'''
S["W4-ChatRule"] = ("Chat: say a rule in your own words", page(side("today") + today_main(compact=True), CHAT))

# ---------------- Stuck ----------------
def stuck_main(sel=None):
    def r(i, who, what, age, btn, href="W7-StuckItem.dc.html"):
        return f'''<div class="row ind{" sel" if sel == i else ""}"><div class="x"><a href="{href}" class="t" style="color:#EDEDED;text-decoration:none"><b>{who}</b> {what}</a></div><span class="age">{age}</span><a class="btn" href="{href}">{btn} <span aria-hidden="true">▾</span></a></div>'''
    return f'''<main class="main">
{head("Stuck", "Things that waited too long, oldest first, by area. Your rules decide what lands here.")}
<div style="display:flex;gap:8px"><span class="btn p" style="padding:4px 12px">All · 4</span><span class="btn" style="padding:4px 12px">Decisions for me · 3</span><span class="btn" style="padding:4px 12px">Waiting on others · 1</span></div>
<div class="box">
<div class="grp">Career <span class="m">4</span></div>
<div class="part"><span>Tea &amp; Coffee › Ghatia</span><span>1</span></div>
{r(0, "Sarwan Rao", "asks you to confirm and pay the solar monitoring repair estimate", "9 days", "Decide")}
<div class="part"><span>Tea &amp; Coffee › Chandighat</span><span>1</span></div>
{r(1, "Kunal Minotra", "asks for the purchase order for sharpening of segment", "6 days", "Decide")}
<div class="part"><span>BTW › Salasar</span><span>1</span></div>
{r(2, "Reshma", "is to make the Salasar One credit policy exhaustive; you're waiting on her", "8 days", "Nudge")}
<div class="part"><span>BTW › Clapgrow</span><span>1</span></div>
{r(3, "Dipak Agarwal", "asks for the Clapgrow quotation for IRDA compliance", "5 days", "Decide")}
</div>
<div class="m">Here because of your rule "Decisions waiting on you" (Sarwan after 3 days, others after 5). <a href="W9-Rules.dc.html">Rules</a> · Decide gives Yes, No or Ask about it; Nudge drafts a message for your OK.</div>
</main>'''
S["W6-Stuck"] = ("Stuck, grouped by area and part", page(side("today") + stuck_main()))

TASK = '''<aside class="drawer" aria-label="The decision">
<div class="dtop"><a class="btn g" href="W4-ChatRule.dc.html">Chat about this</a><a class="btn g" href="W7-StuckItem.dc.html">Open full page</a><a class="btn g" href="W6-Stuck.dc.html" aria-label="Close">✕</a></div>
<div class="crumb">Stuck › Decision</div>
<h2 class="h2">Confirm and pay the solar monitoring repair estimate</h2>
<div class="m">Asked by Sarwan Rao · 27 Nov · waiting 9 days · Tea &amp; Coffee › Ghatia</div>
<div class="ask"><span class="q">Your decision</span>
<div style="display:flex;gap:8px"><a class="btn p" href="W6-Stuck.dc.html">Yes, go ahead</a><a class="btn" href="W6-Stuck.dc.html">No</a><a class="btn" href="W6-Stuck.dc.html">Ask about it</a></div>
<span class="m" style="color:#A9C4EA">Each drafts a reply to Sarwan. You see it before it goes.</span></div>
<div class="m" style="font-weight:600;color:#A3A3A3">Where it came from</div>
<a class="mail" href="W3-Email.dc.html" style="color:#EDEDED;text-decoration:none"><div class="h" style="border:0;padding:0"><b>Sarwan Rao</b> · 27 Nov · Solar monitoring repair estimate</div><div class="m">The monitoring system at the Ghatia solar plant has been down since 19 November. The vendor's estimate is attached…</div><span class="badge" style="align-self:flex-start">Repair estimate.pdf</span></a>
<div class="m" style="font-weight:600;color:#A3A3A3">What happened</div>
<div class="m">27 Nov · came in; you answered Who acts? with Me<br>30 Nov · moved to Stuck by your rule (Sarwan after 3 days)</div>
</aside>'''
S["W7-StuckItem"] = ("Click a Stuck row: the decision opens", page(side("today") + stuck_main(sel=0), TASK))

# ---------------- Goals > By area ----------------
def cnt(s=0, w=0, me=0):
    out = []
    if s: out.append(f'<span class="c-stuck">{s} stuck</span>')
    if w: out.append(f'<span class="c-wait">{w} waiting</span>')
    if me: out.append(f'<span class="c-me">{me} for me</span>')
    return '<span class="cnt">' + "".join(out) + "</span>"

S["W8-ByArea"] = ("Goals by area: the map", page(side("goals") + f'''<main class="main">
{head("Goals", "Your areas, what's open in each, and the Brain's line on each part.")}
{tabs([("By area", "", "W8-ByArea.dc.html"), ("All tasks", "", "W8-ByArea.dc.html"), ("No goal", "", "W8-ByArea.dc.html"), ("Cycles", "", "W8-ByArea.dc.html")], "By area")}
<div class="box tree">
<div class="a1" style="border-top:0"><span class="dot" style="background:#7CB7FF"></span><b style="font-weight:600;flex:1">Career</b>{cnt(4, 6, 9)}</div>
<a class="a2" href="W6-Stuck.dc.html"><div style="flex:1;min-width:0"><b style="font-weight:500">BTW</b><div class="line">The Salasar credit policy has waited on Reshma 8 days. SAP B1 demo today at 4 pm.</div></div>{cnt(2, 3, 5)}</a>
<a class="a3" href="W6-Stuck.dc.html"><div style="flex:1">Salasar</div>{cnt(1, 1, 1)}</a>
<a class="a3" href="W6-Stuck.dc.html"><div style="flex:1">Clapgrow</div>{cnt(1, 0, 2)}</a>
<a class="a2" href="W6-Stuck.dc.html"><div style="flex:1;min-width:0"><b style="font-weight:500">Tea &amp; Coffee</b><div class="line">Two decisions are with you: the Ghatia solar repair and the Chandighat purchase order.</div></div>{cnt(2, 3, 4)}</a>
<a class="a3" href="W6-Stuck.dc.html"><div style="flex:1;min-width:0">Ghillidary<div class="line">Goal: make Ghillidary profitable · 3 of 5 steps this week</div></div>{cnt(0, 1, 2)}</a>
<a class="a3" href="W6-Stuck.dc.html"><div style="flex:1;min-width:0">Ghatia<div class="line">Solar repair estimate waiting on your decision, 9 days</div></div>{cnt(1, 0, 1)}</a>
<a class="a3" href="W6-Stuck.dc.html"><div style="flex:1">Chandighat</div>{cnt(1, 2, 1)}</a>
<div class="a1"><span class="dot" style="background:#B48CE0"></span><b style="font-weight:600;flex:1">Mind</b>{cnt(0, 0, 1)}</div>
<div class="a1"><span class="dot" style="background:#6CC48A"></span><b style="font-weight:600;flex:1">Money</b>{cnt(0, 0, 1)}</div>
<div class="a1"><span class="dot" style="background:#E08C8C"></span><span style="flex:1"><b style="font-weight:600">Relationships, Health, Emotions, Environment</b> <span class="m">· nothing open</span></span></div>
</div>
<div class="m">Tap a part to see its items. Counts and lines are the Brain's, from what came in; the order is most stuck first.</div>
</main>'''))

# ---------------- Settings > Rules ----------------
def rule(name, when, sits, made, used):
    sits_html = f'<div><span class="k" style="font-size:12px;color:#8E8E8E;display:block">If it sits</span>{sits}</div>' if sits else ""
    return f'''<div class="row" style="align-items:flex-start;padding:14px 20px"><div class="x" style="display:flex;flex-direction:column;gap:6px">
<b style="font-weight:600">{name}</b>
<div><span style="font-size:12px;color:#8E8E8E;display:block">When it comes in</span>{when}</div>
{sits_html}
<div class="m">{made} · used {used}</div></div>
<button class="sw" aria-label="Rule on" aria-pressed="true"><i></i></button><a class="btn" href="W4-ChatRule.dc.html">Change</a></div>'''

S["W9-Rules"] = ("Settings: rules in plain words", page(side("settings") + f'''<main class="main">
{head("Settings", "How Life OS works for you.")}
{tabs([("General", "", "W9-Rules.dc.html"), ("Brain", "", "W9-Rules.dc.html"), ("Rules", "3", "W9-Rules.dc.html"), ("Sources", "", "W9-Rules.dc.html"), ("AI", "", "W9-Rules.dc.html")], "Rules")}
<div class="foot" style="color:#A3A3A3;font-size:14px"><span>Say a rule in Chat in your own words. Each is shown here the way the Brain will follow it.</span><a class="btn p" href="W4-ChatRule.dc.html">New rule in Chat</a></div>
<div class="box">
{rule("Decisions waiting on you", "Sarwan Rao asks you to decide something → note it as a decision waiting on you", "Any decision waiting on you → Stuck, under its area: Sarwan's after 3 days, everything else after 5", "Made in Chat · 30 Nov", "2 times")}
{rule("Newsletters and no-reply senders", "A newsletter or a no-reply sender → Read later, never a task", "", "Built in", "212 times")}
{rule("Always ask about Unigrow", "Anything from unigrow → always ask you, never file on its own", "", "Made from Needs you · 22 Nov", "4 times")}
</div>
</main>'''))

order = ["Main", "W2-WhoActs", "W3-Email", "W4-ChatRule", "W5-Today", "W6-Stuck", "W7-StuckItem", "W8-ByArea", "W9-Rules"]
rows = [["Main", "W2-WhoActs", "W3-Email"], ["W4-ChatRule", "W5-Today", "W6-Stuck", "W7-StuckItem"], ["W8-ByArea", "W9-Rules"]]
titles = ["1 · Brain › Needs you: one button, and a click opens the email", "2 · Rules in Chat, Today's Stuck card, the Stuck list", "3 · The area map, and rules in Settings"]
boards, notes = {}, {}
y = 0
for ri, row in enumerate(rows):
    for ci, k in enumerate(row):
        boards[f"{k}.dc.html"] = {"x": ci * 1520, "y": y, "w": 1440, "h": 900, "title": S[k][0], "is_interactive": True}
    notes[f"row{ri+1}"] = {"x": 0, "y": y - 300, "text": titles[ri], "kind": "title1", "maxW": len(row) * 1520 - 80}
    y += 900 + 420
notes["about"] = {"x": 0, "y": y - 200, "w": 640, "fill": "blue",
                  "text": "Press Play on the first screen to click through. People, areas and email subjects are from your Life OS; the email text, ages and counts are examples."}
canvas = {"v": 3, "createdOnFiles": {"v": 1, "at": datetime.datetime.now(datetime.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")},
          "title": "Life OS web: Needs you, rules from Chat, Stuck and areas", "launch": {"view": "canvas"}, "pages": [],
          "boards": boards, "order": [f"{k}.dc.html" for k in order], "notes": notes, "designSystems": []}
json.dump(canvas, open(f"{OUT}/canvas.json", "w"), indent=1)

TPL = '''<!doctype html>
<html lang="en">
<head>
<meta charset="utf-8">
<title>Life OS: {title}</title>
<script src="./support.js"></script>
<link rel="stylesheet" href="{css}">
</head>
<body>
<x-dc>
<helmet>
<link href="https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600&amp;display=swap" rel="stylesheet">
<style>
body{{margin:0}}
a{{color:#7CB7FF}}a:hover{{color:#A9CFFF}}
</style>
</helmet>
{body}
</x-dc>
<script type="text/x-dc" data-dc-script data-props='{{"$preview":{{"width":1440,"height":900}}}}'>
class Component extends DCLogic {{
renderVals() {{
return {{}};
}}
}}
</script>
</body>
</html>
'''
for k, (t, b) in S.items():
    open(f"{OUT}/{k}.dc.html", "w").write(TPL.format(title=t, css=CSS, body=b))
print("ok", len(S))
