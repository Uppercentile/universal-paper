#!/usr/bin/env python3
"""The Learn section of universalpaper.org (/learn/): plain answers to the questions people ask about agents and
group purchasing, one page each, with a hub at /learn/, a Markdown copy of every answer, /learn.md and /learn/index.json.

site/build_site.py imports this module on every build (build_learn). Sources, all in site/learn/:
    content/*.md        one file for each answer: a few "key: value" lines, a line of ---, then the text
    learn.css, learn.js the section's own styles and script, served at /learn/assets/
The header, footer and <head> are the site's own. The definitions shown beside an answer come from the site glossary,
site/content/glossary.json, so they never fall behind it. check() stops the build on an over-long brief, description or
short answer, a missing related answer, video or link, a dash the copy rules do not allow, or a British spelling.

Learn explains and defines nothing: where it and the specification differ, the specification is right.
Standard library only.
"""

import hashlib
import html
import json
import os
import re
import sys

HERE = os.path.dirname(os.path.abspath(__file__))


def path(*p):
    return os.path.join(HERE, "learn", *p)


def esc(s):
    return html.escape(str(s), quote=True)


def read(*p):
    with open(path(*p), encoding="utf-8") as f:
        return f.read()


SITE = "https://universalpaper.org"
SPEC = "UP/0.1-draft"
PUBLISHED = "2026-12-07"  # the day these answers were written
CHECKED = "2026-12-07"  # the day they were last checked against the specification and the engine
MONTHS = "January February March April May June July August September October November December".split()


def day(d):
    y, m, dd = d.split("-")
    return "%s %d, %s" % (MONTHS[int(m) - 1], int(dd), y)


TOPICS = {  # id: (name, one line)
    "agents": ("Agentic GPOs", "Agents that act for a member, a supplier or a GPO, inside limits."),
    "data": ("Agreements as data", "Clauses that people read and software computes."),
    "negotiation": ("Negotiation", "What changes when both sides start from the same clauses."),
    "standards": ("Standards", "Where this language sits beside the others."),
}
STATUS = {  # id: (label, what it means)
    "ahead": ("A look ahead", "Not in use today."),
    "draft": ("In the draft today", "Described in %s, a working draft." % SPEC),
    "claim": ("A design claim", "Not yet measured in practice."),
}

# The two videos on the project's YouTube channel. Each transcript is YouTube's own caption text for that video,
# read on December 7, 2026, with punctuation tidied.
VIDEOS = {
    "agentic-gpos": {
        "id": "0fW1IJ8Hpws",
        "title": "Agentic GPOs Explained",
        "seconds": 40,
        "uploaded": "2026-12-06T22:46:13-08:00",
        "line": "Forty seconds on how institutions buy, and what agents would need to take part.",
        "art": "agents",
        "transcript": [
            "You buy things one at a time. Tap, pay, done.",
            "A hospital doesn't. They buy under agreements, often together, through a group purchasing organization, a GPO. One negotiation, many members.",
            "Now picture an agent on every side. That isn't happening yet.",
            "They need rules, a shared language, limits, and a record people can read.",
            "Universal Paper is a draft of that foundation. Every clause is a named Term.",
            "Agentic GPOs aren't here yet. The groundwork is being written now. Universal Paper.",
        ],
    },
    "agreements-as-data": {
        "id": "0Y3NH4Cbm1o",
        "title": "Agreements as Data: How a Contract Becomes Something an AI Agent Can Compute",
        "seconds": 48,
        "uploaded": "2026-12-06T19:29:43-08:00",
        "line": "One agreement turns from sentences into a record an agent can ask.",
        "art": "data",
        "transcript": [
            "Every agreement begins as sentences. Written for people, and read one clause at a time.",
            "Universal Paper keeps every sentence, and gives each clause a second form: data.",
            "The dates. The rate. The reporting period. Each one named, structured, and sealed into one record, signed by every party.",
            "Now the agreement can answer. What fee is due for January? Sixty-one dollars, computed from the record itself.",
            "When the term ends. When a report is due. If a clause can settle it, an agent can ask.",
            "People read it. Agents compute it. Universal Paper. Agreements as data.",
        ],
    },
}

ARROW = '<svg class="ico" aria-hidden="true"><use href="#i-arrow"/></svg>'
PLAY = '<svg class="ico" aria-hidden="true"><use href="#i-play"/></svg>'


# ---------------------------------------------------------------- content
def load(name):
    raw = read("content", name)
    head, body = raw.split("\n---\n", 1)
    a = {"sources": [], "file": name}
    for line in head.strip().splitlines():
        k, v = line.split(":", 1)
        k, v = k.strip(), v.strip()
        if k == "source":
            label, url = [x.strip() for x in v.rsplit("|", 1)]
            a["sources"].append({"label": label, "url": url})
        elif k == "related":
            a["related"] = [x.strip() for x in v.split(",")]
        else:
            a[k] = v
    a["body"] = body.strip()
    return a


ARTICLES = [load(f) for f in sorted(os.listdir(path("content"))) if f.endswith(".md")]
BY = {a["slug"]: a for a in ARTICLES}
for i, a in enumerate(ARTICLES):
    a["n"] = i + 1
    a["url"] = "/learn/%s/" % a["slug"]


def slugify(s):
    return re.sub(r"[^a-z0-9]+", "-", s.lower()).strip("-")


def inline(s):
    s = esc(s)
    s = re.sub(r"`([^`]+)`", r"<code>\1</code>", s)
    s = re.sub(r"\*\*([^*]+)\*\*", r"<strong>\1</strong>", s)
    s = re.sub(r"\[([^\]]+)\]\(([^)]+)\)", r'<a href="\2">\1</a>', s)
    return s


def plain(s):  # inline Markdown to plain text
    s = re.sub(r"`([^`]+)`", r"\1", s)
    s = re.sub(r"\*\*([^*]+)\*\*", r"\1", s)
    return re.sub(r"\[([^\]]+)\]\(([^)]+)\)", r"\1", s)


# ---------------------------------------------------------------- figures
# Each figure is HTML for the page and plain text for the Markdown copy. Every number in them was read from the
# reference engine through the hosted tools on the CHECKED day, from the project's own hypothetical example bundles.
ENGINE_NOTE = (
    "Read from the reference engine on %s. The hosted tools are a convenience, not the source: "
    "any Universal Paper engine, run locally, gives the same result." % day(CHECKED)
)

MB = [  # proposed factor, accepted, the engine's reason
    ("0.95", False, "0.95 is below the minimum 0.98. Out-of-bounds agent actions are invalid by definition."),
    ("0.98", True, ""),
    ("1.01", True, ""),
    ("1.02", True, ""),
    ("1.05", False, "1.05 is above the maximum 1.02. Out-of-bounds agent actions are invalid by definition."),
]
MB_MANDATE = "sha256:5d4fc6e676e83a98ba065c013a6f14ac196e14de6a0e92479b1bc28fd7ef47b0"


def pos(v):
    return round((float(v) - 0.94) / 0.12 * 100, 2)


def fig_mandate():
    radios = "".join(
        '<input class="sr" type="radio" name="mb" id="mb-%s" value="%s"%s><label for="mb-%s">%s</label> '
        % (v.replace(".", ""), v, " checked" if v == "1.05" else "", v.replace(".", ""), v)
        for v, ok, why in MB
    )
    outs = ""
    for v, ok, why in MB:
        outs += (
            '<div class="lc-mb-r" data-v="%s"><p class="lc-verdict %s"><span class="lc-vm" aria-hidden="true"></span>'
            '<span class="lc-vp">Proposed %s: </span><b>%s</b></p><p>%s</p></div> '
        ) % (
            v.replace(".", ""),
            "yes" if ok else "no",
            v,
            "Accepted" if ok else "Rejected",
            "Inside the bounds. Every party's engine would accept this change."
            if ok
            else esc("The engine's reason: " + why) + ' <span class="lc-rule">Rule A9, bounded delegation.</span>',
        )
    css = "".join(
        '#mb-%s:checked~.lc-mb-scale .lc-mb-pin{left:%s%%}#mb-%s:checked~.lc-mb-out [data-v="%s"]{display:block}'
        % (v.replace(".", ""), pos(v), v.replace(".", ""), v.replace(".", ""))
        for v, ok, why in MB
    )
    return """<figure class="lc-fig lc-mb">
  <figcaption><b>Try a value.</b> A purchasing cooperative lets its agent move one number, a price factor, between 0.98 and 1.02. The agreement in force says 1.00. Pick the factor the agent proposes.</figcaption>
  <style>{css}</style>
  <div class="lc-mb-set" role="radiogroup" aria-label="The factor the agent proposes">
    {radios}
    <div class="lc-mb-scale" aria-hidden="true">
      <span class="lc-mb-band" style="left:{lo}%;width:{w}%"><i>Allowed by the Mandate</i></span>
      <span class="lc-mb-tick" style="left:{lo}%">0.98</span><span class="lc-mb-tick now" style="left:{mid}%">1.00 now</span><span class="lc-mb-tick" style="left:{hi}%">1.02</span>
      <span class="lc-mb-pin"></span>
    </div>
    <div class="lc-mb-out" aria-live="polite">{outs}</div>
  </div>
  <p class="lc-src">A hypothetical example from the project's <code>mandate-cap</code> bundle. Mandate fingerprint <span class="lc-fp">{fp}</span>. {note}</p>
</figure>""".format(
        css=css,
        radios=radios,
        outs=outs,
        lo=pos("0.98"),
        hi=pos("1.02"),
        mid=pos("1.00"),
        w=round(pos("1.02") - pos("0.98"), 2),
        fp=MB_MANDATE,
        note=ENGINE_NOTE,
    )


