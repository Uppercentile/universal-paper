"""Builds the Universal Paper changelog page from CHANGELOG.md. Python 3, standard library only.

    python3 build_changelog.py CHANGELOG.md page-shell.html OUT [YYYY-MM-DD]

Writes OUT/changelog/index.html (the page), OUT/changelog/index.json and OUT/changelog/feed.xml (for agents and
feed readers) and OUT/changelog.md (the source file, byte for byte). The page holds the same words as the source:
nothing is added to an entry, removed from it or reordered. page-shell.html is any page of the live site; its
header, footer and styles are kept and its title, description, styles and <main> are replaced."""

import datetime
import hashlib
import html
import json
import os
import re
import sys

SRC, SHELL, OUT = sys.argv[1:4]
TODAY = sys.argv[4] if len(sys.argv) > 4 else datetime.date.today().isoformat()
SITE = "https://universalpaper.org"
REPO = "https://github.com/Uppercentile/universal-paper"
PYPI = "https://pypi.org/project/universal-paper"
esc = lambda s: html.escape(s, quote=True)
raw = open(SRC, "rb").read()
text = raw.decode("utf-8")


# ---------- read the source (Keep a Changelog layout)
def parse(md):
    intro, releases, cur, sec, para = [], [], None, None, []

    def flush():
        nonlocal para
        if para:
            p = " ".join(para)
            para = []
            if cur is None:
                intro.append(p)
            elif sec is None:
                cur["notes"].append(p)
            else:
                sec["after"].append(p)

    for line in md.split("\n"):
        m = re.match(r"^## \[(.+?)\](?: - (\d{4}-\d{2}-\d{2}))?\s*$", line)
        if m:
            flush()
            cur = {"label": m.group(1), "date": m.group(2), "notes": [], "sections": []}
            sec = None
            releases.append(cur)
            continue
        m = re.match(r"^### (.+?)\s*$", line)
        if m and cur is not None:
            flush()
            h = m.group(1)
            sec = {"heading": h, "type": h.split()[0].lower(), "validity": "validity" in h.lower(), "entries": [], "after": []}
            cur["sections"].append(sec)
            continue
        if line.startswith("# "):
            continue
        m = re.match(r"^- (.*)$", line)
        if m and sec is not None:
            flush()
            sec["entries"].append(m.group(1))
            continue
        if line.startswith("  ") and sec is not None and sec["entries"] and not para:
            sec["entries"][-1] += " " + line.strip()
            continue
        if not line.strip():
            flush()
        else:
            para.append(line.strip())
    flush()
    return intro, releases


INTRO, RELEASES = parse(text)
for r in RELEASES:
    r["released"] = bool(r["date"])
    r["final"] = bool(re.match(r"^\d+\.\d+\.\d+$", r["label"]))
    r["id"] = "unreleased" if not r["released"] else "v" + re.sub(r"[^0-9A-Za-z]+", "-", r["label"])
    for s in r["sections"]:
        s["flags"] = [s["validity"] or "**Validity**" in e for e in s["entries"]]
ENTRIES = [(r, s, e, f) for r in RELEASES for s in r["sections"] for e, f in zip(s["entries"], s["flags"])]
ORDER = ["added", "changed", "deprecated", "removed", "fixed", "security"]
TYPES = sorted({s["type"] for _, s, _, _ in ENTRIES}, key=lambda t: (ORDER.index(t) if t in ORDER else len(ORDER), t))
COUNT = {t: sum(1 for _, s, _, _ in ENTRIES if s["type"] == t) for t in TYPES}
N_VALID = sum(1 for *_, f in ENTRIES if f)
DATED = [r for r in RELEASES if r["released"]]
LATEST = next((r for r in DATED if r["final"]), DATED[0] if DATED else None)
UPDATED = TODAY if any(not r["released"] and r["sections"] for r in RELEASES) else (DATED[0]["date"] if DATED else TODAY)


def long_date(d):
    y, m, dd = map(int, d.split("-"))
    return "%s %d, %d" % (
        ["January", "February", "March", "April", "May", "June", "July", "August", "September", "October", "November", "December"][m - 1],
        dd,
        y,
    )


