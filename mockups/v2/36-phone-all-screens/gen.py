import json, os, datetime

CSS = "/_blob/38aec00adfbf648c35c6e8524f71089f"
ROOT = "/home/claude/design/out"
os.makedirs(ROOT + "/project", exist_ok=True)

HOME = '<svg width="22" height="22" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" aria-hidden="true"><path d="M3 11l9-7 9 7v9H15v-6H9v6H3z"></path></svg>'
INBOX = '<svg width="22" height="22" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" aria-hidden="true"><path d="M4 4h16v16H4zM4 13h4l2 3h4l2-3h4"></path></svg>'


def tab(on):
    c = lambda k: ' class="on"' if on == k else ''
    return (f'<nav class="tab" aria-label="Main"><a href="D13-Today.dc.html"{c("today")}>{HOME}<span>Today</span></a>'
            f'<a href="D16-Tell.dc.html" class="plus" aria-label="Tell me anything">+</a>'
            f'<a href="D17-Inbox.dc.html"{c("inbox")}>{INBOX}<span>Questions · 3</span></a></nav>')


def back(href, right=''):
    return f'<div class="top"><a href="{href}">‹ Back</a><span>{right}</span></div>'


def steps(n, total=3):
    dots = ''.join('<i class="on"></i>' if i == n else '<i></i>' for i in range(1, total + 1))
    return f'<div class="dots" aria-label="Step {n} of {total}">{dots}</div>'


S = {}

S["Main"] = ("Welcome", f'''<div class="b" style="justify-content:space-between;padding-top:90px">
<div style="display:flex;flex-direction:column;gap:18px">
<div style="font-size:15px;font-weight:600;color:#A3A3A3;letter-spacing:0.04em">LIFE OS</div>
<h1 class="t" style="font-size:38px">Your days, already sorted.</h1>
<p class="sub" style="font-size:17px">Connect your calendar, contacts and email. I read your last month, set up your areas, people and open loops, and from tomorrow I prepare each day. You approve with one tap.</p>
<div class="card" style="gap:10px">
<div class="row" style="padding:4px 0;border:0"><span class="chip a">Drafts</span><span class="m" style="flex:1">Replies written, files attached, ready to send</span></div>
<div class="row" style="padding:4px 0;border:0"><span class="chip a">Follow-ups</span><span class="m" style="flex:1">Nothing you asked for goes quiet</span></div>
<div class="row" style="padding:4px 0;border:0"><span class="chip a">Plans</span><span class="m" style="flex:1">Your week drafted on Sunday</span></div>
</div>
</div>
<div style="display:flex;flex-direction:column;gap:10px">
<a class="btn p w" href="O02-Before.dc.html">Continue with Google</a>
<a class="btn w" href="O02-Before.dc.html">Continue with Microsoft</a>
<p class="m" style="text-align:center;margin:4px 0 0">Nothing is sent without your OK. <a href="O02-Before.dc.html">How I use your data</a></p>
</div>
</div>''')

S["O02-Before"] = ("Before you connect", f'''<div class="b">
{back("Main.dc.html")}
{steps(1)}
<h1 class="t">Here is what I'll read</h1>
<p class="sub">Google will ask you to allow this next. You can disconnect any of it later.</p>
<div class="card">
<div class="row"><div class="x"><b style="font-weight:600">Calendar</b><div class="m">See your meetings, add and move events you approve</div></div></div>
<div class="row"><div class="x"><b style="font-weight:600">Contacts</b><div class="m">Know who people are and which company they're from</div></div></div>
<div class="row" style="border:0"><div class="x"><b style="font-weight:600">Email</b><div class="m">Read to find tasks and promises. Write drafts. Send only when you tap Send</div></div></div>
</div>
<div class="lab">I never</div>
<div class="card m" style="gap:6px">
<div>Send, pay, book or delete without asking you</div>
<div>Train AI models on your mail</div>
<div>Share anything with anyone</div>
</div>
<div style="flex:1"></div>
<a class="btn p w" href="O03-Consent.dc.html">Continue to Google</a>
</div>''')

