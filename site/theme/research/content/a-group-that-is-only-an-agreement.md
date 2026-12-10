# A purchasing group that is only an agreement

Research experiment 032. Concluded. Result: held in part. Run December 9, 2026. No change to the language.

> Research is not part of the Universal Paper language. It may grow, change, or be withdrawn. Agreements do not depend on it.

Can a purchasing group run with no organization behind it? This experiment builds one from an open offer, one Mandate and an agent, then looks for where it breaks.

A group purchasing organization is usually a company, with staff and a contract desk. This experiment asks how much of that the language can carry alone. It builds a buying group out of one open offer, one Mandate and an agent, runs it through a made-up year, and checks every step in two engines. Every party, price and date is hypothetical.

> **Result: Held in part.** Five members joined with one signature each, and the price each pays went from USD 9.80 to 9.40 to 9.10 as the group grew. The group's own key signed twice and never again. Its agent was refused all three times it went past its Mandate. Two engines agree on all 37 events. One part did not hold: the engine does not count members, so each step down rests on the supplier's agent acknowledging it.

## 01. The claim

> A purchasing group can run with no organization behind it, on the published Terms, events and Mandates alone. Members join with one signature, the price steps down as the group grows, and the agent that admits members cannot go past the limits it was given.

The site's [generative example](https://universalpaper.org/examples/generative/bundle.json) already shows a cooperative whose agents sign for it. This goes one step further. The group here has no organization to sign for. It is a key that signs two things and is then put away.

Nothing was added to the language: no Term, no event kind, no role and no field. The example uses five of the 16 library Terms as published.

## 02. The group, in two objects

The first is the offer. A supplier publishes one item at three prices, set by how many members are in force. This is the engine's own wording of that clause.

**Figure 1. The offer's price clause, as the engine renders it**

2. Tiered price schedule (UP:Tiers, clause "tiers")

> The following tiers apply. Tier A: Hypothetical: five or more participations are in force under this agreement. Tier B: Hypothetical: three or more participations are in force under this agreement. Tier C: Hypothetical: any participating Member. The price of each Item in each tier is: GTIN 00000000000017: A: USD 9.10; B: USD 9.40; C: USD 9.80. Whether a Member meets a tier's conditions is established by that Member's attestation and the Supplier's acknowledgment, as set out in the tier selection clause of the Member's participation.

The second is a Mandate. The group's key signs the offer, signs this, and signs nothing after. It lets one agent do one thing: accept a member's participation under this offer, on these terms, until July 1, 2027.

**Figure 2. The Mandate, whole**

Signed once by the group's key. Its fingerprint is `sha256:e677f20e21e3923f37f84afd8bf64e717c674b3b311bb1f9021e15bd9083c041`.

```json
{
  "type": "Mandate",
  "principal": "ed25519:aa433cf8af5683cd81616aee45bb7f22dab2ed907025d1df8ec5c97b06b56499",
  "agent": "ed25519:cd0a387565e2a7909d8289baa194120562662929be7a621200a2f876b3003514",
  "not_before": "2026-12-02T10:00:00Z",
  "expires": "2027-07-01T00:00:00Z",
  "scope": {
    "kinds": ["accept"],
    "roles": ["aggregator"],
    "terms": {
      "UP:Fixed-Term": {
        "end": {"in": ["2028-01-01T00:00:00Z"]},
        "start": {"any": true}
      },
      "UP:Participation": {
        "parent": {"in": ["sha256:74ba392cae34a09bf4488227d3af9edca369d50ae2429b970ef2f8922593fa46"]}
      },
      "UP:Termination-Convenience": {
        "holders": {"in": [["member"]]},
        "notice": {"max_period": {"count": 60, "unit": "day"}}
      },
      "UP:Tier-Selection": {
        "effective": {"in": ["on-ack"]},
        "initial": {"in": ["A", "B", "C"]},
        "tiers_clause": {"in": ["tiers"]}
      }
    }
  }
}
```

