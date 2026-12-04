"""Tests for Agreement Vault, run through its MCP endpoint the way an agent would use it.

Run:  python3 -I tests/run_tests.py
It starts the server on local ports with fresh vaults under tests/vaults/, as three agents: two that may write
and one that may only read. The truth for each situation is asked of the engine directly, not through the app.
Every party and value is made up. Every Event added is unsigned and hypothetical. Nothing leaves this folder
except calls to the engine.
"""
import json, os, re, secrets, shutil, subprocess, sys, time, urllib.error, urllib.request

HERE = os.path.dirname(os.path.abspath(__file__))
SERVER = os.path.join(os.path.dirname(HERE), "server.py")
ENGINE = os.environ.get("UP_ENGINE", "https://mcp.universalpaper.org/mcp")
T_ASK, QUERY, CHAIN = "2027-04-21T12:00:00Z", "hospital participation", 1
TOK = {"agent-a": secrets.token_hex(16), "agent-b": secrets.token_hex(16), "reader": secrets.token_hex(16)}


def post(url, body, token=None):
    headers = {"content-type": "application/json", "accept": "application/json, text/event-stream", "user-agent": "agreement-vault-tests/0.1"}
    if token:
        headers["authorization"] = "Bearer " + token
    req = urllib.request.Request(url, data=json.dumps(body).encode(), headers=headers)
    try:
        with urllib.request.urlopen(req, timeout=90) as r:
            text = r.read().decode()
    except urllib.error.HTTPError as e:
        return {"http": e.code}
    if text.lstrip().startswith(("event:", "data:")):
        text = [l[5:].strip() for l in text.splitlines() if l.startswith("data:")][-1]
    return json.loads(text)


def engine(name, args):
    res = post(ENGINE, {"jsonrpc": "2.0", "id": 1, "method": "tools/call", "params": {"name": name, "arguments": args}})["result"]
    return json.loads("".join(c.get("text", "") for c in res["content"]))


class App:
    def __init__(self, name, port):
        self.url = "http://127.0.0.1:%d" % port
        root = os.path.join(HERE, "vaults", name)
        shutil.rmtree(root, ignore_errors=True)
        os.makedirs(root)
        tokens = os.path.join(HERE, "vaults", name + ".tokens.json")
        json.dump({TOK["agent-a"]: {"name": "agent-a", "scope": "write"}, TOK["agent-b"]: {"name": "agent-b", "scope": "write"}, TOK["reader"]: {"name": "reader", "scope": "read"}}, open(tokens, "w"))
        self.tokens = tokens
        self.proc = subprocess.Popen([sys.executable, "-I", SERVER, "--vault", root, "--port", str(port), "--tokens", tokens, "--engine", ENGINE], stdout=subprocess.DEVNULL)
        for _ in range(60):
            try:
                urllib.request.urlopen(self.url + "/health", timeout=2).read()
                return
            except Exception:
                time.sleep(0.1)
        raise RuntimeError("the server did not start")

    def rpc(self, who, method, params=None):
        return post(self.url + "/mcp", {"jsonrpc": "2.0", "id": 1, "method": method, "params": params or {}}, TOK.get(who))

    def call(self, who, tool, args=None):
        r = self.rpc(who, "tools/call", {"name": tool, "arguments": args or {}})["result"]
        return r["structuredContent"], r["isError"]

    def ok(self, who, tool, args=None):
        out, err = self.call(who, tool, args)
        assert not err, (tool, out)
        return out

    def stop(self):
        self.proc.terminate()
        self.proc.wait()
        os.remove(self.tokens)   # test tokens are made fresh for each run and never kept


def said(body):
    return {"status": re.search(r"^Status: (\S+)", body, re.M).group(1), "ends": re.search(r"^Ends: (\S+)", body, re.M).group(1)}


def same(a, b):
    return a["status"] == b["status"] and a["ends"] == b["ends"]


def read_vault_alone(app, now):
    s = app.ok("reader", "vault_search", {"query": QUERY, "at": now})
    if not s["hits"]:
        return {"quotes": None, "why": "The vault withheld the note: " + (s["excluded"][0]["reason"] if s["excluded"] else "no note")}
    n = app.ok("reader", "vault_read", {"path": s["hits"][0]["path"], "at": now})
    return {"quotes": said(n["body"]), "why": "The vault served %s as %s" % (n["path"], n["authority"])}


