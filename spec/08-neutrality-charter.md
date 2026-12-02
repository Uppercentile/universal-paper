# 08 — Neutrality charter

**Where each commitment stands.** Three of five commitments are in place, one is partly in place, and one is open.

| Section | Status | Where it stands |
|---|---|---|
| [1. No one owns the language](#1-no-one-owns-the-language) | In place | Anyone may use, implement, extend, or fork it, without permission or payment. |
| [2. The core carries no commercial interest](#2-the-core-carries-no-commercial-interest) | In place | The core sets no economic terms, favors no segment, and depends on no product or company. |
| [3. The steward discloses its affiliations](#3-the-steward-discloses-its-affiliations) | In place | The steward's affiliation statement is published at /affiliations/statement.json. |
| [4. Changes go through a public, versioned process](#4-changes-go-through-a-public-versioned-process) | Partly in place | Issues and the changelog are public today. The RFC process is planned. |
| [5. A path to a neutral body](#5-a-path-to-a-neutral-body) | Open | The steward commits to hand stewardship to a neutral body. When, and to which body, is not yet defined. |
| [6. What this charter does not cover](#6-what-this-charter-does-not-cover) | Scope | Products built on the language, including the steward's, are separate from it. |

Shared infrastructure for competitors works only if none of them owns it. A trade platform owned by one participant with a commercial motive failed largely because rivals would not feed it. Universal Paper is designed to avoid that from the first version.

## 1. No one owns the language

Universal Paper is a language, like a unit of measure or a bookkeeping method. No party owns it. Uppercentile created it and offers it to everyone for free. The specification is published under CC BY 4.0, the reference code under Apache-2.0, and the example agreements under CC0 1.0. Anyone may use, implement, extend, or fork any of them, for any purpose, without permission or payment.

## 2. The core carries no commercial interest

- The core defines no prices, fees, rates, thresholds, or other economic terms, and recommends none ([A6](03-axioms.md#a6-value-neutrality)).
- The core does not favor any segment. Rules are written in terms of Roles, never parties ([A7](03-axioms.md#a7-role-symmetry)), and Term renderings read the same whichever party reads them.
- The core depends on no product, service, network, ledger, or company. An agreement can be verified with the specification and standard cryptography alone.
- No part of the core may require payment, an account, or a license key, or route data to any particular party.

## 3. The steward discloses its affiliations

The steward maintains the specification on behalf of everyone who uses it. It does not own it.

- The steward publishes, and keeps current, a statement of its commercial affiliations with any GPO, supplier, member, distributor, or technology vendor, and of any product it offers that builds on Universal Paper.
- Anyone who proposes or reviews a change discloses affiliations relevant to that change. A proposal or review without a disclosure is not considered.
- Current steward: **Uppercentile**, which created Universal Paper and publishes the specification. Affiliation statement: [/affiliations/statement.json](/affiliations/statement.json).

## 4. Changes go through a public, versioned process

- Every published version of the specification is immutable and identified by its version string. Agreements pin one version ([A1](03-axioms.md#a1-composition)), so a later change never alters the meaning of an existing agreement.
- Changes are proposed in public. Today a change starts as a GitHub issue using the specification template. A wording fix can go straight to a pull request that follows the [contributing guide](../CONTRIBUTING.md).
- A [public changelog](https://universalpaper.org/changelog/) lists every change in every version.
- Term definitions record their drafters, reviewers by segment, and version history ([Domain, section 6.1](01-domain.md#61-term-definition)). A Term should be reviewed by counsel from more than one segment (aggregator, supplier, member) before it is marked stable.
- Planned: public, numbered requests for comment (RFCs), open to anyone. Each RFC will state the problem, the change, its effect on existing agreements, and the proposer's affiliations, and will have a public comment period before a decision. Decisions and their reasons will be recorded. No RFC has been opened yet.

**[PROVISIONAL]** The RFC process is an assumption made so drafting could continue (open question 3 in the [Design notes](../DESIGN_NOTES.md#6-open-questions-for-the-steward)). The steward decides, and the steps are on [How a change is made](https://universalpaper.org/change-process/). Comment periods are not yet defined.

## 5. A path to a neutral body

Stewardship by a single company is a starting point, not an end state.

- The steward commits to transfer stewardship of the specification, its version history, and its RFC record to a neutral body when the language has users across segments.
- A neutral body is, for example, a foundation or standards organization with members from more than one segment.
- The steward will not hold rights that would prevent that transfer.

**[PROVISIONAL]** The trigger conditions and the candidate bodies are not yet defined.

## 6. What this charter does not cover

Products, services, and networks built on Universal Paper, including any offered by the steward, are separate from the language. They are free to be commercial. They may not claim to be the language, or to be required to use it.
