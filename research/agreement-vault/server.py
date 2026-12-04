#!/usr/bin/env python3
"""Agreement Vault: a memory for agents that work with Universal Paper agreements.

A folder of Markdown notes that agents read and write through one MCP endpoint, and a dashboard for people.
What a note says about an agreement is never quoted from memory: `vault_recall` asks the engine again.

Research prototype. Not part of the Universal Paper language. Python 3, no packages.
The design follows Engram (https://github.com/rwnalds/engram, MIT): a note carries whether it is still true,
search withholds a retired note and gives the reason, and every write is recorded with its author.
No code was taken from it.

Run:   python3 server.py --vault ./sample-vault --seed      then open http://127.0.0.1:8810/
"""
import argparse, difflib, hashlib, json, os, re, sys, threading, time, urllib.parse, urllib.request
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer

VERSION = "0.1.0"
NOTICE = "Research prototype. Not part of the Universal Paper language."
ENGINE_NOTE = ("The engine at this address is a convenience, not the source. A local engine given the same bundle "
               "and Events must give the same answer and the same state fingerprint.")
WEIGHT = {"authoritative": 3.5, "current": 1, "provisional": 0.55, "superseded": 0.15, "archived": 0.08}
WORDS = {"authoritative": ["locked", "canonical", "source-of-truth", "authoritative"],
         "superseded": ["superseded", "deprecated", "obsolete", "replaced", "retired", "dead"],
         "provisional": ["draft", "proposed", "exploring", "tentative", "wip", "idea"]}
ARCHIVE = ["archive", "archives", "_archive", "trash"]


class Refused(Exception):
    """The vault or the engine turned the request away. The message says why."""


def now_iso():
    return time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime())


def slug(s):
    return re.sub(r"-+", "-", re.sub(r"[^a-z0-9]+", "-", s.lower())).strip("-")[:60] or "note"


class Engine:
    def __init__(self, url):
        self.url, self.calls = url, 0

    def call(self, name, args):
        body = {"jsonrpc": "2.0", "id": 1, "method": "tools/call", "params": {"name": name, "arguments": args}}
        req = urllib.request.Request(self.url, data=json.dumps(body).encode(), headers={
            "content-type": "application/json", "accept": "application/json, text/event-stream", "user-agent": "agreement-vault/" + VERSION})
        try:
            with urllib.request.urlopen(req, timeout=60) as r:
                text = r.read().decode()
        except Exception as e:
            raise Refused("The engine could not be reached: %s" % e)
        self.calls += 1
        if text.lstrip().startswith(("event:", "data:")):
            text = [l[5:].strip() for l in text.splitlines() if l.startswith("data:")][-1]
        res = json.loads(text).get("result") or {}
        out = "".join(c.get("text", "") for c in res.get("content", []))
        if res.get("isError"):
            raise Refused("The engine refused: " + out[:400])
        try:
            return json.loads(out)
        except ValueError:
            return res.get("structuredContent") or out


