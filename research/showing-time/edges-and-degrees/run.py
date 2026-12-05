"""Research Question 028, second test: the edges of a deadline, and a timeline in degrees.

Run:  python3 -I run.py
Reads facts.json (the engine's answers, from facts.py). Uses no network.

It turns the engine's instants into degrees between 0 and 1, checks every degree against the engine, and draws four figures.
The script adds layout, the names of the months, and arithmetic on the engine's instants. It decides no status and no deadline.

It writes:
  figures/<name>.html    the four figures
  results.json           every check and every number on the page
"""
import datetime as dt, html, json, os

HERE = os.path.dirname(os.path.abspath(__file__))
F = json.load(open(os.path.join(HERE, "facts.json")))
esc = lambda s: html.escape(str(s), quote=True)
DAY, HOUR = 86400, 3600
T = lambda s: int(dt.datetime.strptime(s, "%Y-%m-%dT%H:%M:%SZ").replace(tzinfo=dt.timezone.utc).timestamp())
U = lambda t: dt.datetime.fromtimestamp(t, dt.timezone.utc)
ISO = lambda t: U(t).strftime("%Y-%m-%dT%H:%M:%SZ")
MON = ["Jan", "Feb", "Mar", "Apr", "May", "Jun", "Jul", "Aug", "Sep", "Oct", "Nov", "Dec"]
MONTH = ["January", "February", "March", "April", "May", "June", "July", "August", "September", "October", "November", "December"]
day = lambda t: "%s %d, %d" % (MON[U(t).month - 1], U(t).day, U(t).year)             # Oct 3, 2027
short = lambda t: "%s %d" % (MON[U(t).month - 1], U(t).day)                             # Oct 3
inst = lambda t: "%s, %02d:%02d UTC" % (day(t), U(t).hour, U(t).minute)                 # Oct 3, 2027, 00:00 UTC
two = lambda x: "%.2f" % x
NOW = T(F["now"])


def write(text, *p):
    os.makedirs(os.path.dirname(os.path.join(HERE, *p)), exist_ok=True)
    open(os.path.join(HERE, *p), "w").write(text)


# ---------------------------------------------------------------- what the engine said
WHO = {0: "Supplier to Aggregator", 1: "Aggregator to Member", 2: "Aggregator to Member"}
MEMBER = {1: "Hospital", 2: "Clinic"}
PERIOD = {}                                                        # the Period each Term gives its duty to be done in
for a in F["agreements"]:
    for c in a["clauses"]:
        if isinstance(c["params"].get("due"), dict):
            assert c["params"]["due"]["unit"] == "day"
            PERIOD[(a["position"], c["n"])] = (c["params"]["due"]["count"], c["term"])
term_clause = [c for c in F["agreements"][0]["clauses"] if c["n"] == "term"][0]
LEAD_DAYS = term_clause["params"]["optout_notice"]["count"]
assert term_clause["params"]["optout_notice"]["unit"] == "day" and term_clause["term"] == "UP:Renewing-Term"


def name(chain, clause, s, e):
    if clause == "reporting":
        return "Sales report for %s %d" % (MONTH[U(s).month - 1], U(s).year)
    if clause == "fee":
        return "Fee for %s %d" % (MONTH[U(s).month - 1], U(s).year)
    return "Fee disclosure to the %s for %s to %s" % (MEMBER[chain], short(s), short(e))


DUTIES = []
for c in F["schedule"]["chains"]:
    for o in c["obligations"]:
        s, e, d = T(o["period"]["start"]), T(o["period"]["end"]), T(o["due"])
        DUTIES.append({"key": "%d.%s.%s" % (c["position"], o["clause"], o["period"]["start"][:10]), "chain": c["position"], "clause": o["clause"],
                       "S": s, "E": e, "D": d, "W": d - e, "name": name(c["position"], o["clause"], s, e), "who": WHO[c["position"]],
                       "term": PERIOD[(c["position"], o["clause"])][1], "window_days": PERIOD[(c["position"], o["clause"])][0]})
