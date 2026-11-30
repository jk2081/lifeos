import json, os
exec(open("/home/claude/wf/gen.py").read().split("S = {}")[0])  # CSS, OUT, sb()
exec(open("/home/claude/wf/gen2.py").read().split("S = {}")[0].split("exec(")[0] if False else "")
g2 = open("/home/claude/wf/gen2.py").read()
exec(g2[g2.index("EXTRA = "):g2.index("\nS = {}")])  # EXTRA, slicer()

CAL = """.cal{display:grid;grid-template-columns:52px repeat(7,minmax(0,1fr));border:1.5px solid #CFCFCB;border-radius:10px;background:#FFF;overflow:hidden}
.cal .hd{font-size:12px;color:#6E6E69;padding:6px 6px;border-left:1px solid #E6E6E2;border-bottom:1.5px solid #CFCFCB}
.cal .hd b{font-size:15px;color:#2B2B2B;font-weight:600;margin-left:4px}
.cal .hd.today{background:#EEF3FB}
.cal .ad{border-left:1px solid #E6E6E2;border-bottom:1px solid #E6E6E2;padding:3px;min-height:26px}
.cal .hrs{display:flex;flex-direction:column}
.cal .hrs span{height:44px;font-size:11px;color:#8A8A85;text-align:right;padding-right:6px}
.cal .col{position:relative;border-left:1px solid #E6E6E2;height:528px;background:repeating-linear-gradient(#FFF 0 43px,#EFEFEC 43px 44px)}
.ev{position:absolute;left:3px;right:3px;border-radius:6px;padding:3px 6px;font-size:12px;line-height:1.3;overflow:hidden;border:1.5px solid #8A8A85;background:#F2F2EF}
.ev .tm{color:#6E6E69;font-size:11px;display:block}
.a-btw{background:#E3EBF7;border-color:#8FA9D3}
.a-tea{background:#E5F2E7;border-color:#8DBB95}
.a-cis{background:#F0E8F5;border-color:#B89CC9}
.ev.task{background:#FFF;border-style:solid;border-color:#9A9A95}
.ev.inv{background:#FFF;border-style:dashed;border-color:#5B7FB8}
.ev.drop{background:#FFFBEA;border:2px dashed #D9B65C}
.ev.sel{outline:2.5px solid #2B2B2B;outline-offset:1px}
.allday{font-size:11px;border-radius:4px;padding:1px 6px;border:1.5px solid #8FA9D3;background:#E3EBF7}
.leg{display:flex;gap:12px;font-size:12px;color:#6E6E69;align-items:center;flex-wrap:wrap}
.leg i{display:inline-block;width:14px;height:10px;border-radius:3px;margin-right:4px;vertical-align:-1px;border:1.5px solid #8A8A85}
.seg2{display:inline-flex;border:1.5px solid #9A9A95;border-radius:8px;overflow:hidden;font-size:13px}
.seg2 span{padding:3px 12px}
.seg2 span.on{background:#2B2B2B;color:#FFF}
.mo{display:grid;grid-template-columns:repeat(7,minmax(0,1fr));border:1.5px solid #CFCFCB;border-radius:10px;background:#FFF;overflow:hidden}
.mo div{border-left:1px solid #E6E6E2;border-top:1px solid #E6E6E2;min-height:104px;padding:4px 6px;font-size:12px;display:flex;flex-direction:column;gap:2px}
.mo div.h{min-height:0;border-top:0;color:#6E6E69;font-weight:600}
.mo .n{font-weight:600;font-size:13px}
.mo .e{border-radius:4px;padding:0 4px;white-space:nowrap;overflow:hidden}
.mo .dim{color:#B5B5B0}"""

START = 8  # 08:00, 44px an hour, 12 hours
def ev(day_events, h0, h1, title, cls, extra=""):
    top = (h0 - START) * 44
    hgt = max((h1 - h0) * 44 - 2, 22)
    hh = lambda h: f"{int(h):02d}:{int(round((h % 1) * 60)):02d}"
    day_events.append(f'<a class="ev {cls}" href="F12-CalEvent.dc.html" style="top:{top}px;height:{hgt}px"><span class="tm">{hh(h0)}–{hh(h1)}</span>{title}{extra}</a>')