S["O03-Consent"] = ("Provider consent", f'''<div class="b" style="background:#2B2B2B;justify-content:center">
{steps(2)}
<p class="m" style="text-align:center">Placeholder: the provider's own sign-in and consent screen opens here, not ours.</p>
<div class="sheet">
<div style="font-size:13px;color:#555">jai@jaikejriwal.com</div>
<div style="font-size:20px;font-weight:600">Life OS wants to access your account</div>
<div style="font-size:14px;color:#333;display:flex;flex-direction:column;gap:8px">
<div>See, edit and create calendar events</div>
<div>See your contacts</div>
<div>Read, write drafts of and send email</div>
</div>
<div style="font-size:12px;color:#555">Make sure you trust Life OS. You can remove access in your account settings.</div>
<div class="btns" style="justify-content:flex-end"><a class="btn g" style="color:#333" href="O02-Before.dc.html">Cancel</a><a class="btn p" style="background:#1A1A1A;color:#fff" href="O04-Accounts.dc.html">Allow</a></div>
</div>
</div>''')

S["O04-Accounts"] = ("Accounts connected", f'''<div class="b">
{back("O02-Before.dc.html")}
{steps(3)}
<h1 class="t">Connected</h1>
<p class="sub">Have a work account too? Add it so I see your whole month. You can also do this later.</p>
<div class="card">
<div class="row" style="border:0"><span class="av">JK</span><div class="x"><b style="font-weight:600">jai@jaikejriwal.com</b><div class="m">Google · calendar, contacts, email</div></div><span style="color:#6CC48A">Done</span></div>
</div>
<div class="lab">Add another account</div>
<div class="card">
<a class="row" href="O04-Accounts.dc.html" style="color:#EDEDED;text-decoration:none"><div class="x">Google account</div><span class="m">+</span></a>
<a class="row" href="O04-Accounts.dc.html" style="color:#EDEDED;text-decoration:none;border:0"><div class="x">Microsoft account (Outlook, 365)</div><span class="m">+</span></a>
</div>
<p class="m">One calendar is enough. I'll show events from every account you add.</p>
<div style="flex:1"></div>
<a class="btn p w" href="O05-FirstDay.dc.html">Start</a>
</div>''')

#NEWSETUP#
S["D13-Today"] = ("Today", f'''<div class="b" style="gap:10px">
<div class="top"><a href="D19-Week.dc.html" style="color:#EDEDED;font-size:22px;font-weight:700">Sun 29 Nov ⌄</a><a class="av" href="S25-You.dc.html" aria-label="You">JK</a></div>
<div class="wk"><a href="D13-Today.dc.html" class="on">S<b>29</b></a><a href="D19-Week.dc.html">M<b>30</b></a><a href="D19-Week.dc.html">T<b>1</b></a><a href="D19-Week.dc.html">W<b>2</b></a><a href="D19-Week.dc.html">T<b>3</b></a><a href="D19-Week.dc.html">F<b>4</b></a><a href="D19-Week.dc.html">S<b>5</b></a></div>
<div class="lab"><span>Ready for your OK · 2</span></div>
<div class="card"><div class="m">Kunal · you promised on 18 Nov</div><div>Reply with the <b style="font-weight:600">Ghillidary numbers</b>, file attached</div><div class="btns"><a class="btn p" href="D15-Done.dc.html">Send</a><a class="btn" href="D14-Approve.dc.html">Look</a></div></div>
<div class="card"><div class="m">Prerna · waiting since 24 Nov</div><div>Nudge on the <b style="font-weight:600">stock check</b></div><div class="btns"><a class="btn p" href="D15-Done.dc.html">Send</a><a class="btn" href="D14-Approve.dc.html">Look</a></div></div>
<div class="lab"><span>Yours to do · 3</span><span>Goal step · 1</span></div>
<div>
<div class="row"><button class="tick" aria-label="Done"></button><a class="x" href="D18-Task.dc.html" style="color:#EDEDED;text-decoration:none">Review Foxin cut-over plan<div class="m">BTW · before go-live</div></a></div>
<div class="row"><button class="tick" aria-label="Done"></button><a class="x" href="D18-Task.dc.html" style="color:#EDEDED;text-decoration:none">Drainage review, Ghillidary<div class="m">Goal: make Ghillidary profitable</div></a></div>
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
<div class="card" style="font-size:15px;line-height:1.55">
<div>Hi Kunal,</div>
<div>As promised, the November numbers for Ghillidary are attached. Bought leaf is up on October; made tea is slightly behind plan. Happy to go through it on a call this week.</div>
<div>Jai</div>
<div><span class="chip">Ghillidary Nov numbers.xlsx</span></div>
</div>
<div class="ai">Why this draft: you promised it on 18 Nov. I found the file in your mail from 21 Nov.</div>
<div style="flex:1"></div>
<div class="btns"><a class="btn p" style="flex:1;min-height:50px" href="D15-Done.dc.html">Send</a><a class="btn" style="flex:1;min-height:50px" href="D14-Approve.dc.html">Edit</a></div>
<a class="btn g" href="D13-Today.dc.html" style="align-self:center">Not now</a>
</div>''')

