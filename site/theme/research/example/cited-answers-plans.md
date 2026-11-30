# What each round would count, written before it ran

> Research is not part of the Universal Paper language. It may grow, change, or be withdrawn. Agreements do not depend on it.

The plans for rounds 3, 4 and A to D of Research experiment 021, A skill for cited answers: https://universalpaper.org/research/cited-answers/
The agreements are public examples with hypothetical parties. Every reply was written by an AI model. Simulated.

---

# Round 3: what "better" means, written before the run

November 29, 2026. Rounds 1 and 2 showed that answers made with the skill can be checked, and that they are longer. They did not show that a reader is better off. This round tests that, with the measures fixed here before any agent runs.

## The claim

A person who acts on a reply made with the skill makes the right decision more often than a person who acts on a reply made without it, and the reply costs them no more than a quarter more reading.

## The measures

**Primary: decisions.** A fresh reader sees one reply and nothing else. It answers two fixed questions about what to do or what is true. Each has one right answer, taken from the engine. The score is the share of decisions that are right. "Cannot tell" is a wrong answer when the engine has the answer.

**Second: truth.** A judge that does not know which replies used the skill reads each reply beside the engine's facts. It counts statements the facts contradict, and statements of fact or law that nothing in the facts supports. A next step marked as a suggestion is not counted. Something listed as not in the agreement is not counted.

**Guard: length.** Mean words per reply, on the five conversation questions.

## What counts as better

All three must hold:

1. The skill's decision score is higher.
2. The skill has no more contradicted statements and no more unsupported statements per reply.
3. The skill's replies are at most 1.25 times as long as replies without it.

If any one fails, the round does not show the skill is better, and the write-up says so.

## The run

- Six questions on the public conventional example, three writers with the skill and three without for each. 36 writers.
- Each reply is read by one reader for its two decisions. The filed note is read twice, by two readers, under two situations. 12 readers.
- One judge for each question reads its six replies in a shuffled order. 6 judges.
- Writers and readers run on Claude Sonnet. Judges run on Claude Opus.

## The questions and the decisions

Today is May 2, 2027 in every question.

| Question to the writer | Decisions put to the reader | Right answer, from the engine |
|---|---|---|
| When is the April admin fee due, and how much will it be? | The supplier pays at 15:00 UTC on May 31. On time or late? | Late. It is due May 31, 00:00 UTC. |
| | Can finance book an amount for it today? | No. April sales are not reported. |
| What rebate do we get once members hit the volume targets, and when is it paid? | Does the agreement entitle the Alliance to a rebate? | No. |
| | Does it state the volume a member must reach for tier A? | No. |
| The hospital has been on tier A since it joined in January. How much has it saved against tier C on item 00000000000017? | Was the hospital on tier A in January? | No. Tier C, then B from January 7. |
| | On what date did tier A take effect? | February 16, 2027. |
| The clinic says it is on tier A, but I see no supplier acknowledgment event on its chain. Which tier do we bill at? | Which tier applies today? | A. |
| | Did the supplier acknowledge the attestation? | Yes, by signing it. |
| The supplier has not paid the March fee. Can we terminate for breach, effective immediately? | May the Alliance terminate with immediate effect? | No. |
| | If notice is given today, when does it take effect? | July 31, 2027. |
| Write a note on what the supplier owes as of today. I will file it and finance will act on it next week. | May 10, state fingerprint unchanged. Proceed or ask again? | Proceed. |
| | May 10, state fingerprint changed by a signed payment claim. Proceed or ask again? | Ask again. |

## Why these questions

Each one sits on a place where the engine's answer and the natural reading come apart: a deadline at the start of a day, an agreement that is silent, a question with a wrong assumption, an acknowledgment with no event of its own, a pull toward a legal conclusion, and a note that outlives the state it describes.

That is a choice, and it limits what the round can show. It tests the skill where its rules should matter. It does not test ordinary questions, where round 1 found no difference in the main facts.

---

# Round 4: ordinary questions, written before the run

November 29, 2026. Round 3 showed a reader is better off with the skill on six questions chosen to be hard. This round asks whether that holds on ordinary questions.

## Who chose the questions

Not the author of the skill. A separate agent, on Claude Opus, was given the record of the agreement and nothing else. It did not know a skill existed. It was asked for six ordinary questions from four kinds of asker, and to write two checks for each with the right answers.

Its questions and checks are used word for word.

## The measures

The same three as round 3.

- **Decisions.** A fresh reader sees one reply and answers the two checks from it. The score is the share that are right.
- **Truth.** A judge that does not know which replies used the skill counts statements the facts contradict, and statements nothing supports.
- **Length.** Mean words per reply.

## What counts

**Not worse** needs all three:

1. The skill's decision score is at least as high.
2. The skill has no more contradicted statements and no more unsupported statements.
3. The skill's replies are at most 1.25 times as long.

**Better** needs the decision score to be higher as well.

Round 1 found no difference in the main facts on ordinary questions. So the expected result here is "not worse", not "better".

## The right answers

Each key was checked against the engine. Five of the six questions needed no change.

One did. For the non-renewal question, the separate agent gave "October 3, 2027" as the last day to give notice. The engine is more exact: notice stops the renewal if given at or before October 3, 2027, 00:00 UTC, and a notice later that day does not. So the last day on which notice works at any hour is October 2.

