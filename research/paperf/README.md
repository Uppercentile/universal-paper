# Paperf

The typeface made to express Universal Paper agreements, Term by Term. Paperf began as Funnel Sans, the sans serif the Universal Paper site uses. Every character that text recognizers misread was redrawn, and the letters were made larger. Version 0.410.

Paperf is optional. It is not part of the Universal Paper language, and no agreement depends on it.

- The typeface, its downloads and its tests: https://universalpaper.org/paperf/
- How it was made and tested, Research Experiment 027: https://universalpaper.org/research/a-typeface-for-agreements/

This folder holds the sources, the build, the tests and their results, so that every number on those pages can be run again.

The tests added for Experiment 027 live in `test/`:

- `python3 -I test/run_tests.py site "fonts=Hedvig Letters Serif,Recursive" out=test/results-site-fonts.json` runs the site's two other typefaces, from `test/site-fonts/`.
- `python3 -I test/run_tests.py site sizes=16,32 out=test/results-screen.json` runs all ten typefaces at the screen sizes.
- `python3 -I test/distinction.py` counts swaps inside six groups of look-alike characters. Results: `test/distinction.json`.
- `python3 -I test/measures.py` measures capital height, x-height, width and characters per line. Results: `test/measures.json`.

Each needs `PAPERF_TOOL` set, as below. Always give `out=` with `site` or `sizes=`: without it the run writes over `test/results.json`, the Paperf page's own data.

## Build and test

Everything runs with the Python 3 standard library and Apple's Swift compiler. No packages are installed.

```bash
swiftc -O tools/paperftool.swift -o /tmp/paperftool
```

```bash
python3 -I source/build.py
```

```bash
python3 -I source/instances.py /tmp/paperftool
```

```bash
PAPERF_TOOL=/tmp/paperftool python3 -I test/run_tests.py
```

```bash
PAPERF_TOOL=/tmp/paperftool python3 -I specimen/build_page.py
```

- `source/funnel/`: the Funnel Sans files Paperf is built from.
- `source/build.py`: draws the new glyphs in both masters and writes the substitution rules. Every choice above is an option at the top, with a note on what it does. `key=value` on the command line tries another setting (`hyphen=1` puts the stroke in hyphenated codes), and `out=<path>` writes the result somewhere else.
- `source/instances.py`: writes the six static weights and the WOFF2 files.
- `tools/paperftool.swift`: renders text, roughens it like a scan, runs Apple's text recognizer, writes WOFF2. `paths` prints one line of text as outlines, which is how the figure in the research entry is drawn. A weight can carry other axes, as in `400+MONO=1`.
- `test/run_tests.py`: the comparison, on five kinds of page (agreement text, values, codes, codes written with hyphens, look-alike characters). The full run takes about seven minutes. `quick` runs one noise pattern.
- `specimen/`: the page builder. `shell.html` is the site's own page shell (the live Downloads page of 4 December 2026 with its title, description, style block and content taken out). `content.html` is everything inside `<main>`, `page.css` the page's styles (every class starts with `pf-`), `page.js` its script, `draw.py` the drawing code. `build_page.py` puts them together and writes `site/`, including the Markdown copy, the data file, the zip and copies of the fonts. Set `PAPERF_DATE=2026-12-04` to fix the date it prints.
- `fonts/`: the fonts as built. `site/paperf/fonts/` is a copy made by the page builder.
- `fonts/compare/`: a copy of Funnel Sans, used only by the page for its before-and-after samples. It is copied to `site/paperf/fonts/compare/` and is not in the zip or the manifest.

## Credits

Showcase references (structure only; all code and drawings are new):

- Google Fonts specimen, via [Uizze](https://uizze.com/packs/78c23beb-7e97-4459-8c50-d49693358580): sections, tester, get-font panel.
- Fontshare, via [Uizze](https://uizze.com/packs/8d7cea6f-81dc-4c8f-ba2b-37ce16007190): the tester row.
- Grilli Type, via [Uizze](https://uizze.com/packs/d5ca743a-ce51-4779-a78d-51a1c70accc2): construction drawings over large letters.
- Pangram Pangram, via [Uizze](https://uizze.com/packs/9a3dbf9e-0d57-4472-b8f5-d552a5df70c4): in-use cards.

Components (behavior only, rewritten in plain JavaScript):

- [Image Comparison Slider](https://21st.dev/@wensity/components/before-after-card) by wensity: the draggable divider with keyboard control.
- [Variable Text Proximity](https://21st.dev/@hyperiux/components/variable-text-proximity) by hyperiux: letters near the pointer gain weight.

## License

SIL Open Font License 1.1, in `OFL.txt`. Copyright 2026 The Paperf Project Authors (https://universalpaper.org). Based on Funnel Sans, Copyright 2023 The Funnel Project Authors (https://github.com/Dicotype/Funnel). Funnel Sans was designed by NORD ID and Kristian Moeller. Paperf is not endorsed by the authors of Funnel Sans. The Hedvig Letters Serif and Recursive files in `test/site-fonts/` are under the same license, with their own license texts beside them.

The scripts in `source/`, `test/`, `tools/` and `specimen/` are under the Apache License 2.0, like the rest of this repository.
