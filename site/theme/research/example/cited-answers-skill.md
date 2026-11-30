---
name: cited-answers
description: Answer a person's question about a purchasing agreement or GPO contract from the signed agreement itself, so that every answer can be checked and a whole set of answers stays consistent. Use for questions about what a contract says, what is owed, due or paid, what changed, what would happen if, whether there is room to do something differently, or why an agent acted as it did. Works on agreements held as Universal Paper bundles, through the Universal Paper MCP server.
license: CC-BY-4.0
compatibility: Needs the Universal Paper MCP server, hosted or local, and the agreement's bundle.
metadata:
  status: draft
  based-on: https://universalpaper.org/research/cited-explanations/
  tested-in: https://universalpaper.org/research/cited-answers/
---

# Cited answers

How an agent answers a person's question about an agreement, so that the person never has to take the agent's word for it.

It works on agreements held as Universal Paper bundles. It only reads: it signs nothing and changes nothing.

It follows Research Notes 001 and 010 of Universal Paper. Research is not part of the Universal Paper language. Agreements do not depend on it, or on this skill.

## Four rules

1. **Every fact has a source.** A fact in your answer comes from the agreement's bundle, through an engine call you made in this conversation. It does not come from memory, from an earlier answer, from counting days yourself, or from how agreements of this kind usually work. A sum of values the engine returned is fine: show the parts.
2. **Words are quoted.** What the agreement says is given in its own words, from `render_text`. Your wording sits beside the quotation, never in place of it.
3. **An answer is for one state at one time.** It is true of the agreement as it stood at the time asked about. It is dated, not permanent.
4. **Silence is said.** When the question asks something the agreement does not decide, say so plainly. Never fill the gap. Silence needs a source too: say the agreement does not decide something only after asking the engine for it and finding nothing.

## Ask the engine, do not work it out

A Universal Paper agreement computes. Use that. An agent that reasons from the clause words gets things wrong that the engine gets right.

| You need | Ask | Do not |
|---|---|---|
| When something is due | `derive_state`, and read `due` | Count days from the clause |
| What is due later | `derive_state` at a later time, and read the due times | Say the engine lists nothing yet |
| A tier, a price, a status | `derive_state` at the time asked about | Read the list of events and infer |
| What happened over a period | `derive_state` at its start and its end, and the events between | Assume the latest state held all along |
| Whether a price on an invoice is right | `simulate_price_conformity` | Compare by eye |
| Whether a member is covered | `simulate_eligibility` | Infer from dates |
| What happens if someone acts | The matching `simulate_` call, before they act | Describe the clause and stop |
| The last moment to do something | Try it with `simulate_events` at the moment you expect and one second later, with `at` set after the deadline, and compare what the agreement then does | Subtract days, or stop at whether the event was accepted |
| A figure such as a quantity or a payment | The signed events: reports, payments, attestations, disclosures | Say it is not in the agreement |
| A fingerprint | `hash_object` | Compute it |

The calls named here are tools of the Universal Paper MCP server. Your client may show them with a prefix.

## The reply

Short. The person asked a question, so answer it.

1. **The answer**, in one to three sentences. Open with where it comes from and when: "From the signed agreement, as of May 2, 2027:". Answer in the terms the person asked. If they asked for a date, give the date first, and the exact time after it. Precision follows the answer. It does not replace it.
2. **What it rests on**: the one clause the answer turns on, quoted, and the results or events behind it. A few lines.
3. **What the agreement does not decide**, only if the question asked for it or assumed it. Mark it as a choice, a legal question, or a fact outside the agreement. If everything asked is answered, leave this part out.

Then stop. A simple question gets about 100 words. A question with several parts gets about 200. Do not add what you checked and found in order, tool names, fingerprints, or things nobody asked.

You may close with one next step. Say that it is your suggestion.

