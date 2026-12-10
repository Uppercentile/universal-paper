# Letting the engine count the members

Research experiment 033. Concluded. Result: held in part. Run December 9, 2026. A prototype. No change to the language is proposed.

> Research is not part of the Universal Paper language. It may grow, change, or be withdrawn. Agreements do not depend on it.

Experiment 032 found one gap: the engine does not count members. This one closes the gap in a prototype and measures what closing it costs.

[Experiment 032](https://universalpaper.org/research/a-group-that-is-only-an-agreement/) built a buying group from one offer and one Mandate, and found one gap. The engine does not count members, so each step down in price rests on the supplier's agent. This experiment closes that gap in a prototype and measures what closing it costs. Every party, price and date is hypothetical.

> **Result: Held in part.** The engine can count. With an add-on of 70 lines and three prototype Terms, the year from Experiment 032 needs 23 signed events instead of 37, every member pays the same price on the same days, and a wrong acknowledgment can no longer be made. It has a cost. A member's price now moves with nothing signed on its own chain, so its state fingerprint no longer shows that an answer is current, and one price needs the whole record instead of two chains. An engine without the add-on accepts the record and gives no price.

## 01. The claim

> An engine can decide a tier that depends on how many members are in force, from the record alone, with no claim and no acknowledgment, and with the published engine file left as it is.

In the published language a tier's conditions are words. A member attests that it meets them and the supplier acknowledges. In Experiment 032 an acknowledgment of the three-member price would have been accepted with two members in force.

This is a prototype, not a proposal. It adds no event kind, no role and no field to an event. It does need one thing the language does not have: a number inside a tier that an engine acts on.

## 02. Two ways to count

The published Term has no place for the number. A tier with one extra field is refused under rule [A1](https://universalpaper.org/spec/axioms/).

```text
clause 'tiers': parameter tiers[0] must have exactly the fields name, conditions
```

So the prototype uses three research Terms. Each is a copy of a published Term with the smallest change, and each uses only the six published clause forms. What makes them count is [an add-on of 70 lines](https://universalpaper.org/research/letting-the-engine-count/count-addon.js), loaded after the published engine file. That file stays the same, byte for byte.

The add-on counts in two ways.

- **Counted.** There is no claim and no acknowledgment. A member's tier is the one whose count is met at that moment.
- **Guarded.** Claims and acknowledgments stay as published. The engine refuses an acknowledgment when the count is short.

**Figure 1. The counted price clause, as the engine renders it**

A research Term. It is not in the library.

2. Tiered price schedule, set by count (Research:Counted-Tiers, clause "tiers")

> The following tiers apply. Tier A: Hypothetical: the full group. It applies while 5 or more participations are in force under this agreement. Tier B: Hypothetical: a small group. It applies while 3 or more participations are in force under this agreement. Tier C: Hypothetical: any participating Member. It applies while 1 or more participations are in force under this agreement. The price of each Item in each tier is: GTIN 00000000000017: A: USD 9.10; B: USD 9.40; C: USD 9.80. A Member's tier at any time is the tier with the highest count that is met at that time. No attestation and no acknowledgment is needed.

## 03. The same year, three ways

The year from Experiment 032 was built three times. The first build is the bundle of Experiment 032, to the byte.

**Figure 2. One year, built three ways**

| In the record | As published | Guarded | Counted |
|---|---|---|---|
| Signed events | 37 | 37 | **23** |
| Tier claims by members | 7 | 7 | **0** |
| Acknowledgments by the supplier's agent | 7 | 7 | **0** |
| Acts of the group's agent that were refused | 3 | 3 | 3 |

In all three, every member pays the same price at the same six moments as in Experiment 032, and the group's agent is refused the same three times. The counted year needs 14 fewer signed events, because no member claims a tier and no agent acknowledges one.

## 04. What counting fixes

Two acts were signed for real this time. In Experiment 032 the first was only asked as a what-if.

**Figure 3. Two acts the published language cannot stop**

The price is the one the engine reads afterward, in USD.

| The act | As published | Guarded | Counted |
|---|---|---|---|
| With two members in force, the supplier's agent acknowledges the three-member price | 9.40 Accepted | **9.80** Refused | **9.80** Nothing to acknowledge |
| With three members in force, the supplier's agent never answers a claim | 9.80 The price stays up | 9.80 The price stays up | **9.40** No answer is needed |

Counting takes the supplier's agent out of the step down. It cannot give a price early and it cannot hold one back. The guard stops only the first. In the counted year a member that tries to claim a tier outright is refused under rule A11, because the Term defines no such claim.

## 05. What counting costs

Five tests, each run three ways.

**Figure 4. Five tests of cost**

Prices are in USD, as the engine reads them.

| The test | As published | Guarded | Counted |
|---|---|---|---|
| A price moves. Does the member's state fingerprint move? | Yes | Yes | **No** |
| Chains read to answer one price | 2 of 8 | 2 of 8 | **8 of 8** |
| The price a member reads from its own participation and the offer alone. The whole record says 9.10 | 9.10 | **9.80** 3 events refused | **9.80** |
| A participation is signed late and dated January 10. Another member's price on January 21 | 9.80 Unchanged | 9.80 Unchanged | **9.40** It was 9.80 |
| A member leaves. What the other four pay | 9.10 | 9.10 | **9.40** |

**The fingerprint goes quiet.** When the third clinic joined, the first clinic's price went from 9.80 to 9.40. Nothing was signed on that clinic's chain or on the offer, so both state fingerprints stayed the same. The site's answer to [Question 007](https://universalpaper.org/research/trace-freshness/) is to compare a state fingerprint with the current one. For a counted price that check passes after the price has changed.

**One price needs the whole record.** As published, a price is read from two chains: the offer and the member's own participation. Counted, it is read from all 8. A member that holds only its own two chains reads 9.80 when the whole record says 9.10.

**The past can move.** A participation signed late and dated January 10 is accepted by both engines. As published it changes nothing for anyone else. Counted, it changes the price read for another member on January 21. Guarded, the price holds, but a verdict can move: in the record with the early acknowledgment, the late participation turns that refused acknowledgment into an accepted one, and the member's price goes from 9.80 to 9.40.

**Prices go back up by themselves.** When one of five members leaves, the other four pay 9.40 from that day in the counted year, with nothing signed on their chains. As published they stay at 9.10, because an acknowledged tier holds until someone changes it. Which of the two a group wants is a business choice. Counting makes it for them.

**The engine counts keys.** One clinic that joined with five keys reached the lowest price alone. The supplier's agent still admits each participation, and that is now the only gate.

**The guard is the worse of the two.** It makes whether an event is valid depend on other chains. A holder with part of the record refuses 3 events that the whole record accepts.

## 06. An engine that does not know the rule

The hosted Python engine was not changed. It was sent the same bundles.

- The year as published and the guarded year: the two engines agree on every verdict, every state fingerprint and every price.
- The counted year: they agree on all 23 verdicts and all 8 chain fingerprints. The Python engine then gives no price for any member, 15 of 15. It does not give a wrong one.
- An early acknowledgment under the guard: the Python engine accepts what the add-on refuses. From the same record the two read different prices, 9.40 and 9.80, and different state fingerprints.

So a counted Term needs every engine to know it, or to refuse an agreement that uses it. An engine that accepts the record and gives no price is the mild failure. Two engines that read different prices from one record is the one to avoid, and the guard produces it.

## 07. Saying what was counted

One repair needs no change to the language. An answer that rests on a count can say what it counted: the number, and one fingerprint over the chains counted.

**Figure 5. An answer that says what it counted**

A sketch, not a format. Clinic One on February 10, 2027.

```json
{
  "at": "2027-02-10T00:00:00Z",
  "tier": "B",
  "price": {
    "value": "9.40",
    "currency": "USD"
  },
  "state": "sha256:39423bbd10a1d01c8b7fbc4191c72e7e1a43ee0c6cea774caf377157cf964d35",
  "offer_state": "sha256:b08c578d1674a8427ad295b5105047163e7b099509d90364a7b7935137ee5cd7",
  "counted": {
    "in_force": 3,
    "over": "sha256:fb9fc9a47c79441bce78a408b7480d70bb5eb75c2dcaeca11390e8a63ab62293"
  }
}
```

The last fingerprint is the hash of the sorted list of chain ids and state fingerprints, one pair for each participation in force. It moved when the third clinic joined, while the member's own fingerprint and the offer's did not. It was made again in Python from the unchanged engine's output and matched in 6 of 6 cases.

It repairs the quiet fingerprint. It does not repair the rest: a reader still needs the whole record to check it.

## 08. The comparisons

| What was compared | Computed by | Result |
|---|---|---|
| The year as published: 37 verdicts, 8 chain fingerprints, 18 prices | Add-on engine and unchanged Python engine | Equal |
| The guarded year: 37 verdicts, 8 chain fingerprints, 18 prices | Add-on engine and unchanged Python engine | Equal |
| The counted year: 23 verdicts and 8 chain fingerprints | Add-on engine and unchanged Python engine | Equal |
| The counted year: 15 prices. The Python engine gives none | Add-on engine and unchanged Python engine | Different |
| An early acknowledgment under the guard: one verdict of 10, and the price it leads to | Add-on engine and unchanged Python engine | Different |
| Tier and price by count, on 22 member rows | Add-on engine, and a recount in Python from the unchanged engine's statuses | Equal |
| The fingerprint over what was counted, in 6 cases | Add-on engine, and Python from the unchanged engine's fingerprints | Equal |

The counted bundle: `sha256:131b1ac4fe488be25c1d5c0acd6f2d9ebce850bcf4c65050e69a22f55426602c`

Its offer, state on February 10, 2027: `sha256:b08c578d1674a8427ad295b5105047163e7b099509d90364a7b7935137ee5cd7`

What was counted on that day: `sha256:fb9fc9a47c79441bce78a408b7480d70bb5eb75c2dcaeca11390e8a63ab62293`

The two rows marked different are findings, not faults in either engine. The two engines come from the same project, so their agreement is not an outside review.

## 09. What this does not show

- This is a prototype, not a proposal. The three Terms and the add-on are research files. Nothing here is in the language or the library.
- The engine counts keys, not organizations. One clinic with five keys reached the lowest price alone. The supplier's agent still admits each participation, and that is the only gate.
- Who holds the whole record was not tested. A counted price needs every participation, so each member must be able to read every other member's. Sealing was not tried.
- Only one rule was tried: a count of participations in force. Volume, spend and dates were not.
- The add-on exists for the JavaScript engine only. The Python work here is a recount from the unchanged engine's output, not a second add-on.
- The answer in Figure 5 is a sketch. No engine tool returns it.
- Speed was not measured. The add-on reads every chain for each price.
- No agent ran, no law was tested and no money moves. One item, eight clinics and one year, all made up.
- The two engines come from the same project. Their agreement is not an outside review.
- The keys come from public seeds so the build repeats. They must not be used for anything real.

## 10. Run it yourself

**The MCP server is a convenience, not the source.** The fingerprints come from the bytes, and a local engine returns the same ones.

Local server, the same engine on your machine:

```
uvx universal-paper-mcp
```

Give `validate_bundle` [the counted bundle](https://universalpaper.org/research/letting-the-engine-count/bundle.json). It reports 3 refused events, the same three acts of the group's agent as in Experiment 032. Then ask `derive_state` for February 10, 2027.

```json
{
  "bundle": {
    "type": "Bundle", "spec": "UP/0.1-draft",
    "terms": [], "mandates": [], "chains": []
  },
  "at": "2027-02-10T00:00:00Z"
}
```

Put the whole bundle where the short one is. Three participations are active and each price is empty, because the published engine does not know the rule. The offer's state fingerprint is:

```text
sha256:b08c578d1674a8427ad295b5105047163e7b099509d90364a7b7935137ee5cd7
```

To see the count, load [the add-on](https://universalpaper.org/research/letting-the-engine-count/count-addon.js) and [the three research Terms](https://universalpaper.org/research/letting-the-engine-count/research-terms.js) after the site's JavaScript engine and run [the build script](https://universalpaper.org/research/letting-the-engine-count/build.js). What it made of every bundle is in [report.json](https://universalpaper.org/research/letting-the-engine-count/report.json). The Python engine's answers (universal-paper 0.1.4, asked on December 9, 2026) are in [python-engine.json](https://universalpaper.org/research/letting-the-engine-count/python-engine.json), and the two are set side by side in [comparison.json](https://universalpaper.org/research/letting-the-engine-count/comparison.json).

## Read with this

- [Experiment 032: A purchasing group that is only an agreement](https://universalpaper.org/research/a-group-that-is-only-an-agreement/)
- [Question 007: How does a reader know a trace is out of date?](https://universalpaper.org/research/trace-freshness/)

Topics: Pricing and tiers, Fingerprints and traces, Engines and agreement. Built on: `A1`, `A11`, `UP:Tiers`, `UP:Tier-Selection`, `UP:Participation`, `Mandate`, `validate_bundle`, `derive_state`.

Research experiment by Uppercentile, licensed under CC BY 4.0. Example data and the published results are CC0 1.0. Page: https://universalpaper.org/research/letting-the-engine-count/
