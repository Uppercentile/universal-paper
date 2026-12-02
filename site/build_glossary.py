#!/usr/bin/env python3
"""The Universal Paper glossary (/glossary/), made from one data file, site/content/glossary.json.

site/build_site.py imports this module on every build: it checks the data (ids, cross-references, required fields,
wording rules) and makes the page body, its structured data, /glossary/index.json and /glossary.md. The page's
header, footer and styles are the site's own (the styles are in site/theme/site.css). The build's internal-link test
checks every link into the site, anchors included.

    python3 -I build_glossary.py glossary.json --check PAGES_DIR

checks the data on its own, and (for every link into the site) that the page and the anchor exist in PAGES_DIR, a
folder of saved pages named like "spec_domain.html" for /spec/domain/.

Standard library only.
"""

import html
import json
import os
import re
import sys

SITE = "https://universalpaper.org"

STATUS = {  # industry words: how the language relates to them
    "expressed": "Expressed in the language",
    "computed": "Computed from the chain",
    "partly": "Partly covered",
    "none": "Not part of the language",
}
RELATION = {  # other standards
    "used": "Used by the language",
    "beside": "Sits beside the language",
    "optional": "Optional",
}
REF_LABEL = {"language": "Defined in", "standard": "Source", "industry": "Source"}
SHORT = {
    "expressed": "Expressed.",
    "computed": "Computed.",
    "partly": "Partly covered.",
    "none": "Not in the language.",
    "used": "Used by the language.",
    "beside": "Sits beside the language.",
    "optional": "Optional.",
}


def esc(s):
    return html.escape(s, quote=True)


def inline(s):
    """Escape, then turn `code` into <code>."""
    return re.sub(r"`([^`]+)`", r"<code>\1</code>", esc(s))


def plain(s):
    return s.replace("`", "")


def load(path):
    with open(path, encoding="utf-8") as f:
        data = json.load(f)
    words = data["words"]
    by_id = {w["id"]: w for w in words}
    # "Not the same as" reads the same from both sides, so show it on both.
    pairs = {w["id"]: [] for w in words}
    for w in words:
        for ns in w.get("not_same", []):
            pairs[w["id"]].append(ns)
            other = ns.get("id")
            if other in by_id and not any(x.get("id") == w["id"] for x in by_id[other].get("not_same", [])):
                pairs[other].append({"id": w["id"], "why": ns["why"]})
    decs = {x["id"]: x for x in data.get("decisions", [])}
    for w in words:
        w["_ns"] = pairs[w["id"]]
        w["_court"] = [dict(c, d=decs.get(c["decision"])) for c in w.get("court", [])]
    return data, words, by_id


def sort_key(w):
    return re.sub(r"[^a-z0-9]+", " ", w["word"].lower()).strip()


def letter(w):
    c = sort_key(w)[:1]
    return c.upper() if c.isalpha() else "0-9"


def is_mono(w):
    return w["word"].islower() or w["word"].startswith("UP:")


# ---------------------------------------------------------------- checks


