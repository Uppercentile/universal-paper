"""/change-process/: how a change to Universal Paper is suggested, checked and decided.

The copy is site/content/change-process.html, in four marked parts: the opening buttons, four example cards, four step
cards, then the numbered sections. Its styles are site/content/change-process.css, added to the trust pages' style block.
build_site.py puts the page in the site's own header and footer, with the trust pages' side navigation, and writes the
same copy as Markdown at /change-process.md. Python 3, standard library only.

    python site/build_change_process.py            # print the Markdown copy
"""

import html
import re
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
CONTENT = HERE / "content/change-process.html"  # the copy: the only file to edit for words
CSS = HERE / "content/change-process.css"
SRC = ("site/content/change-process.html", "site/content/change-process.css", "site/build_change_process.py")

SLUG = "change-process"
PATH = f"/{SLUG}/"
NAV = "How a change is made"
TITLE = "How a change is made | Universal Paper"
DESC = (
    "Suggest a change to Universal Paper: examples, what to send, how it is checked by tests, a model "
    "and a person, who decides, and where it is recorded."
)  # the site caps descriptions at 155 characters
LEDE = (
    "Found something unclear, missing or wrong? Tell us. Anyone can suggest a change, small ones included, "
    "and you do not need a finished answer. This page shows what a suggestion looks like and what happens to it."
)
EX_H, EX_P = (
    "What people suggest",
    ("Four made-up examples. Every change is one of three kinds, and each pull request says which. A question is welcome before you know."),
)
STEPS_H = "What happens next"
UPDATED, ISO = "1 December 2026", "2026-12-01"
SEARCH_SUB = "Suggest a change: what to send, how it is checked, who decides"


def parts(content):
    """content.html in four pieces: the hero buttons, the example cards, the step cards, the body."""
    hero, rest = content.split("<!-- examples -->", 1)
    examples, rest = rest.split("<!-- steps -->", 1)
    steps, body = rest.split("<!-- body -->", 1)
    return hero.replace("<!-- hero -->", "").strip(), examples.strip(), steps.strip(), body


def check(content):
    """Problems that should stop the build: no dashes in site copy, and each marked part present."""
    errs = [f"no {d!r} in site copy" for d in ("—", "–") if d in content]
    errs += [f"missing {m}" for m in ("<!-- hero -->", "<!-- examples -->", "<!-- steps -->", "<!-- body -->") if m not in content]
    return errs


def slugify(s):
    return re.sub(r"[^a-z0-9]+", "-", re.sub(r"<[^>]+>", "", s).lower()).strip("-")


def main_html(content, side, summary):
    """The page's <main>. side: the trust pages' side navigation with this page current; summary: its phone toggle."""
    hero, examples, steps, body = parts(content)
    toc, n = [], 0

    def h2(m):
        nonlocal n
        n += 1
        sid = slugify(m.group(1))
        toc.append(f'<a href="#{sid}"><span class="tn">{n:02d}</span>{m.group(1)}</a>')
        return f'<h2 id="{sid}" class="sec"><span class="sn">{n:02d}</span><span>{m.group(1)}</span></h2>'

    body = re.sub(r"<h2>(.*?)</h2>", h2, body)

    def table(m):
        heads = [re.sub(r"<[^>]+>", "", x) for x in re.findall(r"<th>(.*?)</th>", m.group(0))]

        def row(r):
            i = iter(heads)
            return re.sub(r"<td>", lambda _: f'<td data-th="{next(i)}">', r.group(0))

        return re.sub(r"<tr><td>.*?</tr>", row, m.group(0), flags=re.S)

    body = re.sub(r"<table>.*?</table>", table, body, flags=re.S)

    return f"""<main id="main">
  <div class="wrap phero">
    <nav class="crumbs" aria-label="Breadcrumb"><a href="/">Universal Paper</a><span aria-hidden="true">/</span><span>{NAV}</span></nav>
    <h1 class="display">{NAV}</h1>
    <p class="lede">{LEDE}</p>
    {hero}
    <p class="tmeta">Updated {UPDATED} · UP/0.1-draft</p>
  </div>
<section class="band tight" id="examples" aria-labelledby="ex-h" style="padding-bottom:0">
  <div class="wrap"><h2 class="bandh" id="ex-h">{EX_H}</h2><p class="bandp">{EX_P}</p></div>
  <div class="wrap exs">
{examples}
  </div>
</section>
<section class="band tight" aria-labelledby="st-h" style="padding-top:0;padding-bottom:0">
  <div class="wrap"><h2 class="bandh" id="st-h">{STEPS_H}</h2></div>
  <div class="wrap steps" style="margin-top:18px">
{steps}
  </div>
</section>
  <div class="wrap docs trust">
    {side}
    <div style="min-width:0">
      {summary}{side}</details>
      <article class="prose">
{body.strip()}
      </article>
    </div>
    <aside class="toc" aria-label="On this page"><b>On this page</b>{"".join(toc)}</aside>
  </div>
</main>"""


