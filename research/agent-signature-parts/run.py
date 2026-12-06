"""Measures system.html in headless Chrome and writes system-results.json and the sheets.

Run:  python3 -I test/run.py

Needs Google Chrome. Set CHROME if it is somewhere else. Nothing is fetched from the network when the fonts are beside
this project; otherwise Paperf is read from universalpaper.org.
"""
import json, os, re, html, subprocess, tempfile

HERE = os.path.dirname(os.path.abspath(__file__))
CHROME = os.environ.get("CHROME", "/Applications/Google Chrome.app/Contents/MacOS/Google Chrome")
PAGE = "file://" + os.path.join(HERE, "system.html")
PROFILE = tempfile.mkdtemp(prefix="up-exp031-")
BASE = [CHROME, "--headless=new", "--disable-gpu", "--hide-scrollbars", "--no-first-run", "--no-default-browser-check", "--allow-file-access-from-files",
        "--user-data-dir=" + PROFILE, "--virtual-time-budget=8000"]

def dom(url, size="2500,3000"):
    d = subprocess.run(BASE + ["--window-size=" + size, "--dump-dom", url], stdout=subprocess.PIPE, stderr=subprocess.DEVNULL).stdout.decode()
    return json.loads(html.unescape(re.search(r'<pre id="out">(.*?)</pre>', d, re.S).group(1)))

def shot(url, out, w, h, scale=2):
    subprocess.run(BASE + ["--window-size=%d,%d" % (w, h), "--force-device-scale-factor=%d" % scale, "--screenshot=" + out, url], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)

res = dom(PAGE)
json.dump(res, open(os.path.join(HERE, "system-results.json"), "w"), indent=1, ensure_ascii=False)
os.makedirs(os.path.join(HERE, "sheets"), exist_ok=True)
SHEETS = ["0-executed", "1-executed", "2-executed", "2-proposed", "2-dry", "2-refused", "2-short", "3-executed", "3-proposed", "3-dry", "3-refused", "3-short"]
for one in SHEETS:
    h = dom(PAGE + "?one=" + one, "800,3000")["height"]
    shot(PAGE + "?one=" + one, os.path.join(HERE, "sheets", "round-" + one + ".png"), 800, h)
# the pictures the entry uses: the four parts as they stand after round three, and two rows of rounds side by side
FIGS = {"signature": "3-executed", "open-slot": "3-proposed", "check-passes": "3-dry", "check-refused": "3-refused", "short-lines": "3-short"}
os.makedirs(os.path.join(HERE, "figures"), exist_ok=True)
for name, one in FIGS.items():
    u = PAGE + "?one=" + one + "&fig=1"
    shot(u, os.path.join(HERE, "figures", name + ".png"), 748, dom(u, "748,3000")["height"])
for name, row in {"four-rounds": "0-executed,1-executed,2-executed,3-executed", "signature-2-and-3": "2-executed,3-executed"}.items():
    u = PAGE + "?row=" + row
    d = dom(u, "3400,3000")
    shot(u, os.path.join(HERE, "figures", name + ".png"), d["width"], d["height"], 1)
for r in res["rounds"]:
    print("round %d: agent %dpx / %d words, party %dpx / %d words, ratio %.1f, bracket %d%% of agent, facts %d/17, fingerprint x%d, warning parts %d" % (
        r["round"], r["agent_height"], r["agent_words"], r["party_height"], r["party_words"], r["agent_to_party"], r["bracket_share_of_agent"], r["facts_on_the_surface"], r["state_fingerprint_shown_times"], r["warning_colored_parts"]))
for p in res["parts"]:
    print("round %d %-9s %4dpx %3d words, warning parts %d, checks %d (%d failed)" % (p["round"], p["part"], p["height"], p["words"], p["warning_colored_parts"], p["checks_listed"], p["checks_failed"]))
