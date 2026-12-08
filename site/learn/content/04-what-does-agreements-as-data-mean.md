title: What does "agreements as data" mean?
slug: what-does-agreements-as-data-mean
topic: data
status: draft
short: It means each clause of an agreement exists in two forms at once: a sentence a person can read and a structured record software can compute. Both come from one source and share one fingerprint, so the words and the data cannot drift apart.
brief: Every clause in two forms, a sentence and a record, tied to one fingerprint so they cannot drift apart.
description: Agreements as data means every clause is both a readable sentence and a structured record, tied to one fingerprint. What that allows, with an example.
video: agreements-as-data
related: what-is-a-predictive-agreement, what-happens-to-redlining, how-is-universal-paper-different
source: Specification, Term | /spec/domain/#6-term
source: Specification, content hash | /spec/domain/#12-content-hash
source: Specification, rendering | /spec/inference/#7-rendering
source: Term, UP:Admin-Fee | /spec/terms/UP-Admin-Fee/
source: FAQ, can it calculate what each party owes? | /faq/#can-it-calculate-what-each-party-owes
---

## Sentences are written for people

A contract is sentences. A person reads them one clause at a time and works out what they mean for a given month, member or invoice.

Software cannot do that reliably. So the facts get copied by hand into other systems, and the copies drift.

## A second form for every clause

In Universal Paper a clause is a Term: a reusable clause with named, typed values. The sentence is generated from those values, so the text and the data cannot differ.

::figure clause-and-data

## One record, one fingerprint

The whole agreement is identified by a fingerprint: the SHA-256 hash of its canonical form. If two parties hold the same fingerprint, they hold the same agreement. Change one character and the fingerprint changes.

## Now the agreement can answer

Once the clauses are data, anyone holding the agreement and its signed history can compute what is in force and what is owed on any date. The same history and the same date always give the same answer.

::figure ask-the-agreement

## What it does not mean

- **It is not a smart contract.** Nothing executes by itself, and no ledger is needed.
- **It does not replace the signed text.** People sign the rendering in words. The data and the words share one hash.
- **It does not require rewriting old contracts.** The `UP:Overlay` Term describes a contract you already have, identified by its document hash, while the signed document stays the governing one.
