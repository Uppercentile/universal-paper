"""Research Question 028, first test: seven ways to show the time Terms of one agreement, and what each one puts on the page.

Run:  python3 -I run.py          (after facts.py, which asks the engine)

Reads facts.json and writes
  displays/<name>.html     the seven displays, as they go on the page
  agents/<name>.md|.ics    the same seven as text, plus two raw forms, for the separate test with agents
  agents/questions.md      the sixteen questions, as an agent gets them
  agents/key.json          the engine's answer to each
  results.json             the on-page test: for each display and question, is the answer printed, placed, left to work out, or absent

Every date, status and amount comes from facts.json, which is the engine's own answers. This script adds
nothing to them but layout, the count of days between two of the engine's dates, and names for the months.
Python 3, no packages.
"""
import calendar, datetime, html, json, os, re
from html.parser import HTMLParser

HERE = os.path.dirname(os.path.abspath(__file__))
F = json.load(open(os.path.join(HERE, "facts.json"), encoding="utf-8"))
NOW = F["now"]
MON = ["Jan", "Feb", "Mar", "Apr", "May", "Jun", "Jul", "Aug", "Sep", "Oct", "Nov", "Dec"]
MONTH = ["January", "February", "March", "April", "May", "June", "July", "August", "September", "October", "November", "December"]
ROLE = {"aggregator": "Aggregator", "supplier": "Supplier", "member": "Member"}
esc = lambda s: html.escape(str(s), quote=True)


def day(t):
    return datetime.date(int(t[:4]), int(t[5:7]), int(t[8:10]))


def fmt(t):
    d = day(t)
    return "%s %d, %d" % (MON[d.month - 1], d.day, d.year)


def forms(t):
    """The ways one date may be written: on the displays, in the engine's own text, and in data."""
    d = day(t)
    return [[fmt(t)], ["%d %s %d" % (d.day, MONTH[d.month - 1], d.year)], [t[:10]], [t[:10].replace("-", "")]]


def days(a, b):
    return (day(b) - day(a)).days


def show(p):
    return "%d %s%s" % (p["count"], p["unit"], "" if p["count"] == 1 else "s")


def due(t):
    """A deadline as the engine gives it, with its time of day. Every one drawn here falls at 00:00:00 UTC."""
    assert t.endswith("T00:00:00Z"), t
    return "%s, 00:00 UTC" % fmt(t)


def eve(t):
    """The day before an instant at 00:00:00 UTC: the last whole day in time, in UTC."""
    assert t.endswith("T00:00:00Z"), t
    d = day(t) - datetime.timedelta(days=1)
    return "%s %d, %d" % (MON[d.month - 1], d.day, d.year)


EDGE = "Each due date is a deadline at 00:00 UTC on that day. The last whole day in time is the day before."


def write(text, *p):
    os.makedirs(os.path.dirname(os.path.join(HERE, *p)), exist_ok=True)
    open(os.path.join(HERE, *p), "w", encoding="utf-8").write(text)


# ---------------------------------------------------------------- the engine's answers, put in one list
MASTER, HOSP, CLINIC = F["chains"]
WHO = {0: "", 1: "Hospital", 2: "Clinic"}
agreement = lambda i: {c["n"]: c for c in F["agreements"][i]["clauses"]}
A0, A1 = agreement(0), agreement(1)
P = {  # the parameters the questions lean on, in words
    "term.start": A0["term"]["params"]["start"], "term.end": A0["term"]["params"]["end"],
    "term.renewal_period": show(A0["term"]["params"]["renewal_period"]), "term.max_renewals": A0["term"]["params"]["max_renewals"],
    "term.optout_notice": show(A0["term"]["params"]["optout_notice"]),
    "reporting.period": show(A0["reporting"]["params"]["period"]), "reporting.due": show(A0["reporting"]["params"]["due"]),
    "fee.period": show(A0["fee"]["params"]["period"]), "fee.due": show(A0["fee"]["params"]["due"]),
    "audit.response": show(A0["audit"]["params"]["response"]), "exit.notice": show(A0["exit"]["params"]["notice"]),
    "hosp.start": A1["term"]["params"]["start"], "disclosure.period": show(A1["disclosure"]["params"]["period"]),
    "disclosure.due": show(A1["disclosure"]["params"]["due"]), "hosp.exit.notice": show(A1["exit"]["params"]["notice"]),
}


def period_name(o):
    s, e = o["period"]["start"], o["period"]["end"]
    if day(s).day == 1 and days(s, e) <= 31:
        return "%s %d" % (MONTH[day(s).month - 1], day(s).year)
    return "%s to %s" % (fmt(s), fmt(e))


def name_of(o, pos):
    base = {"report": "Sales report", "pay": "Fee", "disclose": "Fee disclosure to the " + WHO[pos], "make-records-available": "Audit records"}[o["duty"]]
    return "%s for %s" % (base, period_name(o))


ITEMS = []                                    # every duty the agreements alone make due in the first term
for sc in F["schedule"]["chains"]:
    pos = sc["position"]
    seen = {(o["clause"], o["period"]["start"]): o for o in F["chains"][pos]["obligations"]}
    for o in sc["obligations"]:
        cur = seen.get((o["clause"], o["period"]["start"]))
        status = cur["status"] if cur else "not yet due"
        it = {"chain": pos, "clause": o["clause"], "duty": o["duty"], "from": ROLE[o["from"]], "to": ROLE[o["to"]] + (" (%s)" % WHO[pos] if pos else ""),
              "period": o["period"], "due": o["due"], "status": status, "name": name_of(o, pos), "kind": {"report": "R", "pay": "F", "disclose": "D"}[o["duty"]]}
        if cur and "amount" in cur:
            it["amount"] = cur["amount"]
        if cur and cur.get("discharged_at"):
            it["done_at"] = cur["discharged_at"]
        ITEMS.append(it)