def fig_mandate_md():
    rows = "\n".join("| %s | %s | %s |" % (v, "Accepted" if ok else "Rejected", why or "Inside the bounds") for v, ok, why in MB)
    return (
        "A purchasing cooperative lets its agent move one number, a price factor, between 0.98 and 1.02. The agreement in force says 1.00.\n\n"
        "| Factor the agent proposes | Result | The engine's reason |\n|---|---|---|\n%s\n\n"
        "A hypothetical example from the project's `mandate-cap` bundle. Mandate fingerprint `%s`. %s"
    ) % (rows, MB_MANDATE, ENGINE_NOTE)


CD_HASH = "sha256:b6f070ef609191eae76ad8e2c6c6f435b2aa00d05e5847180c310c9b8f990f6d"
CD_ROWS = [
    ("term", "UP:Admin-Fee", ""),
    ("payer", "supplier", "a"),
    ("payee", "aggregator", "b"),
    ("rate", "0.02", "c"),
    ("period", "1 month", "d"),
    ("due", "30 days", "e"),
    ("rounding", "half-even, 2 places", "f"),
    ("report_clause", "reporting", "g"),
]


def fig_clause():
    m = lambda k, t: '<mark data-k="%s">%s</mark>' % (k, t)
    sentence = "For each period of %s, %s pays %s an administrative fee equal to %s of %s, %s, within %s after the period ends." % (
        m("d", "1 calendar month"),
        m("a", "the Supplier"),
        m("b", "the Aggregator"),
        m("c", "2%"),
        m("g", "the net sales reported for that period"),
        m("f", "rounded to 2 decimal places, rounding half to even"),
        m("e", "30 days"),
    )
    rows = "".join(
        '<div class="lc-kv"%s><dt>%s</dt> <dd>%s</dd></div> ' % (' data-k="%s"' % k if k else "", n, esc(v)) for n, v, k in CD_ROWS
    )
    return f"""<figure class="lc-fig lc-cd">
  <figcaption><b>One clause, two forms.</b> Point at a phrase to find its value, or at a value to find its phrase.</figcaption>
  <div class="lc-cd-grid">
    <div class="lc-pane"><p class="lc-pane-k">What people read</p><p class="lc-clause">{sentence}</p></div>
    <div class="lc-pane dark"><p class="lc-pane-k">What software reads</p><dl class="lc-data">{rows}</dl></div>
  </div>
  <p class="lc-src">The administrative fee clause of the project's hypothetical example agreement. Agreement fingerprint <span class="lc-fp">{CD_HASH}</span>. The values are examples only. The language suggests none.</p>
</figure>"""


def fig_clause_md():
    return (
        "What people read:\n\n> For each period of 1 calendar month, the Supplier pays the Aggregator an administrative fee equal to 2%% of the net sales "
        "reported for that period, rounded to 2 decimal places, rounding half to even, within 30 days after the period ends.\n\n"
        "What software reads:\n\n| Name | Value |\n|---|---|\n%s\n\n"
        "The administrative fee clause of the project's hypothetical example agreement. Agreement fingerprint `%s`. The values are examples only. The language suggests none."
    ) % ("\n".join("| %s | %s |" % (n, v) for n, v, k in CD_ROWS), CD_HASH)


ASK_AT = "March 15, 2027, 00:00 UTC"
ASK = [  # question, the answer, one line of detail, the state fingerprint it was computed from
    (
        "What fee is still open?",
        "USD 62.13",
        "The administrative fee for February 2027. It is due March 31, 2027.",
        "sha256:4042eb1780e2da0c7ec48648b55d642b7ef78652653e9f70049820b754e6241f",
    ),
    (
        "Was January's fee paid on time?",
        "Yes",
        "USD 61.00 was due March 3, 2027. It was discharged on February 21, 2027.",
        "sha256:4042eb1780e2da0c7ec48648b55d642b7ef78652653e9f70049820b754e6241f",
    ),
    (
        "What does a tier A member pay?",
        "USD 9.10",
        "For the item GTIN 00000000000017, under the participation of a member that attested tier A.",
        "sha256:d450674ef4204394954019e3eb2d6fe9a779cf87da6dbf8489b7c12305a2cbad",
    ),
]


def fig_ask():
    radios = "".join(
        '<input class="sr" type="radio" name="ask" id="ask-%d"%s><label for="ask-%d">%s</label> '
        % (i, " checked" if i == 0 else "", i, esc(q))
        for i, (q, a, d, fp) in enumerate(ASK)
    )
    outs = "".join(
        '<div class="lc-ask-r" data-i="%d"><p class="lc-ask-q">%s</p> <p class="lc-ask-a">%s</p> <p class="lc-ask-d">%s</p> '
        '<p class="lc-ask-fp">State fingerprint <span class="lc-fp">%s</span></p></div> ' % (i, esc(q), esc(a), esc(d), fp)
        for i, (q, a, d, fp) in enumerate(ASK)
    )
    css = "".join('#ask-%d:checked~.lc-ask-out [data-i="%d"]{display:block}' % (i, i) for i in range(len(ASK)))
    return f"""<figure class="lc-fig lc-ask">
  <figcaption><b>Ask the agreement.</b> Three questions, answered from the example agreement and its signed history as of {ASK_AT}.</figcaption>
  <style>{css}</style>
  <div class="lc-ask-set" role="radiogroup" aria-label="A question to ask">
    {radios}
    <div class="lc-ask-out" aria-live="polite">{outs}</div>
  </div>
  <p class="lc-src">Hypothetical parties and values, from the project's <code>conventional</code> example bundle. {ENGINE_NOTE}</p>
</figure>"""


def fig_ask_md():
    return (
        "Three questions, answered from the example agreement and its signed history as of %s.\n\n| Question | Answer | Detail | State fingerprint |\n|---|---|---|---|\n%s\n\n"
        "Hypothetical parties and values, from the project's `conventional` example bundle. %s"
    ) % (ASK_AT, "\n".join("| %s | %s | %s | `%s` |" % x for x in ASK), ENGINE_NOTE)


WI = [
    ("Allowed?", "Yes. The clause named exit, a termination for convenience, permits it with 90 days of notice."),
    ("Takes effect", "May 30, 2027, 09:00 UTC."),
    ("Members affected", "1 participation stops being in force on that date."),
    ("Still owed", "8 duties for periods ending by then are not yet discharged. 4 of them are fee payments."),
    ("For cause instead?", "Not available now. It needs an earlier breach notice that is older than the cure period."),
]


def fig_whatif():
    rows = "".join('<div class="lc-kv"><dt>%s</dt> <dd>%s</dd></div> ' % (esc(k), esc(v)) for k, v in WI)
    return f"""<figure class="lc-fig lc-wi">
  <figcaption><b>What if the Supplier gives notice on March 1, 2027?</b> Nothing is signed. The engine applies the agreement's own rules and reports what would follow.</figcaption>
  <div class="lc-wi-line" role="img" aria-label="Notice on March 1, 2027. 90 days of notice. Termination takes effect on May 30, 2027.">
    <span class="lc-wi-a"><b>March 1, 2027</b><i>Notice given</i></span>
    <span class="lc-wi-run"><i>90 days of notice</i></span>
    <span class="lc-wi-b"><b>May 30, 2027</b><i>Takes effect</i></span>
  </div>
  <dl class="lc-wi-list">{rows}</dl>
  <p class="lc-src">A hypothetical result from the project's <code>what-if</code> example bundle. {ENGINE_NOTE}</p>
</figure>"""