# ---------- inline Markdown: code, bold, links. Nothing else is interpreted.
def inline(s, lead=False):
    out = []
    for part in re.split(r"(`[^`]*`)", s):
        if part.startswith("`") and part.endswith("`") and len(part) >= 2:
            out.append("<code>%s</code>" % esc(part[1:-1]))
            continue
        p = esc(part)
        p = re.sub(r"\*\*(.+?)\*\*", r"<strong>\1</strong>", p)

        def link(m):
            u = html.unescape(m.group(2))
            if not re.match(r"^(https?:|/|#)", u):
                u = REPO + "/blob/main/" + u.lstrip("./")
            ext = ' rel="noopener"' if u.startswith("http") and not u.startswith(SITE) else ""
            return '<a href="%s"%s>%s</a>' % (esc(u), ext, m.group(1))

        out.append(re.sub(r"\[([^\]]+)\]\(([^)\s]+)\)", link, p))
    h = "".join(out)
    if lead:  # a short "Topic:" at the start of an entry is set in bold. The words are unchanged.
        m = re.match(r"^([^<:]{3,44}): ", h)
        if m:
            h = '<b class="cl-lead">%s:</b> %s' % (m.group(1), h[m.end() :])
    return h


ICON = {"added": "i-plus", "changed": "i-compare", "fixed": "i-check", "removed": "i-x", "deprecated": "i-pause", "security": "i-alert"}


def chip(kind, label, n=None):
    return '<span class="cl-chip t-%s"><svg class="ico" aria-hidden="true"><use href="#%s"/></svg>%s%s</span>' % (
        kind,
        ICON.get(kind, "i-i") if kind != "validity" else "i-alert",
        label,
        "<i>%d</i>" % n if n is not None else "",
    )


def release_html(r, with_id=True):
    is_latest = r is LATEST
    links = []
    if r["final"]:
        links.append(
            '<a href="%s/releases/tag/v%s" rel="noopener">GitHub release<svg class="ico" aria-hidden="true"><use href="#i-ext"/></svg></a>'
            % (REPO, esc(r["label"]))
        )
        links.append(
            '<a href="%s/%s/" rel="noopener">PyPI<svg class="ico" aria-hidden="true"><use href="#i-ext"/></svg></a>'
            % (PYPI, esc(r["label"]))
        )
    n = sum(len(s["entries"]) for s in r["sections"])
    head = """<header class="cl-side">
        <h2 class="cl-ver" id="%s-h">%s</h2>
        <p class="cl-date">%s</p>
        %s<p class="cl-n">%s</p>
        <p class="cl-links">%s<button class="cl-copy" type="button" data-copy="%s/changelog/#%s"><svg class="ico" aria-hidden="true"><use href="#i-link"/></svg>Copy link</button></p>
      </header>""" % (
        r["id"],
        esc(r["label"]) if r["released"] else "Unreleased",
        '<time datetime="%s">%s</time>' % (r["date"], long_date(r["date"])) if r["released"] else "Merged, not yet in a numbered release",
        '<p class="cl-tags"><span class="cl-latest">Latest</span></p>' if is_latest else "",
        ("%d change%s" % (n, "" if n == 1 else "s")) if n else "First working draft",
        "".join(links),
        SITE,
        r["id"],
    )
    body = "".join('<p class="cl-note">%s</p>' % inline(p) for p in r["notes"])
    for s in r["sections"]:
        kind = "validity" if s["validity"] else s["type"]
        items = "".join(
            '<li data-t="%s"%s>%s%s</li>'
            % (
                s["type"],
                ' data-v="1"' if f else "",
                inline(e, lead=True),
                (" " + chip("validity", "Validity")) if f and not s["validity"] else "",
            )
            for e, f in zip(s["entries"], s["flags"])
        )
        body += '<section class="cl-group%s" data-t="%s"><h3>%s<span class="sr"> in %s</span></h3><ul>%s</ul>%s</section>' % (
            " is-validity" if s["validity"] else "",
            s["type"],
            chip(kind, esc(s["heading"]), len(s["entries"])),
            esc(r["label"]),
            items,
            "".join('<p class="cl-note">%s</p>' % inline(p) for p in s["after"]),
        )
    return '<article class="cl-rel%s" id="%s" aria-labelledby="%s-h">%s<div class="cl-body">%s</div></article>' % (
        "" if r["released"] else " is-next",
        r["id"],
        r["id"],
        head,
        body,
    )


# ---------- the page
VALID_NOTE = next((p for p in INTRO if "Validity" in p), "")
m = re.search(r"(Until 1\.0.*)$", VALID_NOTE)
VALID_SENT = m.group(1) if m else VALID_NOTE
seg = "".join(
    '<label><input type="radio" name="t" value="%s"%s><span>%s<i>%d</i></span></label>' % (v, " checked" if i == 0 else "", lab, n)
    for i, (v, lab, n) in enumerate(
        [("all", "All", len(ENTRIES))]
        + [(t, t.capitalize(), COUNT[t]) for t in TYPES]
        + ([("validity", "Validity", N_VALID)] if N_VALID else [])
    )
)
FILTERS = ["all"] + TYPES + (["validity"] if N_VALID else [])