S["D15-Done"] = ("Done for you", f'''<div class="b">
{back("D13-Today.dc.html")}
<h1 class="t">Done for you</h1>
<p class="sub">Today, on my own. Undo anything.</p>
<div>
<div class="row"><div class="x">Sent the reply to Kunal<div class="m">You tapped Send · 9:42</div></div><span class="m">Sent</span></div>
<div class="row"><div class="x">Filed 23 emails to BTW and Tea &amp; Coffee</div><a class="btn g" href="D15-Done.dc.html">Undo</a></div>
<div class="row"><div class="x">Moved "Saffron Cup report" to Thursday<div class="m">Tuesday has 5 meetings</div></div><a class="btn g" href="D15-Done.dc.html">Undo</a></div>
<div class="row"><div class="x">Added Foxin go-live to your calendar<div class="m">From Subhangee's email</div></div><a class="btn g" href="D15-Done.dc.html">Undo</a></div>
<div class="row"><div class="x">Marked "Board pack draft" done<div class="m">Subhangee replied that she has it</div></div><a class="btn g" href="D15-Done.dc.html">Undo</a></div>
<div class="row"><div class="x">Linked Amit Mukherjee to Unigrow</div><a class="btn g" href="D15-Done.dc.html">Undo</a></div>
</div>
</div>
{tab("")}''')

S["D16-Tell"] = ("Tell me anything", f'''<div class="b" style="background:#151515">
<div class="top"><a href="D13-Today.dc.html">Close</a><span></span></div>
<h1 class="t2">Tell me anything</h1>
<label class="m" for="tell">A task, a reminder, a note or a question</label>
<textarea id="tell" class="in" rows="3">Remind me to call Kunal after the Foxin go-live</textarea>
<div class="ai">I'll add <b style="font-weight:600">Call Kunal</b> on Fri 4 Dec at 5:00 pm, after the go-live ends. Filed under Tea &amp; Coffee › Ghillidary.</div>
<div class="btns"><a class="btn p" href="D13-Today.dc.html">Add</a><a class="btn" href="D16-Tell.dc.html">Change</a></div>
<div class="lab">Or try</div>
<div class="btns"><span class="chip">What did I promise this week?</span><span class="chip">Email Prerna for the report</span><span class="chip">Note: idea for CIS</span></div>
<div style="flex:1"></div>
<div class="btns" style="justify-content:space-between"><span class="m">Hold to speak</span><button class="btn" aria-label="Speak">Mic</button></div>
</div>''')

S["D17-Inbox"] = ("Inbox", f'''<div class="b">
<h1 class="t">Inbox</h1>
<p class="sub">Only what I couldn't decide on my own. One tap each.</p>
<div class="card"><div class="m">Email from Amit, 27 Nov</div><div>"Can someone send the revised scope?" Who should do this?</div><div class="btns"><a class="btn" href="D17-Inbox.dc.html">Me</a><a class="btn" href="D17-Inbox.dc.html">Them</a><a class="btn" href="D17-Inbox.dc.html">No one</a></div></div>
<div class="card"><div class="m">New sender</div><div>anindita@saffroncup.in has written 4 times. Is she at Saffron Cup?</div><div class="btns"><a class="btn p" href="D17-Inbox.dc.html">Yes</a><a class="btn" href="D17-Inbox.dc.html">Someone else</a></div></div>
<div class="card"><div class="m">Two contacts</div><div>Amit Mukherjee and A. Mukherjee (Unigrow). Same person?</div><div class="btns"><a class="btn p" href="D17-Inbox.dc.html">Same</a><a class="btn" href="D17-Inbox.dc.html">Different</a></div></div>
<div style="flex:1"></div>
<p class="m" style="text-align:center">Each answer teaches me, so you get fewer of these.</p>
</div>
{tab("inbox")}''')

