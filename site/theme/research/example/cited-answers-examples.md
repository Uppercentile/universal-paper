# Worked answers

Five replies made from a public example of Universal Paper, `example:generative`, as of March 1, 2027. The agreement is "Master X". The parties are hypothetical. Every value came from the engine.

They show the shape and the length. They are not a list of expected questions.

## 1. A simple question

**Asked:** "Did the supplier pay January's admin fee?"

> From the signed agreement, as of March 1, 2027: yes. The January fee of USD 21.89 was paid and accepted on February 20, 2027, before it was due by the start of March 3, 2027 (00:00 UTC).
>
> It rests on the fee clause: "the Supplier pays the Aggregator an administrative fee equal to 2.5% of the net sales reported for that period". The Supplier claimed the payment on February 20 at 12:00 UTC, and the cooperative accepted the claim at 12:05 UTC.

The record kept beside it:

```json
{
  "format": "up-research/query-trace/0",
  "spec": "UP/0.1-draft",
  "asks": "Did the supplier pay January's admin fee?",
  "call": "derive_state",
  "inputs": { "at": "2027-03-01T00:00:00Z" },
  "state": [ { "chain": "sha256:306149286ea760f5a855d1ea2ad9da8ed7a349a272d0d9ed0128c179c09fc3af", "fingerprint": "sha256:c198cefe6c519bf30af389a71fb0bc346f5fd3906865d1662941b47db3e31424" } ],
  "verdict": { "clause": "fee", "period": "2027-01", "status": "discharged", "amount": "21.89", "due": "2027-03-03T00:00:00Z", "discharged_at": "2027-02-20T12:05:00Z" }
}
```

## 2. A deadline

**Asked:** "When is February's fee due, and how much is it?"

> From the signed agreement, as of March 1, 2027: February's fee is due by the start of March 31, 2027 (00:00 UTC). No amount can be given yet, because February's sales have not been reported. That report is due by the start of March 16, 2027 (00:00 UTC).
>
> The fee will be 2.5% of the net sales the Supplier reports for February.

## 3. A question that assumes something

**Asked:** "Why is the fee still 2.5%? Our agent raised it to 3.5% in January."

> From the signed agreement, as of March 1, 2027: the fee was not raised. The agent proposed 3.5% on January 25, 2027, and the engine rejected the proposal, because the agent's Mandate allows a rate of at most 3%. A rejected event changes nothing, so the rate is still 2.5%.
>
> The clause says: "The fee is fixed at that rate for the term of this Agreement unless the Agreement is amended."
>
> Not decided by the agreement: why the agent proposed a rate above its own limit. That is a choice, and nothing on record explains it.

## 4. Someone about to act

**Asked:** "We are thinking of giving notice today. What happens if we do?"

> From the signed agreement, as of March 1, 2027: you may, and it would take effect at the start of May 30, 2027 (00:00 UTC), 90 days after notice. The rural hospital's participation would stop being in force then. The Supplier would still owe 3 sales reports and 3 fees for the months up to then.
>
> The clause says: "The Aggregator or the Supplier may terminate this Agreement without cause by notice. Termination takes effect 90 days after the notice is given."
>
> This is what the engine computes for a notice given now. Nothing has been signed.

## 5. A question the agreement does not answer

**Asked:** "Are they flexible with smaller orders?"

> From the signed agreement, as of March 1, 2027: it does not say. Its eight clauses cover the term, tiered prices, sales reporting, the fee, audit, exit, notices and governing law. None covers order size, and there is no purchase commitment.
>
> Not decided by the agreement: whether the Supplier will take smaller orders. That is a fact outside the agreement.
>
> My suggestion: ask the Supplier in writing.

## A reply that is sent on

If reply 2 goes to someone other than the person who asked, it closes with two lines:

> Answered for: agreement fingerprint `sha256:e4175fa94d9835f2c6c5f97e7a837c9b4d638940f5239e020f04d38ae609745a`, state fingerprint `sha256:c198cefe6c519bf30af389a71fb0bc346f5fd3906865d1662941b47db3e31424`, as of March 1, 2027, 00:00 UTC.
>
> Before acting on this, compare that state fingerprint with the current one. If they differ, something was signed since, so ask again. If they match, ask again only if March 16 or March 31, 2027 has passed.