def check(data, words, by_id, pages_dir):
    errs = []
    groups = {g["id"] for g in data["groups"]}
    standings = {s["id"] for s in data["standings"]}
    seen = set()
    anchors = {}

    def page_ids(path):
        if path not in anchors:
            name = path.strip("/").replace("/", "_") + ".html"
            f = os.path.join(pages_dir, name)
            if not os.path.exists(f):
                anchors[path] = None
            else:
                with open(f, encoding="utf-8", errors="ignore") as fh:
                    anchors[path] = set(re.findall(r'\sid="([^"]+)"', fh.read()))
        return anchors[path]

    for w in words:
        i = w["id"]
        if not re.fullmatch(r"[a-z0-9]+(-[a-z0-9]+)*", i):
            errs.append(f"{i}: id is not a plain slug")
        if i in seen:
            errs.append(f"{i}: duplicate id")
        seen.add(i)
        if w["group"] not in groups:
            errs.append(f"{i}: unknown group {w['group']}")
        if w["standing"] not in standings:
            errs.append(f"{i}: unknown standing {w['standing']}")
        if not w.get("refs"):
            errs.append(f"{i}: no reference")
        if w["standing"] == "industry" and w.get("in_up", {}).get("status") not in STATUS:
            errs.append(f"{i}: industry word needs in_up.status")
        if w["standing"] == "standard" and (w.get("use", {}).get("relation") not in RELATION or not w.get("from")):
            errs.append(f"{i}: standard needs use.relation and from")
        if w["standing"] == "language" and ("in_up" in w or "use" in w):
            errs.append(f"{i}: language word must only point to the specification")
        for ref in w.get("see", []):
            if ref not in by_id:
                errs.append(f"{i}: see also -> unknown id {ref}")
            if ref == i:
                errs.append(f"{i}: see also points to itself")
        for ns in w.get("not_same", []):
            if "id" in ns and ns["id"] not in by_id:
                errs.append(f"{i}: not the same as -> unknown id {ns['id']}")
            if "id" not in ns and "word" not in ns:
                errs.append(f"{i}: not the same as needs id or word")
        for c in w["_court"]:
            dec = c["d"]
            if not dec:
                errs.append(f"{i}: court example -> unknown decision {c['decision']}")
                continue
            if w["standing"] == "language":
                errs.append(f"{i}: a language word is defined by the specification, so it carries no court example")
            if not c.get("quote") or len(c["quote"].split()) > 60:
                errs.append(f"{i}: court quote is missing or over 60 words")
            for k in ("title", "cite", "court", "court_name", "year", "about", "url"):
                if not dec.get(k):
                    errs.append(f"{i}: decision {dec['id']} has no {k}")
            if dec.get("name"):
                errs.append(f"{i}: decision {dec['id']} carries a case name; decisions are cited by citation only")
            if not str(dec.get("url", "")).startswith("https://"):
                errs.append(f"{i}: decision {dec['id']} needs an https link")
        # A quotation is kept as the court wrote it, so the copy rules below skip it.
        text = json.dumps({k: v for k, v in w.items() if k not in ("court", "_court")}, ensure_ascii=False)
        if "—" in text or "–" in text:
            errs.append(f"{i}: dash in copy")
        if re.search(r"\b(colour|organisation|whilst|afterwards)\b", text):
            errs.append(f"{i}: non-American spelling")
        if len(plain(w["plain"])) > 330:
            errs.append(f"{i}: description is long ({len(plain(w['plain']))} characters)")
        if pages_dir:
            for r in w["refs"]:
                href = r["href"]
                if not href.startswith("/"):
                    continue
                path, _, frag = href.partition("#")
                ids = page_ids(path)
                if ids is None:
                    errs.append(f"{i}: page not saved, cannot check {href}")
                elif frag and frag not in ids:
                    errs.append(f"{i}: no anchor #{frag} on {path}")
    return errs


# ---------------------------------------------------------------- HTML


def cite_of(dec):
    """Reads "642 F.3d 608 (8th Cir. 2011)". Where no reporter citation is known, cite holds the docket number."""
    return f"{dec['cite']} ({dec['court']} {dec['year']})"


def court_html(c):
    dec = c["d"]
    said = f'<div class="gl-said">{esc(c["said_by"])}</div>' if c.get("said_by") else ""
    return (
        f'<blockquote cite="{esc(dec["url"])}">{esc(c["quote"])}</blockquote>{said}'
        f'<div class="gl-cite"><cite>{esc(cite_of(dec))}</cite>. {esc(dec["about"])} '
        f'<a href="{esc(dec["url"])}" rel="noopener external">Read the decision</a></div>'
    )


