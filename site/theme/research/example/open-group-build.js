/* Open group: a purchasing group that is only an agreement.
 *
 * A proof, not a product. It uses the published Universal Paper language as it stands:
 * five of the 16 library Terms, the three event kinds, and Mandates. It adds no Term, no event
 * kind, no role and no field.
 *
 * All parties, keys, prices and dates are made up. The keys come from public seeds so that anyone
 * can rebuild this file byte for byte. They are not secret and must never be used for anything real.
 *
 * buildOpenGroup(UP, TERMS) returns { bundle, report }.
 */
function buildOpenGroup(UP, TERMS) {
  "use strict";
  var SPEC = UP.SPEC, H = UP.contentHash;
  var T = {}; TERMS.forEach(function (t) { T[t.id] = t; });
  var USED = ["UP:Fixed-Term", "UP:Tiers", "UP:Termination-Convenience", "UP:Participation", "UP:Tier-Selection"];
  var DEF = {}; USED.forEach(function (id) { DEF[id] = H(T[id]); });

  /* ---- Who is who. Every key is an example. ---- */
  function key(seed) { return UP.Key.fromSeed("open-group:" + seed); }
  var founder = key("founder"), clerk = key("clerk"), supplier = key("supplier"), desk = key("supplier-desk");
  var NAMES = {};
  var GROUP = "Hypothetical Open Buying Circle", SUPPLIER = "Example Supply Co.";
  NAMES[founder.public] = GROUP; NAMES[supplier.public] = SUPPLIER;
  NAMES[clerk.public] = "Admitting agent of the circle"; NAMES[desk.public] = "Offer desk agent of the supplier";
  var WORDS = ["One", "Two", "Three", "Four", "Five", "Six", "Seven"];
  var members = WORDS.map(function (w, i) {
    var k = key("member-" + (i + 1)), name = "Hypothetical Clinic " + w;
    NAMES[k.public] = name;
    return { key: k, name: name };
  });

  /* ---- The offer ---- */
  var ITEM = { scheme: "GTIN", id: "00000000000017" };
  var YEAR_START = "2027-01-01T00:00:00Z", YEAR_END = "2028-01-01T00:00:00Z";
  var TIERS = [
    { name: "A", conditions: "Hypothetical: five or more participations are in force under this agreement" },
    { name: "B", conditions: "Hypothetical: three or more participations are in force under this agreement" },
    { name: "C", conditions: "Hypothetical: any participating Member" }
  ];
  function usd(v) { return { value: v, currency: "USD" }; }
  var PRICES = [{ item: ITEM, by: { A: usd("9.10"), B: usd("9.40"), C: usd("9.80") } }];
  function clause(n, term, params) { return { n: n, term: term, def: DEF[term], params: params }; }
  function party(role, k) { return { role: role, party: { key: k.public, name: NAMES[k.public] } }; }
  function master(prices, label) {
    return {
      type: "Agreement", spec: SPEC, label: label || "Open offer (hypothetical)",
      parties: [party("aggregator", founder), party("supplier", supplier)],
      clauses: [
        clause("term", "UP:Fixed-Term", { start: YEAR_START, end: YEAR_END }),
        clause("tiers", "UP:Tiers", { tiers: TIERS, prices: prices }),
        clause("exit", "UP:Termination-Convenience", { holders: ["supplier"], notice: { unit: "day", count: 90 } })
      ]
    };
  }
  function participation(m, parent, start, initial, noticeDays) {
    return {
      type: "Agreement", spec: SPEC, label: "Participation of " + m.name,
      parties: [party("aggregator", founder), party("member", m.key), party("supplier", supplier)],
      clauses: [
        clause("participation", "UP:Participation", { parent: parent }),
        clause("tier", "UP:Tier-Selection", { tiers_clause: "tiers", initial: initial, effective: "on-ack" }),
        clause("term", "UP:Fixed-Term", { start: start, end: YEAR_END }),
        clause("exit", "UP:Termination-Convenience", { holders: ["member"], notice: { unit: "day", count: noticeDays || 30 } })
      ]
    };
  }

  /* ---- The bundle, built one event at a time. After each event the engine is asked what it makes of it. ---- */
  var data = { type: "Bundle", spec: SPEC, terms: USED.map(function (id) { return T[id]; }), mandates: [], chains: [] };
  var log = [];
  function evaluator() { return new UP.Evaluator(new UP.Bundle(data)); }
  function cidOf(pos) { return H(data.chains[pos][0]); }
  function stateOf(pos) { return evaluator().stateAt(cidOf(pos)); }
  function record(pos, E, what, who) {
    var isNew = pos === null;
    if (isNew) { data.chains.push([E]); pos = data.chains.length - 1; } else data.chains[pos].push(E);
    var steps = evaluator().run(cidOf(pos)), st = steps[steps.length - 1];
    var failed = st.checks.filter(function (c) { return !c.passed; })[0];
    log.push({
      at: E.at, chain: pos, kind: E.kind, event: H(E), who: who, what: what, accepted: st.accepted,
      checks: st.checks.length, reason: st.accepted ? "" : (failed ? failed.reason : st.reason), rule: failed ? failed.rule : ""
    });
    return { pos: pos, accepted: st.accepted, event: H(E) };
  }
  function next(pos, kind, at, by, body) {
    var S = stateOf(pos);
    return { type: "Event", spec: SPEC, kind: kind, at: at, by: by.public, chain: S.chain, prev: H(S), body: body };
  }
  function signedBy(E, k) { return UP.attach(E, k.signObj(E)); }
  function signedByAgent(E, agent, mandate) { return UP.attach(E, agent.signObj(E, H(mandate))); }
  function note(at, who, what) { log.push({ at: at, chain: null, kind: "none", who: who, what: what, accepted: null, reason: "", rule: "" }); }

  /* 1. The supplier publishes the offer. The founder signs it. That is the founder's first signature. */
  var g0 = { type: "Event", spec: SPEC, kind: "propose", at: "2026-12-01T15:00:00Z", by: supplier.public, body: { agreement: master(PRICES) } };
  var M = record(null, signedBy(g0, supplier), "Publishes the open offer: one item, three price tiers by the number of members in force", SUPPLIER).pos;
  record(M, signedBy(next(M, "accept", "2026-12-02T10:00:00Z", founder, { target: cidOf(M) }), founder),
    "Signs the offer. The first of the founder's two signatures", GROUP);
  var MASTER = cidOf(M);

  /* 2. The founder's second and last signature: a Mandate. From here on nobody needs the founder's key.
        The Mandate lets one agent do one thing: sign a member in, on these terms and no others, until July 1. */
  var JOIN_TERMS = {
    "UP:Participation": { parent: { "in": [MASTER] } },
    "UP:Tier-Selection": { tiers_clause: { "in": ["tiers"] }, initial: { "in": ["A", "B", "C"] }, effective: { "in": ["on-ack"] } },
    "UP:Fixed-Term": { start: { any: true }, end: { "in": [YEAR_END] } },
    "UP:Termination-Convenience": { holders: { "in": [["member"]] }, notice: { max_period: { unit: "day", count: 60 } } }
  };
  function mandate(principal, agent, notBefore, expires, scope) {
    var m = { type: "Mandate", spec: SPEC, principal: principal.public, agent: agent.public, not_before: notBefore, expires: expires, scope: scope };
    m = UP.attach(m, principal.signObj(m));
    data.mandates.push(m);
    return m;
  }
  var charter = mandate(founder, clerk, "2026-12-02T10:00:00Z", "2027-07-01T00:00:00Z",
    { kinds: ["accept"], roles: ["aggregator"], terms: JOIN_TERMS });
  note("2026-12-02T10:05:00Z", GROUP, "Signs one Mandate for an admitting agent, good until July 1, 2027. The second and last of the founder's signatures");
  /* The supplier lets its own agent admit members and acknowledge tiers. Its own key stays in its own hands. */
  var deskMandate = mandate(supplier, desk, "2026-12-02T10:00:00Z", YEAR_END, {
    kinds: ["accept"], roles: ["supplier"], terms: JOIN_TERMS,
    claims: { "UP:Tier-Selection/selects": { option: { "in": ["A", "B", "C"] }, basis: { any: true } } }
  });
  note("2026-12-02T10:06:00Z", SUPPLIER, "Signs one Mandate for its offer desk agent, good until the offer ends");

  /* ---- What the agents go by. This part is NOT in the language: the engine does not count members.
          Anyone can recount from the same record, and the supplier's agent does before it signs. ---- */
  var parts = [];                                   // { m, pos }
  function inForce(t) {
    var ev = evaluator();
    return parts.filter(function (p) { return ev.status(cidOf(p.pos), t) === "active"; }).length;
  }
  var RANK = { C: 0, B: 1, A: 2 };
  function earned(count) { return count >= 5 ? "A" : count >= 3 ? "B" : "C"; }
  function plus(at, minutes) { return new Date(Date.parse(at) + minutes * 60000).toISOString().replace(".000Z", "Z"); }
  function day(at) { return at.slice(0, 10) + "T00:00:00Z"; }

  /* A member joins: one signature of its own. Two agents answer. */
  function join(i, at, initial, opts) {
    opts = opts || {};
    var m = members[i];
    var g = { type: "Event", spec: SPEC, kind: "propose", at: at, by: m.key.public, body: { agreement: participation(m, MASTER, day(at), initial, opts.noticeDays) } };
    var r = record(null, signedBy(g, m.key), "Asks to join, at tier " + initial + (opts.say ? ". " + opts.say : ""), m.name), pos = r.pos;
    var a1 = record(pos, signedByAgent(next(pos, "accept", plus(at, 1), founder, { target: cidOf(pos) }), clerk, charter),
      "Admits " + m.name + " for the circle", NAMES[clerk.public]);
    if (!a1.accepted) return { pos: pos, joined: false };
    var count = inForce(plus(at, 2)) + 1;
    if (RANK[initial] > RANK[earned(count)]) { note(plus(at, 2), NAMES[desk.public], "Does not admit " + m.name + ": tier " + initial + " is not earned with " + count + " in force"); return { pos: pos, joined: false }; }
    var a2 = record(pos, signedByAgent(next(pos, "accept", plus(at, 2), supplier, { target: cidOf(pos) }), desk, deskMandate),
      "Admits " + m.name + " for the supplier, after counting " + count + " in force", NAMES[desk.public]);
    if (a2.accepted) parts.push({ m: m, pos: pos });
    return { pos: pos, joined: a2.accepted };
  }
  /* A member says a tier is earned. The supplier's agent recounts, and acknowledges only if it is. */
  var waiting = [];                                 // claims not yet acknowledged
  function claim(i, at, option) {
    var p = parts.filter(function (x) { return x.m === members[i]; })[0];
    var basis = "Hypothetical basis: " + inForce(at) + " participations in force under " + MASTER.slice(0, 15);
    var E = signedBy(next(p.pos, "attest", at, p.m.key, { claim: { type: "UP:Tier-Selection/selects", clause: "tier", data: { option: option, basis: basis } } }), p.m.key);
    var r = record(p.pos, E, "Says tier " + option + " is earned", p.m.name);
    return consider({ p: p, option: option, target: r.event }, plus(at, 1));
  }
  function consider(c, at) {
    var count = inForce(at);
    if (RANK[c.option] > RANK[earned(count)]) {
      note(at, NAMES[desk.public], "Does not acknowledge tier " + c.option + " for " + c.p.m.name + ": " + count + " in force. The claim stays on the record with no effect");
      waiting.push(c); return false;
    }
    record(c.p.pos, signedByAgent(next(c.p.pos, "accept", at, supplier, { target: c.target }), desk, deskMandate),
      "Acknowledges tier " + c.option + " for " + c.p.m.name + ", after counting " + count + " in force", NAMES[desk.public]);
    return true;
  }
  function reconsider(at) { var w = waiting; waiting = []; w.forEach(function (c, n) { consider(c, plus(at, n)); }); }

  /* ---- What every party computes from the record at a moment ---- */
  var views = [];
  function view(at, title) {
    var ev = evaluator(), snap = UP.snapshot(ev, at), rows = [];
    parts.forEach(function (p) {
      var c = snap.chains[p.pos];
      rows.push({ member: p.m.name, status: c.status, tier: c.selections ? c.selections[p.m.key.public] : null, price: c.prices && c.prices[0] ? c.prices[0].price : null, state: c.state_hash });
    });
    views.push({ at: at, title: title, master: snap.chains[M].status, in_force: inForce(at), members: rows });
  }

  /* 3. The year. */
  join(0, "2027-01-05T09:00:00Z", "C");
  join(1, "2027-01-19T09:00:00Z", "C");
  view("2027-01-19T12:00:00Z", "Two members");
  claim(1, "2027-01-20T10:00:00Z", "B");                              // too early: two in force
  /* The limit, tested and not assumed: had the supplier's agent acknowledged this claim anyway, the engine would
     have let it through. The engine checks who signed and within what bounds. It does not count members. */
  var early = waiting[0];
  var slip = UP.simulate(data, [{ kind: "accept", at: "2027-01-20T10:01:00Z", by: supplier.public, chain: early.p.pos,
    agent: { key: desk.public, mandate: H(deskMandate) }, body: { target: early.target } }], "2027-01-21T00:00:00Z");
  var limit = {
    question: "With two members in force, would the engine stop an acknowledgment of tier B?",
    engine_accepts: slip.steps[0].accepted,
    tier_would_be: slip.final.chains[early.p.pos].selections[early.p.m.key.public],
    in_force: inForce("2027-01-20T10:01:00Z")
  };
  view("2027-01-21T00:00:00Z", "A claim made too early changes nothing");
  join(2, "2027-02-09T09:00:00Z", "C");
  reconsider("2027-02-09T09:10:00Z");                                 // the earlier claim is now true
  claim(0, "2027-02-09T09:20:00Z", "B");
  claim(2, "2027-02-09T09:30:00Z", "B");
  view("2027-02-10T00:00:00Z", "Three members: the price steps down for all three");
  join(3, "2027-03-02T09:00:00Z", "B");
  view("2027-03-03T00:00:00Z", "Four members");

  /* The supplier asks to raise the prices. A proposal is allowed. Nobody can sign it for the circle. */
  var S0 = stateOf(M);
  var raised = [{ item: ITEM, by: { A: usd("9.60"), B: usd("9.90"), C: usd("10.30") } }];
  var amend = next(M, "propose", "2027-03-10T09:00:00Z", supplier, { agreement: master(raised, "Open offer, with raised prices (hypothetical)"), supersedes: S0.agreement, expires: "2027-03-24T00:00:00Z" });
  var am = record(M, signedBy(amend, supplier), "Proposes the same offer at higher prices, open for two weeks", SUPPLIER);
  record(M, signedByAgent(next(M, "accept", "2027-03-11T09:00:00Z", founder, { target: am.event }), clerk, charter),
    "Tries to sign the higher prices for the circle", NAMES[clerk.public]);

  /* A clinic asks to join on terms the Mandate does not allow: 180 days' notice to leave. */
  join(5, "2027-03-16T09:00:00Z", "B", { noticeDays: 180, say: "It wants 180 days' notice to leave. The Mandate allows 60 at most" });

  join(4, "2027-04-06T09:00:00Z", "A");                               // the fifth member
  claim(0, "2027-04-06T09:20:00Z", "A");
  claim(1, "2027-04-06T09:30:00Z", "A");
  claim(2, "2027-04-06T09:40:00Z", "A");
  claim(3, "2027-04-06T09:50:00Z", "A");
  view("2027-04-07T00:00:00Z", "Five members: the price steps down again");

  /* After July 1 the Mandate has run out. No one can be signed in, and no one can widen it. */
  join(6, "2027-07-12T09:00:00Z", "A", { say: "The admitting agent's Mandate ended on July 1" });
  view("2027-08-01T00:00:00Z", "August: closed to new members, unchanged for the five");

  /* ---- A what-if, never signed: the supplier withdraws the offer on October 1. ---- */
  var whatIf = UP.simulate(data, [{ kind: "attest", at: "2027-10-01T00:00:00Z", by: supplier.public, chain: M, body: { claim: { type: "UP:Termination-Convenience/notice", clause: "exit", data: {} } } }], "2027-12-31T00:00:00Z");
  var wf = whatIf.final.chains;
  var withdrawn = { notice: "2027-10-01T00:00:00Z", asked_at: "2027-12-31T00:00:00Z", master: wf[M].status, members: parts.map(function (p) { return { member: p.m.name, status: wf[p.pos].status }; }) };

  /* ---- A second shape, tested separately and not part of the bundle: no founder at all.
          The supplier holds both the aggregator and the supplier role, so the offer needs one signature. ---- */
  var solo = master(PRICES, "Open offer held by the supplier alone (hypothetical)");
  solo.parties = [party("aggregator", supplier), party("supplier", supplier)];
  var soloGenesis = signedBy({ type: "Event", spec: SPEC, kind: "propose", at: "2026-12-01T15:00:00Z", by: supplier.public, body: { agreement: solo } }, supplier);
  var soloJoin = participation(members[0], H(soloGenesis), "2027-01-05T00:00:00Z", "C");
  soloJoin.parties = [party("aggregator", supplier), party("member", members[0].key), party("supplier", supplier)];
  var soloP = signedBy({ type: "Event", spec: SPEC, kind: "propose", at: "2027-01-05T09:00:00Z", by: members[0].key.public, body: { agreement: soloJoin } }, members[0].key);
  var soloData = { type: "Bundle", spec: SPEC, terms: data.terms, mandates: [], chains: [[soloGenesis], [soloP]] };
  var sev = new UP.Evaluator(new UP.Bundle(soloData));
  var sS = sev.stateAt(H(soloP));
  var soloAccept = signedBy({ type: "Event", spec: SPEC, kind: "accept", at: "2027-01-05T09:02:00Z", by: supplier.public, chain: sS.chain, prev: H(sS), body: { target: H(soloP) } }, supplier);
  soloData.chains[1].push(soloAccept);
  sev = new UP.Evaluator(new UP.Bundle(soloData));
  var soloSteps = sev.run(H(soloP));
  var variant = {
    shape: "The supplier holds both the aggregator and the supplier role",
    offer_issues: UP.agreementIssues(new UP.Bundle(soloData), solo).map(function (i) { return i.join(": "); }),
    offer_status: sev.status(H(soloGenesis), "2027-01-06T00:00:00Z"),
    offer_signatures_needed: 1,
    join_accepted: soloSteps.every(function (st) { return st.accepted; }),
    member_status: sev.status(H(soloP), "2027-01-06T00:00:00Z"),
    member_price: sev.price(H(soloP), ITEM, "2027-01-06T00:00:00Z")
  };

  /* ---- Final check of the whole bundle, from nothing, the way a stranger would run it. ---- */
  var ev = evaluator(), chains = [];
  data.chains.forEach(function (c, pos) {
    var cid = H(c[0]), steps = ev.run(cid), S = ev.stateAt(cid);
    chains.push({
      chain: pos, id: cid, label: c[0].body.agreement.label, events: c.length,
      accepted: steps.filter(function (s) { return s.accepted; }).length,
      rejected: steps.filter(function (s) { return !s.accepted; }).length,
      status_at_end: ev.status(cid, "2027-08-01T00:00:00Z"), state_hash: S ? H(S) : null
    });
  });
  var founderSigs = 0, founderAgentSigs = 0;
  data.chains.forEach(function (c) { c.forEach(function (E) { (E.sigs || []).forEach(function (s) { if (s.key === founder.public) founderSigs++; if (s.key === clerk.public) founderAgentSigs++; }); }); });
  data.mandates.forEach(function (m) { m.sigs.forEach(function (s) { if (s.key === founder.public) founderSigs++; }); });

  return {
    bundle: data,
    variant_bundle: soloData,
    report: {
      spec: SPEC, bundle_hash: H(data),
      terms_used: USED.map(function (id) { return { id: id, def: DEF[id] }; }),
      keys: Object.keys(NAMES).map(function (k) { return { key: k, name: NAMES[k] }; }),
      master: MASTER, charter: H(charter), desk_mandate: H(deskMandate),
      founder_signatures: founderSigs, admitting_agent_signatures: founderAgentSigs,
      log: log, views: views, what_if_withdrawn: withdrawn, limit: limit, variant: variant, chains: chains,
      rendered: { offer: UP.renderAgreement(new UP.Bundle(data), master(PRICES)), participation: UP.renderAgreement(new UP.Bundle(data), data.chains[1][0].body.agreement) }
    }
  };
}
