"""Builds the Paperf page for the Universal Paper site, its Markdown and data copies, the download manifest
and the font archive. Python 3, standard library only.

    python3 -I specimen/build_page.py

Writes, under site/ (the folder that is copied into the root of the site):
    site/paperf/index.html      the page, on the site's own shell (specimen/shell.html)
    site/paperf/index.json      the same content as data, with a SHA-256 for every file
    site/paperf.md              the same content as Markdown
    site/paperf/fonts/          the fonts, the manifest, and the copy of Funnel Sans used for the comparisons
    site/paperf/Paperf-<version>.zip, site/paperf/OFL.txt
and fonts/manifest.json and Paperf-<version>.zip at the top of the package.

The drawings on the page come from specimen/outlines.json: the outlines of the Regular weight,
as the system reads them from the font files. Set PAPERF_TOOL to the compiled tools/paperftool.swift
to refresh that file after the fonts change.
"""
import datetime, hashlib, html, json, os, re, shutil, subprocess, sys, zipfile

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
sys.path.insert(0, HERE)
from draw import Drawing, path  # noqa: E402

INFO = json.load(open(os.path.join(ROOT, "fonts", "paperf.json")))
IDS, VERSION = INFO["glyph_ids"], INFO["version"]
STYLES = [("Light", 300), ("Regular", 400), ("Medium", 500), ("SemiBold", 600), ("Bold", 700), ("ExtraBold", 800)]
TIPPED = "f_plain" in IDS                                         # the f with a turned-down tip is the default f

# ---------------------------------------------------------------- outlines
OUT = os.path.join(HERE, "outlines.json")
tool = os.environ.get("PAPERF_TOOL")
if tool:
    def dump(font):
        return json.loads(subprocess.run([tool, "dump", font, "400"], check=True, capture_output=True).stdout)
    p, f = dump(os.path.join(ROOT, "fonts", "Paperf-wght.ttf")), dump(os.path.join(ROOT, "source", "funnel", "FunnelSans-wght-latin.ttf"))

    def keep(d, g):
        G = d["glyphs"][g]
        return {"adv": round(G["adv"], 1), "c": [[[round(x, 1), round(y, 1), on] for x, y, on in c] for c in G["contours"]]}
    chars = "Il1tO0f9:45agS&R7-26;GHxQ"
    data = {"paperf": {c: keep(p, p["cmap"][str(ord(c))]) for c in chars}, "funnel": {c: keep(f, f["cmap"][str(ord(c))]) for c in chars},
            "codepoints": sorted(int(k) for k in p["cmap"]), "upm": {"paperf": p["upm"], "funnel": f["upm"]}}
    for k, g in IDS.items():
        data["paperf"]["#" + k] = keep(p, g)
    json.dump(data, open(OUT, "w"), separators=(",", ":"))
DATA = json.load(open(OUT))
P, F = DATA["paperf"], DATA["funnel"]
UPM, FUPM = DATA.get("upm", {}).get("paperf", 1200), DATA.get("upm", {}).get("funnel", 1200)
K = FUPM / float(UPM)                                             # how much larger Paperf is drawn than Funnel at the same type size


def grown(g, k=None):
    """A glyph as it stands beside Funnel's at the same type size."""
    k = k or K
    return {"adv": g["adv"] * k, "c": [[[x * k, y * k, on] for x, y, on in c] for c in g["c"]]}
GUIDES = [(0, "Baseline"), (600, "x-height"), (810, "Cap height"), (840, "Ascender")]


def box(g):
    xs = [q[0] for c in g["c"] for q in c]
    ys = [q[1] for c in g["c"] for q in c]
    return min(xs), min(ys), max(xs), max(ys)


def row(names, gap=60):
    """Glyphs side by side: (glyph, x) and the total width."""
    out, x = [], 0.0
    for n in names:
        out.append((P[n], x))
        x += P[n]["adv"] + gap
    return out, x - gap


# ---------------------------------------------------------------- the drawings
def hero():
    seq, w = row(["#I_bar", "l", "1", "#zero_stroke", "O"], 90)
    d = Drawing((-330, -190, w + 110, 1000), "pf-fig dark", "Capital I, small l, one, zero and capital O as outlines with their points", mark=0.5)
    for y, label in GUIDES:
        d.guide(y, label, "right" if y == 840 else "left")
    for g, x in seq:
        d.vline(x)
        d.vline(x + g["adv"])
        d.glyph(g["c"], x)
    for g, x in seq:
        d.points(g["c"], x, coords=False, angles=False)
    return d.svg()


def fig_l():
    t, l = P["t"], P["l"]
    lx = t["adv"] + 70
    d = Drawing((-70, -170, lx + l["adv"] + 150, 370), "pf-fig", "The foot of the small t and the foot of the small l", mark=1.0)
    d.guide(0, "Baseline")
    d.glyph(t["c"])
    d.glyph(l["c"], lx)
    d.points(t["c"], coords=True)
    d.points(l["c"], lx, coords=True)
    b = box(l)
    stem_l, stem_r = l["c"][0][5][0], l["c"][0][6][0]
    foot = l["c"][0][7][1]
    d.dim(lx + stem_r, foot, lx + b[2], foot, "%d" % round(b[2] - stem_r), off=46)
    d.dim(lx + b[2], 0, lx + b[2], foot, "%d" % round(foot), off=40, side=-1)
    d.dim(lx + stem_l, 262, lx + stem_r, 262, "%d" % round(stem_r - stem_l))
    tb = box(t)
    ts = t["c"][0][15][0]
    d.dim(ts, t["c"][0][15][1], tb[2], t["c"][0][15][1], "%d" % round(tb[2] - ts), off=46)
    d.note(18, 318, "t")
    d.note(lx - 6, 318, "l")
    return d.svg()