DUTIES.sort(key=lambda d: (d["D"], d["chain"], d["clause"]))
BYKEY = {d["key"]: d for d in DUTIES}
last = F["days"][-1]
for c in last["chains"]:                                           # when each duty was done, as the engine reports it
    for o in c["obligations"]:
        k = "%d.%s.%s" % (c["position"], o["clause"], o["period"]["start"][:10])
        if o["status"] == "discharged":
            BYKEY[k]["done"] = T(o["discharged_at"])
            BYKEY[k]["done_late"] = o["late"]
win = [x for x in F["days"] if x["asked_at"] == F["now"]][0]["chains"][0]["window"]
TERM_S, TERM_E = T(win["start"]), T(win["end"])
LEAD = LEAD_DAYS * DAY
N = TERM_E - LEAD                                                  # the last instant for a notice of non-renewal: the Term's own arithmetic
NOTICE = {"key": "0.term.optout", "name": "Notice to stop the first renewal", "who": "Aggregator or Supplier", "D": N, "E": N - LEAD, "W": LEAD,
          "term": "UP:Renewing-Term", "window_days": LEAD_DAYS}


# ---------------------------------------------------------------- the degrees
def degree(d, t):
    """Where a duty stands at instant t, and its degree. The edge is the engine's: a duty is overdue from its due instant on."""
    if d.get("done") is not None and d["done"] <= t:
        return "done", 0.0
    if t < d["E"]:
        return "not yet", 0.0
    if t < d["D"]:
        return "open", (t - d["E"]) / d["W"]                       # used: the share of the Term's own window that is gone
    return "late", min(1.0, (t - d["D"]) / d["W"])                 # over: how late, in windows, capped at one


def notice_degree(t):
    if t > N:
        return "closed", 0.0
    if t < N - LEAD:
        return "not yet", 0.0
    return "open", (t - (N - LEAD)) / LEAD


def share(x, local_date, offset_hours, inclusive=True):
    """The share of one local calendar day that lies at or before the instant x. local_date is midnight UTC of that date."""
    start = local_date - offset_hours * HOUR
    return max(0, min(DAY, x - start)) / DAY


# ---------------------------------------------------------------- check 1: every degree against the engine's status
ENGINE_WORD = {"open": "open", "overdue": "late", "discharged": "done"}
cells = mismatches = 0
for snap in F["days"]:
    t = T(snap["asked_at"])
    seen = {}
    for c in snap["chains"]:
        for o in c["obligations"]:
            seen["%d.%s.%s" % (c["position"], o["clause"], o["period"]["start"][:10])] = ENGINE_WORD[o["status"]]
    for d in DUTIES:
        cells += 1
        kind, g = degree(d, t)
        want = seen.get(d["key"], "not yet")
        ok = kind == want and (0 <= g < 1 if kind == "open" else 0 <= g <= 1)
        mismatches += 0 if ok else 1
assert cells == len(F["days"]) * len(DUTIES) and mismatches == 0, (cells, mismatches)

# ---------------------------------------------------------------- check 2: every window is the Term's own Period
windows_ok = sum(1 for d in DUTIES if d["W"] == d["window_days"] * DAY)
assert windows_ok == len(DUTIES)

# ---------------------------------------------------------------- check 3: the edges, probed one second apart
edge = []
for p in F["notice_edge"]:
    t = T(p["notice_at"])
    stops = p["status_after"] == "expired"
    edge.append({"kind": "notice", "at": p["notice_at"], "engine": "in time" if stops else "too late", "rule": "in time" if t <= N else "too late"})
for p in F["due_edge_clock"]:
    t, due = T(p["asked_at"]), T(p["duty"]["due"])
    edge.append({"kind": "status by the clock", "at": p["asked_at"], "engine": p["duty"]["status"], "rule": "overdue" if t >= due else "open"})
for p in F["due_edge_act"]:
    t, due = T(p["filed_at"]), T(p["duty"]["due"])
    edge.append({"kind": "a report filed", "at": p["filed_at"], "engine": "late" if p["duty"]["late"] else "in time", "rule": "late" if t > due else "in time"})
assert all(e["engine"] == e["rule"] for e in edge), [e for e in edge if e["engine"] != e["rule"]]
# The one instant where the two edges part: at the due instant itself the status is already overdue, and an act is still in time.
at_due_status = [p for p in F["due_edge_clock"] if p["asked_at"] == p["duty"]["due"]][0]["duty"]["status"]
at_due_act = [p for p in F["due_edge_act"] if p["filed_at"] == p["duty"]["due"]][0]["duty"]["late"]
assert at_due_status == "overdue" and at_due_act is False