def fig_whatif_md():
    return (
        "What if the Supplier gives notice on March 1, 2027? Nothing is signed. The engine applies the agreement's own rules and reports what would follow.\n\n"
        "| Question | What the engine reports |\n|---|---|\n%s\n\nA hypothetical result from the project's `what-if` example bundle. %s"
    ) % ("\n".join("| %s | %s |" % x for x in WI), ENGINE_NOTE)


def fig_redline():
    slot = lambda n: '<span class="lc-slot"><span class="sr">a value for </span>%s</span>' % n
    return """<figure class="lc-fig lc-rl">
  <figcaption><b>The same fee clause, negotiated two ways.</b> On the left, wording and deal are marked up together. On the right, only the values are open.</figcaption>
  <div class="lc-cd-grid">
    <div class="lc-pane"><p class="lc-pane-k">On each party's own paper</p>
      <p class="lc-redline">Supplier shall pay {d0}Purchaser</del> {i0}the Organization</ins> an administrative fee {d0}of</del> {i0}not to exceed</ins> <span class="lc-blank">a rate</span> of {d0}gross</del> {i0}net</ins> sales, payable within {d0}a reasonable time</del> {i0}<span class="lc-blank">a number of</span> days after each month</ins>.</p>
      <p class="lc-pane-n">An illustration, not from a real contract.</p></div>
    <div class="lc-pane"><p class="lc-pane-k">On shared Terms: <code>UP:Admin-Fee</code></p>
      <p class="lc-clause">For each period of {period}, the Supplier pays the Aggregator an administrative fee equal to {rate} of the net sales reported for that period, {rounding}, within {due} after the period ends.</p>
      <p class="lc-pane-n">The wording is already shared. The parties supply every value.</p></div>
  </div>
  <p class="lc-src">The right side is the wording of the <code>UP:Admin-Fee</code> Term in {spec}, with its values left open. No value is shown because the language suggests none.</p>
</figure>""".format(
        period=slot("period"),
        rate=slot("rate"),
        rounding=slot("rounding"),
        due=slot("due"),
        spec=SPEC,
        d0='<del><span class="sr">struck: </span>',
        i0='<ins><span class="sr">added: </span>',
    )


def fig_redline_md():
    return (
        "The same fee clause, negotiated two ways.\n\n"
        "On each party's own paper, wording and deal are marked up together. An illustration, not from a real contract: the name of the buyer is replaced, "
        '"of" becomes "not to exceed", "gross" becomes "net", and "within a reasonable time" becomes a number of days after each month.\n\n'
        "On shared Terms (`UP:Admin-Fee`), the wording is already shared and only the values are open:\n\n"
        "> For each period of [period], the Supplier pays the Aggregator an administrative fee equal to [rate] of the net sales reported for that period, [rounding], within [due] after the period ends.\n\n"
        "No value is shown because the language suggests none."
    )


FIGURES = {
    "mandate-bounds": (fig_mandate, fig_mandate_md),
    "clause-and-data": (fig_clause, fig_clause_md),
    "ask-the-agreement": (fig_ask, fig_ask_md),
    "what-if-termination": (fig_whatif, fig_whatif_md),
    "redline-vs-values": (fig_redline, fig_redline_md),
}

# ---------------------------------------------------------------- words
# Where an answer first uses one of these words, the word links to its plain definition, copied from the site's glossary into
# glossary.json. At most eight in an answer, in this order of preference.
with open(os.path.join(HERE, "content", "glossary.json"), encoding="utf-8") as _f:  # the site glossary itself, never a copy
    GLOSSARY = {
        w["id"]: dict(w, plain=w["plain"].replace("`", "")) for w in json.load(_f)["words"]
    }  # code marks dropped: shown as plain text
WORDS = [
    ("mandate", r"Mandates?"),
    ("term", r"Terms?"),
    ("gpo", r"GPOs?"),
    ("event", r"Events?"),
    ("state", r"State"),
    ("evaluator", r"engines?"),
    ("content-hash", r"fingerprints?"),
    ("simulation", r"simulations?"),
    ("overlay", r"Overlays?"),
    ("bundle", r"Bundles?"),
    ("role", r"Roles?"),
    ("participation", r"participations?"),
    ("amendment", r"amendments?"),
    ("x12", r"EDI"),
    ("master-agreement", r"master agreements?"),
    ("chargeback", r"chargebacks?"),
    ("sales-report", r"sales reports?"),
    ("roster", r"rosters?"),
    ("administrative-fee", r"administrative fees?"),
    ("attestation", r"attestations?"),
    ("identifier", r"Identifiers?"),
]
MAX_WORDS = 8


def link_words(h, used):
    for wid, pat in WORDS:
        if wid in used or len(used) >= MAX_WORDS:
            continue
        parts, skip = re.split(r"(<[^>]+>)", h), 0
        for i, seg in enumerate(parts):
            if seg.startswith("<"):
                if re.match(r"<(a|code)\b", seg):
                    skip += 1
                elif re.match(r"</(a|code)>", seg):
                    skip -= 1
                continue
            m = None if skip else re.search(r"(?<![\w-])(%s)(?![\w-])" % pat, seg)
            if m:
                parts[i] = '%s<a class="lc-w" href="#w-%s">%s</a>%s' % (seg[: m.start()], wid, m.group(1), seg[m.end() :])
                used.append(wid)
                h = "".join(parts)
                break
    return h


def words_html(a):
    if not a["gl"]:
        return ""
    rows = "".join(
        '<div class="lc-word" id="w-%s"><dt>%s</dt> <dd><span>%s</span> <a href="/glossary/#%s">In the glossary<span class="sr">: %s</span></a></dd></div> '
        % (w, esc(GLOSSARY[w]["word"]), esc(GLOSSARY[w]["plain"]), w, esc(GLOSSARY[w]["word"]))
        for w in a["gl"]
    )
    return f"""<section class="lc-words" aria-labelledby="words">
        <h2 id="words">Words on this page</h2>
        <dl>{rows}</dl>
      </section>"""


def words_md(a):
    if not a["gl"]:
        return []
    return (
        ["## Words on this page", ""]
        + ["- **%s.** %s (%s/glossary/#%s)" % (GLOSSARY[w]["word"], GLOSSARY[w]["plain"], SITE, w) for w in a["gl"]]
        + [""]
    )


# ---------------------------------------------------------------- Markdown (the small part of it the content uses)
def blocks(text):
    return [b for b in re.split(r"\n\s*\n", text.strip()) if b.strip()]


def table_html(lines):
    rows = [[c.strip() for c in l.strip().strip("|").split("|")] for l in lines if not re.match(r"^\|\s*-", l)]
    head, body = rows[0], rows[1:]
    out = (
        '<div class="lc-tablewrap" role="region" aria-label="Table: %s" tabindex="0"><table class="lc-table"><thead><tr>%s</tr></thead> <tbody>'
        % (esc(head[0]), "".join('<th scope="col">%s</th> ' % inline(c) for c in head))
    )
    for r in body:
        out += "<tr>%s</tr> " % "".join(
            ('<th scope="row" data-l="%s">%s</th> ' if i == 0 else '<td data-l="%s">%s</td> ') % (esc(head[i]), inline(c))
            for i, c in enumerate(r)
        )
    return out + "</tbody></table></div>"


def render(a):
    """Returns (html, headings, word count) for an answer's text."""
    out, heads, words = [], [], 0
    a["gl"] = []
    for b in blocks(a["body"]):
        lines = b.splitlines()
        if b.startswith("## "):
            t = b[3:].strip()
            hid = slugify(t)
            heads.append((hid, t))
            out.append('<h2 id="%s">%s</h2>' % (hid, inline(t)))
        elif b.startswith("::figure "):
            out.append(FIGURES[b.split()[1]][0]())
        elif lines[0].startswith("|"):
            out.append(table_html(lines))
            words += len(re.findall(r"\w+", b))
        elif all(l.startswith("- ") for l in lines):
            out.append(link_words("<ul>%s</ul>" % "".join("<li>%s</li> " % inline(l[2:]) for l in lines), a["gl"]))
            words += len(re.findall(r"\w+", b))
        elif all(re.match(r"^\d+\. ", l) for l in lines):
            out.append(link_words("<ol>%s</ol>" % "".join("<li>%s</li> " % inline(re.sub(r"^\d+\. ", "", l)) for l in lines), a["gl"]))
            words += len(re.findall(r"\w+", b))
        else:
            out.append(link_words("<p>%s</p>" % inline(" ".join(lines)), a["gl"]))
            words += len(re.findall(r"\w+", b))
    return "\n".join(out), heads, words