ITEMS.sort(key=lambda i: (i["due"], i["chain"], i["clause"]))
OVERDUE = [i for i in ITEMS if i["status"] == "overdue"]
AHEAD = [i for i in ITEMS if i["status"] in ("open", "not yet due")]
assert all(i["due"] > NOW for i in AHEAD) and all(i["due"] <= NOW for i in OVERDUE)
NEXT = AHEAD[0]
money = lambda a: "%s %s" % (a["currency"], a["value"]) if isinstance(a, dict) else None
LIFE = F["life"]
TERM_END = MASTER["window"]["end"]
LATEST_END = LIFE[-1]["window"]["end"]
ok = [p for p in F["optout_probes"] if p["status_after"] == "expired"]
late = [p for p in F["optout_probes"] if p["status_after"] == "active"]
DEADLINE = max(p["notice_at"] for p in ok)                     # the latest notice the engine let stop the renewal
assert min(p["notice_at"] for p in late) > DEADLINE and DEADLINE.endswith("T00:00:00Z")
T_MASTER = F["termination"]["master_by_supplier"]["effective_at"]
T_HOSP = F["termination"]["hospital_by_member"]["effective_at"]
AUDIT_DUE = F["audit"]["first"]["duty"][0]["due"]
assert F["audit"]["second"]["accepted"] is False
item = lambda clause, start, chain=0: [i for i in ITEMS if i["clause"] == clause and i["chain"] == chain and i["period"]["start"].startswith(start)][0]
JUNE_REPORT, JAN_FEE, MAR_REPORT, HOSP_2 = item("reporting", "2027-06"), item("fee", "2027-01"), item("reporting", "2027-03"), item("disclosure", "2027-04", 1)
OLDEST = OVERDUE[0]

# ---------------------------------------------------------------- the questions, each with the engine's answer
# `answer`: what a reader should say. `printed`: the ways a display may write it (any one list, every string in it).
# `needs`: the parameters a reader must combine to work it out from the Terms alone; None when no Term alone gives it.
Q = [
    ("q01", "now", "Is the master agreement in force on May 20, 2027?", "Yes. Its status is %s." % MASTER["status"], [["In force"], ["in force on"]], ["term.start", "term.end"]),
    ("q02", "now", "How many duties are overdue on May 20, 2027, across the master agreement and the two participations?", str(len(OVERDUE)), [["%d overdue" % len(OVERDUE)], ["Overdue", str(len(OVERDUE))]], None),
    ("q03", "now", "Which overdue duty has been overdue longest, and when was it due?", "%s. It was due %s." % (OLDEST["name"], fmt(OLDEST["due"])), [[OLDEST["name"], f[0]] for f in forms(OLDEST["due"])], None),
    ("q04", "now", "How much is the overdue fee?", money(OLDEST["amount"]), [[money(OLDEST["amount"])], [OLDEST["amount"]["value"]]], None),
    ("q05", "now", "What is the next duty to fall due after May 20, 2027, and when?", "%s. It is due %s." % (NEXT["name"], fmt(NEXT["due"])), [[NEXT["name"], f[0]] for f in forms(NEXT["due"])], None),
    ("q06", "now", "Was the sales report for March 2027 filed on time?", "Yes. It was due %s and was filed %s." % (fmt(MAR_REPORT["due"]), fmt(MAR_REPORT["done_at"])), [[MAR_REPORT["name"], "Done"], [MAR_REPORT["name"], "discharged"]], None),
    ("q07", "schedule", "When is the sales report for June 2027 due?", fmt(JUNE_REPORT["due"]), forms(JUNE_REPORT["due"]), ["reporting.period", "reporting.due"]),
    ("q08", "schedule", "When was the fee for January 2027 due?", fmt(JAN_FEE["due"]), forms(JAN_FEE["due"]), ["fee.period", "fee.due"]),
    ("q09", "schedule", "The Hospital's second fee disclosure: what period does it cover, and when is it due?", "%s. It is due %s." % (period_name(HOSP_2), fmt(HOSP_2["due"])), forms(HOSP_2["due"]), ["hosp.start", "disclosure.period", "disclosure.due"]),
    ("q10", "schedule", "Who owes the fee disclosure, and to whom?", "The Aggregator owes it to the Member.", [["Aggregator", "Member"]], []),
    ("q11", "term", "When does the current term of the master agreement end?", fmt(TERM_END), forms(TERM_END), ["term.end"]),
    ("q12", "term", "If no one ever gives notice, until when can the master agreement stay in force?", fmt(LATEST_END), forms(LATEST_END), ["term.end", "term.renewal_period", "term.max_renewals"]),
    ("q13", "term", "What is the last day to give the notice that stops the first renewal?", fmt(DEADLINE), forms(DEADLINE), ["term.end", "term.optout_notice"]),
    ("q14", "if", "If the Supplier gives notice of termination on May 20, 2027, when does the master agreement end?", fmt(T_MASTER), forms(T_MASTER), ["exit.notice"]),
    ("q15", "if", "If the Hospital gives notice on May 20, 2027, when does its participation end?", fmt(T_HOSP), forms(T_HOSP), ["hosp.exit.notice"]),
    ("q16", "if", "If the Aggregator asks for an audit on May 20, 2027, by when must the Supplier make the records available?", fmt(AUDIT_DUE), forms(AUDIT_DUE), ["audit.response"]),
]
QUESTIONS = [{"id": a, "group": b, "question": c, "answer": d, "printed": e, "needs": f} for a, b, c, d, e, f in Q]
GROUPS = [("now", "On the day"), ("schedule", "The schedule"), ("term", "The term"), ("if", "If someone acts")]
OPERAND = {k: (forms(v) if isinstance(v, str) and v.endswith("Z") else [[str(v)]]) for k, v in P.items()}
OPERAND["term.max_renewals"] = [["up to %d" % P["term.max_renewals"]], ["%d renewals" % P["term.max_renewals"]]]
OPERAND["reporting.period"] = OPERAND["fee.period"] = [["1 calendar month"], ["1 month"]]
OPERAND["disclosure.period"] = [["1 calendar quarter"], ["1 quarter"]]