def markdown(content):
    """The same copy as Markdown, for /change-process.md. It handles only the tags content.html uses."""
    site = "https://universalpaper.org"

    def inline(t):
        def link(m):
            href = m.group(1)
            href = f"{site}/{SLUG}/{href}" if href.startswith("#") else site + href if href.startswith("/") else href
            return f"[{m.group(2).replace(' ↗', '')}]({href})"

        t = re.sub(r'<a href="([^"]*)"[^>]*>(.*?)</a>', link, t)
        t = re.sub(r"<strong>(.*?)</strong>", r"**\1**", t)
        t = re.sub(r"<code>(.*?)</code>", r"`\1`", t)
        return html.unescape(re.sub(r"\s+", " ", re.sub(r"<[^>]+>", "", t))).strip()

    def record(block):
        cap = re.search(r"<figcaption><span>(.*?)</span>(.*?)</figcaption>", block, re.S)
        return (
            [f"{cap.group(1)}: {inline(cap.group(2))}", ""]
            + [f"- {inline(dt)}: {inline(dd)}" for dt, dd in re.findall(r"<dt>(.*?)</dt><dd>(.*?)</dd>", block, re.S)]
            + [""]
        )

    hero, examples, steps, body = parts(content)
    out = [f"# {NAV}", "", f"> {LEDE}", "", f"Updated {ISO}, against UP/0.1-draft. The same page on the site: {site}/{SLUG}/", ""]
    out += [" · ".join(inline(a) for a in re.findall(r"<a .*?</a>", hero)[:1]), "", f"## {EX_H}", "", EX_P, ""]
    for kind, quote, what in re.findall(
        r'<span class="k">(.*?)</span><blockquote>(.*?)</blockquote><p><b>.*?</b>(.*?)</p>', examples, re.S
    ):
        out.append(f"- **{inline(kind)}.** {inline(quote)} What happens: {inline(what)}")
    out += ["", f"## {STEPS_H}", ""]
    for i, (name, text) in enumerate(re.findall(r"<h3>(.*?)</h3><p>(.*?)</p>", steps), 1):
        out.append(f"{i}. **{name}.** {inline(text)}")
    out.append("")
    n = 0
    for tag, block in re.findall(r"<(h2|p|ul|figure|section)\b[^>]*>(.*?)</\1>", body, re.S):
        if tag == "h2":
            n += 1
            out += [f"## {n:02d} {inline(block)}", ""]
        elif tag == "p":
            links = re.findall(r"<a .*?</a>", block)
            out += [" · ".join(inline(a) for a in links) if 'class="go"' in block else inline(block), ""]
        elif tag == "ul":
            out += [f"- {inline(li)}" for li in re.findall(r"<li>(.*?)</li>", block, re.S)] + [""]
        elif tag == "section":
            out += [f"- **{inline(h)}.** {inline(t)}" for h, t in re.findall(r"<h3>(.*?)</h3><p>(.*?)</p>", block, re.S)] + [""]
        else:
            out += record(block)
    md = "\n".join(out).rstrip() + "\n"
    if "<" in md:
        raise SystemExit("change-process: a tag reached the Markdown copy")
    return md


if __name__ == "__main__":
    text = CONTENT.read_text(encoding="utf-8")
    errs = check(text)
    if errs:
        raise SystemExit("change-process: " + "; ".join(errs))
    sys.stdout.write(markdown(text))