def fig_zero():
    z, o = P["#zero_stroke"], P["O"]
    ox = z["adv"] + 90
    d = Drawing((-90, -230, ox + o["adv"] + 90, 960), "pf-fig", "The zero with its stroke beside the capital O", mark=1.0)
    d.guide(0, "")
    d.guide(810, "")
    fz, fo = F["0"], F["O"]
    d.glyph(z["c"])
    d.glyph(o["c"], ox)
    d.glyph(fz["c"], cls="ghost")
    d.glyph(fo["c"], ox + (box(o)[0] - box(fo)[0]), cls="ghost")
    d.points(z["c"], coords=False, angles=False)
    d.points(o["c"], ox, coords=False, angles=False)
    dot = z["c"][2]
    x0, x1 = min(q[0] for q in dot), max(q[0] for q in dot)
    y0, y1 = min(q[1] for q in dot), max(q[1] for q in dot)
    bz, bo = box(z), box(o)
    d.dim(bz[0], -110, bz[2], -110, "%d wide" % round(bz[2] - bz[0]), side=-1)
    d.dim(ox + bo[0], -110, ox + bo[2], -110, "%d wide" % round(bo[2] - bo[0]), side=-1)
    return d.svg(), round(x1 - x0), round(y1 - y0), round(bo[2] - bo[0]), round(bo[3] - bo[1]), round(box(fo)[2] - box(fo)[0]), round(bz[2] - bz[0]), round(box(fz)[2] - box(fz)[0])


def fig_i():
    seq, w = row(["#I_bar", "1"], 110)
    d = Drawing((-170, -170, w + 150, 990), "pf-fig", "The capital I with bars, beside the one", mark=0.9)
    d.guide(0, "Baseline", "right")
    d.guide(810, "Cap height", "right")
    g = P["#I_bar"]
    c = g["c"][0]
    plain = F["I"]
    d.glyph(g["c"])
    d.glyph(plain["c"], c[2][0] - plain["c"][0][0][0], cls="ghost")
    for q, x in seq[1:]:
        d.glyph(q["c"], x)
    d.points(g["c"], coords=True, label={(0, 0), (0, 1), (0, 4), (0, 5), (0, 6), (0, 11)})
    for q, x in seq[1:]:
        d.points(q["c"], x, coords=False, angles=True, only=None)
    d.dim(c[4][0], 810, c[3][0], 810, "%d" % round(c[3][0] - c[4][0]), off=48)
    d.dim(c[6][0], c[7][1], c[6][0], 810, "%d" % round(810 - c[7][1]), off=30, side=-1)
    d.dim(c[2][0], 405, c[9][0], 405, "%d" % round(c[9][0] - c[2][0]))
    return d.svg()


def fig_f():
    t = P["t"]
    f = P["f"] if TIPPED else P["#f_hook"]
    old = F["f"]
    fx = t["adv"] + 110
    d = Drawing((-150, -150, fx + f["adv"] + 230, 980), "pf-fig", "The small t and the small f", mark=1.2)
    d.guide(0, "Baseline")
    d.guide(600, "x-height")
    d.guide(840, "Ascender")
    d.glyph(t["c"])
    d.glyph(f["c"], fx)
    d.glyph(old["c"], fx + (f["c"][0][0][0] - old["c"][0][0][0]), cls="ghost")
    d.points(t["c"], coords=False)
    d.points(f["c"], fx, coords=False)
    if TIPPED:
        c = f["c"][0]
        d.dim(fx + c[15][0], c[15][1], fx + c[15][0], c[17][1], "%d" % round(c[17][1] - c[15][1]), off=44, side=-1)
    return d.svg()


def fig_marks():
    names = ["9", "#colon_raised", "4", "5"]
    seq, w = row(names, 0)
    d = Drawing((-130, -210, w + 130, 1020), "pf-fig", "A time, 9:45, with the colon at the middle of the figures", mark=1.0)
    d.guide(0, "Baseline")
    d.guide(810, "Cap height")
    v = d.v
    d.add('<line class="mid" x1="%s" y1="-405" x2="%s" y2="-405"/>' % (v[0], v[2]))
    d.note(v[2] - 1.6 * d.u, 405 + 1.1 * d.u, "Middle of the figures", anchor="end", cls="at")
    for g, x in seq:
        d.glyph(g["c"], x, cls="soft" if g is not P["#colon_raised"] else "ink")
    cg, cx = seq[1]
    d.glyph(F[":"]["c"], cx + (box(P[":"])[0] + box(P[":"])[2] - box(F[":"])[0] - box(F[":"])[2]) / 2.0, cls="ghost")
    d.points(cg["c"], cx, coords=False, angles=False)
    b = box(cg)
    pb = box(P[":"])
    d.dim(cx + b[2], (pb[1] + pb[3]) / 2.0, cx + b[2], (b[1] + b[3]) / 2.0, "%d" % round(b[1] - pb[1]), off=60, side=-1)
    return d.svg()


def fig_r():
    r, old = P["R"], F["R"]
    d = Drawing((-190, -170, r["adv"] + 250, 990), "pf-fig", "The capital R with a slanted leg, over Funnel's R", mark=1.3)
    d.guide(0, "Baseline")
    d.guide(810, "Cap height")
    d.glyph(r["c"])
    d.glyph(old["c"], cls="ghost")
    d.points(r["c"], coords=False, angles=True, only={(0, i) for i in (13, 14, 15, 16)})
    c = r["c"][0]
    d.dim(c[15][0], 0, c[14][0], 0, "%d" % round(c[14][0] - c[15][0]), off=60, side=-1)
    return d.svg()


def fig_size():
    names = "Hxg"
    gap = 40
    x, parts = 0.0, []
    wf = sum(F[c]["adv"] for c in names)
    wp = sum(P[c]["adv"] * K for c in names)
    d = Drawing((-560, -330, wf + wp + 760, 1060), "pf-fig", "The letters H, x and g in Funnel Sans and in Paperf at the same type size", mark=0.9)
    d.guide(0, "Baseline")
    d.guide(810 * K, "Paperf capitals", "right")
    d.guide(810, "Funnel capitals")
    for c in names:
        d.glyph(F[c]["c"], x, cls="soft")
        x += F[c]["adv"]
    x += 520
    px = x
    for c in names:
        g = grown(P[c])
        d.glyph(g["c"], x)
        x += g["adv"]
    hb, pb = box(F["H"]), box(grown(P["H"]))
    d.dim(hb[0], 0, hb[0], 810, "%.1f%%" % (81000.0 / FUPM), off=70)
    d.dim(px + pb[0], 0, px + pb[0], 810 * K, "%.1f%%" % (81000.0 / UPM), off=70)
    return d.svg()


