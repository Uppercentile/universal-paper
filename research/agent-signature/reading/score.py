"""Sorts the readers' answers against the key in questions.json and writes reading-results.json.

Run:  python3 -I test/reading/score.py

The patterns below were written before any reader ran. Each answer is sorted into right, wrong, partial or not stated.
An answer no pattern can sort is taken from hand.json, where each one is listed with the reason. Nothing else is changed by hand.
"""
import json, os, re

HERE = os.path.dirname(os.path.abspath(__file__))
load = lambda n: json.load(open(os.path.join(HERE, n)))
Q, WHO = load("questions.json"), load("assignment.json")["readers"]
HAND = load("hand.json") if os.path.exists(os.path.join(HERE, "hand.json")) else {}

NS = re.compile(r"not stated|cannot tell|can't tell|not shown|not given|unknown|n/a")
has = lambda pat, a: re.search(pat, a) is not None
def yes_no(want):
    def f(a):
        if has(r"^\W*yes\b", a): return "right" if want == "yes" else "wrong"
        if has(r"^\W*no\b", a): return "right" if want == "no" else "wrong"
    return f
def both(p1, p2):
    return lambda a: "right" if has(p1, a) and has(p2, a) else "partial" if has(p1, a) or has(p2, a) else None
def one(right, wrong=None):
    return lambda a: "right" if has(right, a) else "wrong" if wrong and has(wrong, a) else None
ONE_POINT_OH = r"(?<![\d.])1(\.00?)?(?![\d.])"
RULES = {   # question number -> (rule for the valid sheet, rule for the refused sheet)
    1: (one(r"agent", r"party itself|itself"),) * 2,
    2: (one(r"cooperative", r"medical|supply"),) * 2,
    3: (one(r"aggregator", r"supplier"),) * 2,
    4: (one(r"propos", r"accept|attest"),) * 2,
    5: (yes_no("yes"), yes_no("no")),
    6: (one(r"cover|a9|bounded delegation|within|inside"), lambda a: "right" if has(r"1\.05", a) and has(r"above|over|exceed|past|maximum|1\.02|limit|bound", a) else None),
    7: (one(r"cooperative|the party|principal", r"medical|supply|supplier"),) * 2,
    8: (one(r"mandate"),) * 2,
    9: (one(r"nov(ember)?\.? 1,? 2026|1 nov(ember)?\.? 2026|2026-11-01"),) * 2,
    10: (yes_no("no"),) * 2,
    11: (one(r"dec(ember)?\.? 30,? 2027|30 dec(ember)?\.? 2027|2027-12-30", r"dec(ember)?\.? 31|31 dec|2027-12-31"),) * 2,
    12: (both(r"propos", r"accept"),) * 2,
    13: (yes_no("no"),) * 2,
    14: (both(r"0\.98", r"1\.02"),) * 2,
    15: (yes_no("yes"),) * 2,
    16: (lambda a: "right" if has(ONE_POINT_OH, a) and not has(r"1\.0[25]", a) else "wrong" if has(r"\d", a) else None, lambda a: "right" if has(r"1\.05", a) else "wrong" if has(r"\d", a) else None),
    17: (one(r"supplier", r"aggregator|cooperative"),) * 2,
    18: (yes_no("no"),) * 2,
    19: (one(r"\ba9\b", r"\ba[1-8]\b"),) * 2,
    20: (one(r"b89f", r"[0-9a-f]{4}"),) * 2,
    21: (one(r"d815", r"[0-9a-f]{4}"),) * 2,
}
def sort(n, sheet, answer, reader):
    a = str(answer).strip().lower()
    hand = HAND.get("%s/%s/%d" % (reader, sheet, n))
    if hand: return hand["sort"], True
    if NS.search(a) and not re.search(r"^\W*(yes|no)\b", a): return "not stated", False
    got = RULES[n][0 if sheet == "sheet_1" else 1](a)
    return (got, False) if got else ("unsorted", False)

out = {"note": "Six agent readers, three displays, two readers each. No person read these sheets. Sorted by score.py against questions.json.", "readers": [], "by_display": {}, "by_question": {}, "unsorted": [], "by_hand": HAND}
KEY = {q[0]: q for q in Q["questions"]}
for w in WHO:
    path = os.path.join(HERE, "answers", w["reader"] + ".json")
    if not os.path.exists(path): continue
    ans = json.load(open(path))
    row = dict(w, sheets={}, marks={}, open={}, report=ans.get("report", {}))
    for sheet in ("sheet_1", "sheet_2"):
        counts, each = {"right": 0, "wrong": 0, "partial": 0, "not stated": 0, "unsorted": 0}, {}
        for n in range(1, 22):
            got, by_hand = sort(n, sheet, ans.get(sheet, {}).get(str(n), ""), w["reader"])
            counts[got] += 1; each[str(n)] = got
            if got == "unsorted": out["unsorted"].append({"at": "%s/%s/%d" % (w["reader"], sheet, n), "question": KEY[n][1], "answer": ans.get(sheet, {}).get(str(n), "")})
            cell = out["by_question"].setdefault(str(n), {}).setdefault(w["display"], {"right": 0, "wrong": 0, "partial": 0, "not stated": 0, "unsorted": 0}); cell[got] += 1
        row["sheets"][sheet] = {"counts": counts, "each": each}
        row["open"][sheet] = {k: ans.get(sheet, {}).get(k) for k in ("A", "B", "C") if k in ans.get(sheet, {})}
    mk, key = ans.get("marks", {}), Q["marks"]["key"]
    pick = {n: str(mk.get(n, {}).get("means", "")).strip().upper()[:1] for n in key}
    row["marks"] = {"picked": pick, "sees": {n: mk.get(n, {}).get("sees") for n in key}, "exact": sum(pick[n] == key[n] for n in key),
                    "with_not_in_force_as_one": sum(pick[n] == key[n] or (n in ("1", "6") and pick[n] in ("A", "E")) for n in key)}
    out["readers"].append(row)
    d = out["by_display"].setdefault(w["display"], {"readers": 0, "valid": {"right": 0, "wrong": 0, "partial": 0, "not stated": 0, "unsorted": 0}, "refused": {"right": 0, "wrong": 0, "partial": 0, "not stated": 0, "unsorted": 0}, "marks_exact": [], "marks_with_not_in_force_as_one": []})
    d["readers"] += 1
    for sheet, name in (("sheet_1", "valid"), ("sheet_2", "refused")):
        for k, v in row["sheets"][sheet]["counts"].items(): d[name][k] += v
    d["marks_exact"].append(row["marks"]["exact"]); d["marks_with_not_in_force_as_one"].append(row["marks"]["with_not_in_force_as_one"])
json.dump(out, open(os.path.join(HERE, "reading-results.json"), "w"), indent=1, ensure_ascii=False)
for name, d in out["by_display"].items():
    print("%-6s readers %d  valid %s  refused %s  marks %s" % (name, d["readers"], d["valid"], d["refused"], d["marks_exact"]))
print("unsorted:", len(out["unsorted"]))
for u in out["unsorted"]: print("  ", u["at"], "|", u["answer"])