class Vault:
    def __init__(self, root, engine):
        self.root, self.engine, self.lock = os.path.abspath(root), engine, threading.RLock()
        os.makedirs(os.path.join(self.root, ".vault"), exist_ok=True)
        os.makedirs(os.path.join(self.root, "bundles"), exist_ok=True)

    # ---- files
    def _file(self, path, note=True):
        full = os.path.abspath(os.path.join(self.root, path))
        if not full.startswith(self.root + os.sep) or "/." in "/" + path:
            raise Refused("That path is outside the vault.")
        if note and (not path.endswith(".md") or path.startswith("bundles/")):
            raise Refused("A note is a .md file outside bundles/.")
        return full

    def exists(self, path):
        return os.path.isfile(self._file(path))

    def raw(self, path):
        with open(self._file(path)) as f:
            return f.read()

    @staticmethod
    def parse(text):
        fm, body = {}, text
        if text.startswith("---\n") and "\n---\n" in text:
            head, body = text[4:].split("\n---\n", 1)
            for line in head.splitlines():
                if ": " in line:
                    k, v = line.split(": ", 1)
                    fm[k.strip()] = v.strip().strip('"')
        return fm, body.strip()

    @staticmethod
    def render(fm, body):
        def val(v):
            v = str(v)
            return '"%s"' % v.replace('"', "'") if re.search(r"[\[\]#]|: ", v) else v
        return "---\n" + "".join("%s: %s\n" % (k, val(v)) for k, v in fm.items() if v not in (None, "")) + "---\n" + body.strip() + "\n"

    @staticmethod
    def rev(text):
        return hashlib.sha256(text.encode()).hexdigest()[:12]

    def read(self, path):
        text = self.raw(path)
        fm, body = self.parse(text)
        return fm, body, self.rev(text)

    def _save(self, path, text, by, action, note=""):
        full = self._file(path)
        before = open(full).read() if os.path.isfile(full) else ""
        os.makedirs(os.path.dirname(full), exist_ok=True)
        with open(full, "w") as f:
            f.write(text)
        self._log(by, action, path, before, text, note)

    def _log(self, by, action, path, before="", after="", note=""):
        with open(os.path.join(self.root, ".vault", "history.jsonl"), "a") as f:
            f.write(json.dumps({"at": now_iso(), "by": by, "action": action, "path": path, "note": note, "before": before, "after": after}) + "\n")

    def paths(self):
        out = []
        for dirpath, dirs, files in os.walk(self.root):
            dirs[:] = sorted(d for d in dirs if not d.startswith(".") and d != "bundles")
            out += [os.path.relpath(os.path.join(dirpath, n), self.root) for n in sorted(files) if n.endswith(".md")]
        return out

    # ---- validity
    def authority(self, path, fm, now):
        """Returns (authority, reason to withhold or None). Authority comes from the folder and the frontmatter, never the text."""
        status = fm.get("status", "")
        if path.split("/")[0] in ARCHIVE:
            return "archived", "archived"
        if fm.get("superseded_by") or status in WORDS["superseded"]:
            by = fm.get("superseded_by", "").strip("[]")
            return "superseded", ("superseded by " + by) if by else "superseded"
        until = fm.get("valid_until")
        if until and until[:10] < now[:10]:
            return "superseded", "expired " + until[:10]
        if status in WORDS["authoritative"]:
            return "authoritative", None
        if status in WORDS["provisional"]:
            return "provisional", None
        return "current", None

    def row(self, path, now):
        fm, body, rev = self.read(path)
        auth, reason = self.authority(path, fm, now)
        return {"path": path, "title": fm.get("title") or os.path.basename(path)[:-3], "folder": path.split("/")[0] if "/" in path else "root",
                "type": fm.get("type", ""), "status": fm.get("status", ""), "authority": auth, "reason": reason}, fm, body

    def search(self, query, now, include_invalid=False, limit=20):
        words = [w for w in re.findall(r"[a-z0-9]+", (query or "").lower()) if len(w) > 2]
        hits, excluded = [], []
        for path in self.paths():
            row, fm, body = self.row(path, now)
            text = (row["title"] + " " + body).lower()
            match = sum(text.count(w) for w in words)
            if not match:
                continue
            if row["reason"] and not include_invalid:
                excluded.append({k: row[k] for k in ("path", "title", "folder", "authority", "reason")})
                continue
            lines = [l for l in body.splitlines() if l.strip() and not l.startswith("#")] or body.splitlines()
            line = next((l for l in lines if any(w in l.lower() for w in words)), lines[0] if lines else "")
            hits.append(dict({k: v for k, v in row.items() if v is not None}, score=round(match * WEIGHT[row["authority"]], 2), snippet=line.lstrip("# ")[:160]))
        hits.sort(key=lambda h: -h["score"])
        return {"hits": hits[:limit], "excluded": excluded}

    def live_trace(self, bundle, chain, now, other_than=None):
        for path in self.paths():
            row, fm, _ = self.row(path, now)
            if path != other_than and fm.get("type") == "trace" and fm.get("bundle") == bundle and fm.get("chain") == chain and not row["reason"]:
                return path
        return None

    # ---- writes
    def write(self, path, fm, body, by, base=None, action="write", note=""):
        with self.lock:
            if self.exists(path):
                current = self.rev(self.raw(path))
                if base != current:
                    raise Refused("%s already exists and you have not read this version of it. Read it, then pass its `rev` as `base`." % path)
            if fm.get("type") == "trace":
                other = self.live_trace(fm.get("bundle"), fm.get("chain"), now_iso(), other_than=path)
                if other:
                    raise Refused("%s is already the live note for this agreement. Use vault_remember or vault_supersede, so that one note is retired when the other is added." % other)
            self._save(path, self.render(fm, body), by, action, note)
            return {"path": path, "rev": self.rev(self.raw(path))}

    def supersede(self, old, new, reason, by, fm=None, body=None):
        with self.lock:
            ofm, obody, _ = self.read(old)
            if body is None and not self.exists(new):
                raise Refused("%s does not exist. Pass `body` to create it." % new)
            stem = lambda p: os.path.basename(p)[:-3]
            ofm.update(status="superseded", superseded_by="[[%s]]" % stem(new), superseded_at=now_iso()[:10], superseded_reason=reason or "replaced")
            self._save(old, self.render(ofm, obody), by, "supersede", "retired: " + (reason or "replaced"))
            if body is not None:
                self._save(new, self.render(dict(fm or {}, supersedes="[[%s]]" % stem(old)), body), by, "supersede", "replaces " + old)
            return {"retired": old, "live": new, "reason": reason or "replaced"}

    # ---- bundles and the engine
    def _bundle_file(self, name, kind="json"):
        if not re.fullmatch(r"[a-z0-9][a-z0-9-]*", name or ""):
            raise Refused("A bundle name is lowercase letters, digits and dashes.")
        return os.path.join(self.root, "bundles", "%s.%s" % (name, kind))

    def bundles(self):
        out = []
        for n in sorted(os.listdir(os.path.join(self.root, "bundles"))):
            if n.endswith(".chains.json"):
                name = n[:-12]
                out.append({"name": name, "chains": json.load(open(self._bundle_file(name, "chains.json"))), "hypothetical_events": len(self.hypothetical(name))})
        return out

    def hypothetical(self, name):
        f = self._bundle_file(name, "hypothetical.json")
        return json.load(open(f)) if os.path.isfile(f) else []

    def import_bundle(self, name, by, example=None, bundle=None):
        with self.lock:
            if example:
                bundle = self.engine.call("get_example", {"name": example})
            if not isinstance(bundle, dict):
                raise Refused("Pass `example` (a worked example's name) or `bundle` (the bundle as an object).")
            v = self.engine.call("validate_bundle", {"bundle": bundle})
            if not v.get("valid"):
                raise Refused("The engine does not accept this bundle as valid, so it was not stored.")
            chains = [{"position": c["chain"], "chain": c["chain_id"], "label": c.get("label", "")} for c in v["chains"]]
            text = json.dumps(bundle, indent=1, sort_keys=True)
            with open(self._bundle_file(name), "w") as f:
                f.write(text)
            json.dump(chains, open(self._bundle_file(name, "chains.json"), "w"), indent=1)
            self._log(by, "import bundle", "bundles/%s.json" % name, "", "", "%d chains, %d bytes, sha256 of the file %s" % (len(chains), len(text), hashlib.sha256(text.encode()).hexdigest()[:16]))
            return {"bundle": name, "chains": chains}

    def add_hypothetical(self, name, event, by):
        with self.lock:
            events = self.hypothetical(name) + [event]
            r = self.engine.call("simulate_events", {"bundle": json.load(open(self._bundle_file(name))), "events": events, "at": event.get("at")})
            step = r["steps"][-1]
            if not step["accepted"]:
                raise Refused("The engine does not accept that Event, so it was not added: " + step["reason"])
            json.dump(events, open(self._bundle_file(name, "hypothetical.json"), "w"), indent=1)
            self._log(by, "add hypothetical event", "bundles/%s.hypothetical.json" % name, "", "", "%s at %s. Unsigned." % (event.get("kind"), event.get("at")))
            return {"bundle": name, "hypothetical_events": len(events), "accepted": True}

    def ask(self, name, chain, at=None):
        """The engine's reading of one chain: status, term and state fingerprint. Nothing here comes from a note."""
        if not os.path.isfile(self._bundle_file(name)):
            raise Refused("There is no bundle named %s in this vault." % name)
        index = json.load(open(self._bundle_file(name, "chains.json")))
        pos = next((c["position"] for c in index if chain in (c["chain"], c["position"], str(c["position"]))), None)
        if pos is None:
            raise Refused("That chain is not in bundle %s." % name)
        bundle, events = json.load(open(self._bundle_file(name))), self.hypothetical(name)
        if events:
            r = self.engine.call("simulate_events", {"bundle": bundle, "events": events, "at": at or events[-1]["at"]})
            final, used = r["final"], r["at"]
        else:
            final = self.engine.call("derive_state", dict({"bundle": bundle}, **({"at": at} if at else {})))
            used = final["at"]
        c = final["chains"][pos]
        w = c.get("window") or {}
        return {"label": c.get("label", ""), "chain": index[pos]["chain"], "status": c["status"], "starts": w.get("start"), "ends": w.get("end"),
                "state": c["state_hash"], "at": used, "hypothetical_events": len(events)}

    @staticmethod
    def said(body):
        s, e = re.search(r"^Status: (\S+)", body, re.M), re.search(r"^Ends: (\S+)", body, re.M)
        return {"status": s.group(1) if s else None, "ends": (e.group(1) if e and e.group(1) != "none" else None)}

    def remember(self, name, chain, by, at=None, path=None, expiry=True):
        with self.lock:
            a = self.ask(name, chain, at)
            fm = {"title": a["label"] or "Agreement", "type": "trace", "status": "active", "bundle": name, "chain": a["chain"],
                  "question": "status and term", "asked_at": a["at"], "state": a["state"], "valid_until": a["ends"][:10] if expiry and a["ends"] else None}
            body = "# %s\n\nWhat the engine read at %s. Ask again before relying on it.\n\nStatus: %s\nStarts: %s\nEnds: %s\n" % (fm["title"], a["at"], a["status"], a["starts"] or "none", a["ends"] or "none")
            live = self.live_trace(name, a["chain"], now_iso())
            if live:
                lfm, lbody, _ = self.read(live)
                said = self.said(lbody)
                if lfm.get("state") == a["state"] and said["status"] == a["status"] and said["ends"] == a["ends"]:
                    return {"path": live, "unchanged": True, "answer": a}
            base = path or "agreements/%s.md" % slug(fm["title"])
            path, n = base, 1
            while self.exists(path):
                n += 1
                path = "%s-as-of-%s%s.md" % (base[:-3], a["at"][:10], "" if n == 2 else "-%d" % n)
            if live:
                why = "state fingerprint moved" if lfm.get("state") != a["state"] else "the answer changed"
                self.supersede(live, path, why, by, fm, body)
                return {"path": path, "superseded": live, "reason": why, "answer": a}
            self._save(path, self.render(fm, body), by, "remember", "asked the engine at " + a["at"])
            return {"path": path, "answer": a}

    def recheck(self, path, now, at=None):
        row, fm, body = self.row(path, now)
        fresh = self.ask(fm["bundle"], fm["chain"], at)
        said = self.said(body)
        agrees = said["status"] == fresh["status"] and said["ends"] == fresh["ends"]
        return {"path": path, "title": row["title"], "authority": row["authority"], "withheld": row["reason"], "note_says": said, "note_asked_at": fm.get("asked_at"),
                "engine_says": {"status": fresh["status"], "ends": fresh["ends"], "at": fresh["at"]}, "agrees": agrees,
                "state_in_note": fm.get("state"), "state": fresh["state"], "state_moved": fm.get("state") != fresh["state"],
                "hypothetical_events": fresh["hypothetical_events"], "quote": "%s, %s" % (fresh["status"], ("ends " + fresh["ends"]) if fresh["ends"] else "no end date")}

    def activity(self, limit=40):
        f = os.path.join(self.root, ".vault", "history.jsonl")
        rows = [json.loads(l) for l in open(f)] if os.path.isfile(f) else []
        out = []
        for h in reversed(rows[-limit:]):
            diff = [l for l in difflib.unified_diff(h["before"].splitlines(), h["after"].splitlines(), lineterm="", n=1) if not l.startswith(("---", "+++"))] if h["before"] != h["after"] else []
            out.append({"at": h["at"], "by": h["by"], "action": h["action"], "path": h["path"], "note": h["note"], "new": h["before"] == "" and h["after"] != "",
                        "added": sum(1 for l in diff if l.startswith("+")), "removed": sum(1 for l in diff if l.startswith("-")), "diff": diff})
        return out


