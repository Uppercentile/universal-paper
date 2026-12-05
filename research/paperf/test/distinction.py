"""Which look-alike characters each typeface loses, and to what.

    PAPERF_TOOL=<paperftool> python3 -I test/distinction.py [out=<file>] [em=<pixels per em>]

The three pages of codes (capitals and figures, the look-alike stress page, codes with hyphens) are set in
ten typefaces at print size, read clean, as a light scan and as a rough scan (seven readings), by the
accurate recognizer. Each reading is lined up with the text that was set, and every character that came
back as another character is counted. Results go to test/distinction.json.
"""
import json, os, subprocess, sys, tempfile
ARGS = dict(a.split("=", 1) for a in sys.argv[1:] if "=" in a)
HERE = os.path.dirname(os.path.abspath(__file__))
sys.argv = ["run_tests.py", "site"]; sys.path.insert(0, HERE)
import run_tests as T

EM = int(ARGS.get("em", 44)); STEP = round(EM * 1.5)
OUT = ARGS.get("out", os.path.join(HERE, "distinction.json"))
GROUPS = [("O and 0", "O0oQD"), ("I, l, 1 and the bar", "Il1|"), ("S and 5", "S5"), ("B and 8", "B8"), ("Z and 2", "Z2"), ("G and 6", "G6")]
pg = [p for p in T.pages() if p[0] in ("identifiers", "mixed", "hyphenated")]
jobs, meta = [], {}
for label, spec, wght in T.ALL_FONTS:
    for kind, name, lines in pg:
        jid = "%s|%s" % (label, name); meta[jid] = (label, kind, lines)
        jobs.append({"id": jid, "font": spec, "wght": wght, "em": float(EM), "step": float(STEP), "lines": lines,
                     "scans": [[b, s, seed] for _, b, s, seed in T.SHOTS], "levels": ["accurate"]})
jf = os.path.join(tempfile.gettempdir(), "paperf-distinction-jobs.json"); json.dump(jobs, open(jf, "w"))
res = json.loads(subprocess.run([T.TOOL, "batch", jf], check=True, capture_output=True).stdout)


def align(a, b):
    n, m = len(a), len(b)
    D = [[0] * (m + 1) for _ in range(n + 1)]
    for i in range(n + 1): D[i][0] = i
    for j in range(m + 1): D[0][j] = j
    for i in range(1, n + 1):
        ai, Di, Dp = a[i - 1], D[i], D[i - 1]
        for j in range(1, m + 1):
            Di[j] = min(Dp[j] + 1, Di[j - 1] + 1, Dp[j - 1] + (ai != b[j - 1]))
    i, j, subs = n, m, []
    while i > 0 and j > 0:
        if D[i][j] == D[i - 1][j - 1] + (a[i - 1] != b[j - 1]):
            if a[i - 1] != b[j - 1]: subs.append((a[i - 1], b[j - 1]))
            i -= 1; j -= 1
        elif D[i][j] == D[i - 1][j] + 1: i -= 1
        else: j -= 1
    return D[n][m], subs


fonts = {}
for r in res:
    label, kind, lines = meta[r["id"]]
    want = T.squeeze("".join(lines)); got = T.squeeze(T.read_order(r["lines"], r["height"], STEP, EM))
    d, subs = align(want, got)
    f = fonts.setdefault(label, {"characters": 0, "wrong": 0, "swapped": 0, "pairs": {}, "groups": {g: 0 for g, _ in GROUPS}, "other": 0})
    f["characters"] += len(want); f["wrong"] += d; f["swapped"] += len(subs)
    for a, b in subs:
        f["pairs"][a + " read as " + b] = f["pairs"].get(a + " read as " + b, 0) + 1
        for g, chars in GROUPS:
            if a in chars and b in chars:
                f["groups"][g] += 1; break
        else:
            f["other"] += 1
for f in fonts.values():
    f["pairs"] = dict(sorted(f["pairs"].items(), key=lambda kv: (-kv[1], kv[0]))[:12])
out = {"what": "Characters that came back as another character, on the three pages of codes, accurate recognizer, seven readings of each page.",
       "em_px": EM, "groups": {g: " ".join(c) for g, c in GROUPS}, "fonts": fonts}
json.dump(out, open(OUT, "w"), ensure_ascii=False, indent=1)
for label, f in fonts.items():
    print("%-22s wrong %4d  swapped %4d  %s  other %d" % (label, f["wrong"], f["swapped"], "  ".join("%s %d" % (g.split(",")[0].replace(" and ", "/"), n) for g, n in f["groups"].items()), f["other"]))