def entry_html(w, data, by_id):
    """Shown at once: the word, its kind, one description, one line on the language, one line of links.
    Folded until opened: each "Not the same as" note."""
    st = next(s for s in data["standings"] if s["id"] == w["standing"])
    o = [
        f'<article class="gl-e" id="{w["id"]}" data-s="{w["standing"]}" data-g="{w["group"]}" '
        f'data-l="{letter(w)}" data-k="{esc(sort_key(w))}" data-a="{esc("|".join(w.get("also", [])))}">'
    ]
    o.append('<div class="gl-w">')
    o.append(f'<h3 class="gl-word"><a href="#{w["id"]}" title="Link to this word"><dfn>{esc(w["word"])}</dfn></a></h3>')
    o.append(f'<span class="gl-st gl-{w["standing"]}">{esc(st["short"])}</span>')
    side = []
    if w.get("from"):
        side.append(f"From {esc(w['from'])}")
    if w.get("also"):
        side.append(f"Also called {esc(', '.join(w['also']))}")
    if side:
        o.append(f'<div class="gl-also">{". ".join(side)}</div>')
    o.append("</div>")
    o.append('<div class="gl-b">')
    o.append(f'<div class="gl-plain">{inline(w["plain"])}</div>')
    rel = w.get("in_up") or w.get("use")
    if rel:
        k = rel.get("status") or rel.get("relation")
        o.append(f'<div class="gl-in gl-in-{k}"><b>{SHORT[k]}</b> {inline(rel["text"])}</div>')
    for ns in w["_ns"]:
        name = by_id[ns["id"]]["word"] if "id" in ns else ns["word"]
        go = f' <a href="#{ns["id"]}">Go to {esc(name)}</a>' if "id" in ns else ""
        o.append(
            f'<details class="gl-ns"><summary>Not the same as <b>{esc(name)}</b></summary><div>{inline(ns["why"])}{go}</div></details>'
        )
    for c in w["_court"]:
        o.append(
            f'<details class="gl-ns gl-ct"><summary>In court <b>{esc(c["d"]["court"])} {c["d"]["year"]}</b></summary>'
            f"<div>{court_html(c)}</div></details>"
        )
    o.append(f'<div class="gl-meta"><span>{REF_LABEL[w["standing"]]}</span>')
    o.append(" ".join(f'<a href="{esc(r["href"])}">{esc(r["label"])}</a>' for r in w["refs"]))
    # A word already named under "Not the same as" is not repeated as a neighbor.
    shown = {ns.get("id") for ns in w["_ns"]}
    see = [i for i in w.get("see", []) if i not in shown]
    if see:
        o.append("<span>Related</span>" + " ".join(f'<a href="#{i}">{esc(by_id[i]["word"])}</a>' for i in see))
    o.append("</div></div></article>")
    return "".join(o)