# ---- the tools, as MCP sees them
def tools(v):
    S = lambda props, req=(): {"type": "object", "properties": props, "required": list(req)}
    s, b, o = {"type": "string"}, {"type": "boolean"}, {"type": "object"}
    AT = dict(s, description="Read as of this time, a UP Time such as 2027-03-01T00:00:00Z. Omit it and the engine uses the bundle's latest Event, and note expiry uses today's date.")

    def schema(a, who):
        rows = [v.row(p, now_iso())[0] for p in v.paths()]
        return {"notice": NOTICE, "notes": len(rows), "withheld": sum(1 for r in rows if r["reason"]), "bundles": v.bundles(), "weights": WEIGHT, "status_words": WORDS,
                "rules": ["Authority comes from a note's folder and frontmatter, never from its text.",
                          "A note with `superseded_by`, or past its `valid_until`, is withheld from search and listed in `excluded` with the reason.",
                          "A note of type `trace` records what the engine said about one agreement, with the state fingerprint and the time asked about.",
                          "Never quote a trace note as the agreement. Call vault_recall: it asks the engine again and tells you whether the note still agrees.",
                          "When the answer has changed, vault_remember retires the old note and adds the new one in one step."],
                "engine": v.engine.url, "engine_note": ENGINE_NOTE}

    def search(a, who):
        return v.search(a.get("query", ""), a.get("at") or now_iso(), bool(a.get("include_invalid")), int(a.get("limit", 20)))

    def read(a, who):
        row, fm, body = v.row(a["path"], a.get("at") or now_iso())
        out = dict(row, frontmatter=fm, body=body, rev=v.rev(v.raw(a["path"])))
        if row["reason"]:
            out["warning"] = "This note is withheld (%s). It is history, not a current fact." % row["reason"]
        elif fm.get("type") == "trace":
            out["warning"] = "This is what the engine said at %s. Call vault_recall before relying on it." % fm.get("asked_at")
        return out

    def listing(a, who):
        rows = [v.row(p, now_iso())[0] for p in v.paths()]
        return {"notes": [r for r in rows if not a.get("folder") or r["folder"] == a["folder"]], "bundles": v.bundles()}

    def recall(a, who):
        now = a.get("at") or now_iso()
        if a.get("path"):
            paths, excluded = [a["path"]], []
        else:
            sr = v.search(a.get("query", ""), now, True, 8)
            paths, excluded = [h["path"] for h in sr["hits"]], []
        answers, notes = [], []
        for p in paths:
            row, fm, body = v.row(p, now)
            if fm.get("type") == "trace":
                if row["authority"] == "superseded" and fm.get("superseded_by"):
                    excluded.append({"path": p, "reason": row["reason"]})
                    continue
                answers.append(v.recheck(p, now, a.get("at")))
            elif row["reason"]:
                excluded.append({"path": p, "reason": row["reason"]})
            else:
                notes.append(dict(row, snippet=body[:200]))
        return {"at": now, "answers": answers, "notes": notes, "excluded": excluded,
                "how_to_read": "For each answer, quote `engine_says`, with its `state`. `note_says` is what was remembered, and `agrees` says whether it still holds.",
                "engine": v.engine.url, "engine_note": ENGINE_NOTE}

    def check(a, who):
        now = a.get("at") or now_iso()
        rows = []
        for p in v.paths():
            row, fm, _ = v.row(p, now)
            if fm.get("type") == "trace" and not fm.get("superseded_by"):
                rows.append(v.recheck(p, now, a.get("at")))
        return {"at": now, "checked": len(rows), "out_of_date": sum(1 for r in rows if not r["agrees"]), "state_moved": sum(1 for r in rows if r["state_moved"]),
                "notes": rows, "engine": v.engine.url, "engine_note": ENGINE_NOTE}

    def activity(a, who):
        return {"activity": v.activity(int(a.get("limit", 40)))}

    def write(a, who):
        return v.write(a["path"], a.get("frontmatter") or {}, a.get("body", ""), who, a.get("base"))

    def supersede(a, who):
        return v.supersede(a["from"], a["to"], a.get("reason"), who, a.get("frontmatter"), a.get("body"))

    def remember(a, who):
        return v.remember(a["bundle"], a["chain"], who, a.get("at"), a.get("path"), a.get("expiry", True))

    def import_bundle(a, who):
        return v.import_bundle(a["name"], who, a.get("example"), a.get("bundle"))

    def add_event(a, who):
        return v.add_hypothetical(a["bundle"], a["event"], who)

    return [
        ("vault_schema", "read", "Read this first. The vault's rules, its bundles, and how to treat a note about an agreement.", S({}), schema),
        ("vault_search", "read", "Keyword search. Returns `hits` and `excluded`. A retired or expired note is in `excluded` with a `reason`. Ranking is by relevance times authority, not by truth. For a note of type `trace`, do not quote the hit: call vault_recall.", S({"query": s, "at": AT, "include_invalid": b, "limit": {"type": "number"}}, ["query"]), search),
        ("vault_read", "read", "Read one note: frontmatter, body, authority and `rev`. Pass `rev` as `base` to vault_write to change the note.", S({"path": s, "at": AT}, ["path"]), read),
        ("vault_list", "read", "List notes and bundles.", S({"folder": s}), listing),
        ("vault_recall", "read", "Recall what is known about an agreement, and ask the engine again before answering. For each trace note found, returns what the note says, what the engine says now, whether they agree, and the state fingerprint. Quote `engine_says`.", S({"query": s, "path": s, "at": AT}), recall),
        ("vault_check", "read", "Ask the engine again about every live trace note and report which are out of date.", S({"at": AT}), check),
        ("vault_activity", "read", "Who wrote what, newest first, with a diff for each change.", S({"limit": {"type": "number"}}), activity),
        ("vault_write", "write", "Create or change a note. To change an existing note, read it first and pass its `rev` as `base`. A second live trace note for one agreement is refused.", S({"path": s, "frontmatter": o, "body": s, "base": s}, ["path", "body"]), write),
        ("vault_supersede", "write", "Retire one note and name its replacement, in one step. Pass `body` to create the replacement.", S({"from": s, "to": s, "reason": s, "frontmatter": o, "body": s}, ["from", "to"]), supersede),
        ("vault_remember", "write", "Ask the engine about one agreement in a bundle and file the answer as a trace note: status, term, state fingerprint, time asked about, and an expiry date equal to the end of the term. If a live note exists and the answer has changed, it is superseded.", S({"bundle": s, "chain": dict(s, description="ChainId, or position in the bundle"), "at": AT, "path": s, "expiry": b}, ["bundle", "chain"]), remember),
        ("vault_import_bundle", "write", "Store a bundle in the vault so every agent can recompute from the same bytes. Pass `example` (conventional, generative, confidential, overlay, mandate-cap, what-if) or `bundle`. The engine must accept it as valid.", S({"name": s, "example": s, "bundle": o}, ["name"]), import_bundle),
        ("vault_add_hypothetical_event", "write", "Add an unsigned, hypothetical Event to a bundle, to see what would change. The engine must accept it. It is kept apart from the bundle and labeled hypothetical.", S({"bundle": s, "event": o}, ["bundle", "event"]), add_event),
    ]


