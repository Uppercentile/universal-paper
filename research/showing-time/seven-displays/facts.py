"""Every time fact used in the first test of Research Question 028 (seven displays), asked of the Universal Paper engine.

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
NOW = "2027-05-20T00:00:00Z"                   # the day every display is drawn for
AGG = "ed25519:315acb5c6ded280903455062c22cb22cb02dd1a46ae3db7e787aa2bb0f8042fb"
HERE = os.path.dirname(os.path.abspath(__file__))
calls = []


def ask(name, **args):
    args = dict(bundle=BUNDLE, **args)
    out = tool(ENGINE, name, args)
    calls.append({"tool": name, "arguments": args})
    return out


def chain(state, i):
    return state["chains"][i]


def slim(o):
    """One obligation, without the keys."""
    d = {"clause": o["clause"], "duty": o["duty"], "from": o["obligor"]["role"], "to": o["obligee"]["role"],
         "period": o["period"], "due": o["due"], "status": o["status"]}
    for k in ("amount", "discharged_at", "late"):
        if k in o:
            d[k] = o[k]
    return d


valid = ask("validate_bundle")
assert valid["valid"] is True
ids = [c["chain_id"] for c in valid["chains"]]
labels = [c["label"] for c in valid["chains"]]
text = ask("render_text")

now = ask("derive_state", at=NOW)
facts = {"engine": ENGINE, "bundle": BUNDLE, "spec": valid["spec"], "now": NOW, "chains": []}
for i, c in enumerate(now["chains"]):
    facts["chains"].append({"position": i, "chain_id": ids[i], "label": labels[i], "status": c["status"], "window": c["window"],
                            "state_fingerprint": c["state_hash"], "obligations": [slim(o) for o in c.get("obligations", [])]})

# Another day, to see whether the calendar alone moves the state fingerprint.
EARLIER = "2027-04-21T00:00:00Z"
e0 = chain(ask("derive_state", at=EARLIER), 0)
facts["earlier_day"] = {"asked_at": EARLIER, "state_fingerprint": e0["state_hash"], "overdue": sum(1 for o in e0["obligations"] if o["status"] == "overdue")}

# The schedule: what each agreement alone makes due, read the day after the first term ends.
AFTER_1 = "2028-01-02T00:00:00Z"
later = ask("derive_state", at=AFTER_1)
facts["schedule"] = {"asked_at": AFTER_1, "chains": [
    {"position": i, "status": c["status"], "window": c["window"], "state_fingerprint": c["state_hash"],
     "obligations": [{k: v for k, v in slim(o).items() if k in ("clause", "duty", "from", "to", "period", "due", "amount")} for o in c.get("obligations", [])]}
    for i, c in enumerate(later["chains"])]}

# The life of the master agreement: the engine is asked about the day after each term ends, until it stops renewing.
life, at = [], AFTER_1
for _ in range(6):
    c = chain(ask("derive_state", at=at), 0)
    life.append({"asked_at": at, "status": c["status"], "window": c["window"], "state_fingerprint": c["state_hash"]})
    if c["status"] != "active":
        break
    at = c["window"]["end"][:4] + "-01-02T00:00:00Z"
facts["life"] = life

# The last moment to stop the first renewal: a notice of non-renewal at three times, each read the day after the term ends.
probes = []
for when in ("2027-10-02T00:00:00Z", "2027-10-03T00:00:00Z", "2027-10-03T00:00:01Z", "2027-10-04T00:00:00Z"):
    ev = {"chain": 0, "kind": "attest", "by": AGG, "at": when, "body": {"claim": {"clause": "term", "type": "UP:Renewing-Term/optout", "data": {}}}}
    r = ask("simulate_events", events=[ev], at=AFTER_1)
    c = r["final"]["chains"][0]
    probes.append({"notice_at": when, "accepted": r["steps"][0]["accepted"], "reason": r["steps"][0].get("reason"),
                   "status_after": c["status"], "window_after": c["window"], "state_fingerprint": c["state_hash"]})
facts["optout_probes"] = probes

# Ending early: notice given on the day in hand.
facts["termination"] = {
    "master_by_supplier": ask("simulate_termination", chain=0, by="supplier", at=NOW),
    "hospital_by_member": ask("simulate_termination", chain=1, by="Hypothetical Community Hospital", at=NOW),
}

# The audit right: one request on the day in hand, then a second one ten days later.
req = lambda when: {"chain": 0, "kind": "attest", "by": AGG, "at": when, "body": {"claim": {"clause": "audit", "type": "UP:Audit/request",
        "data": {"scope": "Hypothetical: sales records for the first quarter", "lookback": {"start": "2027-01-01T00:00:00Z", "end": "2027-04-01T00:00:00Z"}}}}}
r1 = ask("simulate_events", events=[req(NOW)], at=NOW)
r2 = ask("simulate_events", events=[req(NOW), req("2027-05-30T00:00:00Z")], at="2027-05-30T00:00:00Z")
facts["audit"] = {
    "first": {"accepted": r1["steps"][0]["accepted"], "reason": r1["steps"][0].get("reason"),
              "duty": [slim(o) for o in r1["final"]["chains"][0]["obligations"] if o["clause"] == "audit"],
              "state_fingerprint": r1["final"]["chains"][0]["state_hash"]},
    "second": {"at": "2027-05-30T00:00:00Z", "accepted": r2["steps"][1]["accepted"], "reason": r2["steps"][1].get("reason")},
}
# The agreements as data: each clause's Term and parameters, and who holds each role.
ex = tool(ENGINE, "get_example", {"name": "conventional"})
calls.append({"tool": "get_example", "arguments": {"name": "conventional"}})
facts["agreements"] = []
for i, ch in enumerate(ex["chains"]):
    ag = ch[0]["body"]["agreement"]
    facts["agreements"].append({"position": i, "label": ag["label"], "parties": {p["role"]: p["party"]["name"] for p in ag["parties"]},
                                "clauses": [{"n": c["n"], "term": c["term"], "params": c["params"]} for c in ag["clauses"]]})
# Where time lives in the language: every standard Term, with the type of each parameter.
facts["terms"] = []
listed = tool(ENGINE, "list_terms", {})
calls.append({"tool": "list_terms", "arguments": {}})
for t in (listed["result"] if isinstance(listed, dict) else listed):
    d = tool(ENGINE, "explain_term", {"term_id": t["id"]})
    calls.append({"tool": "explain_term", "arguments": {"term_id": t["id"]}})
    facts["terms"].append({"id": t["id"], "title": t["title"], "hash": d["hash"], "params": {k: v["type"] for k, v in d["params"].items()}})
facts["text"] = text
facts["calls"] = calls
json.dump(facts, open(os.path.join(HERE, "facts.json"), "w"), indent=1, ensure_ascii=False)
print("calls:", len(calls))