MAIN = """<main id="main">
<svg width="0" height="0" style="position:absolute" aria-hidden="true"><symbol id="i-alert" viewBox="0 0 24 24"><path d="M12 4.5 21 20H3z"/><path d="M12 10.5v4M12 17.2v.01"/></symbol><symbol id="i-feed" viewBox="0 0 24 24"><path d="M5 11a8 8 0 0 1 8 8M5 5a14 14 0 0 1 14 14"/><circle cx="5.5" cy="18.5" r="1.2"/></symbol></svg>
  <div class="wrap phero">
    <nav class="crumbs" aria-label="Breadcrumb"><a href="/">Universal Paper</a><span aria-hidden="true">/</span><span>Changelog</span></nav>
    <h1 class="display">What changed, and when.</h1>
    <p class="lede">Every notable change to the specification, the Term library and the reference implementations, newest first. This page is made from <a href="{{REPO}}/blob/main/CHANGELOG.md" {{LINK}}>CHANGELOG.md</a> in the repository and holds the same words.</p>
    <div class="ctas"><button class="btn dark" type="button" data-copy="{{SITE}}/changelog/feed.xml"><svg class="ico" aria-hidden="true"><use href="#i-feed"/></svg>Copy the feed address</button><a class="btn ghost" href="{{REPO}}/releases" rel="noopener">Releases on GitHub</a></div>
    <p class="cl-stats">{{STATS}}</p>
  </div>

  <section class="band tight cl-top" aria-label="How to read this page">
    <div class="wrap">
      <div class="cl-valid"><span class="cl-vicon"><svg class="ico" aria-hidden="true"><use href="#i-alert"/></svg></span>
        <p><b>Validity.</b> {{VALID}}</p>
        {{VALIDBTN}}</div>
    </div>
  </section>

  <div class="cl-bar" id="clBar" hidden><div class="wrap"><form class="cl-seg" id="clForm" aria-label="Show changes of one kind">{{SEG}}</form><p class="cl-count" id="clCount" aria-live="polite">{{TOTAL}} changes</p></div></div>

  <section class="band tight cl-list" aria-label="Releases">
    <div class="wrap">
      {{RELEASES}}
      <p class="cl-empty" id="clEmpty" hidden>No changes of this kind yet.</p>
    </div>
  </section>

  <section class="band tight" aria-labelledby="how-h">
    <div class="wrap cl-how">
      <div><p class="eyebrow">How a change gets here</p><h2 class="h3" id="how-h">Proposed in public, then recorded.</h2></div>
      <p>Today a change starts as a <a href="{{REPO}}/issues" {{LINK}} rel="noopener">GitHub issue</a>, and a wording fix can go straight to a pull request that follows the <a href="{{REPO}}/blob/main/CONTRIBUTING.md" {{LINK}} rel="noopener">contributing guide</a>. The <a href="/spec/neutrality-charter/" {{LINK}}>neutrality charter</a> plans numbered requests for comment. That process is provisional, and none has been opened.</p>
    </div>
  </section>

  <section class="band tight" aria-labelledby="agents-h">
    <div class="wrap">
      <div class="cl-agents">
        <div><p class="eyebrow">For agents and tools</p><h2 class="h3" id="agents-h">Read it without the page.</h2>
          <p>Every release and every change as data, with a flag on each change marked Validity. An agent that keeps records can check here whether the rules have changed since a record was made.</p></div>
        <div><div class="cmd url"><code>{{SITE}}/changelog/index.json</code><button class="cbtn" type="button" data-copy="{{SITE}}/changelog/index.json"><svg class="ico" style="width:14px;height:14px" aria-hidden="true"><use href="#i-copy"/></svg>Copy</button></div>
          <p class="cl-alinks"><a href="/changelog/index.json">Open the data</a><a href="/changelog.md">Markdown</a><a href="/changelog/feed.xml">Feed</a><a href="/llms.txt">llms.txt</a></p></div>
      </div>
    </div>
  </section>
<script>
(function () {
  /* The kind to show comes from this fixed list, by the position of the ticked choice. No text read from the page is used as an address or as markup. */
  var KINDS = {{KINDS}}, bar = document.getElementById('clBar'), form = document.getElementById('clForm'), count = document.getElementById('clCount'), empty = document.getElementById('clEmpty');
  if (!bar || !form) return;
  bar.hidden = false;
  var rels = [].slice.call(document.querySelectorAll('.cl-rel'));
  function kind() { var r = form.querySelectorAll('input[name="t"]'); for (var i = 0; i < KINDS.length && i < r.length; i++) if (r[i].checked) return KINDS[i]; return KINDS[0]; }
  function apply() {
    var k = kind(), shown = 0, total = 0;
    rels.forEach(function (rel) {
      var any = 0;
      [].forEach.call(rel.querySelectorAll('.cl-group'), function (g) {
        var n = 0;
        [].forEach.call(g.querySelectorAll('li'), function (li) {
          total++;
          var on = k === 'all' || (k === 'validity' ? li.hasAttribute('data-v') : li.getAttribute('data-t') === k);
          li.hidden = !on; if (on) n++;
        });
        g.hidden = !n; any += n;
      });
      [].forEach.call(rel.querySelectorAll('.cl-note'), function (p) { p.hidden = k !== 'all'; });
      rel.hidden = k !== 'all' && !any; shown += any;
    });
    count.textContent = k === 'all' ? total + ' changes' : shown + ' of ' + total + ' changes';
    empty.hidden = shown > 0 || k === 'all';
  }
  /* On a narrow screen the row of kinds scrolls sideways. Bring the ticked one to the middle of it. */
  function reveal() {
    var row = bar.querySelector('.wrap'), on = form.querySelector('input[name="t"]:checked');
    if (!row || !on || row.scrollWidth <= row.clientWidth) return;
    var lab = on.parentNode, a = lab.getBoundingClientRect(), b = row.getBoundingClientRect();
    row.scrollLeft += a.left - b.left - (row.clientWidth - a.width) / 2;
  }
  form.addEventListener('change', function () { apply(); reveal(); });
  form.addEventListener('submit', function (e) { e.preventDefault(); });
  var only = document.getElementById('clOnly');
  if (only) { only.hidden = false; only.addEventListener('click', function () { var r = form.querySelectorAll('input[name="t"]'), i = KINDS.indexOf('validity'); if (i > -1 && r[i]) { r[i].checked = true; apply(); reveal(); document.getElementById('clBar').scrollIntoView({ block: 'start' }); } }); }
})();
</script>
</main>"""