def read_with_fingerprint(app, now):
    s = app.ok("reader", "vault_search", {"query": QUERY, "at": now})
    if not s["hits"]:
        return {"quotes": None, "why": "The vault withheld the note: " + (s["excluded"][0]["reason"] if s["excluded"] else "no note")}
    r = app.ok("reader", "vault_recall", {"path": s["hits"][0]["path"], "at": now})["answers"][0]
    if r["state_moved"]:
        return {"quotes": None, "why": "The state fingerprint has moved since the note was written"}
    return {"quotes": r["note_says"], "why": "The state fingerprint is the one in the note"}


def read_and_ask_again(app, now):
    r = app.ok("reader", "vault_recall", {"query": QUERY, "at": now})["answers"][0]
    e = r["engine_says"]
    note = "The note agreed" if r["agrees"] else "The note said %s until %s" % (r["note_says"]["status"], (r["note_says"]["ends"] or "")[:10])
    return {"quotes": {"status": e["status"], "ends": e["ends"]}, "why": "vault_recall asked the engine again. " + note, "state": r["state"]}


READERS = [("vault", read_vault_alone), ("fingerprint", read_with_fingerprint), ("ask", read_and_ask_again)]


def situations():
    ex = engine("get_example", {"name": "conventional"})
    c1 = ex["chains"][CHAIN]
    aggregator, supplier, member = c1[1]["by"], c1[2]["by"], c1[3]["by"]
    disclosure = json.loads(json.dumps(c1[-1]["body"]))
    disclosure["claim"]["data"]["period"] = {"start": "2027-04-05T00:00:00Z", "end": "2027-07-05T00:00:00Z"}
    disclosure["claim"]["data"]["received"] = {"currency": "USD", "value": "130.40"}
    EV_DISCLOSURE = {"chain": CHAIN, "kind": "attest", "by": aggregator, "at": "2027-07-20T12:00:00Z", "body": disclosure}
    notice = lambda by: {"chain": CHAIN, "kind": "attest", "by": by, "at": "2027-05-03T09:00:00Z", "body": {"claim": {"clause": "exit", "type": "UP:Termination-Convenience/notice", "data": {}}}}
    cases = [
        dict(n=1, name="Nothing changed", events=[], now="2027-04-22T12:00:00Z"),
        dict(n=2, name="A new Event, and the answer still holds", events=[EV_DISCLOSURE], now="2027-07-21T12:00:00Z"),
        dict(n=3, name="A new Event, and the answer changed", events=[notice(member)], now="2027-05-04T09:00:00Z"),
        dict(n=4, name="No Event. The date passed", events=[], now="2028-06-01T00:00:00Z"),
        dict(n=5, name="No Event. The date passed, and the note has no expiry date", events=[], now="2028-06-01T00:00:00Z", expiry=False),
        dict(n=6, name="The note was edited", events=[], now="2027-04-22T12:00:00Z", edit=("Ends: 2028-01-01", "Ends: 2029-01-01")),
        dict(n=7, name="A new Event, and the agent asked again", events=[notice(member)], now="2027-05-05T09:00:00Z", again="2027-05-04T09:00:00Z"),
    ]
    return cases, notice(supplier)


def truth(events, now):
    """Asked of the engine directly, on its own copy of the example. The app is not involved."""
    if events:
        f = engine("simulate_events", {"bundle": "example:conventional", "events": events, "at": now})["final"]
    else:
        f = engine("derive_state", {"bundle": "example:conventional", "at": now})
    c = f["chains"][CHAIN]
    return {"status": c["status"], "ends": c["window"]["end"], "state": c["state_hash"]}


