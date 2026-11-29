NOJS = """class Component extends DCLogic {
renderVals() {
return {};
}
}"""
JS = {}

DATE = ('<div class="top"><a href="D19-Week.dc.html" style="color:#EDEDED;font-size:22px;font-weight:700;text-decoration:none">Sun 29 Nov</a>'
        '<div class="btns"><a class="btn" href="D19-Week.dc.html" style="min-height:34px;padding:6px 12px">Week</a>'
        '<a class="av" href="S25-You.dc.html" aria-label="You">JK</a></div></div>')

# ---------- setup: day one lands on Today ----------
S["O05-FirstDay"] = ("Today, day one", f'''<div class="b" style="gap:10px">
{DATE}
<div class="card">
<div class="top" style="color:#EDEDED"><b style="font-weight:600">Reading your last month</b><span class="m">64%</span></div>
<div class="prog" role="progressbar" aria-valuenow="64" aria-valuemin="0" aria-valuemax="100" aria-label="Reading your last month"><i style="width:64%"></i></div>
<div class="m">Use the app meanwhile. More shows up here as I find it.</div>
</div>
<a class="ai" href="O06-Review.dc.html" style="text-decoration:none;display:flex;flex-direction:column;gap:4px">
<b style="font-weight:600">I set up your areas, people and 11 open loops</b>
<span>Check it · about 1 minute ›</span>
</a>
<div class="lab"><span>Ready for your OK · 1</span></div>
<div class="card"><div class="m">Kunal · you promised on 18 Nov</div><div>Reply with the <b style="font-weight:600">Ghillidary numbers</b>, file attached</div><div class="btns"><a class="btn p" href="D14-Approve.dc.html">Look</a><a class="btn g" href="O05-FirstDay.dc.html">Not now</a></div></div>
<div class="lab"><span>Yours to do · 2</span></div>
<div>
<div class="row"><button class="tick" aria-label="Done"></button><a class="x" href="D18-Task.dc.html" style="color:#EDEDED;text-decoration:none">Answer Amit on the proposal date<div class="m">He asked on 26 Nov</div></a></div>
<div class="row"><button class="tick" aria-label="Done"></button><a class="x" href="D18-Task.dc.html" style="color:#EDEDED;text-decoration:none">Review Foxin cut-over plan<div class="m">Go-live is Friday</div></a></div>
</div>
</div>
{tab("today")}''')

S["O06-Review"] = ("Check what I set up", '''<div class="b">
<div class="top"><a href="O05-FirstDay.dc.html">‹ Today</a><span></span></div>
<h1 class="t2">Here's what I set up</h1>
<p class="sub">Tap anything that's wrong. Everything else stays.</p>
<div class="lab">Areas · tap to switch off</div>
<div class="btns">
<sc-for list="{{ areas }}" as="a" hint-placeholder-count="5"><button class="{{ a.cls }}" style="{{ a.st }}" onClick="{{ a.flip }}" aria-pressed="{{ a.on }}">{{ a.label }}</button></sc-for>
</div>
<div class="lab">People · star who I must never miss</div>
<div>
<sc-for list="{{ people }}" as="p" hint-placeholder-count="4"><div class="row"><span class="av">{{ p.init }}</span><div class="x">{{ p.name }}<div class="m">{{ p.co }}</div></div><button class="btn g" style="font-size:20px;color:#E0A33B" onClick="{{ p.flip }}" aria-label="Star {{ p.name }}" aria-pressed="{{ p.on }}">{{ p.mark }}</button></div></sc-for>
</div>
<div class="lab"><span>Open loops · 11</span><button class="btn g" style="min-height:28px;padding:0 4px" onClick="{{ toggleLoops }}">{{ loopsLabel }}</button></div>
<div class="m">4 you promised · 5 waiting on others · 2 asked of you</div>
<sc-if value="{{ loopsOpen }}" hint-placeholder-val="{{ false }}">
<div class="card" style="gap:4px">
<div class="row"><div class="x">Send Ghillidary numbers to Kunal<div class="m">You promised · email 18 Nov</div></div></div>
<div class="row"><div class="x">Stock check from Prerna and Anindita<div class="m">Waiting · email 24 Nov</div></div></div>
<div class="row" style="border:0"><div class="x">Proposal date for Amit<div class="m">Asked of you · email 26 Nov</div></div></div>
</div>
</sc-if>
<div style="flex:1"></div>
<a class="btn p w" href="D13-Today.dc.html">Looks right</a>
</div>''')

