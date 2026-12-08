title: What do AI agents need to start buying and selling?
slug: what-do-ai-agents-need-to-buy-and-sell
topic: agents
status: ahead
short: Five things: an identity others can verify, authority with limits, an agreement it can compute, a way to test an action before taking it, and a record people can read. Payment is a separate layer. For institutional buying, the agreement is the hard part.
brief: Identity, bounded authority, a computable agreement, a dry run and a record people can read. Payment comes after.
description: Five things an AI agent needs before it can buy or sell for an organization: identity, bounded authority, a computable agreement, a dry run and a record.
related: what-is-an-agentic-gpo, how-to-limit-what-an-ai-agent-can-agree-to, what-is-a-predictive-agreement
source: Specification, Mandate | /spec/domain/#10-mandate
source: Specification, keys and signatures | /spec/domain/#13-keys-and-signatures
source: Specification, simulation | /spec/inference/#8-simulation
source: Specification, rendering | /spec/inference/#7-rendering
source: Developers, the MCP server | /developers/#mcp
---

## Why a checkout button is not enough

Consumer buying is one buyer, one item, one price. Institutional buying happens under agreements. The price depends on a tier. Eligibility depends on a roster. Reports and fees follow every sale.

An agent that can pay but cannot read the agreement can buy the wrong thing, at the wrong price, for someone who is not covered.

## The five needs

| What an agent needs | The question it answers | In Universal Paper today |
|---|---|---|
| An identity | Who is acting? | Each party and each agent has its own signing key |
| Bounded authority | What may it do alone? | A Mandate: a signed grant that lists the actions, Roles, Terms and values the agent may use |
| A computable agreement | What was agreed? | Terms with typed values, pinned by hash. Every engine derives the same state |
| A dry run | Would this be accepted? | Simulation applies the same rules to an unsigned action, Mandate limits included |
| A readable record | Can a person check it? | A fixed rendering in plain words, tied to the same hash the parties sign |

## Authority is the one people worry about

The fear is an agent that agrees to something it should not.

In Universal Paper an out-of-bounds action is not disputed afterward. It is invalid when it arrives, for every party, because every party runs the same check. See [How do you limit what an AI agent can agree to?](/learn/how-to-limit-what-an-ai-agent-can-agree-to/)

## What is still missing

- **Real use.** No agent is acting for a real party under a real agreement yet. Every example is hypothetical.
- **Legal review.** The draft Terms have not been reviewed by counsel.
- **Payment, delivery and disputes.** These sit outside the language.
- **Adoption.** A language helps only when both sides speak it.

## Try the pieces today

The reference engine is available to an agent as 13 read-only tools, and to a person in the browser [Playground](/playground/). The tools hold no keys, sign nothing and store nothing.

They are a convenience, not the source. The specification is the language, and any engine that follows it gives the same answers.
