"""Reading tests for Paperf. macOS with the Xcode command line tools, Python 3, no packages.

    python3 -I test/run_tests.py [quick] [site] [fonts=<comma list of labels>] [merge] [out=<file>] [sizes=<pixels per em, comma list>] [add=<label|font file|weight>;...]

`site` adds Hedvig Letters Serif and Recursive, the other two fonts of the Universal Paper site.

`merge` keeps the earlier results of the fonts that are not run again.

Text is drawn from the font files by the system, roughened like a scan, and read back by the
system's two text recognizers. The same pages are set in Paperf, in Funnel Sans, and in fonts
that ship with macOS. Five kinds of page:

  agreement   the text the Universal Paper engine renders for two example agreements
  values      made-up fingerprints, keys, identifiers, amounts and times, in the forms the engine writes
  identifiers made-up codes of capitals and figures, weighted toward the ones that look alike (O 0, I 1, S 5, B 8)
  mixed       a stress page: made-up strings of capitals, small letters, figures and the bar, all look-alikes
  hyphenated  made-up codes written with hyphens, such as LOT-0042, weighted toward zero and the letters that look like figures

Each page is read clean, as a light scan and as a rough scan. The two roughened scans are made
three times each with different noise, because one noise pattern is not enough to rank fonts.
Scores: characters wrong (spaces ignored), and how many values came back exactly.
Results go to test/results.json.
"""
import json, os, random, re, subprocess, sys, tempfile

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
ARGS = dict(a.split("=", 1) if "=" in a else (a, "1") for a in sys.argv[1:])
QUICK = "quick" in ARGS
TOOL = os.environ.get("PAPERF_TOOL") or os.path.join(tempfile.gettempdir(), "paperftool")

FONTS = [  # label, font file or system font name, weight
    ("Paperf", os.path.join(ROOT, "fonts", "Paperf-wght.ttf"), "400"),
    ("Funnel Sans", os.path.join(ROOT, "source", "funnel", "FunnelSans-wght-latin.ttf"), "400"),
    ("Menlo", "Menlo-Regular", "-"), ("Courier", "Courier", "-"), ("Helvetica", "Helvetica", "-"),
    ("Arial", "ArialMT", "-"), ("Times New Roman", "TimesNewRomanPSMT", "-"), ("Verdana", "Verdana", "-"),
]
for extra in ARGS.get("add", "").split(";"):                      # add=Label|file|weight;...
    if extra:
        FONTS.insert(1, tuple(extra.split("|")))
if "site" in ARGS:                                                # the two other fonts of the Universal Paper site, as the site sets them
    FONTS += [("Hedvig Letters Serif", os.path.join(HERE, "site-fonts", "hedvig-brand-serif-variable-latin.woff2"), "-+opsz=12"),
              ("Recursive", os.path.join(HERE, "site-fonts", "recursive-interface-variable-latin.woff2"), "400+MONO=1")]
ALL_FONTS = list(FONTS)
if "fonts" in ARGS:
    FONTS = [f for f in FONTS if f[0] in ARGS["fonts"].split(",")]

SCANS = [("clean", 0, 0), ("light scan", 1, 20), ("rough scan", 2, 40)]   # name, blur in pixels, noise
SEEDS = [7] if QUICK else [7, 8, 9]                               # each roughened scan is made with this many noise patterns
SHOTS = [(i, b, s, seed) for i, (_, b, s) in enumerate(SCANS) for seed in (SEEDS if s else SEEDS[:1])]
SIZES = [44] if QUICK else [44, 28]                               # pixels per em: about 11 point at 300 dots per inch, and a small screen size
if "sizes" in ARGS:                                               # sizes=16,32 for other sizes, such as screen text
    SIZES = [int(x) for x in ARGS["sizes"].split(",")]
LEVELS = ["accurate"] if QUICK else ["accurate", "fast"]


def wrap(text, width=78):
    out = []
    for para in text.split("\n"):
        line = ""
        for word in para.split(" "):
            if line and len(line) + 1 + len(word) > width:
                out.append(line)
                line = word
            else:
                line = (line + " " + word) if line else word
        out.append(line)
    return [l for l in out if l.strip()]


VALUE = re.compile(r"sha256:[0-9a-f]{64}|ed25519:[0-9a-f]{64}|\b(?:GLN|GTIN|HIN) [0-9A-Z]{6,14}\b|USD [0-9][0-9,]*\.[0-9]{2}|[0-9]{4}-[0-9]{2}-[0-9]{2}T[0-9:]{8}Z|[0-9]{1,2} [A-Z][a-z]+ 20[0-9]{2}, [0-9]{2}:[0-9]{2} UTC|UP:[A-Za-z-]+|[0-9.]+%")