JS["O06-Review"] = """class Component extends DCLogic {
renderVals() {
const st = this.state || {};
const off = st.off || {};
const star = st.star || { 0: true, 1: true };
const names = ['BTW', 'Tea & Coffee', 'CIS board', 'Family and home', 'Money'];
const ppl = [['S', 'Subhangee', 'BTW'], ['KM', 'Kunal Minotra', 'Ghillidary'], ['PD', 'Prerna David', 'Saffron Cup'], ['AM', 'Amit Mukherjee', 'Unigrow']];
return {
areas: names.map((n, i) => ({ label: n, on: off[i] ? 'false' : 'true', cls: off[i] ? 'chip' : 'chip a', st: (off[i] ? 'text-decoration:line-through;color:#8A8A8A;' : '') + 'border:0;font:inherit;font-size:14px;padding:8px 12px', flip: () => this.setState({ off: Object.assign({}, off, { [i]: !off[i] }) }) })),
people: ppl.map((p, i) => ({ init: p[0], name: p[1], co: p[2], on: star[i] ? 'true' : 'false', mark: star[i] ? '★' : '☆', flip: () => this.setState({ star: Object.assign({}, star, { [i]: !star[i] }) }) })),
loopsOpen: !!st.loops,
loopsLabel: st.loops ? 'Hide' : 'See them',
toggleLoops: () => this.setState({ loops: !st.loops })
};
}
}"""

S["O07-WeekOne"] = ("One week in: goals", f'''<div class="b" style="gap:10px">
<div class="top"><span style="color:#EDEDED;font-size:22px;font-weight:700">Sun 6 Dec</span><a class="av" href="S25-You.dc.html" aria-label="You">JK</a></div>
<div class="ai" style="display:flex;flex-direction:column;gap:8px">
<b style="font-weight:600">One week in. Want me to track goals?</b>
<span>You keep coming back to two things: making Ghillidary profitable and Foxin's go-live. I can show your progress from what you do, and draft each week around them.</span>
<div class="btns"><a class="btn p" href="D22-Goals.dc.html">Yes, track both</a><a class="btn g" style="color:#C7DEFF" href="D13-Today.dc.html">Not now</a></div>
</div>
<div class="lab"><span>Ready for your OK · 1</span></div>
<div class="card"><div class="m">Sunday plan</div><div>Next week, drafted: 3 meetings, 7 tasks, 2 goal steps</div><div class="btns"><a class="btn p" href="D19-Week.dc.html">Look</a></div></div>
<a class="ok" href="D15-Done.dc.html" style="text-decoration:none;display:flex;justify-content:space-between"><span>This week I did 41 things for you</span><span>See ›</span></a>
</div>
{tab("today")}''')

# ---------- every day ----------
S["D13-Today"] = ("Today", f'''<div class="b" style="gap:10px">
{DATE}
<div class="wk"><a href="D13-Today.dc.html" class="on">S<b>29</b></a><a href="D19-Week.dc.html">M<b>30</b></a><a href="D19-Week.dc.html">T<b>1</b></a><a href="D19-Week.dc.html">W<b>2</b></a><a href="D19-Week.dc.html">T<b>3</b></a><a href="D19-Week.dc.html">F<b>4</b></a><a href="D19-Week.dc.html">S<b>5</b></a></div>
<div class="lab"><span>Ready for your OK · 2</span></div>
<div class="card"><div class="m">Kunal · you promised on 18 Nov</div><div>Reply with the <b style="font-weight:600">Ghillidary numbers</b>, file attached</div><div class="btns"><a class="btn p" href="D14-Approve.dc.html">Look</a><a class="btn g" href="D13-Today.dc.html">Not now</a></div></div>
<div class="card"><div class="m">Prerna · waiting since 24 Nov</div><div>Nudge on the <b style="font-weight:600">stock check</b></div><div class="btns"><a class="btn p" href="D14-Approve.dc.html">Look</a><a class="btn g" href="D13-Today.dc.html">Not now</a></div></div>
<div class="lab"><span>Yours to do · 3</span></div>
<div>
<div class="row"><button class="tick" aria-label="Done"></button><a class="x" href="D18-Task.dc.html" style="color:#EDEDED;text-decoration:none">Review Foxin cut-over plan<div class="m">Go-live is Friday</div></a></div>
<div class="row"><button class="tick" aria-label="Done"></button><a class="x" href="D18-Task.dc.html" style="color:#EDEDED;text-decoration:none">Drainage review, Ghillidary<div class="m">Goal step</div></a></div>
<div class="row"><button class="tick" aria-label="Done"></button><a class="x" href="D18-Task.dc.html" style="color:#EDEDED;text-decoration:none">Answer Amit on the proposal date</a></div>
</div>
<a class="ok" href="D15-Done.dc.html" style="text-decoration:none;display:flex;justify-content:space-between"><span>I did 6 things for you</span><span>See ›</span></a>
</div>
{tab("today")}''')