def curves():
    out = []
    for ch, name in (("a", "small a"), ("g", "small g"), ("S", "capital S"), ("&", "ampersand"), ("G", "capital G"), ("7", "seven")):
        g = P[ch]
        mid = g["adv"] / 2.0
        d = Drawing((mid - 470, -300, mid + 470, 900), "pf-fig", "The outline of the %s with its points" % name, mark=2.6)
        d.guide(0, "")
        d.guide(600 if ch.islower() else 810, "")
        d.glyph(g["c"])
        d.points(g["c"], coords=False, angles=True)
        out.append('<figure class="pf-shot">%s</figure>' % d.svg())
    return "".join(out)


def compare(after):
    """Only characters that were redrawn. Both sides come from the outlines in the font files, at the same type size."""
    names_a = ["#I_bar", "l", "1", "#zero_stroke", "O", "Q", "f" if TIPPED else "#f_hook", "R", ":", ";"]
    names_b = ["I", "l", "1", "0", "O", "Q", "f", "R", ":", ";"]
    ga, gb = [grown(P[n]) for n in names_a], [F[n] for n in names_b]
    widths = [max(a["adv"], b["adv"]) + 230 for a, b in zip(ga, gb)]    # the wider of the two drawings, and room on each side
    x0, parts = 0.0, []
    for i, w in enumerate(widths):
        g = ga[i] if after else gb[i]
        if i:
            parts.append('<line class="cell" x1="%d" y1="-1010" x2="%d" y2="230"/>' % (x0, x0))
        parts.append('<path class="g" d="%s"/>' % path(g["c"], x0 + (w - g["adv"]) / 2.0))
        x0 += w
    return '<svg viewBox="0 -1010 %d 1240" aria-hidden="true">%s</svg>' % (x0, "".join(parts))


# ---------------------------------------------------------------- the text of the page
SITE = "https://universalpaper.org"
URL = SITE + "/paperf/"
UPDATED = os.environ.get("PAPERF_DATE") or datetime.date.today().isoformat()
TITLE = "Paperf | The typeface made for Universal Paper agreements"
WHAT = "The typeface made to express Universal Paper agreements, Term by Term."
DESCRIPTION = ("Paperf is the open typeface made to express Universal Paper agreements, Term by Term. It is optional and free: "
               "six weights and a variable font, tested against seven other typefaces.")
STANDING = ("Paperf is not part of the Universal Paper language. Agreements do not depend on it. "
            "Any typeface can set an agreement, and the text and its fingerprint are the same in all of them.")
CREDIT = ("Paperf is based on Funnel Sans, designed by NORD ID and Kristian Möller. Funnel Sans is Copyright 2023 The Funnel Project Authors "
          "and is licensed under the SIL Open Font License 1.1. Paperf is not Funnel Sans and is not endorsed by its authors.")
AGENT_RULES = [
    "Paperf is optional. You never need it to read, check or sign an agreement.",
    "Read the text whenever the text is there. No typeface makes a picture of text as good as the text.",
    "When you make something a person or another agent may read as a picture (a PDF, a screenshot, a printed page), Paperf keeps codes, amounts and fingerprints apart.",
    "Paperf never changes a character. Text copied from it is the text that was written, and its fingerprint is the same.",
    "Take the files from these addresses. Each has a SHA-256 of its bytes in the data file, so a copy can be checked against it.",
]


def mk(s):
    """'B1[0O]8' gives the text and the positions of the bracketed characters, which are the ones a change is about."""
    text, idx, on = [], [], False
    for ch in s:
        if ch == "[":
            on = True
        elif ch == "]":
            on = False
        else:
            if on:
                idx.append(len(text))
            text.append(ch)
    return "".join(text), idx


DETAILS = []


def detail(n, slug, flip, fig, caption, title, body, when, always, sample, note=""):
    text, idx = mk(sample)
    DETAILS.append({"id": "change-" + slug, "title": title, "when": when, "text": body, "sample": text})
    marks = ",".join(str(i) for i in idx)
    return ('<article class="pf-detail%s" id="change-%s"><figure class="pf-shot">%s<figcaption>%s</figcaption></figure><div><p class="pf-num">%02d</p><h3>%s</h3>%s'
            '<span class="pf-tag%s">%s</span><div class="pf-pair" role="group" aria-label="The same text in Funnel Sans and in Paperf">'
            '<div><small>Funnel Sans</small><span class="pf-plain" data-pf-mark="%s">%s</span></div>'
            '<div><small>Paperf</small><span data-pf-mark="%s">%s</span></div></div>%s</div></article>') % (
        " pf-flip" if flip else "", slug, fig, caption, n, title, "".join("<p>%s</p>" % b for b in body), " pf-always" if always else "", when,
        marks, html.escape(text), marks, html.escape(text), '<p class="pf-pairnote">%s</p>' % note if note else "")


