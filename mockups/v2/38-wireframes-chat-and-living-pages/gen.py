import json, os, copy

CSS = "/_blob/bfdcad374d92c162671f214b1e84ba51"
OUT = "/home/claude/wf/out/project"
os.makedirs(OUT, exist_ok=True)

def sb(on):
    items = [("chat", "Chat", "F1-Today.dc.html", ""), ("day", "Your day", "F1-Today.dc.html", "")]
    pages = [("life", "Life", "F2-Life.dc.html", ""), ("week", "This week", "F4-Week.dc.html", ""), ("stuck", "Stuck", "F5-Stuck.dc.html", "4"),
             ("ghil", "Ghillidary", "F7-NewPage.dc.html", ""), ("btw", "BTW pipeline", "F2-Life.dc.html", "")]
    a = lambda k, t, h, n: f'<a href="{h}"{" class=\"on\"" if k == on else ""}><span>{t}</span><span>{n}</span></a>'
    return ('<nav class="sb" aria-label="Main"><div class="lg">Life OS</div>' + "".join(a(*i) for i in items)
            + '<div class="sh">PAGES</div>' + "".join(a(*i) for i in pages)
            + '<a class="add" href="F7-NewPage.dc.html"><span>+ Ask for a page</span><span></span></a>'
            + '<div class="sh">KEPT</div><a href="F2-Life.dc.html"><span>Library</span><span></span></a><a href="F2-Life.dc.html"><span>Settings</span><span></span></a></nav>')

def yourday(n_title="Your day"):
    return f'''<aside class="rp" aria-label="Your day">
<b style="font-weight:600">{n_title}</b><span class="meta">Mon 30 Nov · ticks off as things get done</span>
<div class="sec">NEEDS YOU · 3</div>
<div class="ck"><i></i><span>Answer Sarwan <span class="tag w">stuck 9 days</span></span></div>
<div class="ck"><i></i><span>Approve 2 drafts</span></div>
<div class="ck"><i class="d"></i><span class="dn">Reply to Kunal</span></div>
<div class="sec">PLATE · 4</div>
<div class="ck"><i></i><span>SAP B1 demo · 4 pm</span></div>
<div class="ck"><i></i><span>Drainage review · goal step</span></div>
<div class="ck"><i class="d"></i><span class="dn">Board pack to Subhangee</span></div>
<div class="sec">WAITING ON OTHERS · 8</div>
<div class="ck"><i></i><span>Reshma: credit policy <span class="tag w">8 days</span></span></div>
<div class="ck"><i></i><span>Prerna: stock check · check today</span></div>
<div class="sec">CALENDAR</div>
<div class="meta">11:00 BTW weekly · 16:00 SAP B1 demo · 18:30 CIS finance</div>
<div style="flex:1"></div><span class="anno">Works like the task list beside a Claude chat</span>
</aside>'''

def question(collapsed=False):
    if collapsed:
        return "<div class='fold'>✓ Sarwan's solar estimate → Me · task on your plate · Undo</div>"
    return '''<div class="bx" style="max-width:560px"><span class="meta">Question 1 of 3</span>
<span><b style="font-weight:600">Sarwan Rao</b> asks you to confirm and pay the solar repair estimate. Who acts?</span>
<div class="opt s"><span>1 · Me</span><span class="meta">suggested</span></div>
<div class="opt"><span>2 · Them</span></div>
<div class="opt"><span>3 · No one</span></div>
<div class="opt"><span class="meta">4 · Type something else…</span></div>
<span class="meta">☐ Always do this for Sarwan</span></div>'''

