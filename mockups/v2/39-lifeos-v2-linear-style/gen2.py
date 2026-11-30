import json
src = open("/home/claude/v2/gen.py").read()
exec(src[:src.index("body = f'''")])  # CSS, ring, SRC, AREA, lab, sidebar

EXTRA = """.doc{flex:1;min-width:0;display:flex;overflow:hidden}
.page{flex:1;min-width:0;padding:34px 48px 20px 64px;display:flex;flex-direction:column;gap:18px;overflow:hidden}
.page h1{font-size:26px;font-weight:600;margin:0;letter-spacing:-0.015em}
.read{font-size:15px;line-height:1.65;color:#C9CBD1;max-width:760px}
.mt{display:inline-flex;align-items:center;gap:4px;border:1px solid #26282D;background:#16171B;border-radius:5px;padding:0 6px;font-size:13px;color:#E3E4E6}
.chg{background:rgba(232,161,58,.14);border-radius:3px;padding:0 2px;color:#F0C27A}
.blk{border:1px solid #1E2024;border-radius:10px;background:#121316}
.blk .bh{display:flex;align-items:center;gap:8px;padding:10px 14px;border-bottom:1px solid #1A1C20;font-weight:500}
.blk .bh .m{color:#7B808A;font-weight:400;font-size:12px}
.side{width:300px;flex:none;padding:34px 20px 20px 0;display:flex;flex-direction:column;gap:16px}
.side .k{font-size:12px;color:#7B808A;margin-bottom:6px}
.side .v{display:flex;flex-direction:column;gap:6px;font-size:12.5px;color:#C9CBD1}
.ai{position:absolute;right:22px;bottom:22px;width:430px;background:#16171B;border:1px solid #2A2C31;border-radius:12px;display:flex;flex-direction:column;overflow:hidden}
.ai .top{display:flex;align-items:center;gap:8px;padding:10px 14px;border-bottom:1px solid #1E2024;font-weight:500}
.ai .tag{font-size:11px;color:#8A8F98;border:1px solid #2A2C31;border-radius:4px;padding:0 5px;font-weight:400}
.ai .bd{padding:12px 14px;display:flex;flex-direction:column;gap:10px}
.msg{align-self:flex-end;background:#1E1F24;border:1px solid #26282D;border-radius:10px;padding:8px 11px;max-width:88%;font-size:13px}
.ctx{align-self:flex-end;font-size:12px;color:#8A8F98;display:flex;gap:6px;align-items:center}
.wk{font-size:12px;color:#8A8F98}
.res{border:1px solid #26282D;border-radius:8px;background:#121316;padding:9px 11px;display:flex;flex-direction:column;gap:5px;font-size:12.5px}
.plus{color:#4CB782}.minus{color:#E5675A}
.box{margin:0 14px 14px;border:1px solid #26282D;border-radius:10px;background:#121316;padding:9px 11px;display:flex;flex-direction:column;gap:12px}
.box .ph{color:#6B7079}"""

def bars():
    data = [("Oct", 62, 70), ("Nov", 48, 66), ("Dec", 22, 40)]
    leaf = [("Oct", 50), ("Nov", 58), ("Dec", 30)]
    out = []
    for (m, a, p), (_, l) in zip(data, leaf):
        out.append(f'''<div style="flex:1;display:flex;flex-direction:column;align-items:center;gap:6px">
<div style="display:flex;align-items:flex-end;gap:4px;height:96px">
<span style="width:18px;height:{p}px;border:1px dashed #4A4D55;border-radius:3px 3px 0 0"></span>
<span style="width:18px;height:{a}px;background:#4CB782;border-radius:3px 3px 0 0"></span>
<span style="width:18px;height:{l}px;background:#6FA0F0;border-radius:3px 3px 0 0;outline:1px solid #8DB3F0;outline-offset:1px"></span></div>
<span style="font-size:11px;color:#7B808A">{m}{" so far" if m == "Dec" else ""}</span></div>''')
    return "".join(out)

def prow(kind, text, part, tag, warn=False):
    return (f'<div class="rw" style="height:36px">{ring(kind)}<span class="ti">{text}</span>{lab("tea", part)}'
            f'<span class="age{" w" if warn else ""}" style="width:auto">{tag}</span></div>')

