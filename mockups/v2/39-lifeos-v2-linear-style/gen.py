import json, os
OUT = "/home/claude/v2/out/project"
os.makedirs(OUT, exist_ok=True)

CSS = """body{margin:0}
.v2{width:1440px;height:900px;display:flex;background:#101113;color:#E3E4E6;font-family:Inter,system-ui,sans-serif;font-size:13px;line-height:1.4;overflow:hidden;box-sizing:border-box;letter-spacing:-0.005em}
.v2 *{box-sizing:border-box}
.v2 a{color:inherit;text-decoration:none}
.sd{width:236px;flex:none;background:#0C0D0F;border-right:1px solid #1E2024;padding:10px 8px;display:flex;flex-direction:column;gap:1px}
.ws{display:flex;align-items:center;gap:8px;padding:6px 8px;font-weight:500;font-size:13px}
.ws i{width:20px;height:20px;border-radius:5px;background:#E3E4E6;color:#101113;font-style:normal;font-size:11px;font-weight:600;display:flex;align-items:center;justify-content:center}
.srch{display:flex;align-items:center;gap:8px;margin:6px 0 8px;padding:6px 8px;border:1px solid #1E2024;border-radius:6px;color:#7B808A;background:#121316}
.kbd{margin-left:auto;font-size:11px;color:#7B808A;border:1px solid #2A2C31;border-radius:4px;padding:0 5px}
.ni{display:flex;align-items:center;gap:9px;padding:5px 8px;border-radius:5px;color:#B4B7BE}
.ni.on{background:#1C1D21;color:#F2F2F3}
.ni .n{margin-left:auto;font-size:11px;color:#7B808A}
.sh{font-size:11px;color:#6B7079;padding:12px 8px 4px;display:flex;justify-content:space-between}
.ind{padding-left:26px}
.mn{flex:1;min-width:0;display:flex;flex-direction:column}
.bar{height:44px;border-bottom:1px solid #1E2024;display:flex;align-items:center;gap:10px;padding:0 16px}
.bar .t{font-weight:500;font-size:13px}
.chip{display:inline-flex;align-items:center;gap:6px;border:1px solid #26282D;border-radius:6px;padding:3px 8px;color:#B4B7BE;font-size:12px;background:#131417}
.ghost{color:#8A8F98;display:inline-flex;align-items:center;gap:5px;padding:3px 6px;border-radius:5px;font-size:12px}
.list{flex:1;overflow:hidden}
.gh{height:34px;display:flex;align-items:center;gap:8px;padding:0 16px;background:#141518;border-bottom:1px solid #1A1C20;font-weight:500;color:#D5D6DA}
.gh .c{color:#7B808A;font-weight:400}
.rw{height:38px;display:flex;align-items:center;gap:10px;padding:0 16px;border-bottom:1px solid #17181C;color:#E3E4E6}
.rw:hover{background:#15161A}
.rw.sel{background:#1A1B20;box-shadow:inset 2px 0 0 #6FA0F0}
.rw .ti{flex:1;min-width:0;white-space:nowrap;overflow:hidden;text-overflow:ellipsis}
.rw .ti b{font-weight:500}
.src{color:#6B7079;width:16px;flex:none;display:flex;justify-content:center}
.lab{display:inline-flex;align-items:center;gap:6px;border:1px solid #26282D;border-radius:999px;padding:1px 8px 1px 6px;font-size:12px;color:#B4B7BE;white-space:nowrap}
.dot{width:7px;height:7px;border-radius:50%;display:inline-block;flex:none}
.age{font-size:12px;color:#8A8F98;width:34px;text-align:right}
.age.w{color:#E8A13A}
.av{width:20px;height:20px;border-radius:50%;background:#2A2C33;color:#C9CBD1;font-size:10px;font-weight:600;display:flex;align-items:center;justify-content:center;flex:none}
.pk{width:430px;flex:none;border-left:1px solid #1E2024;background:#121316;display:flex;flex-direction:column;overflow:hidden}
.pk .hd{height:44px;border-bottom:1px solid #1E2024;display:flex;align-items:center;gap:8px;padding:0 14px;color:#8A8F98;font-size:12px}
.pk .bd{padding:16px 18px;display:flex;flex-direction:column;gap:14px;overflow:hidden}
.pk h2{font-size:17px;font-weight:600;margin:0;line-height:1.35;letter-spacing:-0.01em}
.props{display:grid;grid-template-columns:96px 1fr;row-gap:9px;font-size:12px}
.props span:nth-child(odd){color:#7B808A}
.act{display:flex;gap:6px;flex-wrap:wrap}
.btn{display:inline-flex;align-items:center;gap:6px;border:1px solid #2A2C31;background:#1A1B1F;color:#E3E4E6;border-radius:6px;padding:5px 10px;font-size:12px}
.btn.p{background:#3D7FE0;border-color:#3D7FE0;color:#FFF}
.btn .kbd{margin-left:4px}
.quote{border:1px solid #1E2024;border-radius:8px;padding:10px 12px;background:#0F1012;color:#B4B7BE;font-size:12.5px;line-height:1.55}
.tl{display:flex;flex-direction:column;gap:8px;font-size:12px;color:#8A8F98}
.tl div{display:flex;gap:8px;align-items:flex-start}
.ft{height:30px;border-top:1px solid #1E2024;display:flex;align-items:center;gap:14px;padding:0 16px;font-size:11px;color:#6B7079}"""