ZERO = fig_zero()
PCT_P, PCT_F = 81000.0 / UPM, 81000.0 / FUPM
details = [
    detail(1, "zero", False, ZERO[0], "The zero and the capital O at Regular, over Funnel's (dashed). The O is %d units wide and %d tall, where Funnel's is %d wide. The zero is %d wide, where Funnel's is %d. The stroke inside is %d units tall and stays clear of the bowl." % (ZERO[3], ZERO[4], ZERO[5], ZERO[6], ZERO[7], ZERO[2]),
           "A round O and a narrow zero", ["The capital O and the zero are the pair that text recognizers swap most, in every typeface tested. Paperf pulls them apart from both sides. The O is a full circle. The zero is narrower than Funnel's and keeps the width of the other figures.",
                                           "Next to letters and inside a fingerprint, the zero also takes a short stroke. A dot was tried first: the older recognizer still read it as an O. A long stroke was read as @ or 8. In a price, a date, a time or a plain number the zero stays plain.",
                                           "The stroke was also tried in codes written with hyphens, such as LOT-0042, where the zeros stand among figures and not against a letter. It read no better at print size, and in rough scans at the small size the stroked zero came back as an 8. So those zeros stay plain."],
           "Always. The stroke next to letters, and in fingerprints", True, "L[O]T B1[0O]8 [0O]",
           'One zero, two forms. Against a letter or in a fingerprint it carries the stroke: <span class="pf-eg">B10O8</span>, <span class="pf-eg">sha256:0a0f</span>. Among figures it is plain, in a date, a time, an amount or a code written with a hyphen: <span class="pf-eg">2028-01-10</span>, <span class="pf-eg">10:00</span>, <span class="pf-eg">1,050.00</span>, <span class="pf-eg">LOT-0042</span>. Paperf has no dotted zero.'),
    detail(2, "l", True, fig_l(), "The feet of t and l at Regular, with the coordinates of each point in font units. %s units make one em." % format(int(UPM), ","),
           "A foot for the l", ["In Funnel Sans the small l is a plain stroke, the same as a capital I and close to a one. Paperf gives it the foot Funnel already draws on its t: the same curve, the same thickness, a little shorter."],
           "Always", True, "a[ll] bi[ll]s, [l]ega[l]"),
    detail(3, "i", False, fig_i(), "The capital I with bars, over Funnel's plain I (dashed), beside the one. The colored figures are the angles of the one.",
           "Bars on the I, none on the one", ["In a code such as a lot number, a capital I and a one can stand side by side. There the I takes wide bars, cut to the weight of the bar of the T. It does the same beside a small l, a bar or another I. In other words it stays a plain stroke, as Funnel drew it.",
                                              "The one gives up the bar at its foot, as Funnel's own proportional one already does. With the bar, the older recognizer read a one as an l or an I."],
           "The one always. The bars next to figures, l, | and I", False, "B[1]0[I1]Z [II1] [I]l"),
    detail(4, "f", True, fig_f(), "The t and the f at Regular, with Funnel's f dashed. The measure is how far the new tip drops below the arm. The right shoulder mirrors the left.",
           "A tip on the f", ["Funnel's f ends flat, at about the height and reach of the bar of its t. Text recognizers read it as a t: fees became tees. Paperf carries the arm farther out and turns its tip down.",
                              "It matters most inside a fingerprint, where an f is one of sixteen characters that carry no meaning to check against."],
           "Always", True, "[f]ees di[ff]er, a[f]ter"),
    detail(5, "r", False, fig_r(), "The capital R at Regular, over Funnel's (dashed). The measure is the width of the leg where it stands on the baseline.",
           "A slanted leg on the R", ["Funnel's R stands on an upright leg that closes the letter at the bottom. In a rough scan it was read as an A. Paperf's leg runs out at a slant, as it does on the K."],
           "Always", True, "[R]A[R]E [R]8A"),
    detail(6, "marks", True, fig_marks(), "A time at Regular. The dashed colon is Funnel's, centered on small letters. The solid one is raised by the figure shown, and its dots are larger.",
           "Marks that sit with the figures", ["A hyphen or colon is drawn to sit among small letters. Between figures it sits low. In Paperf, a hyphen, colon or en dash between two figures rises to the middle of the figures.",
                                               "The colon and semicolon also have larger dots and more room on each side. At small sizes Funnel's were read as a comma, a period or a hyphen."],
           "The room always. The rise between figures", False, "06[-]02 09[:]45[;] A[:] 9.10"),
    detail(7, "size", False, fig_size(), "H, x and g in Funnel Sans (gray) and Paperf at the same type size. The figures are the height of the capitals as a share of the type size.",
           "Larger at the same size", ["Funnel Sans is drawn small for its type size. Its capitals stand %.1f%% of it, where Verdana's and Menlo's stand 73%%. Paperf draws every letter %.0f%% larger, to the same height as those two." % (PCT_F, 100 * (K - 1)),
                                       "In small text that is the difference between reading a 5 and reading an S. A page set in Paperf needs a slightly smaller type size than the same page in Funnel Sans."],
           "Always", True, "[Renews 2028]"),
]

forms = [
    ("Fingerprint", "After <b>sha256:</b> or <b>ed25519:</b>, every zero takes a stroke, so the sixteen characters of a fingerprint stay apart.", "sha256:e4175fa94d9835f2c6c5f97e7a837c9b"),
    ("Code", "Where capitals and figures stand together, the zero takes a stroke and the capital I takes bars.", "HIN HYP001058 &nbsp; B10O8I1Z0"),
    ("Number", "A number that is all figures needs no marks, and gets none.", "GTIN 00000000000017"),
    ("Timestamp", "Between figures, the hyphen and colon rise to the middle of the figures. The zeros of a date and a time stay plain.", "2027-06-02T09:00:00Z"),
    ("Date", "The same rule for the colon. Nothing else changes.", "1 January 2027, 00:00 UTC"),
    ("Amount", "Figures share one width, so amounts line up in a column.", "USD 9.10 &nbsp; USD 21.75"),
]
presets = [
    ["Fingerprint", "Agreement hash: sha256:e4175fa94d9835f2c6c5f97e7a837c9b4d638940f5239e020f04d38ae609745a"],
    ["Codes", "HIN HYP001058   LOT B10O8I1Z0   ID O0I1l"],
    ["Dates", "In force from 1 January 2027, 00:00 UTC until 2028-01-01T00:00:00Z"],
    ["Prices", "GTIN 00000000000017: A: USD 9.10; B: USD 9.40; C: USD 9.80"],
    ["Prose", "The Supplier pays the Aggregator an administrative fee equal to 2.5% of the net sales reported for that period."],
    ["Alphabet", "ABCDEFGHIJKLMNOPQRSTUVWXYZ abcdefghijklmnopqrstuvwxyz 0123456789"],
]
weights = "".join('<div class="pf-w"><small>%s %d</small><span style="font-weight:%d">Renewal on 1 January 2028</span></div>' % (n, w, w) for n, w in STYLES)

