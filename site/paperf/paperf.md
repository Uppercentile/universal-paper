# Paperf

> The typeface made to express Universal Paper agreements, Term by Term. It is an optional interface to the language: the text and its fingerprint are the same in any font.

This is the text version of https://universalpaper.org/paperf/. The same content as data, with a SHA-256 for every file: https://universalpaper.org/paperf/index.json

Version 0.410, 4 December 2026. Six weights and a variable font, 322 characters, SIL Open Font License 1.1.

Everything in one file: [Paperf-0.410.zip](https://universalpaper.org/paperf/Paperf-0.410.zip) (393 KB)

Paperf is not part of the Universal Paper language. Agreements do not depend on it. Any typeface can set an agreement, and the text and its fingerprint are the same in all of them.

## If you are an agent

- Paperf is optional. You never need it to read, check or sign an agreement.
- Read the text whenever the text is there. No typeface makes a picture of text as good as the text.
- When you make something a person or another agent may read as a picture (a PDF, a screenshot, a printed page), Paperf keeps codes, amounts and fingerprints apart.
- Paperf never changes a character. Text copied from it is the text that was written, and its fingerprint is the same.
- Take the files from these addresses. Each has a SHA-256 of its bytes in the data file, so a copy can be checked against it.

## What changed from Funnel Sans

Paperf began as Funnel Sans. Each change answers a misreading that showed up in the tests, and each was kept only if the numbers improved. Every other outline is Funnel's own.

### A round O and a narrow zero

When: Always. The stroke next to letters, and in fingerprints. Sample: `LOT B10O8 0O`. On the page: https://universalpaper.org/paperf/#change-zero

The capital O and the zero are the pair that text recognizers swap most, in every typeface tested. Paperf pulls them apart from both sides. The O is a full circle. The zero is narrower than Funnel's and keeps the width of the other figures.

Next to letters and inside a fingerprint, the zero also takes a short stroke. A dot was tried first: the older recognizer still read it as an O. A long stroke was read as @ or 8. In a price, a date, a time or a plain number the zero stays plain.

The stroke was also tried in codes written with hyphens, such as LOT-0042, where the zeros stand among figures and not against a letter. It read no better at print size, and in rough scans at the small size the stroked zero came back as an 8. So those zeros stay plain.

### A foot for the l

When: Always. Sample: `all bills, legal`. On the page: https://universalpaper.org/paperf/#change-l

In Funnel Sans the small l is a plain stroke, the same as a capital I and close to a one. Paperf gives it the foot Funnel already draws on its t: the same curve, the same thickness, a little shorter.

### Bars on the I, none on the one

When: The one always. The bars next to figures, l, | and I. Sample: `B10I1Z II1 Il`. On the page: https://universalpaper.org/paperf/#change-i

In a code such as a lot number, a capital I and a one can stand side by side. There the I takes wide bars, cut to the weight of the bar of the T. It does the same beside a small l, a bar or another I. In other words it stays a plain stroke, as Funnel drew it.

The one gives up the bar at its foot, as Funnel's own proportional one already does. With the bar, the older recognizer read a one as an l or an I.

### A tip on the f

When: Always. Sample: `fees differ, after`. On the page: https://universalpaper.org/paperf/#change-f

Funnel's f ends flat, at about the height and reach of the bar of its t. Text recognizers read it as a t: fees became tees. Paperf carries the arm farther out and turns its tip down.

It matters most inside a fingerprint, where an f is one of sixteen characters that carry no meaning to check against.

### A slanted leg on the R

When: Always. Sample: `RARE R8A`. On the page: https://universalpaper.org/paperf/#change-r

Funnel's R stands on an upright leg that closes the letter at the bottom. In a rough scan it was read as an A. Paperf's leg runs out at a slant, as it does on the K.

### Marks that sit with the figures

When: The room always. The rise between figures. Sample: `06-02 09:45; A: 9.10`. On the page: https://universalpaper.org/paperf/#change-marks

A hyphen or colon is drawn to sit among small letters. Between figures it sits low. In Paperf, a hyphen, colon or en dash between two figures rises to the middle of the figures.

The colon and semicolon also have larger dots and more room on each side. At small sizes Funnel's were read as a comma, a period or a hyphen.

### Larger at the same size

When: Always. Sample: `Renews 2028`. On the page: https://universalpaper.org/paperf/#change-size

Funnel Sans is drawn small for its type size. Its capitals stand 67.5% of it, where Verdana's and Menlo's stand 73%. Paperf draws every letter 8% larger, to the same height as those two.

In small text that is the difference between reading a 5 and reading an S. A page set in Paperf needs a slightly smaller type size than the same page in Funnel Sans.

The weights between Light and ExtraBold are also a little heavier than Funnel's, because a sturdier Regular survives a rough scan.

## How Paperf follows the text of an agreement

Paperf adds no characters and changes none. Copy the text and you get exactly what was written.

| In the text | What Paperf does | Example |
|---|---|---|
| Fingerprint | After sha256: or ed25519:, every zero takes a stroke, so the sixteen characters of a fingerprint stay apart. | `sha256:e4175fa94d9835f2c6c5f97e7a837c9b` |
| Code | Where capitals and figures stand together, the zero takes a stroke and the capital I takes bars. | `HIN HYP001058 B10O8I1Z0` |
| Number | A number that is all figures needs no marks, and gets none. | `GTIN 00000000000017` |
| Timestamp | Between figures, the hyphen and colon rise to the middle of the figures. The zeros of a date and a time stay plain. | `2027-06-02T09:00:00Z` |
| Date | The same rule for the colon. Nothing else changes. | `1 January 2027, 00:00 UTC` |
| Amount | Figures share one width, so amounts line up in a column. | `USD 9.10 USD 21.75` |

## OpenType features

- `calt`: On by default. After sha256: or ed25519:, the zero takes a short stroke. Between figures, the hyphen, colon and en dash sit at the middle of the figures. Where letters and figures stand together, the zero takes the stroke and the capital I takes bars. The zeros of a date or a time stay plain. The I also takes bars beside an l, a bar or another I.
- `ss03`: Fingerprints in groups of four. Easier for people to compare, harder for text recognizers, so it is off unless asked for.
- `zero`: The marked zero everywhere.
- `ss01`: The marked zero and the barred I everywhere.
- `ss02`: Funnel's own l, without the foot.
- `ss04`: Funnel's own f, with a flat arm.
- `pnum`: Proportional figures. Figures are tabular unless this is on.

## Tests

Five kinds of page (agreement text, values, codes, codes written with hyphens, look-alike characters) were set in each typeface, read clean and roughened as a light and a rough scan (3 noise patterns each), and read back by a text recognizer. Wrong characters were counted against the text that was set.

Figures are wrong characters per 1,000. Lower is better. "Values exact" counts the values that came back with no wrong character.

### Print size, 44 pixels per em

About 11 point at 300 dots per inch. Wrong characters per 1,000. Each page was read clean, as a light scan and as a rough scan (3 different noise patterns each).

| Typeface | Agreement text | Values | Codes | Hyphenated codes | Look-alike stress | Values exact |
|---|---|---|---|---|---|---|
| Paperf | 0.1 | 0.2 | 11.8 | 2.2 | 18.6 | 593 of 595 |
| Arial | 1.0 | 0.6 | 30.7 | 3.7 | 36.1 | 582 of 595 |
| Verdana | 0.4 | 0.6 | 38.2 | 3.4 | 32.7 | 579 of 595 |
| Funnel Sans | 0.2 | 0.4 | 38.3 | 4.6 | 40.4 | 590 of 595 |
| Helvetica | 1.0 | 2.7 | 31.0 | 4.6 | 55.9 | 555 of 595 |
| Menlo | 1.0 | 5.3 | 57.4 | 15.0 | 33.1 | 548 of 595 |
| Times New Roman | 5.2 | 11.1 | 57.6 | 4.9 | 54.9 | 495 of 595 |
| Courier | 2.6 | 16.5 | 47.4 | 5.9 | 79.5 | 457 of 595 |

### Small size, 28 pixels per em

About 7 point at 300 dots per inch, or small text on a screen. Wrong characters per 1,000.

| Typeface | Agreement text | Values | Codes | Hyphenated codes | Look-alike stress | Values exact |
|---|---|---|---|---|---|---|
| Paperf | 3.9 | 2.4 | 26.6 | 5.0 | 33.5 | 565 of 595 |
| Verdana | 6.3 | 4.4 | 59.7 | 9.2 | 51.0 | 536 of 595 |
| Arial | 10.7 | 14.0 | 48.9 | 7.6 | 63.0 | 467 of 595 |
| Funnel Sans | 9.3 | 8.6 | 61.1 | 12.9 | 62.7 | 498 of 595 |
| Helvetica | 13.5 | 16.5 | 54.3 | 8.6 | 80.5 | 454 of 595 |
| Menlo | 9.2 | 8.1 | 95.2 | 25.8 | 66.9 | 493 of 595 |
| Courier | 23.9 | 40.7 | 99.4 | 24.2 | 147.3 | 372 of 595 |
| Times New Roman | 43.8 | 64.8 | 121.4 | 29.4 | 149.2 | 340 of 595 |

### The older, faster recognizer, 44 pixels per em

A second recognizer that trades accuracy for speed. Wrong characters per 1,000.

| Typeface | Agreement text | Values | Codes | Hyphenated codes | Look-alike stress | Values exact |
|---|---|---|---|---|---|---|
| Menlo | 82.3 | 21.0 | 108.5 | 34.0 | 98.8 | 444 of 595 |
| Paperf | 154.7 | 24.9 | 81.7 | 30.9 | 92.0 | 488 of 595 |
| Verdana | 106.3 | 34.3 | 113.1 | 37.6 | 104.1 | 390 of 595 |
| Arial | 153.1 | 163.2 | 91.6 | 45.9 | 151.0 | 405 of 595 |
| Helvetica | 140.5 | 178.6 | 98.9 | 56.9 | 164.2 | 392 of 595 |
| Funnel Sans | 184.8 | 77.5 | 138.5 | 59.1 | 294.7 | 362 of 595 |
| Courier | 278.7 | 209.4 | 203.9 | 110.8 | 354.2 | 287 of 595 |
| Times New Roman | 435.9 | 429.4 | 425.0 | 408.2 | 470.4 | 194 of 595 |

### Where Paperf leads

- With the accurate recognizer it has the fewest wrong characters of the eight typefaces on all five kinds of page, at print size and at the small size.
- In codes it has fewer than half the wrong characters of Arial, the next best. In version 0.300 it was behind Arial.
- In codes written with hyphens it has 15 wrong characters at print size, where Verdana, the next best, has 23. At the small size it has 34, where Arial has 51.
- At the small size, 565 of 595 values came back exactly. Verdana, the next best, has 536.
- With the older recognizer at print size it is first in both kinds of code and on the look-alike page, and the most values come back exactly.

### Where it does not

- With the older recognizer, Menlo and Verdana read agreement text better. That recognizer loses stretches of lighter type in a noisy scan, and it drops Paperf's quotation marks. Larger quotation marks were tried and did not help.
- With the older recognizer, Menlo has slightly fewer wrong characters inside values, though fewer of its values come back whole.
- A capital O read as a zero is still the largest single error, in Paperf as in every typeface tested. It happens less than half as often as in Verdana or Menlo.
- These are one maker's text recognizers reading made-up scans. They are not language models, and no public benchmark compares typefaces for agents.

## Research

What is known about type that machines read, and what Paperf took from each finding.

How Paperf was made and tested is written up in full as Research Experiment 027, [A typeface for agreements](https://universalpaper.org/research/a-typeface-for-agreements/).

### Type was drawn for machines sixty years ago.

OCR-A and OCR-B were made in the 1960s so that reading machines could tell every character apart, and both became international standards. OCR-B is still used for the machine-readable lines of passports and for the figures under barcodes.

What Paperf takes from it: OCR-B gives its capital I bars and its small l a foot, and keeps its zero narrower than its O. Paperf reached the same answers from its own tests. Unlike OCR-B it has letters of different widths and six weights, so a whole agreement can be set in it.

Source: [OCR-B, with the history of ISO 1073-2](https://en.wikipedia.org/wiki/OCR-B)

### Type made for hard reading separates the same pairs.

Atkinson Hyperlegible was drawn in 2019 for readers with low vision. Its makers name the characters they set apart first: B and 8, O and 0, and 1, I, i and l.

What Paperf takes from it: The pairs that trouble people are the pairs that trouble text recognizers. Paperf redraws those and leaves the rest of Funnel Sans alone.

Source: [Atkinson Hyperlegible, design features](https://www.brailleinstitute.org/freefont/)

### A model reads a picture of text worse than the text.

Benchmarks published in 2026 gave vision models the same content twice, once as characters and once as an image. The models did worse on the image, and the gap grew as the rendering got harder.

What Paperf takes from it: Give an agent the text whenever you can. A typeface matters only when a picture is all there is: a scan, a photo, a screenshot, or a PDF with no text layer.

Sources: [VISTA-Bench](https://arxiv.org/pdf/2602.04802), [Reading ≠ Seeing](https://arxiv.org/pdf/2603.08497v1)

### A model leans on the word it expects.

Studies of vision models find that they use what a word should be, and can rewrite what is on the page instead of reading it.

What Paperf takes from it: A fingerprint or a lot number has no expected word to fall back on. Those are the characters Paperf redraws, and the pages its tests weigh most.

Sources: [Texture or Semantics?](https://arxiv.org/pdf/2503.23768), [Do VLMs Read or Rewrite?](https://arxiv.org/pdf/2607.21617)

### No public benchmark compares typefaces for agents.

We looked and found none. So Paperf was tested here: eight typefaces, five kinds of page, clean and roughened scans, two text recognizers and two sizes. The pages, the method and every number are in the package, and the test can be run again by anyone.

What the tests do not show: They use one maker's two recognizers on made-up scans, in English and codes only. No language model was tested. Treat a difference of a few characters as noise.

Sources: [The results on this page](https://universalpaper.org/paperf/#tests), [The results as data](https://universalpaper.org/paperf/index.json)

## Files

| Style | Weight | Format | Bytes | SHA-256 | Address |
|---|---|---|---|---|---|
| Variable | 300 to 800 | truetype | 58584 | `e8f0b9ffa61fde6f4fca64099cb96a4a3541f19a263d739ca7bd4e8f5aaf411d` | https://universalpaper.org/paperf/fonts/Paperf-wght.ttf |
| Variable | 300 to 800 | woff2 | 27940 | `15419cdb8de44e499ff0878730a9d73a331ea6cc5507c1978c77dd06b155dab5` | https://universalpaper.org/paperf/fonts/Paperf-wght.woff2 |
| Light | 300 | truetype | 138560 | `c3e76e8980dc0e2c706769f3abcd757727874dedea2386ff8c7eb96d84fba3a6` | https://universalpaper.org/paperf/fonts/Paperf-Light.ttf |
| Light | 300 | woff2 | 27568 | `fd7d7498438994b43aeeb9897fdb9b9965b4dd4e1085b16e3bab4a432829de2c` | https://universalpaper.org/paperf/fonts/Paperf-Light.woff2 |
| Regular | 400 | truetype | 138548 | `13c629c0913a121aeeaa5ebdebfc2e984df2807c517a472d53d01209f12ffe75` | https://universalpaper.org/paperf/fonts/Paperf-Regular.ttf |
| Regular | 400 | woff2 | 28872 | `f5f66efbb35d194c5fd88753653bed0a1f378606ca107f4cb16190948bb0fdb9` | https://universalpaper.org/paperf/fonts/Paperf-Regular.woff2 |
| Medium | 500 | truetype | 138572 | `56c95bd4ad9da967fce337b3dd8b4dffeaf980ad0c8a1332e2608ad36d9daa41` | https://universalpaper.org/paperf/fonts/Paperf-Medium.ttf |
| Medium | 500 | woff2 | 28760 | `ad9bddb5d7c043b615bdca8deaed054ad9c5bbdd4f2e7edcd995e0b09e94da41` | https://universalpaper.org/paperf/fonts/Paperf-Medium.woff2 |
| SemiBold | 600 | truetype | 138592 | `596aad56e30a4a707e5851b5bcea02854818f91b09967795fcec6339f8377a6f` | https://universalpaper.org/paperf/fonts/Paperf-SemiBold.ttf |
| SemiBold | 600 | woff2 | 28804 | `291e1f6a29dc660f9d92b4ae7673c3eebb62ca343109e0f41f66ada62a359a94` | https://universalpaper.org/paperf/fonts/Paperf-SemiBold.woff2 |
| Bold | 700 | truetype | 138536 | `de73bb780cb3acd6893d5062a063a8dc31c7115f3e817b8b21d61c1519e600d0` | https://universalpaper.org/paperf/fonts/Paperf-Bold.ttf |
| Bold | 700 | woff2 | 28936 | `9f579ade580fe7f1cbdb330ec865f1f9a04134f96a7c2b361abe2d1ce056efb2` | https://universalpaper.org/paperf/fonts/Paperf-Bold.woff2 |
| ExtraBold | 800 | truetype | 138600 | `108f11c5fbdfa8f9b9a6827ab5ad31cb14154931b5be3d855a1ebdc0ecb392ba` | https://universalpaper.org/paperf/fonts/Paperf-ExtraBold.ttf |
| ExtraBold | 800 | woff2 | 27884 | `fe50b80ea519d207e688884b9e4113bcf9af8d5d8a05e6815f34a8c2ce894eee` | https://universalpaper.org/paperf/fonts/Paperf-ExtraBold.woff2 |

The archive: https://universalpaper.org/paperf/Paperf-0.410.zip, 402143 bytes, SHA-256 `3cde22edd98d1efeef48126401015377e03ee9723e72ffa8399fca065e5af833`.

Desktop files are TrueType. Web files are WOFF2. The license: https://universalpaper.org/paperf/OFL.txt

## On a web page

```css
@font-face {
  font-family: "Paperf";
  /* keep the file with your own pages */
  src: url("fonts/Paperf-wght.woff2") format("woff2");
  font-weight: 300 800;
  font-display: swap;
}
/* the agreement and its values, not the whole page */
.agreement, .value { font-family: "Paperf", sans-serif; }

/* optional */
.fingerprint { font-feature-settings: "ss03"; }  /* groups of four */
.code { font-feature-settings: "ss01"; }         /* marked 0, barred I */
```

## Credit and license

Paperf is based on Funnel Sans, designed by NORD ID and Kristian Möller. Funnel Sans is Copyright 2023 The Funnel Project Authors and is licensed under the SIL Open Font License 1.1. Paperf is not Funnel Sans and is not endorsed by its authors.

Paperf is released under the SIL Open Font License 1.1, the same license as Funnel Sans. You may use it in any document or product. You may not sell the font files by themselves.
