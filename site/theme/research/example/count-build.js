/* Can the engine count members? A research prototype for Experiment 033.
 *
 * The same made-up year as Experiment 032, built three ways:
 *   published  the language as it stands: a tier is claimed by the member and acknowledged by the supplier
 *   guard      the same, but the engine refuses an acknowledgment when the count is short
 *   computed   no claims and no acknowledgments: the engine reads the tier from the count
 *
 * Then each way is put through the same tests, to see what counting costs.
 * Every party, key, price and date is made up. The keys come from public seeds and must never be used for anything real.
 *
 * buildCount(UP, TERMS, RTERMS) returns { bundles, report }.
 */
function buildCount(UP, TERMS, RTERMS) {
  "use strict";
  var SPEC = UP.SPEC, H = UP.contentHash;
  var T = {}; TERMS.concat(RTERMS).forEach(function (t) { T[t.id] = t; });
  function key(seed) { return UP.Key.fromSeed("open-group:" + seed); }
  var founder = key("founder"), clerk = key("clerk"), supplier = key("supplier"), desk = key("supplier-desk");
  var GROUP = "Hypothetical Open Buying Circle", SUPPLIER = "Example Supply Co.";
  var WORDS = ["One", "Two", "Three", "Four", "Five", "Six", "Seven", "Eight"];
  var ITEM = { scheme: "GTIN", id: "00000000000017" };
  var YEAR_START = "2027-01-01T00:00:00Z", YEAR_END = "2028-01-01T00:00:00Z";
  function usd(v) { return { value: v, currency: "USD" }; }
  var PRICES = [{ item: ITEM, by: { A: usd("9.10"), B: usd("9.40"), C: usd("9.80") } }];
  var RANK = { C: 0, B: 1, A: 2 };
  function earnedBy(count) { return count >= 5 ? "A" : count >= 3 ? "B" : "C"; }
  function plus(at, minutes) { return new Date(Date.parse(at) + minutes * 60000).toISOString().replace(".000Z", "Z"); }
  function day(at) { return at.slice(0, 10) + "T00:00:00Z"; }

  function Run(mode, opt) {
    opt = opt || {};
    var until = opt.until || "9999";
    var TIERS_TERM = mode === "published" ? "UP:Tiers" : mode === "guard" ? "Research:Guarded-Tiers" : "Research:Counted-Tiers";
    var SEL_TERM = mode === "computed" ? "Research:Counted-Tier" : "UP:Tier-Selection";
    var USED = ["UP:Fixed-Term", TIERS_TERM, "UP:Termination-Convenience", "UP:Participation", SEL_TERM];
    var DEF = {}; USED.forEach(function (id) { DEF[id] = H(T[id]); });
    var NAMES = {};
    NAMES[founder.public] = GROUP; NAMES[supplier.public] = SUPPLIER;
    NAMES[clerk.public] = "Admitting agent of the circle"; NAMES[desk.public] = "Offer desk agent of the supplier";
    var members = WORDS.map(function (w, i) {
      var k = key("member-" + (i + 1)), name = "Hypothetical Clinic " + (opt.sameName ? "One" : w);
      NAMES[k.public] = name;
      return { key: k, name: name, word: w };
    });
    var TIERS = mode === "published" ? [
      { name: "A", conditions: "Hypothetical: five or more participations are in force under this agreement" },
      { name: "B", conditions: "Hypothetical: three or more participations are in force under this agreement" },
      { name: "C", conditions: "Hypothetical: any participating Member" }
    ] : [
      { name: "A", conditions: "Hypothetical: the full group", min_in_force: 5 },
      { name: "B", conditions: "Hypothetical: a small group", min_in_force: 3 },
      { name: "C", conditions: "Hypothetical: any participating Member", min_in_force: 1 }
    ];
    function clause(n, term, params) { return { n: n, term: term, def: DEF[term], params: params }; }
    function party(role, k) { return { role: role, party: { key: k.public, name: NAMES[k.public] } }; }
    function master(prices, label) {
      return { type: "Agreement", spec: SPEC, label: label || "Open offer (hypothetical)", parties: [party("aggregator", founder), party("supplier", supplier)],
        clauses: [clause("term", "UP:Fixed-Term", { start: YEAR_START, end: YEAR_END }), clause("tiers", TIERS_TERM, { tiers: TIERS, prices: prices }),
          clause("exit", "UP:Termination-Convenience", { holders: ["supplier"], notice: { unit: "day", count: 90 } })] };
    }
    function participation(m, parent, start, initial, noticeDays) {
      return { type: "Agreement", spec: SPEC, label: "Participation of " + m.name + (opt.sameName ? " (key " + m.word + ")" : ""),
        parties: [party("aggregator", founder), party("member", m.key), party("supplier", supplier)],
        clauses: [clause("participation", "UP:Participation", { parent: parent }),
          mode === "computed" ? clause("tier", SEL_TERM, { tiers_clause: "tiers" }) : clause("tier", SEL_TERM, { tiers_clause: "tiers", initial: initial, effective: "on-ack" }),
          clause("term", "UP:Fixed-Term", { start: start, end: YEAR_END }),
          clause("exit", "UP:Termination-Convenience", { holders: ["member"], notice: { unit: "day", count: noticeDays || 30 } })] };
    }

    var data = { type: "Bundle", spec: SPEC, terms: USED.map(function (id) { return T[id]; }), mandates: [], chains: [] };
    var log = [], memo = null;
    function evaluator() { if (!memo) memo = new UP.Evaluator(new UP.Bundle(data)); return memo; }
    function cidOf(pos) { return H(data.chains[pos][0]); }
    function stateOf(pos) { return evaluator().stateAt(cidOf(pos)); }
    function record(pos, E, what, who) {
      if (pos === null) { data.chains.push([E]); pos = data.chains.length - 1; } else data.chains[pos].push(E);
      memo = null;
      var steps = evaluator().run(cidOf(pos)), st = steps[steps.length - 1];
      var failed = st.checks.filter(function (c) { return !c.passed; })[0];
      log.push({ at: E.at, chain: pos, kind: E.kind, event: H(E), who: who, what: what, accepted: st.accepted, reason: st.accepted ? "" : (failed ? failed.reason : st.reason), rule: failed ? failed.rule : "" });
      return { pos: pos, accepted: st.accepted, event: H(E) };
    }
    function next(pos, kind, at, by, body) { var S = stateOf(pos); return { type: "Event", spec: SPEC, kind: kind, at: at, by: by.public, chain: S.chain, prev: H(S), body: body }; }
    function signedBy(E, k) { return UP.attach(E, k.signObj(E)); }
    function signedByAgent(E, agent, mandate) { return UP.attach(E, agent.signObj(E, H(mandate))); }
    function note(at, who, what) { log.push({ at: at, chain: null, kind: "none", who: who, what: what, accepted: null, reason: "", rule: "" }); }

    var g0 = { type: "Event", spec: SPEC, kind: "propose", at: "2026-12-01T15:00:00Z", by: supplier.public, body: { agreement: master(PRICES) } };
    var M = record(null, signedBy(g0, supplier), "Publishes the open offer", SUPPLIER).pos;
    record(M, signedBy(next(M, "accept", "2026-12-02T10:00:00Z", founder, { target: cidOf(M) }), founder), "Signs the offer", GROUP);
    var MASTER = cidOf(M);
    var JOIN_TERMS = { "UP:Participation": { parent: { "in": [MASTER] } }, "UP:Fixed-Term": { start: { any: true }, end: { "in": [YEAR_END] } },
      "UP:Termination-Convenience": { holders: { "in": [["member"]] }, notice: { max_period: { unit: "day", count: 60 } } } };
    JOIN_TERMS[SEL_TERM] = mode === "computed" ? { tiers_clause: { "in": ["tiers"] } }
      : { tiers_clause: { "in": ["tiers"] }, initial: { "in": ["A", "B", "C"] }, effective: { "in": ["on-ack"] } };
    function mandate(principal, agent, notBefore, expires, scope) {
      var m = { type: "Mandate", spec: SPEC, principal: principal.public, agent: agent.public, not_before: notBefore, expires: expires, scope: scope };
      m = UP.attach(m, principal.signObj(m)); data.mandates.push(m); memo = null; return m;
    }
    var charter = mandate(founder, clerk, "2026-12-02T10:00:00Z", "2027-07-01T00:00:00Z", { kinds: ["accept"], roles: ["aggregator"], terms: JOIN_TERMS });
    var deskScope = { kinds: ["accept"], roles: ["supplier"], terms: JOIN_TERMS };
    if (mode !== "computed") deskScope.claims = { "UP:Tier-Selection/selects": { option: { "in": ["A", "B", "C"] }, basis: { any: true } } };
    var deskMandate = mandate(supplier, desk, "2026-12-02T10:00:00Z", YEAR_END, deskScope);

    var parts = [];
    function inForce(t) { var ev = evaluator(); return parts.filter(function (p) { return ev.status(cidOf(p.pos), t) === "active"; }).length; }
    function join(i, at, initial, o) {
      if (at > until) return null;
      o = o || {};
      var m = members[i];
      var g = { type: "Event", spec: SPEC, kind: "propose", at: at, by: m.key.public, body: { agreement: participation(m, MASTER, day(at), initial, o.noticeDays) } };
      var pos = record(null, signedBy(g, m.key), "Asks to join", m.name).pos;
      var a1 = record(pos, signedByAgent(next(pos, "accept", plus(at, 1), founder, { target: cidOf(pos) }), clerk, charter), "Admits " + m.name + " for the circle", NAMES[clerk.public]);
      if (!a1.accepted) return { pos: pos, joined: false };
      if (mode !== "computed" && RANK[initial] > RANK[earnedBy(inForce(plus(at, 2)) + 1)]) return { pos: pos, joined: false };
      var a2 = record(pos, signedByAgent(next(pos, "accept", plus(at, 2), supplier, { target: cidOf(pos) }), desk, deskMandate), "Admits " + m.name + " for the supplier", NAMES[desk.public]);
      if (a2.accepted) parts.push({ m: m, pos: pos });
      return { pos: pos, joined: a2.accepted };
    }
    var waiting = [];
    function acknowledge(c, at) {
      return record(c.p.pos, signedByAgent(next(c.p.pos, "accept", at, supplier, { target: c.target }), desk, deskMandate), "Acknowledges tier " + c.option + " for " + c.p.m.name, NAMES[desk.public]);
    }
    function claim(i, at, option, force) {
      if (at > until || mode === "computed") return;
      var p = parts.filter(function (x) { return x.m === members[i]; })[0];
      var basis = "Hypothetical basis: " + inForce(at) + " participations in force under " + MASTER.slice(0, 15);
      var E = signedBy(next(p.pos, "attest", at, p.m.key, { claim: { type: "UP:Tier-Selection/selects", clause: "tier", data: { option: option, basis: basis } } }), p.m.key);
      var c = { p: p, option: option, target: record(p.pos, E, "Says tier " + option + " is earned", p.m.name).event };
      if (opt.withhold) { note(plus(at, 1), NAMES[desk.public], "Does not answer"); return; }
      if (force) { acknowledge(c, plus(at, 1)); return; }
      consider(c, plus(at, 1));
    }
    function consider(c, at) {
      if (RANK[c.option] > RANK[earnedBy(inForce(at))]) { note(at, NAMES[desk.public], "Does not acknowledge tier " + c.option + " for " + c.p.m.name); waiting.push(c); return; }
      acknowledge(c, at);
    }
    function reconsider(at) { if (at > until || mode === "computed" || opt.withhold) return; var w = waiting; waiting = []; w.forEach(function (c, n) { consider(c, plus(at, n)); }); }

    function view(at) {
      var ev = evaluator(), snap = UP.snapshot(ev, at), rows = [];
      parts.forEach(function (p) {
        var c = snap.chains[p.pos];
        rows.push({ member: p.m.name, word: p.m.word, status: c.status, tier: c.selections ? c.selections[p.m.key.public] : null,
          price: c.prices && c.prices[0] ? c.prices[0].price : null, state: c.state_hash });
      });
      return { at: at, master: snap.chains[M].status, master_state: snap.chains[M].state_hash, in_force: inForce(at), members: rows };
    }

    /* ---- the year ---- */
    join(0, "2027-01-05T09:00:00Z", "C");
    join(1, "2027-01-19T09:00:00Z", "C");
    if (mode === "computed" && opt.earlyAck) {
      /* Nothing to acknowledge. The nearest wrong act is the member claiming the tier outright. */
      var pc = parts[1];
      record(pc.pos, signedBy(next(pc.pos, "attest", "2027-01-20T10:00:00Z", pc.m.key, { claim: { type: SEL_TERM + "/selects", clause: "tier", data: { option: "B", basis: "Hypothetical basis" } } }), pc.m.key),
        "Tries to claim tier B outright", pc.m.name);
    }
    claim(1, "2027-01-20T10:00:00Z", "B", opt.earlyAck);
    join(2, "2027-02-09T09:00:00Z", "C");
    reconsider("2027-02-09T09:10:00Z");
    claim(0, "2027-02-09T09:20:00Z", "B");
    claim(2, "2027-02-09T09:30:00Z", "B");
    join(3, "2027-03-02T09:00:00Z", "B");
    if ("2027-03-10" <= until) {
      var S0 = stateOf(M), raised = [{ item: ITEM, by: { A: usd("9.60"), B: usd("9.90"), C: usd("10.30") } }];
      var amend = next(M, "propose", "2027-03-10T09:00:00Z", supplier, { agreement: master(raised, "Open offer, with raised prices (hypothetical)"), supersedes: S0.agreement, expires: "2027-03-24T00:00:00Z" });
      var am = record(M, signedBy(amend, supplier), "Proposes higher prices", SUPPLIER);
      record(M, signedByAgent(next(M, "accept", "2027-03-11T09:00:00Z", founder, { target: am.event }), clerk, charter), "Tries to sign the higher prices for the circle", NAMES[clerk.public]);
    }
    join(5, "2027-03-16T09:00:00Z", "B", { noticeDays: 180 });
    join(4, "2027-04-06T09:00:00Z", "A");
    claim(0, "2027-04-06T09:20:00Z", "A"); claim(1, "2027-04-06T09:30:00Z", "A"); claim(2, "2027-04-06T09:40:00Z", "A"); claim(3, "2027-04-06T09:50:00Z", "A");
    if (opt.leave && "2027-05-03" <= until) {
      var p5 = parts.filter(function (x) { return x.m === members[4]; })[0];
      record(p5.pos, signedBy(next(p5.pos, "attest", "2027-05-03T09:00:00Z", p5.m.key, { claim: { type: "UP:Termination-Convenience/notice", clause: "exit", data: {} } }), p5.m.key), "Gives 30 days' notice to leave", p5.m.name);
    }
    join(6, "2027-07-12T09:00:00Z", "A");
    if (opt.backdate) {
      /* Signed late, dated early. All three signatures are real; only the dates are in the past. */
      join(7, "2027-01-10T09:00:00Z", "C");
    }

    var ev = evaluator(), chains = [];
    data.chains.forEach(function (c, pos) {
      var cid = H(c[0]), steps = ev.run(cid), S = ev.stateAt(cid);
      chains.push({ chain: pos, id: cid, label: c[0].body.agreement.label, events: c.length, accepted: steps.filter(function (s) { return s.accepted; }).length,
        rejected: steps.filter(function (s) { return !s.accepted; }).length, state_hash: S ? H(S) : null });
    });
    var kinds = {}; log.forEach(function (l) { if (l.accepted !== null) kinds[l.kind] = (kinds[l.kind] || 0) + 1; });
    return {
      mode: mode, data: data, log: log, view: view, parts: parts, M: M, MASTER: MASTER, chains: chains, members: members,
      summary: { mode: mode, bundle_hash: H(data), terms: USED, events: chains.reduce(function (a, c) { return a + c.events; }, 0),
        accepted: chains.reduce(function (a, c) { return a + c.accepted; }, 0), refused: chains.reduce(function (a, c) { return a + c.rejected; }, 0),
        tier_claims: log.filter(function (l) { return /^Says tier/.test(l.what); }).length, tier_acknowledgments: log.filter(function (l) { return /^Acknowledges tier/.test(l.what) && l.accepted; }).length,
        refusals: log.filter(function (l) { return l.accepted === false; }).map(function (l) { return { at: l.at, what: l.what, rule: l.rule, reason: l.reason }; }) }
    };
  }

  var MODES = ["published", "guard", "computed"];
  var SIX = ["2027-01-19T12:00:00Z", "2027-01-21T00:00:00Z", "2027-02-10T00:00:00Z", "2027-03-03T00:00:00Z", "2027-04-07T00:00:00Z", "2027-08-01T00:00:00Z"];
  function one(v, word) { var m = v.members.filter(function (x) { return x.word === word; })[0]; return m ? { tier: m.tier, price: m.price ? m.price.value : null, state: m.state, status: m.status } : null; }
  var years = {}, report = { spec: SPEC, years: {}, tests: {} }, bundles = {};

  /* 1. The year, three ways. */
  MODES.forEach(function (mode) {
    var r = Run(mode); years[mode] = r; bundles["year-" + mode] = r.data;
    report.years[mode] = Object.assign({}, r.summary, { views: SIX.map(r.view), chains: r.chains.map(function (c) { return { chain: c.chain, label: c.label, events: c.events, accepted: c.accepted, rejected: c.rejected, state_hash: c.state_hash }; }) });
  });

  /* 2. A wrong acknowledgment, signed for real: tier B with two members in force. */
  report.tests.wrong_acknowledgment = {};
  MODES.forEach(function (mode) {
    var r = Run(mode, { until: "2027-01-21", earlyAck: true }), last = r.log.filter(function (l) { return l.accepted !== null; }).pop(), v = r.view("2027-01-21T00:00:00Z");
    report.tests.wrong_acknowledgment[mode] = { act: last.what, accepted: last.accepted, rule: last.rule, reason: last.reason, in_force: v.in_force, clinic_two: one(v, "Two") };
    if (mode !== "published") bundles["wrong-ack-" + mode] = r.data;
    if (mode === "guard") {
      /* 6b. The past, for the guard: a participation signed late and dated January 10 makes the count three on January 20. */
      var rb = Run(mode, { until: "2027-01-21", earlyAck: true, backdate: true });
      /* The verdict is read again from the finished record, because the late participation was added after the acknowledgment. */
      var lb = rb.log.filter(function (l) { return /^Acknowledges tier/.test(l.what); })[0], vb = rb.view("2027-01-21T00:00:00Z");
      var evb = new UP.Evaluator(new UP.Bundle(rb.data)), again = evb.run(H(rb.data.chains[lb.chain][0])).filter(function (st) { return H(st.event) === lb.event; })[0];
      report.tests.backdated_join_guard = { event: lb.event, before: { accepted: last.accepted, in_force: v.in_force, clinic_two: one(v, "Two") }, after: { accepted: again.accepted, in_force: vb.in_force, clinic_two: one(vb, "Two") } };
      bundles["backdated-guard"] = rb.data;
    }
  });

  /* 3. An acknowledgment that never comes: three members in force, the supplier's agent does not answer. */
  report.tests.withheld_acknowledgment = {};
  MODES.forEach(function (mode) {
    var r = Run(mode, { until: "2027-02-10", withhold: true }), v = r.view("2027-02-10T00:00:00Z");
    report.tests.withheld_acknowledgment[mode] = { in_force: v.in_force, clinic_one: one(v, "One") };
  });

  /* 4. Does the fingerprint move when the price moves? Clinic One, before and after the third member. */
  report.tests.fingerprint = {};
  MODES.forEach(function (mode) {
    var a = one(report.years[mode].views[1], "One"), b = one(report.years[mode].views[2], "One");
    var ma = report.years[mode].views[1].master_state, mb = report.years[mode].views[2].master_state;
    var evc = new UP.Evaluator(new UP.Bundle(years[mode].data)), ca = evc.counted(years[mode].MASTER, SIX[1]), cb2 = evc.counted(years[mode].MASTER, SIX[2]);
    report.tests.fingerprint[mode] = { price_before: a.price, price_after: b.price, own_fingerprint_moved: a.state !== b.state, offer_fingerprint_moved: ma !== mb, own_before: a.state, own_after: b.state,
      offer_before: ma, offer_after: mb, counted_before: ca, counted_after: cb2, counted_fingerprint_moved: ca.over !== cb2.over };
  });

  /* 5. A holder with part of the record: the offer and Clinic One's own participation, nothing else. */
  report.tests.partial_bundle = {};
  MODES.forEach(function (mode) {
    var r = years[mode], p1 = r.parts[0], AT = "2027-08-01T00:00:00Z";
    var part = { type: "Bundle", spec: SPEC, terms: r.data.terms, mandates: r.data.mandates, chains: [r.data.chains[r.M], r.data.chains[p1.pos]] };
    var ev = new UP.Evaluator(new UP.Bundle(part)), cid = H(part.chains[1][0]), steps = ev.run(cid);
    var full = one(r.view(AT), "One"), refused = steps.filter(function (s) { return !s.accepted; });
    report.tests.partial_bundle[mode] = { full_price: full.price, partial_price: (ev.price(cid, ITEM, AT) || {}).value || null, events: steps.length,
      refused_in_partial: refused.length, refused_in_full: r.chains[p1.pos].rejected, first_reason: refused.length ? refused[0].reason : "" };
    if (mode !== "published") bundles["partial-" + mode] = part;
  });

  /* 6. The past: a participation signed late and dated January 10. What did Clinic One pay on January 21? */
  report.tests.backdated_join = {};
  MODES.forEach(function (mode) {
    var r = Run(mode, { backdate: true }), AT = "2027-01-21T00:00:00Z", before = one(years[mode].view(AT), "One"), v = r.view(AT), after = one(v, "One");
    var joined = r.log.filter(function (l) { return l.at.slice(0, 10) === "2027-01-10" && l.accepted !== null; });
    if (mode === "computed") bundles["backdated-computed"] = r.data;
    report.tests.backdated_join[mode] = { late_events: joined.length, late_events_accepted: joined.filter(function (l) { return l.accepted; }).length,
      in_force_before: years[mode].view(AT).in_force, in_force_after: v.in_force, price_before: before.price, price_after: after.price, own_fingerprint_moved: before.state !== after.state };
  });

  /* 6c. How much of the record one price needs. Chains the engine reads to answer Clinic One's price on August 1. */
  report.tests.chains_read = {};
  MODES.forEach(function (mode) {
    var r = years[mode], ev = new UP.Evaluator(new UP.Bundle(r.data)), seen = {}, stateAt = ev.stateAt;
    ev.stateAt = function (cid, t) { seen[cid] = 1; return stateAt.call(this, cid, t); };
    ev.price(H(r.data.chains[r.parts[0].pos][0]), ITEM, "2027-08-01T00:00:00Z");
    report.tests.chains_read[mode] = { read: Object.keys(seen).length, in_bundle: r.data.chains.length };
  });

  /* 7. A member leaves: Clinic Five gives notice on May 3. What do the other four pay on June 10? */
  report.tests.member_leaves = {};
  MODES.forEach(function (mode) {
    var r = Run(mode, { leave: true }), v = r.view("2027-06-10T00:00:00Z");
    if (mode === "computed") bundles["leaves-computed"] = r.data;
    report.tests.member_leaves[mode] = { in_force: v.in_force, clinic_five: one(v, "Five").status, clinic_one: one(v, "One") };
  });

  /* 8. One clinic, five keys. The engine counts keys. */
  var rs = Run("computed", { until: "2027-04-07", sameName: true }), vs = rs.view("2027-04-07T00:00:00Z");
  report.tests.one_clinic_five_keys = { in_force: vs.in_force, names: vs.members.map(function (m) { return m.member; }).filter(function (n, i, a) { return a.indexOf(n) === i; }), tier: vs.members[0].tier, price: vs.members[0].price.value };

  /* The engine's own wording of the two prototype clauses. */
  var cy = years.computed, cb = new UP.Bundle(cy.data);
  report.rendered = { offer: UP.renderAgreement(cb, cy.data.chains[cy.M][0].body.agreement), participation: UP.renderAgreement(cb, cy.data.chains[cy.parts[0].pos][0].body.agreement),
    guard_offer: UP.renderAgreement(new UP.Bundle(years.guard.data), years.guard.data.chains[years.guard.M][0].body.agreement) };
  report.prototype_terms = RTERMS.map(function (t) { return { id: t.id, def: H(t), issues: UP.termIssues(t) }; });
  /* What this engine, with the add-on, says about every bundle. check/compare.py sets it beside the unchanged Python engine's answers. */
  var DATES = { "wrong-ack-guard": ["2027-01-21T00:00:00Z"], "wrong-ack-computed": ["2027-01-21T00:00:00Z"], "backdated-guard": ["2027-01-21T00:00:00Z"], "backdated-computed": ["2027-01-21T00:00:00Z"],
    "leaves-computed": ["2027-06-10T00:00:00Z"], "partial-guard": ["2027-08-01T00:00:00Z"], "partial-computed": ["2027-08-01T00:00:00Z"] };
  report.addon = {};
  Object.keys(bundles).forEach(function (name) {
    var data = bundles[name], ev = new UP.Evaluator(new UP.Bundle(data)), out = { bundle_hash: H(data), chains: [], at: {} };
    data.chains.forEach(function (c, pos) {
      var cid = H(c[0]), S = ev.stateAt(cid);
      out.chains.push({ chain: pos, label: c[0].body.agreement.label, state_hash: S ? H(S) : null,
        events: ev.run(cid).map(function (st) { return { event_hash: st.event_hash, accepted: st.accepted, reason: st.accepted ? "" : st.reason }; }) });
    });
    (DATES[name] || [SIX[1], SIX[2], SIX[4], SIX[5]]).forEach(function (at) {
      out.at[at] = UP.snapshot(ev, at).chains.map(function (c, pos) {
        var sel = c.selections ? Object.keys(c.selections).map(function (k) { return c.selections[k]; }) : [];
        return { chain: pos, label: c.label, status: c.status, state_hash: c.state_hash, tier: sel.length ? sel[0] : null, price: c.prices && c.prices[0] && c.prices[0].price ? c.prices[0].price.value : null };
      });
    });
    out.counted = {};
    Object.keys(out.at).forEach(function (at) { out.counted[at] = ev.counted(H(data.chains[0][0]), at); });
    report.addon[name] = out;
  });
  /* Can the published Term carry the count? One extra field on a tier, under UP:Tiers as published. */
  var probe = JSON.parse(JSON.stringify(years.published.data.chains[years.published.M][0].body.agreement));
  probe.clauses[1].params.tiers[0].min_in_force = 5;
  report.published_term_with_a_count = UP.agreementIssues(new UP.Bundle(years.published.data), probe);
  report.offer = { published: years.published.MASTER, guard: years.guard.MASTER, computed: years.computed.MASTER };
  return { bundles: bundles, report: report };
}