def week_grid(sel=None):
    days = [("Mon", 30), ("Tue", 1), ("Wed", 2), ("Thu", 3), ("Fri", 4), ("Sat", 5), ("Sun", 6)]
    cols = {d: [] for d, _ in days}
    ev(cols["Mon"], 11, 11.75, "BTW weekly", "a-btw")
    ev(cols["Mon"], 16, 17, "SAP B1 proof of concept demo", "a-btw" + (" sel" if sel else ""), "" if not sel else "")
    ev(cols["Mon"], 18.5, 19.5, "CIS finance committee", "a-cis")
    ev(cols["Tue"], 9.5, 10.5, "Salasar review", "a-btw")
    ev(cols["Tue"], 11, 12, "Foxin cut-over", "a-btw")
    ev(cols["Tue"], 13, 14, "Kunal: leaf rates", "a-tea")
    ev(cols["Tue"], 15, 16, "Clapgrow call", "a-btw")
    ev(cols["Tue"], 17, 18, "Parcon: Sale 51", "a-tea")
    ev(cols["Wed"], 10, 11, "Drainage review", "drop", '<span class="tm">drop to block · goal step</span>')
    ev(cols["Wed"], 14, 15, "Foxin go-live review", "inv", '<span class="tm">Invitation · Accept · Maybe · Decline</span>')
    ev(cols["Thu"], 10, 11, "☐ Saffron Cup report", "task")
    ev(cols["Thu"], 15, 16, "Ghillidary weekly", "a-tea")
    ev(cols["Fri"], 17, 17.75, "☐ Call Kunal", "task")
    ev(cols["Sun"], 18, 18.75, "Sunday plan", "task")
    hd = '<div class="hd" style="border-left:0"></div>' + "".join(
        f'<div class="hd{" today" if d == "Mon" else ""}">{d}<b>{n}</b>{" · full" if d == "Tue" else ""}</div>' for d, n in days)
    ad = '<div class="ad" style="border-left:0;font-size:11px;color:#8A8A85">all day</div>' + "".join(
        f'<div class="ad">{"<span class=\"allday\">Foxin go-live</span>" if d == "Fri" else ""}</div>' for d, _ in days)
    hrs = '<div class="hrs">' + "".join(f"<span>{h:02d}:00</span>" for h in range(START, START + 12)) + "</div>"
    body = hrs + "".join(f'<div class="col">{"".join(cols[d])}</div>' for d, _ in days)
    return f'<div class="cal">{hd}{ad}{body}</div>'

LEG = '''<div class="leg"><span><i class="a-btw"></i>BTW</span><span><i class="a-tea"></i>Tea &amp; Coffee</span><span><i class="a-cis"></i>CIS</span>
<span><i style="background:#FFF"></i>your task, blocked</span><span><i style="background:#FFF;border-style:dashed;border-color:#5B7FB8"></i>invitation</span>
<span style="margin-left:auto">Drag empty time to add · drag an event to move or resize · all of it goes to Google, with Undo</span></div>'''

def unscheduled():
    return '''<aside class="rp" aria-label="To place">
<b style="font-weight:600">Not on the calendar yet</b><span class="meta">Drag onto the week to block time. Nothing is blocked for you.</span>
<div class="bx" style="border-color:#D9B65C;background:#FFFBEA;padding:8px 10px"><span>☐ Drainage review · goal step</span><span class="meta">dragging → Wed 10:00–11:00</span></div>
<div class="ck"><i></i><span>Answer Amit on the proposal date</span></div>
<div class="ck"><i></i><span>Review Foxin cut-over plan · before Tue 11:00</span></div>
<div class="ck"><i></i><span>Read: land ceiling amendment note</span></div>
<div class="ai" style="background:#EEF3FB;border-radius:8px;padding:8px 10px;font-size:13px">The Brain: Wednesday 10–11 is your only free morning slot this week. <span class="b" style="margin-top:4px">Put the review there</span></div>
<div class="sec">CALENDARS · FROM SOURCES</div>
<div class="ck"><i class="d"></i><span>Personal · Google</span></div>
<div class="ck"><i class="d"></i><span>Rungamattee · Google</span></div>
<div class="ck"><i></i><span>Microsoft · not built</span></div>
</aside>'''