def ring(kind):
    if kind == "needs":
        return '<svg width="14" height="14" viewBox="0 0 14 14" aria-hidden="true"><circle cx="7" cy="7" r="5.5" fill="none" stroke="#E8A13A" stroke-width="1.5"></circle><path d="M7 1.5 A5.5 5.5 0 0 1 7 12.5 Z" fill="#E8A13A"></path></svg>'
    if kind == "plate":
        return '<svg width="14" height="14" viewBox="0 0 14 14" aria-hidden="true"><circle cx="7" cy="7" r="5.5" fill="none" stroke="#9AA0AA" stroke-width="1.5"></circle></svg>'
    if kind == "wait":
        return '<svg width="14" height="14" viewBox="0 0 14 14" aria-hidden="true"><circle cx="7" cy="7" r="5.5" fill="none" stroke="#6FA0F0" stroke-width="1.5" stroke-dasharray="2.2 2"></circle></svg>'
    return '<svg width="14" height="14" viewBox="0 0 14 14" aria-hidden="true"><circle cx="7" cy="7" r="6" fill="#3D7FE0"></circle><path d="M4.3 7.2l1.8 1.8 3.6-3.8" fill="none" stroke="#FFF" stroke-width="1.5"></path></svg>'

SRC = {"mail": '<svg width="14" height="14" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" aria-hidden="true"><path d="M3 6h18v12H3zM3 7l9 6 9-6"></path></svg>',
       "cal": '<svg width="14" height="14" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" aria-hidden="true"><path d="M4 6h16v14H4zM4 10h16M9 3v4M15 3v4"></path></svg>',
       "chat": '<svg width="14" height="14" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" aria-hidden="true"><path d="M4 5h16v11H9l-5 4z"></path></svg>',
       "draft": '<svg width="14" height="14" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" aria-hidden="true"><path d="M4 20l4-1 11-11-3-3L5 16zM14 6l3 3"></path></svg>'}
AREA = {"btw": ("#6FA0F0", "BTW"), "tea": ("#4CB782", "Tea &amp; Coffee"), "cis": ("#C17FD6", "CIS"), "money": ("#E8A13A", "Money")}

def lab(a, part=""):
    c, n = AREA[a]
    return f'<span class="lab"><span class="dot" style="background:{c}"></span>{n}{" › " + part if part else ""}</span>'

def row(kind, src, title, area, part, age, warn, who, sel=False):
    return (f'<div class="rw{" sel" if sel else ""}">{ring(kind)}<span class="src">{SRC[src]}</span>'
            f'<span class="ti">{title}</span>{lab(area, part)}<span class="age{" w" if warn else ""}">{age}</span><span class="av">{who}</span></div>')

