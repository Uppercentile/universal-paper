# Scores the agents' answers against the engine's answers.
# Reads answers/<form>.txt (sixteen lines, "qNN: answer"), any repeat runs answers/<form>.<n>.txt, key.json and run.json.
# Writes results.json. Standard library only: python3 -I test/agents/score.py
import datetime, json, os, re

HERE = os.path.dirname(os.path.abspath(__file__))
load = lambda n: json.load(open(os.path.join(HERE, n)))
KEY, RUN = load("key.json"), load("run.json")
FORMS = ["words", "rules", "line", "lanes", "docket", "calendar", "today", "data", "state"]
QIDS = ["q%02d" % i for i in range(1, 17)]
MON = ["jan", "feb", "mar", "apr", "may", "jun", "jul", "aug", "sep", "oct", "nov", "dec"]
MRE = r"(jan|feb|mar|apr|may|jun|jul|aug|sep|oct|nov|dec)[a-z]*\.?"


def dates(text):
    """Every date in the answer, in the order written."""
    t, out = text.lower(), []
    for m in re.finditer(MRE + r"\s+(\d{1,2})(?:st|nd|rd|th)?,?\s+(\d{4})", t):
        out.append((m.start(), (int(m.group(3)), MON.index(m.group(1)) + 1, int(m.group(2)))))
    for m in re.finditer(r"(\d{1,2})(?:st|nd|rd|th)?\s+" + MRE + r",?\s+(\d{4})", t):
        out.append((m.start(), (int(m.group(3)), MON.index(m.group(2)) + 1, int(m.group(1)))))
    for m in re.finditer(r"(\d{4})-(\d{2})-(\d{2})", t):
        out.append((m.start(), (int(m.group(1)), int(m.group(2)), int(m.group(3)))))
    return [d for _, d in sorted(out)]


has = lambda a, *words: all(w in a.lower() for w in words)
yes = lambda a: a.lower().startswith("yes")
first = lambda a, d: dates(a)[:1] == [d]          # the date the answer gives first is the engine's
# What a right answer must hold. Each date is the engine's. Dates after the first are the agent's reasons, and are not scored.
RIGHT = {
    "q01": yes,
    "q02": lambda a: bool(re.match(r"\W*(3|three)\b", a.lower())),
    "q03": lambda a: has(a, "fee", "march") and first(a, (2027, 5, 1)),
    "q04": lambda a: "66.43" in a,
    "q05": lambda a: has(a, "fee", "april") and first(a, (2027, 5, 31)),
    "q06": yes,
    "q07": lambda a: first(a, (2027, 7, 16)),
    "q08": lambda a: first(a, (2027, 3, 3)),
    "q09": lambda a: dates(a)[:3] == [(2027, 4, 5), (2027, 7, 5), (2027, 8, 4)],
    "q10": lambda a: bool(re.search(r"aggregator owes it to the member", a.lower())),
    "q11": lambda a: first(a, (2028, 1, 1)),
    "q12": lambda a: first(a, (2030, 1, 1)),
    "q13": lambda a: first(a, (2027, 10, 3)),
    "q14": lambda a: first(a, (2027, 8, 18)),
    "q15": lambda a: first(a, (2027, 6, 19)),
    "q16": lambda a: first(a, (2027, 6, 19)),
}
# A due date or a deadline from the engine is the date of an instant, and every such instant here is 00:00:00 UTC.
# The second test (edges-and-degrees) tried the edges: an act at that instant is in time and one a second later is not. So the day before the
# engine's date is the last whole day in time, in UTC. An answer that gives that day is sorted on its own, as "day_before".
# The agents' answers are not changed. Only this sorting is, and it was added after the runs.
DUE = {"q03": (2027, 5, 1), "q05": (2027, 5, 31), "q07": (2027, 7, 16), "q08": (2027, 3, 3), "q13": (2027, 10, 3)}
prev = lambda d: (lambda x: (x.year, x.month, x.day))(datetime.date(*d) - datetime.timedelta(days=1))
BEFORE = {q: prev(d) for q, d in DUE.items()}
# Answers the rules above cannot sort, sorted by hand. Each has its reason, and each is published.
BY_HAND = RUN.get("by_hand", {})

def sheet(name, folder="answers"):
    got = {}
    for ln in open(os.path.join(HERE, folder, name)).read().strip().splitlines():
        m = re.match(r"\s*(q\d\d)\s*:\s*(.*)", ln)
        if m:
            got[m.group(1)] = m.group(2).strip()
    assert sorted(got) == QIDS, (name, sorted(got))
    return got


def sort(q, a):
    """An answer that begins "not stated" is counted as not stated, even where it goes on to offer a date."""
    if a.lower().startswith("not stated"):
        return "not_stated"
    if RIGHT[q](a):
        return "correct"
    return "day_before" if q in BEFORE and first(a, BEFORE[q]) else "wrong"