def pages():
    rnd = random.Random(2026)
    out = []
    agreement = []
    for f in ("master-agreement.txt", "participation.txt"):
        agreement += wrap(open(os.path.join(HERE, "corpus", f), encoding="utf-8").read())
    per = 24
    chunks = [agreement[i:i + per] for i in range(0, len(agreement), per)]
    for i, c in enumerate(chunks[:2] if QUICK else chunks):
        out.append(("agreement", "agreement-%d" % (i + 1), c))
    upper = "O0I1S5B8Z2G6DQ" * 3 + "ABCEFHJKLMNPRTUVWXY34579"
    lines = []
    for _ in range(24):
        toks = []
        while len(toks) < 7:
            t = "".join(rnd.choice(upper) for _ in range(rnd.randint(6, 9)))
            if any(c.isdigit() for c in t) and any(c.isalpha() for c in t):
                toks.append(t)
        lines.append(" ".join(toks))
    out.append(("identifiers", "identifiers", lines))
    alike = "O0oIl1|5S8B2Z6bG9gqDQCcrnmvwuUVWAa4EeFf7Tt3"
    lines = []
    for _ in range(24):
        lines.append(" ".join("".join(rnd.choice(alike) for _ in range(rnd.randint(6, 9))) for _ in range(7)))
    out.append(("mixed", "mixed", lines))
    hexd = "0123456789abcdef"
    lines = []
    for i in range(21):
        k = i % 7
        if k == 0: lines.append("Agreement hash: sha256:" + "".join(rnd.choice(hexd) for _ in range(64)))
        elif k == 1: lines.append("key ed25519:" + "".join(rnd.choice(hexd) for _ in range(64)))
        elif k == 2: lines.append("GLN %013d; GTIN %014d; HIN HYP%06d" % (rnd.randrange(10 ** 5) * 10 ** rnd.randint(0, 8), rnd.randrange(10 ** 6) * 10 ** rnd.randint(0, 8), rnd.randrange(10 ** 6)))
        elif k == 3: lines.append("A: USD %d.%02d; B: USD %d.%02d; C: USD %s.%02d; fee %d.%d%%" % (rnd.randrange(1000), rnd.randrange(100), rnd.randrange(100), rnd.randrange(100), format(rnd.randrange(10 ** 7), ","), rnd.randrange(100), rnd.randrange(10), rnd.randrange(10)))
        elif k == 4: lines.append("from %04d-%02d-%02dT%02d:%02d:%02dZ until %04d-%02d-%02dT%02d:%02d:%02dZ" % (2027, rnd.randint(1, 12), rnd.randint(1, 28), rnd.randrange(24), rnd.randrange(60), rnd.randrange(60), 2028, rnd.randint(1, 12), rnd.randint(1, 28), rnd.randrange(24), rnd.randrange(60), rnd.randrange(60)))
        elif k == 5: lines.append("in force from %d January 2027, %02d:%02d UTC until %d October 2028, 00:00 UTC" % (rnd.randint(1, 31), rnd.randrange(24), rnd.randrange(60), rnd.randint(1, 31)))
        else: lines.append("signature over sha256:" + "".join(rnd.choice(hexd) for _ in range(64)))
    out.append(("values", "values", lines))
    # Added last, so the pages above stay exactly as they were in earlier runs.
    letters, digits = "OISBDQZG" * 2 + "ACEFHJKLMNPRTUVWXY", "0" * 6 + "0123456789"
    def some(pool, n): return "".join(rnd.choice(pool) for _ in range(n))
    lines = []
    for _ in range(24):
        toks = []
        for _ in range(5):
            k = rnd.randrange(4)
            if k == 0: toks.append(some(letters, 3) + "-" + some(digits, 4))
            elif k == 1: toks.append(some(letters, 2) + "-" + some(digits, 4) + "-" + some(digits, 2))
            elif k == 2: toks.append(some(digits, 4) + "-" + some(letters, 2))
            else: toks.append(some(letters, 1) + some(digits, 1) + "-" + some(digits, 4))
        lines.append(" ".join(toks))
    out.append(("hyphenated", "hyphenated", lines))
    return out


def squeeze(s):
    return "".join(s.split())