SCRIPT = r"""
(() => {
  const $ = id => document.getElementById(id);
  const q = $('glq'), st = $('glStatus'), clr = $('glClear');
  const list = $('glList'), az = $('glAZ'), found = $('glHits'), court = $('glCourt');
  const top = document.querySelector('.gl-top'), jump = document.querySelector('.gl-jump'), seg = document.querySelector('.gl-bar .seg');
  const navG = $('glNavG'), navL = $('glNavL'), navC = $('glNavC'), kinds = document.querySelector('.gl-bar .fchips');
  const items = [...list.querySelectorAll('.gl-e')];
  const chips = [...document.querySelectorAll('[data-gl-s]')], views = [...document.querySelectorAll('[data-gl-v]')];
  const norm = s => s.toLowerCase().replace(/[^a-z0-9]+/g, ' ').trim();
  items.forEach(e => {
    e._home = e.parentElement;
    e._word = e.querySelector('dfn').textContent;
    e._name = norm(e._word);
    e._also = (e.dataset.a || '').split('|').filter(Boolean).map(norm);
    e._plain = norm(e.querySelector('.gl-plain').textContent);
    e._all = norm(e.textContent);
  });
  let standing = '', view = 'group';

  // How well one field matches: the whole field, its start, the start of a word in it, or anywhere.
  const at = (hay, t) => hay === t ? 3 : hay.startsWith(t) ? 2 : (' ' + hay).includes(' ' + t) ? 1.5 : hay.includes(t) ? 1 : 0;
  // The word itself outranks another name for it, which outranks its description, which outranks a note or a link.
  const one = (e, t) => {
    const n = at(e._name, t); if (n) return 70 + n * 10;
    const a = Math.max(0, ...e._also.map(x => at(x, t))); if (a) return 40 + a * 10;
    // In running text only the start of a word counts, so "fee" does not find "coffee".
    if (at(e._plain, t) >= 1.5) return 30;
    return (' ' + e._all).includes(' ' + t) ? 10 : 0;
  };
  // A phrase is tried whole first. If that fails, every word in it must match somewhere.
  const score = (e, v) => {
    const s = one(e, v); if (s) return s;
    const ts = v.split(' '); if (ts.length < 2) return 0;
    let min = 100;
    for (const t of ts) { const x = one(e, t); if (!x) return 0; if (x < min) min = x; }
    return min - 5;
  };
  const lev = (a, b) => {
    const d = Array.from({ length: b.length + 1 }, (_, i) => i);
    for (let i = 1; i <= a.length; i++) {
      let p = d[0]; d[0] = i;
      for (let j = 1; j <= b.length; j++) { const t = d[j]; d[j] = Math.min(d[j] + 1, d[j - 1] + 1, p + (a[i - 1] !== b[j - 1])); p = t; }
    }
    return d[b.length];
  };
  // For a query that matches nothing: the nearest word by spelling, if one is close.
  const nearest = v => {
    if (v.length < 4) return null;
    let best = null, bd = v.length <= 5 ? 2 : 3;
    items.forEach(e => [e._name, ...e._also].forEach(n => [n, ...n.split(' ')].forEach(c => {
      if (Math.abs(c.length - v.length) >= bd) return;
      const d = lev(v, c); if (d < bd) { bd = d; best = e; }
    })));
    return best;
  };
  const paint = (raw, shown) => {
    if (!window.CSS || !CSS.highlights) return;
    CSS.highlights.delete('gl-hit');
    const ts = raw.toLowerCase().split(/[^a-z0-9]+/).filter(t => t.length > 1);
    if (!ts.length) return;
    const re = new RegExp(ts.join('|'), 'gi'), ranges = [];
    shown.forEach(e => {
      const w = document.createTreeWalker(e, NodeFilter.SHOW_TEXT); let n, m;
      while ((n = w.nextNode())) {
        re.lastIndex = 0;
        while ((m = re.exec(n.data))) { const r = new Range(); r.setStart(n, m.index); r.setEnd(n, m.index + m[0].length); ranges.push(r); }
      }
    });
    CSS.highlights.set('gl-hit', new Highlight(...ranges));
  };
  const button = (label, fn) => { const b = document.createElement('button'); b.type = 'button'; b.textContent = label; b.addEventListener('click', fn); return b; };
  const heading = (label, n) => {
    const s = document.createElement('section'); s.className = 'gl-g';
    const h = document.createElement('h2'); h.className = 'h3 gl-gh'; h.textContent = label + ' ';
    const c = document.createElement('span'); c.textContent = n + (n === 1 ? ' word' : ' words');
    h.append(c); s.append(h); found.append(s); return s;
  };
  const setKind = to => { standing = to; chips.forEach(c => c.setAttribute('aria-pressed', String(c.dataset.glS === to))); };
  let urlTimer;
  const remember = raw => {
    clearTimeout(urlTimer);
    urlTimer = setTimeout(() => { try { history.replaceState(null, '', location.pathname + (raw ? '?q=' + encodeURIComponent(raw) : '') + location.hash); } catch (_) {} }, 400);
  };

  const render = () => {
    const raw = q.value.trim(), v = norm(raw), mode = v ? 'find' : view;
    clr.hidden = !q.value;
    items.forEach(e => { e._home.append(e); e.querySelectorAll('details').forEach(d => { if (d._auto) { d.open = false; d._auto = false; } }); });
    found.textContent = ''; az.textContent = ''; st.textContent = '';
    list.hidden = mode !== 'group'; az.hidden = mode !== 'az'; found.hidden = mode !== 'find';
    top.hidden = jump.hidden = mode === 'find' || mode === 'court'; seg.hidden = mode === 'find';
    navG.hidden = mode !== 'group'; navL.hidden = mode !== 'az';
    if (court) { court.hidden = mode !== 'court'; navC.hidden = mode !== 'court'; kinds.hidden = mode === 'court'; }
    views.forEach(b => b.setAttribute('aria-pressed', String(b.dataset.glV === view)));
    remember(raw);

    if (mode === 'court') { paint('', []); return; }
    if (mode !== 'find') {
      let n = 0;
      items.forEach(e => { e.hidden = !!standing && e.dataset.s !== standing; if (!e.hidden) n++; });
      if (mode === 'az') {
        let cur = null, sec = null;
        [...items].sort((a, b) => a.dataset.k.localeCompare(b.dataset.k)).forEach(e => {
          if (e.dataset.l !== cur) {
            cur = e.dataset.l; sec = document.createElement('section'); sec.className = 'gl-g';
            const h = document.createElement('h2'); h.className = 'h3 gl-gh'; h.id = 'l-' + cur; h.textContent = cur;
            sec.append(h); az.append(sec);
          }
          sec.append(e);
        });
      }
      document.querySelectorAll('.gl-g').forEach(g => g.hidden = !g.querySelector('.gl-e:not([hidden])'));
      if (standing) st.textContent = n + ' of ' + items.length + ' words shown.';
      paint('', []);
      return;
    }

    // Searching: one list, best match first.
    let other = 0;
    const hits = [];
    items.forEach(e => {
      const s = score(e, v), ok = s && (!standing || e.dataset.s === standing);
      e.hidden = !ok; if (ok) hits.push([s, e, (' ' + e._all).split(' ' + v).length - 1]); else if (s) other++;
    });
    // Ties: among names, the shorter one is the closer one. Among mentions, the one that says it more often.
    hits.sort((a, b) => b[0] - a[0] || (a[0] >= 45 ? a[1]._name.length - b[1]._name.length : b[2] - a[2]) || a[1].dataset.k.localeCompare(b[1].dataset.k));
    const named = hits.filter(h => h[0] >= 45), rest = hits.filter(h => h[0] < 45);
    if (named.length) { const s = heading(named.length === 1 ? 'Best match' : 'Best matches', named.length); named.forEach(h => s.append(h[1])); }
    if (rest.length) { const s = heading(named.length ? 'Also mentioned in' : 'Mentioned in', rest.length); rest.forEach(h => s.append(h[1])); }
    // A match that sits only inside a folded note opens that note, so the reason is visible.
    const ts = v.split(' ');
    rest.forEach(([s, e]) => { if (s < 20) e.querySelectorAll('details').forEach(d => { const t = norm(d.textContent); if (!d.open && ts.some(x => t.includes(x))) { d.open = true; d._auto = true; } }); });

    if (hits.length) {
      st.textContent = hits.length + (hits.length === 1 ? ' word matches' : ' words match') + ' “' + raw + '”' + (hits.length > 1 ? ', best match first.' : '.');
    } else if (other) {
      st.append('Nothing in this kind matches “' + raw + '”. ', button('Show ' + other + ' in other kinds', () => { setKind(''); render(); }));
    } else {
      const e = nearest(v);
      st.append('No words match “' + raw + '”. ');
      if (e) st.append('Did you mean ', button(e._word, () => { q.value = e._word; setKind(''); render(); q.focus(); }), '?');
      else st.append('Try the site search in the header.');
    }
    paint(raw, hits.map(h => h[1]));
  };

  q.addEventListener('input', render);
  q.addEventListener('keydown', e => {
    if (e.key === 'Escape' && q.value) { q.value = ''; render(); }
    if (e.key === 'Enter') { const f = found.querySelector('.gl-e'); if (f) f.scrollIntoView({ block: 'start' }); }
  });
  clr.addEventListener('click', () => { q.value = ''; render(); q.focus(); });
  chips.forEach(b => b.addEventListener('click', () => { setKind(b.dataset.glS); render(); }));
  views.forEach(b => b.addEventListener('click', () => { view = b.dataset.glV; render(); }));
  // A link to a word that a search or a filter is hiding clears both first.
  const reveal = () => {
    const id = decodeURIComponent(location.hash.slice(1)), e = id && $(id);
    if (e && court && court.contains(e) && court.hidden) { q.value = ''; view = 'court'; render(); e.scrollIntoView(); return; }
    if (!e || !e.classList.contains('gl-e')) return;
    // offsetParent is null when the word is filtered out, or when the court list is showing instead.
    if (!e.offsetParent) { q.value = ''; setKind(''); if (view === 'court') view = 'group'; render(); e.scrollIntoView(); }
    e.querySelectorAll('details').forEach(d => { d.open = true; d._auto = false; });
  };
  const first = new URLSearchParams(location.search).get('q');
  if (first) q.value = first.slice(0, 80);
  render();
  addEventListener('hashchange', reveal); reveal();
})();
"""


