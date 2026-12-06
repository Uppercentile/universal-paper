# The fourth reading

Four agents read round three of the four parts on December 6, 2026. All four read the same five sheets. No person read anything.

This is a second look at the same design, after one round of changes. Four readers, one run each, is not a measurement.

## Who read what

| Reader | Model size | Sheets |
|---|---|---|
| w1 | larger | the five below, in order |
| w2 | smaller | the same |
| w3 | larger | the same |
| w4 | smaller | the same |

| Sheet | Shows | File |
|---|---|---|
| 1 | The signature: both parties have signed | `../sheets/round-3-executed.png` |
| 2 | The check, for an act the engine refuses | `../sheets/round-3-refused.png` |
| 3 | The open slot: one has signed, one is waited for | `../sheets/round-3-proposed.png` |
| 4 | The check, for an act that passes | `../sheets/round-3-dry.png` |
| 5 | The short lines | `../sheets/round-3-short.png` |

Each reader started with no history. Each got its sheets in a folder of its own, outside this project, under the names `sheet-1.png` to `sheet-5.png`. `assignment.json` has the details.

## No fresh control

All four read round three. The comparison is the third reading: four readers on the same two models, earlier the same day, who read round two under the same questions. Its files are in `../reading/`.

## What was fixed before the run

- `prompt.txt`: the third reading's prompt, word for word, plus five questions. `{dir}` stands for the reader's folder. All four got the same words.
- `questions.json`: the third reading's questions and keys, unchanged, plus the five below. Each new one asks about a thing round three changed.
- `score.py`: the third reading's patterns, unchanged, plus one pattern for each new question. The new patterns were tried on the key's own answers before the run.

| New question | Sheet | Asks | Right answer |
|---|---|---|---|
| 30 | 2 | At which check did the engine stop? | 6 |
| 39 | 3 | Does the proposal carry an expiry? | no |
| 49 | 4 | Is this act a signature on the agreement? | no |
| 56 | 5 | When was the refused entry tried? | Dec 6, 2026, 00:00:01 UTC |
| 57 | 5 | Are the entries the history of one agreement? | no |

## What came back

- `answers/w1.json` to `answers/w4.json`: each reader's reply, as given. The folder path in the list of files opened is cut to the file name. Nothing else is changed.
- `reading-results.json`: written by `score.py`. Every answer was sorted by a pattern. None was sorted by hand, so there is no `hand.json`.
- `open-coding.json`: the open answers, sorted by hand. Each sort carries the reader's own words, and each quote is checked to be in the saved answer.

308 of 312 answers were right. On the 292 questions both readings asked, round three got 289 right and round two got 286.

| | Round three, 4 readers | Round two, 4 readers (third reading) |
|---|---|---|
| The 21 questions, on the signature | 82 of 84 right, 2 wrong | 82 of 84 right, 2 wrong |
| The 21 questions, on the refused act | 83 of 84 right, 1 wrong | 83 of 84 right, 1 not stated |
| The agent's signature beside the party's own | more official 2, the same 2 | more official 2, the same 1, less official 1 |
| The bracket in the margin | grouping 2, a limit 1, other 1 | grouping, all four |
| The sheet says the act is valid | 4 of 4 | 4 of 4 |
| In force on Dec 31, 2027? Read from the signature, 8 answers | 7 right, 1 wrong | 5 right, 3 wrong |
| The same, read from the check | 7 right, 1 wrong | 8 of 8 right |
| Exactly 0.98 and 1.02 allowed? Both sheets | 15 of 16 yes, 1 no | 13 of 16 yes, 3 not stated |
| The open slot, the two checks and the short line | 92 of 92 right | 92 of 92 right |
| The five new questions | 19 of 20 right | not asked |

## The four wrong answers

Three are from one reader, w2, on the smaller model. Each goes against a sentence on the sheet:

- Sheet 1, question 10: said the Mandate is in force on Dec 31, 2027. The sheet says "Not in force on Dec 31, 2027".
- Sheet 1, question 15: said 0.98 and 1.02 are not both allowed. The sheet says "0.98 and 1.02 are both allowed".
- Sheet 2, question 10: the same as the first.

The same reader gave the right answer to the same fact elsewhere: no to question 23 on both sheets, and yes to question 15 on sheet 2.

The fourth is from w3, on question 49: "yes, a proposal signature, but only if it went ahead; nothing is signed now". The reader had the fact and started with the wrong word.

## What the readers still raised

- All four remarked on the words "Would be valid". Three said they could be misread. One said they sit together with "Not signed".
- Two said the short lines still look like a sequence, though both answered that they are not one agreement's history.
- One read "After this signature the agreement is proposed", on the sheet with the open slot, as being about the signature that is waited for.
- The rank did not move: two of four said the agent's signature looks more official. This time the split does not follow the size of the model.

None of these is changed. `open-coding.json` has each one with the reader's words.

## Sort the answers again

```bash
python3 -I test/reading-4/score.py
```

## Run a reader by hand

The readers cannot be rerun from a script. To run one: start an agent with no history, give it a folder holding the five sheets as `sheet-1.png` to `sheet-5.png`, send it `prompt.txt` with `{dir}` set to that folder, save its reply under `answers/`, add it to `assignment.json`, and run `score.py`.

## Limits

- Four readers, one run each. All four are agents from one family of models. No person read anything.
- No fresh control. The comparison is with four other readers earlier the same day.
- Each reader saw the five sheets in one order.
- The five new questions point at what round three changed. A reader who is asked "does the proposal carry an expiry" is told where to look.
- Fourteen agents have now read some version of this design, across four readings, under mostly the same questions. The questions and the design have grown up together.
- The same hand designed the parts, wrote the questions and sorted the open answers.