S["D18-Task"] = ("Task", f'''<div class="b">
{back("D13-Today.dc.html")}
<div class="top" style="color:#EDEDED"><h1 class="t2" style="flex:1">Stock check with Prerna and Anindita</h1><span class="star" style="font-size:22px" aria-label="Starred">★</span></div>
<div class="seg" role="group" aria-label="Status"><a href="D18-Task.dc.html">To do</a><a href="D18-Task.dc.html">Doing</a><a href="D18-Task.dc.html" class="on">Waiting</a><a href="D18-Task.dc.html">Done</a></div>
<div class="card">
<div class="row"><div class="x m">Waiting on</div><span>Prerna David</span></div>
<div class="row"><div class="x m">Since</div><span>24 Nov</span></div>
<div class="row"><div class="x m">I'll check on</div><span>Tue 1 Dec</span></div>
<div class="row" style="border:0"><div class="x m">Area</div><span>Saffron Cup</span></div>
</div>
<div class="lab">Where it came from</div>
<a class="card" href="D18-Task.dc.html" style="text-decoration:none;color:#EDEDED"><div>Email: "Stock check before the Blinkit order"</div><div class="m">Prerna David · 24 Nov</div></a>
<div class="ai">She replied about the order but not the stock check. Want me to draft a nudge?</div>
<div style="flex:1"></div>
<div class="btns"><a class="btn p" style="flex:1" href="D14-Approve.dc.html">Draft a nudge</a><a class="btn" style="flex:1" href="D18-Task.dc.html">Hand off</a><a class="btn" style="flex:1" href="D23-Chat.dc.html">Chat</a></div>
</div>''')

S["D19-Week"] = ("Week", f'''<div class="b" style="gap:10px">
<div class="top"><span style="color:#EDEDED;font-size:22px;font-weight:700">30 Nov – 6 Dec</span><a class="av" href="S25-You.dc.html" aria-label="You">JK</a></div>
<div class="seg"><a href="D13-Today.dc.html">Day</a><a href="D19-Week.dc.html" class="on">Week</a><a href="D20-Month.dc.html">Month</a></div>
<div class="ai">Tuesday is full, so I moved 2 tasks to Thursday. Your one goal step is on Wednesday. <a href="D15-Done.dc.html">Undo</a></div>
<div>
<a class="row" href="D13-Today.dc.html" style="color:#EDEDED;text-decoration:none;display:block"><b style="font-weight:600">Mon 30</b> <span class="m">· 2 meetings · 3 to do</span><div class="bar"><i style="width:45%"></i></div></a>
<a class="row" href="D13-Today.dc.html" style="color:#EDEDED;text-decoration:none;display:block"><b style="font-weight:600">Tue 1</b> <span class="m">· 5 meetings · 1 to do · check on Prerna</span><div class="bar"><i style="width:95%;background:#E0A33B"></i></div></a>
<a class="row" href="D13-Today.dc.html" style="color:#EDEDED;text-decoration:none;display:block"><b style="font-weight:600">Wed 2</b> <span class="m">· 1 meeting · drainage review</span><div class="bar"><i style="width:30%"></i></div></a>
<a class="row" href="D13-Today.dc.html" style="color:#EDEDED;text-decoration:none;display:block"><b style="font-weight:600">Thu 3</b> <span class="m">· 4 to do (2 moved here)</span><div class="bar"><i style="width:60%"></i></div></a>
<a class="row" href="D13-Today.dc.html" style="color:#EDEDED;text-decoration:none;display:block"><b style="font-weight:600">Fri 4</b> <span class="m">· Foxin go-live · call Kunal</span><div class="bar"><i style="width:70%"></i></div></a>
<a class="row" href="D13-Today.dc.html" style="color:#EDEDED;text-decoration:none;display:block"><b style="font-weight:600">Sat 5 – Sun 6</b> <span class="m">· free · Sunday plan</span><div class="bar"><i style="width:8%"></i></div></a>
</div>
<p class="m">Waiting on others this week · 4</p>
</div>
{tab("today")}''')

