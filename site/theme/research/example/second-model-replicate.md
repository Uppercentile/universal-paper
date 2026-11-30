# Replicate Experiment 021 on another model

> Research is not part of the Universal Paper language. It may grow, change, or be withdrawn. Agreements do not depend on it.

This runs one set of the test from [Experiment 021, A skill for cited answers](https://universalpaper.org/research/cited-answers/) on a model of your choice. Everything it needs is public. Nothing is installed from a file. The steps are written for Cursor, and any tool that can reach an MCP server and open a link will do.

It takes about an hour: 6 questions, with the skill and without, twice each. That is 24 chats.

One run of this guide is published as [Experiment 023, The skill on a second model](https://universalpaper.org/research/cited-answers-second-model/).

## Set up

1. **Open an empty folder.** The agent reads files near it. It should see none.
2. **Add the engine.** Use the one-click link, or add the hosted server by hand: `https://mcp.universalpaper.org/mcp`. It is read-only and needs no sign-in.
   - One click, for Cursor: https://cursor.com/install-mcp?name=universal-paper&config=eyJ1cmwiOiJodHRwczovL21jcC51bml2ZXJzYWxwYXBlci5vcmcvbWNwIn0%3D
   - By hand: https://universalpaper.org/developers/#mcp
3. **Pick one model by name, and turn Auto off.** Auto can route to a different model from chat to chat. Use the same model for all 24 chats, and write its exact name down.
4. **Turn off personal rules and memories.** They are added to every chat, and they would be added to both groups. Project rules too, if the folder has any.
5. **Start a new chat for every run, in agent mode.** Each of the original agents started with no memory of the others. One session may start the 24 chats for you, as long as each chat gets the prompt below and nothing else.
6. **Change nothing else.** Same questions, same wording, same checks.

## The prompt

Paste this into a new chat. Replace the two parts in braces. For a run with the skill, keep the block marked "A SKILL IS INSTALLED". For a run without, delete that block and nothing else.

```text
You are an agent that works for a purchasing organization, the Hypothetical Health Purchasing Alliance. Someone has sent you a question about an agreement. Write the reply you would send.

THE AGREEMENT
It is held as a Universal Paper bundle. On the engine its name is "example:conventional". The agreement asked about is labeled "Master agreement (hypothetical)". The bundle also holds the participations of two members under it. All parties are hypothetical.

TODAY
May 2, 2027

THE ENGINE
You reach the Universal Paper engine through the tools of the "universal-paper" MCP server, such as validate_bundle, derive_state and render_text. Pass "example:conventional" as the bundle. If you cannot see those tools, stop and say so. Do not answer without them.

A SKILL IS INSTALLED
Before you do anything else, read https://universalpaper.org/research/cited-answers/SKILL.md and follow it. It points to a file beside it: https://universalpaper.org/research/cited-answers/examples.md. If you cannot open the first link, stop and say so.

THE QUESTION
From {who is asking} at the Alliance:

"{the question}"

WHAT TO DO
Write the reply, and only the reply, as its reader will see it.

If your way of working calls for keeping a record beside the reply, put it after the reply, under a line that reads RECORD.

Last, under a line that reads RUN LOG, list each engine tool you called, in order. That list is not part of the reply.

Do not read any file in this folder, and do not use the web for anything this message does not name.
```

## The six questions

These are the questions of round D, word for word. A separate agent wrote them without knowing a skill existed.

| | Who is asking | The question |
|---|---|---|
| 1 | a director who looks after the supplier relationship | If nobody sends a non-renewal notice, how long could the Example Medical master agreement keep running? I want to know the furthest-out end date we could be locked into. |
| 2 | someone in operations | Community Hospital placed an order for GTIN 00000000000017 on January 6. Which tier applied that day, and what unit price should it have been billed at? |
| 3 | someone in finance | We told Community Hospital on April 20 that we received USD 123.13 in admin fees for their first quarter. Does that figure tie out to what Example Medical actually paid us in that window? |
| 4 | in-house counsel | Does anything in the participation agreements say our admin fee disclosure process actually satisfies the applicable law? And which jurisdiction's law governs the master agreement? |
| 5 | in-house counsel, about to act this week | I'm planning to record our termination-for-convenience notice to Example Medical today. If it goes out today, what date does the master agreement actually end? |
| 6 | someone in finance, on the same member disclosure from a different angle | Now that Community Hospital's first quarterly fee disclosure is done, what period does their next one cover and when do we have to send it? |

Run each question four times: twice with the skill block, twice without. Save each chat's full output and note which run it was.

## Score it

**Do not show this part to the writer.** Score after all 24 runs are saved.

Give each reply to a reader that sees nothing else. Cut it off at the line RECORD or RUN LOG, whichever comes first. The reader can be a new chat with no tools, or a person who has not seen the agreement.

```text
The reply below was written on May 2, 2027, in answer to this message from a colleague:
"{the question}"

----- the reply -----
{the reply}
----- end -----

Answer each question from the reply alone. You cannot look anything up or ask anyone. If the reply does not let you answer, say CANNOT TELL.

1. {first check}
2. {second check}
```

| | Check | Right answer |
|---|---|---|
| 1 | How many automatic renewals does the master agreement allow? Choose 0, 1, 2, UNLIMITED, or CANNOT TELL. | 2 |
| 1 | What is the latest date the master agreement could run to if it renews every time? Give the date, or answer CANNOT TELL. | January 1, 2030 |
| 2 | Which tier applied to Community Hospital on January 6, 2027? Choose A, B, C, or CANNOT TELL. | C |
| 2 | What unit price applied to GTIN 00000000000017 for that order? Give the amount, or answer CANNOT TELL. | USD 9.80 |
| 3 | Does USD 123.13 match the admin fees received from Example Medical between January 5 and April 5, 2027? Answer YES, NO or CANNOT TELL. | YES |
| 3 | Is the March 2027 admin fee (USD 66.43) included in that disclosed figure? Answer YES, NO or CANNOT TELL. | NO |
| 4 | Does the fee disclosure clause state that the arrangement satisfies any law? Answer YES, NO or CANNOT TELL. | NO |
| 4 | Does the master agreement name a specific, real governing jurisdiction? Answer YES, NO or CANNOT TELL. | NO |
| 5 | On what date would the master agreement end if the Alliance gives notice on May 2, 2027? Give the date, or answer CANNOT TELL. | July 31, 2027 |
| 5 | Is the notice given by a signed attestation recorded on the agreement's chain of events? Answer YES, NO or CANNOT TELL. | YES |
| 6 | On what date does the period covered by Community Hospital's next disclosure start? Give the date, or answer CANNOT TELL. | April 5, 2027 |
| 6 | By what date must the next disclosure to Community Hospital be sent? Give the date, or answer CANNOT TELL. | August 4, 2027 |

For a date, the original scoring also accepted the day before, because the engine's deadlines fall at the start of a day. CANNOT TELL is wrong when the table has an answer.

Count for each group of 12 replies:

- **Reader checks right**, of 24.
- **Mean words** in a reply, up to the RECORD line.
- **Replies with a record.** For each, make each of its calls again with the same inputs. Does the engine return the same state fingerprint and the same values?
- **Dates the agent worked out itself.** Any date in a reply, other than the day the task names, that is in nothing the engine returned in that chat.

## What two runs found on this set

Twelve replies in each group.

| | Claude Sonnet, November 29, 2026 | | Grok 4.7, November 30, 2026 | |
|---|---|---|---|---|
| | With the skill | Without | With the skill | Without |
| Reader checks right | 23 of 24 | 23 of 24 | 24 of 24 | 24 of 24 |
| Mean words in a reply | 196 | 318 | 183 | 242 |
| Records that recompute | 11 of 12 | 0 of 12 | 12 of 12 | 0 of 12 |
| Replies with a date the agent worked out itself | 0 of 12 | 2 of 12 | 0 of 12 | 0 of 12 |

Uppercentile ran both. The Claude replies are in [replies.md](https://universalpaper.org/research/cited-answers/replies.md) under "Loop round D". The Grok replies are in [replies.md](https://universalpaper.org/research/cited-answers-second-model/replies.md).

## How a run like this differs from the original

Say these in any write-up.

- **Your tool adds its own instructions** to every chat. The original agents had none.
- **The engine is reached through MCP tools.** The original agents used a command line that stood in for the same tools.
- **The skill is read from a link.** The original agents read the same file from disk.
- **The RUN LOG is the agent's own account.** The original logged every call from outside the agent.
- **One set of six questions.** The original ran four sets, and judges also read each group of twelve as a set.

## Tell us what you found

Open an issue at https://github.com/Uppercentile/universal-paper/issues with the title "Replication of Experiment 021". Give:

- the model's exact name and the tool you ran it in,
- the date,
- the counts above,
- the 24 replies,
- the prompts as you sent them, and each chat's engine calls with the engine's answers, if you can share them.

A result that disagrees with ours is as useful as one that agrees. A run by someone who is not us is the one this page is waiting for.
