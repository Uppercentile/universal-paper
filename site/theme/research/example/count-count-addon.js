/* Counting add-on: a research prototype. NOT part of the Universal Paper language.
 *
 * The published engine file is loaded unchanged. This file adds two behaviors on top of it,
 * each switched on only by a prototype Term in the agreement itself:
 *
 *   computed  The participation carries Research:Counted-Tier and its parent carries
 *             Research:Counted-Tiers. The member's tier is the tier whose count is met by the
 *             participations in force under the parent at that time. No claim, no acknowledgment.
 *
 *             An answer can say what it counted: EP.counted gives the count and one fingerprint over the chains counted.
 *
 *   guard     The parent carries Research:Guarded-Tiers and the participation carries the published
 *             UP:Tier-Selection. Claims and acknowledgments work as published, but an acknowledgment
 *             is refused when the tier's count is not met at that time.
 *
 * It adds no event kind and no role. It reads nothing that is not in the bundle.
 */
(function () {
  "use strict";
  var EP = UP.Evaluator.prototype, H = UP.contentHash;
  var COUNTED = "Research:Counted-Tiers", GUARDED = "Research:Guarded-Tiers", BY_COUNT = "Research:Counted-Tier";

  function clause(ag, name) { return ((ag && ag.clauses) || []).filter(function (c) { return c.n === name; })[0] || null; }
  function parentOf(ev, ag) {
    var link = UP.clauseForms(ev.b, ag || {}).filter(function (cf) { return cf.kind === "Link"; })[0];
    return link ? link.form.parent : null;
  }
  /* The tiers of the parent's clause, if that clause is set by the given prototype Term. */
  function tiersOf(ev, parent, name, t, termId) {
    var c = clause(ev.agreement(ev.stateAt(parent, t)), name);
    return c && c.term === termId ? c.params.tiers : null;
  }
  /* The tier with the highest count that is met. */
  function earned(tiers, count) {
    var best = null;
    tiers.forEach(function (x) { if (x.min_in_force <= count && (best === null || x.min_in_force > best.min_in_force)) best = x; });
    return best ? best.name : null;
  }

  /* How many participations under this parent are in force at t. Every chain in the bundle is read. */
  EP.inForce = function (parent, t) {
    var self = this, n = 0;
    this.b.chains.forEach(function (events, cid) {
      var ag = self.agreement(self.stateAt(cid, t));
      if (ag && parentOf(self, ag) === parent && self.active(cid, t)) n++;
    });
    return n;
  };

  /* What an answer that rests on a count should carry: the count, and one fingerprint over what was counted.
     The fingerprint is the hash of the sorted list of [chain id, state fingerprint], one pair per participation in force. */
  EP.counted = function (parent, t) {
    var self = this, rows = [];
    this.b.chains.forEach(function (events, cid) {
      var S = self.stateAt(cid, t), ag = self.agreement(S);
      if (ag && parentOf(self, ag) === parent && self.active(cid, t)) rows.push([cid, H(S)]);
    });
    rows.sort(function (a, b) { return a[0] < b[0] ? -1 : a[0] > b[0] ? 1 : 0; });
    return { in_force: rows.length, over: H(rows) };
  };

  /* computed: the tier is read from the count. */
  var selection = EP.selection;
  EP.selection = function (cid, cname, key, t) {
    var ag = this.agreement(this.stateAt(cid, t)), c = clause(ag, cname);
    if (!c || c.term !== BY_COUNT) return selection.call(this, cid, cname, key, t);
    var parent = parentOf(this, ag), tiers = tiersOf(this, parent, c.params.tiers_clause, t, COUNTED);
    return tiers ? earned(tiers, this.inForce(parent, t)) : null;
  };

  /* guard: an acknowledgment of a tier is refused when the count is short.
     The count is taken by a second evaluator that runs without the guard. A chain's events are judged one
     chain at a time, so a guard that asked this evaluator for the count could meet a chain half read. */
  var apply = EP.apply;
  EP.apply = function (S, E) {
    var r = apply.call(this, S, E);
    if (r[0] === null || this._plain) return r;
    var S2 = r[0], eh = H(E), ag = this.agreement(S2), self = this, fail = null;
    Object.keys(S2.facts || {}).forEach(function (cname) {
      ((S2.facts[cname] || {}).claims || []).forEach(function (c) {
        if (fail || c.type !== "UP:Tier-Selection/selects") return;
        var byThis = (c.event === eh && c.acks.length) || c.acks.some(function (a) { return a.event === eh; });
        if (!byThis) return;
        var cl = clause(ag, cname), parent = parentOf(self, ag);
        if (!cl || !parent) return;
        if (!self._count) { self._count = new UP.Evaluator(self.b, Array.from(self.unverified)); self._count._plain = true; }
        var tiers = tiersOf(self._count, parent, cl.params.tiers_clause, E.at, GUARDED);
        if (!tiers) return;
        var tier = tiers.filter(function (x) { return x.name === c.data.option; })[0], n = self._count.inForce(parent, E.at);
        if (tier && n < tier.min_in_force)
          fail = "Research rule, not an axiom: tier " + tier.name + " needs " + tier.min_in_force + " participations in force under the parent agreement. " + n + " are in force at " + E.at + ".";
      });
    });
    if (!fail) return r;
    return [null, r[1].concat([{ id: "tier-count", rule: "Research", passed: false, reason: fail }]), fail];
  };

  UP.COUNT_ADDON = { terms: [COUNTED, GUARDED, BY_COUNT] };
})();