CAL = []
for d in ["M", "T", "W", "T", "F", "S", "S"]:
    CAL.append(f'<span>{d}</span>')
busy = {1: "#E0A33B", 2: "#8A8A8A", 3: "#8A8A8A", 4: "#7CB7FF", 7: "#8A8A8A", 8: "#8A8A8A", 9: "#E0A33B", 10: "#8A8A8A", 14: "#7CB7FF", 15: "#7CB7FF", 16: "#7CB7FF"}
CAL.append('<span></span>')
for n in range(1, 32):
    dot = f'<i style="display:block;width:6px;height:6px;border-radius:3px;margin:2px auto 0;background:{busy[n]}"></i>' if n in busy else '<i style="display:block;height:8px"></i>'
    CAL.append(f'<a href="D19-Week.dc.html" style="color:#EDEDED;text-decoration:none;padding:4px 0">{n}{dot}</a>')
CALH = ''.join(CAL)

S["D20-Month"] = ("Month", f'''<div class="b" style="gap:10px">
<div class="top"><span style="color:#EDEDED;font-size:22px;font-weight:700">December</span><a class="av" href="S25-You.dc.html" aria-label="You">JK</a></div>
<div class="seg"><a href="D13-Today.dc.html">Day</a><a href="D19-Week.dc.html">Week</a><a href="D20-Month.dc.html" class="on">Month</a></div>
<div class="wk" style="row-gap:2px">{CALH}</div>
<div class="m" style="display:flex;gap:12px"><span><i style="display:inline-block;width:6px;height:6px;border-radius:3px;background:#E0A33B"></i> full</span><span><i style="display:inline-block;width:6px;height:6px;border-radius:3px;background:#7CB7FF"></i> key date</span></div>
<div class="ai">Two busy weeks, then a light one from the 21st. A good week for your 12-week review.</div>
<div class="lab">Key dates</div>
<div>
<div class="row"><span class="m" style="width:52px">4 Dec</span><div class="x">Foxin go-live</div></div>
<div class="row"><span class="m" style="width:52px">14 Dec</span><div class="x">Trip, 3 days</div></div>
<div class="row"><span class="m" style="width:52px">Goals</span><div class="x">Week 9 of 12 · 1 step behind</div></div>
</div>
</div>
{tab("today")}''')

S["D21-Person"] = ("Person", f'''<div class="b">
{back("S25-You.dc.html")}
<div class="row" style="border:0"><span class="av" style="width:56px;height:56px;font-size:18px">KM</span><div class="x"><h1 class="t2">Kunal Minotra</h1><div class="m">Ghillidary · leased gardens and bought leaf</div></div><span class="star" aria-label="Starred">★</span></div>
<div class="ai">You speak most weeks. The open thread is November numbers, which you sent today. Next: call after the Foxin go-live.</div>
<div class="lab"><span>Open with Kunal · 2</span></div>
<div>
<div class="row"><button class="tick" aria-label="Done"></button><div class="x">Call Kunal<div class="m">Fri 4 Dec, 5:00 pm</div></div></div>
<div class="row"><div class="x">Waiting: his bought-leaf rates for December<div class="m">Since 20 Nov · I'll check on 2 Dec</div></div></div>
</div>
<div class="lab">Recent</div>
<div>
<div class="row"><div class="x">Re: Ghillidary November numbers<div class="m">You sent · today</div></div></div>
<div class="row"><div class="x">Meeting: Ghillidary review<div class="m">21 Nov · 45 min</div></div></div>
</div>
<div style="flex:1"></div>
<div class="btns"><a class="btn" style="flex:1" href="D16-Tell.dc.html">Email</a><a class="btn" style="flex:1" href="D23-Chat.dc.html">Chat about Kunal</a></div>
</div>''')