STYLE = """
.phero .display { max-width: 13ch; }
.phero .ctas .btn .ico { width: 17px; height: 17px; }
.phero .ctas button.btn { font-family: var(--sans); }
.cl-stats { display: flex; flex-wrap: wrap; gap: 8px 22px; justify-content: center; margin: 30px 0 0; font: 500 12px/1.4 var(--mono); font-variation-settings: "MONO" 1; letter-spacing: .1em; text-transform: uppercase; color: var(--ink-3); }
.cl-valid { display: grid; grid-template-columns: auto minmax(0, 1fr) auto; gap: 16px 20px; align-items: center; padding: 22px 26px; border-radius: var(--r-lg); background: var(--sun); color: #2E1F00; }
.cl-valid p { margin: 0; font-size: 17px; line-height: 1.5; max-width: 78ch; }
.cl-valid b { font-weight: 700; }
.cl-vicon { width: 40px; height: 40px; border-radius: 50%; background: rgba(255,255,255,.55); display: grid; place-items: center; }
.cl-vicon .ico { width: 20px; height: 20px; }
.cl-valid button { min-height: 44px; padding: 0 18px; border-radius: 999px; border: 1px solid rgba(46,31,0,.35); background: transparent; color: inherit; font: 500 14.5px/1 var(--sans); cursor: pointer; white-space: nowrap; }
.cl-valid button:hover { background: rgba(255,255,255,.45); }
.cl-top { padding-bottom: clamp(28px, 3.4vw, 48px) !important; }
.cl-bar { position: sticky; top: 76px; z-index: 40; background: color-mix(in srgb, var(--canvas) 88%, transparent); backdrop-filter: saturate(1.4) blur(14px); -webkit-backdrop-filter: saturate(1.4) blur(14px); border-block: 1px solid var(--line); }
.cl-bar .wrap { display: flex; align-items: center; justify-content: space-between; gap: 16px; padding-block: 8px; overflow-x: auto; scrollbar-width: none; }
.cl-bar .wrap::-webkit-scrollbar { display: none; }
.cl-seg { display: inline-flex; gap: 4px; padding: 4px; margin: 0; border-radius: 26px; background: var(--canvas-2); flex: none; }
.cl-seg label { position: relative; display: inline-flex; cursor: pointer; }
.cl-seg input { position: absolute; inset: 0; width: 100%; height: 100%; margin: 0; opacity: 0; cursor: pointer; }
.cl-seg span { display: inline-flex; align-items: center; gap: 8px; min-height: 44px; padding: 0 16px; border-radius: 999px; font: 500 14.5px/1 var(--sans); color: var(--ink-2); white-space: nowrap; transition: background .2s, color .2s; }
.cl-seg i { font: 500 11.5px/1 var(--mono); font-variation-settings: "MONO" 1; font-style: normal; color: var(--ink-3); }
.cl-seg input:checked + span { background: #fff; color: var(--ink); box-shadow: 0 1px 3px rgba(22,20,58,.14); }
.cl-seg input:focus-visible + span { outline: 2px solid var(--coral); outline-offset: 2px; }
.cl-count { flex: none; margin: 0; font: 500 12px/1 var(--mono); font-variation-settings: "MONO" 1; letter-spacing: .08em; text-transform: uppercase; color: var(--ink-3); white-space: nowrap; }
.cl-list { padding-top: clamp(40px, 5vw, 72px) !important; }
.cl-rel { display: grid; grid-template-columns: 250px minmax(0, 1fr); scroll-margin-top: 160px; }
.cl-side { position: sticky; top: 164px; align-self: start; padding: 0 28px 40px 0; }
.cl-ver { margin: 0; font: 400 clamp(40px, 4.4vw, 60px)/1 var(--serif); letter-spacing: -.035em; color: var(--navy); }
.is-next .cl-ver { font-size: clamp(30px, 3vw, 40px); letter-spacing: -.025em; }
.cl-date { margin: 12px 0 0; font: 500 12px/1.5 var(--mono); font-variation-settings: "MONO" 1; letter-spacing: .08em; text-transform: uppercase; color: var(--ink-2); }
.cl-tags { margin: 12px 0 0; }
.cl-latest { display: inline-flex; align-items: center; height: 26px; padding: 0 10px; border-radius: 8px; background: var(--navy); color: var(--lilac); font: 500 11.5px/1 var(--mono); font-variation-settings: "MONO" 1; letter-spacing: .1em; text-transform: uppercase; }
.cl-n { margin: 10px 0 0; font-size: 14.5px; color: var(--ink-3); }
.cl-links { display: flex; flex-direction: column; align-items: flex-start; margin: 10px 0 0; }
.cl-links a, .cl-copy { display: inline-flex; align-items: center; gap: 7px; min-height: 44px; padding: 0; border: 0; background: none; font: 500 14.5px/1 var(--sans); color: var(--ink); text-decoration: underline; text-decoration-color: var(--line-2); text-underline-offset: 4px; cursor: pointer; }
.cl-links a:hover, .cl-copy:hover { text-decoration-color: var(--coral); }
.cl-links .ico { width: 14px; height: 14px; color: var(--ink-3); }
.cl-copy.done { color: var(--mint-ink); text-decoration: none; }
.cl-body { position: relative; min-width: 0; padding: 4px 0 clamp(48px, 6vw, 88px) clamp(28px, 4vw, 56px); border-left: 1px solid var(--line-2); }
.cl-body::before { content: ""; position: absolute; left: -7px; top: 14px; width: 13px; height: 13px; border-radius: 50%; background: var(--coral); box-shadow: 0 0 0 5px var(--canvas); }
.is-next .cl-body::before { background: var(--canvas); border: 2px solid var(--ink-3); width: 9px; height: 9px; left: -7px; }
.cl-rel:last-of-type .cl-body { padding-bottom: 8px; }
.cl-note { margin: 0 0 22px; font-size: 18px; line-height: 1.55; color: var(--ink-2); max-width: 74ch; }
.cl-group { margin: 0 0 30px; padding: 0; }
.cl-group h3 { margin: 0 0 6px; font: inherit; }
.cl-chip { display: inline-flex; align-items: center; gap: 8px; height: 30px; padding: 0 12px 0 10px; border-radius: 9px; font: 500 12px/1 var(--mono); font-variation-settings: "MONO" 1; letter-spacing: .08em; text-transform: uppercase; background: var(--canvas-2); color: var(--ink); white-space: nowrap; vertical-align: middle; }
.cl-chip .ico { width: 14px; height: 14px; }
.cl-chip i { font-style: normal; opacity: .6; }
.cl-chip.t-added { background: var(--mint); color: var(--mint-ink); }
.cl-chip.t-changed { background: var(--lilac); color: var(--lilac-ink); }
.cl-chip.t-fixed { background: var(--sky); color: #0B2E4D; }
.cl-chip.t-validity { background: var(--sun); color: var(--sun-ink); }
.cl-chip.t-removed, .cl-chip.t-deprecated, .cl-chip.t-security { background: #FFD9CF; color: var(--coral-ink); }
.cl-group ul { list-style: none; margin: 0; padding: 0; }
.cl-group li { padding: 16px 0; border-bottom: 1px solid var(--line); font-size: 17px; line-height: 1.6; color: var(--ink-2); max-width: 78ch; overflow-wrap: anywhere; }
.cl-group li:last-child { border-bottom: 0; }
.cl-group li .cl-chip { height: 24px; margin-left: 4px; }
.cl-lead { color: var(--ink); font-weight: 650; }
.cl-body code { font: 500 .86em/1.4 var(--mono); font-variation-settings: "MONO" 1; padding: 2px 6px; border-radius: 6px; background: rgba(22,20,58,.06); color: var(--ink); }
.cl-body a { color: var(--ink); text-decoration-color: var(--coral); text-underline-offset: 4px; }
.cl-group.is-validity { padding: 20px 22px 6px; border-radius: var(--r-lg); background: #FFF6DC; border: 1px solid rgba(92,61,0,.18); }
.cl-group.is-validity li { border-bottom-color: rgba(92,61,0,.14); }
.cl-empty { margin: 0; padding: 40px 0; text-align: center; color: var(--ink-3); font-size: 17px; }
.cl-how { display: grid; grid-template-columns: minmax(0, .8fr) minmax(0, 1.2fr); gap: 20px 56px; align-items: start; }
.cl-how .h3 { margin: 0; }
.cl-how > p { margin: 0; font-size: 17.5px; line-height: 1.6; color: var(--ink-2); max-width: 66ch; }
.cl-agents { display: grid; grid-template-columns: minmax(0, 1fr) minmax(0, 1fr); gap: 24px 48px; align-items: center; padding: clamp(24px, 3.4vw, 44px); border-radius: var(--r-xl); background: var(--navy); color: #EEEDF8; }
.cl-agents .eyebrow { color: rgba(238,237,248,.6); margin-bottom: 14px; }
.cl-agents .h3 { margin: 0 0 12px; color: #fff; }
.cl-agents p { margin: 0; font-size: 16.5px; line-height: 1.5; color: rgba(238,237,248,.8); max-width: 54ch; }
.cl-agents .cmd { background: rgba(255,255,255,.08); font-size: 12.5px; }
.cl-agents .cbtn { min-height: 44px; padding: 0 16px; }
.cl-alinks { display: flex; flex-wrap: wrap; gap: 0 20px; margin-top: 8px !important; }
.cl-alinks a { display: inline-flex; align-items: center; min-height: 44px; color: #fff; font-weight: 600; font-size: 14.5px; text-decoration-color: var(--coral); text-underline-offset: 4px; }
[hidden] { display: none !important; }
@media (max-width: 980px) {
  .cl-bar { top: 64px; }
  .cl-rel { grid-template-columns: minmax(0, 1fr); }
  .cl-side { position: static; padding: 0 0 18px 30px; border-left: 1px solid var(--line-2); display: flex; flex-wrap: wrap; align-items: baseline; gap: 4px 16px; }
  .cl-side > * { margin-top: 0 !important; }
  .cl-ver { flex-basis: 100%; position: relative; }
  .cl-ver::before { content: ""; position: absolute; left: -37px; top: .38em; width: 13px; height: 13px; border-radius: 50%; background: var(--coral); box-shadow: 0 0 0 5px var(--canvas); }
  .is-next .cl-ver::before { background: var(--canvas); border: 2px solid var(--ink-3); width: 9px; height: 9px; }
  .cl-links { flex-direction: row; gap: 0 18px; flex-basis: 100%; }
  .cl-body { padding-left: 30px; }
  .cl-body::before { display: none; }
  .cl-how, .cl-agents { grid-template-columns: minmax(0, 1fr); }
  .cl-valid { grid-template-columns: auto minmax(0, 1fr); }
  .cl-valid button { grid-column: 1 / -1; justify-self: start; }
}
@media (max-width: 640px) {
  .cl-side, .cl-body { padding-left: 22px; }
  .cl-ver::before { left: -29px; }
  .cl-valid { padding: 18px; }
  .cl-group li { font-size: 16.5px; }
  .cl-group.is-validity { padding: 16px 16px 4px; margin-inline: -8px; }
  .cl-seg span { padding: 0 13px; }
}
"""
LINK = 'style="color:var(--ink);text-decoration-color:var(--coral);text-underline-offset:4px"'
stats = []
if LATEST:
    stats.append("Latest %s" % esc(LATEST["label"]))
    stats.append(long_date(LATEST["date"]))