def body_md(a):
    out = []
    for b in blocks(a["body"]):
        out.append(FIGURES[b.split()[1]][1]() if b.startswith("::figure ") else b)
    return absmd("\n\n".join(out))


def absmd(text):  # links in a Markdown copy are full addresses
    return re.sub(r"\]\((/[^)]*)\)", lambda m: "](%s%s)" % (SITE, m.group(1)), text)


for a in ARTICLES:
    a["html"], a["heads"], a["words"] = render(a)
    a["minutes"] = max(2, round((a["words"] + len(a["short"].split())) / 200))
    a["topic_name"] = TOPICS[a["topic"]][0]
    a["status_label"], a["status_note"] = STATUS[a["status"]]


# ---------------------------------------------------------------- shared pieces
def video(key, level="h3", cls=""):
    f = VIDEOS[key]
    mins = "%d seconds" % f["seconds"]
    lines = "".join("<p>%s</p> " % esc(t) for t in f["transcript"])
    return """<div class="lc-video {cls}" data-video="{id}">
  <a class="lc-video-poster" href="https://www.youtube.com/watch?v={id}" data-play aria-label="Watch the video on YouTube: {title}, {mins}">
    <canvas data-lc-field="{art}" aria-hidden="true"></canvas>
    <span class="lc-video-k">Video <span>{mins}</span></span>
    <span class="lc-video-btn" aria-hidden="true">{play}</span>
    <{level} class="lc-video-t">{title}</{level}>
  </a>
  <details class="lc-video-tr"><summary>Read the transcript <span aria-hidden="true">+</span></summary> <div>{lines}<p class="lc-video-n">The video plays on YouTube. <a href="https://www.youtube.com/watch?v={id}">Watch on YouTube</a></p></div></details>
</div>""".format(id=f["id"], title=esc(f["title"]), mins=mins, play=PLAY, level=level, art=f["art"], lines=lines, cls=cls)


# ---------------------------------------------------------------- a look inside
# Each question on the hub carries a small sheet that shows something real from its answer: the same values as the figure or table inside.
# slug: (label on the sheet, the sheet's contents, the same thing in words for readers and software that cannot see it)
PREVIEWS = {
    "what-do-ai-agents-need-to-buy-and-sell": (
        "What an agent needs",
        '<span class="pv-five"><b>5</b><span>'
        + "".join(
            '<i style="--i:%d">%s</i>' % (i, t)
            for i, t in enumerate(["An identity", "Bounded authority", "A computable agreement", "A dry run", "A readable record"])
        )
        + "</span></span>",
        "The five things an agent needs: an identity, bounded authority, a computable agreement, a dry run and a readable record.",
    ),
    "how-to-limit-what-an-ai-agent-can-agree-to": (
        "A Mandate check",
        '<span class="pv-check"><span class="ok"><code>1.01</code> <em>Accepted</em></span><span class="no"><code>1.05</code> <em>Rejected</em></span>'
        "<small>1.05 is above the maximum 1.02</small></span>",
        "A Mandate check to try. A proposed factor of 1.01 is accepted. A proposed 1.05 is rejected, because it is above the maximum 1.02.",
    ),
    "what-does-agreements-as-data-mean": (
        "One clause, two forms",
        '<span class="pv-clause"><span class="s">&hellip;a fee equal to <mark>2%</mark> of the net sales&hellip;</span><span class="d"><i>rate</i> <b>0.02</b></span></span>',
        "One clause in two forms. The sentence says a fee equal to 2% of the net sales. The data says rate 0.02.",
    ),
    "what-is-a-predictive-agreement": (
        "A what-if, worked",
        '<span class="pv-wi"><span><i>Notice given</i> <b>March 1, 2027</b></span><small>90 days of notice</small><span><i>Takes effect</i> <b>May 30, 2027</b></span></span>',
        "A what-if, worked. Notice given on March 1, 2027 would take effect on May 30, 2027, after 90 days of notice. Nothing is signed.",
    ),
    "what-happens-to-redlining": (
        "Negotiated two ways",
        '<span class="pv-rl"><span class="a">of <del>gross</del> <ins>net</ins> sales</span><span class="b"><span class="lc-slot">rate</span> of the net sales</span></span>',
        'One clause negotiated two ways. A redline strikes "gross" and adds "net", as an illustration. On shared Terms only the value is open: the rate.',
    ),
    "how-is-universal-paper-different": (
        "What each one carries",
        '<span class="pv-cmp"><span><i>EDI</i> <b>transactions</b></span><span><i>Contract software</i> <b>documents</b></span>'
        '<span><i>Smart contracts</i> <b>code</b></span><span class="up"><i>Universal Paper</i> <b>the agreement</b></span></span>',
        "A table of six approaches and what each one carries. EDI carries transactions, contract software carries documents, smart contracts carry code, and Universal Paper carries the agreement.",
    ),
}


def preview(a):
    if a["slug"] not in PREVIEWS:
        return ""
    label, art, words = PREVIEWS[a["slug"]]
    return (
        '<span class="lc-pv"><span class="lc-pv-k" aria-hidden="true">%s</span> <span class="lc-pv-art" aria-hidden="true">%s</span>'
        '<span class="sr"> Inside this answer: %s</span></span>\n    '
    ) % (label, art, esc(words))


def status_tag(a):
    return '<span class="lc-status s-%s"><i aria-hidden="true"></i><b>%s.</b> %s</span>' % (
        a["status"],
        a["status_label"],
        a["status_note"],
    )


def row(a, level="h3", num=True, marks="", pv=False):
    pvh = preview(a) if pv else ""
    return """<li class="lc-row{haspv}" data-topic="{topic}" data-text="{text}"{fors}>
  <a href="{url}">
    {num}<span class="lc-row-main"><{level} class="lc-row-t">{title}</{level}> <span class="lc-row-b">{brief}</span>{marks}</span>
    <span class="lc-row-meta"><span>{tname}</span> <span>{min} min read</span></span>
    {pvh}<span class="lc-row-go" aria-hidden="true">{arrow}</span>
  </a>
</li>""".format(
        topic=a["topic"],
        text=esc((a["title"] + " " + a["brief"] + " " + a["short"] + " " + a["topic_name"]).lower()),
        url=a["url"],
        num='<span class="lc-row-n" aria-hidden="true">%02d</span> ' % a["n"] if num else "",
        level=level,
        title=esc(a["title"]),
        brief=esc(a["brief"]),
        tname=a["topic_name"],
        min=a["minutes"],
        arrow=ARROW,
        marks=marks,
        pvh=pvh,
        haspv=" has-pv" if pvh else "",
        fors=' data-for="%s"' % " ".join(re.findall(r'data-p="(\w+)"', marks)) if marks else "",
    )


ORG = {"@type": "Organization", "@id": "https://uppercentile.com/#org", "name": "Uppercentile", "url": "https://uppercentile.com"}


def ld(o):
    return '<script type="application/ld+json">%s</script>' % json.dumps(o, ensure_ascii=False, separators=(",", ":"))


def video_ld(key):
    f = VIDEOS[key]
    return {
        "@type": "VideoObject",
        "@id": "https://www.youtube.com/watch?v=%s" % f["id"],
        "name": f["title"],
        "description": f["line"],
        "thumbnailUrl": "https://i.ytimg.com/vi/%s/maxresdefault.jpg" % f["id"],
        "uploadDate": f["uploaded"],
        "duration": "PT%dS" % f["seconds"],
        "embedUrl": "https://www.youtube-nocookie.com/embed/%s" % f["id"],
        "url": "https://www.youtube.com/watch?v=%s" % f["id"],
        "inLanguage": "en",
        "transcript": " ".join(f["transcript"]),
        "publisher": ORG,
    }


FOOTER_FAQ = '<li><a href="/faq/">FAQ</a></li>'
FOOTER_LINE = '<li><a href="/learn/">Learn</a></li>'
CSS, JS = read("learn.css"), read("learn.js")
HCSS, HJS = hashlib.sha256(CSS.encode()).hexdigest()[:10], hashlib.sha256(JS.encode()).hexdigest()[:10]
STYLE = '<link rel="stylesheet" href="/learn/assets/learn.css?v=%s">' % HCSS
SCRIPTS = '<script src="/learn/assets/learn.js?v=%s" defer></script>' % HJS
TITLE_MAX = 60
IMAGE = {"@type": "ImageObject", "url": SITE + "/assets/og-image.png", "width": 1200, "height": 630}


