"""The /research/ index page: hero, Start here, Evidence by subject, the library and the reference sections.

Ported from Uppercentile's research-index-ideas package (source/build.py, December 6, 2026). It reads only what the
entries already put on record: the index (research.Research.index_json), each entry's entry.json record, the section
headings in the site's search index, and each entry's optional `brief`. Nothing on the page is written by hand for an entry.

The styles are theme/research/research-index.css (every class starts with rx-), the script theme/research/research-index.js,
which reads window.RX_DATA (written here as data_js).
"""
from __future__ import annotations

import collections
import html
import json
import re

MONTH = "Jan Feb Mar Apr May Jun Jul Aug Sep Oct Nov Dec".split()
WORD = "Zero One Two Three Four Five Six Seven Eight Nine Ten Eleven Twelve".split()
ORDER = ("held", "held_in_part", "did_not_hold", "inconclusive")
ARROW = '<svg class="ico" aria-hidden="true"><use href="#i-arrow"/></svg>'
START_N = 1  # the note the page starts from: where the research began
BRIEF_MAX = 140


def esc(s):
    return html.escape(str(s), quote=True)


def no(n):
    return "%03d" % n


def day(d):
    y, m, dd = d.split("-")
    return "%s %d, %s" % (MONTH[int(m) - 1], int(dd), y)


def plural(n, one, many=None):
    return "%d %s" % (n, one if n == 1 else (many or one + "s"))


def word(n):
    return WORD[n] if n < len(WORD) else str(n)


def sentences(s, n):
    return " ".join(re.split(r"(?<=[.!?])\s+", s.strip())[:n])


def tick(s):  # `code` in an entry's text becomes <code>
    return re.sub(r"`([^`]+)`", r"<code>\1</code>", esc(s))


def first_sentence(s):
    return re.split(r"(?<=[.!?])\s+", s.strip())[0]


def brief_of(e):
    """The line under a title in lists: the entry's own brief, else the first sentence of its summary."""
    b = e.get("brief") or first_sentence(e["summary"])
    if e.get("brief") and len(b) > BRIEF_MAX:
        raise SystemExit(f"research entry {e['number']}: brief is {len(b)} characters, over {BRIEF_MAX}")
    return b


def outcome_mark(e, outcomes):  # an experiment's result as a square: full is held, half is held in part, hollow is did not hold
    return '<span class="rx-oc oc-%s"><i></i>%s</span>' % (e["outcome"], outcomes[e["outcome"]])


def marks(es, outcomes):  # one square for each experiment, oldest first, with the same thing said in words for a screen reader
    c = collections.Counter(e["outcome"] for e in es)
    said = ", ".join("%d %s" % (c[k], outcomes[k].lower()) for k in ORDER if c.get(k))
    return '<span class="rx-ocs" aria-hidden="true">%s</span><span class="sr">%s. </span>' % ("".join('<i class="oc-%s"></i>' % e["outcome"] for e in es), said)


def made(cs, anim=False):  # one square for each comparison an experiment lists; hollow is one it names and did not make
    return "".join('<i%s%s></i>' % (' class="no"' if c["result"] == "not_compared" else "", ' style="--i:%d"' % i if anim else "") for i, c in enumerate(cs))


def n_made(cs):
    return sum(1 for c in cs if c["result"] != "not_compared")


