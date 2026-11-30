import json, os
exec(open("/home/claude/wf/gen.py").read().split("S = {}")[0])  # CSS, OUT, sb()

EXTRA = """.slice{display:flex;gap:8px;align-items:center;flex-wrap:wrap;border:1.5px solid #CFCFCB;border-radius:10px;padding:8px 10px;background:#FFF}
.pill{border:1.5px solid #9A9A95;border-radius:999px;padding:3px 12px;font-size:13px;background:#FFF;white-space:nowrap}
.pill b{font-weight:600}
.pill.on{border-color:#5B7FB8;background:#EEF3FB}
.dd{border:1.5px solid #9A9A95;border-radius:10px;background:#FFF;padding:10px 12px;display:flex;flex-direction:column;gap:4px;font-size:13px;box-shadow:none}
.dd .it{display:flex;justify-content:space-between;gap:8px;padding:3px 4px;border-radius:5px}
.dd .it.on{background:#EEF3FB}
.bars{display:flex;align-items:flex-end;gap:10px;height:90px;padding-top:6px}
.bars div{flex:1;display:flex;flex-direction:column;align-items:center;gap:4px;font-size:11px;color:#7A7A75}
.bars i{display:block;width:100%;background:#CFCFCB;border-radius:3px 3px 0 0}
.bars i.p{background:#E9E9E5;border:1.5px dashed #AFAFAA}"""

def slicer(time="This week", area="All areas", src="All sources", goal="Any goal", on=()):
    p = lambda k, v: f'<span class="pill{" on" if k in on else ""}">{k} · <b>{v}</b> ▾</span>'
    return f'''<div class="slice">{p("Time", time)}{p("Area", area)}{p("Sources", src)}{p("Goal", goal)}
<span style="flex:1"></span><a class="b" href="F10-SliceMenus.dc.html">Change slice</a><span class="b">Save as page</span></div>'''

S = {}
S["F8-SliceDefault"] = ("Every page has the same four slices", 1440, 900, f'''<main class="mn">
<div style="display:flex;justify-content:space-between;align-items:baseline"><h1 class="ttl">Life</h1><span class="meta">kept by the Brain · 3 changes since yesterday</span></div>
{slicer()}
<div class="read">A heavy BTW week with the SAP B1 demo today. Tea &amp; Coffee has <span class="chg">two decisions waiting on you</span>; everything else is moving.</div>
<div class="sec">CAREER</div>
<div class="bx">
<div class="row"><span><b style="font-weight:600">BTW</b> · SAP B1 demo 4 pm; Reshma's credit policy 8 days late</span><span class="tag w">1 stuck</span></div>
<div class="row"><span><b style="font-weight:600">Tea &amp; Coffee</b> · two decisions waiting on you; Ghillidary 3 of 5 steps</span><span class="tag w">2 stuck</span></div>
</div>
<div class="sec">MONEY · MIND · RELATIONSHIPS</div>
<div class="bx"><div class="row"><span>Quiet this week</span><span class="tag">quiet</span></div></div>
<span class="anno">"This week" is just Life with Time set to This week. Stuck is Life with Show set to Stuck. A saved page is a saved slice.</span>
</main>''', "life", False)

S["F9-SliceTea"] = ("Sliced: Tea & Coffee, this quarter, ERP and email", 1440, 900, f'''<main class="mn">
<div style="display:flex;justify-content:space-between;align-items:baseline"><h1 class="ttl">Tea &amp; Coffee · this quarter</h1><span class="meta">Oct – Dec · cycle week 9 of 12</span></div>
{slicer("This quarter", "Tea &amp; Coffee", "ERP-RMT, Email, Calendar", "Any goal", on=("Time", "Area", "Sources"))}
<div class="read">Made tea is behind plan in November and catching up; bought leaf is up. Two decisions of yours are holding up Ghatia and Chandighat.</div>
<div class="two">
<div class="bx"><span class="sec" style="margin:0">MADE TEA VS PLAN · FROM ERP-RMT</span>
<div class="bars"><div><i style="height:62px"></i>Oct</div><div><i class="p" style="height:70px"></i>plan</div><div><i style="height:48px"></i>Nov</div><div><i class="p" style="height:66px"></i>plan</div><div><i style="height:22px"></i>Dec so far</div><div><i class="p" style="height:40px"></i>plan</div></div>
<span class="meta">Each bar opens the ERP report it came from</span></div>
<div class="bx"><span class="sec" style="margin:0">BY PART</span>
<div class="row"><span>Ghillidary · goal 3 of 5 steps</span><span class="tag">on track</span></div>
<div class="row"><span>Ghatia · solar repair estimate waiting on you</span><span class="tag w">stuck</span></div>
<div class="row"><span>Chandighat · purchase order waiting on you</span><span class="tag w">stuck</span></div>
<div class="row"><span>Sales · Sale 2026/51 teas included</span><span class="tag">new</span></div></div>
</div>
<div class="bx"><span class="sec" style="margin:0">BY MONTH</span>
<div class="row"><span><b style="font-weight:600">October</b> · drainage programme started; 3 meetings with Kunal</span></div>
<div class="row"><span><b style="font-weight:600">November</b> · <span class="chg">solar monitoring down at Ghatia</span>; Ghillidary numbers sent</span></div>
<div class="row"><span><b style="font-weight:600">December</b> · Chandighat purchase order; charity auction funds</span></div></div>
<span class="meta">Sources in this slice: ERP-RMT 18 records · Email 64 · Calendar 9</span>
</main>''', "life", False)

