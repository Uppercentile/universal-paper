"""Measures of four typefaces, taken from the font files: height of the capitals and of the small letters, and how much room text takes.

    PAPERF_TOOL=<paperftool> python3 -I test/measures.py

Writes test/measures.json. Heights and widths are shares of the type size. The line count sets the agreement
text of the test pages at 11 point in a column 6.5 inches wide.
"""
import json, os, subprocess, sys, tempfile
HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.dirname(HERE)
TOOL = os.environ.get("PAPERF_TOOL") or os.path.join(tempfile.gettempdir(), "paperftool")
FONTS = [("Paperf", os.path.join(ROOT, "fonts", "Paperf-wght.ttf"), "400"),
         ("Funnel Sans", os.path.join(ROOT, "source", "funnel", "FunnelSans-wght-latin.ttf"), "400"),
         ("Hedvig Letters Serif", os.path.join(HERE, "site-fonts", "hedvig-brand-serif-variable-latin.woff2"), "-+opsz=12"),
         ("Recursive", os.path.join(HERE, "site-fonts", "recursive-interface-variable-latin.woff2"), "400+MONO=1")]
text = "".join(open(os.path.join(HERE, "corpus", f), encoding="utf-8").read() for f in ("master-agreement.txt", "participation.txt"))
chars = [c for c in text if c != "\n"]
out = {"what": "Shares of the type size, from the font files. Regular weight.", "text_characters": len(chars), "fonts": {}}
for name, path, wght in FONTS:
    d = json.loads(subprocess.run([TOOL, "dump", path, wght], check=True, capture_output=True).stdout)
    upm, adv, cm = d["upm"], {g["gid"]: g["adv"] for g in d["glyphs"]}, {int(k): v for k, v in d["cmap"].items()}
    by = {g["gid"]: g for g in d["glyphs"]}
    top = lambda ch: max(p[1] for c in by[cm[ord(ch)]]["contours"] for p in c) / upm
    wide = lambda ch: adv[cm[ord(ch)]] / upm
    mean = sum(wide(c) for c in chars) / len(chars)
    per_line = 468 / (11 * mean)                       # 6.5 inches is 468 points
    out["fonts"][name] = {"capital_height": round(top("H"), 3), "small_letter_height": round(top("x"), 3), "mean_character_width": round(mean, 3),
                          "characters_per_line_11pt_6_5in": round(per_line), "width_of_O": round(wide("O"), 3), "width_of_zero": round(wide("0"), 3),
                          "figures_one_width": len({round(wide(c), 3) for c in "0123456789"}) == 1}
    print(name, out["fonts"][name])
json.dump(out, open(os.path.join(HERE, "measures.json"), "w"), indent=1)
