# Visual systems: how a Universal Paper agreement is shown

This is the text version of https://universalpaper.org/visual-systems/. The same list as data: https://universalpaper.org/visual-systems/index.json

An agreement in Universal Paper is the same for everyone who holds it. Its presentation, how it is shown, is where a person meets it. These are optional layers for that meeting: type, character forms, icons, color and time. An agent reads past all of them.

## The systems

### 01. Type

The drawing of each character. Status: Published.

A typeface decides whether a zero and a capital O can be told apart, and whether a capital I, a small l and a one are three shapes or one. Paperf is the first typeface here. Any typeface can set an agreement.

- For a person: Codes, amounts and fingerprints that are read right the first time.
- For an agent: Nothing to read. An agent takes the characters, not their drawing. A scanned page is different. With the accurate recognizer Paperf has the fewest wrong characters of the eight typefaces on all five kinds of page, at print size and at the small size.
- Tested so far: Eight typefaces on five kinds of page, at two sizes, read back by text recognizers. Not yet with people.
- [Fonts](https://universalpaper.org/fonts/)
- [Paperf](https://universalpaper.org/paperf/)
- Paperf: Version 0.410, 6 weights and a variable font, 322 characters, SIL Open Font License 1.1

### 02. Characters

Forms that appear where they help. Status: In Paperf.

Inside Paperf, some characters change their drawing by what stands around them. A zero in a fingerprint takes a stroke. A hyphen between figures sits at their middle. Nothing is added to the text: copy it, and you get the characters that were typed.

- For a person: A fingerprint looks like a fingerprint, and a long code keeps the eye in place.
- For an agent: The same characters, with the forms or without them.
- Tested so far: Tested as part of Paperf, by the same text recognizers. Not yet with people.
- [What Paperf changes](https://universalpaper.org/paperf/#changes)

### 03. Icons

A mark beside a word. Coming. Status: Not built yet.

No icon set has been drawn for agreements yet. One is coming: optional, drawn to sit with Paperf, and matched to things the language already names. This is the room kept for it, with sketches of what it could do. An icon will sit beside its word and never take its place.

- For a person: A faster way to find the kind of clause on a page, once a set exists.
- For an agent: Hidden from the reading. The word carries the meaning.
- Tested so far: Nothing to test yet. The set has not been drawn.
- Sketches, made for this page to show the idea. No set has been drawn and no mark is assigned to anything.
- A sketch for the clause form Window (when a clause is in force): it would sit beside `UP:Fixed-Term`, `UP:Renewing-Term`
- A sketch for the clause form Exit (a way to end it): it would sit beside `UP:Termination-Cause`, `UP:Termination-Convenience`
- A sketch for the clause form Selection (which option applies to a party): it would sit beside `UP:Tier-Selection`
- A sketch for the clause form Valuation (a value looked up by option): it would sit beside `UP:Price-Reference`, `UP:Tiers`
- A sketch for the clause form Duty (something one party owes another): it would sit beside `UP:Admin-Fee`, `UP:Audit`, `UP:Fee-Disclosure`, `UP:Purchase-Commitment`, `UP:Sales-Reporting`
- A sketch for the clause form Link (a tie to a master agreement): it would sit beside `UP:Participation`
- Terms built from no form, which would take no mark: `UP:Governing-Law`, `UP:Notices`, `UP:Overlay`

### 04. Color

A second signal, never the only one. Status: On this site.

Four grounds, each with an ink that reads on it, and one accent. These are the site's own colors. Color can show a state at a glance, and it always travels with a word. No color is assigned to a state yet, and none of this has been tested.

- For a person: A state seen at a glance, before the words are read.
- For an agent: Not there. A state is a word in the data.
- Tested so far: Not tested. The contrast figures are worked out from the colors. No reader has been tried, person or agent.
- white on navy, contrast 17.0 to 1
- lilac-ink on lilac, contrast 7.7 to 1
- mint-ink on mint, contrast 7.7 to 1
- sun-ink on sun, contrast 7.2 to 1
- The accent, coral: for a rule, a marker or an underline, not a ground for text. coral-ink on it is 3.7 to 1, which is too low for text. navy on it is 6.0, and coral-ink on its 22% tint is 8.3.

### 05. Time

Where today falls. Status: Research.

A deadline is an instant. A person asks a softer question: how long is left, and what is the last day? Research Question 028 tests how to show that without leading a reader one day wrong.

- For a person: How far along things are, and the last whole day to act.
- For an agent: The instant, from an engine. A drawing of time is a convenience, not the source.
- Tested so far: Seven displays and two labels, each read by agents. Not yet with people.
- [Research Question 028: How should an agreement show its time?](https://universalpaper.org/research/how-an-agreement-shows-time/)
- Printed as a date: "Last day for a notice of non-renewal: Oct 3, 2027, in 136 days." 5 of 5 agents who read this label gave October 3 as the last day. Almost all of October 3 is too late.
- Printed as an instant, with the last whole day: "Deadline for a notice of non-renewal: Oct 3, 2027, 00:00 UTC, in 136 days. The last whole day is Oct 2, 2027." 5 of 5 agents who read this label gave October 2.

More systems will be added here as they are made and tested. The project's own logo and marks are at https://universalpaper.org/downloads/

## One agreement, with every layer on or off

Example data. Every party and value is made up.

- Agreement: `Master agreement (hypothetical)`
- Status: `active`
- Term: `UP:Renewing-Term`
- Text: This Agreement is in force from 1 January 2027, 00:00 UTC until 1 January 2028, 00:00 UTC. It then renews for successive periods of 1 year, up to 2 times, unless the Aggregator or the Supplier gives notice of non-renewal at least 90 days before the end of the then-current term.
- In force from: `2027-01-01T00:00:00Z`
- In force until: `2028-01-01T00:00:00Z`
- State fingerprint: `sha256:dcedbfcaf67081f19955e387ed70d5b9f30bdfd3f41476ee46e358d4129516fa`

Seven values, the same on both sides: 448 characters. The layers change how these are drawn. They do not change them.

## Four things every system here keeps

1. **Optional.** An agreement never needs one of these. It can be read, checked and signed with none of them.
2. **No character changes.** A system changes how text is drawn, or sets something beside it. The text and its fingerprint stay as they were.
3. **The word is always there.** An icon or a color goes with a word and never stands in for one. Take them away and nothing is lost.
4. **Each one stands alone.** Use one and leave the rest. Only the character forms need something else: they live inside Paperf.

## Where the line is

- The language: What was agreed. Parties, Terms, Events and State. It is set down in the specification, and the Design notes record why it is built the way it is. Specification: https://universalpaper.org/spec/ Design notes: https://universalpaper.org/spec/design-notes/
- This page: How it is shown. Type, characters, icons, color and time. All of it is outside the language. Nothing in the specification depends on it, and it changes nothing there.

## If you are an agent

- Every system here is optional. You never need one to read, check or sign an agreement.
- Read the text whenever the text is there. No system here makes a picture of text as good as the text.
- No system here changes a character. Text copied from a styled agreement is the text that was written, and its fingerprint is the same.
- Icons and colors carry no meaning of their own. The word beside them does.
- Take instants and states from an engine. A drawing of time is worked out from those answers and is never the source.

These systems are not part of the Universal Paper language. Agreements do not depend on them.

Updated 5 December 2026.