def head_week(title, active):
    return f'''<div style="display:flex;justify-content:space-between;align-items:center"><h1 class="ttl">{title}</h1>
<span style="display:flex;gap:10px;align-items:center"><span class="seg2"><span{" class=\"on\"" if active == "list" else ""}>List</span><span{" class=\"on\"" if active == "cal" else ""}>Calendar</span></span>
<span class="b">‹</span><span class="b">Today</span><span class="b">›</span><span class="b p">+ Event</span></span></div>'''

S = {}
S["F11-CalWeek"] = ("Working calendar: the week", 1440, 900, f'''<main class="mn" style="gap:10px">
{head_week("This week · 30 Nov – 6 Dec", "cal")}
{slicer("This week", "All areas", "All calendars", "Any goal")}
{week_grid()}
{LEG}
</main>''' + unscheduled(), "week", False)

DRAWER = '''<aside class="dr" aria-label="The meeting">
<div style="display:flex;justify-content:flex-end;gap:6px"><span class="b">Chat about this</span><span class="b">Join</span><a class="b" href="F11-CalWeek.dc.html">✕</a></div>
<span class="meta">This week › Mon 30 Nov › Meeting</span>
<h2 class="ttl" style="font-size:19px">SAP B1 proof of concept demo</h2>
<span class="meta">Mon 30 Nov, 16:00–17:00 · Google Meet · BTW</span>
<div class="bx"><div class="row"><span>Your answer</span><span><span class="b p">Going</span> <span class="b">Maybe</span> <span class="b">No</span></span></div>
<div class="row"><span>Time</span><span class="b">Move</span></div>
<div class="row"><span>People</span><span>Subhangee · [client's people]</span></div></div>
<div class="sec">WHY IT'S ON YOUR CALENDAR</div>
<div class="bx"><span>Email · Subhangee wants a Monday 4 pm demo of the SAP B1 proof of concept</span><span class="meta">27 Nov · opens the email</span></div>
<div class="sec">RELATED</div>
<div class="bx"><div class="row"><span>☐ Review the SAP B1 demo deck · for Subhangee</span><span class="meta">today</span></div>
<div class="row"><span>Page · BTW › SAP B1 proof of concept</span><span class="meta">kept by the Brain</span></div></div>
<div class="sec">YOUR NOTES · STAY IN LIFE OS</div>
<div class="bx dash"><span class="meta">Write during the meeting; after it, the Brain offers the tasks it finds.</span></div>
<span class="anno">Answer, Move and new events go to Google with Undo; notes never leave Life OS</span>
</aside>'''
S["F12-CalEvent"] = ("Click an event: that meeting opens", 1440, 900, f'''<main class="mn" style="gap:10px">
{head_week("This week", "cal")}
{week_grid(sel=True)}
</main>''' + DRAWER, "week", False)

cells = ['<div class="h">Mon</div>', '<div class="h">Tue</div>', '<div class="h">Wed</div>', '<div class="h">Thu</div>', '<div class="h">Fri</div>', '<div class="h">Sat</div>', '<div class="h">Sun</div>']
special = {
    1: ['<span class="e a-btw">5 meetings</span>', '<span class="e" style="color:#8A6410">full day</span>'],
    2: ['<span class="e" style="border:1.5px dashed #D9B65C">Drainage review</span>'],
    4: ['<span class="e a-btw">Foxin go-live</span>', '<span class="e">☐ Call Kunal</span>'],
    9: ['<span class="e a-tea">Ghillidary weekly</span>'],
    12: ['<span class="e" style="color:#8A6410">Sale 52 closes</span>'],
    14: ['<span class="e" style="border:1.5px solid #9A9A95">Trip · 3 days</span>'],
    15: ['<span class="e" style="border:1.5px solid #9A9A95">Trip</span>'],
    16: ['<span class="e" style="border:1.5px solid #9A9A95">Trip</span>'],
    18: ['<span class="e a-cis">CIS board</span>'],
    21: ['<span class="e" style="color:#2F6B3A">light week starts</span>'],
    27: ['<span class="e">12-week review</span>'],
}
lead = ['<div><span class="n dim">30</span><span class="e a-btw">SAP B1 demo</span></div>']
for d in range(1, 35):
    if d <= 31:
        items = "".join(special.get(d, []))
        cells.append(f'<div><span class="n">{d}</span>{items}</div>')
