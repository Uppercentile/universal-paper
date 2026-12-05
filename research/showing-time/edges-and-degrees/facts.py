"""Every fact used in the second test of Research Question 028 (edges and degrees), asked of the Universal Paper engine.

Run:  python3 -I facts.py
It calls the hosted engine. The hosted engine is a convenience, not the source: a local engine given the
same bundle, the same Events and the same times must give the same answers and the same state fingerprints.
Every party and value is made up. Every Event added here is unsigned and hypothetical. Nothing is signed
and nothing is written anywhere but this folder.

It writes facts.json: the engine's answers, each with the call that produced it.
"""
import json, os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from rpc import tool

ENGINE = "https://mcp.universalpaper.org/mcp"
BUNDLE = "example:conventional"
NOW = "2027-05-20T00:00:00Z"                   # the day the timeline is drawn for, the same day as the first test
AGG = "ed25519:315acb5c6ded280903455062c22cb22cb02dd1a46ae3db7e787aa2bb0f8042fb"
SUP = "ed25519:316f1ea96d89f15c8ab6f0c9fc4d4a83192676dc12cdeae66a197dc77c1a5678"
HERE = os.path.dirname(os.path.abspath(__file__))
calls = []


def ask(name, **args):
    args = dict(bundle=BUNDLE, **args)
    out = tool(ENGINE, name, args)
    calls.append({"tool": name, "arguments": args})
    return out


def slim(o):
    d = {"clause": o["clause"], "duty": o["duty"], "from": o["obligor"]["role"], "to": o["obligee"]["role"],
         "period": o["period"], "due": o["due"], "status": o["status"]}
    for k in ("amount", "discharged_at", "late"):
        if k in o:
            d[k] = o[k]
    return d


def state(s):
    return [{"position": i, "status": c["status"], "window": c["window"], "state_fingerprint": c["state_hash"],
             "obligations": [slim(o) for o in c.get("obligations", [])]} for i, c in enumerate(s["chains"])]


valid = ask("validate_bundle")
assert valid["valid"] is True
facts = {"engine": ENGINE, "bundle": BUNDLE, "spec": valid["spec"], "now": NOW,
         "labels": [c["label"] for c in valid["chains"]], "chain_ids": [c["chain_id"] for c in valid["chains"]]}

# 1. The state on the 20th of each month of the first term. The day in hand, May 20, is one of them.
facts["days"] = []
for m in range(1, 13):
    at = "2027-%02d-20T00:00:00Z" % m
    facts["days"].append({"asked_at": at, "chains": state(ask("derive_state", at=at))})

# 2. The schedule: every duty of the first term, read the day after it ends.
AFTER = "2028-01-02T00:00:00Z"
facts["schedule"] = {"asked_at": AFTER, "chains": state(ask("derive_state", at=AFTER))}

# 3. The edge of a notice. A notice of non-renewal at eleven instants around the deadline, each read the day after the term ends.
facts["notice_edge"] = []
for when in ("2027-10-02T00:00:00Z", "2027-10-02T06:00:00Z", "2027-10-02T12:00:00Z", "2027-10-02T18:00:00Z", "2027-10-02T23:59:59Z",
             "2027-10-03T00:00:00Z", "2027-10-03T00:00:01Z", "2027-10-03T06:00:00Z", "2027-10-03T12:00:00Z", "2027-10-03T18:00:00Z", "2027-10-04T00:00:00Z"):
    ev = {"chain": 0, "kind": "attest", "by": AGG, "at": when, "body": {"claim": {"clause": "term", "type": "UP:Renewing-Term/optout", "data": {}}}}
    r = ask("simulate_events", events=[ev], at=AFTER)
    c = r["final"]["chains"][0]
    facts["notice_edge"].append({"notice_at": when, "accepted": r["steps"][0]["accepted"], "reason": r["steps"][0].get("reason"),
                                 "status_after": c["status"], "window_after": c["window"], "state_fingerprint": c["state_hash"]})

# 4. The edge of a due date, by the clock alone. The fee for April is due May 31. Its status one second before, at, and one second after.
facts["due_edge_clock"] = []
for at in ("2027-05-30T23:59:59Z", "2027-05-31T00:00:00Z", "2027-05-31T00:00:01Z"):
    c = ask("derive_state", at=at)["chains"][0]
    o = [x for x in c["obligations"] if x["clause"] == "fee" and x["period"]["start"] == "2027-04-01T00:00:00Z"]
    facts["due_edge_clock"].append({"asked_at": at, "duty": slim(o[0]) if o else None, "state_fingerprint": c["state_hash"]})

# 5. The edge of a due date, by an act. The sales report for April is due May 16. A hypothetical report, with the lines of the
#    March report, filed one second before, at, and one second after. Read on the day in hand.
ex = tool(ENGINE, "get_example", {"name": "conventional"})
calls.append({"tool": "get_example", "arguments": {"name": "conventional"}})
march = [e for e in ex["chains"][0] if e.get("kind") == "attest" and e["body"]["claim"]["type"] == "UP:Sales-Reporting/report"][-1]["body"]["claim"]["data"]
facts["due_edge_act"] = []
for when in ("2027-05-15T23:59:59Z", "2027-05-16T00:00:00Z", "2027-05-16T00:00:01Z"):
    data = dict(march, period={"start": "2027-04-01T00:00:00Z", "end": "2027-05-01T00:00:00Z"})
    ev = {"chain": 0, "kind": "attest", "by": SUP, "at": when, "body": {"claim": {"clause": "reporting", "type": "UP:Sales-Reporting/report", "data": data}}}
    r = ask("simulate_events", events=[ev], at=NOW)
    c = r["final"]["chains"][0]
    o = [x for x in c["obligations"] if x["clause"] == "reporting" and x["period"]["start"] == "2027-04-01T00:00:00Z"]
    facts["due_edge_act"].append({"filed_at": when, "accepted": r["steps"][0]["accepted"], "reason": r["steps"][0].get("reason"),
                                  "duty": slim(o[0]) if o else None, "state_fingerprint": c["state_hash"]})

# The agreements as data, for the Period each Term gives.
facts["agreements"] = []
for i, ch in enumerate(ex["chains"]):
    ag = ch[0]["body"]["agreement"]
    facts["agreements"].append({"position": i, "label": ag["label"], "clauses": [{"n": c["n"], "term": c["term"], "params": c["params"]} for c in ag["clauses"]]})
facts["calls"] = calls
json.dump(facts, open(os.path.join(HERE, "facts.json"), "w"), indent=1, ensure_ascii=False)
open(os.path.join(HERE, "facts.json"), "a").write("\n")
print("calls:", len(calls))