def seed(v):
    """A sample vault: one worked example, one remembered answer that goes out of date, and a retired note."""
    who = "seed"
    v.import_bundle("conventional", who, example="conventional")
    idx = json.load(open(v._bundle_file("conventional", "chains.json")))
    hospital = next(c for c in idx if "Hospital" in c["label"])
    for c in idx:
        v.remember("conventional", c["chain"], who)
    v.write("decisions/ask-again-before-quoting.md", {"title": "Ask again before quoting an agreement", "type": "decision", "status": "locked"},
            "# Ask again before quoting an agreement\n\nA note about an agreement says where to ask. The engine says what is true.\nBefore an agent states a status, a date or an amount, it calls vault_recall and quotes the engine's answer with the state fingerprint.\n", who)
    v.write("docs/renewal-review-2027.md", {"title": "Renewal review (2027 plan)", "type": "doc", "status": "active"},
            "# Renewal review (2027 plan)\n\nReview the master agreement 120 days before the term ends, so there is time to opt out with 90 days of notice.\n", who)
    v.supersede("docs/renewal-review-2027.md", "docs/renewal-review.md", "the notice period was read from the agreement, not assumed", who,
                {"title": "Renewal review", "type": "doc", "status": "locked"},
                "# Renewal review\n\nReview the master agreement before the last day to opt out. Ask the engine for that day. Do not work it out from memory.\n")
    bundle = json.load(open(v._bundle_file("conventional")))
    member = bundle["chains"][hospital["position"]][3]["by"]
    v.add_hypothetical("conventional", {"chain": hospital["position"], "kind": "attest", "by": member, "at": "2027-05-03T09:00:00Z",
                                        "body": {"claim": {"clause": "exit", "type": "UP:Termination-Convenience/notice", "data": {}}}}, who)


