# An agent's signature that shows its Mandate

> Research is not part of the Universal Paper language. It may grow, change, or be withdrawn. Agreements do not depend on it.

Research note 029 · Status: exploring · Published December 5, 2026 · No change to the language

HTML: https://universalpaper.org/research/agent-signature/
Record (JSON): https://universalpaper.org/research/agent-signature/entry.json

A signature made by an agent raises a question that a party's own signature does not: was the agent allowed to do this? In Universal Paper the answer is already in the bundle. The Mandate is signed, its limits are data, and an act outside them is invalid. What is missing is a way to put that in front of the other side. This note proposes one and tests its parts.

## In brief

- **The idea.** Show an agent's signature as the same line a party gets, with a bracket mark, and its Mandate set out beneath.
- **The sign.** A square bracket means a limit. It is used at three sizes: around the act, down the margin of the Mandate, and at the two ends of a range.
- **The tests.** Nine drawings of eight kinds of mark at seven sizes, five settings at one width, 14 hypothetical acts through the engine, and a first reading by six agents.
- **The reading.** The words carried every fact, and every reader matched every mark. Readers still took the agent's signature for the more official one, and read the bracket in the margin as grouping.
- **The cost.** Nothing is added to the language. The display is optional, and it proves nothing by itself.
- **The status.** A proposal with counts and a first reading behind it. No person has read it.

## The setting

