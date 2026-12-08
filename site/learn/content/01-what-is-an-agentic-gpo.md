title: What is an agentic GPO?
slug: what-is-an-agentic-gpo
topic: agents
status: ahead
short: An agentic GPO is a group purchasing organization where software agents carry out the routine work of its agreements: checking who qualifies, finding the price a member has earned, and reporting what is owed. People still set the terms and the limits. None is in operation today.
brief: A group purchasing organization whose agreements are run by software agents, inside limits that people set.
description: An agentic GPO is a group purchasing organization whose agreements are carried out by AI agents within limits people set. What it is and what it takes.
video: agentic-gpos
related: what-do-ai-agents-need-to-buy-and-sell, how-to-limit-what-an-ai-agent-can-agree-to, what-does-agreements-as-data-mean
source: Specification, overview | /spec/overview/#1-what-universal-paper-is
source: Specification, Mandate | /spec/domain/#10-mandate
source: Axiom A9, bounded delegation | /spec/axioms/#a9-bounded-delegation
source: FAQ, can AI agents act on behalf of a party? | /faq/#can-ai-agents-act-on-behalf-of-a-party
---

## First, what a GPO does

Most people buy one thing at a time. Institutions do not. A hospital, a school district or a restaurant group buys under agreements, and often buys together with others through a group purchasing organization, or GPO. The GPO negotiates one agreement with a supplier. Its members then buy under it.

Behind every order, that agreement decides three things: who qualifies, what price a member has earned, and what is owed afterward.

## What changes when agents do the work

Today people answer those three questions by hand. They read contracts, keep rosters, match invoices to price files and chase reports.

In an agentic GPO, software agents do that routine work, one for each party:

- A member's agent checks that the member is covered and that an invoice matches the contract price.
- A supplier's agent reports sales and works out the fee that is due.
- The GPO's agent keeps participation current and proposes changes, inside its limits.

People still decide what to agree to, and how much an agent may do alone.

| The question | Today | With agents |
|---|---|---|
| Who qualifies? | A roster file, checked by a person | An agent asks the agreement and gets yes or no, with the reason |
| What price? | A price file, matched to invoices | An agent compares each price with the tier the member attested |
| What is owed? | Reports and fees worked out in spreadsheets | Computed from the signed record, the same for every party |

## Is anyone doing this today?

Not yet. Agents are not buying and selling across institutional channels today, and as far as we know no GPO runs this way. This page describes a direction, not a product.

The phrase "agentic GPO" is also new and has no settled definition. This is how Universal Paper uses it.

## What it would take

An agent cannot act on a PDF and a handshake. It needs four things:

1. A shared language, so every party's agent reads an agreement the same way.
2. Limits on what each agent may do, set by the party it works for.
3. A way to check an action before taking it.
4. A record that people can read and verify.

Each one is covered in [What do AI agents need to start buying and selling?](/learn/what-do-ai-agents-need-to-buy-and-sell/)

## Where Universal Paper fits

Universal Paper is an open language for agreements between GPOs, suppliers and members. Every clause is a named Term with typed values. Every change is a signed Event. An agent acts under a Mandate that bounds what it may do.

It is a working draft and it is free to use. It is a language, not a GPO and not an application. Anyone can build on it.