def page_parts(data, words, by_id):
    """(title, description, <main>, notice, structured data) for the page. The site build adds the header, footer and
    head, and the breadcrumb (Universal Paper / Glossary)."""
    n = len(words)
    counts = {s["id"]: sum(1 for w in words if w["standing"] == s["id"]) for s in data["standings"]}
    title = "Glossary | Universal Paper words, explained plainly"
    desc = (
        f"{n} words used in and around Universal Paper, each explained plainly: what the language defines, the "
        "standards it uses, and GPO and supply-chain words."
    )
    url = f"{SITE}/glossary/"
    dots = {"language": "t-lilac", "standard": "t-mint", "industry": "t-sun"}

    m = [
        '<main id="main">',
        '<div class="wrap phero gl-hero">',
        '<nav class="crumbs" aria-label="Breadcrumb"><a href="/">Universal Paper</a><span aria-hidden="true">/</span><span>Glossary</span></nav>',
        '<h1 class="display">The words, explained plainly.</h1>',
        f'<p class="lede">{n} words used in Universal Paper and around it. Each one has a plain description, a link to where it '
        "is defined, and its own address. The specification is the only source for what a word means in the language.</p>",
        '<form class="searchbar" role="search" onsubmit="return false">',
        '<svg class="ico" style="color:var(--ink-3)"><use href="#i-search"/></svg>',
        f'<label class="sr" for="glq">Search the glossary</label><input id="glq" type="search" placeholder="Search {n} words… try “fee” or “GPO”" '
        'autocomplete="off" autocapitalize="off" spellcheck="false" enterkeyhint="search">',
        '<button type="button" class="gl-clear" id="glClear" aria-label="Clear the search" hidden>'
        '<svg viewBox="0 0 16 16" width="14" height="14" aria-hidden="true"><path d="M3 3l10 10M13 3L3 13" fill="none" stroke="currentColor" stroke-width="1.6" stroke-linecap="round"/></svg></button>',
        "</form>",
        '<div class="gl-bar">',
        '<div class="fchips" role="group" aria-label="Filter by kind of word">',
        f'<button type="button" class="fchip" aria-pressed="true" data-gl-s="">All <b>{n}</b></button>',
    ]
    for s in data["standings"]:
        m.append(
            f'<button type="button" class="fchip" aria-pressed="false" data-gl-s="{s["id"]}"><i class="{dots[s["id"]]}"></i>'
            f"{esc(s['label'])} <b>{counts[s['id']]}</b></button>"
        )
    m += [
        "</div>",
        '<div class="seg" role="group" aria-label="Order">',
        '<button type="button" aria-pressed="true" data-gl-v="group">By subject</button>',
        '<button type="button" aria-pressed="false" data-gl-v="az">A to Z</button>',
    ]
    quoted = [(w, c) for w in words for c in w["_court"]]
    if quoted:
        m.append('<button type="button" aria-pressed="false" data-gl-v="court">In court</button>')
    m += ["</div>", "</div>", '<p class="gl-status" id="glStatus" role="status"></p>', "</div>"]

    m.append('<div class="wrap docs gl-docs">')
    m.append('<nav class="side" aria-label="Glossary sections">')
    m.append('<div id="glNavG"><b>Subjects</b>')
    for g in data["groups"]:
        m.append(f'<a href="#g-{g["id"]}">{esc(g["label"])}</a>')
    m.append("</div>")
    letters = sorted({letter(w) for w in words}, key=lambda c: (c != "0-9", c))
    m.append('<div id="glNavL" hidden><b>Letters</b>')
    for c in letters:
        m.append(f'<a href="#l-{c}">{c}</a>')
    m.append("</div>")
    if quoted:
        m.append('<div id="glNavC" hidden><b>Decisions</b>')
        for dec in data["decisions"]:
            m.append(f'<a href="#d-{dec["id"]}">{esc(dec["title"])}</a>')
        m.append("</div>")
    m.append(
        '<b>As data</b><a href="/glossary.md">Markdown</a><a href="/glossary/index.json">JSON</a>'
        '<b>The source</b><a href="/spec/">Specification</a><a href="/spec/terms/">Term library</a></nav>'
    )

    m.append('<div class="gl-list">')
    # The specification's own order: seven primitives, then the two value primitives.
    order = ["party", "role", "term", "agreement", "event", "state", "mandate", "identifier", "seal"]
    prim = sorted((w for w in words if w.get("primitive")), key=lambda w: order.index(w["id"]) if w["id"] in order else len(order))
    m.append('<div class="gl-top">')
    if prim:
        m.append(
            '<div class="gl-start"><span class="gl-l">New here? Start with the nine primitives</span>'
            + "".join(f'<a href="#{w["id"]}">{esc(w["word"])}</a>' for w in prim)
            + "</div>"
        )
    m.append(
        '<div class="gl-legend">'
        + "".join(
            f'<span class="gl-{s["id"]}"><b>{esc(s["short"])}</b>{esc(s["about"].split(". ")[0].rstrip(".") + ".")}</span>'
            for s in data["standings"]
        )
        + "</div>"
    )
    m.append("</div>")
    m.append('<nav class="gl-jump" aria-label="Jump to a subject">')
    for g in data["groups"]:
        m.append(f'<a href="#g-{g["id"]}">{esc(g["label"])}</a>')
    m.append("</nav>")
    m.append('<div id="glList">')
    for g in data["groups"]:
        ws = [w for w in words if w["group"] == g["id"]]
        m.append(
            f'<section class="gl-g" aria-labelledby="g-{g["id"]}"><h2 class="h3 gl-gh" id="g-{g["id"]}">{esc(g["label"])} '
            f"<span>{len(ws)} words</span></h2>"
        )
        for w in ws:
            m.append(entry_html(w, data, by_id))
        m.append("</section>")
    m.append("</div>")
    m.append('<div id="glAZ" hidden></div>')
    m.append('<div id="glHits" hidden></div>')
    if quoted:
        nw = len({w["id"] for w, _ in quoted})
        m.append('<div id="glCourt" hidden>')
        m.append(
            f'<div class="gl-top gl-cnote"><span class="gl-l">How courts describe {nw} of these words</span>'
            f"<div>{esc(data['court_note'])}</div></div>"
        )
        for dec in data["decisions"]:
            mine = [(w, c) for w, c in quoted if c["decision"] == dec["id"]]
            if not mine:
                continue
            m.append(
                f'<section class="gl-case" aria-labelledby="d-{dec["id"]}">'
                f'<h2 class="gl-cname" id="d-{dec["id"]}">{esc(dec["title"])}</h2>'
                f'<div class="gl-cmeta"><cite>{esc(cite_of(dec))}</cite>. {esc(dec["court_name"])}. '
                f'<a href="{esc(dec["url"])}" rel="noopener external">Read the decision</a></div>'
                f'<div class="gl-cabout">{esc(dec["about"])}</div>'
            )
            for w, c in mine:
                said = f'<div class="gl-said">{esc(c["said_by"])}</div>' if c.get("said_by") else ""
                m.append(
                    f'<div class="gl-cq"><a class="gl-cw gl-st gl-{w["standing"]}" href="#{w["id"]}">{esc(w["word"])}</a>'
                    f'<blockquote cite="{esc(dec["url"])}">{esc(c["quote"])}</blockquote>{said}</div>'
                )
            m.append("</section>")
        m.append("</div>")
    m.append(
        f'<div class="gl-foot">Updated {esc(data["updated"])}, against {esc(data["spec"])}. {esc(data["notice"])} '
        "Industry descriptions are general and are not legal advice. Court quotations show usage and define nothing. A word is missing or wrong? "
        '<a href="/support/">Tell us</a>. This page is also available as <a href="/glossary.md">Markdown</a> and as '
        '<a href="/glossary/index.json">JSON</a>, under <a href="/license/">CC BY 4.0</a>.</div>'
    )
    m.append("</div></div></main>")
    main = "\n".join(m)

    termset = {
        "@context": "https://schema.org",
        "@type": "DefinedTermSet",
        "@id": url,
        "url": url,
        "name": "Universal Paper glossary",
        "description": desc,
        "disambiguatingDescription": data["notice"],
        "inLanguage": "en",
        "dateModified": data["updated"],
        "isPartOf": {"@type": "WebSite", "name": "Universal Paper", "url": f"{SITE}/"},
        "publisher": {"@type": "Organization", "name": "Uppercentile", "url": "https://uppercentile.com"},
        "license": "https://creativecommons.org/licenses/by/4.0/",
        "hasDefinedTerm": [
            dict(
                {
                    "@type": "DefinedTerm",
                    "@id": f"{url}#{w['id']}",
                    "url": f"{url}#{w['id']}",
                    "termCode": w["id"],
                    "name": w["word"],
                    "description": plain(w["plain"]),
                },
                **({"alternateName": w["also"]} if w.get("also") else {}),
            )
            for w in words
        ],
    }

    notice = (
        '<div class="announce gl-notice" role="note" aria-label="Glossary notice"><div class="wrap"><span class="pill">Glossary</span>'
        f"<span>{esc(data['notice'])}</span></div></div>"
    )
    return title, desc, main, notice, termset