S = {}
S["F1-Today"] = ("Chat with Your day beside it", 1440, 900, f'''<main class="mn">
<div class="meta">Brain · 7:30</div>
<div>Morning. Overnight I read your mail and calendar. Three things need you; the rest is done.</div>
<div class="fold">▸ Read 41 emails · filed 37 · drafted 2 replies · linked 9 people</div>
{question(collapsed=True)}
<div class="bx" style="max-width:560px"><span class="meta">Ready for your OK</span><span>Reply to <b style="font-weight:600">Kunal</b> with the purchase order attached</span>
<div><span class="b p">Send</span> <span class="b">Look</span> <span class="b">Not now</span></div></div>
{question()}
<div class="me">Sarwan's decisions shouldn't wait more than 3 days.</div>
<div class="lrn">Learned · Sarwan's decisions go to Stuck after 3 days · Undo</div>
<div style="flex:1"></div>
<div class="in">Tell the Brain anything, or / for a command</div>
<span class="anno">Answered cards fold to one line with Undo, like a finished tool call</span>
</main>''', "chat", True)

LIFE = '''<div style="display:flex;justify-content:space-between;align-items:baseline"><h1 class="ttl">Life</h1><span class="meta">kept by the Brain · <b>3 changes since yesterday</b> · <a class="u" href="F6-Versions.dc.html">versions</a> · Share</span></div>
<div class="read">A heavy BTW week with the SAP B1 demo today. Tea &amp; Coffee has <span class="chg">two decisions waiting on you</span>; everything else is moving.</div>
<div class="sec">CAREER</div>
<div class="bx">
<div class="row"><span><b style="font-weight:600">BTW</b> · <a class="u" href="F3-Item.dc.html">SAP B1 demo 4 pm</a>; <span class="chg"><a class="u" href="F3-Item.dc.html">Reshma's credit policy</a> now 8 days late</span></span><span class="tag w">1 stuck</span></div>
<div class="row"><span><b style="font-weight:600">Tea &amp; Coffee › Ghatia</b> · <a class="u" href="F3-Item.dc.html">solar repair estimate</a> waiting on you, 9 days</span><span class="tag w">1 stuck</span></div>
<div class="row"><span><b style="font-weight:600">Tea &amp; Coffee › Chandighat</b> · <span class="chg"><a class="u" href="F3-Item.dc.html">purchase order for segment sharpening</a> asked</span></span><span class="tag w">1 stuck</span></div>
<div class="row"><span><b style="font-weight:600">Tea &amp; Coffee › Ghillidary</b> · goal 3 of 5 steps; <a class="u" href="F3-Item.dc.html">November numbers sent</a></span><span class="tag">on track</span></div>
</div>
<div class="sec">MONEY · MIND · RELATIONSHIPS</div>
<div class="bx"><div class="row"><span>Auto debit activation noted (FYI) · reading list 4 · nothing open in Relationships</span><span class="tag">quiet</span></div></div>'''

S["F2-Life"] = ("The Life page: a living page the Brain keeps", 1440, 900, f'''<main class="mn">{LIFE}
<div class="cmt">Comment on a line: <i>"Reshma sent it on Friday."</i> → the Brain checks, fixes the line, and replies here.</div>
<span class="anno">Highlighted = changed since you last looked. Underlined = opens that item. Counts are live; only the sentences are written by AI.</span>
</main>''', "life", False)

S["F3-Item"] = ("Click a line: that item opens beside the page", 1440, 900, f'''<main class="mn">{LIFE}</main>
<aside class="dr" aria-label="The item">
<div style="display:flex;justify-content:flex-end;gap:6px"><span class="b">Chat about this</span><span class="b">Open full page</span><a class="b" href="F2-Life.dc.html">✕</a></div>
<span class="meta">Life › Tea &amp; Coffee › Ghatia › Email</span>
<h2 class="ttl" style="font-size:18px">Solar monitoring repair estimate</h2>
<span class="meta">Sarwan Rao · 27 Nov · to you</span>
<div class="bx" style="border-color:#5B7FB8;background:#EEF3FB"><span>Your decision</span><div><span class="b p">Yes, go ahead</span> <span class="b">No</span> <span class="b">Ask about it</span></div><span class="meta">Each drafts a reply to Sarwan for your OK</span></div>
<div class="bx"><div class="ln" style="width:90%"></div><div class="ln" style="width:75%"></div><div class="ln" style="width:82%"></div><span class="tag" style="align-self:flex-start">Repair estimate.pdf</span></div>
<span class="meta">From the email digest of 27 Nov · Always ask about Sarwan</span>
</aside>''', "life", False)