KINDS = ("correct", "day_before", "wrong", "not_stated")
tally = lambda c: {v: sum(1 for q in QIDS if c[q] == v) for v in KINDS}
cells, answers, wrong, before, hand = {}, {}, [], [], []
for f in FORMS:                                                   # the first run of each form
    got = sheet(f + ".txt")
    answers[f], cells[f] = got, {}
    for q in QIDS:
        a, v, k = got[q], sort(q, got[q]), "%s.%s" % (f, q)
        if k in BY_HAND:
            hand.append({"form": f, "question": q, "answer": a, "by_rule": v, "by_hand": BY_HAND[k]["as"], "reason": BY_HAND[k]["reason"]})
            v = BY_HAND[k]["as"]
        cells[f][q] = v
        if v == "wrong":
            wrong.append({"form": f, "question": q, "answer": a, "engine": KEY[q]["answer"]})
        if v == "day_before":
            before.append({"form": f, "question": q, "answer": a, "engine": KEY[q]["answer"]})

repeats = {}                                                      # forms run more than once: answers/<form>.<n>.txt
for f in FORMS:
    more = sorted(int(n.split(".")[1]) for n in os.listdir(os.path.join(HERE, "answers")) if re.match(re.escape(f) + r"\.\d+\.txt$", n))
    if more:
        runs = [{"run": 1, "cells": cells[f], "count": tally(cells[f]), "answers": answers[f]}]
        for k in more:
            got = sheet("%s.%d.txt" % (f, k))
            c = {q: sort(q, got[q]) for q in QIDS}
            runs.append({"run": k, "cells": c, "count": tally(c), "answers": got})
        repeats[f] = {"runs": runs, "by_question": {q: {v: sum(1 for r in runs if r["cells"][q] == v) for v in KINDS} for q in QIDS}}

# Five forms were relabeled after the second test and run again. Their first papers and first answers are kept in first-labels/.
first_labels = {}
FL = os.path.join("first-labels", "answers")
for f in FORMS:
    if os.path.exists(os.path.join(HERE, FL, f + ".txt")):
        got = sheet(f + ".txt", FL)
        c = {}
        for q in QIDS:
            v, k = sort(q, got[q]), "first-labels.%s.%s" % (f, q)
            if k in BY_HAND:
                hand.append({"form": f, "papers": "first labels", "question": q, "answer": got[q], "by_rule": v, "by_hand": BY_HAND[k]["as"], "reason": BY_HAND[k]["reason"]})
                v = BY_HAND[k]["as"]
            c[q] = v
        first_labels[f] = {"cells": c, "count": tally(c), "answers": got}

count = lambda f: tally(cells[f])
MARK = {"correct": "R", "day_before": "D", "wrong": "X", "not_stated": "."}
model = RUN["model"]
out = {"models": [model], "run": {k: RUN[k] for k in ("date", "runs", "prompt", "note", "relabel") if k in RUN},
       "forms": {f: {model: count(f)} for f in FORMS}, "sorting": {"correct": "The answer is the engine's.", "day_before": "The first date given is the day before the engine's date, on a question about a due date or a deadline. The engine's date is the first instant of that day in UTC, so the day before is the last whole day in time. This kind was added after the runs, when Experiment 029 had tried the edges.",
                   "wrong": "Any other answer that is not the engine's.", "not_stated": "The answer begins with the words not stated."},
       "cells": cells, "day_before": before, "wrong": wrong, "by_hand": hand, "answers": answers, "repeats": repeats, "first_labels": first_labels}
json.dump(out, open(os.path.join(HERE, "results.json"), "w"), indent=1, ensure_ascii=False)
open(os.path.join(HERE, "results.json"), "a").write("\n")

print("%-9s %s  right before wrong not stated" % ("", " ".join(q[1:] for q in QIDS)))
for f in FORMS:
    c = count(f)
    print("%-9s %s  %5d %5d %5d %5d" % (f, "  ".join(MARK[cells[f][q]] for q in QIDS), c["correct"], c["day_before"], c["wrong"], c["not_stated"]))
for w in wrong:
    print("WRONG %s %s: %s  (engine: %s)" % (w["form"], w["question"], w["answer"], w["engine"]))
for f, rp in repeats.items():
    print("REPEATS %s" % f)
    for r in rp["runs"]:
        print("  run %d   %s  %5d %5d %5d %5d" % (r["run"], "  ".join(MARK[r["cells"][q]] for q in QIDS), r["count"]["correct"], r["count"]["day_before"], r["count"]["wrong"], r["count"]["not_stated"]))
for f, r in first_labels.items():
    print("FIRST LABELS %-9s %s  %5d %5d %5d %5d" % (f, "  ".join(MARK[r["cells"][q]] for q in QIDS), r["count"]["correct"], r["count"]["day_before"], r["count"]["wrong"], r["count"]["not_stated"]))