def page(title, desc, url, main, lds, kind="website", meta="", links=(), trail=()):
    """What build_site.py needs to make the whole page: it adds the head, header and footer."""
    return {
        "path": url,
        "title": title,
        "desc": desc,
        "main": '<main id="main" class="lc">\n' + main + "\n</main>",
        "ld": lds,
        "kind": kind,
        "style": STYLE + ("\n" + meta if meta else ""),
        "scripts": SCRIPTS,
        "links": [("alternate", "application/json", "/learn/index.json", "Learn, every answer as data")] + list(links),
        "crumbs": [(n, SITE + u) for n, u in trail],
    }


def page_title(a):
    if a.get("seo_title"):
        return a["seo_title"]
    t = "%s | Universal Paper" % a["title"]
    return t if len(t) <= TITLE_MAX else a["title"]


def crumbs(items):
    out = []
    for name, url in items:
        out.append('<a href="%s">%s</a>' % (url, esc(name)) if url else "<span>%s</span>" % esc(name))
    return '<nav class="crumbs lc-crumbs" aria-label="Breadcrumb">%s</nav>' % '<span aria-hidden="true">/</span>'.join(out)


GROUND = "Learn explains. The specification defines. Where the two differ, the specification is right."


# ---------------------------------------------------------------- an answer's page
def article_page(a):
    toc = "".join('<li><a href="#%s">%s</a></li> ' % (hid, esc(plain(t))) for hid, t in a["heads"])
    srcs = "".join('<li><a href="%s">%s</a></li> ' % (s["url"], esc(s["label"])) for s in a["sources"])
    nxt = ARTICLES[a["n"]]["slug"] if a["n"] < len(ARTICLES) else None
    rel = "\n".join(row(BY[s], "h3", num=False) for s in a["related"] if s != nxt)
    wtoc = '<li><a href="#words">Words on this page</a></li> ' if a["gl"] else ""
    videohtml = ('<div class="lc-a-video">%s</div>' % video(a["video"], "h2")) if a.get("video") else ""
    main = """<div class="lc-progress" aria-hidden="true"><i></i></div>
<article class="lc-article" aria-labelledby="lc-h">
  <header class="wrap lc-a-head">
    {crumbs}
    <p class="lc-a-meta"><a href="/learn/?topic={topic}">{tname}</a> <span>{min} min read</span> <span>Checked <time datetime="{iso}">{day}</time></span></p>
    <h1 class="lc-a-title" id="lc-h">{title}</h1>
    <div class="lc-short"><p class="lc-short-k">Short answer</p> <p class="lc-short-t">{short}</p> <p class="lc-short-s">{status}</p></div>
  </header>
  {video}
  <div class="wrap lc-a-grid">
    <nav class="lc-toc" aria-label="On this page"><p class="lc-toc-k">On this page</p> <ol>{toc}{wtoc}<li><a href="#sources">Where this comes from</a></li> </ol></nav>
    <div class="lc-body">
{body}
      {words}
      <section class="lc-sources" aria-labelledby="sources">
        <h2 id="sources">Where this comes from</h2>
        <ul>{srcs}</ul>
        <p class="lc-ground">{ground} This page was checked against {spec} on {day}. It is not legal advice.</p>
        <p class="lc-also">Also as <a href="/learn/{slug}.md">Markdown</a> and in <a href="/learn/index.json">JSON</a>. Text licensed <a href="/license/">CC BY 4.0</a>.</p>
      </section>
    </div>
  </div>
</article>
<section class="wrap lc-next" aria-labelledby="next-h">
  <p class="eyebrow">Keep reading</p>
  <h2 class="sr" id="next-h">What to read next</h2>
  {nextq}
  <ul class="lc-list">{rel}</ul>
  <p class="lc-all"><a class="lc-go" href="/learn/">All questions {arrow}</a> <a class="lc-go" href="/playground/">Try it in the Playground {arrow}</a></p>
</section>""".format(
        crumbs=crumbs([("Universal Paper", "/"), ("Learn", "/learn/"), (a["topic_name"], None)]),
        topic=a["topic"],
        tname=a["topic_name"],
        min=a["minutes"],
        iso=CHECKED,
        day=day(CHECKED),
        title=esc(a["title"]),
        short=esc(a["short"]),
        status=status_tag(a),
        video=videohtml,
        toc=toc,
        body=a["html"],
        words=words_html(a),
        wtoc=wtoc,
        nextq=nextq(a),
        srcs=srcs,
        ground=GROUND,
        spec=SPEC,
        slug=a["slug"],
        rel=rel,
        arrow=ARROW,
    )
    full = SITE + a["url"]
    art = {
        "@context": "https://schema.org",
        "@type": "Article",
        "@id": full + "#article",
        "headline": a["title"],
        "description": a["description"],
        "abstract": a["short"],
        "url": full,
        "mainEntityOfPage": full,
        "inLanguage": "en",
        "datePublished": PUBLISHED,
        "dateModified": CHECKED,
        "author": ORG,
        "publisher": ORG,
        "license": "https://creativecommons.org/licenses/by/4.0/",
        "articleSection": a["topic_name"],
        "wordCount": a["words"],
        "isPartOf": {"@type": "CollectionPage", "@id": SITE + "/learn/", "name": "Universal Paper Learn"},
        "about": [{"@type": "Thing", "name": "Universal Paper", "url": SITE + "/"}, {"@type": "Thing", "name": a["topic_name"]}],
        "citation": [SITE + s["url"] for s in a["sources"]],
        "encoding": [{"@type": "MediaObject", "contentUrl": "%s/learn/%s.md" % (SITE, a["slug"]), "encodingFormat": "text/markdown"}],
        "image": IMAGE,
        "isAccessibleForFree": True,
        "keywords": [a["topic_name"]] + [GLOSSARY[w]["word"] for w in a["gl"]],
        "mentions": [{"@type": "DefinedTerm", "name": GLOSSARY[w]["word"], "url": "%s/glossary/#%s" % (SITE, w)} for w in a["gl"]],
    }
    if a.get("video"):
        art["video"] = video_ld(a["video"])
    qa = {
        "@context": "https://schema.org",
        "@type": "FAQPage",
        "mainEntity": [{"@type": "Question", "name": a["title"], "acceptedAnswer": {"@type": "Answer", "text": a["short"], "url": full}}],
    }
    meta = (
        '<meta property="article:published_time" content="%s"><meta property="article:modified_time" content="%s"><meta property="article:section" content="%s">'
    ) % (PUBLISHED, CHECKED, esc(a["topic_name"]))
    return page(
        page_title(a),
        a["description"],
        a["url"],
        main,
        [art, qa],
        "article",
        meta,
        [("alternate", "text/markdown", "/learn/%s.md" % a["slug"], "This answer as Markdown")],
        [("Universal Paper", "/"), ("Learn", "/learn/"), (a["title"], a["url"])],
    )


def article_md(a):
    out = [
        "# %s" % a["title"],
        "",
        "%s. %s min read. Checked %s against %s." % (a["topic_name"], a["minutes"], day(CHECKED), SPEC),
        "",
        "**Short answer.** %s" % a["short"],
        "",
        "*%s. %s*" % (a["status_label"], a["status_note"]),
        "",
    ]
    if a.get("video"):
        f = VIDEOS[a["video"]]
        out += [
            "Video: [%s](https://www.youtube.com/watch?v=%s) (%d seconds). Transcript: %s"
            % (f["title"], f["id"], f["seconds"], " ".join(f["transcript"])),
            "",
        ]
    out += (
        [body_md(a), ""]
        + words_md(a)
        + ["## Where this comes from", ""]
        + ["- [%s](%s%s)" % (s["label"], SITE, s["url"]) for s in a["sources"]]
    )
    out += [
        "",
        "%s It is not legal advice." % GROUND,
        "",
        "Related: " + "; ".join("[%s](%s%s)" % (BY[s]["title"], SITE, BY[s]["url"]) for s in a["related"]),
        "",
        "Source: %s%s. Universal Paper, created by Uppercentile. Text licensed CC BY 4.0." % (SITE, a["url"]),
        "",
    ]
    return "\n".join(out)


