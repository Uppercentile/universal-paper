"""Research Question 028: the counts the entry cites, worked out from the two tests in this folder.

Run:  python3 -I summary.py
Reads seven-displays/results.json, seven-displays/agents/results.json, edges-and-degrees/results.json and
edges-and-degrees/facts.json. Uses no network. Writes summary.json.

It adds up what the two tests already recorded. It sorts no answer and decides no date.
"""
import collections, json, os

HERE = os.path.dirname(os.path.abspath(__file__))
load = lambda *p: json.load(open(os.path.join(HERE, *p), encoding="utf-8"))
ONE, AG, TWO, FACTS = load("seven-displays", "results.json"), load("seven-displays", "agents", "results.json"), load("edges-and-degrees", "results.json"), load("edges-and-degrees", "facts.json")
KINDS = ("correct", "day_before", "wrong", "not_stated")

# ---- the seven displays, as they stand on a page
page = {d["name"]: d["count"] for d in ONE["displays"]}
most_printed = max(c["printed"] for c in page.values())

# ---- every agent run: one text form, sixteen questions
# A form either carries dates the engine worked out, or carries the rules and leaves the dates to the reader.
DATES = ("line", "lanes", "docket", "calendar", "today", "state")
RULES = ("words", "rules", "data")
runs = []
for form in AG["cells"]:
    if form in AG["repeats"]:
        for x in AG["repeats"][form]["runs"]:
            runs.append({"form": form, "round": "run %d" % x["run"], "cells": x["cells"], "answers": x["answers"]})
    else:
        label = "new labels" if form in AG["first_labels"] else "only run"
        runs.append({"form": form, "round": label, "cells": AG["cells"][form], "answers": AG["answers"][form]})
for form, d in AG["first_labels"].items():
    runs.append({"form": form, "round": "first labels", "cells": d["cells"], "answers": d["answers"]})
assert sorted(set(r["form"] for r in runs)) == sorted(DATES + RULES)
QS = sorted(runs[0]["cells"])


def tally(rs):
    c = collections.Counter(v for r in rs for v in r["cells"].values())
    return {"runs": len(rs), "answers": len(rs) * len(QS), **{k: c.get(k, 0) for k in KINDS}}


by_kind = {"engine_dates": tally([r for r in runs if r["form"] in DATES]), "rules": tally([r for r in runs if r["form"] in RULES])}
per_form = {f: tally([r for r in runs if r["form"] == f]) for f in DATES + RULES}
right_per_run = sorted(((sum(1 for v in r["cells"].values() if v == "correct"), r["form"], r["round"]) for r in runs), reverse=True)
covered = {q: sorted({r["form"] for r in runs if r["cells"][q] == "correct"}) for q in QS}
wrong = [{"form": r["form"], "round": r["round"], "question": q, "answer": r["answers"][q]} for r in runs for q in QS if r["cells"][q] == "wrong"]
early = collections.Counter(q for r in runs for q in QS if r["cells"][q] == "day_before")

# ---- the last day for notice, question 13: what each reader was given and which day it named first
def first_day(text):
    a, b = text.find("October 2"), text.find("October 3")
    if a < 0 and b < 0:
        return "not stated"
    return "October 2" if b < 0 or (0 <= a < b) else "October 3"


def notice(rs):
    c = collections.Counter(first_day(r["answers"]["q13"]) for r in rs)
    return {"runs": len(rs), **{k: c.get(k, 0) for k in ("October 2", "October 3", "not stated")}}


notice_q = {"rules": notice([r for r in runs if r["form"] in RULES]),
            "first_labels": notice([r for r in runs if r["round"] == "first labels"]),
            "new_labels": notice([r for r in runs if r["round"] == "new labels"])}
also_said_oct_2 = sum(1 for r in runs if r["form"] in RULES and "October 2" in r["answers"]["q13"])

# ---- the edge, from the second test
edge = {x["notice_at"]: x for x in FACTS["notice_edge"]}
nd, ck = TWO["notice_days"], TWO["checks"]
out = {
    "what": "The counts cited in Research Question 028, added up from the two tests in this folder.",
    "bundle": TWO["bundle"], "now": TWO["now"], "model": list(AG["models"])[0] if isinstance(AG["models"], (list, dict)) else AG["models"],
    "on_the_page": {"displays": len(page), "questions": len(QS), "most_printed_by_one": most_printed, "printed": {k: v["printed"] for k, v in page.items()},
                    "left_to_work_out": {k: v["work out"] for k, v in page.items()}, "best_pair": ONE["best_pair"], "best_three": ONE["best_three"]},
    "agents": {"runs": len(runs), "answers": len(runs) * len(QS), "all": tally(runs), "by_kind_of_form": by_kind, "by_form": per_form,
               "forms_with_engine_dates": list(DATES), "forms_with_rules": list(RULES),
               "best_run": {"right": right_per_run[0][0], "form": right_per_run[0][1], "round": right_per_run[0][2]},
               "right_in_each_run": {f: [n for n, g, _ in sorted(right_per_run, key=lambda x: x[2]) if g == f] for f in DATES + RULES},
               "questions_answered_by_some_form": sum(1 for q in QS if covered[q]), "forms_that_answered_each": covered,
               "wrong": wrong, "a_day_before_by_question": dict(early)},
    "notice_question": {"question": "What is the last day to give the notice that stops the first renewal?", "first_day_named": notice_q,
                        "rule_readers_who_also_named_october_2": also_said_oct_2},
    "edge": {"last_instant_in_time": nd["instant"], "at_it": edge[nd["instant"]]["status_after"], "one_second_later": edge["2027-10-03T00:00:01Z"]["status_after"],
             "window_at_it": edge[nd["instant"]]["window_after"], "window_one_second_later": edge["2027-10-03T00:00:01Z"]["window_after"],
             "fingerprint_at_it": edge[nd["instant"]]["state_fingerprint"], "fingerprint_one_second_later": edge["2027-10-03T00:00:01Z"]["state_fingerprint"],
             "deadlines": ck["deadlines"], "places": nd["zones"], "whole": nd["whole"], "partly": nd["partly"], "none": nd["none"], "spread": nd["spread"],
             "at_the_due_instant": ck["edges"]["at_the_due_instant"], "probes": ck["edges"]["probes"], "probes_agree": ck["edges"]["agree"]},
    "degrees": {"status_cells": ck["status"]["cells"], "mismatches": ck["status"]["mismatches"], "windows": ck["windows"]["duties"],
                "windows_equal": ck["windows"]["equal_to_the_terms_period"], "order_days": TWO["orders"]["days"], "same_first": TWO["orders"]["same_first"],
                "pairs": TWO["orders"]["pairs"], "pairs_flipped": TWO["orders"]["pairs_flipped"]},
    "state_fingerprints": {x["label"]: x["state_fingerprint"] for x in TWO["state_fingerprints"][:3]},
}
json.dump(out, open(os.path.join(HERE, "summary.json"), "w"), indent=1, ensure_ascii=False)
open(os.path.join(HERE, "summary.json"), "a").write("\n")
a = out["agents"]["all"]
print("runs %d  answers %d  right %d  a day before %d  wrong %d  not stated %d" % (a["runs"], a["answers"], a["correct"], a["day_before"], a["wrong"], a["not_stated"]))
for k, v in by_kind.items():
    print("%-13s" % k, v)
print("notice:", notice_q, "also named Oct 2:", also_said_oct_2)
print("best run:", out["agents"]["best_run"], " answered by some form:", out["agents"]["questions_answered_by_some_form"], "of", len(QS))