# ---------------------------------------------------------------- JSON and Markdown


def abs_url(href):
    return SITE + href if href.startswith("/") else href


def index_json(data, words, by_id):
    url = f"{SITE}/glossary/"
    out = {
        "title": "Universal Paper glossary",
        "url": url,
        "markdown": f"{SITE}/glossary.md",
        "updated": data["updated"],
        "spec": data["spec"],
        "notice": data["notice"],
        "source_of_truth": f"{SITE}/spec/",
        "license": "CC BY 4.0",
        "how_to_read": {
            "standing": {s["id"]: s["about"] for s in data["standings"]},
            "in_universal_paper.status": STATUS,
            "use.relation": RELATION,
            "not_the_same_as": "Pairs of words that are easy to confuse, with the difference in one or two sentences.",
            "primitive": data.get("primitives_note", ""),
            "in_court": data.get("court_note", ""),
        },
        "decisions": [
            dict(
                {k: x[k] for k in ("id", "title", "cite", "court", "court_name", "year", "about", "url")},
                **({"legal_data_hunter": x["ldh"]} if x.get("ldh") else {}),
            )
            for x in data.get("decisions", [])
        ],
        "court_quotes_checked": data.get("court_checked", ""),
        "groups": data["groups"],
        "count": {"all": len(words), **{s["id"]: sum(1 for w in words if w["standing"] == s["id"]) for s in data["standings"]}},
        "words": [],
    }
    for w in words:
        e = {"id": w["id"], "word": w["word"], "url": f"{url}#{w['id']}", "standing": w["standing"], "group": w["group"]}
        if w.get("primitive"):
            e["primitive"] = True
        if w.get("also"):
            e["also_called"] = w["also"]
        if w.get("from"):
            e["from"] = w["from"]
        e["description"] = plain(w["plain"])
        if "in_up" in w:
            e["in_universal_paper"] = {"status": w["in_up"]["status"], "text": plain(w["in_up"]["text"])}
        if "use" in w:
            e["use"] = {"relation": w["use"]["relation"], "text": plain(w["use"]["text"])}
        key = "defined_in" if w["standing"] == "language" else "references"
        e[key] = [{"label": r["label"], "url": abs_url(r["href"])} for r in w["refs"]]
        if w["_ns"]:
            e["not_the_same_as"] = [
                dict(({"id": ns["id"], "word": by_id[ns["id"]]["word"]} if "id" in ns else {"word": ns["word"]}), why=plain(ns["why"]))
                for ns in w["_ns"]
            ]
        if w.get("see"):
            e["see_also"] = w["see"]
        if w["_court"]:
            e["in_court"] = [
                dict(
                    {"quote": c["quote"]},
                    **({"said_by": c["said_by"]} if c.get("said_by") else {}),
                    decision=c["d"]["id"],
                    citation=cite_of(c["d"]),
                    url=c["d"]["url"],
                )
                for c in w["_court"]
            ]
        out["words"].append(e)
    return json.dumps(out, ensure_ascii=False, indent=2) + "\n"