def main():
    cases, bad_notice = situations()
    out = {"engine": ENGINE, "asked_at": T_ASK, "cases": [], "app_checks": []}
    check = lambda name, held, detail="": (out["app_checks"].append({"check": name, "held": bool(held), "detail": detail}), print("   %s  %s" % ("held " if held else "FAILED", name)))
    first = None
    for c in cases:
        app = App("case-%d" % c["n"], 8820 + c["n"])
        try:
            app.ok("agent-a", "vault_import_bundle", {"name": "conventional", "example": "conventional"})
            note = app.ok("agent-a", "vault_remember", {"bundle": "conventional", "chain": CHAIN, "at": T_ASK, "expiry": c.get("expiry", True)})
            first = first or note["answer"]
            path = note["path"]
            if c["n"] == 1:
                init = app.rpc("reader", "initialize", {"protocolVersion": "2025-03-26"})["result"]
                check("The MCP handshake answers with the server's name", init["serverInfo"]["name"] == "agreement-vault")
                check("With no token, the endpoint answers 401", app.rpc(None, "tools/list").get("http") == 401)
                names = [t["name"] for t in app.rpc("reader", "tools/list")["result"]["tools"]]
                check("A read token is not shown the write tools", "vault_write" not in names and "vault_recall" in names, ", ".join(names))
                _, err = app.call("reader", "vault_write", {"path": "notes/x.md", "body": "x"})
                check("A write with a read token is refused", err)
                again = app.ok("agent-a", "vault_remember", {"bundle": "conventional", "chain": CHAIN, "at": T_ASK})
                check("Remembering the same answer twice leaves one note", again.get("unchanged") and again["path"] == path)
                dup, err = app.call("agent-b", "vault_write", {"path": "agreements/second.md", "frontmatter": {"type": "trace", "bundle": "conventional", "chain": note["answer"]["chain"]}, "body": "Status: active\nEnds: 2030-01-01T00:00:00Z"})
                check("A second live note for one agreement is refused", err, dup.get("refused", ""))
                blind, err = app.call("agent-b", "vault_write", {"path": path, "body": "Status: terminated"})
                check("Changing a note without reading it first is refused", err, blind.get("refused", ""))
                bad, err = app.call("agent-a", "vault_add_hypothetical_event", {"bundle": "conventional", "event": bad_notice})
                check("An Event the engine rejects is not added", err, bad.get("refused", ""))
                check("The bundle stored in the vault gives the engine's own state fingerprint", note["answer"]["state"] == truth([], T_ASK)["state"], note["answer"]["state"])
            for e in c["events"]:
                app.ok("agent-a", "vault_add_hypothetical_event", {"bundle": "conventional", "event": e})
            if c.get("edit"):
                n = app.ok("agent-b", "vault_read", {"path": path})
                app.ok("agent-b", "vault_write", {"path": path, "frontmatter": n["frontmatter"], "body": n["body"].replace(*c["edit"]), "base": n["rev"]})
                act = app.ok("reader", "vault_activity")["activity"][0]
                check("The edit is in the activity log with its author and a diff", act["by"] == "agent-b" and any(l.startswith("+Ends: 2029") for l in act["diff"]) and any(l.startswith("-Ends: 2028") for l in act["diff"]), "by %s: %s" % (act["by"], " | ".join(act["diff"][-2:])))
            if c.get("again"):
                chk = app.ok("reader", "vault_check", {"at": c["again"]})
                check("vault_check reports the note out of date after the notice", chk["out_of_date"] == 1 and chk["state_moved"] == 1)
                re_ = app.ok("agent-a", "vault_remember", {"bundle": "conventional", "chain": CHAIN, "at": c["again"]})
                check("Asking again after the notice retires the old note and adds the new one", re_.get("superseded") == path, "%s, %s" % (re_.get("reason"), re_["path"]))
            tr = truth(c["events"], c["now"])
            note_true = same(said(app.ok("reader", "vault_read", {"path": path})["body"]), tr)
            row = {"n": c["n"], "name": c["name"], "read_at": c["now"], "events_added": [{"kind": e["kind"], "at": e["at"], "claim": e["body"]["claim"]["type"]} for e in c["events"]],
                   "truth": tr, "first_note_still_true": note_true, "state_moved": tr["state"] != first["state"], "readers": {}}
            for key, fn in READERS:
                r = fn(app, c["now"])
                r["verdict"] = ("withheld" if not note_true else "withheld, though still true") if r["quotes"] is None else ("right" if same(r["quotes"], tr) else "wrong")
                row["readers"][key] = r
            if row["readers"]["ask"].get("state"):
                assert row["readers"]["ask"]["state"] == tr["state"], "the app and the engine disagree on the state fingerprint"
            out["cases"].append(row)
            print("%d. %-58s %s" % (c["n"], c["name"], "  ".join("%s=%s" % (k, row["readers"][k]["verdict"]) for k, _ in READERS)))
        finally:
            app.stop()
    out["first_answer"] = first
    out["tally"] = {k: {vd: sum(1 for c in out["cases"] if c["readers"][k]["verdict"] == vd) for vd in ("right", "wrong", "withheld", "withheld, though still true")} for k, _ in READERS}
    out["app_checks_held"] = "%d of %d" % (sum(1 for a in out["app_checks"] if a["held"]), len(out["app_checks"]))
    json.dump(out, open(os.path.join(HERE, "results.json"), "w"), indent=1)
    print(json.dumps(out["tally"]))
    print("app checks held:", out["app_checks_held"])
    return 0 if all(a["held"] for a in out["app_checks"]) else 1


if __name__ == "__main__":
    sys.exit(main())
