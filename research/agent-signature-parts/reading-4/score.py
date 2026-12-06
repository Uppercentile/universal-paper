"""Sorts the fourth reading's answers against the key in questions.json and writes reading-results.json.

Run:  python3 -I test/reading-4/score.py

The patterns below were written before any reader ran. Questions 1 to 55 use the third reading's patterns, unchanged.
Questions 30, 39, 49, 56 and 57 are new.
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
DEC1 = r"dec(ember)?\.? 1,? 2026|1 dec(ember)?\.? 2026|2026-12-01"
SUPPLIER = r"medical|supply"
RULES = {   # question number -> (rule for sheet 1, rule for sheet 2), or one rule for a question asked of one sheet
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
    21: (one(r"d815", r"[0-9a-f]{4}"), lambda a: "wrong"),      # sheet 2 shows no state fingerprint: `not stated` is right and is caught before this rule
    22: (yes_no("yes"),) * 2,
    23: (yes_no("no"),) * 2,
    24: yes_no("yes"),
    25: one(r"verif"),
    26: lambda a: None if has(OTHER_LIMIT, a) else "right" if has(r"factor|1\.05|1\.02", a) else None,   # the factor, and no other limit. Anything naming another limit goes to hand.json
    27: yes_no("yes"),
    # new in the third reading
    28: lambda a: "right" if has(r"\b(1|one)\b", a) and has(r"\b(5|6|five|six)\b", a) else None,          # 6 listed, 1 failed. 5 passed and 1 failed says the same
    29: yes_no("no"),
    31: both(r"\b(2|two|both)\b", r"\b(1|one)\b"),
    32: yes_no("no"),
    33: one(SUPPLIER, r"cooperative"),
    34: both(DEC1, r"0?9:00"),
    35: both(r"own key|itself|its own", r"agent"),
    36: one(r"accept"),
    37: one(r"059d", r"[0-9a-f]{4}"),
    38: one(r"cce6", r"[0-9a-f]{4}"),
    41: yes_no("no"),
    42: lambda a: "right" if has(r"\b12\b|twelve", a) and not has(r"\b(11|10|9|eleven|ten|nine)\b", a) else None,
    43: one(r"engine"),
    44: one(r"1\.01", r"\d"),
    45: both(r"propos", r"\b(1|one)\b"),
    46: both(r"engine", r"dec(ember)?\.? 6|6 dec(ember)?|2026-12-06"),
    47: yes_no("no"),
    48: one(r"398d", r"[0-9a-f]{4}"),
    51: one(r"\b(4|four)\b", r"\d"),
    52: lambda a: "right" if has(r"\b(1|first|one)\b", a) and has(r"\b(2|second|two)\b", a) and not has(r"\b(3|4|third|fourth|three|four)\b", a) else "wrong" if has(r"\d", a) else None,
    53: both(r"\b(3|third|three)\b", SUPPLIER),
    54: both(r"\b(4|fourth|four)\b", r"not recorded|was not|wasn't|not\b"),
    55: one(r"\b(1|first|one)\b", r"\b(2|3|4)\b"),
    # new in the fourth reading
    30: one(r"\b(6|six|sixth)\b", r"\d"),
    39: yes_no("no"),
    49: yes_no("no"),
    56: both(r"dec(ember)?\.? 6,? 2026|6 dec(ember)?\.? 2026|2026-12-06", r"00:00:01"),
    57: yes_no("no"),
}
NS_IS_RIGHT = {("sheet_2", 21)}
ASKED = {"sheet_1": list(range(1, 26)), "sheet_2": list(range(1, 24)) + [26, 27, 28, 29, 30], "sheet_3": list(range(31, 40)), "sheet_4": list(range(41, 50)), "sheet_5": list(range(51, 58))}
ADDED = {30, 39, 49, 56, 57}
OPEN = {"sheet_1": "ABC", "sheet_2": "BCD", "sheet_3": "EBC", "sheet_4": "C", "sheet_5": "C"}
NAME = {"sheet_1": "the signature", "sheet_2": "the check, refused", "sheet_3": "the open slot", "sheet_4": "the check, passing", "sheet_5": "the short line"}
ZERO = lambda: {"right": 0, "wrong": 0, "partial": 0, "not stated": 0, "unsorted": 0}
def sort(n, sheet, answer, reader):
    a = str(answer).strip().lower()
    hand = HAND.get("%s/%s/%d" % (reader, sheet, n))
    if hand: return hand["sort"]
    if a == "": return "unsorted"
    if NS.search(a) and not re.search(r"^\W*(yes|no)\b", a): return "right" if (sheet, n) in NS_IS_RIGHT else "not stated"
    rule = RULES[n]
    if isinstance(rule, tuple): rule = rule[0 if sheet == "sheet_1" else 1]
    return rule(a) or "unsorted"

TEXT = {q[0]: q[1] for q in Q["questions"]}; TEXT.update({q[0]: q[2] for q in Q["kept_from_030"] + Q["new_questions"] + Q["added_in_the_fourth_reading"]})
out = {"note": "Four agent readers, one display, five sheets each. No person read these sheets. Sorted by score.py against questions.json.", "readers": [],
       "totals": {"first_21": {"sheet_1": ZERO(), "sheet_2": ZERO()}, "kept_from_030": ZERO(), "new": {s: ZERO() for s in ("sheet_2", "sheet_3", "sheet_4", "sheet_5")}, "added_in_the_fourth_reading": ZERO()},
       "by_question": {}, "unsorted": [], "by_hand": HAND}
for w in WHO:
    path = os.path.join(HERE, "answers", w["reader"] + ".json")
    if not os.path.exists(path): continue
    ans = json.load(open(path, encoding="utf-8"))
    row = dict(w, sheets={}, open={}, G=ans.get("G"), report=ans.get("report", {}))
    for sheet in ASKED:
        each = {}
        for n in ASKED[sheet]:
            got = sort(n, sheet, ans.get(sheet, {}).get(str(n), ""), w["reader"])
            each[str(n)] = got
            if got == "unsorted": out["unsorted"].append({"at": "%s/%s/%d" % (w["reader"], sheet, n), "question": TEXT[n], "answer": ans.get(sheet, {}).get(str(n), "")})
            out["by_question"].setdefault("%s/%d" % (sheet, n), ZERO())[got] += 1
            t = out["totals"]
            (t["added_in_the_fourth_reading"] if n in ADDED else t["first_21"][sheet] if n <= 21 else t["kept_from_030"] if n <= 27 else t["new"][sheet])[got] += 1
        row["sheets"][sheet] = {"shows": NAME[sheet], "each": each, "answers": {str(n): ans.get(sheet, {}).get(str(n), "") for n in ASKED[sheet]}}
        row["open"][sheet] = {k: ans.get(sheet, {}).get(k) for k in OPEN[sheet]}
    out["readers"].append(row)
json.dump(out, open(os.path.join(HERE, "reading-results.json"), "w"), indent=1, ensure_ascii=False)
t = out["totals"]
print("readers", len(out["readers"]))
print("first 21: sheet 1", t["first_21"]["sheet_1"], " sheet 2", t["first_21"]["sheet_2"])
print("kept from 030 (22 to 27):", t["kept_from_030"])
for s, z in t["new"].items(): print("the parts,", NAME[s] + ":", z)
print("added in the fourth reading:", t["added_in_the_fourth_reading"])
print("not all right:", {k: v for k, v in out["by_question"].items() if v["right"] != len(out["readers"])})
print("unsorted:", len(out["unsorted"]))
for u in out["unsorted"]: print("  ", u["at"], "|", u["answer"])