def markdown(data, words, by_id):
    o = [
        "# Universal Paper glossary",
        "",
        f"> {data['notice']}",
        "",
        f"{len(words)} words. Updated {data['updated']}, against {data['spec']}. The same content as data: {SITE}/glossary/index.json",
        "",
        "Each word is one of three kinds:",
        "",
    ]
    for s in data["standings"]:
        o.append(f"- **{s['label']}.** {s['about']}")
    o.append("")
    if data.get("court_note"):
        o += [f"**In court.** {data['court_note']}", ""]
    for g in data["groups"]:
        o += [f"## {g['label']}", ""]
        for w in [w for w in words if w["group"] == g["id"]]:
            st = next(s for s in data["standings"] if s["id"] == w["standing"])
            o += [
                f"### {w['word']}",
                "",
                f"*{st['label']}*"
                + (f" · From {w['from']}" if w.get("from") else "")
                + (f" · Also called {', '.join(w['also'])}" if w.get("also") else ""),
                "",
                w["plain"],
                "",
            ]
            if "in_up" in w:
                o += [f"- **{STATUS[w['in_up']['status']]}.** {w['in_up']['text']}"]
            if "use" in w:
                o += [f"- **{RELATION[w['use']['relation']]}.** {w['use']['text']}"]
            for ns in w["_ns"]:
                name = by_id[ns["id"]]["word"] if "id" in ns else ns["word"]
                o += [f"- **Not the same as {name}.** {ns['why']}"]
            for c in w["_court"]:
                o += [
                    f'- **In court.** "{c["quote"]}" [{cite_of(c["d"])}]({c["d"]["url"]})'
                    + (f" {c['said_by']}" if c.get("said_by") else "")
                ]
            refs = ", ".join(f"[{r['label']}]({abs_url(r['href'])})" for r in w["refs"])
            o += [f"- **{REF_LABEL[w['standing']]}:** {refs}"]
            if w.get("see"):
                o += ["- **See also:** " + ", ".join(by_id[i]["word"] for i in w["see"])]
            o += [f"- **Link:** {SITE}/glossary/#{w['id']}", ""]
    return "\n".join(o)


def main(argv):
    if len(argv) == 4 and argv[2] == "--check":
        data, words, by_id = load(argv[1])
        errs = check(data, words, by_id, argv[3])
        for e in errs:
            print("FAIL", e)
        print(f"{len(words)} words, {len(errs)} problems")
        return 1 if errs else 0
    print(__doc__)
    return 2


if __name__ == "__main__":
    sys.exit(main(sys.argv))