def sidebar():
    ic = lambda d: f'<svg width="15" height="15" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" aria-hidden="true"><path d="{d}"></path></svg>'
    return f'''<nav class="sd" aria-label="Main">
<div class="ws"><i>L</i>Life OS <span style="color:#6B7079">▾</span><span style="margin-left:auto" class="av">JK</span></div>
<div class="srch">{ic("M11 5a6 6 0 1 0 0 12a6 6 0 0 0 0-12zM20 20l-4.5-4.5")}<span>Search or ask</span><span class="kbd">⌘K</span></div>
<a class="ni" href="#">{ic("M4 5h16v11H9l-5 4z")}<span>Chat</span></a>
<a class="ni on" href="#">{ic("M12 4v2M12 18v2M4 12h2M18 12h2M12 8a4 4 0 1 0 0 8a4 4 0 0 0 0-8")}<span>Your day</span><span class="n">3</span></a>
<a class="ni" href="#">{ic("M4 4h16v16H4zM4 13h4l2 3h4l2-3h4")}<span>Questions</span><span class="n">7</span></a>
<a class="ni" href="#">{ic("M4 6h16v14H4zM4 10h16M9 3v4M15 3v4")}<span>Calendar</span></a>
<div class="sh"><span>Pages</span><span>+</span></div>
<a class="ni" href="#"><span class="dot" style="background:#8A8F98"></span><span>Life</span></a>
<a class="ni" href="#"><span class="dot" style="background:#8A8F98"></span><span>This week</span></a>
<a class="ni" href="#"><span class="dot" style="background:#E8A13A"></span><span>Stuck</span><span class="n">4</span></a>
<a class="ni" href="#"><span class="dot" style="background:#4CB782"></span><span>Ghillidary</span></a>
<div class="sh"><span>Areas</span><span></span></div>
<a class="ni" href="#"><span style="color:#6B7079">▾</span><span>Career</span></a>
<a class="ni ind" href="#"><span class="dot" style="background:#6FA0F0"></span><span>BTW</span><span class="n">5</span></a>
<a class="ni ind" href="#"><span class="dot" style="background:#4CB782"></span><span>Tea &amp; Coffee</span><span class="n">6</span></a>
<a class="ni" href="#"><span style="color:#6B7079">▸</span><span>Mind</span></a>
<a class="ni" href="#"><span style="color:#6B7079">▸</span><span>Money</span></a>
<a class="ni" href="#"><span style="color:#6B7079">▸</span><span>Relationships</span></a>
<div style="flex:1"></div>
<a class="ni" href="#">{ic("M12 9a3 3 0 1 0 0 6a3 3 0 0 0 0-6zM12 3v3M12 18v3M3 12h3M18 12h3")}<span>Settings</span></a>
</nav>'''

