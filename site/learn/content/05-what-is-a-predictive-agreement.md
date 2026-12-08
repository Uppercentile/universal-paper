title: What is a predictive agreement?
slug: what-is-a-predictive-agreement
topic: data
status: draft
short: A predictive agreement is one you can run forward before anything is signed. Because its clauses are data, an engine can answer what-if questions: what happens if a party gives notice, changes a value or adds a member. The answer is computed from the agreement's own rules, not estimated.
brief: An agreement you can run forward before signing. What-if answers are computed from its own rules, not estimated.
description: A predictive agreement can be run forward before anyone signs: what happens on notice, on a price change, on a new member. Computed from its own rules.
related: what-happens-to-redlining, what-does-agreements-as-data-mean, how-to-limit-what-an-ai-agent-can-agree-to
source: Specification, simulation | /spec/inference/#8-simulation
source: Axiom A4, determinism | /spec/axioms/#a4-determinism
source: Developers, the what-if tools | /developers/#mcp
source: Optional integration, Fingerprint Coordination | /integrations/fingerprint-coordination/
---

## Computed, not forecast

"Predictive" usually means a statistical guess. Here it means something narrower and more certain: applying an agreement's own rules to events that have not happened.

The specification calls this simulation. It is the state of an agreement, evaluated over its history plus hypothetical events. Results are always labeled hypothetical, and nothing is signed.

"Predictive agreement" is our plain-language name for an agreement that can do this. It is not a word in the specification.

## One what-if, worked

::figure what-if-termination

## Questions an engine can answer today

- Would this change be accepted, given an agent's Mandate?
- Is this member covered on a given date?
- Do these prices match the contract?
- What happens if a party gives notice?
- What is the state after this sequence of steps?

## What it cannot predict

- Facts in the world, such as whether goods ship or a party pays.
- What the other side will agree to.
- How a court would rule.

It tells you what the agreement says would follow. It does not tell you what people will do.

## Predicting where a negotiation lands

An optional convention outside the language, [Fingerprint Coordination](/integrations/fingerprint-coordination/), goes one step further. Parties who choose to pool fingerprints can derive candidate changes, each run through an engine before it is listed.

It is optional, and it offers no market data and no advice. See [What happens to redlining when agreements are data?](/learn/what-happens-to-redlining/)