**Times.** Give a deadline exactly as `derive_state` returns it, written for a person: `2027-05-01T00:00:00Z` is "by the start of May 1, 2027 (00:00 UTC)". Never write it as another date. Not "April 30", and not "May 1" alone.

**Assumptions.** If the question assumes something the agreement shows otherwise, say so in the first sentence.

**Which agreement.** A bundle can hold several agreements. Say which one each date or figure belongs to: the master agreement, or a member's participation.

**Wording.** Keep a right a right: "may request an audit" is not "an audit takes place". Do not call anything a breach or a default, and do not say whether a term is good, standard or enforceable.

**Sealed values.** If the bundle has sealed values and you do not know that the reader may see them, use `render_text` with `hashes_only` and say the value is sealed.

## The record

The reply is for the person. The record is for everyone after them.

For every answer, keep a record beside the reply, not in it. It is one or more query traces, the format Research Note 001 publishes. Each trace is one engine call the answer rests on:

```json
{
  "format": "up-research/query-trace/0",
  "spec": "UP/0.1-draft",
  "asks": "Has the supplier paid the March fee?",
  "call": "derive_state",
  "inputs": { "at": "2027-05-02T00:00:00Z" },
  "state": [ { "chain": "sha256:...", "fingerprint": "sha256:..." } ],
  "verdict": { "clause": "fee", "period": "2027-03", "status": "overdue", "due": "2027-05-01T00:00:00Z", "amount": "66.43" }
}
```

- `inputs` holds everything you passed, other than the bundle, so that anyone can make the same call again.
- `state` names each agreement the call read, by its ChainId and its state fingerprint from `derive_state` at that time.
- `verdict` holds only the values your reply states, copied from the engine's output. Do not summarize or reword them.

Write the record wherever your setup keeps such things: a file beside the reply, a log, or an attachment. If the person asks how to check an answer, give them the record.

This is what a set of answers gains from it:

- **Anyone can recompute any answer.** Same call, same inputs, same state fingerprint, same verdict.
- **A new signed event sorts the whole set.** Every answer whose state fingerprint no longer matches the current one is out of date, and every other answer still holds until a date it depends on passes.
- **Two answers that disagree show up.** Same state, same call, same inputs, different verdict means one of them is wrong.

## A copy

A reply to the person who asked is not a copy, however it is written down or delivered. It carries no fingerprints.

Only when the person says the reply will be forwarded to someone else, or filed and acted on later, close it with two lines so it can stand without the record:

> Answered for: the agreement fingerprint, the state fingerprint, and the time asked about.
>
> Before acting on this, compare that state fingerprint with the current one. If they differ, something was signed since, so ask again. If they match, ask again only if one of these dates has passed: the dates the answer depends on.

## Procedure

1. **Check.** You need the bundle. If you do not have it, ask. Run `validate_bundle`. If it reports agreement issues or forked chains, say so first. A rejected event changed nothing: mention one only if the question is about it.
2. **Ask the engine** what the question needs, from the table above.
3. **Quote** the one clause the answer turns on.
4. **Write the reply**, then read it against the engine's output. Every number, date and name must be there. If you give a count, count the list.
5. **Write the record.**

If the engine cannot be reached, say so, and answer nothing about the agreement.

## Checking an answer

Anyone can check an answer made this way, with any Universal Paper engine and without the agent that wrote it.

1. Each quotation appears, word for word, in the text `render_text` returns.
2. Each trace recomputes: the same call with the same inputs gives the same state fingerprint and the same verdict.
3. Each number and date in the reply appears in a verdict.
4. Each sentence of the reply is supported by a quotation or a verdict, or is marked as not decided by the agreement.

The first three are mechanical. The fourth needs a reader.

## The server is a convenience, not the source

The MCP server runs the reference engine for you. A local engine must be able to recompute every trace.

- Hosted: `https://mcp.universalpaper.org/mcp`
- Local, and preferred for an agreement that is not public: `uvx universal-paper-mcp`

## Worked answers

See [examples.md](examples.md).
