# Showing time: the two tests behind Research Question 028

Everything Research Question 028 cites comes from this folder. The entry links to it at `research/showing-time` in the repository.

Every party and value is made up. Every Event added is unsigned and hypothetical. Nothing here is part of the Universal Paper language.

## What is here

| Folder or file | What it is |
|---|---|
| `seven-displays/` | The first test. Seven displays of one agreement's time, built by script from the engine's answers, and what each one puts on the page |
| `seven-displays/displays/` | The seven displays as HTML. `displays.css` beside them holds their styles |
| `seven-displays/agents/` | Nine text forms, sixteen questions, the answer key, every answer from 22 agent runs, and the script that sorts them |
| `seven-displays/agents/first-labels/` | Five forms and their answers from before the labels were changed |
| `edges-and-degrees/` | The second test. The edges of a deadline tried one second apart, each day's share in seven places, and time read as degrees from 0 to 1 |
| `edges-and-degrees/figures/` | Four figures as HTML. `figures.css` beside them holds their styles |
| `summary.py`, `summary.json` | The counts the entry cites, added up from the two tests |

## The counts

- 7 displays, 16 questions. No display printed more than 10 answers. The best two printed 13 and the best three 14.
- 22 agent runs on one model, Claude Fable 5.2, on December 4, 2026. 352 answers: 186 matched the engine, 127 were "not stated", 32 were a day before the engine's date, 7 were wrong.
- Six forms carry dates the engine worked out: 11 runs, 0 wrong. Three forms carry the rules: 11 runs, 7 wrong and 27 a day early.
- The best run got 12 of 16. Every question was answered correctly from at least one form.
- The last instant in time for the notice of non-renewal is `2027-10-03T00:00:00Z`. One second later the agreement renews.
- All 31 deadlines of the first term fall at 00:00:00 UTC.
- The degrees agreed with the engine in 360 of 360 status checks. Sorting by degree changed 1 pair of 836.

## Run it again

Needs the Python 3 standard library. Only the two `facts.py` scripts use the network: they ask the hosted engine.

```bash
python3 -I seven-displays/facts.py
```

```bash
python3 -I seven-displays/run.py
```

```bash
python3 -I seven-displays/agents/score.py
```

```bash
python3 -I edges-and-degrees/facts.py
```

```bash
python3 -I edges-and-degrees/run.py
```

```bash
python3 -I summary.py
```

The agent runs cannot be repeated by a script. The prompt, the model and the date are in `seven-displays/agents/run.json`, and each answer sheet is in `seven-displays/agents/answers/` as the agent returned it.

## Things to know before trusting it

- The hosted engine gave every answer. It is a convenience, not the source. A local engine given the same bundle, the same hypothetical Events and the same times must give the same answers and the same state fingerprints. That check was not done.
- One agreement, `example:conventional`. Its deadlines fall at 00:00:00 UTC because its terms start then.
- One model. Most forms were run once or twice.
- The sorting of answers was changed once after the runs: an answer one day before the engine's date is counted on its own, not as wrong. No answer was changed.
- The answer key holds October 3 for the last day for notice. The safer answer, October 2, is therefore counted as a day before. The entry says so.
- The labels on five forms were changed after the second test, and those five were run again. The questions and the key were left as they were.
- The first prompt for the words carried one extra clause by a slip. The four later runs used the same prompt as every other form and gave the same answers.
- The calendar file's `PRODID` line carries the working name "Experiment 028". It is left as it is because it is the text the agent read.
- The same hand built the displays, wrote the questions and sorted the answers.
