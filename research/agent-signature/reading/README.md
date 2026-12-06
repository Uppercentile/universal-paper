# The reading test

A first reading of the display in Research Note 029, by six agents. No person read these sheets.

## What was asked

Three displays of the same two cases, a valid act and a refused one:

| Display | Valid sheet | Refused sheet |
|---|---|---|
| `pick`, the agreement's own signature section | `sheets/pick-valid.png` | `sheets/pick-refused.png` |
| `card`, the first proposal | `sheets/card-valid.png` | `sheets/card-refused.png` |
| `plain`, the text the engine gives today | `sheets/plain-valid.png` | `sheets/plain-refused.png` |

The pick and the card are the one-column view of `../environments.html`, with none of that page's own labels. They carry the same words. They differ in the frame, the tile, and the brackets. The plain sheets are the engine's own text, word for word: `plain-valid.txt` is what `render_text` returns for the example, and `plain-refused.json` is the engine's reply to the refused act.

Every reader then got one more sheet, `sheets/marks.png`: six marks in one ink with no words, to match to six statements.

## Who read

Six agents, two for each display, one on a larger model and one on a smaller one. Neither is the model that drew the display. `assignment.json` says who read what.

Each reader started with no history and got the same prompt, `prompt.txt`. It got three pictures under file names that say nothing, in a folder outside this project. It was told to open nothing else, to answer only from the sheet, and to say `not stated` when the sheet did not show an answer. Each reader read the valid sheet first, then the refused sheet, then the marks.

## What was fixed before the run

- `questions.json`: 21 questions for each sheet, three open questions, the marks task, and the answer key. The key is the engine's answer, from `../facts.json`.
- `score.py`: the patterns that sort each answer into right, wrong, partial or not stated.
- `assignment.json`: who reads what, and in which order.

## What came back

| Display | Valid sheet: right, wrong, not stated | Refused sheet: right, wrong, not stated | Six marks matched | Beside the party's own, the agent's signature looks |
|---|---|---|---|---|
| The pick | 42, 0, 0 | 42, 0, 0 | 6 of 6, 6 of 6 | more official, both readers |
| The card | 41, 1, 0 | 41, 1, 0 | 6 of 6, 6 of 6 | more official, both readers |
| The plain text | 5, 2, 35 | 17, 0, 25 | 6 of 6, 6 of 6 | the same, both readers |

- The pick and the card hold the same words, and their readers got 84 and 82 of 84 answers right. The plain text gave 22 of 84.
- The plain text says each party signs. One reader answered that the party itself had signed. The other gave the party's key as the key that made the signature.
- All six readers matched all six marks, 36 of 36, choosing from a list of statements.
- All four readers of the pick and the card said the agent's signature looks more official than the party's own. The pick did not remove that.
- Both readers of the pick took the bracket in the margin for grouping, not for a limit.
- One reader of four answered that the Mandate is in force at noon on its end date, on both sheets, and still gave the last whole day correctly.
- All four took a factor of exactly 1.02 as allowed. The sheet says it only with a bracket.

`reading-results.json` has every count. `open-coding.json` has the open answers, sorted by hand, each with the reader's own words. `hand.json` lists the two answers the patterns could not sort.

## What went wrong in the run

- Reader r2's first reply gave 3 of 21 answers for each sheet. The reply shape in the prompt showed only those numbers and the reader followed it. Asked again, the same reader gave the other 18 for each sheet, after it had seen all three sheets. Both replies are in `answers/`. `prompt.txt` is the prompt as it was sent, with that flaw.
- Reader r5 reported that a line of this project's own notes was in its context. The line named this work and said nothing about the display or its marks.
- In each reader's list of files opened, the folder path is cut to the file name. Nothing else in a reply is changed.

## Run it again

```bash
python3 -I test/reading/build.py
```

```bash
python3 -I test/reading/score.py
```

The first draws the sheets. The second sorts the answers in `answers/` and writes `reading-results.json`. The readers themselves cannot be rerun from a script: give `prompt.txt` to a fresh agent, with `{dir}` set to a folder holding `sheet-1.png`, `sheet-2.png` and `sheet-3.png`.

## What this test cannot say

- Six readers, two for each display. One run of each. That is a first look, not a measurement.
- All six are agents from one family of models. No person read anything.
- Each reader saw the valid sheet before the refused one, so the second reading had the first to compare with.
- The questions were written by the same hand that drew the display.
- Only one kind of refusal was shown: a value past its limit. A signature by the wrong signer and a Mandate not in force were not.
- A reader was told to open only its three files. Its own report of what it opened is in its answers. Nothing stopped it from opening more.