S["F4-Week"] = ("This week: a living page", 1440, 900, f'''<main class="mn">
<div style="display:flex;justify-content:space-between;align-items:baseline"><h1 class="ttl">This week · 30 Nov – 6 Dec</h1><span class="meta">kept by the Brain · Week · Month · Year</span></div>
<div class="read">Tuesday is full, so I moved two tasks to Thursday. Your one goal step is on Wednesday. Foxin goes live on Friday.</div>
<div class="bx">
<div class="row"><span><b style="font-weight:600">Mon 30</b> · 3 meetings · SAP B1 demo</span><span class="meta">▮▮▮▯▯</span></div>
<div class="row"><span><b style="font-weight:600">Tue 1</b> · 5 meetings · check on Prerna</span><span class="tag w">full</span></div>
<div class="row"><span><b style="font-weight:600">Wed 2</b> · drainage review (goal step)</span><span class="meta">▮▮▯▯▯</span></div>
<div class="row"><span><b style="font-weight:600">Thu 3</b> · <span class="chg">2 tasks moved here</span></span><span class="meta">▮▮▮▯▯</span></div>
<div class="row"><span><b style="font-weight:600">Fri 4</b> · Foxin go-live · call Kunal</span><span class="meta">▮▮▮▮▯</span></div>
<div class="row"><span><b style="font-weight:600">Sat 5 – Sun 6</b> · free · Sunday plan drafted at 6 pm</span><span class="meta">▯▯▯▯▯</span></div>
</div>
<div class="two"><div class="bx"><span class="sec" style="margin:0">GOALS THIS WEEK</span><span>Ghillidary profitable · 2 steps planned</span><span>Foxin live by 4 Dec · on track</span></div>
<div class="bx"><span class="sec" style="margin:0">WAITING ON OTHERS, DUE A CHECK</span><span>Prerna · Tue</span><span>Kunal's leaf rates · Wed</span></div></div>
<span class="anno">Replaces Today's Week, Month and Year tabs: one page, three spans</span>
</main>''', "week", False)

S["F5-Stuck"] = ("Stuck: a living page grouped by area", 1440, 900, f'''<main class="mn">
<div style="display:flex;justify-content:space-between;align-items:baseline"><h1 class="ttl">Stuck · 4</h1><span class="meta">your rules decide what lands here · <a class="u" href="F1-Today.dc.html">change a rule in Chat</a></span></div>
<div class="sec">CAREER › TEA &amp; COFFEE</div>
<div class="bx">
<div class="row"><span>Ghatia · <a class="u" href="F3-Item.dc.html">Sarwan: confirm and pay the solar repair estimate</a></span><span><span class="tag w">9 days</span> <span class="b">Decide</span></span></div>
<div class="row"><span>Chandighat · <a class="u" href="F3-Item.dc.html">Kunal: purchase order for segment sharpening</a></span><span><span class="tag w">6 days</span> <span class="b">Decide</span></span></div>
</div>
<div class="sec">CAREER › BTW</div>
<div class="bx">
<div class="row"><span>Salasar · <a class="u" href="F3-Item.dc.html">Reshma: credit policy (waiting on her)</a></span><span><span class="tag w">8 days</span> <span class="b">Nudge</span></span></div>
<div class="row"><span>Clapgrow · <a class="u" href="F3-Item.dc.html">Dipak: IRDA quotation</a></span><span><span class="tag w">5 days</span> <span class="b">Decide</span></span></div>
</div>
<span class="anno">Decide: Yes, No or Ask about it, each drafting a reply. Nudge drafts a message. Nothing is sent without your OK.</span>
</main>''', "stuck", False)