S["D14-Approve"] = ("Approve a draft", f'''<div class="b">
{back("D13-Today.dc.html", "Draft reply")}
<div class="card" style="font-size:14px;gap:6px">
<div class="m">To <span style="color:#D0D0D0">Kunal Minotra</span></div>
<div class="m">Subject <span style="color:#D0D0D0">Re: Ghillidary November numbers</span></div>
</div>
<label class="m" for="draft">Tap the text to change it</label>
<textarea id="draft" class="in" rows="7" style="line-height:1.55;font-size:15px">Hi Kunal,

As promised, the November numbers for Ghillidary are attached. Bought leaf is up on October; made tea is slightly behind plan. Happy to go through it on a call this week.

Jai</textarea>
<div><span class="chip">Ghillidary Nov numbers.xlsx</span></div>
<div class="ai">Why: you promised this on 18 Nov. I found the file in your mail from 21 Nov.</div>
<div style="flex:1"></div>
<a class="btn p w" href="D15-Done.dc.html">Send</a>
<a class="btn g" href="D13-Today.dc.html" style="align-self:center">Not now</a>
</div>''')

S["D15-Done"] = ("Done for you", '''<div class="b">
<div class="top"><a href="D13-Today.dc.html">‹ Back</a><span></span></div>
<h1 class="t">Done for you</h1>
<p class="sub">Today, on my own. Undo anything for 7 days.</p>
<div>
<sc-for list="{{ items }}" as="it" hint-placeholder-count="6"><div class="row"><div class="x" style="{{ it.st }}">{{ it.text }}<div class="m">{{ it.why }}</div></div><sc-if value="{{ it.canUndo }}" hint-placeholder-val="{{ true }}"><button class="btn" onClick="{{ it.undo }}">Undo</button></sc-if><sc-if value="{{ it.undone }}" hint-placeholder-val="{{ false }}"><span class="m">Undone</span></sc-if><sc-if value="{{ it.sent }}" hint-placeholder-val="{{ false }}"><span class="m">Sent</span></sc-if></div></sc-for>
</div>
</div>
''' + tab(""))

JS["D15-Done"] = """class Component extends DCLogic {
renderVals() {
const st = this.state || {};
const u = st.undone || {};
const base = [
{ t: 'Sent the reply to Kunal', w: 'You tapped Send · 9:42', sent: true },
{ t: 'Filed 23 emails to BTW and Tea & Coffee', w: 'Linked to 9 people' },
{ t: 'Moved "Saffron Cup report" to Thursday', w: 'Tuesday has 5 meetings' },
{ t: 'Added Foxin go-live to your calendar', w: "From Subhangee's email" },
{ t: 'Marked "Board pack draft" done', w: 'Subhangee replied that she has it' },
{ t: 'Linked Amit Mukherjee to Unigrow', w: 'Same email domain' }
];
return { items: base.map((it, i) => ({ text: it.t, why: it.w, sent: !!it.sent, undone: !!u[i], canUndo: !it.sent && !u[i], st: u[i] ? 'text-decoration:line-through;color:#8A8A8A' : '', undo: () => this.setState({ undone: Object.assign({}, u, { [i]: true }) }) })) };
}
}"""