def distance(a, b, band=80):
    """Edit distance, looking only near the diagonal."""
    if abs(len(a) - len(b)) > band:
        band = abs(len(a) - len(b)) + 20
    big = 10 ** 9
    prev = {j: j for j in range(0, band + 1)}
    for i in range(1, len(a) + 1):
        cur = {}
        for j in range(max(0, i - band), min(len(b), i + band) + 1):
            if j == 0:
                cur[j] = i
                continue
            cur[j] = min(prev.get(j, big) + 1, cur.get(j - 1, big) + 1, prev.get(j - 1, big) + (a[i - 1] != b[j - 1]))
        prev = cur
    return prev[len(b)]


def read_order(obs, height, step, em):
    """Vision returns pieces of lines. Put them in reading order.
    Line i is drawn with its baseline at 40 + i * step + 0.9 * em pixels from the top, so the middle of its
    letters sits about 0.3 em higher. Each piece goes to the line whose middle is nearest."""
    rows = {}
    for y, x, text in obs:
        rows.setdefault(round(((1 - y) * height - 40 - 0.6 * em) / step), []).append((x, text))
    return " ".join(t for k in sorted(rows) for _, t in sorted(rows[k]))


def main():
    if not os.path.exists(TOOL):
        subprocess.run(["swiftc", "-O", os.path.join(ROOT, "tools", "paperftool.swift"), "-o", TOOL], check=True, stderr=subprocess.DEVNULL)
    pg = pages()
    jobs, meta = [], {}
    for label, spec, wght in FONTS:
        for em in SIZES:
            for kind, name, lines in pg:
                jid = "%s|%d|%s" % (label, em, name)
                step = round(em * 1.5)
                meta[jid] = (label, em, kind, lines, step)
                jobs.append({"id": jid, "font": spec, "wght": wght, "em": float(em), "step": float(step), "lines": lines, "scans": [[b, s, seed] for _, b, s, seed in SHOTS], "levels": LEVELS})
    jf = os.path.join(tempfile.gettempdir(), "paperf-jobs.json")
    json.dump(jobs, open(jf, "w"))
    res = json.loads(subprocess.run([TOOL, "batch", jf], check=True, capture_output=True).stdout)
    table = {}
    for r in res:
        label, em, kind, lines, step = meta[r["id"]]
        want = squeeze("".join(lines))
        got = squeeze(read_order(r["lines"], r["height"], step, em))
        values = [squeeze(v) for l in lines for v in VALUE.findall(l)]
        key = (label, em, SCANS[SHOTS[r["scan"]][0]][0], r["level"], kind)
        t = table.setdefault(key, {"characters": 0, "wrong": 0, "values": 0, "values_exact": 0})
        t["characters"] += len(want)
        t["wrong"] += distance(want, got)
        t["values"] += len(values)
        t["values_exact"] += sum(1 for v in values if v in got)
    runs = [dict(font=k[0], em_px=k[1], scan=k[2], recognizer=k[3], page=k[4], **v) for k, v in table.items()]
    target = ARGS.get("out", os.path.join(HERE, "results.json"))
    names = [f[0] for f in ALL_FONTS]
    if "merge" in ARGS and os.path.exists(target):
        again = {f[0] for f in FONTS}
        runs = [r for r in json.load(open(target))["runs"] if r["font"] not in again] + runs
        runs.sort(key=lambda r: names.index(r["font"]))
    out = {"fonts": [n for n in names if any(r["font"] == n for r in runs)], "seeds": len(SEEDS), "pages": {name: lines for _, name, lines in pg}, "scans": {n: {"blur_px": b, "noise": s} for n, b, s in SCANS}, "runs": runs}
    json.dump(out, open(target, "w"), ensure_ascii=False, indent=1)
    # a short table: wrong characters summed over the three scans, per font, size and recognizer
    kinds = ["agreement", "values", "identifiers", "mixed", "hyphenated"]
    for level in LEVELS:
        for em in SIZES:
            print("\n%s recognizer, %d px: characters wrong, clean + light x%d + rough x%d (values exact / values)" % (level, em, len(SEEDS), len(SEEDS)))
            for label in out["fonts"]:
                cells = []
                for kind in kinds:
                    rs = [r for r in runs if (r["font"], r["em_px"], r["recognizer"], r["page"]) == (label, em, level, kind)]
                    cells.append("%s %4d (%3d/%3d)" % (kind, sum(r["wrong"] for r in rs), sum(r["values_exact"] for r in rs), sum(r["values"] for r in rs)))
                print("  %-18s %s" % (label, "   ".join(cells)))


if __name__ == "__main__":
    main()