S["F6-Versions"] = ("Versions: the weekly review compares the Life page", 1440, 900, f'''<main class="mn">
<div style="display:flex;justify-content:space-between;align-items:baseline"><h1 class="ttl">Life · last Sunday vs now</h1><span class="meta">the weekly review</span></div>
<div class="two">
<div class="bx"><span class="sec" style="margin:0">SUN 22 NOV</span>
<div class="row"><span>BTW · Salasar CRM scope agreed</span></div>
<div class="row"><span>Ghatia · solar plant running</span></div>
<div class="row"><span>Ghillidary · goal 1 of 5 steps</span></div>
<div class="row"><span>Stuck · 1</span></div></div>
<div class="bx"><span class="sec" style="margin:0">NOW</span>
<div class="row"><span>BTW · <span class="chg">credit policy 8 days late</span></span></div>
<div class="row"><span>Ghatia · <span class="chg">monitoring down; estimate waiting on you</span></span></div>
<div class="row"><span>Ghillidary · <span class="chg">3 of 5 steps</span></span></div>
<div class="row"><span>Stuck · <span class="chg">4</span></span></div></div>
</div>
<div class="read">What moved: Ghillidary. What didn't: two decisions of yours. I've drafted next week around clearing them first.</div>
<div><span class="b p">Look at next week's plan</span> <span class="b">Chat about this</span></div>
<span class="anno">Review stops being a separate place: it's comparing versions of the page</span>
</main>''', "life", False)

S["F7-NewPage"] = ("Ask for a page and it stays, pinned and live", 1440, 900, f'''<main class="mn">
<div class="me">Make me a page for everything Ghillidary: the goal, Kunal, the leaf numbers and what's waiting.</div>
<div class="meta">Brain</div>
<div>Here it is, pinned in your sidebar. It updates when anything about Ghillidary comes in.</div>
<div class="bx" style="max-width:820px">
<div style="display:flex;justify-content:space-between"><b style="font-weight:600;font-size:17px">Ghillidary</b><span class="meta">living page · new</span></div>
<div class="read">Three of five steps done this week. Bought leaf is up on October; made tea is slightly behind plan.</div>
<div class="row"><span>Goal · make Ghillidary profitable</span><span class="tag">3 of 5</span></div>
<div class="row"><span>People · Kunal Minotra, Mr. Rao</span><span class="tag">2</span></div>
<div class="row"><span>Waiting · Kunal's December leaf rates</span><span class="tag w">10 days</span></div>
<div class="row"><span>Numbers · leaf and made tea by week</span><span class="tag">from your files</span></div>
</div>
<div class="me">Add the drainage programme.</div>
<div class="lrn">Page updated · drainage programme added · Undo</div>
<div style="flex:1"></div>
<div class="in">Tell the Brain anything, or / for a command</div>
</main>''', "ghil", True)

# phones
S["P1-PhoneChat"] = ("Phone: the chat, with Your day pulled up", 390, 844, f'''<main class="mn" style="padding:18px 16px">
<div class="meta">Brain · 7:30</div>
<div>Morning. Three things need you; the rest is done.</div>
<div class="fold">▸ Read 41 · filed 37 · drafted 2</div>
<div class="bx"><span><b style="font-weight:600">Sarwan Rao</b>: confirm and pay the solar estimate. Who acts?</span>
<div class="opt s"><span>Me</span><span class="meta">suggested</span></div><div class="opt"><span>Them</span></div><div class="opt"><span>No one</span></div></div>
<div style="flex:1"></div>
<div class="bx" style="border-radius:14px 14px 0 0;margin:0 -16px -18px;padding:10px 16px 18px">
<div style="width:40px;height:4px;border-radius:2px;background:#CFCFCB;align-self:center"></div>
<b style="font-weight:600">Your day</b><span class="meta">Needs you 3 · Plate 4 · Waiting 8 · Stuck 4</span>
<div class="in" style="padding:8px 10px">Tell the Brain anything</div></div>
</main>''', None, True)