class Handler(BaseHTTPRequestHandler):
    server_version = "AgreementVault/" + VERSION

    def log_message(self, *a):
        pass

    def send(self, code, obj, ctype="application/json"):
        data = obj if isinstance(obj, bytes) else json.dumps(obj).encode()
        self.send_response(code)
        self.send_header("content-type", ctype)
        self.send_header("content-length", str(len(data)))
        self.send_header("cache-control", "no-store")
        self.end_headers()
        self.wfile.write(data)

    def who(self):
        tokens = self.server.tokens
        if tokens is None:
            return {"name": "local", "scope": "write"}
        auth = self.headers.get("authorization", "")
        return tokens.get(auth[7:]) if auth.lower().startswith("bearer ") else None

    def run_tool(self, name, args, who, scope):
        for n, need, _, _, fn in self.server.tools:
            if n == name and (need == "read" or scope == "write"):
                try:
                    return fn(args or {}, who), False
                except Refused as e:
                    return {"refused": str(e)}, True
                except (KeyError, FileNotFoundError) as e:
                    return {"refused": "Missing or not found: %s" % e}, True
        return {"refused": "No such tool for this token: %s" % name}, True

    def do_GET(self):
        url = urllib.parse.urlparse(self.path)
        if url.path == "/":
            return self.send(200, open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "dashboard.html"), "rb").read(), "text/html; charset=utf-8")
        if url.path == "/health":
            return self.send(200, {"ok": True, "service": "agreement-vault", "version": VERSION})
        if url.path == "/api/call":  # the dashboard. Read tools only.
            q = urllib.parse.parse_qs(url.query)
            out, err = self.run_tool(q.get("tool", [""])[0], json.loads(q.get("args", ["{}"])[0]), "dashboard", "read")
            return self.send(400 if err else 200, out)
        self.send(404, {"error": "not found"})

    def do_POST(self):
        if urllib.parse.urlparse(self.path).path != "/mcp":
            return self.send(404, {"error": "not found"})
        who = self.who()
        if who is None:
            return self.send(401, {"error": "A bearer token is required."})
        try:
            msg = json.loads(self.rfile.read(int(self.headers.get("content-length", 0)) or 0) or b"{}")
        except ValueError:
            return self.send(400, {"jsonrpc": "2.0", "id": None, "error": {"code": -32700, "message": "Parse error"}})
        mid, method, params = msg.get("id"), msg.get("method"), msg.get("params") or {}
        ok = lambda result: self.send(200, {"jsonrpc": "2.0", "id": mid, "result": result})
        if method == "initialize":
            return ok({"protocolVersion": params.get("protocolVersion", "2025-03-26"), "capabilities": {"tools": {}},
                       "serverInfo": {"name": "agreement-vault", "version": VERSION}, "instructions": NOTICE + " Call vault_schema first. Never quote a trace note as the agreement: call vault_recall."})
        if method and method.startswith("notifications/"):
            self.send_response(202)
            self.send_header("content-length", "0")
            return self.end_headers()
        if method == "ping":
            return ok({})
        if method == "tools/list":
            return ok({"tools": [{"name": n, "description": d, "inputSchema": sc} for n, need, d, sc, _ in self.server.tools if need == "read" or who["scope"] == "write"]})
        if method == "tools/call":
            out, err = self.run_tool(params.get("name"), params.get("arguments"), who["name"], who["scope"])
            return ok({"content": [{"type": "text", "text": json.dumps(out)}], "structuredContent": out, "isError": err})
        self.send(200, {"jsonrpc": "2.0", "id": mid, "error": {"code": -32601, "message": "Method not found"}})