S["D22-Goals"] = ("Goals", f'''<div class="b">
{back("S25-You.dc.html")}
<h1 class="t">Goals</h1>
<p class="sub">Week 9 of 12. Progress comes from what you did, not from ticking.</p>
<div class="card">
<div class="top" style="color:#EDEDED"><b style="font-weight:600">Make Ghillidary profitable</b><span class="m">3 of 5</span></div>
<div class="bar"><i style="width:60%;background:#6CC48A"></i></div>
<div class="m">Done: sent November numbers, met Kunal, approved infilling plan</div>
<div class="warn">The drainage review slipped twice. I put it on Wednesday morning, your lightest slot.</div>
<div class="btns"><a class="btn p" href="D22-Goals.dc.html">Keep it there</a><a class="btn" href="D22-Goals.dc.html">Drop it</a></div>
</div>
<div class="card">
<div class="top" style="color:#EDEDED"><b style="font-weight:600">Take Foxin live by 4 December</b><span class="m">On track</span></div>
<div class="bar"><i style="width:85%;background:#6CC48A"></i></div>
<div class="m">Cut-over plan to review today. Go-live Friday.</div>
</div>
<div class="ai">Sunday at 6 pm I'll draft next week's steps for both. You approve or change them.</div>
</div>
{tab("")}''')

S["D23-Chat"] = ("Chat", f'''<div class="b">
{back("D13-Today.dc.html", "Chat")}
<div style="align-self:flex-end;background:#2A2A2A;border-radius:14px;padding:10px 12px;max-width:80%">What did I promise people this week?</div>
<div style="display:flex;flex-direction:column;gap:8px;max-width:92%">
<div>Three things, one already done:</div>
<div class="card" style="gap:4px">
<div class="row"><div class="x">Ghillidary numbers to Kunal<div class="m">Sent today</div></div></div>
<div class="row"><div class="x">Proposal date to Amit<div class="m">Due tomorrow · on Today</div></div></div>
<div class="row" style="border:0"><div class="x">Board pack to Subhangee<div class="m">Done, she has it</div></div></div>
</div>
<div>Want me to draft the reply to Amit? Your calendar has the proposal down for 8 Dec.</div>
<div class="btns"><a class="btn p" href="D14-Approve.dc.html">Draft it</a><a class="btn" href="D23-Chat.dc.html">Not now</a></div>
</div>
<div style="flex:1"></div>
<div class="btns"><label class="m" for="ask" style="position:absolute;left:-9999px">Message</label><input id="ask" class="in" style="flex:1" value="Ask about anything in your life" aria-label="Message"><button class="btn" aria-label="Send message">↑</button></div>
</div>''')

S["D24-Search"] = ("Search and library", f'''<div class="b">
{back("S25-You.dc.html")}
<label for="q" class="m" style="position:absolute;left:-9999px">Search</label>
<input id="q" class="in" value="Ghillidary" aria-label="Search everything">
<div class="btns"><span class="chip a">All</span><span class="chip">Tasks</span><span class="chip">People</span><span class="chip">Pages</span><span class="chip">Files</span><span class="chip">Email</span></div>
<div class="lab">Tasks · 4</div>
<div class="row"><div class="x">Drainage review, Ghillidary<div class="m">Wed 2 Dec</div></div></div>
<div class="lab">Pages · 2</div>
<div class="row"><div class="x">Ghillidary turnaround<div class="m">Written by me from 23 emails · updated today</div></div></div>
<div class="row"><div class="x">My notes: infilling plan<div class="m">Yours · 12 Nov</div></div></div>
<div class="lab">Files · 3</div>
<div class="row"><div class="x">Ghillidary Nov numbers.xlsx<div class="m">From Kunal's email · 21 Nov</div></div></div>
<div class="lab">People · 1</div>
<div class="row"><span class="av">KM</span><div class="x">Kunal Minotra<div class="m">Ghillidary</div></div></div>
</div>
{tab("")}''')