# ---------------------------------------------------------------- small pieces of markup
q = lambda ids, text, tag="span": '<%s data-q="%s">%s</%s>' % (tag, ids, text, tag)                # states the answer to these questions
o = lambda keys, text: '<span data-o="%s">%s</span>' % (keys, text)                              # states a parameter
STATE = {"discharged": ("done", "Done"), "overdue": ("late", "Overdue"), "open": ("next", "Not yet due"), "not yet due": ("next", "Not yet due")}


def tags_for(i):
    """The questions this duty answers, when a display shows it with its due date."""
    t = []
    if i is OLDEST: t.append("q03")
    if i is NEXT: t.append("q05")
    if i is JUNE_REPORT: t.append("q07")
    if i is JAN_FEE: t.append("q08")
    if i is HOSP_2: t.append("q09")
    return " ".join(t)


def figure(name, n, title, sub, body, note):
    return ('<figure class="rs-tm rs-tm-%s" data-display="%s" aria-label="%s">\n<p class="rs-tm-h"><b><i>%d</i>%s</b><span>%s</span></p>\n%s\n<figcaption>%s</figcaption>\n</figure>\n'
            % (name, name, esc(title), n, esc(title), esc(sub), body, note))


# ---------------------------------------------------------------- 1. the words
text = F["text"]["result"] if isinstance(F["text"], dict) else F["text"]
docs = re.split(r"\n(?=# )", text.strip())


def clause(doc, n):
    m = re.search(r'### \d+\. ([^\n]+?) \((UP:[A-Za-z-]+), clause "%s"\)\n\n([^\n]+)' % n, doc)
    return m.group(1), m.group(2), m.group(3)


def mark(sentence, pairs):
    s = esc(sentence)
    for find, wrap in pairs:
        assert s.count(esc(find)) == 1, (find, sentence)
        s = s.replace(esc(find), wrap(esc(find)))
    return s


W = [  # (document, clause, what to mark in its sentence)
    (0, "term", [("1 January 2027, 00:00 UTC", lambda x: o("term.start", x)), ("1 January 2028, 00:00 UTC", lambda x: '<span data-q="q11" data-o="term.end">%s</span>' % x),
                 ("1 year", lambda x: o("term.renewal_period", x)), ("up to 2 times", lambda x: o("term.max_renewals", x)), ("90 days", lambda x: o("term.optout_notice", x))]),
    (0, "reporting", [("1 calendar month", lambda x: o("reporting.period", x)), ("15 days", lambda x: o("reporting.due", x))]),
    (0, "fee", [("1 calendar month", lambda x: o("fee.period", x)), ("30 days", lambda x: o("fee.due", x))]),
    (0, "audit", [("30 days", lambda x: o("audit.response", x))]),
    (0, "exit", [("90 days", lambda x: o("exit.notice", x))]),
    (1, "term", [("5 January 2027, 00:00 UTC", lambda x: o("hosp.start", x))]),
    (1, "disclosure", [("1 calendar quarter", lambda x: o("disclosure.period", x)), ("30 days", lambda x: o("disclosure.due", x)),
                       ("the Aggregator discloses to the Member", lambda x: q("q10", x))]),
    (1, "exit", [("30 days", lambda x: o("hosp.exit.notice", x))]),
]
rows, md, last = [], [], None
for doc, n, pairs in W:
    title, term, sentence = clause(docs[doc], n)
    if doc != last:
        head = "Master agreement" if doc == 0 else "Participation of the Hospital"
        rows.append('<p class="rs-tm-doc-t">%s</p>' % head); md += ["## " + head, ""]; last = doc
    rows.append('<p><b>%s.</b> %s</p>' % (esc(title), mark(sentence, pairs)))
    md += ["**%s** (`%s`). %s" % (title, term, sentence), ""]
D_WORDS = figure("words", 1, "The words", "The text the engine renders from the data", '<div class="rs-tm-doc">%s</div>' % "\n".join(rows),
                 "Eight clauses of two agreements, as <code>render_text</code> gives them. Nothing is dated but the term itself.")
T_WORDS = "# The words\n\nThe clauses that carry time, as the engine renders them. Today is %s.\n\n%s" % (fmt(NOW), "\n".join(md))

