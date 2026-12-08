title: How is Universal Paper different from EDI, smart contracts and contract software?
slug: how-is-universal-paper-different
seo_title: How Universal Paper differs from EDI and smart contracts
topic: standards
status: draft
short: Each one handles a different layer. EDI moves transactions. Contract software stores and routes documents. Smart contracts run code on a ledger. Universal Paper is a language for the agreement itself: what was agreed, what state it is in and what is owed, checkable by anyone, offline. It works beside the others.
brief: EDI moves transactions, contract software stores documents, smart contracts run code. This is the agreement layer.
description: Universal Paper compared with EDI, contract management software, clause libraries, smart contracts, agent payment protocols and Verifiable Credentials.
related: what-does-agreements-as-data-mean, what-happens-to-redlining, what-do-ai-agents-need-to-buy-and-sell
source: Specification, the ontological test | /spec/overview/#3-the-ontological-test
source: Specification, mapping guide for EDI | /spec/mapping-guide/
source: Optional integrations | /integrations/
source: FAQ, does Universal Paper use a blockchain? | /faq/#does-universal-paper-use-a-blockchain
source: FAQ, how does it work with EDI? | /faq/#how-does-it-work-with-edi
---

## Different layers, not rivals

Most of these tools are not alternatives to each other. Each carries a different thing.

| Approach | What it carries | What it leaves open | Beside Universal Paper |
|---|---|---|---|
| EDI transaction sets | Price files, chargebacks and sales reports between systems | The agreement those messages depend on | Side by side. A mapping guide links the common sets to signed events |
| Contract management software | Documents, approvals and key dates | A record every party can compute for itself | It could store and route agreements. Nothing requires it |
| Standard forms and clause libraries | Agreed wording, used by reference | Typed values, and the state of the agreement over time | The same idea taken to data: clauses pinned by hash |
| Smart contracts | Code that runs on a ledger | A reading in plain words that needs no ledger | A ledger could carry the events. The language needs none |
| Agent payment protocols | Permission for an agent to pay | The agreement behind the payment | The agreement layer a payment can point to |
| Verifiable Credentials | A signed claim, such as membership | Current status. A credential can go stale | An optional snapshot. Status comes from evaluating the agreement |

This table is a simplification. Products and standards in each row differ.

## A language, not a system

Universal Paper is a shared convention, in the way that Incoterms, double-entry bookkeeping and product identifiers are. The software in its repository is a reference implementation, never the language itself.

The test it sets for itself: if every piece of software disappeared tomorrow, a person with the specification, a hash function and a signature verifier could still check an agreement by hand.

## What it reuses

- Standard hashing and signatures, so no new cryptography.
- Identifiers that already exist, such as GTIN, GLN, HIN and NDC. It never mints a competing scheme.
- Contracts that already exist, through `UP:Overlay`.

## Where it stops

- It does not move goods or money.
- It sets no price and suggests none.
- It does not replace courts or counsel.
- It is a working draft. Until version 1.0 its meaning may change.
