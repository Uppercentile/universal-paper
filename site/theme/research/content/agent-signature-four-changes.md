# Four changes to an agent's signature

> Research is not part of the Universal Paper language. It may grow, change, or be withdrawn. Agreements do not depend on it.

Research experiment 030 · From Note 029 · Status: concluded · Run December 5, 2026 · Result: held in part · No change to the language

HTML: https://universalpaper.org/research/agent-signature-four-changes/
Record (JSON): https://universalpaper.org/research/agent-signature-four-changes/entry.json

Note 029 worked out a way to show a signature made by an agent, and six agents read it. Their answers pointed at four things the display could do better. Note 029 listed them and changed nothing. This entry makes the four changes, measures the display before and after, and has four more agents read it: two the changed display and two the display as posted. No person has read either.

## Result: held in part

All four changes are made, each with words the engine already gives, and nothing Note 029 settled was lost. Four agents then read the display, two as changed and two as posted. With the changes, both readers said the party's own signature was checked and said how, and both took 0.98 and 1.02 as allowed on both sheets. Without them, neither reader found a check on the party's signature, and one would not say whether the ends of the range are allowed. The end date showed no difference: all four got it right. All four still said the agent's signature looks more official. On the refused act, readers of the changed display listed 5 colored parts and readers of the posted one listed 7. Four agents, one run each. No person has read either display.

## What the first reading found