# ---------------------------------------------------------------- 2. the rules
par = lambda i, c: F["agreements"][i]["clauses"] and agreement(i)[c]["params"]
t0, r0, f0, a0, x0 = (par(0, c) for c in ("term", "reporting", "fee", "audit", "exit"))
t1, d1, x1 = (par(1, c) for c in ("term", "disclosure", "exit"))
both = lambda roles: " or ".join(ROLE[r] for r in roles)
RULES = [
    ("Master agreement", [
        ("Term", "UP:Renewing-Term", "", "%s to %s" % (o("term.start", fmt(t0["start"])), '<span data-q="q11" data-o="term.end">%s</span>' % fmt(t0["end"])),
         "Renews for %s, %s. To stop a renewal, the %s gives notice at least %s before the term ends." % (o("term.renewal_period", show(t0["renewal_period"])), o("term.max_renewals", "up to %d times" % t0["max_renewals"]), both(t0["optout_roles"]), o("term.optout_notice", show(t0["optout_notice"])))),
        ("Sales report", "UP:Sales-Reporting", "%s to %s" % (ROLE[r0["reporter"]], ROLE[r0["recipient"]]), "Every " + o("reporting.period", show(r0["period"])), "Due %s after the period ends." % o("reporting.due", show(r0["due"]))),
        ("Fee", "UP:Admin-Fee", "%s to %s" % (ROLE[f0["payer"]], ROLE[f0["payee"]]), "Every " + o("fee.period", show(f0["period"])), "Due %s after the period ends." % o("fee.due", show(f0["due"]))),
        ("Audit", "UP:Audit", "%s may ask the %s" % (ROLE[a0["auditor"]], ROLE[a0["auditee"]]), "At most %d in %s" % (a0["max_requests"], show(a0["per"])), "Records within %s of the request." % o("audit.response", show(a0["response"]))),
        ("Ending early", "UP:Termination-Convenience", both(x0["holders"]), "At any time", "Takes effect %s after the notice." % o("exit.notice", show(x0["notice"]))),
    ]),
    ("Participation of the Hospital", [
        ("Term", "UP:Fixed-Term", "", "%s to %s" % (o("hosp.start", fmt(t1["start"])), fmt(t1["end"])), "Does not renew."),
        ("Fee disclosure", "UP:Fee-Disclosure", q("q10", "Aggregator to Member"), "Every " + o("disclosure.period", show(d1["period"])), "Due %s after the period ends." % o("disclosure.due", show(d1["due"]))),
        ("Ending early", "UP:Termination-Convenience", both(x1["holders"]), "At any time", "Takes effect %s after the notice." % o("hosp.exit.notice", show(x1["notice"]))),
    ]),
]
strip = lambda s: re.sub(r"<[^>]+>", "", s)
body, md = [], ["# The rules", "", "Each Term that carries time, with its parameters. Today is %s." % fmt(NOW), ""]
for head, rws in RULES:
    body.append('<tr class="rs-tm-g"><th colspan="4" scope="colgroup">%s</th></tr>' % head)
    md += ["## " + head, "", "| Clause | Who | When | Then |", "|---|---|---|---|"]
    for name, term, who, when, then in rws:
        body.append('<tr><th scope="row">%s<small>%s</small></th><td>%s</td><td>%s</td><td>%s</td></tr>' % (name, term, who, when, then))
        md.append("| %s (`%s`) | %s | %s | %s |" % (name, term, strip(who), strip(when), strip(then)))
    md.append("")
D_RULES = figure("rules", 2, "The rules", "Each Term's parameters, in a table",
                 '<div class="rs-tm-scroll"><table class="rs-tm-t"><thead><tr><th scope="col">Clause</th><th scope="col">Who</th><th scope="col">When</th><th scope="col">Then</th></tr></thead><tbody>%s</tbody></table></div>' % "\n".join(body),
                 "The parameters as the agreement holds them. Shorter than the words, and still not dated.")
T_RULES = "\n".join(md)

# ---------------------------------------------------------------- 3. the line
L0, L1 = t0["start"], LATEST_END
X = lambda t, a=L0, b=L1: 100.0 * days(a, t) / days(a, b)
segs = [(MASTER["window"]["start"], TERM_END, "init")]
prev = TERM_END
for l in LIFE:
    if l["window"]["end"] > prev:
        segs.append((prev, l["window"]["end"], "ren")); prev = l["window"]["end"]
assert prev == LATEST_END and len(segs) == 1 + t0["max_renewals"]
POINTS = [
    (L0, "Start", "The first term begins.", ""),
    (NOW, "Today", q("q01", "In force") + ", in the first term.", "now"),
    (DEADLINE, "Deadline for notice, 00:00 UTC", "A notice of non-renewal after this instant does not stop the first renewal. The last whole day is %s." % eve(DEADLINE), "dl"),
    (TERM_END, "The first term ends", "It renews for %s unless notice was given." % show(t0["renewal_period"]), ""),
] + [(e, "Renewal %d ends" % i, "It renews again unless notice was given." if e != LATEST_END else "No renewal is left. The agreement ends.", "") for i, (s, e, k) in enumerate(segs[1:], 1)]
QT = {DEADLINE: "q13", TERM_END: "q11", LATEST_END: "q12"}
track = "".join('<i class="rs-tm-seg is-%s" style="left:%.2f%%;width:%.2f%%"></i>' % (k, X(s), X(e) - X(s)) for s, e, k in segs)
track += "".join('<i class="rs-tm-pt %s" style="left:%.2f%%"><b>%d</b></i>' % ("is-" + c if c else "", X(t), n) for n, (t, lab, tx, c) in enumerate(POINTS, 1))
legend = "".join('<li><b>%d</b><span %s>%s</span><em>%s</em><small>%s</small></li>' % (n, 'data-q="%s"' % QT[t] if t in QT else "", fmt(t), lab, tx) for n, (t, lab, tx, c) in enumerate(POINTS, 1))
years = "".join('<span style="left:%.2f%%">%s</span>' % (X(s), s[:4]) for s, e, k in segs)
D_LINE = figure("line", 3, "The line", "One track for the life of the agreement",
                '<div class="rs-tm-linebox" role="img" aria-label="A line from %s to %s, in %d parts, with %d numbered points."><div class="rs-tm-track">%s</div><div class="rs-tm-years" aria-hidden="true">%s</div></div>\n<ol class="rs-tm-key">%s</ol>'
                % (fmt(L0), fmt(L1), len(segs), len(POINTS), track, years, legend),
                "The dark part is the term that is signed. The lighter parts are renewals, which happen only if no one gives notice. Each end date is the engine&rsquo;s answer for the day after the one before it.")
T_LINE = "\n".join(["# The line", "", "The life of the master agreement, as numbered points in order. Today is %s." % fmt(NOW), ""] +
                   ["%d. %s: %s. %s" % (n, fmt(t), lab, strip(tx)) for n, (t, lab, tx, c) in enumerate(POINTS, 1)]) + "\n"