body = f'''<div class="v2">
{sidebar()}
<main class="mn">
<div class="bar"><span class="t">Your day</span><span style="color:#6B7079">·</span><span style="color:#8A8F98">Mon 30 Nov</span>
<span style="margin-left:12px" class="chip">This week</span><span class="chip">All areas</span><span class="chip">All sources</span><span class="chip">Any goal</span>
<span style="flex:1"></span><span class="ghost">Filter</span><span class="ghost">Display</span><span class="ghost">List · Calendar</span></div>
<div class="list">
<div class="gh">{ring("needs")}Needs you <span class="c">3</span></div>
{row("needs", "mail", "<b>Sarwan Rao</b> · confirm and pay the solar monitoring repair estimate", "tea", "Ghatia", "9d", True, "SR", sel=True)}
{row("needs", "mail", "<b>Kunal Minotra</b> · purchase order for sharpening of segment", "tea", "Chandighat", "6d", True, "KM")}
{row("needs", "draft", "Reply drafted · Ghillidary November numbers to Kunal", "tea", "Ghillidary", "1d", False, "KM")}
<div class="gh">{ring("plate")}Plate <span class="c">4</span></div>
{row("plate", "cal", "Review the SAP B1 demo deck · before 16:00", "btw", "SAP B1", "", False, "S")}
{row("plate", "chat", "Drainage review · goal step", "tea", "Ghillidary", "", False, "JK")}
{row("plate", "mail", "Answer Amit on the proposal date", "btw", "Unigrow", "4d", False, "AM")}
{row("plate", "mail", "Charity auction · transfer of funds to the CM's Relief Fund", "tea", "Industry", "2d", False, "JK")}
<div class="gh">{ring("wait")}Waiting on others <span class="c">8</span></div>
{row("wait", "mail", "<b>Reshma</b> · Salasar One credit policy", "btw", "Salasar", "8d", True, "R")}
{row("wait", "chat", "<b>Prerna, Anindita</b> · stock check before the Blinkit order", "tea", "Saffron Cup", "6d", False, "PD")}
{row("wait", "mail", "<b>Dipak Agarwal</b> · Clapgrow quotation for IRDA", "btw", "Clapgrow", "5d", False, "DA")}
<div class="gh">{ring("done")}Done today <span class="c">6</span><span class="c" style="margin-left:6px">· 5 by the Brain</span></div>
</div>
<div class="ft"><span>↑↓ move</span><span>↵ open</span><span>D decide</span><span>N nudge</span><span>E draft reply</span><span>⌘K anything</span><span style="margin-left:auto">Brain read 41 emails overnight · filed 37</span></div>
</main>
<aside class="pk" aria-label="Item">
<div class="hd"><span>Tea &amp; Coffee › Ghatia</span><span>›</span><span>Email</span><span style="margin-left:auto">⤢</span><span>✕</span></div>
<div class="bd">
<h2>Confirm and pay the solar monitoring repair estimate</h2>
<div class="props">
<span>Status</span><span style="display:flex;gap:6px;align-items:center">{ring("needs")} Decision waiting on you</span>
<span>Asked by</span><span style="display:flex;gap:6px;align-items:center"><span class="av">SR</span> Sarwan Rao</span>
<span>Area</span><span>{lab("tea", "Ghatia")}</span>
<span>Waiting</span><span style="color:#E8A13A">9 days · stuck after 3 (your rule)</span>
<span>Source</span><span>Email · 27 Nov, 11:42</span>
</div>
<div class="act"><span class="btn p">Yes, go ahead<span class="kbd" style="color:#E3EEFF;border-color:#8DB3F0">Y</span></span><span class="btn">No<span class="kbd">N</span></span><span class="btn">Ask about it<span class="kbd">A</span></span></div>
<div class="quote">The monitoring system at the Ghatia solar plant has been down since 19 November. The vendor's estimate for the repair is attached: [amount]. Please confirm, so we can release the advance and book the visit this week.<div style="margin-top:8px"><span class="lab">Repair estimate.pdf</span></div></div>
<div class="tl">
<div>{ring("needs")}<span>27 Nov · came in by email · you answered Who acts? with Me</span></div>
<div>{ring("wait")}<span>30 Nov · moved to Stuck by your rule</span></div>
<div><span class="av" style="width:14px;height:14px;font-size:8px">B</span><span>Each answer drafts a reply to Sarwan for your OK</span></div>
</div>
</div>
</aside>
</div>'''

TPL = f'''<!doctype html>
<html lang="en">
<head>
<meta charset="utf-8">
<title>lifeos-v2: Your day, Linear-style</title>
<script src="./support.js"></script>
</head>
<body>
<x-dc>
<helmet>
<link href="https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600&amp;display=swap" rel="stylesheet">
<style>
{CSS}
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
open(f"{OUT}/L1-YourDay.dc.html", "w").write(TPL)

c = json.load(open("/home/claude/wf/out/project/canvas.json"))
if not any(p["id"] == "v2" for p in c["pages"]):
    c["pages"].append({"id": "v2", "name": "lifeos-v2 · Linear-style look"})
c["boards"]["L1-YourDay.dc.html"] = {"x": 0, "y": 0, "w": 1440, "h": 900, "title": "Your day, Linear-style: dense list, peek panel, keys", "page": "v2"}
if "L1-YourDay.dc.html" not in c["order"]:
    c["order"].append("L1-YourDay.dc.html")
json.dump(c, open(f"{OUT}/canvas.json", "w"), indent=1)
print("ok")
