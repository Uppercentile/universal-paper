"""Sorts the second reading's answers against the key in questions.json and writes reading-results.json.

Run:  python3 -I test/reading/score.py

The patterns below were written before any reader ran. Questions 1 to 21 use the first reading's patterns, unchanged.
Each answer is sorted into right, wrong, partial or not stated. An answer no pattern can sort is taken from hand.json,
where each one is listed with the reason. Nothing else is changed by hand.
"""
import json, os, re

HERE = os.path.dirname(os.path.abspath(__file__))
load = lambda n: json.load(open(os.path.join(HERE, n), encoding="utf-8"))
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
OTHER_LIMIT = r"time|date|period|span|in force|expir|role|kind|supplier|item|rounding|term"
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
    # new in the second reading
    22: (yes_no("yes"),) * 2,                                   # exactly 0.98 is allowed
    23: (yes_no("no"),) * 2,                                    # not in force at the instant it ends
    24: (yes_no("yes"), None),                                  # the second signature was checked
    25: (one(r"verif"), None),                                  # the signature verifies over the event's hash
    26: (None, lambda a: None if has(OTHER_LIMIT, a) else "right" if has(r"factor|1\.05|1\.02", a) else None),   # the factor, and no other limit. Anything naming another limit goes to hand.json
    27: (None, yes_no("yes")),                                  # the time was inside the span
}
ASKED = {"sheet_1": list(range(1, 24)) + [24, 25], "sheet_2": list(range(1, 24)) + [26, 27]}
ZERO = lambda: {"right": 0, "wrong": 0, "partial": 0, "not stated": 0, "unsorted": 0}
def sort(n, sheet, answer, reader):
    a = str(answer).strip().lower()
    hand = HAND.get("%s/%s/%d" % (reader, sheet, n))
    if hand: return hand["sort"]
    if a == "": return "unsorted"
    if NS.search(a) and not re.search(r"^\W*(yes|no)\b", a): return "not stated"
    return RULES[n][0 if sheet == "sheet_1" else 1](a) or "unsorted"

out = {"note": "Four agent readers, two displays, two readers each. No person read these sheets. Sorted by score.py against questions.json.", "readers": [], "by_display": {}, "by_question": {}, "unsorted": [], "by_hand": HAND}
TEXT = {q[0]: q[1] for q in Q["questions"]}; TEXT.update({q[0]: q[2] for q in Q["new_questions"]})
for w in WHO:
    path = os.path.join(HERE, "answers", w["reader"] + ".json")
    if not os.path.exists(path): continue
    ans = json.load(open(path, encoding="utf-8"))
    row = dict(w, sheets={}, open={}, report=ans.get("report", {}))
    d = out["by_display"].setdefault(w["display"], {"readers": 0, "first_21": {"valid": ZERO(), "refused": ZERO()}, "new": ZERO()})
    d["readers"] += 1
    for sheet, name in (("sheet_1", "valid"), ("sheet_2", "refused")):
        each = {}
        for n in ASKED[sheet]:
            got = sort(n, sheet, ans.get(sheet, {}).get(str(n), ""), w["reader"])
            each[str(n)] = got
            if got == "unsorted": out["unsorted"].append({"at": "%s/%s/%d" % (w["reader"], sheet, n), "question": TEXT[n], "answer": ans.get(sheet, {}).get(str(n), "")})
            out["by_question"].setdefault(str(n), {}).setdefault(w["display"], ZERO())[got] += 1
            (d["first_21"][name] if n <= 21 else d["new"])[got] += 1
        row["sheets"][sheet] = {"each": each, "answers": {str(n): ans.get(sheet, {}).get(str(n), "") for n in ASKED[sheet]}}
        row["open"][sheet] = {k: ans.get(sheet, {}).get(k) for k in ("A", "B", "C", "D") if k in ans.get(sheet, {})}
    out["readers"].append(row)
json.dump(out, open(os.path.join(HERE, "reading-results.json"), "w"), indent=1, ensure_ascii=False)
for name, d in out["by_display"].items():
    print("%-6s readers %d  first 21: valid %s  refused %s  new: %s" % (name, d["readers"], d["first_21"]["valid"], d["first_21"]["refused"], d["new"]))
for n in ("10", "15", "22", "23", "24", "25", "26", "27"):
    print("  q%s" % n, out["by_question"].get(n))
print("unsorted:", len(out["unsorted"]))
for u in out["unsorted"]: print("  ", u["at"], "|", u["answer"])