stats += ["%d releases" % len(DATED), "%d changes" % len(ENTRIES)]
if N_VALID:
    stats.append("%d marked Validity" % N_VALID)
main = MAIN
for k, v in {
    "{{REPO}}": REPO,
    "{{SITE}}": SITE,
    "{{LINK}}": LINK,
    "{{STATS}}": "".join("<span>%s</span>" % s for s in stats),
    "{{VALID}}": inline(VALID_SENT).replace("<strong>Validity</strong>", "Validity"),
    "{{VALIDBTN}}": '<button type="button" id="clOnly" hidden>Show only these</button>' if N_VALID else "",
    "{{SEG}}": seg,
    "{{TOTAL}}": str(len(ENTRIES)),
    "{{RELEASES}}": "\n      ".join(release_html(r) for r in RELEASES),
    "{{KINDS}}": json.dumps(FILTERS).replace('"', "'"),
}.items():
    main = main.replace(k, v)

TITLE = "Changelog | Universal Paper"
DESC = "Every change to the Universal Paper specification, Term library and reference implementations, by release, with changes that affect validity marked."
URL = SITE + "/changelog/"
ld = "\n".join(
    '<script type="application/ld+json">%s</script>' % j
    for j in [
        json.dumps(
            {
                "@context": "https://schema.org",
                "@type": "BreadcrumbList",
                "itemListElement": [
                    {"@type": "ListItem", "position": 1, "name": "Universal Paper", "item": SITE + "/"},
                    {"@type": "ListItem", "position": 2, "name": "Changelog", "item": URL},
                ],
            },
            separators=(",", ":"),
        ),
        json.dumps(
            {
                "@context": "https://schema.org",
                "@type": "WebPage",
                "@id": URL,
                "url": URL,
                "name": TITLE,
                "description": DESC,
                "inLanguage": "en",
                "dateModified": UPDATED,
                "isPartOf": {"@type": "WebSite", "name": "Universal Paper", "url": SITE + "/"},
                "publisher": {"@type": "Organization", "name": "Uppercentile LLC", "url": "https://uppercentile.com"},
            },
            separators=(",", ":"),
        ),
    ]
)
h = open(SHELL, encoding="utf-8").read()


