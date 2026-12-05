# Experiment 028: how to run it again

Research is not part of the Universal Paper language. It may grow, change, or be withdrawn. Agreements do not depend on it.

Everything here is hypothetical. Every party and value is made up. Every Event added by the test is unsigned. Nothing is signed and nothing is written anywhere but your own folder.

## What you need

Python 3 with its standard library. No packages. A network connection for the first step only.

## Steps

1. Ask the engine. This makes 34 calls to the hosted engine and writes `facts.json`.

   ```
   python3 -I test/facts.py
   ```

2. Build the seven displays and run the on-page test. This uses no network. It writes `displays/`, `agents/` and `results.json`.

   ```
   python3 -I test/run.py
   ```

3. Compare your `facts.json` and `results.json` with the two published beside this file. They should be the same, byte for byte.

## The hosted engine is a convenience, not the source

`facts.py` calls `https://mcp.universalpaper.org/mcp`. To use a local engine, give it the same bundle (`example:conventional`, also at `/examples/conventional/bundle.json`), the same hypothetical Events and the same times. Each call is written down in `facts.json` under `calls`. A local engine must give the same answers and the same state fingerprints:

- Master agreement on 2027-05-20T00:00:00Z: `sha256:dcedbfcaf67081f19955e387ed70d5b9f30bdfd3f41476ee46e358d4129516fa`
- Participation of the Hospital: `sha256:9eae1b0be4affe58cd0c22652e1db20d3d670f521e0808690334cdc27a1a9b76`
- Participation of the Clinic: `sha256:09df870d2c837a9a08982ebac880a8906156f033c13d5eca1e9314f7b303ca39`
- Master agreement after the hypothetical audit request: `sha256:0f62b19f24aa07844f3695109a6fc67c077586d9fdb420a04ee682bbc816c9dd`

That comparison was not done for this entry.

## What the on-page test does

For each of seven displays and sixteen questions it sorts the engine's answer into one of four:

- printed: an element of the display states the answer in words
- placed: a mark sits at the right spot and its label names the duty and the date
- work out: every parameter the answer needs is printed, and the reader does the sum
- absent

A display marks the elements that state an answer. The test checks each mark against the engine's answer, and stops if a dated answer is printed anywhere that was not marked.

## The test with agents

Run on December 4, 2026, on one model, Claude Fable 5.2: one run for each of the nine forms, then four more each for the words and for the rules table. The papers are in `test/agents/`: nine text forms, `questions.md`, and `key.json` with the engine's answers.

1. Give an agent one form and the questions, and nothing else. The instruction given is in `agents.json`, under `run.prompt`.
2. Save its sixteen lines as `test/agents/answers/<form>.txt`. Save a repeat run as `<form>.<n>.txt`, with n from 2.
3. Sort the answers.

   ```
   python3 -I test/agents/score.py
   ```

It writes `test/agents/results.json`, published as `agents.json`: each answer as given, each sorted as right, wrong or not stated, and any answer sorted by hand with the reason. An answer is right when the first date it gives is the engine's. Dates after the first are the agent's reasons and are not scored. An answer that begins "not stated" is counted as not stated, even where it goes on to offer a date.

These are counts, not rates. Run it again, or on another model, and say which.