cells = cells[:7] + lead + cells[7:7 + 34]
grid = "".join(cells[:7 + 35])
S["F13-CalMonth"] = ("Working calendar: the month", 1440, 900, f'''<main class="mn" style="gap:10px">
{head_week("December", "cal")}
{slicer("This month", "All areas", "All calendars", "Any goal")}
<div class="mo">{grid}</div>
<div class="leg"><span><i class="a-btw"></i>BTW</span><span><i class="a-tea"></i>Tea &amp; Coffee</span><span><i class="a-cis"></i>CIS</span><span style="margin-left:auto">A busy day shows a count; click a day for its hours. Trips and key dates run across days.</span></div>
</main>''', "week", False)

S["P4-PhoneDay"] = ("Phone: the day, with the week strip", 390, 844, f'''<main class="mn" style="padding:18px 16px;gap:10px">
<div style="display:flex;justify-content:space-between;align-items:center"><h1 class="ttl" style="font-size:20px">Mon 30 Nov</h1><span class="seg2"><span>List</span><span class="on">Calendar</span></span></div>
<div style="display:grid;grid-template-columns:repeat(7,minmax(0,1fr));text-align:center;font-size:12px;color:#6E6E69;gap:4px">
<span style="background:#2B2B2B;color:#FFF;border-radius:8px;padding:4px 0">M<br><b>30</b></span><span>T<br><b>1</b></span><span>W<br><b>2</b></span><span>T<br><b>3</b></span><span>F<br><b>4</b></span><span>S<br><b>5</b></span><span>S<br><b>6</b></span></div>
<div class="bx" style="gap:0;padding:6px 10px">
<div class="row"><span class="meta" style="width:44px">09:00</span><span style="flex:1" class="meta">free</span></div>
<div class="row"><span class="meta" style="width:44px">11:00</span><span style="flex:1;border-radius:6px;padding:4px 8px" class="a-btw">BTW weekly · 45 min</span></div>
<div class="row"><span class="meta" style="width:44px">13:00</span><span style="flex:1;border-radius:6px;padding:4px 8px;border:1.5px solid #9A9A95">☐ Review the demo deck</span></div>
<div class="row"><span class="meta" style="width:44px">16:00</span><span style="flex:1;border-radius:6px;padding:4px 8px" class="a-btw">SAP B1 demo · Meet</span></div>
<div class="row"><span class="meta" style="width:44px">18:30</span><span style="flex:1;border-radius:6px;padding:4px 8px" class="a-cis">CIS finance committee</span></div>
</div>
<div class="bx dash"><span class="meta">Long-press an event to move it; tap empty time to add one. Swipe the strip for next week.</span></div>
</main>''', None, False)

TPL = open("/home/claude/wf/gen.py").read().split("TPL = '''")[1].split("'''")[0]
TPL = TPL.replace("a{{color:#2B2B2B}}a:hover{{color:#000}}", "a{{color:#2B2B2B}}a:hover{{color:#000}}\n" + (EXTRA + "\n" + CAL).replace("{", "{{").replace("}", "}}"))
for k, (t, w, h, body, on, _) in S.items():
    open(f"{OUT}/{k}.dc.html", "w").write(TPL.format(title=t, css=CSS, w=w, h=h, sidebar=sb(on) if w > 1000 else "", body=body, right=""))

c = json.load(open(f"{OUT}/canvas.json"))
x, y = 0, 5720
for k in ["F11-CalWeek", "F12-CalEvent", "F13-CalMonth", "P4-PhoneDay"]:
    t, w, h = S[k][0], S[k][1], S[k][2]
    c["boards"][f"{k}.dc.html"] = {"x": x, "y": y, "w": w, "h": h, "title": t, "is_interactive": True, "page": "wire"}
    if f"{k}.dc.html" not in c["order"]:
        c["order"].append(f"{k}.dc.html")
    x += w + 80
c["notes"]["wrow5"] = {"x": 0, "y": y - 300, "text": "5 · A working calendar: week, a meeting, month, phone", "kind": "title1", "maxW": x - 80, "page": "wire"}
json.dump(c, open(f"{OUT}/canvas.json", "w"), indent=1)
print("ok")