# ---------------------------------------------------------------- research
RESEARCH = [
    {"title": "Type was drawn for machines sixty years ago.",
     "text": "OCR-A and OCR-B were made in the 1960s so that reading machines could tell every character apart, and both became international standards. OCR-B is still used for the machine-readable lines of passports and for the figures under barcodes.",
     "took": "OCR-B gives its capital I bars and its small l a foot, and keeps its zero narrower than its O. Paperf reached the same answers from its own tests. Unlike OCR-B it has letters of different widths and six weights, so a whole agreement can be set in it.",
     "sources": [("OCR-B, with the history of ISO 1073-2", "https://en.wikipedia.org/wiki/OCR-B")]},
    {"title": "Type made for hard reading separates the same pairs.",
     "text": "Atkinson Hyperlegible was drawn in 2019 for readers with low vision. Its makers name the characters they set apart first: B and 8, O and 0, and 1, I, i and l.",
     "took": "The pairs that trouble people are the pairs that trouble text recognizers. Paperf redraws those and leaves the rest of Funnel Sans alone.",
     "sources": [("Atkinson Hyperlegible, design features", "https://www.brailleinstitute.org/freefont/")]},
    {"title": "A model reads a picture of text worse than the text.",
     "text": "Benchmarks published in 2026 gave vision models the same content twice, once as characters and once as an image. The models did worse on the image, and the gap grew as the rendering got harder.",
     "took": "Give an agent the text whenever you can. A typeface matters only when a picture is all there is: a scan, a photo, a screenshot, or a PDF with no text layer.",
     "sources": [("VISTA-Bench", "https://arxiv.org/pdf/2602.04802"), ("Reading ≠ Seeing", "https://arxiv.org/pdf/2603.08497v1")]},
    {"title": "A model leans on the word it expects.",
     "text": "Studies of vision models find that they use what a word should be, and can rewrite what is on the page instead of reading it.",
     "took": "A fingerprint or a lot number has no expected word to fall back on. Those are the characters Paperf redraws, and the pages its tests weigh most.",
     "sources": [("Texture or Semantics?", "https://arxiv.org/pdf/2503.23768"), ("Do VLMs Read or Rewrite?", "https://arxiv.org/pdf/2607.21617")]},
    {"title": "No public benchmark compares typefaces for agents.", "wide": True,
     "text": "We looked and found none. So Paperf was tested here: eight typefaces, five kinds of page, clean and roughened scans, two text recognizers and two sizes. The pages, the method and every number are in the package, and the test can be run again by anyone.",
     "label": "What the tests do not show", "took": "They use one maker's two recognizers on made-up scans, in English and codes only. No language model was tested. Treat a difference of a few characters as noise.",
     "sources": [("The results on this page", "#tests"), ("The results as data", "/paperf/index.json")]},
]


TOOK = "What Paperf takes from it"


def research_html():
    out = []
    for i, r in enumerate(RESEARCH):
        src = ", ".join('<a href="%s"%s>%s</a>' % (u, ' rel="noopener"' if u.startswith("http") else "", html.escape(t)) for t, u in r["sources"])
        out.append('<article class="pf-finding%s"><p class="pf-num">%02d</p><h3>%s</h3><p>%s</p><p class="pf-took"><b>%s.</b> %s</p><p class="pf-src">%s: %s</p></article>' % (
            " pf-wide" if r.get("wide") else "", i + 1, r["title"], r["text"], r.get("label", TOOK), r["took"], "Sources" if len(r["sources"]) > 1 else "Source", src))
    return "".join(out)


# ---------------------------------------------------------------- test results
KINDS = [("agreement", "Agreement text"), ("values", "Values"), ("identifiers", "Codes"), ("hyphenated", "Hyphenated codes"), ("mixed", "Look-alike stress")]
TESTS = {"unit": "wrong characters per 1,000 characters read; lower is better", "tables": []}


def results():
    path_ = os.path.join(ROOT, "test", "results.json")
    if not os.path.exists(path_):
        return "<p>No test results yet. Run test/run_tests.py.</p>"
    R = json.load(open(path_))
    runs = R["runs"]
    fonts = R.get("fonts") or list(dict.fromkeys(r["font"] for r in runs))
    n = R.get("seeds", 1)
    TESTS["typefaces"] = fonts
    TESTS["method"] = ("Five kinds of page (agreement text, values, codes, codes written with hyphens, look-alike characters) were set in each typeface, read clean and roughened as a light and a rough scan "
                       "(%d noise patterns each), and read back by a text recognizer. Wrong characters were counted against the text that was set." % n)

    def rate(font, em, level, kind):
        rs = [r for r in runs if (r["font"], r["em_px"], r["recognizer"], r["page"]) == (font, em, level, kind)]
        return 1000.0 * sum(r["wrong"] for r in rs) / max(1, sum(r["characters"] for r in rs))

    def exact(font, em, level):
        rs = [r for r in runs if (r["font"], r["em_px"], r["recognizer"]) == (font, em, level)]
        return sum(r["values_exact"] for r in rs), sum(r["values"] for r in rs)

    def table(em, level, title, sub):
        cols = {k: {f: rate(f, em, level, k) for f in fonts} for k, _ in KINDS}
        ex = {f: exact(f, em, level) for f in fonts}
        order = sorted(fonts, key=lambda f: sum(cols[k][f] for k, _ in KINDS))
        rows, data = [], []
        for f in order:
            cells = []
            for k, _ in KINDS:
                v, top = cols[k][f], max(cols[k].values()) or 1
                best = v <= min(cols[k].values()) + 1e-9
                cells.append('<td class="pf-n"><div class="pf-rbar"><span%s>%.1f</span><i style="width:%.0f%%"></i></div></td>' % (' class="pf-best"' if best else "", v, 62 * v / top))
            e = ex[f]
            eb = e[0] == max(x[0] for x in ex.values())
            rows.append('<tr%s><th scope="row">%s</th>%s<td><span%s>%d</span> of %d</td></tr>' % (' class="pf-us"' if f == "Paperf" else "", html.escape(f), "".join(cells), ' class="pf-best"' if eb else "", e[0], e[1]))
            data.append({"typeface": f, "agreement_text": round(cols["agreement"][f], 1), "values": round(cols["values"][f], 1), "codes": round(cols["identifiers"][f], 1), "hyphenated_codes": round(cols["hyphenated"][f], 1),
                         "look_alikes": round(cols["mixed"][f], 1), "values_read_back_exactly": e[0], "values_total": e[1]})
        TESTS["tables"].append({"title": title, "note": re.sub(r"\s+", " ", sub), "recognizer": level, "pixels_per_em": em, "rows": data})
        head = "".join('<th scope="col">%s</th>' % t for _, t in KINDS)
        return ('<div><h3 class="pf-res-h">%s<small>%s</small></h3><div class="pf-res-scroll"><table class="pf-res"><thead><tr><th scope="col">Typeface</th>%s<th scope="col">Values exact</th></tr></thead><tbody>%s</tbody></table></div></div>'
                % (title, sub, head, "".join(rows)))

    sizes = sorted({r["em_px"] for r in runs}, reverse=True)
    big, small = sizes[0], sizes[-1]
    pe, me = exact("Paperf", big, "accurate"), exact("Menlo", big, "accurate")
    ps, ms = exact("Paperf", small, "accurate"), exact("Menlo", small, "accurate")
    code_p, code_m = rate("Paperf", big, "accurate", "identifiers"), rate("Menlo", big, "accurate", "identifiers")
    head = [("%d of %d" % pe, "values read back exactly at print size, across clean, light and rough scans. Menlo: %d." % me[0]),
            ("%d%% fewer" % (round(100 * (1 - code_p / code_m)) if code_m else 0), "wrong characters than Menlo in codes that mix capitals and figures."),
            ("%d of %d" % ps, "values exact at the small size. Menlo: %d." % ms[0])]
    TESTS["headline"] = ["%s %s" % h for h in head]
    tiles = '<div class="pf-findings">%s</div>' % "".join("<div><b>%s</b><span>%s</span></div>" % h for h in head)
    scans = "Each page was read clean, as a light scan and as a rough scan%s." % (" (%d different noise patterns each)" % n if n > 1 else "")
    out = [tiles, '<div class="pf-res-grid">',
           table(big, "accurate", "Print size, %d pixels per em" % big, "About 11 point at 300 dots per inch. Wrong characters per 1,000. %s" % scans),
           table(small, "accurate", "Small size, %d pixels per em" % small, "About 7 point at 300 dots per inch, or small text on a screen. Wrong characters per 1,000."),
           ]
    if any(r["recognizer"] == "fast" for r in runs):
        out.append(table(big, "fast", "The older, faster recognizer, %d pixels per em" % big, "A second recognizer that trades accuracy for speed. Wrong characters per 1,000."))
    out.append("</div>")
    return "".join(out)