# ---------------------------------------------------------------- the hub's own sections
# The hub has one spine: the seven questions, in order. Two ways through them: read the answers, or watch the videos.
PATHS = [  # id, the choice, how it reads in a mark, the answers in order with one reason each, and an optional last step
    (
        "gpo",
        "A GPO",
        "for a GPO",
        [
            ("what-is-an-agentic-gpo", "What changes when agents do the work."),
            ("how-to-limit-what-an-ai-agent-can-agree-to", "How an agent's authority is bounded, and checked by everyone."),
            ("what-happens-to-redlining", "Where negotiation time goes when the wording is shared."),
        ],
        None,
    ),
    (
        "supplier",
        "A supplier",
        "for a supplier",
        [
            ("what-does-agreements-as-data-mean", "One clause in two forms: a sentence and a record."),
            ("what-happens-to-redlining", "Negotiating values instead of wording."),
            ("how-is-universal-paper-different", "Where this sits beside the EDI you already send."),
        ],
        None,
    ),
    (
        "member",
        "A member",
        "for a member",
        [
            ("what-is-an-agentic-gpo", "Agents working for you, inside limits that people set."),
            ("what-does-agreements-as-data-mean", "How a clause becomes something you can check."),
            ("what-is-a-predictive-agreement", "Ask what an agreement will do before you sign."),
        ],
        None,
    ),
    (
        "builder",
        "A builder",
        "for a builder",
        [
            ("what-do-ai-agents-need-to-buy-and-sell", "The five things an agent needs before it can transact."),
            ("how-to-limit-what-an-ai-agent-can-agree-to", "Mandates: the bounds every engine enforces."),
            ("what-is-a-predictive-agreement", "Dry runs computed from the agreement's own rules."),
        ],
        ("/developers/", "Then the developer guide"),
    ),
]


def marks(a):
    """The lines a question gains when a reader says where they sit. Hidden until then."""
    out = ""
    for pid, _name, mark, steps, _then in PATHS:
        for i, (slug, why) in enumerate(steps):
            if slug == a["slug"]:
                out += ' <span class="lc-for" data-p="%s"><b>%d of %d %s.</b> %s</span>' % (pid, i + 1, len(steps), mark, esc(why))
    return out


def roles():
    radios = '<input class="sr" type="radio" name="role" id="role-all" checked><label for="role-all">Everyone</label> '
    radios += "".join(
        '<input class="sr" type="radio" name="role" id="role-%s"><label for="role-%s">%s</label> ' % (pid, pid, esc(name))
        for pid, name, mark, steps, then in PATHS
    )
    css = ""
    for pid, _name, _mark, _steps, _then in PATHS:
        g = "#role-%s:checked~" % pid
        css += '%s.lc-list [data-for~="%s"] .lc-for[data-p="%s"],%s.lc-role-then[data-p="%s"]{display:block}' % (g, pid, pid, g, pid)
        css += '%s.lc-list .lc-row[data-for~="%s"] .lc-row-b{display:none}' % (g, pid)
        css += '%s.lc-list .lc-row:not([data-for~="%s"]) a:not(:hover):not(:focus-visible){opacity:.4}' % (g, pid)
    thens = "".join(
        ' <p class="lc-role-then" data-p="%s"><a class="lc-go" href="%s">%s %s</a></p>' % (pid, then[0], then[1], ARROW)
        for pid, name, mark, steps, then in PATHS
        if then
    )
    return radios, css, thens


def nextq(a):
    if a["n"] < len(ARTICLES):
        b = ARTICLES[a["n"]]
        return (
            '<a class="lc-nextq" href="%s"><canvas data-lc-field="agents" aria-hidden="true"></canvas> <span class="lc-nextq-k">Next question <span>%02d of %02d</span></span> '
            '<h3 class="lc-nextq-t">%s</h3> <span class="lc-nextq-b">%s</span> <span class="lc-nextq-go">Read the answer %s</span></a>'
        ) % (b["url"], b["n"], len(ARTICLES), esc(b["title"]), esc(b["brief"]), ARROW)
    return (
        '<a class="lc-nextq" href="/playground/"><canvas data-lc-field="data" aria-hidden="true"></canvas> <span class="lc-nextq-k">That was the last question <span>%02d of %02d</span></span> '
        '<h3 class="lc-nextq-t">Now try it yourself.</h3> <span class="lc-nextq-b">Change a live agreement in the browser and watch what follows.</span> '
        '<span class="lc-nextq-go">Open the playground %s</span></a>'
    ) % (a["n"], len(ARTICLES), ARROW)


# ---------------------------------------------------------------- the way in: a band for the FAQ page and one line for the footer
FAQ_LEADS = ["what-is-an-agentic-gpo", "what-does-agreements-as-data-mean", "how-is-universal-paper-different"]


def faq_band():
    lis = "".join(
        '<li><a href="%s"><span aria-hidden="true">%02d</span> <b>%s</b> %s</a></li> ' % (BY[s]["url"], i + 1, esc(BY[s]["title"]), ARROW)
        for i, s in enumerate(FAQ_LEADS)
    )
    return f"""<!-- Learn: start here. Goes on the FAQ page between the hero and the category cards. -->
<style>
.faq-start{{margin-block:clamp(4px,1.6vw,20px) clamp(28px,4vw,56px)}}
.faq-start-in{{position:relative;isolation:isolate;overflow:hidden;display:grid;grid-template-columns:minmax(0,5fr) minmax(0,6fr);gap:clamp(24px,5vw,80px);align-items:center;padding:clamp(26px,4.4vw,60px);border-radius:var(--r-xl);background:var(--navy);color:#fff}}
.faq-start canvas{{position:absolute;inset:0;width:100%;height:100%;z-index:-1;opacity:.4}}
.faq-start .eyebrow{{color:rgba(255,255,255,.7)}}
.faq-start h2{{margin:0;font:400 clamp(34px,4.2vw,60px)/1 var(--serif);letter-spacing:-.03em}}
.faq-start h2 em{{display:block;font-style:normal;color:var(--lilac)}}
.faq-start-copy p:not(.eyebrow){{margin:clamp(16px,2vw,24px) 0 clamp(22px,2.6vw,32px);max-width:40ch;font-size:clamp(16px,1.3vw,18px);line-height:1.55;color:rgba(255,255,255,.82)}}
.faq-start-list{{list-style:none;margin:0;padding:0;border-top:1px solid rgba(255,255,255,.2)}}
.faq-start-list a{{display:grid;grid-template-columns:30px minmax(0,1fr) 18px;gap:14px;align-items:center;padding:clamp(16px,1.8vw,22px) 8px;border-bottom:1px solid rgba(255,255,255,.2);color:#fff;text-decoration:none;transition:padding .4s var(--ease),background .3s}}
.faq-start-list a:hover,.faq-start-list a:focus-visible{{padding-left:20px;background:rgba(255,255,255,.07)}}
.faq-start-list b{{font:400 clamp(19px,1.8vw,26px)/1.12 var(--serif);letter-spacing:-.02em}}
.faq-start-list span{{font:500 11px/1 var(--mono);font-variation-settings:"MONO" 1;letter-spacing:.12em;color:rgba(255,255,255,.6)}}
.faq-start-list .ico{{width:18px;height:18px;opacity:.6;transition:transform .3s var(--ease),opacity .3s}}
.faq-start-list a:hover .ico{{transform:translateX(4px);opacity:1}}
@media (max-width:860px){{.faq-start-in{{grid-template-columns:minmax(0,1fr)}}}}
@media (prefers-reduced-motion:reduce){{.faq-start-list a,.faq-start-list .ico{{transition:none}}}}
</style>
<section class="wrap faq-start" aria-labelledby="faq-start-h">
  <div class="faq-start-in">
    <canvas id="faqStartArt" aria-hidden="true"></canvas>
    <div class="faq-start-copy">
      <p class="eyebrow">Start here</p>
      <h2 id="faq-start-h">New to this? <em>Read the basics first.</em></h2>
      <p>Longer answers and short videos on agentic GPOs and agreements as data.</p>
      <a class="btn light" href="/learn/">Open Learn {ARROW}</a>
    </div>
    <ol class="faq-start-list">{lis}</ol>
  </div>
</section>
<script>addEventListener('load',function(){{var c=document.getElementById('faqStartArt');if(c&&window.UPField)try{{UPField(c,{{palette:['#CDBEFF','#CDBEFF','#CDBEFF','#CDBEFF','#FF6A4A','#CDBEFF'],base:['#19173F','#1D1A49','#2B2668'],glows:[],twist:.9,density:.3}})}}catch(e){{}}}});</script>
<!-- Learn: end -->"""