class Index:
    def __init__(self, idx, records, heads, *, base, pills, labels_html):
        self.base = base
        self.E = sorted((dict(e) for e in idx["entries"]), key=lambda e: e["number"])  # copies: the thread keys stay out of index.json
        self.BY = {e["number"]: e for e in self.E}
        self.KIND = {k["id"]: k for k in idx["kinds"]}
        self.TOPIC = {t["id"]: t for t in idx["topics"]}
        self.STATUS = {s["id"]: s["name"] for s in idx["statuses"]}
        self.OUTCOME = idx["outcomes"]
        self.idx, self.heads, self.pills, self.labels_html = idx, heads, pills, labels_html
        self.R = {n: r["detail"] for n, r in records.items()}
        self._threads()
        self.EXP = [e for e in self.E if e["kind"] == "experiment"]

    def local(self, u):
        return u.replace(self.base, "", 1) if u.startswith(self.base) else u

    def url(self, e):
        return "/research/%s/" % e["slug"]

    # ---- Threads: a note and everything that came out of it. An entry with no parent that is not a note is on its own.
    def _threads(self):
        E, BY = self.E, self.BY

        def chain(e):
            c = [e]
            while c[0].get("parent"):
                c.insert(0, BY[c[0]["parent"]])
            return c
        for e in E:
            c = chain(e)
            root = c[0]
            e["_thread"] = root["number"] if (root["kind"] == "note" or root.get("parts")) else "none"
            e["_path"] = "/".join(no(x["number"]) for x in c)
            e["_depth"] = len(c) - 1
        self.THREADS = []
        for r in [e for e in E if e["_thread"] == e["number"]]:
            self.THREADS.append({"id": r["number"], "name": "Thread %s: %s" % (no(r["number"]), r["title"]), "title": r["title"],
                                 "count": sum(1 for e in E if e["_thread"] == r["number"])})
        self.ALONE = [e for e in E if e["_thread"] == "none"]
        if self.ALONE:
            self.THREADS.append({"id": "none", "name": "On their own", "title": "On their own", "count": len(self.ALONE)})

    def anchor(self, e, pattern):
        for hid, title in self.heads.get(self.url(e), []):
            if re.search(pattern, title, re.I):
                return "%s#%s" % (self.url(e), hid)
        return self.url(e)

    # ---- The data the script reads
    def data_js(self):
        E, KIND = self.E, self.KIND
        data = {
            "kinds": {k: v["name"] for k, v in KIND.items()}, "plurals": {k: v["plural"] for k, v in KIND.items()},
            "topics": {k: v["name"] for k, v in self.TOPIC.items()}, "statuses": self.STATUS, "outcomes": self.OUTCOME, "impacts": self.idx["language_change"],
            "years": len({e["published"][:4] for e in E}),
            "threads": [{"id": t["id"], "name": t["name"], "count": t["count"]} for t in self.THREADS],
            "entries": [{"n": e["number"], "kind": e["kind"], "url": self.url(e), "title": e["title"], "sum": e["summary"], "brief": brief_of(e),
                         "status": e["status"], "outcome": e.get("outcome"), "topics": e["topics"], "built": e.get("built_on", []),
                         "impact": e.get("language_change"), "date": e["published"], "thread": e["_thread"], "path": e["_path"], "depth": e["_depth"],
                         "heads": [list(h) for h in self.heads.get(self.url(e), [])]} for e in E],
        }
        return "window.RX_DATA=" + json.dumps(data, ensure_ascii=False, separators=(",", ":")).replace("</", "<\\/") + ";"

    # ---- Hero: a statement set very large, one sentence, the search, and a figure drawn from the results.
    # Under it, four counts on a ruled line, then the three newest results, one line each.
    def latest(self, e):
        cs = self.R[e["number"]].get("checks", [])
        return ('<li><a href="%s"><span class="rx-lt-n"><span class="sr">Experiment </span>%s</span> <b>%s</b> '
                '<span class="rx-lt-c"><span class="rx-sq" aria-hidden="true">%s</span><span>%d of %d<span class="sr"> comparisons made.</span></span></span> %s '
                '<time datetime="%s">%s</time></a></li>') % (
            self.url(e), no(e["number"]), esc(e["title"]), made(cs, True), n_made(cs), len(cs), outcome_mark(e, self.OUTCOME), e["published"],
            day(e["published"]).rsplit(",", 1)[0])

    def figure(self):
        oc = collections.Counter(e.get("outcome") for e in self.EXP)
        n = {k: oc.get(k, 0) for k in ("held", "held_in_part", "did_not_hold")}
        said = "Of %s, %d held, %d held in part and %d did not hold." % (plural(len(self.EXP), "experiment"), n["held"], n["held_in_part"], n["did_not_hold"])
        return """<figure class="rx-fig">
        <svg viewBox="0 0 440 430" role="img" aria-labelledby="rx-fig-t">
          <title id="rx-fig-t">{said}</title>
          <circle class="g" cx="212" cy="208" r="168"/>
          <path class="d" d="M2 2 L428 428"/>
          <path class="d" d="M142 10 A 132 132 0 0 1 274 142"/>
          <path class="d" d="M272 140 A 132 132 0 0 1 404 272"/>
          <g class="m m1"><rect class="full" x="10" y="10" width="132" height="132" rx="10"/></g>
          <g class="m m2"><rect class="edge" x="142" y="142" width="132" height="132" rx="10"/><path class="full" d="M152 142 h56 v132 h-56 a10 10 0 0 1 -10 -10 v-112 a10 10 0 0 1 10 -10z"/></g>
          <g class="m m3"><rect class="miss" x="274" y="274" width="132" height="132" rx="10"/></g>
          <g class="t"><text class="n" x="166" y="74">{held}</text> <text class="l" x="166" y="100">Held</text></g>
          <g class="t"><text class="n" x="298" y="206">{part}</text> <text class="l" x="298" y="232">Held in part</text></g>
          <g class="t e"><text class="n" x="250" y="352">{miss}</text> <text class="l" x="250" y="378">Did not hold</text></g>
        </svg>
        <figcaption class="sr">A full square stands for held, a half square for held in part, and a hollow square for did not hold.</figcaption>
      </figure>""".format(said=esc(said), held=n["held"], part=n["held_in_part"], miss=n["did_not_hold"])

    def hero(self):
        E, EXP = self.E, self.EXP
        checks = [c for e in EXP for c in self.R[e["number"]].get("checks", [])]
        n_limits = sum(len(self.R[e["number"]].get("limits", [])) for e in EXP)
        n_open = sum(1 for e in E if e["kind"] == "question" and e["status"] == "open")
        shown = sorted(EXP, key=lambda e: (e["published"], e["number"]), reverse=True)[:3]
        return """<div class="wrap rx-hero">
  <nav class="crumbs" aria-label="Breadcrumb"><a href="/">Universal Paper</a><span aria-hidden="true">/</span><span>Research</span></nav>
  <div class="rx-hero-grid">
    <div class="rx-copy">
      <h1 class="rx-h1"><span class="rx-kick">Research<span class="sr">: </span></span>We test ideas <span class="rx-h1-b">before we trust them.</span></h1>
      <p class="lede">Ideas for agreements between GPOs, suppliers, members and their agents. Every experiment states what held and what it does not show.</p>
      <div class="rx-ask">
        <label class="tsearch"><svg class="ico" aria-hidden="true"><use href="#i-search"/></svg><span class="sr">Search research</span><input id="rx-hq" type="search" placeholder="Search {n} entries" autocomplete="off" aria-controls="rx-quick" aria-expanded="false"></label>
        <div class="rx-quick" id="rx-quick" hidden></div>
      </div>
    </div>
    {figure}
  </div>
  <ul class="rx-tally" aria-label="What the experiments put on record">
    <li><a href="/research/?kind=experiment" data-set="kind" data-value="experiment" data-reset><b>{ne}</b> <span>Experiments</span></a></li>
    <li><div><b>{made}</b> <span>Comparisons made</span></div></li>
    <li><div><b>{nl}</b> <span>Limits stated</span></div></li>
    <li><a href="/research/?kind=question&amp;status=open" data-set="kind status" data-value="question|open" data-reset><b>{open}</b> <span>Open questions</span></a></li>
  </ul>
  <section class="rx-latest" aria-labelledby="rx-latest-h">
    <h2 class="rx-l" id="rx-latest-h">Latest results</h2>
    <ol>{latest}</ol>
  </section>
</div>
<nav class="rx-bar" id="rx-bar" aria-label="On this page">
  <div class="wrap">
    <b>Research</b>
    <ol><li><a href="#start">Start here</a></li><li><a href="#coverage">Evidence</a></li><li><a href="#library">Library</a></li><li><a href="#rules">Ground rules</a></li></ol>
    <button type="button" class="rx-bar-q" id="rx-bar-q"><svg class="ico" aria-hidden="true"><use href="#i-search"/></svg><span>Search {n} entries</span><kbd>/</kbd></button>
  </div>
</nav>
""".format(n=len(E), ne=len(EXP), made=n_made(checks), nl=n_limits, open=n_open, figure=self.figure(), latest="".join(self.latest(e) for e in shown))

    # ---- Start here: the first note, alone. The picture is the site's own field of lines (window.UPField in site.js),
    # given this page's colors by research-index.js.
    def start(self):
        root = self.BY[START_N]
        kind = self.KIND[root["kind"]]["name"]
        mine = [e for e in self.E if e["_thread"] == root["number"]]
        ex = sorted([e for e in mine if e["kind"] == "experiment"], key=lambda e: (e["published"], e["number"]))
        ev = ('%s<span>%s came from it</span>' % (marks(ex, self.OUTCOME), plural(len(ex), "experiment"))) if ex else ""
        return """<section class="band tight rx-sec rx-start" id="start" aria-labelledby="start-h">
      <div class="wrap">
        <p class="eyebrow">Start here</p>
        <div class="rx-spot">
          <a class="rx-spot-art" href="/research/{slug}/" tabindex="-1" aria-hidden="true"><canvas data-rx-field></canvas><span>{kind} {no}</span></a>
          <div class="rx-spot-body">
            <p class="rx-spot-k"><span>{kind} {no}</span> <time datetime="{iso}">{day}</time> <span>{min} min read</span></p>
            <h2 class="h2" id="start-h"><a href="/research/{slug}/">{title}</a></h2>
            <p class="rx-spot-dek">{dek}</p>
            <p class="rx-spot-ev">{ev}</p>
            <p class="rx-spot-go"><a class="rx-go" href="/research/{slug}/">Read the {kindl} {arrow}</a><a class="rx-go" href="/research/?thread={n}&amp;view=threads" data-set="thread view" data-value="{n}|threads" data-reset>All {count} from it {arrow}</a></p>
          </div>
        </div>
      </div>
    </section>
""".format(slug=root["slug"], kind=kind, kindl=kind.lower(), no=no(root["number"]), iso=root["published"], day=day(root["published"]),
           min=root.get("reading_minutes", ""), title=esc(root["title"]), dek=esc(root["summary"]), ev=ev, n=root["number"],
           count=plural(len(mine), "entry", "entries"), arrow=ARROW)

    # ---- Evidence by subject: for each topic, one square for each experiment run on it, and the questions still open.
    def cover_row(self, x):
        mine = [e for e in self.E if x["id"] in e["topics"]]
        ex = sorted([e for e in mine if e["kind"] == "experiment"], key=lambda e: (e["published"], e["number"]))
        op = sum(1 for e in mine if e["kind"] == "question" and e["status"] == "open")
        return ('<tr><th scope="row"><a id="topic-%s" href="/research/?topic=%s#library" title="%s" data-set="topic" data-value="%s" data-reset>%s</a></th> '
                '<td>%s</td> <td>%d<span class="sr"> open</span></td></tr>') % (
            x["id"], x["id"], esc(x["definition"]), x["id"], esc(x["name"]), marks(ex, self.OUTCOME) if ex else '<span class="rx-cov-none">None yet</span>', op)

    def cover(self):
        return """<section class="band tight rx-sec rx-cover" id="coverage" aria-labelledby="cover-h">
      <div class="wrap rx-split" id="topics">
        <div class="rx-split-a">
          <p class="eyebrow">Evidence by subject</p>
          <h2 class="h2" id="cover-h">Where the evidence is, and is not.</h2>
          <p class="rx-cov-key"><span class="sr">Key: </span><span class="rx-oc oc-held"><i></i><span class="sr">a full square is </span>Held</span><span class="sr">, </span><span class="rx-oc oc-held_in_part"><i></i><span class="sr">a half square is </span>Held in part</span><span class="sr">, </span><span class="rx-oc oc-did_not_hold"><i></i><span class="sr">a hollow square is </span>Did not hold</span><span class="sr">.</span></p>
        </div>
        <table class="rx-cov">
          <caption class="sr">Experiments and open questions by subject. One square stands for one experiment; the words beside the squares say how they came out.</caption>
          <thead><tr><th scope="col">Subject</th> <th scope="col">Experiments</th> <th scope="col">Open questions</th></tr></thead>
          <tbody>{rows}</tbody>
        </table>
      </div>
    </section>
""".format(rows="".join(self.cover_row(x) for x in self.idx["topics"]))

    # ---- Reference: the definitions folded under the ground rules (the rest is content/index.html)
    def kinds_dl(self):
        return "".join('<div><dt><a id="kind-%s" href="/research/?kind=%s#library" data-set="kind" data-value="%s" data-reset>%s<i>%d</i></a></dt><dd>%s</dd></div>' % (
            k["id"], k["id"], k["id"], esc(k["plural"]), k["count"], esc(k["definition"])) for k in self.idx["kinds"])

    def kinds_h(self):
        return "%s kinds of entry" % word(len(self.KIND))

    def open_line(self):
        lics = collections.Counter(e.get("license") or "" for e in self.E)
        n_run = sum(len(self.R[e["number"]].get("run", [])) for e in self.EXP)
        return "Every entry has %sa <a href=\"/research/index.json\">JSON record</a> and a Markdown file. %s." % (
            "" if lics.get("") else "an open license, ", plural(n_run, "command runs", "commands run") + " the experiments again")

    # ---- Library
    @staticmethod
    def fbtn(facet, value, label, n, cls="rs-f", multi=False):
        return '<button class="%s" type="button" data-facet="%s" data-value="%s" %s><span>%s</span> <i>%d</i></button> ' % (
            cls, facet, esc(value), 'role="checkbox" aria-checked="false"' if multi else 'aria-pressed="false"', esc(label), n)

    @staticmethod
    def facet(title, items):  # a facet with fewer than two values tells the reader nothing, so it is left out
        return '<div class="rs-facet"><b>%s</b><ul>%s</ul></div>' % (title, "".join("<li>%s</li>" % i for i in items)) if len(items) > 1 else ""

    def ref(self, n):
        a = self.BY[n]
        return '<a href="%s">%s %s: %s</a>' % (self.url(a), self.KIND[a["kind"]]["name"], no(a["number"]), esc(a["title"]))

    @staticmethod
    def first(v, n=2):
        if isinstance(v, list):
            v = v[0] if v else ""
        if isinstance(v, dict):
            v = v.get("text") or v.get("title") or ""
        return tick(sentences(v, n)) if v else ""

    def preview(self, e):
        r = self.R[e["number"]]
        k = e["kind"]
        rows = []
        first, KIND = self.first, self.KIND

        def add(label, h):
            if h:
                rows.append("<dt>%s</dt> <dd>%s</dd>" % (label, h))
        if k == "experiment":
            cs = r.get("checks", [])
            lim = r.get("limits", [])
            run = r.get("run", [])
            add("Claim", first(r.get("claim")))
            add("Result", "<b>%s.</b> %s" % (self.OUTCOME[e["outcome"]], first(r["result"]["summary"])))
            add("Compared", "%d of %s made" % (n_made(cs), plural(len(cs), "comparison")))
            if lim:
                add("Not shown", '%s <a href="%s">%s stated</a>' % (first(lim, 1), self.anchor(e, r"limit|not show|does not"), plural(len(lim), "limit")))
            if run:
                add("Run again", "<code>%s</code>" % esc(run[0]["command"]))
        elif k == "question":
            add("Why it matters", first(r.get("why")))
            if e.get("answered_by"):
                add("Answer", "%s Answered by %s." % (tick(e["summary"]), self.ref(e["answered_by"])))
            else:
                add("Would settle it", first(r.get("settle"), 1))
        elif k == "note":
            add("The idea", first(r.get("claim"), 3) or tick(e["summary"]))
            kids = collections.Counter(self.BY[p]["kind"] for p in e.get("parts", []))
            if kids:
                add("Came from it", ", ".join(plural(kids[x], KIND[x]["name"].lower()) for x in ("experiment", "reusable", "question") if kids.get(x)))
            a = r.get("adds_to_language")
            if isinstance(a, dict):
                add("Adds to the language", "Nothing: no Term, no Event, no required field" if not any(a.values())
                    else ", ".join("%s %s" % (v, x.replace("_", " ")) for x, v in a.items() if v))
        else:
            add("What it is", tick(e["summary"]))
            fs = r.get("files", [])
            if fs:
                add("Files", "%s, each with its fingerprint" % plural(len(fs), "file") if all(f.get("fingerprint") for f in fs) else plural(len(fs), "file"))
            add("Use it to", first(r.get("use"), 1))
        if e.get("parent"):
            add("From", self.ref(e["parent"]))
        add("Subjects", ", ".join(esc(self.TOPIC[x]["name"]) for x in e["topics"]))
        links = '<a class="rx-go" href="%s">Read the %s%s %s</a>' % (
            self.url(e), KIND[k]["name"].lower(), (", %d min" % e["reading_minutes"]) if e.get("reading_minutes") else "", ARROW)
        if e.get("markdown"):
            links += ' <a href="%s" type="text/markdown">Markdown</a>' % self.local(e["markdown"])
        if e.get("json"):
            links += ' <a href="%s" type="application/json">JSON</a>' % self.local(e["json"])
        return '<div class="rx-pv-in"><dl>%s</dl><p class="rx-pv-go">%s</p></div>' % (" ".join(rows), links)

    def row(self, e):
        k = self.KIND[e["kind"]]
        side = '<span class="rs-status%s">%s</span>' % (self.pills.get(e["status"], "").rstrip(), self.STATUS[e["status"]])
        if e.get("outcome"):
            side += ' <span class="rx-out">%s</span>' % self.OUTCOME[e["outcome"]]
        if e.get("answered_by"):
            a = self.BY[e["answered_by"]]
            side += ' <a class="rx-ans" href="%s">Answered by <span class="sr">%s </span>%s</a>' % (self.url(a), self.KIND[a["kind"]]["name"], no(a["number"]))
        side += ' <time datetime="%s">%s</time>' % (e["published"], day(e["published"]))
        meta = "".join('<button class="rx-topic" type="button" data-facet="topic" data-value="%s">%s</button> ' % (t, esc(self.TOPIC[t]["name"])) for t in e["topics"])
        meta += "".join('<button class="rx-code" type="button" data-facet="built" data-value="%s">%s</button> ' % (esc(b), esc(b)) for b in e.get("built_on", [])[:3])
        if e.get("parent"):
            meta += '<span class="rs-from">From %s</span>' % no(e["parent"])
        ev = ""
        if e["kind"] == "experiment":
            cs = self.R[e["number"]].get("checks", [])
            ev = '<span class="rx-sq" aria-hidden="true">%s</span><span class="sr">%d of %s made. </span>' % (made(cs), n_made(cs), plural(len(cs), "comparison"))
        return ('<li class="rx-row" data-n="%d"><div class="rx-in"><span class="rs-no"><i class="rs-k k-%s">%s</i> %s</span> '
                '<div class="rs-main"><h3 class="rx-t"><a class="rx-link" href="%s">%s</a></h3> <p class="rx-brief">%s</p> <span class="rs-sum">%s</span><span class="rx-hit" hidden></span> '
                '<details class="rx-pv" name="rx-pv"><summary>%s<span class="rx-pv-t">Preview</span></summary>%s</details> '
                '<span class="rs-rowmeta">%s</span></div> <span class="rs-side">%s</span></div></li>') % (
            e["number"], e["kind"], k["name"], no(e["number"]), self.url(e), esc(e["title"]), esc(brief_of(e)), esc(e["summary"]), ev, self.preview(e), meta, side)

    def library(self):
        E, fbtn, facet = self.E, self.fbtn, self.facet
        kinds = '<button class="rs-f rs-kf" type="button" data-facet="kind" data-value="" aria-pressed="true"><span>All</span> <i>%d</i></button> ' % len(E)
        kinds += "".join(fbtn("kind", k["id"], k["plural"], k["count"], "rs-f rs-kf") for k in self.idx["kinds"])
        f_topic = facet("Topic", [fbtn("topic", t["id"], t["name"], t["count"], multi=True) for t in self.idx["topics"] if t["count"]])
        sc = collections.Counter(e["status"] for e in E)
        f_status = facet("Status", [fbtn("status", s["id"], s["name"], sc[s["id"]]) for s in self.idx["statuses"] if sc[s["id"]]])
        oc = collections.Counter(e.get("outcome") for e in self.EXP)
        f_result = facet("Result", [fbtn("result", k, v, oc[k]) for k, v in self.OUTCOME.items() if oc.get(k)])
        f_thread = facet("Thread", [fbtn("thread", t["id"], t["title"] if t["id"] == "none" else "%s %s" % (no(t["id"]), t["title"]), t["count"]) for t in self.THREADS])
        lc = collections.Counter(e.get("language_change") for e in E)
        f_lang = facet("Language", [fbtn("impact", k, v, lc[k]) for k, v in self.idx["language_change"].items() if lc.get(k)])
        bc = collections.Counter(b for e in E for b in e.get("built_on", []))

        def group(code):
            if re.fullmatch(r"A\d+", code):
                return 0
            if re.fullmatch(r"[a-z_]+", code):
                return 2
            return 1

        def codekey(c):
            return (int(c[1:]) if group(c) == 0 else 0, -bc[c], c)
        built = ""
        for gi, gname in enumerate(["Rules", "Terms", "Engine calls"]):
            cs = sorted([c for c in bc if group(c) == gi], key=codekey)
            if cs:
                built += '<span class="rx-sub">%s</span><ul class="rx-codes">%s</ul>' % (gname, "".join("<li>%s</li>" % fbtn("built", c, c, bc[c], "rx-code") for c in cs))
        f_built = '<div class="rs-facet rx-wide"><b>Built on</b>%s</div>' % built
        yc = collections.Counter(e["published"][:4] for e in E)
        f_year = facet("Year", [fbtn("year", y, y, yc[y]) for y in sorted(yc, reverse=True)])
        newest = sorted(E, key=lambda e: (e["published"], e["number"]), reverse=True)
        return """<section class="band tight rs-lib rx-sec rx-lib" id="library" aria-labelledby="lib-h">
  <div class="wrap">
    <p class="eyebrow">Library</p>
    <h2 class="h2" id="lib-h">Every entry.</h2>
    <div class="rs-kinds" role="group" aria-label="Kind of entry">{kinds}</div>
    <div class="rs-results rx-results">
        <div class="rs-bar">
          <label class="tsearch rs-search"><svg class="ico" aria-hidden="true"><use href="#i-search"/></svg><span class="sr">Search research</span><input id="rs-q" type="search" placeholder="Search titles, sections, Terms and rules" autocomplete="off"><kbd>/</kbd></label>
          <button type="button" class="rx-fbtn" id="rx-fbtn" aria-expanded="false" aria-controls="rx-facets">Filters<i></i></button>
          <div class="rx-view" role="group" aria-label="View"><button type="button" data-view="list" aria-pressed="true">List</button> <button type="button" data-view="threads" aria-pressed="false">Threads</button></div>
          <label class="rs-sort"><span>Sort</span><select id="rs-sort"><option value="best">Best match</option><option value="new">Newest</option><option value="old">Oldest</option><option value="az">Title, A to Z</option><option value="no">Number</option></select></label>
        </div>
        <div class="rx-facets" id="rx-facets" aria-label="Filter entries" hidden>
          {facets}
        </div>
        <div class="rs-active"><p class="tcount" id="rs-count" aria-live="polite">{n} entries</p><p class="rx-fix" id="rx-fix" aria-live="polite" hidden></p><div id="rs-chips"></div><button class="rs-clear" id="rs-clear" type="button" hidden>Clear all</button></div>
        <ol class="rs-list" id="rs-list">
{rows}
</ol>
        <div class="rx-none" id="rx-none" aria-live="polite" hidden></div>
        <button class="btn ghost rs-more" id="rs-more" type="button" hidden>Show more</button>
    </div>
  </div>
</section>

""".format(kinds=kinds, facets="\n          ".join(f for f in [f_topic, f_status, f_result, f_thread, f_built, f_lang, f_year] if f), n=len(E),
           rows="\n".join(self.row(e) for e in newest))

    # ---- JSON-LD: the list of entries gains each entry's short line and date, so a machine reads what a person reads
    def ld_items(self, items):
        by_url = {e["url"]: e for e in self.E}
        for it in items:
            e = by_url.get(it["item"].get("url"))
            if e:
                it["item"]["description"] = brief_of(e)
                it["item"]["datePublished"] = e["published"]
        return items