def sub(pattern, rep, tag, flags=0):
    global h
    h, n = re.subn(pattern, lambda m: rep, h, count=1, flags=flags)
    if n != 1:
        sys.exit("page shell: could not find " + tag)


sub(r"<title>.*?</title>", "<title>%s</title>" % esc(TITLE), "title", re.S)
sub(r'<meta name="description" content="[^"]*">', '<meta name="description" content="%s">' % esc(DESC), "description")
sub(r'<link rel="canonical" href="[^"]*">', '<link rel="canonical" href="%s">' % URL, "canonical")
sub(r'<meta property="og:title" content="[^"]*">', '<meta property="og:title" content="%s">' % esc(TITLE), "og:title")
sub(r'<meta property="og:description" content="[^"]*">', '<meta property="og:description" content="%s">' % esc(DESC), "og:description")
sub(r'<meta property="og:url" content="[^"]*">', '<meta property="og:url" content="%s">' % URL, "og:url")
sub(r'<meta name="twitter:title" content="[^"]*">', '<meta name="twitter:title" content="%s">' % esc(TITLE), "twitter:title")
sub(
    r'<meta name="twitter:description" content="[^"]*">',
    '<meta name="twitter:description" content="%s">' % esc(DESC),
    "twitter:description",
)
sub(r'<script type="application/ld\+json">.*?</script>', ld, "json-ld", re.S)
sub(
    r'<link rel="sitemap"[^>]*>',
    '<link rel="sitemap" type="application/xml" href="/sitemap.xml">\n<link rel="alternate" type="application/atom+xml" href="/changelog/feed.xml" title="Universal Paper changelog">\n<link rel="alternate" type="application/json" href="/changelog/index.json" title="The changelog as a JSON record">\n<link rel="alternate" type="text/markdown" href="/changelog.md" title="Changelog (Markdown)">',
    "sitemap link",
)
sub(r"<style>.*?</style>", "<style>%s</style>" % STYLE, "style", re.S)
sub(r'<main id="main">.*?</main>', main, "main", re.S)
os.makedirs(OUT + "/changelog", exist_ok=True)
open(OUT + "/changelog/index.html", "w", encoding="utf-8").write(h)