# ---------------------------------------------------------------- check 4: where the deadlines fall in the day
DEADLINES = [(d["name"], d["D"]) for d in DUTIES] + [(NOTICE["name"], N)]
at_midnight = sum(1 for _, x in DEADLINES if x % DAY == 0)
assert at_midnight == len(DEADLINES)
ZONES = [(-10, "UTC-10", "Honolulu"), (-7, "UTC-7", "Los Angeles"), (-5, "UTC-5", "Chicago"), (-4, "UTC-4", "New York"),
         (0, "UTC", ""), (2, "UTC+2", "Berlin"), (9, "UTC+9", "Tokyo")]                # each city's offset on October 2 and 3, 2027
ALL = list(range(-12, 15))                                                              # every whole-hour offset in use
ND = N - N % DAY                                                                        # midnight UTC of the date the deadline falls on
zone_rows = [{"offset": o, "label": lab, "city": city, "day_before": share(N, ND - DAY, o), "printed_day": share(N, ND, o)} for o, lab, city in ZONES]
spread = [{"day": short(ND + k * DAY), "everywhere": min(share(N, ND + k * DAY, o) for o in ALL), "somewhere": max(share(N, ND + k * DAY, o) for o in ALL)} for k in (-2, -1, 0, 1)]
whole = sum(1 for z in zone_rows if z["printed_day"] == 1.0)
partly = sum(1 for z in zone_rows if 0 < z["printed_day"] < 1)
none = sum(1 for z in zone_rows if z["printed_day"] == 0)
assert whole == 0

# ---------------------------------------------------------------- the two orders: by date, and by degree
order_rows, same_first, pairs, flipped = [], 0, 0, 0
for snap in F["days"]:
    t = T(snap["asked_at"])
    items = []
    for d in DUTIES:
        kind, g = degree(d, t)
        if kind in ("open", "late"):
            items.append({"name": d["name"], "deadline": d["D"], "late": kind == "late", "degree": g})
    kind, g = notice_degree(t)
    if kind == "open":
        items.append({"name": NOTICE["name"], "deadline": N, "late": False, "degree": g})
    by_date = sorted(items, key=lambda i: (i["deadline"], i["name"]))
    by_deg = sorted(items, key=lambda i: (not i["late"], -i["degree"], i["deadline"], i["name"]))
    pos = {i["name"]: k for k, i in enumerate(by_deg)}
    swaps = [(by_date[a], by_date[b]) for a in range(len(by_date)) for b in range(a + 1, len(by_date)) if pos[by_date[a]["name"]] > pos[by_date[b]["name"]]]
    fl = len(swaps)
    n = len(items)
    pairs += n * (n - 1) // 2
    flipped += fl
    same = (not items) or by_date[0]["name"] == by_deg[0]["name"]
    same_first += 1 if same else 0
    order_rows.append({"day": day(t), "items": n, "late": sum(1 for i in items if i["late"]),
                       "first_by_date": by_date[0]["name"] if items else "", "first_by_degree": by_deg[0]["name"] if items else "",
                       "first_degree": by_deg[0]["degree"] if items else None, "same_first": same, "pairs_flipped": fl,
                       "flipped": [{"earlier_date": x["name"], "its_degree": round(x["degree"], 4), "later_date": y["name"], "its_degree_": round(y["degree"], 4)} for x, y in swaps]})

# ---------------------------------------------------------------- the day in hand
TODAY = []
for d in DUTIES:
    kind, g = degree(d, NOW)
    if kind in ("open", "late"):
        TODAY.append(dict(d, kind=kind, degree=g))
TODAY.sort(key=lambda i: (i["kind"] != "late", -i["degree"], i["D"]))
state_now = [x for x in F["days"] if x["asked_at"] == F["now"]][0]["chains"]


# ================================================================ the figures
def figure(cls, n, title, sub, body, note):
    return ('<figure class="rs-fz rs-fz-%s" data-figure="%s">\n<div class="rs-fz-h"><b><i>%s</i>%s</b><span>%s</span></div>\n%s\n<figcaption>%s</figcaption>\n</figure>\n'
            % (cls, cls, n, title, sub, body, note))