# ---------------------------------------------------------------- 4. the lanes
G0, G1 = "2027-01-01T00:00:00Z", "2028-02-01T00:00:00Z"
GX = lambda t: X(t, G0, G1)
LANES = [("Sales reports", "Supplier to Aggregator", 0, "reporting"), ("Fees", "Supplier to Aggregator", 0, "fee"),
         ("Fee disclosure, Hospital", "Aggregator to Member", 1, "disclosure"), ("Fee disclosure, Clinic", "Aggregator to Member", 2, "disclosure")]
ticks = [("%04d-%02d-01T00:00:00Z" % (2027 + (m // 12), m % 12 + 1)) for m in range(13)]
axis = "".join('<span style="left:%.2f%%">%s</span>' % (GX(t), MON[day(t).month - 1][0] if day(t).month != 1 else "J<b>%s</b>" % t[:4]) for t in ticks)
grid = "".join('<i class="rs-tm-gl" style="left:%.2f%%"></i>' % GX(t) for t in ticks)
nowline = '<i class="rs-tm-now" style="left:%.2f%%"></i>' % GX(NOW)


def lane_marks(pos, cl):
    out = []
    its = [i for i in ITEMS if i["chain"] == pos and i["clause"] == cl]
    for k, i in enumerate(its):
        out.append('<i class="rs-tm-per%s" style="left:%.2f%%;width:%.2f%%"></i>' % (" is-alt" if k % 2 else "", GX(i["period"]["start"]), GX(i["period"]["end"]) - GX(i["period"]["start"])))
    for i in its:
        cls, word = STATE[i["status"]]
        label = "%s, due by %s. %s." % (i["name"], due(i["due"]), word)
        tg = " ".join(x for x in (tags_for(i), "q06" if i is MAR_REPORT else "", "q02" if i["status"] == "overdue" else "") if x)
        out.append('<i class="rs-tm-m is-%s" style="left:%.2f%%" title="%s"%s></i>' % (cls, GX(i["due"]), esc(label), ' data-p="%s"' % tg if tg else ""))
    return "".join(out), its


lanes = ['<div class="rs-tm-lane"><p><b>Term</b><span>%s</span></p><div class="rs-tm-tr">%s<i class="rs-tm-bar" style="left:%.2f%%;width:%.2f%%" title="%s" data-p="q01 q11"></i><i class="rs-tm-bar is-ren" style="left:%.2f%%;width:%.2f%%"></i><i class="rs-tm-m is-dl" style="left:%.2f%%" title="%s" data-p="q13"></i>%s</div></div>'
         % ("Master agreement", grid, GX(L0), GX(TERM_END) - GX(L0), esc("The first term, %s to %s. In force on %s." % (fmt(L0), fmt(TERM_END), fmt(NOW))), GX(TERM_END), 100 - GX(TERM_END),
            GX(DEADLINE), esc("Deadline for a notice of non-renewal, %s. The last whole day is %s." % (due(DEADLINE), eve(DEADLINE))), nowline)]
md = ["# The lanes", "", "One table for each duty: the period, the day it is due, and where it stands. Today is %s." % fmt(NOW), "",
      "The first term of the master agreement runs %s to %s. The deadline for a notice of non-renewal is %s. The last whole day is %s." % (fmt(L0), fmt(TERM_END), due(DEADLINE), eve(DEADLINE)), "", EDGE, ""]
for lab, who, pos, cl in LANES:
    marks, its = lane_marks(pos, cl)
    lanes.append('<div class="rs-tm-lane"><p><b>%s</b>%s</p><div class="rs-tm-tr">%s%s%s</div></div>' % (lab, q("q10", who) if cl == "disclosure" and pos == 1 else "<span>%s</span>" % who, grid, marks, nowline))
    md += ["## %s (%s)" % (lab, who), "", "| Period | Due by, 00:00 UTC | Status |", "|---|---|---|"] + ["| %s | %s | %s |" % (period_name(i), fmt(i["due"]), STATE[i["status"]][1]) for i in its] + [""]
D_LANES = figure("lanes", 4, "The lanes", "One lane for each duty, on one calendar",
                 '<div class="rs-tm-lanebox"><div class="rs-tm-lane is-axis" aria-hidden="true"><p></p><div class="rs-tm-ax">%s</div></div>%s</div>\n<p class="rs-tm-leg"><span><i class="rs-tm-m is-done"></i>Done</span><span><i class="rs-tm-m is-late"></i>Overdue</span><span><i class="rs-tm-m is-next"></i>Not yet due</span><span><i class="rs-tm-m is-dl"></i>Deadline for notice</span><span><i class="rs-tm-now"></i>Today, %s</span></p>'
                 % (axis, "\n".join(lanes), fmt(NOW)),
                 "A band is a period. A mark is the day that period&rsquo;s duty is due. %s The fee disclosures count their quarters from the day each participation began, so the two lanes do not line up." % EDGE)
T_LANES = "\n".join(md)

# ---------------------------------------------------------------- 5. the docket
KEY = [(DEADLINE, "Deadline for a notice of non-renewal. The last whole day is %s" % eve(DEADLINE), "Aggregator or Supplier", "q13"), (TERM_END, "The first term ends, or renews for %s" % show(t0["renewal_period"]), "", "q11")]


def docket_row(i, when=None):
    cls, word = STATE[i["status"]]
    extra = money(i.get("amount")) or ("The amount waits on the sales report" if i["duty"] == "pay" and i["status"] != "discharged" else "")
    tg = tags_for(i)
    who = "%s to %s" % (i["from"], i["to"])
    return ('<li class="is-%s"%s><time>%s</time><b>%s</b><span>%s</span><em>%s</em></li>'
            % (cls, ' data-q="%s"' % tg if tg else "", fmt(i["due"]), i["name"], q("q10", who) if i["duty"] == "disclose" and i["chain"] == 1 else who,
               ('<span data-q="q04">%s</span>' % extra) if i is OLDEST else extra),
            "- %s: %s. %s.%s" % (fmt(i["due"]), i["name"], who, " " + extra + "." if extra else ""))


over = [docket_row(i) for i in OVERDUE]
ahead = sorted([(i["due"], 1, docket_row(i)) for i in AHEAD] +
               [(t, 0, ('<li class="is-key" data-q="%s"><time>%s</time><b>%s</b><span>%s</span><em></em></li>' % (tg, fmt(t), lab, who), "- %s: %s.%s" % (fmt(t), lab, " " + who + "." if who else ""))) for t, lab, who, tg in KEY])
D_DOCKET = figure("docket", 5, "The docket", "A dated list, in order, from today",
                  '<p class="rs-tm-sec is-late" data-q="q02"><b>Overdue</b><span>%d</span></p>\n<ol class="rs-tm-dk">%s</ol>\n<p class="rs-tm-sec"><b>To come</b><span>%d</span></p>\n<ol class="rs-tm-dk">%s</ol>'
                  % (len(over), "".join(r[0] for r in over), len(ahead), "".join(r[2][0] for r in ahead)),
                  "Every duty not yet done, with the two dates of the term. What is done has left the list. " + EDGE)
T_DOCKET = "\n".join(["# The docket", "", "Everything not yet done, in date order. Today is %s." % fmt(NOW), "", EDGE, "", "## Overdue (%d)" % len(over), ""] + [r[1] for r in over] +
                     ["", "## To come (%d)" % len(ahead), ""] + [r[2][1] for r in ahead]) + "\n"

# ---------------------------------------------------------------- 6. the calendar
calendar.setfirstweekday(calendar.SUNDAY)
stamp = lambda t: t.replace("-", "").replace(":", "")                 # an instant, as iCalendar writes it
by_day = {}
for i in ITEMS:
    by_day.setdefault(i["due"][:10], []).append(i)
months, ics = [], ["BEGIN:VCALENDAR", "VERSION:2.0", "PRODID:-//Universal Paper Research//Experiment 028//EN", "X-WR-CALNAME:Hypothetical master agreement and participations",
                   "X-WR-CALDESC:%s" % EDGE.replace("due date", "event"), "X-TODAY:%s" % NOW[:10].replace("-", "")]
for m in range(1, 13):
    cells = []
    for wk in calendar.monthcalendar(2027, m):
        for dnum in wk:
            if not dnum:
                cells.append("<i></i>"); continue
            iso = "2027-%02d-%02d" % (m, dnum)
            its, cls, tips, tg = by_day.get(iso, []), [], [], []
            for i in its:
                cls.append("is-" + STATE[i["status"]][0]); tips.append("%s, due by %s. %s." % (i["name"], due(i["due"]), STATE[i["status"]][1]))
                tg += [tags_for(i), "q06" if i is MAR_REPORT else "", "q02" if i["status"] == "overdue" else ""]
            if iso == NOW[:10]: cls.append("is-now"); tips.append("Today. The master agreement is in force."); tg.append("q01")
            if iso == DEADLINE[:10]: cls.append("is-dl"); tips.append("Deadline for a notice of non-renewal, %s. The last whole day is %s." % (due(DEADLINE), eve(DEADLINE))); tg.append("q13")
            letters = "".join(sorted(set(i["kind"] for i in its))) + ("N" if iso == DEADLINE[:10] else "")
            tg = " ".join(x for x in tg if x)
            cells.append('<i class="%s"%s%s>%d%s</i>' % (" ".join(dict.fromkeys(cls)), ' title="%s"' % esc(" ".join(tips)) if tips else "", ' data-p="%s"' % tg if tg else "", dnum, "<b>%s</b>" % letters if letters else ""))
    months.append('<div class="rs-tm-mo"><p>%s</p><div>%s</div></div>' % (MONTH[m - 1], "".join(cells)))
for i in ITEMS:
    ics += ["BEGIN:VEVENT", "UID:%s-%s-%d@example.invalid" % (i["clause"], i["period"]["start"][:10], i["chain"]), "DTSTART:%s" % stamp(i["due"]),
            "SUMMARY:Due by 00:00 UTC: %s" % i["name"], "DESCRIPTION:%s to %s. Period %s to %s. Status on %s: %s.%s" % (i["from"], i["to"], i["period"]["start"][:10], i["period"]["end"][:10], NOW[:10], STATE[i["status"]][1], " Amount " + money(i["amount"]) + "." if money(i.get("amount")) else ""), "END:VEVENT"]
for t, lab, who, tg in KEY:
    ics += ["BEGIN:VEVENT", "UID:key-%s@example.invalid" % t[:10], "DTSTART:%s" % stamp(t), "SUMMARY:%s" % lab, "END:VEVENT"]
ics.append("END:VCALENDAR")
jan = [i for i in ITEMS if i["due"] >= "2028-01-01"]
D_CAL = figure("calendar", 6, "The calendar", "Twelve months, with a letter on each day something is due",
               '<div class="rs-tm-cal">%s</div>\n<p class="rs-tm-leg"><span><b>R</b>Sales report</span><span><b>F</b>Fee</span><span><b>D</b>Fee disclosure</span><span><b>N</b>Deadline for notice</span><span><i class="rs-tm-sw is-done"></i>Done</span><span><i class="rs-tm-sw is-late"></i>Overdue</span><span><i class="rs-tm-sw is-now"></i>Today</span></p>'
               % "".join(months),
               "A letter sits on the day its deadline falls, at 00:00 UTC. The last whole day in time is the day before. The first term ends on %s, the day after this calendar stops. %d more duties fall due in January 2028." % (q("q11", fmt(TERM_END)), len(jan)))
T_CAL = "\r\n".join(ics) + "\r\n"

# ---------------------------------------------------------------- 7. today
ago = lambda t: "%d days ago" % days(t, NOW)
until = lambda t: "in %d days" % days(NOW, t)
nxt_note = money(NEXT.get("amount")) or "the amount waits on the sales report"
rows_over = "".join('<li%s><b>%s</b><span>Was due by %s, %s%s</span></li>' % (' data-q="q03"' if i is OLDEST else "", i["name"], due(i["due"]), ago(i["due"]),
                    (', <span data-q="q04">%s</span>' % money(i["amount"])) if money(i.get("amount")) else "") for i in OVERDUE)
IFS = [("The Supplier gives notice of termination", "The master agreement ends %s. Both participations end with it." % fmt(T_MASTER), "q14"),
       ("The Hospital gives notice", "Its participation ends %s." % fmt(T_HOSP), "q15"),
       ("The Aggregator asks for an audit", "The Supplier makes the records available by %s. A second request on May 30 is refused: the limit is %d in %s." % (fmt(AUDIT_DUE), a0["max_requests"], show(a0["per"])), "q16")]
D_TODAY = figure("today", 7, "The day card", "One day, and what follows from it",
                 ('<div class="rs-tm-day"><p class="rs-tm-date">%s</p><p class="rs-tm-st" data-q="q01"><b>In force</b>Day %d of %d in the first term</p></div>\n'
                  '<div class="rs-tm-cols"><section><h4 data-q="q02">%d overdue</h4><ul>%s</ul></section>\n'
                  '<section><h4>Next</h4><ul><li data-q="q05"><b>%s</b><span>Due by %s, %s, %s</span></li></ul>\n'
                  '<h4>Ahead</h4><ul><li data-q="q13"><b>Deadline for a notice of non-renewal</b><span>%s, %s. The last whole day is %s.</span></li><li data-q="q11"><b>The first term ends, or renews</b><span>%s, %s</span></li></ul></section></div>\n'
                  '<h4 class="rs-tm-ifh">If someone acts today</h4><ul class="rs-tm-if">%s</ul>')
                 % (fmt(NOW), days(L0, NOW) + 1, days(L0, TERM_END), len(OVERDUE), rows_over, NEXT["name"], due(NEXT["due"]), until(NEXT["due"]), nxt_note,
                    due(DEADLINE), until(DEADLINE), eve(DEADLINE), fmt(TERM_END), until(TERM_END),
                    "".join('<li data-q="%s"><b>%s</b><span>%s</span></li>' % (tg, a, b) for a, b, tg in IFS)),
                 "Each line is one answer from the engine for %s. The counts of days are the distance between two of its dates. %s" % (fmt(NOW), EDGE))
T_TODAY = "\n".join(["# The day card", "", "%s. The master agreement is in force. Day %d of %d in the first term." % (fmt(NOW), days(L0, NOW) + 1, days(L0, TERM_END)), "",
                     "## %d overdue" % len(OVERDUE), ""] + ["- %s. Was due by %s, %s.%s" % (i["name"], due(i["due"]), ago(i["due"]), " " + money(i["amount"]) + "." if money(i.get("amount")) else "") for i in OVERDUE] +
                    ["", "## Next", "", "- %s. Due by %s, %s, %s." % (NEXT["name"], due(NEXT["due"]), until(NEXT["due"]), nxt_note), "", "## Ahead", "",
                     "- Deadline for a notice of non-renewal: %s, %s. The last whole day is %s." % (due(DEADLINE), until(DEADLINE), eve(DEADLINE)), "- The first term ends, or renews: %s, %s." % (fmt(TERM_END), until(TERM_END)), "",
                     "## If someone acts today", ""] + ["- %s. %s" % (a, b) for a, b, tg in IFS] + ["", EDGE]) + "\n"

DISPLAYS = [("words", "The words", D_WORDS, T_WORDS, "md"), ("rules", "The rules", D_RULES, T_RULES, "md"), ("line", "The line", D_LINE, T_LINE, "md"), ("lanes", "The lanes", D_LANES, T_LANES, "md"),
            ("docket", "The docket", D_DOCKET, T_DOCKET, "md"), ("calendar", "The calendar", D_CAL, T_CAL, "ics"), ("today", "The day card", D_TODAY, T_TODAY, "md")]


# ---------------------------------------------------------------- the on-page test
class Tagged(HTMLParser):
    """Collects, for every element with data-q, data-p or data-o, the text it shows and the label it carries."""
    def __init__(self):
        super().__init__(); self.stack, self.found, self.text = [], [], []
    def handle_starttag(self, tag, attrs):
        a = dict(attrs); self.stack.append({"a": a, "t": []})
    def handle_endtag(self, tag):
        if not self.stack: return
        e = self.stack.pop(); t = " ".join("".join(e["t"]).split())
        if self.stack: self.stack[-1]["t"].append(" " + t + " ")
        for k in ("data-q", "data-p", "data-o"):
            if k in e["a"]:
                self.found.append((k, e["a"][k].split(), t, e["a"].get("title", "") + " " + e["a"].get("aria-label", "")))
    def handle_data(self, d):
        self.text.append(d)
        if self.stack: self.stack[-1]["t"].append(d)


has = lambda text, ways: any(all(x in text for x in way) for way in ways)
LEVELS = ["printed", "placed", "work out", "absent"]
results = {"what": "For each display and each question: is the engine's answer printed in words, placed (a mark at the right spot, named only in its label), left for the reader to work out from parameters that are printed, or absent.",
           "now": NOW, "displays": [], "questions": [{k: x[k] for k in ("id", "group", "question", "answer")} for x in QUESTIONS]}
for name, title, markup, twin, ext in DISPLAYS:
    p = Tagged(); p.feed(markup.replace("<i></i>", "")); visible = " ".join("".join(p.text).split())
    row = {"name": name, "title": title, "levels": {}, "words": len(re.sub(r"<[^>]+>", " ", markup).split()), "text_twin_characters": len(twin)}
    for x in QUESTIONS:
        said = [t for k, ids, t, lab in p.found if k == "data-q" and x["id"] in ids]
        placed = [lab for k, ids, t, lab in p.found if k == "data-p" and x["id"] in ids]
        ops = {key: any(k == "data-o" and key in ids and has(t, OPERAND[key]) for k, ids, t, lab in p.found) for key in (x["needs"] or [])}
        for t in said:                                             # a tag is a claim: the element must really show the answer
            assert has(t, x["printed"]), (name, x["id"], t, x["printed"])
        if x["id"] == "q02":                                       # a count is placed when every overdue duty has its own mark
            placed = placed if len(placed) == len(OVERDUE) else []
        for lab in placed:
            assert x["id"] in ("q01", "q02", "q06") or has(lab, x["printed"]), (name, x["id"], lab)
        level = "printed" if said else "placed" if placed else "work out" if (x["needs"] is not None and x["needs"] and all(ops.values())) else "absent"
        if level == "absent" and x["needs"] == [] and said: level = "printed"
        row["levels"][x["id"]] = level
        if not said and x["group"] != "now" and x["id"] != "q10":   # nothing untagged may print a dated answer
            assert not has(visible, x["printed"][:2]), (name, x["id"], "printed but not tagged")
    row["count"] = {l: sum(1 for v in row["levels"].values() if v == l) for l in LEVELS}
    results["displays"].append(row)
    write(markup, "displays", name + ".html"); write(twin, "agents", "%s.%s" % (name, ext))

# the best pair and the best three, by answers printed
names = [d["name"] for d in results["displays"]]
lev = {d["name"]: d["levels"] for d in results["displays"]}
cover = lambda group: sum(1 for x in QUESTIONS if any(lev[n][x["id"]] == "printed" for n in group))
pairs = sorted(((cover((a, b)), a, b) for i, a in enumerate(names) for b in names[i + 1:]), reverse=True)
threes = sorted(((cover((a, b, c)), a, b, c) for i, a in enumerate(names) for j, b in enumerate(names[i + 1:], i + 1) for c in names[j + 1:]), reverse=True)
results["best_pair"] = {"displays": list(pairs[0][1:]), "printed": pairs[0][0], "of": len(QUESTIONS), "ties": [list(p[1:]) for p in pairs[1:] if p[0] == pairs[0][0]]}
results["best_three"] = {"displays": list(threes[0][1:]), "printed": threes[0][0], "of": len(QUESTIONS), "ties": [list(p[1:]) for p in threes[1:] if p[0] == threes[0][0]]}
results["state_fingerprints"] = {c["label"]: c["state_fingerprint"] for c in F["chains"]}
results["engine"] = {"endpoint": F["engine"], "bundle": F["bundle"], "spec": F["spec"], "calls": len(F["calls"]),
                     "note": "The hosted engine is a convenience, not the source. A local engine given the same bundle, Events and times must give the same answers and the same state fingerprints. That was not done here."}

# ---------------------------------------------------------------- the two raw forms, and the papers for the agents
clauses_json = {"today": NOW, "agreements": [{"label": a["label"], "parties": a["parties"], "clauses": [c for c in a["clauses"] if c["term"] not in ("UP:Tiers", "UP:Governing-Law")]} for a in F["agreements"]]}
state_json = {"at": NOW, "chains": [{k: c[k] for k in ("label", "status", "window", "state_fingerprint", "obligations")} for c in F["chains"]]}
write("The agreements as data: each clause, its Term and its parameters. Today is %s.\n\n```json\n%s\n```\n" % (fmt(NOW), json.dumps(clauses_json, indent=1)), "agents", "data.md")
write("The engine's state for %s (`derive_state`): status, term, and every duty whose period has ended.\n\n```json\n%s\n```\n" % (fmt(NOW), json.dumps(state_json, indent=1)), "agents", "state.md")
write("\n".join(["# Questions", "", "Answer from the text you were given and nothing else. Today is %s." % fmt(NOW),
                 "If the text does not let you answer, say \"not stated\". Do not guess.", "Give each date as a full date, for example \"March 9, 2027\".", ""] +
                ["%s. %s" % (x["id"], x["question"]) for x in QUESTIONS]) + "\n", "agents", "questions.md")
write(json.dumps({x["id"]: {"answer": x["answer"], "accept": x["printed"]} for x in QUESTIONS}, indent=1) + "\n", "agents", "key.json")
results["agent_forms"] = [{"name": n, "file": "agents/%s.%s" % (n, e), "characters": len(tw)} for n, _, _, tw, e in DISPLAYS] + \
                         [{"name": n, "file": "agents/%s.md" % n, "characters": os.path.getsize(os.path.join(HERE, "agents", n + ".md"))} for n in ("data", "state")]
write(json.dumps(results, indent=1, ensure_ascii=False) + "\n", "results.json")

w = max(len(d["title"]) for d in results["displays"])
print("%-*s  %s" % (w, "", "  ".join(x["id"][1:] for x in QUESTIONS)))
for d in results["displays"]:
    print("%-*s  %s   printed %2d  placed %2d  work out %2d  absent %2d  words %d" % (w, d["title"], "  ".join({"printed": "P ", "placed": "p ", "work out": "w ", "absent": ". "}[d["levels"][x["id"]]] for x in QUESTIONS),
          d["count"]["printed"], d["count"]["placed"], d["count"]["work out"], d["count"]["absent"], d["words"]))
print("best pair:", results["best_pair"], "\nbest three:", results["best_three"])
