title: How do you limit what an AI agent can agree to?
slug: how-to-limit-what-an-ai-agent-can-agree-to
topic: agents
status: draft
short: Give the agent its own key and a signed grant that says exactly what it may do: which kinds of action, in which role, on which clauses, within which values. In Universal Paper that grant is a Mandate. Anything outside it is invalid on arrival, for every party.
brief: A Mandate: a signed grant that bounds an agent's actions, clauses and values. Outside it, nothing counts.
description: How to bound an AI agent's authority to contract: a signed Mandate that lists its actions, clauses and value limits, enforced the same way by every party.
related: what-do-ai-agents-need-to-buy-and-sell, what-is-a-predictive-agreement, what-is-an-agentic-gpo
source: Specification, Mandate | /spec/domain/#10-mandate
source: Axiom A9, bounded delegation | /spec/axioms/#a9-bounded-delegation
source: Axiom A6, value neutrality | /spec/axioms/#a6-value-neutrality
source: FAQ, how can an AI agent check an action before signing? | /faq/#how-can-an-ai-agent-check-an-action-before-signing
---

## A limit every party enforces

Most limits on software live inside one company's system. The other side cannot see them and has to trust them.

A Mandate is different. It travels with the agreement, so the supplier's engine and the member's engine apply the same limit the GPO set for its own agent.

## What a Mandate says

- Who grants it, and which agent key receives it.
- When it starts and when it expires.
- Which kinds of action the agent may sign: propose, accept or attest.
- Which Role the granting party must hold.
- Which Terms the agent may use, with a bound for every value: any value, a list of values, or a minimum and a maximum.

A value with no bound is not covered. The party chooses every bound. The language suggests none.

## See it work

::figure mandate-bounds

## What a Mandate does not do

- **It does not make an agent wise.** Inside its bounds an agent can still make a poor choice.
- **It does not hide bounded values.** A value an agent sets under a real bound is visible to whoever holds that agreement's history. This part of the draft is marked provisional.
- **It does not settle the law of agency.** Whether an agent can bind a party is a question for that party and its counsel.

## Check before signing

An agent can dry-run the action it intends to sign. The dry run applies the rules every party applies, the Mandate included. If the action would be rejected, the agent learns that before anyone signs. Nothing is written or sent.