# ---- 1. the edge: the engine's instant, and the calendar days around it
A, B = T("2027-10-01T12:00:00Z"), T("2027-10-04T12:00:00Z")
X = lambda t: 100.0 * (t - A) / (B - A)
grid = "".join('<i class="rs-fz-gl" style="left:%.3f%%"></i>' % X(ND + k * DAY) for k in (-1, 0, 1))
axis = "".join('<span style="left:%.3f%%">%s<b>00:00 UTC</b></span>' % (X(ND + k * DAY), short(ND + k * DAY)) for k in (-1, 0, 1))
probes = "".join('<i class="rs-fz-p %s" style="left:%.3f%%%s" title="%s"></i>' % (
    "is-in" if e["engine"] == "in time" else "is-out", X(T(e["at"])), ";--n:%d" % (T(e["at"]) - N) if abs(T(e["at"]) - N) == 1 else "",
    esc("A notice at %s: %s." % (e["at"], "the agreement ends " + day(TERM_E) if e["engine"] == "in time" else "too late, the agreement renews")))
    for e in edge if e["kind"] == "notice")
rows = ['<div class="rs-fz-row is-engine"><p><b>The engine</b><span>11 notices tried</span></p><div class="rs-fz-tr">%s<i class="rs-fz-zone is-in" style="left:0;width:%.3f%%"></i>'
        '<i class="rs-fz-zone is-out" style="left:%.3f%%;right:0"></i>%s<em style="left:%.3f%%">%s</em></div></div>' % (grid, X(N), X(N), probes, X(N), ISO(N))]
for o, lab, city in ZONES:
    boxes = []
    for k in (-2, -1, 0, 1, 2):
        d0 = ND + k * DAY
        s0 = d0 - o * HOUR
        sh = share(N, d0, o)
        inside = s0 >= A and s0 + DAY <= B
        boxes.append('<i class="rs-fz-d%s" style="left:%.3f%%;width:%.3f%%" title="%s"><u style="width:%.2f%%"></u>%s</i>' % (
            "" if inside else " is-cut", X(s0), X(s0 + DAY) - X(s0),
            esc("%s in %s: %s of the day is in time." % (short(d0), lab.replace("-", "−"), two(sh))), 100 * sh,
            "<b>%s</b><s>%s</s>" % (short(d0), two(sh)) if inside else ""))
    rows.append('<div class="rs-fz-row"><p><b>%s</b><span>%s</span></p><div class="rs-fz-tr">%s%s</div></div>' % (lab.replace("-", "&minus;"), city, grid, "".join(boxes)))
FIG_EDGE = figure("edge", 1, "The edge of a deadline", "One instant, and the days around it",
                  '<div class="rs-fz-edgebox"><div class="rs-fz-row is-axis" aria-hidden="true"><p></p><div class="rs-fz-ax">%s</div></div>%s</div>\n'
                  '<p class="rs-fz-leg"><span><i class="rs-fz-p is-in"></i>Notice in time</span><span><i class="rs-fz-p is-out"></i>Notice too late</span>'
                  '<span><i class="rs-fz-sw is-in"></i>Part of a day that is in time</span><span><i class="rs-fz-sw is-out"></i>Part that is too late</span></p>' % (axis, "\n".join(rows)),
                  "The top row is the engine: eleven notices of non-renewal, tried six hours apart and one second apart at the edge. Each box below is one calendar day as a reader in that place lives it. "
                  "The number is the share of that day on which a notice is still in time. Offsets are the ones in force on these days in October 2027.")

# ---- 2. the curves: one duty and one notice
def curve(title, sub, a, b, spans, marks, ticks):
    x = lambda t: 100.0 * (t - a) / (b - a)
    out = ['<div class="rs-fz-cv"><p><b>%s</b><span>%s</span></p><div class="rs-fz-plot">' % (title, sub)]
    for cls, s, e, poly in spans:
        out.append('<i class="rs-fz-s %s" style="left:%.3f%%;width:%.3f%%%s"></i>' % (cls, x(s), x(e) - x(s), ";clip-path:polygon(%s)" % poly if poly else ""))
    for t, text, cls in marks:
        out.append('<em class="%s" style="left:%.3f%%">%s</em>' % (cls, x(t), text))
    out.append('<u>1</u><u class="is-zero">0</u></div><div class="rs-fz-cx">%s</div></div>' % "".join('<span style="left:%.3f%%">%s</span>' % (x(t), short(t)) for t in ticks))
    return "".join(out)