In the United States, recent legal writing treats the validity of a signature made by software as mostly settled. What stays open is authority: what the agent was allowed to do, and whether the other side could have checked. A [law journal article from November 2026](https://www.mdpi.com/2075-471X/15/6/176) argues that a limit on an agent should count against the other side only if they could reach it, read it and rely on it at the time. The [model law on automated contracting](https://uncitral.un.org/sites/default/files/2424674e-mlautomatedcontracting-ebook.pdf) that UNCITRAL adopted in 2024 has a rule for attributing what an automated system does. This note takes no position on legal effect.

Two studies from 2026 point the same way from the reader's side. In [one, with 74 people](https://www.usenix.org/conference/soups2026/presentation/last), readers trusted a valid signature that came from the wrong signer. In [another, with 128](https://arxiv.org/abs/2601.16751), an explanation in plain language helped people spot a risky signature.

Universal Paper already holds what such a display needs. A Mandate is a signed grant of authority from a party to an agent, and the agent may be a person or software. It lists the kinds of Event the agent may sign, the roles it may act in, the Terms it may use, and a bound for every value. Rule `A9` makes an agent's Event valid only if a Mandate in force covers it. The Mandate travels in the bundle, so the other side holds the same limits the agent does.

The display is the missing part. For the example used here, the text the engine renders gives this line for the party an agent signed for: `Hypothetical Agent-Run Purchasing Cooperative (the Aggregator): signature over sha256:0dbddc6b20e878c5caaaf4f2aeb6b3bc498100c103863bc1c5b8887e087b059d`. It does not say that an agent signed.

*Figure 1. The signature section of the example agreement, as proposed. The agent's line reads: An agent proposed this agreement for Hypothetical Agent-Run Purchasing Cooperative, the Aggregator. Beneath it, inside one bracket in the margin: the Mandate and its dates, what the agent may do, each limit with this act placed against it, four keys and fingerprints shown whole, and the rule and state fingerprint. The other party's own signature follows as the same kind of line.*

## What the display has to do

Seven things, taken from the studies above, from earlier work on this site and from the language itself.

1. Say that an agent signed, and name the party it signed for.
2. Put the limits in front of the other side, whole and in plain words, not behind a click.
3. Set this act against each limit, so a reader sees where it falls.
4. Show keys and fingerprints whole. A key cut to its two ends is easy to imitate.
5. Give every signer the same line. An agent's signature is not a higher or a lower kind of signature.
6. Stay quiet when the act is fine, and be loud when it is not.
7. Prove nothing. Name the rule and the state fingerprint, so any engine can repeat the check.

And it has to do all of this without adding anything to the language.

## Eight marks, measured

The first proposal drew the act between two brackets, inside a square. Before refining it, it was set against seven other ways to mark an agent's act: square brackets in a row, at two spacings, round brackets, corner marks, a box, a rail under the act, a tether to a dot for the party, and a badge, the common pattern, as a control. That makes nine drawings of eight kinds.

Each was drawn by script at the size it would have beside 13, 14, 16 and 20 pixel type, as tall as Paperf's capitals and as heavy as its stems, and in tiles of 24, 32 and 48 pixels. Each was placed four ways on the pixel grid and turned to black and white, once clean and twice through a rough model of a scan. Every drawing but the first follows one rule: no gap narrower than a stroke.

Four things were counted. Whether the mark keeps its separate parts. How much of its ink differs from a party's own mark and from its own refused forms, from 0 for the same to 1 for nothing shared. How much ink it uses next to a party's own mark. And which of the six clause-form sketches on the [Visual systems](https://universalpaper.org/visual-systems/) page it is closest to.

*Figure 2. Nine drawings counted beside 16 pixel type. Brackets in a square, as first drawn: parts kept 0 of 4 clean and 0 of 4 through the scan model, 1.8 times the ink of a party's own mark, weakest pair 0.09 (not the agent). Cut. Parts run together. Square brackets, in a row: parts kept 4 of 4 clean and 4 of 4 through the scan model, 2.4 times the ink of a party's own mark, weakest pair 0.28 (not the agent). Shortlist, and the pick. Round brackets, in a row: parts kept 4 of 4 clean and 4 of 4 through the scan model, 2.1 times the ink of a party's own mark, weakest pair 0.31 (not the agent). Shortlist. Square brackets, in a row, opened up: parts kept 4 of 4 clean and 4 of 4 through the scan model, 2.5 times the ink of a party's own mark, weakest pair 0.27 (not the agent). Kept for small type. Corner marks: parts kept 4 of 4 clean and 2 of 4 through the scan model, 2.0 times the ink of a party's own mark, weakest pair 0.29 (not in force). Cut. Breaks up in the scan. Box: parts kept 4 of 4 clean and 2 of 4 through the scan model, 3.0 times the ink of a party's own mark, weakest pair 0.16 (not the agent). Cut. Heaviest, weak pair. Rail under the act: parts kept 4 of 4 clean and 4 of 4 through the scan model, 1.5 times the ink of a party's own mark, weakest pair 0.34 (not in force). Shortlist. Tether to the party: parts kept 4 of 4 clean and 4 of 4 through the scan model, 1.2 times the ink of a party's own mark, weakest pair 0.19 (a party's own). Cut. Reads as a party's own. Badge: parts kept 1 of 4 clean and 0 of 4 through the scan model, 1.8 times the ink of a party's own mark, weakest pair 0.14 (not valid). Cut. Parts run together.*

- The first proposal did not survive. Beside type, its parts ran together at every size and in every placement. In a tile it held in 2 of 4 placements at 24 pixels, 3 of 4 at 32 and 4 of 4 at 48. Its valid mark and its weakest refused mark differed by 0.04 to 0.13. It was also the closest of all to an existing sketch, the Window, at 0.46.
- The badge held together in 1 of 4 placements at 16 pixel type. Its valid and not valid forms differed by 0.09 to 0.16, and it was closest to the Duty sketch, at 0.39.
- The tether was the lightest, at 1.2 times the ink of a party's own mark, and for that reason could not be told from one: 0.19 to 0.22. The ink that adds weight is the ink that tells the two apart.
- A box needs room on all four sides, so the act inside it has to be drawn at about three fifths of its size. It used 3.0 times the ink and had a weak pair at 0.15 to 0.16.
- Corner marks broke up in the scan model at 16 pixel type, in 2 of 4 placements. They also have no wall for an act to break through.
- Three kinds kept their parts at 16 pixel type in every placement, clean and scanned, with no pair under 0.25: square brackets in a row, round brackets in a row, and the rail.
- The floor is set by the act mark, not by the brackets. A party's own mark kept its parts in the scan model in 1 of 4 placements at 13 pixel type, 3 of 4 at 14, and 4 of 4 from 16 up. With a third more room, the bracketed mark matched it. On a clean screen every size held.

Square and round brackets came out within 0.05 of each other on every count, so the choice between them was made on meaning. A round bracket says an end is not included, and it reads as an aside. The engine includes both ends of a value limit. The rail did as well on pixels with less ink, 1.5 times against 2.4. It was set aside on judgment, not on the count: it redraws the act smaller, it sits under the line like an underline, it is the closest of the three to an existing sketch, at 0.63, and it has no use at the other two sizes below.

## The bracket, refined

The refined idea is one sign with one meaning. A square bracket is a limit. It appears at three sizes: around the act, where it says an agent acted inside limits. Down the margin, where it holds the Mandate. And at the two ends of a range, where it marks a value's lowest and highest. Six rules came out of the tests.

1. **The act mark is not redrawn.** The agent's mark is the party's own act mark between two brackets. It is the same act, with limits around it.
2. **Brackets never go around words.** In a contract draft, words in square brackets are a blank or an open point. So the bracket in the margin is one bracket, on the left, and a set of allowed values is written in words.
3. **One shape.** Through the scan model a round bracket differed from a square one by only 0.34 to 0.37, the least of the four ends tried. Whether an edge is included is said in words.
4. **No wall means no limit.** An end with no bracket differed from a square one by 0.88 to 0.90. That makes it the right drawing for a limit on one side only, and the wrong one for an end that is merely not included.
5. **Four drawings cover every answer.** The engine gave seven different reasons for refusing 10 of 14 test acts. Each maps to one of three refused drawings, and the engine's own sentence is always printed beside the mark.
6. **The edges are said out loud.** Eight test acts at the edges showed that a value limit includes both ends and a Mandate's span includes its first instant and not its last. The label gives the instant and the last whole day, the form [Question 028](https://universalpaper.org/research/how-an-agreement-shows-time/) found readers follow.

*Figure 3. Four drawings. Inside limits: the act mark between two brackets. Past a limit: the act runs through a broken bracket, for a value above the maximum, below the minimum or outside the allowed set, and for a kind of event the Mandate does not allow. Not the Mandate's agent: a tall cross between the brackets, when the signing key is not the Mandate's agent or no valid signature speaks for the author. Mandate not in force: the act drawn before or after empty brackets. Below, each kind of limit: a range with a bracket at each end, a one-sided limit with one bracket, a set and any in words, and a span of time.*

Two of the refused drawings changed because of what was counted. Dotted brackets were the first idea for a Mandate that is not in force. At small sizes the dots drop out, and what is left is a party's own mark: the distance from it fell from 0.58 to 0.59 to 0.30 to 0.36. That is the worst mistake this display could make, so the act is drawn outside empty brackets, before them or after them. Those differ from the valid mark by 0.56 to 0.64 and 0.40 to 0.43.

For a signer who is not the Mandate's agent, a small cross between the brackets was the weakest pair in the test, at 0.25 to 0.30. A cross as tall as the brackets raised it to 0.36 to 0.38. Empty brackets differed most, at 0.64 to 0.65, but they were the closest of the three to the Window sketch, and an empty bracket pair is how a contract draft shows a blank.

## The setting around it

A mark does little alone. What surrounds it decides whether the limits reach the reader and whether the agent's signature is ranked above the party's own. Five settings were built at the same width with the same two signatures, an agent's proposal and the other party's own acceptance, and measured from the page.

*Figure 4. Five settings measured at 720 pixels wide. A. A card: agent's signature 689 pixels tall, party's own 89, same first line no, a frame only the agent gets yes, 17 of 17 facts on the surface, strong color 0.0 percent when valid and 2.14 percent when refused. B. One line each: agent's signature 72 pixels tall, party's own 89, same first line yes, a frame only the agent gets no, 5 of 17 facts on the surface, strong color 0.0 percent when valid and 4.44 percent when refused. C. A table: agent's signature 75 pixels tall, party's own 75, same first line yes, a frame only the agent gets no, 6 of 17 facts on the surface, strong color 0.18 percent when valid and 1.34 percent when refused. D. In the agreement's own signature section: agent's signature 557 pixels tall, party's own 89, same first line yes, a frame only the agent gets no, 17 of 17 facts on the surface, strong color 0.0 percent when valid and 1.18 percent when refused. E. A certificate: agent's signature 241 pixels tall, party's own 89, same first line no, a frame only the agent gets yes, 2 of 17 facts on the surface, strong color 0.73 percent when valid and 3.08 percent when refused.*

- **A card**, the first proposal, carried all 17 facts. It also gave the agent a frame, a header and a filled tile 58 pixels tall, next to a 12.5 pixel mark for the party. It makes an agent's signature look like the more official one.
- **One line each** treats every signer the same and leaves 5 of 17 facts on the surface. The limits are a click away, which is where the law article says they should not be.
- **A table** carries 6 of 17, and a key has to be cut to fit a cell.
- **A certificate**, the control, carries 2 of 17 and uses strong color when everything is fine. Its word is verified, which is a claim a display cannot back.
- **The agreement's own signature section** is the pick. Every signer gets the same first line, in the same type, with a mark of the same height. The agent's line then opens into its Mandate, held by one bracket in the margin that hangs from the mark's own bracket. It carries 17 of 17 facts, has no frame of its own, uses no strong color when the act is valid and 1.18 percent when it is refused.

The cost is height: 557 pixels against 89 for a party's own signature. That height is the Mandate. An agent's signature is longer because there is more to check, and the setting should not hide that.

Type follows the rule on the Visual systems page. What comes from the agreement, the sentence, the values, the keys, is set in Paperf here. Labels are in the page's own type. Both are optional. The display works in any typeface, and with the marks removed the sentence still says who signed and for whom.

These are counts of layout. The reading in the next section found that the same first line was not enough: readers still took the agent's signature for the more official one.

## A first reading, by six agents

Counts of pixels and layout say nothing about reading. So six agents read three displays of the same two cases, the valid act and the refused one: the pick, the card, and the text the engine gives today. Two read each display, one on a larger model and one on a smaller one. Neither is the model that drew the display. Each reader answered 21 questions for each sheet from the sheet alone, and the key was the engine's answer. Each then matched six marks, shown with no words, to six statements. The questions, the key and the sorting rules were saved before the run.

*Figure 5. Six agents, two for each display, 42 answers for each sheet. The pick: 42 right, 0 wrong and 0 not stated on the valid sheet, and 42, 0 and 0 on the refused sheet. Beside the party's own, both readers said the agent's signature looks more official. The card: 41 right, 1 wrong and 0 not stated on the valid sheet, and 41, 1 and 0 on the refused sheet. Beside the party's own, both readers said the agent's signature looks more official. The plain text: 5 right, 2 wrong and 35 not stated on the valid sheet, and 17, 0 and 25 on the refused sheet. Beside the party's own, both readers said the agent's signature looks the same. All six readers matched all six marks to the statement drawn for them.*

- **The words carry the facts.** The pick and the card hold the same words. Their readers got 84 and 82 of 84 answers right. The plain text gave 22 of 84, with 60 not stated.
- **Today's text misled.** It says that each party signs. One reader answered that the party itself had signed, and the other gave the party's key as the key that made the signature.
- **Every reader matched every mark.** That is 36 of 36, and it includes the two readers who had seen only plain text. They chose from a list of statements, which is easier than naming a mark cold.
- **The pick did not remove the rank.** All four readers of the pick and the card said the agent's signature looks more official than the party's own. For the card they named the frame, the header and the tag. For the pick they named what it carries: a Mandate, a check and a fingerprint. One said it has a frame, though the only thing around it is the bracket in the margin. Both readers of the plain text said the two look the same.
- **The bracket in the margin read as grouping.** Both readers of the pick said it groups what belongs to the act. Neither said it is a limit. The brackets at the two ends of a range were read as a range by all four, and the broken bracket as an act past a limit by three of four. So the sign held its meaning at two sizes and not at the third.
- **The end date still caught one reader.** One of four answered that the Mandate is in force at noon on Dec 31, 2027, on both sheets. The same reader gave the last whole day correctly as Dec 30.
- **A square bracket was read as included.** All four took a factor of exactly 1.02 as allowed, which is the engine's answer. The sheet says it only with a bracket, and one reader noted that.
- **What readers raised.** The word valid is never used for the valid act. Nothing says who ran the check. And the header says the agreement is executed above an act that was refused a day later.

Four changes follow from this. None is made or tested yet. Give a party's own signature its own line for the check, so both signatures carry one. Say in words that both ends of a range are included. Answer the end date in the label itself: not in force on Dec 31. And color only the limit that failed. On the refused sheet the dot on the time span is drawn in the warning color too, though the time was inside its limit. The two readers who mentioned it took the time to be inside.

This is a first look. Two readers for each display, one run each, all agents from one family of models, and no person. Each saw the valid sheet first. Only one kind of refusal was shown. One reader left out 18 answers for each sheet because of how the prompt laid out the reply, and gave them when asked again. One reported a line of this project's notes in its context, which named this work and said nothing about the display. The sheets, the prompt, every answer and the sorting are in the test folder.

## What it adds to the language

Nothing. No Term, no Event kind and no required field. Every value in the display is already in the bundle or is an answer an engine gives today: the Event and its signature, the Mandate and its scope, the result of rule `A9`, and the state fingerprint.

The display is a reading aid and proves nothing. A drawing of a valid mark can be made for an invalid act. What settles it is the check. The hosted engine gave every answer here. It is a convenience, not the source. A local engine given the same bundle must find both Events valid and reach the same state fingerprint for December 2, 2026: `sha256:b02f3de07b075345fa1da2192eb77e3c77dd88d1cde4dd700e07c397a0dfd815`. That check was not done here.

## What we are not sure about

- No person has read it. Six agents did, two for each display, one run each. That is a first look, not a measurement. Every other number here is a count of pixels or of layout.
- Readers took the agent's signature for the more official one in the pick too. Whether a check line on a party's own signature evens that out is not tested.
- Both readers of the pick took the bracket in the margin for grouping. Whether one sign can keep one meaning at three sizes is open.
- Only the mark for a proposal was drawn and counted. An acceptance and an attestation between brackets were not.
- One example, with one Mandate over three Terms. A Mandate over twenty Terms would make a long signature, and nothing here says how to shorten it without hiding a limit.
- The Window sketch on the Visual systems page is also a pair of brackets. That is either a shared meaning, a limit in time, or a collision. No set of marks has been drawn, so it is not decided.
- The cut lines are a judgment: four of four placements, and no pair under 0.25. The first drawings were too tight to be a fair test. They were redrawn by one rule and run again, and the box and corner marks were redrawn a second time.
- The scan model is a blur and a threshold, not a scanner or a printer.
- A Mandate has an end date and no field for taking it back early. The display can say a Mandate was in force by its dates. It cannot say nobody withdrew it.
- A value checked against a real limit has to be unsealed, under a rule that is still provisional. A sealed value was not drawn.
- The same hand drew the marks, chose what to count, picked the winner and wrote the questions for the reading.
- Whether any of this changes what a signature means in law is not claimed.

If you have a view, or evidence either way, [open an issue](https://github.com/Uppercentile/universal-paper/issues) and mention Note 029.

## For agents and tools

The test pages, the scripts that run them, the engine's answers, the readers' sheets and answers, and every result are in [the test folder](https://github.com/Uppercentile/universal-paper/tree/main/research/agent-signature). To draw this signature from a bundle:

1. Run `validate_bundle`. If an Event is not valid, show the engine's reason and stop.
2. For each signature that names an agent and a Mandate, read the Mandate from the bundle: its principal, its agent, its dates and its scope.
3. Write the sentence from the Event: an agent, the kind of Event, the party and its role, and the time in UTC.
4. Set out the Mandate beneath it. Give the start and end as instants, and the last whole day. For each Term, list every limit and this act's value.
5. Print the agent's key, the party's key, the Mandate's fingerprint and the Event's fingerprint whole.
6. Name rule `A9`, and give the state fingerprint from `derive_state` with the time it was read for.
7. Use color only for a refused act, and print the engine's reason beside it, word for word.

Kind: Note. Topics: Mandates and agents, Fingerprints and state, Engines and conformance. Built on: `A9`, `Mandate`, `validate_bundle`, `simulate_events`, `derive_state`, `render_text`, `UP:Price-Reference`.
