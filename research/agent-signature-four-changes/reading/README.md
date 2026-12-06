# The second reading

Four agents read the signature display on December 5, 2026. Two read the changed display. Two read the display as posted in Note 029, as a fresh control. No person read either.

This is a first look. Two readers for each display is not a measurement.

## Who read what

| Reader | Display | Model size | Sheets |
|---|---|---|---|
| s1 | Changed | larger | `../sheets/after-valid.png`, then `../sheets/after-refused.png` |
| s2 | Changed | smaller | the same two |
| s3 | As posted | larger | `../sheets/before-valid.png`, then `../sheets/before-refused.png` |
| s4 | As posted | smaller | the same two |

Each reader started with no history. Each got its two sheets in a folder of its own, under the file names `sheet-1.png` and `sheet-2.png`, so that nothing in a name says which display it is or what the answer is. `assignment.json` has the details.

## What was fixed before the run

- `questions.json`: the 21 questions of the first reading, word for word, six new ones (22 to 27), and four open ones (A to D). Each new question names the change it is for. Every key is the engine's answer, from `../facts.json`.
- `prompt.txt`: the prompt as sent. `{dir}` stands for the reader's folder. All four got the same words.
- `score.py`: the patterns that sort an answer into right, wrong, partial or not stated. Questions 1 to 21 use the first reading's patterns, unchanged.

## What came back

- `answers/s1.json` to `answers/s4.json`: each reader's reply, as given. The folder path in the list of files opened is cut to the file name. Nothing else is changed.
- `reading-results.json`: written by `score.py`. Every answer was sorted by a pattern. None was sorted by hand, so there is no `hand.json`.
- `open-coding.json`: the open answers, sorted by hand. Each sort carries the reader's own words, and each quote is checked to be in the saved answer.

| | Changed display | As posted |
|---|---|---|
| First 21 questions, both sheets, of 84 | 83 right, 1 not stated | 80 right, 4 not stated |
| Six new questions, of 16 | 16 right | 10 right, 1 wrong, 5 not stated |
| The agent's signature beside the party's own | more official, both readers | more official, both readers |
| The bracket in the margin | grouping, both readers | grouping, both readers |
| Colored parts listed on the refused sheet | 5 and 5 | 7 and 7 |

The one wrong answer is a reader of the display as posted saying the second signature was not checked. That sheet has no line for the check, so "no" and "not stated" are both fair readings of it. The key counts only "yes" as right because the engine did check it.

## Sort the answers again

```bash
python3 -I test/reading/score.py
```

## Run a reader by hand

The readers cannot be rerun from a script. To run one: start an agent with no history, give it a folder holding one display's valid sheet as `sheet-1.png` and its refused sheet as `sheet-2.png`, send it `prompt.txt` with `{dir}` set to that folder, save its reply under `answers/`, add it to `assignment.json`, and run `score.py`.

## Limits

- Four readers, two for each display, one run each.
- All four are agents from one family of models. No person read anything.
- The new questions point at the changes. A reader asked whether the second signature was checked may look harder at it. Both pairs got the same questions.
- Each reader saw the valid sheet before the refused one.
- The six marks of Note 029 were not read again.
- The same hand made the changes, wrote the questions and sorted the open answers.