S["S25-You"] = ("You", f'''<div class="b">
{back("D13-Today.dc.html")}
<div class="row" style="border:0"><span class="av" style="width:56px;height:56px;font-size:18px">JK</span><div class="x"><h1 class="t2">Jai Kejriwal</h1><div class="m">2 accounts connected</div></div></div>
<a class="warn" href="S28-Accounts.dc.html" style="text-decoration:none">Your Microsoft account needs you to sign in again. Email from it is paused.</a>
<div class="card">
<a class="row" href="D21-Person.dc.html" style="color:#EDEDED;text-decoration:none"><div class="x">People</div><span class="m">142 ›</span></a>
<a class="row" href="D22-Goals.dc.html" style="color:#EDEDED;text-decoration:none"><div class="x">Goals</div><span class="m">2 ›</span></a>
<a class="row" href="D24-Search.dc.html" style="color:#EDEDED;text-decoration:none"><div class="x">Library: pages and files</div><span class="m">›</span></a>
<a class="row" href="D19-Week.dc.html" style="color:#EDEDED;text-decoration:none;border:0"><div class="x">Week and month</div><span class="m">›</span></a>
</div>
<div class="lab">Settings</div>
<div class="card">
<a class="row" href="S28-Accounts.dc.html" style="color:#EDEDED;text-decoration:none"><div class="x">Accounts and sources</div><span class="m">›</span></a>
<a class="row" href="S26-Alone.dc.html" style="color:#EDEDED;text-decoration:none"><div class="x">What I may do on my own</div><span class="m">›</span></a>
<a class="row" href="S26-Alone.dc.html" style="color:#EDEDED;text-decoration:none"><div class="x">Notifications</div><span class="m">7:30 am · Sun 6 pm ›</span></a>
<a class="row" href="S27-Data.dc.html" style="color:#EDEDED;text-decoration:none;border:0"><div class="x">Your data and usage</div><span class="m">›</span></a>
</div>
<a class="btn g" href="Main.dc.html" style="align-self:center">Sign out</a>
</div>''')

S["S26-Alone"] = ("What I may do on my own", f'''<div class="b">
{back("S25-You.dc.html")}
<h1 class="t2">What I may do on my own</h1>
<p class="sub">Three levels for each kind of action.</p>
<div class="btns"><span class="chip">Ask me</span><span class="chip">Do it and tell me</span><span class="chip">Do it quietly</span></div>
<div class="card">
<div class="row"><div class="x">File and link email</div><span class="chip a">Quietly</span></div>
<div class="row"><div class="x">Move tasks off a full day</div><span class="chip a">Tell me</span></div>
<div class="row"><div class="x">Mark done when email confirms</div><span class="chip a">Tell me</span></div>
<div class="row"><div class="x">Add events from email to calendar</div><span class="chip a">Tell me</span></div>
<div class="row"><div class="x">Send follow-ups I drafted</div><span class="chip">Ask me</span></div>
<div class="row" style="border:0"><div class="x">Accept meeting invites</div><span class="chip">Ask me</span></div>
</div>
<div class="ok">Paying, booking and deleting are always Ask me. You can't change that.</div>
<p class="m">Undo works on everything for 7 days, from Done for you.</p>
</div>''')

S["S27-Data"] = ("Your data and usage", f'''<div class="b">
{back("S25-You.dc.html")}
<h1 class="t2">Your data and usage</h1>
<div class="lab">This month</div>
<div style="display:grid;grid-template-columns:repeat(2,minmax(0,1fr));gap:8px">
<div class="card" style="gap:2px"><b style="font-size:22px">2,410</b><span class="m">emails read</span></div>
<div class="card" style="gap:2px"><b style="font-size:22px">38</b><span class="m">drafts written</span></div>
<div class="card" style="gap:2px"><b style="font-size:22px">1.2 GB</b><span class="m">files stored, of 10 GB</span></div>
<div class="card" style="gap:2px"><b style="font-size:22px">61%</b><span class="m">of your AI allowance</span></div>
</div>
<div class="card m" style="gap:6px">
<div>Your email stays with Google and Microsoft. I keep summaries, links and the files you file.</div>
<div>Nothing is used to train AI models.</div>
</div>
<div class="card">
<a class="row" href="S27-Data.dc.html" style="color:#EDEDED;text-decoration:none"><div class="x">Export everything</div><span class="m">›</span></a>
<a class="row" href="S28-Accounts.dc.html" style="color:#EDEDED;text-decoration:none"><div class="x">Disconnect an account</div><span class="m">›</span></a>
<a class="row" href="S27-Data.dc.html" style="color:#F2A09B;text-decoration:none;border:0"><div class="x">Delete my account and data</div><span class="m">Asks first ›</span></a>
</div>
</div>''')