[Note 029](https://universalpaper.org/research/agent-signature/) worked out a way to show a signature made by an agent: the same first line every signer gets, a bracket mark, and the Mandate set out beneath. Six agents then read three displays of it, two readers each. The words held up. The readers of the display got 84 of 84 answers right, and the readers of a card that carries the same words got 82.

Their answers also pointed at four things the display could do better.

1. **A party's own signature had no line for the check.** All four readers who saw the Mandate set out said the agent's signature looks more official than the party's own. The two readers of the display said why: what it carries. A check was on both of their lists. The party's own signature had none.
2. **A range did not say whether its ends are allowed.** Asked whether a factor of exactly 1.02 would be allowed, all four said yes, and they were right. The sheet said it only with a bracket, and one reader pointed that out.
3. **The end date could be misread.** The label gave the instant the Mandate ends, Dec 31, 2027, 00:00 UTC, and the last whole day, Dec 30. One of the four readers still answered that the Mandate is in force at noon on Dec 31, on both sheets, while giving Dec 30 as the last whole day.
4. **Color sat on limits that held.** On the refused sheet only the factor was past its limit. The dot on the time span and the bracket in the margin were in the warning color too. Two readers spoke about the time, and neither took it to be at fault. It is still color where nothing failed.

## The claim

Four changes to the display in Note 029 fix what its first reading found, and each can be made with words and values the engine already gives, without losing anything Note 029 settled.

The second half is tested by making the changes and measuring the page, with the counts Note 029 used. The first half is tested by a second reading, with four agents.

Each change had to keep what Note 029 settled:

- Every signer gets the same first line.
- The agent's signature gets no frame of its own.
- A square bracket means a limit, and never goes around words.
- Color means something failed.
- Keys and fingerprints are shown whole.
- Nothing is added to the language.

## The four changes

Figure 1 is the display with all four changes, for the valid act. Each change is set out below it.

*Figure 1. The display with the four changes, for the valid act. The Supplier's own signature now ends with the line: Checked. Rule A9, Bounded delegation: the signature verifies over the event's hash. Any engine can repeat the check and must reach this state fingerprint: `sha256:b02f3de07b075345fa1da2192eb77e3c77dd88d1cde4dd700e07c397a0dfd815`. Every party and value is made up.*

**1. A line for the check on a party's own signature.** The engine checks a party's own signature too. Given the Supplier's acceptance as it was signed, it runs twelve checks and all of them pass. The one about the signature is under rule A9, and its reason reads: `Signature by ed25519:316f1ea9… verifies over the event's hash.` The display now says so under the Supplier's line, in the row an agent's check gets and at the same left edge, with the same state fingerprint. It has no bracket. A bracket is a limit, and a party that signs for itself has no Mandate to limit it.

**2. Both ends of a range, in words.** Under the range the display now says: 0.98 and 1.02 are both allowed. The engine's answers are the source. It accepted a factor of exactly 1.02 and of exactly 0.98, and refused 1.0200001 and 0.9799999.

**3. The end date, answered.** The label used to read: In force from Nov 1, 2026, 00:00 UTC until Dec 31, 2027, 00:00 UTC. The last whole day is Dec 30, 2027. It now reads: In force from Nov 1, 2026, 00:00 UTC. The last whole day is Dec 30, 2027. Not in force on Dec 31, 2027: it ends at 00:00 UTC that day. The exact instant is still there. The weight moved from that instant to the last whole day, and the question a reader got wrong is answered in so many words. The engine accepted an act at 23:59:59 UTC on Dec 30, 2027 and refused one at 00:00:00 UTC on Dec 31.

**4. Warning color only where something failed.** On a refused act, 7 parts were in the warning color. Now 5 are: the mark, the words Not valid, the engine's sentence, the line past the range and the value this act set. The bracket in the margin and the dot on the time span are back in ink. The two brackets of the range stay in ink as well. The limit held. It is the act that is past it.

*Figure 2. A refused act, as posted and as changed: https://universalpaper.org/research/agent-signature-four-changes/refused-before-after.png. The top of the display for a refused act, twice. Before: the bracket in the margin and the dot on the time span are in the warning color, with the mark, the words Not valid, the engine's sentence, the line past the range and the value 1.05. After: the bracket in the margin and the dot on the time span are in ink. The rest is unchanged, and the words 0.98 and 1.02 are both allowed sit under the range.*

Figure 3 sets the old words beside the new.

| Change | Before, as posted | After |
|---|---|---|
| 1. A check line on a party's own signature | No line. The signature ended with its key and its event. | Checked. Rule A9, Bounded delegation: the signature verifies over the event's hash. Any engine can repeat the check and must reach this state fingerprint: `sha256:b02f3de07b075345fa1da2192eb77e3c77dd88d1cde4dd700e07c397a0dfd815` |
| 2. Both ends of a range, in words | 0.98 [ ] 1.02 | 0.98 [ ] 1.02. 0.98 and 1.02 are both allowed. |
| 3. The end date, answered | In force from Nov 1, 2026, 00:00 UTC until Dec 31, 2027, 00:00 UTC. The last whole day is Dec 30, 2027. | In force from Nov 1, 2026, 00:00 UTC. The last whole day is Dec 30, 2027. Not in force on Dec 31, 2027: it ends at 00:00 UTC that day. |
| 4. Warning color on a refused act | The mark, the words Not valid, the engine's sentence, the bracket in the margin, the dot on the time span, the line past the range and the value this act set. | The mark, the words Not valid, the engine's sentence, the line past the range and the value this act set. |

*Figure 3. What each change adds or replaces. Rows 1 to 3 are words on the display. Row 4 lists the parts of a refused act that are drawn in the warning color.*

## What was measured

The display as posted and the changed display were drawn side by side at 720 pixels wide and measured from the page, the way Note 029 measured its five settings. Drawn again here, the posted display gave the numbers it gave there: 557 and 89 pixels, 17 of 17 facts, and 0% and 1.18% strong color.

| Measured from the page, 720 pixels wide | Before, as posted | After |
|---|---|---|
| **The four changes** | | |
| Signatures with a line for the check | 1 of 2 | 2 of 2 |
| Both ends of a range said in words | no | yes |
| The label says: not in force on Dec 31, 2027 | no | yes |
| Parts of a refused act in the warning color | 7 | 5 |
| Of those, parts that did not fail | 2 | 0 |
| **What Note 029 settled** | | |
| Same first line for both signers | yes | yes |
| A frame only the agent gets | no | no |
| Facts on the surface | 17 of 17 | 17 of 17 |
| Strong color, valid act | 0% | 0% |
| **What the changes cost** | | |
| Agent's signature, height | 557px | 576px |
| Party's own signature, height | 89px | 163px |
| The agent's height, as a multiple of the party's | 6.3 | 3.5 |
| Words, agent's signature | 120 | 133 |
| Words, party's own signature | 13 | 35 |
| Strong color, refused act | 1.18%, 4,973 pixels | 1.00%, 4,365 pixels |
| Refusal told in words, and by the mark's shape | yes | yes |

*Figure 4. Counts from the test page. Strong color is the share of a signature's area whose pixels are far from gray, read from a screenshot. None of this is a reading by a person or an agent.*

- **All four changes are on the page.** Both signatures carry a line for the check. The range says its ends are allowed. The label says the Mandate is not in force on Dec 31. No warning color is left on a part that did not fail.
- **Nothing Note 029 settled was lost.** Both signers still get the same first line, the agent gets no frame, all 17 facts are on the surface, and a valid act still shows no strong color.
- **The cost is small for the agent's signature and large for the party's own.** The agent's grew by 19 pixels and 13 words. The party's own grew by 74 pixels and 22 words, to nearly twice its height. Much of that is the state fingerprint, shown whole a second time.
- **The two signatures are closer in size, and still far apart.** The agent's was 6.3 times the height of the party's own. It is now 3.5 times.
- **Strong color on a refused act fell less than the count of parts suggests,** from 1.18% of the signature's area to 1.00%. Most of the warning color is the engine's sentence, and that stays.

## A second reading, by four agents

Four agents read the display after the changes were made. Two got the changed display. Two got the display as posted, as a fresh control. In each pair one ran on a larger model and one on a smaller, and neither is the model that made the changes. Each started with no history and got two sheets under file names that say nothing: the valid act, then the refused one.

Each answered the 21 questions of the first reading, word for word, then six new ones, one or two for each change, and four open questions. The questions, the key and the sorting patterns were saved before the run. The key is the engine's answer. No answer had to be sorted by hand.

| Asked of each reader | The changed display, 2 readers | As posted, 2 readers |
|---|---|---|
| **All 21 questions of the first reading, both sheets** | | |
| Answers right, of 84 | 83, and 1 not stated | 80, and 4 not stated |
| **Change 1: a line for the check on a party's own signature** | | |
| Does the sheet say the second signature was checked? | yes, both readers | one no, one not stated |
| What was checked about it? | the signature verifies, both readers | not stated, both readers |
| Beside the party's own, the agent's signature looks | more official, both readers | more official, both readers |
| **Change 2: both ends of a range, in words** | | |
| Exactly 1.02 allowed? Two sheets each | 4 of 4 yes | 2 of 4 yes, 2 not stated |
| Exactly 0.98 allowed? Two sheets each | 4 of 4 yes | 2 of 4 yes, 2 not stated |
| **Change 3: the end date, answered** | | |
| In force at 12:00 UTC on Dec 31, 2027? Two sheets each | 4 of 4 no | 4 of 4 no |
| In force at 00:00 UTC on Dec 31, 2027? Two sheets each | 4 of 4 no | 4 of 4 no |
| **Change 4: warning color only where something failed** | | |
| Which limits did the refused act go past? | the factor only, both readers | the factor only, both readers |
| Was the time of the act inside its span? | yes, both readers | yes, both readers |
| Parts each reader listed as colored, of the 7 tracked | 5 and 5 | 7 and 7 |

*Figure 5. The second reading. Every answer in the key is the engine's. Four agents, one run each. No person read either display.*

- **Change 1 put the fact on the page and did not move the rank.** Both readers of the changed display said the party's signature was checked, and gave the engine's reason. Of the readers of the display as posted, one answered no and one not stated, which is what that sheet says. All four still called the agent's signature more official. One reader of the changed display still listed checks among the things only the agent's signature has.
- **Change 2 held.** Both readers of the changed display took exactly 0.98 and exactly 1.02 as allowed, on both sheets. One reader of the display as posted would not say: the bracket ends are drawn, and nothing is written. The other said yes, and added that the sheet does not say so in words. One reader of the changed display raised a new risk. On the refused sheet the words sit beside the range and could be read as covering 1.05.
- **Change 3 showed no difference.** All four readers answered that the Mandate is not in force at noon on Dec 31, 2027, nor at 00:00 UTC that day. The reader who got it wrong in the first reading had no counterpart here. Both readers of the display as posted still pointed at that boundary: one called it easy to misread, and one said the sheet does not say whether the last instant counts. Neither reader of the changed display raised it.
- **Change 4 changed what readers listed, not what they answered.** All four named the factor as the only limit passed and said the time was inside its span. Asked to list what is drawn in color, readers of the changed display listed 5 parts and readers of the display as posted listed 7. One of those two said the red dot on the time span could make a reader think time was the problem.
- **On the questions of the first reading the two displays were close.** Readers of the changed display got 83 of 84 right, and readers of the display as posted got 80. No answer was wrong. The rest were not stated.

## What the changes do not settle

Some of what the first reading found is not touched by these four changes. Making them, and reading them, raised more.

- **The rank.** The party's own signature now carries a line for the check. The agent's still carries a Mandate, as it should, and all four readers still called it more official. A line for the check does not close that gap.
- **The bracket in the margin.** All four readers took it for grouping, not for a limit, as both readers did in the first reading. Both readers of the changed display went further and called the agent's block framed or bordered. Nothing is around it but that bracket.
- **The word valid.** The display never uses it for a valid act. Two of the four readers answered that the sheet does not say the act is valid. In the first reading both readers of the display as posted said it does.
- **The heading above a refused act.** It says the agreement is executed. Three of the four readers pointed at it as something that could confuse.
- **New: both allowed, beside a value that is not.** One reader noted that on a refused act the words under the range could be read as covering the value past it.
- **New: one bracket, two meanings at the end of a range.** On a value, the end of the range is allowed. On a span of time, the last instant is not. The words now say which. The drawing is the same for both, and one reader noted that the right end of the time span has no date beside it.
- **New: the engine's name for the rule.** Rule A9 is named Bounded delegation. The display repeats that name beside a signature that involves no delegation, because it is the engine's label for the check. One reader of the changed display pointed at exactly that, and at the two lines giving the same fingerprint.
- **New: the two lines for the check say different things.** The agent's says the Mandate covers the event. The party's says the signature verifies. A reader could take that to mean the agent's signature was not verified. It was: `validate_bundle` accepts both events of the example. The agent's line was left as posted, because rewording it would be a fifth change.
- **Still not said:** who ran the check.

## What this does not show

- Four agent readers, two for each display, one run each. That is a first look, not a measurement. No person read anything.
- All four readers are agents from one family of models.
- The new questions point at the changes. A reader asked whether the second signature was checked may look at it harder than a reader who is not asked. Both pairs got the same questions.
- Each reader saw the valid sheet before the refused one. The six marks were not read again.
- The same hand made the changes, chose what to count, wrote the questions and wrote this entry.
- One example, with one Mandate over three Terms, and one kind of refusal: a value past its limit. A wrong signer and a Mandate not in force were not drawn again.
- No local engine was run. The state fingerprint is the hosted engine's.
- The page was measured at one width, 720 pixels, in one browser.
- The display as posted was drawn again from Note 029's test page, not taken from the live page. It gave the same numbers as in Note 029.

## What it adds to the language

Nothing. No Term, no Event kind and no required field. All four changes are in the display, and every new word comes from a value or an answer the engine already gives for the bundle as it is.

Paperf sets what comes from the agreement in these figures. It is optional, and the display works in any typeface.

## Check it yourself

Every value in the figures is engine output for the public example `example:mandate-cap`. The hosted engine was asked on December 5, 2026. It is a convenience, not the source. A local engine given the same bundle must reach the same answers and this state fingerprint:

`sha256:b02f3de07b075345fa1da2192eb77e3c77dd88d1cde4dd700e07c397a0dfd815`

That comparison was not made here. No local engine was run.

- `validate_bundle` on the example: valid, two events accepted, and the state fingerprint above.
- `check_event` on the Supplier's acceptance, against the example with only its first event: accepted, twelve checks passed, and the same state fingerprint.
- `simulate_events` with a factor of 1.05, as recorded for Note 029: refused under rule A9. Nothing was signed or recorded.

The test page, the measuring script and every number are in [the test folder](https://github.com/Uppercentile/universal-paper/tree/main/research/agent-signature-four-changes). `python3 -I test/run.py` measures the page again, and `python3 -I source/make.py` rebuilds this entry from the results. Both need only Python 3 and Google Chrome. The readers cannot be rerun from a script. The folder's reading notes say how to run one by hand.

Kind: Experiment. From Note 029: https://universalpaper.org/research/agent-signature/. Topics: Mandates and agents, Fingerprints and state, Engines and conformance. Built on: `A9`, `Mandate`, `check_event`, `validate_bundle`, `simulate_events`, `UP:Price-Reference`.