S["P2-PhoneLife"] = ("Phone: the Life page", 390, 844, f'''<main class="mn" style="padding:18px 16px">
<div style="display:flex;justify-content:space-between"><h1 class="ttl" style="font-size:20px">Life</h1><span class="meta">3 changes</span></div>
<div class="read" style="font-size:15px">A heavy BTW week. Tea &amp; Coffee has <span class="chg">two decisions waiting on you</span>.</div>
<div class="bx">
<div class="row"><span>BTW · <span class="u">credit policy late</span></span><span class="tag w">1</span></div>
<div class="row"><span>Ghatia · <span class="u">solar estimate</span></span><span class="tag w">1</span></div>
<div class="row"><span>Chandighat · <span class="u">purchase order</span></span><span class="tag w">1</span></div>
<div class="row"><span>Ghillidary · 3 of 5 steps</span><span class="tag">ok</span></div>
</div>
<div class="bx"><div class="row"><span>Money · Mind · Relationships</span><span class="tag">quiet</span></div></div>
<div style="flex:1"></div>
<div class="meta" style="text-align:center">Swipe for This week · Stuck · Ghillidary</div>
</main>''', None, False)

TPL = '''<!doctype html>
<html lang="en">
<head>
<meta charset="utf-8">
<title>Life OS wireframe: {title}</title>
<script src="./support.js"></script>
<link rel="stylesheet" href="{css}">
</head>
<body>
<x-dc>
<helmet>
<style>
body{{margin:0}}
a{{color:#2B2B2B}}a:hover{{color:#000}}
</style>
</helmet>
<div class="wf" style="width:{w}px;height:{h}px">
{sidebar}{body}{right}
</div>
</x-dc>
<script type="text/x-dc" data-dc-script data-props='{{"$preview":{{"width":{w},"height":{h}}}}}'>
class Component extends DCLogic {{
renderVals() {{
return {{}};
}}
}}
</script>
</body>
</html>
'''
for k, (t, w, h, body, on, withday) in S.items():
    sidebar = sb(on) if w > 1000 else ""
    right = yourday() if (withday and w > 1000) else ""
    open(f"{OUT}/{k}.dc.html", "w").write(TPL.format(title=t, css=CSS, w=w, h=h, sidebar=sidebar, body=body, right=right))

# merge into the canvas index
c = json.load(open("/home/claude/wf/canvas.json"))
c["pages"] = [{"id": "current", "name": "Current design"}, {"id": "wire", "name": "Wireframes: chat and living pages"}]
for b in c["boards"].values():
    b.setdefault("page", "current")
for n in c["notes"].values():
    n.setdefault("page", "current")
rows = [["F1-Today", "F2-Life", "F3-Item", "F4-Week"], ["F5-Stuck", "F6-Versions", "F7-NewPage"], ["P1-PhoneChat", "P2-PhoneLife"]]
titles = ["1 · Chat with Your day, the Life page, an item, This week", "2 · Stuck, versions as the review, asking for a page", "3 · Phone"]
y = 0
for ri, row in enumerate(rows):
    x = 0
    for k in row:
        t, w, h = S[k][0], S[k][1], S[k][2]
        c["boards"][f"{k}.dc.html"] = {"x": x, "y": y, "w": w, "h": h, "title": t, "is_interactive": True, "page": "wire"}
        c["order"].append(f"{k}.dc.html")
        x += w + 80
    c["notes"][f"wrow{ri+1}"] = {"x": 0, "y": y - 300, "text": titles[ri], "kind": "title1", "maxW": max(x - 80, 1800), "page": "wire"}
    y += max(S[k][2] for k in row) + 420
c["notes"]["wabout"] = {"x": 0, "y": y - 200, "w": 640, "fill": "yellow" if False else "orange", "page": "wire",
                        "text": "Wireframes: grey boxes, real words. Chat and Your day are where you act; Life, This week, Stuck and pages you ask for are living pages the Brain keeps. Press Play on the first screen."}
json.dump(c, open(f"{OUT}/canvas.json", "w"), indent=1)
print("ok", len(S))