def main():
    ap = argparse.ArgumentParser(description="Agreement Vault. " + NOTICE)
    ap.add_argument("--vault", required=True, help="the folder of notes")
    ap.add_argument("--port", type=int, default=8810)
    ap.add_argument("--host", default="127.0.0.1")
    ap.add_argument("--engine", default=os.environ.get("UP_ENGINE", "https://mcp.universalpaper.org/mcp"), help="the engine's MCP address. Point it at a local engine to recompute")
    ap.add_argument("--tokens", help='a JSON file: {"<token>": {"name": "agent-a", "scope": "read" or "write"}}. Without it the endpoint is open, so keep the host local')
    ap.add_argument("--seed", action="store_true", help="fill an empty vault with a sample")
    a = ap.parse_args()
    v = Vault(a.vault, Engine(a.engine))
    if a.seed and not v.paths():
        seed(v)
    srv = ThreadingHTTPServer((a.host, a.port), Handler)
    srv.tools, srv.tokens = tools(v), (json.load(open(a.tokens)) if a.tokens else None)
    print("Agreement Vault %s  http://%s:%d/   MCP: POST /mcp   vault: %s   engine: %s" % (VERSION, a.host, a.port, v.root, a.engine), flush=True)
    srv.serve_forever()


if __name__ == "__main__":
    main()