The supplier gives its own agent a second Mandate, to admit members and to acknowledge tiers. Both are in [the bundle](https://universalpaper.org/research/a-group-that-is-only-an-agreement/bundle.json).

## 03. A year of events

Seven clinics ask to join. Each asks with one signature of its own, and two agents answer.

| When | Who | What | What the engine reads |
|---|---|---|---|
| December 1, 2026 | Supplier | Publishes the offer | Accepted |
| December 2 | The group's key | Signs the offer, then the Mandate. Its last signature | Accepted |
| January 5, 2027 | Clinic One | Asks to join. Two agents accept | In force at USD 9.80 |
| January 19 | Clinic Two | Asks to join | In force at USD 9.80 |
| January 20 | Clinic Two | Claims the middle price with two members in force | Not acknowledged. Stays at USD 9.80 |
| February 9 | Clinic Three | Joins. All three claim the middle price | All three at USD 9.40 |
| March 2 | Clinic Four | Joins at the middle price | In force at USD 9.40 |
| March 11 | The group's agent | Tries to sign a price increase the supplier proposed | Refused |
| March 16 | The group's agent | Tries to admit Clinic Six with 180 days' notice to leave | Refused |
| April 6 | Clinic Five | Joins. All five claim the lowest price | All five at USD 9.10 |
| July 12 | The group's agent | Tries to admit Clinic Seven after its Mandate ended | Refused |

The bundle holds 8 agreements and 37 signed events. The engine accepted 34 and refused 3.

## 04. What each member pays

The engine was asked for every member's tier and price at six moments. No number below was typed. Each is read from the record.

**Figure 3. Price per unit, in USD, as the engine reads it**

A price in bold is a step down from the moment before.

| 2027 | Jan 19 | Jan 21 | Feb 10 | Mar 3 | Apr 7 | Aug 1 |
|---|---|---|---|---|---|---|
| Clinic One | 9.80 | 9.80 | **9.40** | 9.40 | **9.10** | 9.10 |
| Clinic Two | 9.80 | 9.80 | **9.40** | 9.40 | **9.10** | 9.10 |
| Clinic Three | not a member yet | not a member yet | 9.40 | 9.40 | **9.10** | 9.10 |
| Clinic Four | not a member yet | not a member yet | not a member yet | 9.40 | **9.10** | 9.10 |
| Clinic Five | not a member yet | not a member yet | not a member yet | not a member yet | 9.10 | 9.10 |
| Members in force | 2 | 2 | 3 | 4 | 5 | 5 |

A member's price changes when it claims a tier and the supplier's agent acknowledges the claim. On January 20 one clinic claimed the middle price with two members in force. The supplier's agent did not acknowledge it, and the price stayed. Three weeks later the third clinic joined, the same claim was acknowledged, and it took effect.

## 05. Three refusals

The group's agent went past its Mandate three times. Each attempt is in the record, signed, and refused under rule [A9](https://universalpaper.org/spec/axioms/).

**Figure 4. What was tried, and the engine's answer**

1. March 11. It tried to sign a price increase.
   Engine: `Agent ed25519:cd0a3875… is out of bounds: the Mandate does not allow Term UP:Tiers. Out-of-bounds agent actions are invalid by definition.`
2. March 16. It tried to admit a clinic that wanted 180 days' notice to leave. The Mandate allows 60.
   Engine: `Agent ed25519:cd0a3875… is out of bounds: UP:Termination-Convenience parameter 'notice': period exceeds the maximum. Out-of-bounds agent actions are invalid by definition.`
3. July 12. It tried to admit a clinic after the Mandate ended.
   Engine: `Agent ed25519:cd0a3875… is out of bounds: the Mandate is not in force at 2027-07-12T09:01:00Z (valid 2026-12-02T10:00:00Z to 2027-07-01T00:00:00Z). Out-of-bounds agent actions are invalid by definition.`

The last one matters most. When the Mandate ends, the group closes by itself. No one has to shut it down, and the five members keep their prices.

One more case was asked as a what-if and never signed. If the supplier gives notice on October 1, the offer ends 90 days later, and on December 31 every participation reads `suspended`.

## 06. Where it does not hold

The engine does not count members. A tier's conditions are words, and the last sentence of Figure 1 says who settles them: the member attests and the supplier acknowledges.

**Figure 5. One what-if, never signed**

- Asked: With two members in force, would the engine stop an acknowledgment of the three-member price?
- Engine: No. The acknowledgment is accepted, and the member's tier reads B.

So the rule that three members earn the middle price lives in the supplier's agent, not in the language. Anyone who holds the record can recount and see a wrong acknowledgment. Nothing stops one. The [design notes](https://universalpaper.org/spec/design-notes/) list computed conditions as a future extension. This experiment does not propose one.

It cuts the other way as well. If the supplier's agent does not acknowledge a tier that was earned, the price stays, and the member holds the record as evidence.

## 07. A simpler shape

A Party may hold more than one role. So the supplier can be the aggregator as well. Then the offer needs one signature, there is no separate key to put away, and a participation is in force once the supplier accepts it. Both engines accept this shape. It is in [a second bundle](https://universalpaper.org/research/a-group-that-is-only-an-agreement/supplier-alone.bundle.json).

## 08. The comparisons

| What was compared | Computed by | Result |
|---|---|---|
| Accepted or refused, and the reason given, for each of the 37 events | JavaScript engine and hosted Python engine | Equal |
| State fingerprint of each of the 8 chains | JavaScript engine and hosted Python engine | Equal |
| Status, tier, price and state fingerprint of each member at four moments: 15 rows | JavaScript engine and hosted Python engine | Equal |
| The second bundle, where the supplier holds both roles: valid, no event refused | JavaScript engine and hosted Python engine | Equal |
| The bundle's fingerprint over two builds from the same seeds | The build script | Equal |

Bundle: `sha256:fba319e11c680793fc7e27fb963d1229a7278424a6e608d09c6ab9904971c505`

The offer, state at the end: `sha256:9ac7e9d627fede8a1d858cac02f0794f3bbb8b39f11de5da0f1fe2b0b8134f21`

The Mandate: `sha256:e677f20e21e3923f37f84afd8bf64e717c674b3b311bb1f9021e15bd9083c041`

The two engines come from the same project. Their agreement shows the result is not an accident of one program. It is not an outside review.

## 09. What this does not show

- The engine does not count members. With two members in force, an acknowledgment of the three-member price would have been accepted. The rule lives in the supplier's agent.
- No agent ran. The two agents are a few lines of a build script. This shows the record such agents would leave and what an engine makes of it.
- The group's key still exists. Nothing in the language proves a key was put away, and a Mandate cannot be revoked. Whoever holds the key could sign another Mandate.
- Someone has to hold the record. Counting members means reading every participation. Who keeps the bundle and who may read it was not tested.
- No law was tested. Whether a party that is only a key can hold an agreement is a legal question.
- No money moves. There are no orders, reports, fees or payments.
- One item, seven clinics and one year, all made up.
- The two engines come from the same project. Their agreement is not an outside review.
- The keys come from public seeds so the build repeats. They must not be used for anything real.

## 10. Run it yourself

**The MCP server is a convenience, not the source.** The fingerprints come from the bytes, and a local engine returns the same ones.

Local server, the same engine on your machine:

```
uvx universal-paper-mcp
```

Give `validate_bundle` [the bundle](https://universalpaper.org/research/a-group-that-is-only-an-agreement/bundle.json). It reports 3 refused events, each with the reason shown in Figure 4. The refused events are kept in the bundle on purpose.

Then ask `derive_state` for April 7, 2027.

```json
{
  "bundle": {
    "type": "Bundle", "spec": "UP/0.1-draft",
    "terms": [], "mandates": [], "chains": []
  },
  "at": "2027-04-07T00:00:00Z"
}
```

Put the whole bundle where the short one is. Five participations are active at tier A and USD 9.10. The offer's state fingerprint is:

```text
sha256:9ac7e9d627fede8a1d858cac02f0794f3bbb8b39f11de5da0f1fe2b0b8134f21
```

To build the bundle from nothing, [the build script](https://universalpaper.org/research/a-group-that-is-only-an-agreement/build.js) runs on the site's JavaScript engine. What that engine made of every event is in [report.json](https://universalpaper.org/research/a-group-that-is-only-an-agreement/report.json), and the Python engine's answers (universal-paper 0.1.4, asked on December 9, 2026) are in [python-engine.json](https://universalpaper.org/research/a-group-that-is-only-an-agreement/python-engine.json).

## Read with this

- [Question 013: Where does an agent record a choice the agreement leaves open?](https://universalpaper.org/research/choices-the-agreement-leaves-open/)

Topics: Mandates and agents, Membership and eligibility, Pricing and tiers. Built on: `A9`, `A2`, `A11`, `Mandate`, `UP:Participation`, `UP:Tiers`, `UP:Tier-Selection`, `validate_bundle`, `derive_state`.

Research experiment by Uppercentile, licensed under CC BY 4.0. Example data and the published results are CC0 1.0. Page: https://universalpaper.org/research/a-group-that-is-only-an-agreement/
