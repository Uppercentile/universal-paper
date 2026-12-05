# Run Experiment 027 again

> Research is not part of the Universal Paper language. It may grow, change, or be withdrawn. Agreements do not depend on it.

This is how to repeat the tests behind Research Experiment 027, A typeface for agreements. Everything runs on one machine. Nothing is installed and nothing is sent anywhere.

Entry: https://universalpaper.org/research/a-typeface-for-agreements/
The numbers: https://universalpaper.org/research/a-typeface-for-agreements/results.json
The typeface: https://universalpaper.org/paperf/

## What you need

- A Mac with the Xcode command line tools. The tests use the system to draw the fonts and to read the pictures back, so the recognizers are the ones that ship with it.
- Python 3. No packages.
- The Paperf source folder: https://github.com/Uppercentile/universal-paper/tree/main/research/paperf

## The steps

Run each line from inside the Paperf source folder.

Build the helper that draws, roughens and reads the pages:

```bash
swiftc -O tools/paperftool.swift -o /tmp/paperftool
```

Build the font. It should give the same file each time:

```bash
python3 -I source/build.py
```

```bash
shasum -a 256 fonts/Paperf-wght.ttf
```

For Paperf 0.410 the answer is `e8f0b9ffa61fde6f4fca64099cb96a4a3541f19a263d739ca7bd4e8f5aaf411d`.

The main test, eight typefaces at the two print sizes. About seven minutes:

```bash
PAPERF_TOOL=/tmp/paperftool python3 -I test/run_tests.py
```

The site's other two typefaces at the same sizes:

```bash
PAPERF_TOOL=/tmp/paperftool python3 -I test/run_tests.py site "fonts=Hedvig Letters Serif,Recursive" out=test/results-site-fonts.json
```

All ten typefaces at the two screen sizes:

```bash
PAPERF_TOOL=/tmp/paperftool python3 -I test/run_tests.py site sizes=16,32 out=test/results-screen.json
```

The look-alike study:

```bash
PAPERF_TOOL=/tmp/paperftool python3 -I test/distinction.py
```

The measures of the type:

```bash
PAPERF_TOOL=/tmp/paperftool python3 -I test/measures.py
```

## The pages

Five kinds of page are set in every typeface. The test script makes them from a fixed seed, so they are the same every time.

- Agreement text: what `render_text` gives for two agreements of the generative example, Master X and the participation of the rural hospital under it. Every party and value is hypothetical. The text is in `test/corpus/`. Their Agreement hashes are `sha256:e4175fa94d9835f2c6c5f97e7a837c9b4d638940f5239e020f04d38ae609745a` and `sha256:81f5c4c8bd40036be685d8d93c6fe15ef68b4368fa2a5cd28fb160ab09e356f7`.
- Values: made-up fingerprints, keys, identifiers, amounts and times, in the forms the engine writes.
- Codes: made-up codes of capitals and figures, weighted toward the ones that look alike.
- Hyphenated codes: made-up codes such as LOT-0042.
- Look-alikes: a stress page of capitals, small letters, figures and the bar.

The MCP server is a convenience, not the source. A local engine given the generative bundle must render the same agreement text.

## The pictures

Each page is drawn at 44, 28, 32 and 16 pixels per em. Each is read clean, as a light scan (a blur of 1 pixel, noise of 20) and as a rough scan (a blur of 2 pixels, noise of 40). The two roughened scans are made with three noise patterns each. That is seven readings of each page at each size.

## The scoring

- Wrong characters: the edit distance between the text that was set and the text that came back, with spaces ignored.
- Values exact: a value counts only if every character of it came back.
- Look-alikes: each reading is lined up with the text that was set, and each character that came back as another is counted by pair.

## What to expect

Two runs on one machine give the same numbers in every cell. A different version of the system may ship different recognizers, so your numbers may differ from the published ones. The order of the typefaces is the thing to compare.

A difference of a few characters between two typefaces is noise.

## If you run it

Open an issue titled "Replication of Experiment 027" at https://github.com/Uppercentile/universal-paper/issues with the machine, the system version and the counts. A result that disagrees is as useful as one that agrees. A run by someone other than the typeface's makers is the one this entry is waiting for.