fee = BYKEY["0.fee.2027-04-01"]
UP_, FULL = "0 100%, 100% 0, 100% 100%", ""
c1 = curve("A duty: the fee for April", "%s, due within %d days after the period ends" % (fee["term"], fee["window_days"]), fee["S"], fee["D"] + fee["W"] + 5 * DAY,
           [("is-period", fee["S"], fee["E"], FULL), ("is-used", fee["E"], fee["D"], UP_), ("is-over", fee["D"], fee["D"] + fee["W"], UP_), ("is-over", fee["D"] + fee["W"], fee["D"] + fee["W"] + 5 * DAY, FULL)],
           [(fee["S"] + (fee["E"] - fee["S"]) // 2, "the period", "is-mid"), (fee["E"] + fee["W"] // 2, "used", "is-mid is-low"), (fee["D"], "due", "is-line"), (fee["D"] + fee["W"] // 2, "over", "is-mid is-low")],
           [fee["S"], fee["E"], fee["D"], fee["D"] + fee["W"]])
c2 = curve("A notice: stopping the first renewal", "UP:Renewing-Term, notice at least %d days before the term ends" % LEAD_DAYS, N - LEAD - 34 * DAY, TERM_E,
           [("is-used", N - LEAD, N, UP_), ("is-closed", N, TERM_E, FULL)],
           [(N - LEAD // 2, "used", "is-mid is-low"), (N, "last instant", "is-line"), (N + (TERM_E - N) // 2, "too late to stop it", "is-mid")],
           [N - LEAD, N, TERM_E])
FIG_CURVES = figure("curves", 2, "Two degrees", "Each ramp is as long as the Term&rsquo;s own period",
                    '<div class="rs-fz-cvs">%s%s</div>' % (c1, c2),
                    "Used is the share of the window that is gone: 0 when the window opens, 1 at the last instant. Over is how late a duty is, counted in windows and capped at 1. "
                    "The window of the fee is the %d days the Term gives. The window of the notice is the %d days before its last instant, the same length the Term names." % (fee["window_days"], LEAD_DAYS))

# ---- 3. the timeline in degrees
L0, L1 = T("2027-01-01T00:00:00Z"), T("2028-02-01T00:00:00Z")
GX = lambda t: 100.0 * (t - L0) / (L1 - L0)
ticks = [T("%04d-%02d-01T00:00:00Z" % (2027 + m // 12, m % 12 + 1)) for m in range(14)]
taxis = "".join('<span style="left:%.2f%%">%s</span>' % (GX(t), MON[U(t).month - 1][0] if U(t).month != 1 else "J<b>%d</b>" % U(t).year) for t in ticks[:13])
tgrid = "".join('<i class="rs-fz-gl" style="left:%.2f%%"></i>' % GX(t) for t in ticks)
nowline = '<i class="rs-fz-now" style="left:%.2f%%"></i>' % GX(NOW)


def wedges(chain, clause):
    out = []
    for d in DUTIES:
        if d["chain"] != chain or d["clause"] != clause:
            continue
        kind, g = degree(d, NOW)
        tri = lambda cls, s, e, h, tip: out.append('<i class="rs-fz-w %s" style="left:%.2f%%;width:%.2f%%;clip-path:polygon(0 100%%, 100%% %.1f%%, 100%% 100%%)" title="%s"></i>' % (cls, GX(s), GX(e) - GX(s), 100 - 100 * h, esc(tip)))
        if kind == "done":
            used = (d["done"] - d["E"]) / d["W"]
            tri("is-done", d["E"], d["done"], used, "%s. Done %s, with %s of its window used." % (d["name"], day(d["done"]), two(used)))
        elif kind == "not yet":
            tri("is-ahead", d["E"], d["D"], 1, "%s. Its window opens %s and closes %s." % (d["name"], day(d["E"]), inst(d["D"])))
        elif kind == "open":
            tri("is-ahead", d["E"], d["D"], 1, "%s. In time until %s." % (d["name"], inst(d["D"])))
            tri("is-used", d["E"], NOW, g, "%s. Open. %s of its window used. In time until %s." % (d["name"], two(g), inst(d["D"])))
        else:
            tri("is-used", d["E"], d["D"], 1, "%s. Its window closed %s." % (d["name"], inst(d["D"])))
            out.append('<i class="rs-fz-late" style="left:%.2f%%;width:%.2f%%" title="%s"></i>' % (GX(d["D"]), GX(NOW) - GX(d["D"]), esc("%s. Late since %s. Over: %s." % (d["name"], inst(d["D"]), two(g)))))
    return "".join(out)


term_lane = ('<i class="rs-fz-bar" style="left:%.2f%%;width:%.2f%%" title="%s"></i><i class="rs-fz-w is-ahead" style="left:%.2f%%;width:%.2f%%;clip-path:polygon(0 100%%, 100%% 0, 100%% 100%%)" title="%s"></i>'
             '<i class="rs-fz-closed" style="left:%.2f%%;width:%.2f%%" title="%s"></i>'
             % (GX(TERM_S), GX(TERM_E) - GX(TERM_S), esc("The first term, %s to %s." % (day(TERM_S), inst(TERM_E))),
                GX(N - LEAD), GX(N) - GX(N - LEAD), esc("The %d days before the last instant for a notice of non-renewal, %s." % (LEAD_DAYS, inst(N))),
                GX(N), GX(TERM_E) - GX(N), esc("After %s a notice no longer stops the first renewal." % inst(N))))
LANES = [("Term", "Master agreement", term_lane), ("Sales reports", WHO[0], wedges(0, "reporting")), ("Fees", WHO[0], wedges(0, "fee")),
         ("Fee disclosure, Hospital", WHO[1], wedges(1, "disclosure")), ("Fee disclosure, Clinic", WHO[2], wedges(2, "disclosure"))]
FIG_LANES = figure("lanes", 3, "The timeline in degrees", "Every duty as a ramp, on one calendar",
                   '<div class="rs-fz-lanebox"><div class="rs-fz-lane is-axis" aria-hidden="true"><p></p><div class="rs-fz-tax">%s</div></div>%s</div>\n'
                   '<p class="rs-fz-leg"><span><i class="rs-fz-sw is-used"></i>Window used so far</span><span><i class="rs-fz-sw is-ahead"></i>Window still ahead</span><span><i class="rs-fz-sw is-done"></i>Done, and how much was used</span>'
                   '<span><i class="rs-fz-sw is-late"></i>Late</span><span><i class="rs-fz-sw is-closed"></i>Too late to stop the renewal</span><span><i class="rs-fz-now"></i>%s</span></p>'
                   % (taxis, "\n".join('<div class="rs-fz-lane"><p><b>%s</b><span>%s</span></p><div class="rs-fz-tr">%s%s%s</div></div>' % (a, b, tgrid, w, nowline) for a, b, w in LANES), day(NOW)),
                   "Each ramp starts when a period ends and reaches the top at the last instant the engine counts as in time. Its length is the Term&rsquo;s own period, so a report&rsquo;s ramp is half as long as a fee&rsquo;s. "
                   "A pale ramp is a window that has not closed. A gray one was done, and stops where it was done. Hold the pointer on a ramp to read its dates.")

# ---- 4. the day in degrees
rows = []
for i in TODAY:
    late = i["kind"] == "late"
    words = ("Late since %s. %d days over a window of %d." % (inst(i["D"]), (NOW - i["D"]) // DAY, i["window_days"]) if late
             else "In time until %s. %d of %d days used." % (inst(i["D"]), (NOW - i["E"]) // DAY, i["window_days"]))
    rows.append('<li class="%s"><p><b>%s</b><span>%s</span></p><div class="rs-fz-meter" role="img" aria-label="%s %s"><u style="width:%.1f%%"></u></div><strong>%s</strong><em>%s</em><small>%s</small></li>'
                % ("is-late" if late else "is-open", i["name"], i["who"], "over" if late else "used", two(i["degree"]), 100 * i["degree"], two(i["degree"]), "over" if late else "used", words))
FIG_DAY = figure("day", 4, "One day in degrees", day(NOW),
                 '<ol class="rs-fz-list">%s</ol>' % "".join(rows),
                 "Late items first, the most over first. Then open items, the most used first. The notice of non-renewal is not on the list yet: its window opens %s." % day(N - LEAD))

for nm, fig in (("edge", FIG_EDGE), ("curves", FIG_CURVES), ("lanes", FIG_LANES), ("day", FIG_DAY)):
    write(fig, "figures", nm + ".html")

# ================================================================ results
results = {
    "bundle": F["bundle"], "spec": F["spec"], "now": F["now"],
    "engine": "The hosted engine gave every instant and every status. It is a convenience, not the source. A local engine given the same bundle, Events and times must give the same answers and the same state fingerprints.",
    "state_fingerprints": [{"label": F["labels"][c["position"]], "at": F["now"], "state_fingerprint": c["state_fingerprint"]} for c in state_now],
    "degrees": {"used": "For an open duty: (t - period end) / window. 0 when the window opens, below 1 until the due instant.",
                "over": "For a late duty: (t - due) / window, capped at 1.",
                "day": "For a calendar day in a place: the share of that local day that lies at or before the last instant in time.",
                "and": "min", "or": "max", "not": "1 - x"},
    "checks": {
        "status": {"probe_days": len(F["days"]), "duties": len(DUTIES), "cells": cells, "mismatches": mismatches},
        "windows": {"duties": len(DUTIES), "equal_to_the_terms_period": windows_ok, "notice_lead_days": LEAD_DAYS, "last_instant_for_notice": ISO(N)},
        "edges": {"probes": len(edge), "agree": sum(1 for e in edge if e["engine"] == e["rule"]), "rows": edge,
                  "at_the_due_instant": {"status_by_the_clock": at_due_status, "a_report_filed_then_is_late": at_due_act}},
        "deadlines": {"count": len(DEADLINES), "at_midnight_utc": at_midnight},
    },
    "notice_days": {"instant": ISO(N), "printed_date": day(N), "zones": zone_rows, "whole": whole, "partly": partly, "none": none, "spread": spread},
    "orders": {"days": len(order_rows), "same_first": same_first, "pairs": pairs, "pairs_flipped": flipped, "rows": order_rows},
    "today": [{"name": i["name"], "who": i["who"], "kind": i["kind"], "degree": round(i["degree"], 4), "window_days": i["window_days"], "term": i["term"],
               "last_instant_in_time": ISO(i["D"])} for i in TODAY],
    "duties": [{"name": d["name"], "term": d["term"], "window_days": d["window_days"], "period_end": ISO(d["E"]), "last_instant_in_time": ISO(d["D"]),
                "last_whole_utc_day_in_time": day(d["D"] - DAY), **({"done": ISO(d["done"])} if "done" in d else {})} for d in DUTIES],
}
write(json.dumps(results, indent=1, ensure_ascii=False) + "\n", "results.json")

print("status cells %d, mismatches %d; windows %d of %d; edge probes %d agree %d; deadlines at 00:00 UTC %d of %d"
      % (cells, mismatches, windows_ok, len(DUTIES), len(edge), results["checks"]["edges"]["agree"], at_midnight, len(DEADLINES)))
print("notice: %s  printed date whole %d, partly %d, none %d of %d zones" % (ISO(N), whole, partly, none, len(zone_rows)))
for z in zone_rows:
    print("  %-7s %-12s day before %.2f   printed day %.2f" % (z["label"], z["city"], z["day_before"], z["printed_day"]))
for s in spread:
    print("  %-6s everywhere %.2f  somewhere %.2f" % (s["day"], s["everywhere"], s["somewhere"]))
print("orders: same first %d of %d days; pairs flipped %d of %d" % (same_first, len(order_rows), flipped, pairs))
for r in order_rows:
    print("  %-13s items %2d late %2d  %s%s" % (r["day"], r["items"], r["late"], r["first_by_date"], "" if r["same_first"] else "  | by degree: " + r["first_by_degree"]))
for i in TODAY:
    print("  today: %-52s %-5s %.2f" % (i["name"], i["kind"], i["degree"]))
