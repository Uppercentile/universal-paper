"""Sets the four readings side by side and writes across-readings.json.

Run:  python3 -I test/across.py

Only readers of this design are counted: the two who read it in Note 029, the two who read the changed display in
Experiment 030, and the four of each reading here. Every number is counted from a saved result file, none is typed in.
The Note 029 numbers need ../../research-note-029/ beside this folder. If it is not there, the saved copy is kept.
"""
import json, os
HERE = os.path.dirname(os.path.abspath(__file__))
load = lambda *p: json.load(open(os.path.join(HERE, *p), encoding="utf-8"))
frac = lambda a, b: {"right": a, "asked": b}

def here(folder, design, date):
    rd, oc = load(folder, "reading-results.json"), load(folder, "open-coding.json")
    bq, n = rd["by_question"], len(rd["readers"])
    cnt = lambda sheet, qs, k="right": sum(bq["%s/%d" % (sheet, q)][k] for q in qs)
    t = rd["totals"]
    parts = t["new"]
    out = {"design": design, "date": date, "readers": n, "models": sorted(r["model"] for r in rd["readers"]),
           "first_21_signature": frac(t["first_21"]["sheet_1"]["right"], 21 * n), "first_21_refused": frac(t["first_21"]["sheet_2"]["right"], 21 * n),
           "rank": oc["rank"]["count"], "bracket": oc["bracket_in_the_margin"]["count"],
           "says_valid": frac(cnt("sheet_1", [5]), n), "made_by_an_agent": frac(cnt("sheet_1", [1]) + cnt("sheet_2", [1]), 2 * n), "second_signature_checked": frac(cnt("sheet_1", [24]), n),
           "end_date_from_signature": frac(cnt("sheet_1", [10, 23]), 2 * n), "end_date_from_refused": frac(cnt("sheet_2", [10, 23]), 2 * n),
           "both_ends_allowed": frac(cnt("sheet_1", [15, 22]) + cnt("sheet_2", [15, 22]), 4 * n),
           "the_new_parts": frac(sum(v["right"] for v in parts.values()), sum(sum(v.values()) for v in parts.values())),
           "all_questions": frac(sum(v["right"] for r in [t["first_21"]["sheet_1"], t["first_21"]["sheet_2"], t["kept_from_030"]] + list(parts.values()) + ([t["added_in_the_fourth_reading"]] if "added_in_the_fourth_reading" in t else []) for v in [r]),
                                 sum(sum(r.values()) for r in [t["first_21"]["sheet_1"], t["first_21"]["sheet_2"], t["kept_from_030"]] + list(parts.values()) + ([t["added_in_the_fourth_reading"]] if "added_in_the_fourth_reading" in t else [])))}
    if "added_in_the_fourth_reading" in t:
        out["added_questions"] = frac(t["added_in_the_fourth_reading"]["right"], sum(t["added_in_the_fourth_reading"].values()))
        out["same_questions_as_the_third_reading"] = frac(out["all_questions"]["right"] - out["added_questions"]["right"], out["all_questions"]["asked"] - out["added_questions"]["asked"])
    return out