# ---------- for agents: the same content as data
def rel_json(r):
    d = {
        "version": r["label"] if r["released"] else None,
        "label": r["label"],
        "date": r["date"],
        "url": "%s/changelog/#%s" % (SITE, r["id"]),
    }
    if r["final"]:
        d["github"] = "%s/releases/tag/v%s" % (REPO, r["label"])
        d["pypi"] = "%s/%s/" % (PYPI, r["label"])
    d["validity"] = any(f for s in r["sections"] for f in s["flags"])
    if r["notes"]:
        d["notes"] = r["notes"]
    d["sections"] = [
        dict(
            {
                "type": s["type"],
                "heading": s["heading"],
                "validity": s["validity"],
                "entries": [{"text": e, "validity": f} for e, f in zip(s["entries"], s["flags"])],
            },
            **({"notes": s["after"]} if s["after"] else {}),
        )
        for s in r["sections"]
    ]
    return d


J = {
    "$comment": "The Universal Paper changelog as data, made from CHANGELOG.md. Entry text is Markdown, word for word. validity is true where the source marks a change as one that may change what is valid or the hashes of Term definitions.",
    "name": "Universal Paper changelog",
    "url": URL,
    "markdown": SITE + "/changelog.md",
    "feed": SITE + "/changelog/feed.xml",
    "source": REPO + "/blob/main/CHANGELOG.md",
    "source_sha256": hashlib.sha256(raw).hexdigest(),
    "updated": UPDATED,
    "about": INTRO,
    "latest": {"version": LATEST["label"], "date": LATEST["date"]} if LATEST else None,
    "counts": dict({"releases": len(DATED), "changes": len(ENTRIES), "validity": N_VALID}, **COUNT),
    "releases": [rel_json(r) for r in RELEASES],
}
open(OUT + "/changelog/index.json", "w", encoding="utf-8").write(json.dumps(J, indent=1, ensure_ascii=False) + "\n")
open(OUT + "/changelog.md", "wb").write(raw)


