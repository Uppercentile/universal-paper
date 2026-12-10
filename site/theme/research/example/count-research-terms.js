/* Three prototype Term definitions for Experiment 033. NOT part of the Universal Paper library.
 * Each is a copy of a published Term with the smallest change that lets a tier carry a count.
 * They use only the six published clause forms. What makes them count is count-addon.js. */
window.RESEARCH_TERMS = (function () {
  var SPEC = UP.SPEC;
  var PROV = { drafted_by: "Research prototype for Experiment 033. Not part of the Universal Paper library.", reviewed_by: [], change_note: "Prototype. Not reviewed by counsel from any segment." };
  var TIERS = { type: "[{name: Name, conditions: string, min_in_force: int}]", doc: "The tiers, with descriptive conditions and the number of participations in force each one needs." };
  var PRICES = { type: "[{item: Identifier, by: {<tier>: Amount}}]", doc: "Price of each Item in each tier." };
  var TABLE = [{ form: "Valuation", source: { table: { param: "prices" }, options: { param: "tiers" } } }];
  var HEAD = "The following tiers apply. {{#each tiers}}Tier {{name}}: {{conditions}}. It applies while {{min_in_force}} or more participations are in force under this agreement. {{/each}}" +
    "The price of each Item in each tier is: {{#each prices}}{{item}}: {{by|amount}}. {{/each}}";
  return [
    { type: "TermDefinition", spec: SPEC, id: "Research:Counted-Tiers", title: "Tiered price schedule, set by count", params: { tiers: TIERS, prices: PRICES }, forms: TABLE, claims: {},
      render: HEAD + "A Member's tier at any time is the tier with the highest count that is met at that time. No attestation and no acknowledgment is needed.", provenance: PROV },
    { type: "TermDefinition", spec: SPEC, id: "Research:Guarded-Tiers", title: "Tiered price schedule, acknowledged within a count", params: { tiers: TIERS, prices: PRICES }, forms: TABLE, claims: {},
      render: HEAD + "Whether a Member meets a tier's conditions is established by that Member's attestation and the Supplier's acknowledgment, as set out in the tier selection clause of the Member's participation. " +
        "An acknowledgment is valid only if the tier's count is met when it is given.", provenance: PROV },
    { type: "TermDefinition", spec: SPEC, id: "Research:Counted-Tier", title: "Tier by count", params: { tiers_clause: { type: "Name", doc: "Name of the counted Tiers clause in the parent Agreement." } },
      forms: [{ form: "Selection", options: { from: { link: true, clause: { param: "tiers_clause" } } }, subject: "member", ack: [] }], claims: {},
      render: "The Member's tier is set by the number of participations in force under the parent agreement, as its clause {{tiers_clause}} states. The Member makes no attestation, and no acknowledgment is needed.", provenance: PROV }
  ];
})();