S["F10-SliceMenus"] = ("The four slice menus", 1440, 900, f'''<main class="mn">
<div style="display:flex;justify-content:space-between;align-items:baseline"><h1 class="ttl">Life</h1><span class="meta">all four menus shown open, for the wireframe</span></div>
{slicer()}
<div style="display:grid;grid-template-columns:repeat(4,minmax(0,1fr));gap:14px">
<div class="dd"><b style="font-weight:600">Time</b>
<div class="it"><span>Today</span></div><div class="it on"><span>This week</span></div><div class="it"><span>This month</span></div>
<div class="it"><span>This quarter</span><span class="meta">cycle 9 of 12</span></div><div class="it"><span>This year</span></div>
<div class="it"><span>Last week, last month…</span></div><div class="it"><span>Pick dates…</span></div>
<span class="meta">The page's shape follows: a day by hour, a week by day, a month by week, a quarter by month</span></div>
<div class="dd"><b style="font-weight:600">Area</b>
<div class="it on"><span>All areas</span></div>
<div class="it"><span>Career</span></div><div class="it"><span>&nbsp;&nbsp;BTW</span><span class="meta">Salasar, Clapgrow</span></div>
<div class="it"><span>&nbsp;&nbsp;Tea &amp; Coffee</span><span class="meta">Ghillidary, Ghatia…</span></div>
<div class="it"><span>Mind</span></div><div class="it"><span>Money</span></div><div class="it"><span>Relationships</span></div>
<span class="meta">Pick an area, a part, or several</span></div>
<div class="dd"><b style="font-weight:600">Sources</b>
<div class="it on"><span>All sources</span></div>
<div class="it"><span>☑ Email · personal</span><span class="meta">412</span></div><div class="it"><span>☑ Email · Rungamattee</span><span class="meta">296</span></div>
<div class="it"><span>☑ Calendar</span><span class="meta">62</span></div><div class="it"><span>☑ Chat and Hermes</span><span class="meta">38</span></div>
<div class="it"><span>☐ Raven · BTW</span><span class="meta">to connect</span></div><div class="it"><span>☐ ERP-RMT</span><span class="meta">to connect</span></div>
<div class="it"><span>☑ Files</span><span class="meta">27</span></div></div>
<div class="dd"><b style="font-weight:600">Goal</b>
<div class="it on"><span>Any goal</span></div>
<div class="it"><span>Make Ghillidary profitable</span></div><div class="it"><span>Take Foxin live by 4 Dec</span></div>
<div class="it"><span>No goal</span><span class="meta">what doesn't serve one</span></div>
<span class="meta">With the goals module off, this menu is hidden</span></div>
</div>
<div class="bx dash"><span><b style="font-weight:600">Or say it in Chat:</b> "Show me Tea &amp; Coffee this quarter from the ERP and email" sets the four slices and opens the page.</span>
<span class="meta">The slice is in the link, so a page can be bookmarked or shared as it is. Save as page pins it in the sidebar.</span></div>
</main>''', "life", False)

S["P3-PhoneSlice"] = ("Phone: the slices as a row of chips", 390, 844, f'''<main class="mn" style="padding:18px 16px">
<div style="display:flex;justify-content:space-between"><h1 class="ttl" style="font-size:20px">Life</h1><span class="meta">3 changes</span></div>
<div style="display:flex;gap:6px;overflow:hidden;white-space:nowrap"><span class="pill on">This week ▾</span><span class="pill">All areas ▾</span><span class="pill">All sources ▾</span><span class="pill">Any goal ▾</span></div>
<div class="read" style="font-size:15px">A heavy BTW week. Tea &amp; Coffee has <span class="chg">two decisions waiting on you</span>.</div>
<div class="bx"><div class="row"><span>BTW · credit policy late</span><span class="tag w">1</span></div><div class="row"><span>Tea &amp; Coffee · 2 decisions</span><span class="tag w">2</span></div><div class="row"><span>Money · Mind</span><span class="tag">quiet</span></div></div>
<div class="bx dash"><span class="meta">Tap a chip for its menu as a sheet; swipe the chips sideways</span></div>
</main>''', None, False)

TPL = open("/home/claude/wf/gen.py").read().split("TPL = '''")[1].split("'''")[0]
TPL = TPL.replace("a{{color:#2B2B2B}}a:hover{{color:#000}}", "a{{color:#2B2B2B}}a:hover{{color:#000}}\n" + EXTRA.replace("{", "{{").replace("}", "}}"))
for k, (t, w, h, body, on, withday) in S.items():
    open(f"{OUT}/{k}.dc.html", "w").write(TPL.format(title=t, css=CSS, w=w, h=h, sidebar=sb(on) if w > 1000 else "", body=body, right=""))

c = json.load(open(f"{OUT}/canvas.json"))
x, y = 0, 4400
for k in ["F8-SliceDefault", "F9-SliceTea", "F10-SliceMenus", "P3-PhoneSlice"]:
    t, w, h = S[k][0], S[k][1], S[k][2]
    c["boards"][f"{k}.dc.html"] = {"x": x, "y": y, "w": w, "h": h, "title": t, "is_interactive": True, "page": "wire"}
    if f"{k}.dc.html" not in c["order"]:
        c["order"].append(f"{k}.dc.html")
    x += w + 80
c["notes"]["wrow4"] = {"x": 0, "y": y - 300, "text": "4 · Slices: time, area, sources and goal, on every page", "kind": "title1", "maxW": x - 80, "page": "wire"}
c["notes"]["wabout"].update({"x": 1000, "y": 2640})
json.dump(c, open(f"{OUT}/canvas.json", "w"), indent=1)
print("ok")