body = f'''<div class="v2" style="position:relative">
{sidebar().replace('<a class="ni on" href="#">', '<a class="ni" href="#">').replace('<span>Ghillidary</span>', '<span>Ghillidary</span>').replace('<div class="sh"><span>Pages</span><span>+</span></div>', '<div class="sh"><span>Pages</span><span>+</span></div><a class="ni on" href="#"><span class="dot" style="background:#4CB782"></span><span>Tea &amp; Coffee · quarter</span></a>')}
<main class="mn">
<div class="bar"><span style="color:#8A8F98">Pages</span><span style="color:#6B7079">›</span><span class="t">Tea &amp; Coffee · this quarter</span><span style="color:#E8C25A">★</span><span style="color:#8A8F98">···</span>
<span style="flex:1"></span><span style="color:#8A8F98;font-size:12px">3 changes since yesterday</span><span class="ghost">Versions</span><span class="ghost">Share</span></div>
<div class="doc">
<div class="page">
<div><h1>Tea &amp; Coffee</h1>
<div style="display:flex;gap:6px;margin-top:10px"><span class="chip">This quarter · Oct–Dec</span><span class="chip">Tea &amp; Coffee</span><span class="chip">ERP-RMT, Email, Calendar</span><span class="chip">Any goal</span></div></div>
<div class="read">Made tea is behind plan in November and catching up; <span class="chg">bought leaf is up on October</span>. Two decisions of yours are holding up <span class="mt">{ring("needs")} Ghatia</span> and <span class="mt">{ring("needs")} Chandighat</span>. Ghillidary is on track: 3 of 5 goal steps this week.</div>
<div class="blk"><div class="bh">Made tea and bought leaf vs plan <span class="m">· by month · from ERP-RMT</span><span style="flex:1"></span><span class="m"><span style="color:#4CB782">■</span> made tea  <span style="color:#6FA0F0">■</span> bought leaf  ┆ plan</span></div>
<div style="display:flex;gap:20px;padding:16px 28px 12px">{bars()}</div></div>
<div class="blk"><div class="bh">By part <span class="m">· 4 open</span></div>
{prow("needs", "<b>Sarwan Rao</b> · confirm and pay the solar repair estimate", "Ghatia", "9d stuck", True)}
{prow("needs", "<b>Kunal Minotra</b> · purchase order for segment sharpening", "Chandighat", "6d stuck", True)}
{prow("plate", "Drainage review · goal step", "Ghillidary", "Wed")}
{prow("wait", "<b>Kunal</b> · December leaf rates", "Ghillidary", "10d")}
</div>
</div>
<aside class="side">
<div><div class="k">Kept by</div><div class="v"><span style="display:flex;gap:6px;align-items:center"><span class="av" style="width:16px;height:16px;font-size:8px">B</span> the Brain · updated 2 min ago</span></div></div>
<div><div class="k">Sources in this slice</div><div class="v"><span>ERP-RMT · 18 records</span><span>Email · 64</span><span>Calendar · 9</span></div></div>
<div><div class="k">Goal</div><div class="v"><span style="display:flex;gap:6px;align-items:center">{ring("plate")} Make Ghillidary profitable · 3 of 5</span></div></div>
<div><div class="k">Activity</div><div class="v" style="color:#8A8F98">
<span>Brain filed 23 emails here · 2d ago</span><span>You moved the Saffron Cup report · 1d ago</span><span>Chart added by Chat · just now</span></div></div>
</aside>
</div>
</main>
<div class="ai" role="dialog" aria-label="Chat about this page">
<div class="top"><span class="av" style="width:18px;height:18px;font-size:9px">B</span>Life OS <span class="tag">on this page</span><span style="flex:1"></span><span style="color:#8A8F98">–  ⤢  ✕</span></div>
<div class="bd">
<div class="msg">Add bought leaf next to made tea, and drop the Sales section</div>
<div class="ctx">{ring("plate")} Tea &amp; Coffee · this quarter added to context</div>
<div class="wk">Worked for 6 sec ▸</div>
<div style="font-size:13px;line-height:1.5">Added bought leaf by month from ERP-RMT to the chart, and removed Sales. Bought leaf is up 16% on October.</div>
<div class="res"><div style="display:flex;justify-content:space-between"><span>Changed <b style="font-weight:500">2 blocks</b> <span class="plus">+1</span> <span class="minus">−1</span></span><span style="color:#8A8F98">Undo</span></div>
<span style="color:#8A8F98;font-size:12px">Chart: made tea vs plan → made tea and bought leaf vs plan · Sales section removed</span></div>
</div>
<div class="box"><span class="ph">Ask, or tell me how to change this page…</span>
<div style="display:flex;align-items:center;gap:10px;color:#8A8F98;font-size:12px"><span>Skills ▾</span><span style="flex:1"></span><span>Slice</span><span>Attach</span><span class="av" style="background:#E3E4E6;color:#101113">↑</span></div></div>
</div>
</div>'''

CSS2 = CSS + "\n" + EXTRA
TPL = src[src.index("TPL = f'''"):src.index("open(f\"{OUT}/L1")]
ns = {"CSS": CSS2, "body": body}
exec(TPL.replace("TPL = f'''", "TPL2 = f'''").replace("lifeos-v2: Your day, Linear-style", "lifeos-v2: a living page, Linear-style"), globals(), ns)
open(f"{OUT}/L2-Page.dc.html", "w").write(ns["TPL2"])

c = json.load(open(f"{OUT}/canvas.json"))
c["boards"]["L2-Page.dc.html"] = {"x": 1520, "y": 0, "w": 1440, "h": 900, "title": "A living page, Linear-style: document, details, AI docked", "page": "v2"}
if "L2-Page.dc.html" not in c["order"]:
    c["order"].append("L2-Page.dc.html")
json.dump(c, open(f"{OUT}/canvas.json", "w"), indent=1)
print("ok")