# ---------------------------------------------------------------- the hub
HUB_TITLE = "Learn | Agentic GPOs and agreements as data, explained"
HUB_DESC = "Plain answers about agentic GPOs, what AI agents need to buy and sell, agreements as data, predictive agreements and redlining. Checked against the spec."


def hub_page():
    lead = ARTICLES[0]
    slips = "".join(
        '<a class="lc-slip s%d" href="%s"><span class="lc-slip-k">%s</span> <b>%s</b> <span class="lc-slip-go">Read the answer %s</span></a> '
        % (i + 1, a["url"], a["topic_name"], esc(a["title"]), ARROW)
        for i, a in enumerate(
            [BY["what-does-agreements-as-data-mean"], BY["what-do-ai-agents-need-to-buy-and-sell"], BY["what-happens-to-redlining"]]
        )
    )
    radios, rcss, thens = roles()
    rows = "\n".join(row(a, "h3", True, marks(a), pv=True) for a in ARTICLES[1:])
    videos = "\n".join(
        '<div class="lc-watch-i">%s<p class="lc-watch-l">%s <a class="lc-go" href="%s">Read the answer %s</a></p></div>'
        % (video(k, "h3"), esc(f["line"]), next(a["url"] for a in ARTICLES if a.get("video") == k), ARROW)
        for k, f in VIDEOS.items()
    )
    main = """<div class="wrap lc-hero">
  {crumbs}
  <div class="lc-hero-grid">
    <div class="lc-hero-copy">
      <h1 class="display lc-display">Group purchasing <em>in the age of agents.</em></h1>
      <p class="lede">Plain answers to the questions GPOs, suppliers, members and builders are starting to ask. Each one is checked against the open specification.</p>
      <form class="searchbar lc-search" role="search" action="#questions" onsubmit="return false">
        <svg class="ico" aria-hidden="true"><use href="#i-search"/></svg>
        <label class="sr" for="lcq">Find a question</label><input id="lcq" type="search" placeholder="Find a question. Try &ldquo;Mandate&rdquo; or &ldquo;redlining&rdquo;" autocomplete="off">
      </form>
      <p class="lc-facts"><a href="#questions">{n} answers</a> <a href="#videos">{nf} videos</a> <span>Checked against {spec}</span></p>
    </div>
    <div class="lc-fan" role="group" aria-label="Three questions people ask">{slips}</div>
  </div>
</div>

<section class="wrap lc-questions" id="questions" aria-labelledby="questions-h">
  <div class="lc-sec-head"><div><p class="eyebrow">Read</p> <h2 class="h2" id="questions-h">Seven questions, in order.</h2></div> <p class="lc-sec-n">Each builds on the one before. Start at the top, or say where you sit and three are marked for you.</p></div>
  <style>{rcss}</style>
  <div class="lc-role-set" role="radiogroup" aria-label="Where you sit">
    <span class="lc-role-k" aria-hidden="true">Reading as</span> {radios}
    <p class="lc-count" id="lc-count" role="status"></p>
    <ol class="lc-list" id="lc-list">
<li class="lc-lead" data-text="{ltext}" data-for="{lfor}">
  <div class="lc-spot">
    <div class="lc-spot-copy">
      <p class="eyebrow">Start here <span aria-hidden="true">01</span></p>{lmarks}
      <h3 class="lc-spot-t"><a href="{lurl}">{ltitle}</a></h3>
      <p class="lc-spot-d">{lshort}</p>
      <p class="lc-spot-go"><a class="btn light" href="{lurl}">Read the answer {arrow}</a> <span>{lmin} min read</span></p>
    </div>
    {lvideo}
  </div>
</li>
{rows}
    </ol>{thens}
    <p class="lc-none" id="lc-none" hidden>No question matches. <button type="button" class="lc-reset" id="lc-reset">Show every question</button></p>
  </div>
</section>


<section class="wrap lc-watch" id="videos" aria-labelledby="watch-h">
  <div class="lc-sec-head"><div><p class="eyebrow">Watch</p> <h2 class="h2" id="watch-h">Short on time?</h2></div> <p class="lc-sec-n">Two short videos, for questions 1 and 4. The words spoken in each are on this page.</p></div>
  <div class="lc-watch-grid">
{videos}
  </div>
</section>

<section class="wrap lc-more" aria-labelledby="more-h">
  <div class="lc-sec-head"><div><p class="eyebrow">Then</p> <h2 class="h2" id="more-h">Go deeper.</h2></div></div>
  <div class="cgrid">
    <a class="ccard c-lilac has-go" href="/playground/"><span class="fn">Try it</span><h3>Playground</h3><p>Change a live agreement in the browser and watch what follows.</p><span class="go" aria-hidden="true">{arrow}</span></a>
    <a class="ccard c-sun has-go" href="/verify/"><span class="fn">Check one</span><h3>Verify</h3><p>Drop in an agreement's record and see where it stands.</p><span class="go" aria-hidden="true">{arrow}</span></a>
    <a class="ccard c-mint has-go" href="/faq/"><span class="fn">Short answers</span><h3>FAQ</h3><p>What the language is, how it works and how it is licensed.</p><span class="go" aria-hidden="true">{arrow}</span></a>
    <a class="ccard c-navy has-go" href="/research/"><span class="fn">The evidence</span><h3>Research</h3><p>Experiments, with what held and what did not.</p><span class="go" aria-hidden="true">{arrow}</span></a>
  </div>
  <p class="lc-ground">{ground} Every answer is also <a href="/learn/index.json">data</a> and <a href="/learn.md">Markdown</a>.</p>
</section>""".format(
        crumbs=crumbs([("Universal Paper", "/"), ("Learn", None)]),
        n=len(ARTICLES),
        nf=len(VIDEOS),
        spec=SPEC,
        slips=slips,
        lurl=lead["url"],
        ltitle=esc(lead["title"]),
        lshort=esc(lead["short"]),
        lmin=lead["minutes"],
        lvideo=video(lead["video"], "h3", "on-navy"),
        rows=rows,
        videos=videos,
        arrow=ARROW,
        ground=GROUND,
        radios=radios,
        rcss=rcss,
        thens=thens,
        lmarks=marks(lead),
        ltext=esc((lead["title"] + " " + lead["brief"] + " " + lead["short"] + " " + lead["topic_name"]).lower()),
        lfor=" ".join(re.findall(r'data-p="(\w+)"', marks(lead))),
    )
    col = {
        "@context": "https://schema.org",
        "@type": "CollectionPage",
        "@id": SITE + "/learn/",
        "name": "Universal Paper Learn",
        "url": SITE + "/learn/",
        "description": HUB_DESC,
        "inLanguage": "en",
        "dateModified": CHECKED,
        "publisher": ORG,
        "license": "https://creativecommons.org/licenses/by/4.0/",
        "encoding": [
            {"@type": "MediaObject", "contentUrl": SITE + "/learn/index.json", "encodingFormat": "application/json"},
            {"@type": "MediaObject", "contentUrl": SITE + "/learn.md", "encodingFormat": "text/markdown"},
        ],
        "mainEntity": {
            "@type": "ItemList",
            "numberOfItems": len(ARTICLES),
            "itemListElement": [
                {
                    "@type": "ListItem",
                    "position": a["n"],
                    "item": {
                        "@type": "Article",
                        "@id": SITE + a["url"] + "#article",
                        "name": a["title"],
                        "headline": a["title"],
                        "url": SITE + a["url"],
                        "description": a["brief"],
                        "abstract": a["short"],
                        "articleSection": a["topic_name"],
                        "datePublished": PUBLISHED,
                    },
                }
                for a in ARTICLES
            ],
        },
        "hasPart": [video_ld(k) for k in VIDEOS],
        "image": IMAGE,
        "isAccessibleForFree": True,
        "about": [{"@type": "Thing", "name": n} for n, _d in TOPICS.values()],
        "isPartOf": {"@type": "WebSite", "name": "Universal Paper", "url": SITE + "/"},
    }
    return page(
        HUB_TITLE,
        HUB_DESC,
        "/learn/",
        main,
        [col],
        "website",
        "",
        [("alternate", "text/markdown", "/learn.md", "Learn as Markdown")],
        [("Universal Paper", "/"), ("Learn", "/learn/")],
    )