S["S28-Accounts"] = ("Accounts and sources", f'''<div class="b">
{back("S25-You.dc.html")}
<h1 class="t2">Accounts and sources</h1>
<div class="card">
<div class="row"><span class="av">G</span><div class="x">jai@jaikejriwal.com<div class="m">Calendar, contacts, email · synced 2 min ago</div></div><span style="color:#6CC48A">On</span></div>
<div class="row" style="border:0"><span class="av">M</span><div class="x">jai@btw.example<div class="m">Email paused since yesterday</div></div><span style="color:#E0A33B">Paused</span></div>
<div class="warn">Microsoft signed you out. Sign in again and I'll catch up on what came in meanwhile.</div>
<a class="btn p" href="S28-Accounts.dc.html">Sign in to Microsoft</a>
</div>
<div class="lab">What each account gives me</div>
<div class="card">
<div class="row"><div class="x">Calendar</div><span class="m">Personal account</span></div>
<div class="row"><div class="x">Contacts</div><span class="m">Both</span></div>
<div class="row" style="border:0"><div class="x">Email</div><span class="m">Both</span></div>
</div>
<div class="lab">More sources, coming</div>
<div class="btns"><span class="chip">Raven</span><span class="chip">Files from Drive</span><span class="chip">WhatsApp Business</span></div>
<a class="btn" href="O04-Accounts.dc.html">+ Add an account</a>
</div>''')

exec(open('overrides.py').read())
ORDER = list(S.keys())
rows = [[k for k in ORDER if k == "Main" or k.startswith("O")], [k for k in ORDER if k.startswith("D")], [k for k in ORDER if k.startswith("S")]]
boards, order, notes = {}, [], {}
ys = [0, 1300, 2600]
titles = ["1 · Sign up: connect, then straight to Today", "2 · Every day: Today, approvals, capture, week and month", "3 · You, settings and states"]
for ri, row in enumerate(rows):
    for ci, k in enumerate(row):
        path = f"{k}.dc.html"
        boards[path] = {"x": ci * 470, "y": ys[ri], "w": 390, "h": 844, "title": S[k][0], "is_interactive": True, "radius": 40}
        order.append(path)
    notes[f"row{ri+1}"] = {"x": 0, "y": ys[ri] - 300, "text": titles[ri], "kind": "title1", "maxW": max(len(row) * 470 - 80, 1800)}
notes["flow"] = {"x": 0, "y": 3700, "w": 520, "text": "Press Play on Welcome to click through the whole flow. Numbers, dates and drafts are examples; people and areas are from your Life OS.", "fill": "blue"}

canvas = {"v": 3, "createdOnFiles": {"v": 1, "at": datetime.datetime.utcnow().strftime("%Y-%m-%dT%H:%M:%SZ")},
          "title": "Life OS phone app: all screens", "launch": {"view": "canvas"}, "pages": [],
          "boards": boards, "order": order, "notes": notes, "designSystems": []}
json.dump(canvas, open(ROOT + "/project/canvas.json", "w"), indent=1)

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
<link rel="preconnect" href="https://fonts.googleapis.com">
<link href="https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600;700&amp;display=swap" rel="stylesheet">
<style>
body{{margin:0}}
a{{color:#7CB7FF}}a:hover{{color:#A9CFFF}}
</style>
</helmet>
<main class="s" style="font-family:Inter,system-ui,sans-serif;color:#EDEDED">
{body}
</main>
</x-dc>
<script type="text/x-dc" data-dc-script data-props='{{"$preview":{{"width":390,"height":844}}}}'>
{js}
</script>
</body>
</html>
'''
for k, (title, body) in S.items():
    open(f"{ROOT}/project/{k}.dc.html", "w").write(TPL.format(title=title, css=CSS, body=body, js=JS.get(k, NOJS)))
print(len(S), "screens", [len(r) for r in rows])
