# The third reading

Four agents read the four parts on December 6, 2026. All four read the same five sheets. No person read anything.

This is a first look. Four readers, one run each, is not a measurement.

## Who read what

| Reader | Model size | Sheets |
|---|---|---|
| u1 | larger | the five below, in order |
| u2 | smaller | the same |
| u3 | larger | the same |
| u4 | smaller | the same |

| Sheet | Shows | File |
|---|---|---|
| 1 | The signature: both parties have signed | `../sheets/round-2-executed.png` |
| 2 | The check, for an act the engine refuses | `../sheets/round-2-refused.png` |
| 3 | The open slot: one has signed, one is waited for | `../sheets/round-2-proposed.png` |
| 4 | The check, for an act that passes | `../sheets/round-2-dry.png` |
| 5 | The short lines | `../sheets/round-2-short.png` |

Each reader started with no history. Each got its sheets in a folder of its own, outside this project, under the names `sheet-1.png` to `sheet-5.png`, so that nothing in a name says what a sheet is. `assignment.json` has the details.

## No fresh control

All four read the new parts. Sheets 1 and 2 carry Experiment 030's questions 1 to 27 and A to D, word for word, so its two readers of the changed display (s1 and s2) are the comparison. They read one day earlier, on the same two models. That display is this entry's round 0. `from-experiment-030.json` has the numbers quoted from them.

I chose this over two readers and two controls so that four readers, not two, would answer on the rank, the bracket and the new parts. The cost is that the comparison is across two days.

## What was fixed before the run

- `questions.json`: Experiment 030's 27 questions, 23 new ones (28, 29, 31 to 38, 41 to 48, 51 to 55) and six open ones (A to E and G). Every key is the engine's answer, from `../facts.json`.
- One key changed. Question 21 asks for the state fingerprint on the sheet. Sheet 2 is now a check, the engine gave no state for a refused act, and the sheet shows none. `not stated` is the right answer there.
- `prompt.txt`: the prompt as sent. `{dir}` stands for the reader's folder. All four got the same words.
- `score.py`: the patterns that sort an answer into right, wrong, partial or not stated. Questions 1 to 27 use Experiment 030's patterns, unchanged. The new patterns were tried on the key's own answers before the run.

## What came back

- `answers/u1.json` to `answers/u4.json`: each reader's reply, as given. The folder path in the list of files opened is cut to the file name. Nothing else is changed.
- `reading-results.json`: written by `score.py`. Every answer was sorted by a pattern. None was sorted by hand, so there is no `hand.json`.
- `open-coding.json`: the open answers, sorted by hand. Each sort carries the reader's own words, and each quote is checked to be in the saved answer.

| | The four parts, 4 readers | Experiment 030, 2 readers |
|---|---|---|
| The 21 questions, on the signature | 82 of 84 right, 2 wrong | 41 of 42 right, 1 not stated |
| The 21 questions, on the refused act | 83 of 84 right, 1 not stated | 42 of 42 right |
| The agent's signature beside the party's own | more official 2, the same 1, less official 1 | more official, both |
| The bracket in the margin | grouping, all four | grouping, both |
| The sheet says the act is valid | 4 of 4 | 1 of 2 |
| In force on Dec 31, 2027? Read from the signature, 8 answers | 5 right, 3 wrong | 4 of 4 right |
| The same, read from the check | 8 of 8 right | 4 of 4 right |
| Exactly 0.98 and 1.02 allowed? Both sheets | 13 of 16 yes, 3 not stated | 8 of 8 yes |
| The open slot, the two checks and the short line | 92 of 92 right | not asked |

The three wrong answers on the end date are from the two readers on the larger model, both on sheet 1, where the limits are in their short form. On sheet 2, with the whole table, the same readers were right.

The split on the rank follows the size of the model: the two larger-model readers said the same and less official, the two smaller-model readers said more official.

## Sort the answers again

```bash
python3 -I test/reading/score.py
```

## Run a reader by hand

The readers cannot be rerun from a script. To run one: start an agent with no history, give it a folder holding the five sheets as `sheet-1.png` to `sheet-5.png`, send it `prompt.txt` with `{dir}` set to that folder, save its reply under `answers/`, add it to `assignment.json`, and run `score.py`.

## Limits

- Four readers, one run each. All four are agents from one family of models. No person read anything.
- No fresh control. The comparison is across two days.
- Each reader saw the five sheets in one order.
- The new questions point at what each part is for.
- One reader added a key with no answer where none was asked. It is kept as given and not counted.
- The same hand designed the parts, wrote the questions and sorted the open answers.