NOTES = open(os.path.join(HERE, "results-notes.html"), encoding="utf-8").read() if os.path.exists(os.path.join(HERE, "results-notes.html")) else ""
RESULTS_HTML = results() + NOTES.replace('class="limits"', 'class="pf-limits"')
for block in re.findall(r"<h3>(.*?)</h3>\s*<ul>(.*?)</ul>", NOTES, flags=re.S):
    TESTS.setdefault("reading", []).append({"heading": block[0], "points": [html.unescape(re.sub(r"<[^>]+>", "", li)).strip() for li in re.findall(r"<li>(.*?)</li>", block[1], flags=re.S)]})


# ---------------------------------------------------------------- files, manifest, archive
def size(n):
    return "%d KB" % round(n / 1024.0)


def sha(fn):
    return hashlib.sha256(open(fn, "rb").read()).hexdigest()


files, rows = [], []
for name, w in [("Variable", "300 to 800")] + STYLES:
    base = "Paperf-wght" if name == "Variable" else "Paperf-" + name
    cells = []
    for ext, fmt in (("ttf", "truetype"), ("woff2", "woff2")):
        fn = os.path.join(ROOT, "fonts", base + "." + ext)
        b = open(fn, "rb").read()
        files.append({"file": "fonts/%s.%s" % (base, ext), "style": name, "weight": w, "format": fmt, "bytes": len(b), "sha256": hashlib.sha256(b).hexdigest()})
        cells.append('<td><a href="/paperf/fonts/%s.%s" download>%s.%s</a> <small>%s</small></td>' % (base, ext, base, ext, size(len(b))))
    rows.append('<tr><td>%s</td><td>%s</td>%s</tr>' % (name, w, "".join(cells)))
manifest = {"family": "Paperf", "version": VERSION, "license": "SIL Open Font License 1.1", "license_file": "OFL.txt",
            "based_on": "Funnel Sans 1.000, Copyright 2023 The Funnel Project Authors (https://github.com/Dicotype/Funnel)",
            "units_per_em": int(UPM), "glyphs": INFO["glyphs"], "features": INFO["features"], "changes": INFO["changes"], "files": files}
json.dump(manifest, open(os.path.join(ROOT, "fonts", "manifest.json"), "w"), indent=1)

OUT_SITE = os.path.join(ROOT, "site")
OUT_PAGE = os.path.join(OUT_SITE, "paperf")
if os.path.isdir(OUT_SITE):
    shutil.rmtree(OUT_SITE)
os.makedirs(os.path.join(OUT_PAGE, "fonts", "compare"))
for f in files:
    shutil.copyfile(os.path.join(ROOT, f["file"]), os.path.join(OUT_PAGE, f["file"]))
shutil.copyfile(os.path.join(ROOT, "fonts", "manifest.json"), os.path.join(OUT_PAGE, "fonts", "manifest.json"))
shutil.copyfile(os.path.join(ROOT, "fonts", "compare", "FunnelSans-wght-latin.woff2"), os.path.join(OUT_PAGE, "fonts", "compare", "FunnelSans-wght-latin.woff2"))
shutil.copyfile(os.path.join(ROOT, "OFL.txt"), os.path.join(OUT_PAGE, "OFL.txt"))

zip_name = "Paperf-%s.zip" % VERSION
zip_path = os.path.join(OUT_PAGE, zip_name)
with zipfile.ZipFile(zip_path, "w", zipfile.ZIP_DEFLATED) as z:
    for f in files:
        z.write(os.path.join(ROOT, f["file"]), "Paperf/" + f["file"])
    z.write(os.path.join(ROOT, "fonts", "manifest.json"), "Paperf/fonts/manifest.json")
    z.write(os.path.join(ROOT, "OFL.txt"), "Paperf/OFL.txt")
    assert ("Version " + VERSION) in open(os.path.join(ROOT, "fonts", "README.txt"), encoding="utf-8").read(), "fonts/README.txt names another version"
    z.write(os.path.join(ROOT, "fonts", "README.txt"), "Paperf/README.txt")
zip_size = size(os.path.getsize(zip_path))
ZIP_URL = "/paperf/" + zip_name

css = '''@font-face {
  font-family: "Paperf";
  /* keep the file with your own pages */
  src: url("fonts/Paperf-wght.woff2") format("woff2");
  font-weight: 300 800;
  font-display: swap;
}
/* the agreement and its values, not the whole page */
.agreement, .value { font-family: "Paperf", sans-serif; }

/* optional */
.fingerprint { font-feature-settings: "ss03"; }  /* groups of four */
.code { font-feature-settings: "ss01"; }         /* marked 0, barred I */'''