def hub_md():
    out = [
        "# Universal Paper Learn",
        "",
        "Group purchasing in the age of agents. Plain answers to the questions GPOs, suppliers, members and builders are starting to ask. "
        "Each one is checked against the open specification (%s, checked %s)." % (SPEC, day(CHECKED)),
        "",
        GROUND,
        "",
    ]
    for t, (name, line) in TOPICS.items():
        out += ["## %s" % name, "", line, ""]
        for a in [x for x in ARTICLES if x["topic"] == t]:
            out += [
                "### [%s](%s%s)" % (a["title"], SITE, a["url"]),
                "",
                a["short"],
                "",
                "%s. %s Markdown: %s/learn/%s.md" % (a["status_label"], a["status_note"], SITE, a["slug"]),
                "",
            ]
            if a["slug"] in PREVIEWS:
                out += ["Inside: %s" % PREVIEWS[a["slug"]][2], ""]
    out += ["## Reading paths", ""]
    for _pid, name, who, steps, _then in PATHS:
        out += [
            "- **%s.** Three to start with %s: %s"
            % (name, who, " Then ".join("[%s](%s%s)" % (BY[s]["title"], SITE, BY[s]["url"]) for s, w in steps))
        ]
    out += ["", "## Videos", ""]
    for f in VIDEOS.values():
        out += [
            "- [%s](https://www.youtube.com/watch?v=%s), %d seconds. Transcript: %s"
            % (f["title"], f["id"], f["seconds"], " ".join(f["transcript"]))
        ]
    out += ["", "As data: %s/learn/index.json. Universal Paper, created by Uppercentile. Text licensed CC BY 4.0." % SITE, ""]
    return "\n".join(out)


def index_json():
    return {
        "name": "Universal Paper Learn",
        "url": SITE + "/learn/",
        "description": HUB_DESC,
        "note": GROUND,
        "spec": SPEC,
        "checked": CHECKED,
        "license": "CC-BY-4.0",
        "publisher": "Uppercentile",
        "topics": [{"id": t, "name": n, "description": d} for t, (n, d) in TOPICS.items()],
        "statuses": [{"id": s, "label": l, "meaning": m} for s, (l, m) in STATUS.items()],
        "answers": [
            {
                "number": a["n"],
                "slug": a["slug"],
                "url": SITE + a["url"],
                "markdown": "%s/learn/%s.md" % (SITE, a["slug"]),
                "question": a["title"],
                "short_answer": a["short"],
                "brief": a["brief"],
                "topic": a["topic"],
                "status": a["status"],
                "minutes": a["minutes"],
                "words": a["words"],
                "published": PUBLISHED,
                "checked": CHECKED,
                "sections": [{"id": h, "title": plain(t)} for h, t in a["heads"]],
                "sources": [{"label": s["label"], "url": SITE + s["url"]} for s in a["sources"]],
                "related": [SITE + BY[s]["url"] for s in a["related"]],
                "video": a.get("video"),
                "inside": PREVIEWS[a["slug"]][2] if a["slug"] in PREVIEWS else None,
                "glossary": [
                    {"word": GLOSSARY[w]["word"], "definition": GLOSSARY[w]["plain"], "url": "%s/glossary/#%s" % (SITE, w)} for w in a["gl"]
                ],
            }
            for a in ARTICLES
        ],
        "paths": [
            {"id": pid, "for": name, "answers": [{"url": SITE + BY[s]["url"], "why": w} for s, w in steps]}
            for pid, name, who, steps, then in PATHS
        ],
        "videos": [
            {
                "id": k,
                "title": f["title"],
                "url": "https://www.youtube.com/watch?v=%s" % f["id"],
                "seconds": f["seconds"],
                "uploaded": f["uploaded"],
                "transcript": " ".join(f["transcript"]),
            }
            for k, f in VIDEOS.items()
        ],
    }


# ---------------------------------------------------------------- checks, then write
def text_of(h):
    return re.sub(r"\s+", " ", html.unescape(re.sub(r"<[^>]+>", " ", re.sub(r"<(script|style)\b.*?</\1>", " ", h, flags=re.S))))


def check():
    errs = []
    if len(ARTICLES) != 7 or len(VIDEOS) != 2:  # the hub says "Seven questions" and "Two short videos" in words
        errs.append("the hub's words say 7 answers and 2 videos; update them")
    for a in ARTICLES:
        where = a["file"]
        if len(a["brief"]) > 140:
            errs.append("%s: brief is %d characters" % (where, len(a["brief"])))
        if len(a["description"]) > 160:
            errs.append("%s: description is %d characters" % (where, len(a["description"])))
        if len(a["short"].split()) > 60:
            errs.append("%s: short answer is %d words" % (where, len(a["short"].split())))
        for s in a["related"]:
            if s not in BY:
                errs.append("%s: related answer %s does not exist" % (where, s))
        if a.get("video") and a["video"] not in VIDEOS:
            errs.append("%s: no video %s" % (where, a["video"]))
        for m in re.finditer(r'href="(/learn/[^"#?]*)', a["html"]):
            if m.group(1) not in [x["url"] for x in ARTICLES] + ["/learn/"]:
                errs.append("%s: link to %s goes nowhere" % (where, m.group(1)))
        mine = a["short"] + a["brief"] + a["description"] + a["title"] + text_of(a["html"])
        for bad in ("—", "–"):
            if bad in mine:
                errs.append("%s: a dash that the copy rules do not allow" % where)
        for w in re.findall(r"\b(colour|organisation|favour|licence|behaviour|centre|programme|recognise|standardise)\w*", mine, re.I):
            errs.append("%s: British spelling %s" % (where, w))
    extra = " ".join(
        [l + w for l, art, w in PREVIEWS.values()]
        + [who + " ".join(w for s, w in steps) for pid, name, who, steps, then in PATHS]
        + [GLOSSARY[w]["plain"] for a in ARTICLES for w in a["gl"]]
    )
    if "—" in extra or "–" in extra:
        errs.append("a dash in a path or a definition")
    for s in PREVIEWS:
        if s not in BY:
            errs.append("preview: no answer %s" % s)
    for pid, _name, _who, steps, _then in PATHS:
        for s, _w in steps:
            if s not in BY:
                errs.append("path %s: no answer %s" % (pid, s))
    if errs:
        sys.exit("\n".join(errs))


def pages():
    """Every page of the section, hub first."""
    check()
    return [hub_page()] + [article_page(a) for a in ARTICLES]


def files():
    """Every other file the section serves, by path from the site root."""
    out = {"learn/%s.md" % a["slug"]: article_md(a) for a in ARTICLES}
    out["learn/index.json"] = json.dumps(index_json(), indent=2, ensure_ascii=False) + "\n"
    out["learn/assets/learn.css"], out["learn/assets/learn.js"] = CSS, JS
    out["learn.md"] = hub_md()
    return out


def llms_lines():
    lines = [
        "- [Learn](%s/learn/): plain answers about agentic GPOs, what agents need to buy and sell, agreements as data, predictive agreements, redlining and how the language "
        "sits beside other standards. It explains and defines nothing; where it and the specification differ, the specification is right. As Markdown: %s/learn.md. "
        "As data: %s/learn/index.json" % (SITE, SITE, SITE)
    ]
    return lines + ["  - [%s](%s/learn/%s.md): %s" % (a["title"], SITE, a["slug"], a["short"]) for a in ARTICLES]


def search_entries():
    out = [
        {
            "t": "Learn",
            "s": "Agentic GPOs and agreements as data, explained",
            "u": "/learn/",
            "k": "page",
            "h": [("questions", "Seven questions, in order"), ("videos", "Two short videos")],
        }
    ]
    return out + [
        {"t": a["title"], "s": "Learn: " + a["topic_name"], "u": a["url"], "k": "page", "h": [(h, plain(t)) for h, t in a["heads"]]}
        for a in ARTICLES
    ]


def faq_links():
    """FAQ answer id -> the Learn answers that cite it, so the FAQ can point to the longer answer."""
    out = {}
    for a in ARTICLES:
        for src in a["sources"]:
            if src["url"].startswith("/faq/#"):
                out.setdefault(src["url"][6:], []).append((a["url"], a["title"]))
    return out


def llms_full():
    """Every answer as Markdown, for llms-full.txt."""
    return [("%s%s" % (SITE, a["url"]), article_md(a)) for a in ARTICLES]


def search_data():
    """The answers as the FAQ page's search needs them: address, question, topic and the words to find them by."""
    return [
        {"u": a["url"], "q": a["title"], "g": a["topic_name"], "a": " ".join([a["brief"], a["short"], text_of(a["html"])])}
        for a in ARTICLES
    ]