# ---------- an Atom feed, one entry per dated release
def feed_body(r):
    b = "".join("<p>%s</p>" % inline(p) for p in r["notes"])
    for s in r["sections"]:
        b += "<h3>%s</h3><ul>%s</ul>%s" % (
            esc(s["heading"]),
            "".join("<li>%s</li>" % inline(e) for e in s["entries"]),
            "".join("<p>%s</p>" % inline(p) for p in s["after"]),
        )
    return b


F = [
    '<?xml version="1.0" encoding="utf-8"?>',
    '<feed xmlns="http://www.w3.org/2005/Atom">',
    "  <title>Universal Paper changelog</title>",
    "  <subtitle>Changes to the specification, the Term library and the reference implementations.</subtitle>",
    "  <id>%s</id>" % URL,
    '  <link href="%s"/>' % URL,
    '  <link rel="self" type="application/atom+xml" href="%s/changelog/feed.xml"/>' % SITE,
    "  <updated>%sT00:00:00Z</updated>" % (DATED[0]["date"] if DATED else UPDATED),
    "  <author><name>Uppercentile</name></author>",
]
for r in DATED:
    u = "%s/changelog/#%s" % (SITE, r["id"])
    n = sum(len(s["entries"]) for s in r["sections"])
    v = sum(1 for s in r["sections"] for f in s["flags"] if f)
    summary = (
        ("%d change%s" % (n, "" if n == 1 else "s") + (", %d marked Validity" % v if v else "") + ".")
        if n
        else (r["notes"][0] if r["notes"] else "")
    )
    F.append(
        '  <entry><title>Universal Paper %s</title><id>%s</id><link href="%s"/><published>%sT00:00:00Z</published><updated>%sT00:00:00Z</updated>%s<summary>%s</summary><content type="html">%s</content></entry>'
        % (esc(r["label"]), u, u, r["date"], r["date"], '<category term="validity"/>' if v else "", esc(summary), esc(feed_body(r)))
    )
F.append("</feed>")
open(OUT + "/changelog/feed.xml", "w", encoding="utf-8").write("\n".join(F) + "\n")
print(
    "changelog: %d releases (%d dated), %d changes %s, %d marked Validity, latest %s, page %d bytes, updated %s"
    % (len(RELEASES), len(DATED), len(ENTRIES), COUNT, N_VALID, LATEST["label"] if LATEST else None, len(h.encode()), UPDATED)
)