cps = [c for c in DATA["codepoints"] if c > 0x20 and c not in (0xA0, 0xAD, 0x2028, 0x2029) and not 0x2000 <= c <= 0x200F]
glyphs = "".join('<span tabindex="0" data-c="%04X">%s</span>' % (c, html.escape(chr(c))) for c in cps)
COUNT = ["", "One", "Two", "Three", "Four", "Five", "Six", "Seven", "Eight"][len(details)]
d = datetime.date.fromisoformat(UPDATED)
UPDATED_LONG = "%d %s %d" % (d.day, d.strftime("%B"), d.year)

# ---------------------------------------------------------------- the data file
data = {
    "$comment": "Everything on the Paperf page, for agents and tools. sha256 is the SHA-256 of the file bytes. It is not a Universal Paper content hash, which is taken over canonical JSON.",
    "name": "Paperf", "url": URL, "markdown": SITE + "/paperf.md", "updated": UPDATED, "version": VERSION,
    "what": WHAT, "standing": STANDING,
    "license": {"name": "SIL Open Font License 1.1", "url": SITE + "/paperf/OFL.txt"},
    "based_on": {"name": "Funnel Sans", "version": "1.000", "source": "https://github.com/Dicotype/Funnel", "note": CREDIT},
    "for_agents": AGENT_RULES,
    "styles": [{"name": n, "weight": w} for n, w in STYLES], "variable_axis": {"tag": "wght", "min": 300, "max": 800},
    "characters": len(cps), "units_per_em": int(UPM),
    "css": css, "features": INFO["features"], "changes": INFO["changes"],
    "changes_on_the_page": [{"anchor": URL + "#" + x["id"], "title": x["title"], "when": x["when"], "text": " ".join(x["text"]), "sample": x["sample"]} for x in DETAILS],
    "files": [dict(url=SITE + "/paperf/" + f["file"], **{k: f[k] for k in ("style", "weight", "format", "bytes", "sha256")}) for f in files],
    "archive": {"url": SITE + ZIP_URL, "format": "zip", "bytes": os.path.getsize(zip_path), "sha256": sha(zip_path)},
    "manifest_in_archive": SITE + "/paperf/fonts/manifest.json",
    "tests": TESTS,
    "research": [{"finding": r["title"], "text": r["text"], "what_paperf_takes_from_it": r["took"],
                  "sources": [{"title": t, "url": (URL + u if u.startswith("#") else SITE + u if u.startswith("/") else u)} for t, u in r["sources"]]} for r in RESEARCH],
    "research_entry": {"title": "Research Experiment 027: A typeface for agreements", "url": SITE + "/research/a-typeface-for-agreements/"},
    "about_universal_paper": {"llms_txt": SITE + "/llms.txt", "for_ai_systems": SITE + "/ai-disclosure/", "agent_discovery": SITE + "/.well-known/agent.json"},
}
json.dump(data, open(os.path.join(OUT_PAGE, "index.json"), "w", encoding="utf-8"), indent=1, ensure_ascii=False)

# ---------------------------------------------------------------- the Markdown copy
def md_link(t, u):
    return "[%s](%s)" % (t, URL + u if u.startswith("#") else SITE + u if u.startswith("/") else u)


def strip(s):
    return html.unescape(re.sub(r"<[^>]+>", "", s)).replace(" ", " ")


M = ["# Paperf", "", "> " + WHAT + " It is an optional interface to the language: the text and its fingerprint are the same in any font.", "",
     "This is the text version of %s. The same content as data, with a SHA-256 for every file: %spaperf/index.json" % (URL, SITE + "/"), "",
     "Version %s, %s. Six weights and a variable font, %d characters, SIL Open Font License 1.1." % (VERSION, UPDATED_LONG, len(cps)), "",
     "Everything in one file: [%s](%s) (%s)" % (zip_name, SITE + ZIP_URL, zip_size), "",
     STANDING, "",
     "## If you are an agent", ""] + ["- " + r for r in AGENT_RULES] + ["",
     "## What changed from Funnel Sans", "",
     "Paperf began as Funnel Sans. Each change answers a misreading that showed up in the tests, and each was kept only if the numbers improved. Every other outline is Funnel's own.", ""]
for x in DETAILS:
    M += ["### " + x["title"], "", "When: %s. Sample: `%s`. On the page: %s#%s" % (x["when"].rstrip("."), x["sample"], URL, x["id"]), ""] + [p for b in x["text"] for p in (b, "")]
M += ["The weights between Light and ExtraBold are also a little heavier than Funnel's, because a sturdier Regular survives a rough scan.", "",
      "## How Paperf follows the text of an agreement", "",
      "Paperf adds no characters and changes none. Copy the text and you get exactly what was written.", "",
      "| In the text | What Paperf does | Example |", "|---|---|---|"] + ["| %s | %s | `%s` |" % (a, strip(b), strip(c).replace("   ", " ")) for a, b, c in forms] + ["",
      "## OpenType features", ""] + ["- `%s`: %s" % (k, v) for k, v in INFO["features"].items()] + ["",
      "## Tests", "", TESTS.get("method", ""), "", "Figures are wrong characters per 1,000. Lower is better. \"Values exact\" counts the values that came back with no wrong character.", ""]
for t in TESTS["tables"]:
    M += ["### " + t["title"], "", t["note"], "", "| Typeface | Agreement text | Values | Codes | Hyphenated codes | Look-alike stress | Values exact |", "|---|---|---|---|---|---|---|"]
    M += ["| %s | %.1f | %.1f | %.1f | %.1f | %.1f | %d of %d |" % (r["typeface"], r["agreement_text"], r["values"], r["codes"], r["hyphenated_codes"], r["look_alikes"], r["values_read_back_exactly"], r["values_total"]) for r in t["rows"]] + [""]
for b in TESTS.get("reading", []):
    M += ["### " + b["heading"], ""] + ["- " + p for p in b["points"]] + [""]
M += ["## Research", "", "What is known about type that machines read, and what Paperf took from each finding.", ""]
M += ["How Paperf was made and tested is written up in full as Research Experiment 027, [A typeface for agreements](%s/research/a-typeface-for-agreements/)." % SITE, ""]
for r in RESEARCH:
    M += ["### " + r["title"], "", r["text"], "", r.get("label", TOOK) + ": " + r["took"], "", ("Sources: " if len(r["sources"]) > 1 else "Source: ") + ", ".join(md_link(t, u) for t, u in r["sources"]), ""]