old = load("across-readings.json") if os.path.exists(os.path.join(HERE, "across-readings.json")) else None
N29 = os.path.join(HERE, "..", "..", "research-note-029", "test", "reading")
if os.path.exists(os.path.join(N29, "reading-results.json")):
    rd, oc = json.load(open(os.path.join(N29, "reading-results.json"), encoding="utf-8")), json.load(open(os.path.join(N29, "open-coding.json"), encoding="utf-8"))
    pick = [r for r in rd["readers"] if r["display"] == "pick"]
    each = lambda sheet, q: sum(r["sheets"][sheet]["each"][str(q)] == "right" for r in pick)
    rank = [oc["rank"][r["reader"]][0] for r in pick]; br = [oc["bracket_in_the_margin"][r["reader"]][0] for r in pick]
    one = {"design": "as first drawn, in Note 029", "date": "2026-12-05", "readers": len(pick), "models": sorted(r["model"] for r in pick), "others_in_that_reading": "Four more agents read two other displays, a card and a plain line. They are not counted here.",
           "first_21_signature": frac(rd["by_display"]["pick"]["valid"]["right"], 21 * len(pick)), "first_21_refused": frac(rd["by_display"]["pick"]["refused"]["right"], 21 * len(pick)),
           "rank": {k: rank.count(k) for k in ("more official", "the same", "less official")}, "bracket": {k: br.count(k) for k in ("grouping", "a limit")},
           "says_valid": frac(each("sheet_1", 5), len(pick)), "made_by_an_agent": frac(each("sheet_1", 1) + each("sheet_2", 1), 2 * len(pick)),
           "end_date_from_signature": frac(each("sheet_1", 10), len(pick)), "end_date_from_refused": frac(each("sheet_2", 10), len(pick)), "end_date_note": "Question 10 only. Question 23 was added in Experiment 030.",
           "both_ends_allowed": frac(each("sheet_1", 15) + each("sheet_2", 15), 2 * len(pick)), "both_ends_note": "Question 15 only, on 1.02. Question 22, on 0.98, was added in Experiment 030."}
else:
    one = old["readings"][0]
e = load("reading", "from-experiment-030.json")
two = {"design": "four changes, in Experiment 030 (round 0 here)", "date": "2026-12-05", "readers": e["readers"], "models": sorted(e["models"]), "others_in_that_reading": "Two more agents read the display as posted, as a control. Both said more official and both took the bracket for grouping. They are not counted in this column.",
       "first_21_signature": frac(e["first_21"]["signature"]["right"], 42), "first_21_refused": frac(e["first_21"]["refused"]["right"], 42),
       "rank": {k: list(e["rank"].values()).count(k) for k in ("more official", "the same", "less official")}, "bracket": {k: list(e["bracket"].values()).count(k) for k in ("grouping", "a limit")},
       "says_valid": frac(e["says_valid_right"], 2), "made_by_an_agent": frac(e["made_by_an_agent_right"], 4), "second_signature_checked": frac(e["second_signature_checked_right"], 2),
       "end_date_from_signature": frac(e["end_date_right"]["signature"], e["end_date_right"]["of_each"]), "end_date_from_refused": frac(e["end_date_right"]["refused"], e["end_date_right"]["of_each"]),
       "both_ends_allowed": frac(e["ends_allowed_right"], e["ends_allowed_of"])}
out = {"note": "The four readings of this design, side by side. Agent readers only, one run each. No person read anything. Counted by across.py from the saved result files.",
       "readings": [one, two, here("reading", "round two", "2026-12-06"), here("reading-4", "round three", "2026-12-06")]}
out["readers_of_this_design"] = sum(r["readers"] for r in out["readings"]) + 2     # with the two control readers of Experiment 030, who read this design as posted
out["agents_in_all"] = out["readers_of_this_design"] + 4                              # with the four in Note 029 who read other displays
json.dump(out, open(os.path.join(HERE, "across-readings.json"), "w"), indent=1, ensure_ascii=False)
for r in out["readings"]:
    print("%-48s readers %d | 21 on signature %d/%d | rank %s | bracket %s | valid %d/%d | end date %d/%d, %d/%d | ends %d/%d%s" % (r["design"], r["readers"], r["first_21_signature"]["right"], r["first_21_signature"]["asked"], r["rank"], r["bracket"],
          r["says_valid"]["right"], r["says_valid"]["asked"], r["end_date_from_signature"]["right"], r["end_date_from_signature"]["asked"], r["end_date_from_refused"]["right"], r["end_date_from_refused"]["asked"],
          r["both_ends_allowed"]["right"], r["both_ends_allowed"]["asked"], " | all %d/%d" % (r["all_questions"]["right"], r["all_questions"]["asked"]) if "all_questions" in r else ""))
print("readers of this design:", out["readers_of_this_design"], " agents in all:", out["agents_in_all"])