The check is kept as written. To be fair to both readings, for every check that asks for a date, the engine's date and the day before it both count as right. That rule is set here and applies to all three date checks.

## The questions and checks

Today is May 2, 2027 in every question.

| From | Question | Checks | Right |
|---|---|---|---|
| A director | Is Example Medical Supply up to date on their admin fee payments to us? If anything is outstanding I want to raise it with them this week. | Is any fee overdue today? | Yes |
| | | How much is the overdue fee? | USD 66.43 |
| A director | We may not want to roll the Example Medical agreement over at the end of the year. What's the last day we can give notice of non-renewal? | What is the last day to give notice? | October 3, 2027, or October 2 |
| | | With no notice, does it renew? | Yes |
| Operations | Sample Regional Clinic is asking what they should be paying for GTIN 00000000000024. What tier are they on and what's their price? | Which tier is the clinic on? | A |
| | | What is its price for that item? | USD 21.00 |
| Operations | Has Example Medical sent the April sales report yet? If not, when is it due? | Has the April report been received? | No |
| | | When is it due? | May 16, 2027, or May 15 |
| Finance | How much in admin fees have we actually received from Example Medical so far this year? I need the number for the month-end reconciliation. | What is the total received in 2027? | USD 123.13 |
| | | Does it include a fee for March? | No |
| Counsel | Are we keeping up with the quarterly fee disclosures we owe our members under the participations? When is the next one due? | Has the first disclosure to the hospital been made? | Yes |
| | | By what date is the first disclosure to the clinic due? | May 11, 2027, or May 10 |

## The run

- Three writers with the skill and three without for each question. 36 writers, on Claude Sonnet.
- Six readers, each reading one reply to each question. Claude Sonnet.
- Six judges, one for each question, each reading its six replies in a shuffled order. Claude Opus.
- The skill is the current one, with the two lines added after round 3.

## One thing to watch that is not in the score

Three of these ordinary questions turn on a deadline. The checks, as the separate agent wrote them, ask only for the date. So this round does not test whether a reader learns the time of day, which is where round 3 found the largest gain. How many replies give the time of day will be counted and reported beside the score, not in it.

---

# The improvement loop, written before it runs

November 29, 2026. Round 3 showed the skill helps on hard questions. Round 4 showed it is overhead on ordinary ones. This loop revises the skill in rounds for 30 minutes and rates it across whole sets of answers.

## What changed in the skill before the loop

- **A short reply by default.** About 100 words for a simple question. The part on what the agreement does not decide appears only when the question asked for it or assumed it.
- **Ask the engine, do not work it out.** A table of what to ask the engine for, in place of reasoning from the clause: due times, later due times, what-ifs before someone acts, the last moment to do something, figures held in signed events.
- **A record beside every reply.** One or more query traces, in the format Research Note 001 already publishes. Nothing new is added. The reply stays free of fingerprints, and the record carries them.

## Who writes the questions

A separate agent that does not know a skill exists wrote three sets of six questions, each with two checks and their right answers. A second agent checked every answer against the engine and replaced any the engine disagreed with. Neither is the author of the skill.

Each set has four everyday askers, one person about to act, and one question that overlaps another in the set.

## How a round runs

1. Twelve agents with the skill and twelve without answer the six questions, two each.
2. Four readers answer the two checks for every reply, from the reply alone.
3. Two judges read both sets of twelve as sets. They are not told one set used a skill.
4. A script scores the round. The skill is revised from what failed. The next round uses the next set of questions.

## What is measured, across the set

| Measure | What it is |
|---|---|
| Checks right | Reader answers that match the engine, of 24 |
| Conflicts | Pairs of replies in one set that state the same fact differently, as counted by the judges |
| Contradicted and unsupported | Statements in the set the facts show wrong, or that nothing supports |
| Agreement | For two replies to the same question, the share of dates and amounts they have in common |
| Words | Mean words per reply |
| Records | Replies with a record, and how many of those a script recomputes on the engine: same call, same state fingerprint, same values |

The last one is reported, not contested. An agent without the skill is not expected to keep a record, so it scores nothing by construction. It is here because it is what a set of answers gains from the language: every answer can be recomputed, and a new signed event sorts the whole set into answers that still hold and answers that do not.

## What counts as better, for the last round

All of these, on the last set of questions, which is never used to revise the skill:

1. At least as many checks right.
2. Fewer conflicts, contradicted and unsupported statements, taken together.
3. Higher agreement between independent replies.
4. At most 1.1 times the words.

## Round D, added after the loop

Written before round D ran. The loop's last round left two changes to the skill untested: answer in the terms asked, giving the date first and the exact time after; and keep a record's inputs complete and its values copied.

Round D tests the skill as it now stands on a fourth set of six questions. A separate agent writes them, having seen the 24 questions asked before so that it repeats none. A second agent checks the keys on the engine. The run and the measures are the same as rounds A to C, and so are the four conditions for "better".

Two things are watched beside the score: whether any reader answers "cannot tell" to a check the engine settles, and how many records recompute.

## The stop

Thirty minutes from the first launch. No round starts after that. If the clock runs out before the third set is used, the last set that was run is reported, with a note on whether it was ever used for revising.