S["D17-Inbox"] = ("Questions", '''<div class="b">
<h1 class="t">Questions</h1>
<p class="sub">{{ left }}</p>
<sc-for list="{{ qs }}" as="q" hint-placeholder-count="3"><div class="card"><div class="m">{{ q.src }}</div><div>{{ q.text }}</div><sc-if value="{{ q.open }}" hint-placeholder-val="{{ true }}"><div class="btns"><sc-for list="{{ q.opts }}" as="o" hint-placeholder-count="2"><button class="btn" onClick="{{ o.pick }}">{{ o.label }}</button></sc-for></div></sc-if><sc-if value="{{ q.done }}" hint-placeholder-val="{{ false }}"><div class="ok">{{ q.result }}</div></sc-if></div></sc-for>
<div style="flex:1"></div>
<p class="m" style="text-align:center">Each answer teaches me, so you get fewer of these.</p>
</div>
''' + tab("inbox"))

JS["D17-Inbox"] = """class Component extends DCLogic {
renderVals() {
const st = this.state || {};
const a = st.a || {};
const base = [
{ src: 'Email from Amit, 27 Nov', text: '"Can someone send the revised scope?" Who should do this?', opts: ['Me', 'Them', 'No one'], res: { Me: 'Added to your to-dos for tomorrow.', Them: "I'll watch for Amit's team to send it.", 'No one': 'Filed. Nothing to do.' } },
{ src: 'New sender', text: 'anindita@saffroncup.in has written 4 times. Is she at Saffron Cup?', opts: ['Yes', 'Someone else'], res: { Yes: 'Linked Anindita to Saffron Cup.', 'Someone else': "I'll ask you when I know more." } },
{ src: 'Two contacts', text: 'Amit Mukherjee and A. Mukherjee (Unigrow). Same person?', opts: ['Same', 'Different'], res: { Same: 'Merged into one person.', Different: 'Kept apart.' } }
];
const left = base.filter((q, i) => !a[i]).length;
return {
left: left ? left + ' left. Only what I could not decide on my own.' : 'All done. Nothing needs you.',
qs: base.map((q, i) => ({ src: q.src, text: q.text, open: !a[i], done: !!a[i], result: a[i] ? q.res[a[i]] : '', opts: q.opts.map((o) => ({ label: o, pick: () => this.setState({ a: Object.assign({}, a, { [i]: o }) }) })) }))
};
}
}"""

S["S26-Alone"] = ("What I may do on my own", '''<div class="b">
<div class="top"><a href="S25-You.dc.html">‹ Back</a><span></span></div>
<h1 class="t2">What I may do on my own</h1>
<p class="sub">Tap a level to change it: Ask me, Tell me after, or Quietly.</p>
<div class="card">
<sc-for list="{{ rows }}" as="r" hint-placeholder-count="6"><div class="row"><div class="x">{{ r.label }}</div><button class="{{ r.cls }}" style="border:0;font:inherit;font-size:13px;padding:6px 10px" onClick="{{ r.next }}">{{ r.level }}</button></div></sc-for>
<div class="row" style="border:0"><div class="x">Pay, book or delete</div><span class="chip">Always ask me</span></div>
</div>
<div class="ai">One-tap Send on Today comes later: once you've sent 10 of my drafts without changing them, I'll offer it.</div>
<div class="lab">When you hear from me</div>
<div class="card">
<div class="row"><div class="x">Morning brief</div><span class="chip">7:30 am</span></div>
<div class="row" style="border:0"><div class="x">Sunday plan</div><span class="chip">6:00 pm</span></div>
</div>
</div>''')

JS["S26-Alone"] = """class Component extends DCLogic {
renderVals() {
const st = this.state || {};
const lv = st.lv || [2, 1, 1, 1, 0, 0];
const names = ['Ask me', 'Tell me after', 'Quietly'];
const labels = ['File and link email', 'Move tasks off a full day', 'Mark done when email confirms', 'Add events from email', 'Send follow-ups I drafted', 'Accept meeting invites'];
return { rows: labels.map((l, i) => ({ label: l, level: names[lv[i]], cls: lv[i] === 0 ? 'chip' : 'chip a', next: () => { const n = lv.slice(); n[i] = (n[i] + 1) % 3; this.setState({ lv: n }); } })) };
}
}"""

t, b = S["D23-Chat"]
S["D23-Chat"] = (t, b.replace('value="Ask about anything in your life"', 'placeholder="Ask about anything in your life"'))
t, b = S["D18-Task"]
S["D18-Task"] = (t, b.replace('<a class="btn" style="flex:1" href="D18-Task.dc.html">Hand off</a>', '<a class="btn" style="flex:1" href="D16-Tell.dc.html">Hand off</a>'))