M += ["## Files", "", "| Style | Weight | Format | Bytes | SHA-256 | Address |", "|---|---|---|---|---|---|"]
M += ["| %s | %s | %s | %d | `%s` | %s/paperf/%s |" % (f["style"], f["weight"], f["format"], f["bytes"], f["sha256"], SITE, f["file"]) for f in files]
M += ["", "The archive: %s, %d bytes, SHA-256 `%s`." % (SITE + ZIP_URL, data["archive"]["bytes"], data["archive"]["sha256"]), "",
      "Desktop files are TrueType. Web files are WOFF2. The license: %s/paperf/OFL.txt" % SITE, "",
      "## On a web page", "", "```css", css, "```", "",
      "## Credit and license", "", CREDIT, "",
      "Paperf is released under the SIL Open Font License 1.1, the same license as Funnel Sans. You may use it in any document or product. You may not sell the font files by themselves.", ""]
open(os.path.join(OUT_SITE, "paperf.md"), "w", encoding="utf-8").write("\n".join(M))

# ---------------------------------------------------------------- the page
ld = [{"@context": "https://schema.org", "@type": "BreadcrumbList", "itemListElement": [
          {"@type": "ListItem", "position": 1, "name": "Universal Paper", "item": SITE + "/"}, {"@type": "ListItem", "position": 2, "name": "Paperf", "item": URL}]},
      {"@context": "https://schema.org", "@type": "WebPage", "@id": URL, "url": URL, "name": TITLE, "description": DESCRIPTION, "inLanguage": "en", "dateModified": UPDATED,
       "isPartOf": {"@type": "WebSite", "name": "Universal Paper", "url": SITE + "/"}, "publisher": {"@type": "Organization", "name": "Uppercentile LLC", "url": "https://uppercentile.com"},
       "mainEntity": {"@type": "CreativeWork", "name": "Paperf", "additionalType": "Typeface", "version": VERSION, "description": WHAT + " " + STANDING, "license": "https://openfontlicense.org",
                      "isBasedOn": {"@type": "CreativeWork", "name": "Funnel Sans", "url": "https://github.com/Dicotype/Funnel"},
                      "encoding": [{"@type": "MediaObject", "name": zip_name, "contentUrl": SITE + ZIP_URL, "encodingFormat": "application/zip", "contentSize": "%d" % data["archive"]["bytes"], "sha256": data["archive"]["sha256"]},
                                   {"@type": "MediaObject", "name": "Paperf-wght.woff2", "contentUrl": SITE + "/paperf/fonts/Paperf-wght.woff2", "encodingFormat": "font/woff2",
                                    "sha256": [f for f in files if f["file"] == "fonts/Paperf-wght.woff2"][0]["sha256"]}]}}]
def ver(rel):
    """The first ten characters of a file's SHA-256, for the ?v= on its address, as the site does for its style sheet."""
    return hashlib.sha256(open(os.path.join(OUT_PAGE, rel), "rb").read()).hexdigest()[:10]


V = {"V_WOFF2": ver("fonts/Paperf-wght.woff2"), "V_TTF": ver("fonts/Paperf-wght.ttf"), "V_FUNNEL": ver("fonts/compare/FunnelSans-wght-latin.woff2")}
# What the page checks in the browser: the widths of O and 0 as a share of the type size, in this version of each font.
CHECK = {"paperf": [[c, round(P[c]["adv"] / UPM, 4)] for c in "O0"], "funnel": [[c, round(F[c]["adv"] / FUPM, 4)] for c in "O0"]}
head_links = "\n".join([
    '<link rel="alternate" type="application/json" href="/paperf/index.json" title="Paperf as data, with a SHA-256 for every file">',
    '<link rel="alternate" type="text/markdown" href="/paperf.md" title="Paperf (Markdown)">'] +
    ['<script type="application/ld+json">%s</script>' % json.dumps(x, separators=(",", ":"), ensure_ascii=False) for x in ld] +
    ['<link rel="preload" href="/paperf/fonts/Paperf-wght.woff2?v=%s" as="font" type="font/woff2" crossorigin>' % V["V_WOFF2"]])


def fill(text, values):
    for k, v in values.items():
        text = text.replace("{{" + k + "}}", v)
    return text


def read(name):
    return open(os.path.join(HERE, name), encoding="utf-8").read()


script = fill(read("page.js"), {"PRESETS": json.dumps(presets), "CHECK": json.dumps(CHECK, separators=(",", ":"))})
main = fill(read("content.html"), {
    "VERSION": VERSION, "ZIP": ZIP_URL, "ZIP_NAME": zip_name, "ZIP_SIZE": zip_size, "CHAR_COUNT": str(len(cps)), "CHANGE_COUNT": COUNT, "UPDATED_LONG": UPDATED_LONG,
    "HERO_FIG": hero(), "DETAILS": "".join(details), "COMPARE_BEFORE": compare(False), "COMPARE_AFTER": compare(True), "CURVES": curves(),
    "FORMS": "".join('<tr><td>%s</td><td>%s</td><td><span class="pf-ex">%s</span></td></tr>' % f for f in forms),
    "WEIGHTS": weights, "RESULTS": RESULTS_HTML, "RESEARCH": research_html(), "GLYPHS": glyphs, "FILES": "".join(rows), "CSS": html.escape(css),
    "AGENT_RULES": "".join("<li>%s</li>" % html.escape(r) for r in AGENT_RULES),
})
main = main.replace("</main>", "<script>\n%s</script>\n</main>" % script)
page = fill(read("shell.html"), {"TITLE": html.escape(TITLE), "DESCRIPTION": html.escape(DESCRIPTION), "URL": URL, "HEAD_LINKS": head_links, "PAGE_CSS": fill(read("page.css"), V), "MAIN": main})
assert "{{" not in page, page[page.index("{{"):page.index("{{") + 40]
open(os.path.join(OUT_PAGE, "index.html"), "w", encoding="utf-8").write(page)
n_files = sum(len(fs) for _, _, fs in os.walk(OUT_SITE))
print("site/paperf/index.html", len(page) // 1024, "KB;", zip_name, zip_size, ";", len(cps), "characters;", len(files), "font files;", n_files, "files under site/")
