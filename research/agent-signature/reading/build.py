"""Draws the sheets for the reading test: three displays, each for the valid act and the refused act, and one sheet of marks.

Run:  python3 -I test/reading/build.py      (needs Google Chrome; set CHROME to its path if it is somewhere else)

  pick   the agreement's own signature section        ../environments.html?one=text-0 and text-1
  card   the first proposal, a card                   ../environments.html?one=card-0 and card-1
  plain  the text the engine gives today              sheets.html?s=plain-0 and plain-1
  marks  six marks with no words                      sheets.html?s=marks

Each sheet is 800 pixels wide and drawn at twice that, as a sharp screen would show it. No sheet carries a label of the test.
"""
import html, json, os, re, subprocess, tempfile

HERE = os.path.dirname(os.path.abspath(__file__))
CHROME = os.environ.get("CHROME", "/Applications/Google Chrome.app/Contents/MacOS/Google Chrome")
PROFILE = tempfile.mkdtemp(prefix="up-note-029-reading-")
BASE = [CHROME, "--headless=new", "--disable-gpu", "--hide-scrollbars", "--no-first-run", "--no-default-browser-check",
        "--allow-file-access-from-files", "--user-data-dir=" + PROFILE, "--virtual-time-budget=8000"]
SHEETS = {"pick-valid": "../environments.html?one=text-0", "pick-refused": "../environments.html?one=text-1",
          "card-valid": "../environments.html?one=card-0", "card-refused": "../environments.html?one=card-1",
          "plain-valid": "sheets.html?s=plain-0", "plain-refused": "sheets.html?s=plain-1", "marks": "sheets.html?s=marks"}

os.makedirs(os.path.join(HERE, "sheets"), exist_ok=True)
for name, page in SHEETS.items():
    url = "file://" + os.path.normpath(os.path.join(HERE, page.split("?")[0])) + "?" + page.split("?")[1]
    dom = subprocess.run(BASE + ["--window-size=800,1200", "--dump-dom", url], check=True, stdout=subprocess.PIPE, stderr=subprocess.DEVNULL).stdout.decode("utf-8")
    height = json.loads(html.unescape(re.search(r'<pre id="out">(.*?)</pre>', dom, re.S).group(1)))["height"]
    out = os.path.join(HERE, "sheets", name + ".png")
    subprocess.run(BASE + ["--window-size=800,%d" % height, "--force-device-scale-factor=2", "--screenshot=" + out, url], check=True, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    print("%-13s 800 x %d" % (name, height))
