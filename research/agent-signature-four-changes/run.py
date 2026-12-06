"""Measures the display of Research Note 029 before and after the four changes, and writes the results.

Run:  python3 -I test/run.py          (needs Google Chrome; set CHROME to its path if it is somewhere else)

  changes.html   draws the display as posted and as changed, for a valid act and a refused one
                 -> changes-results.json   what the page measured, plus color read from a screenshot
                 -> sheets/after-valid.png, sheets/after-refused.png   the changed display alone, as a reader would get it
                 -> refused-before-after.png                          the picture in the entry

Nothing here reads the display the way a person or an agent would. These are counts, made the same way every time.
The engine's answers are not fetched here. They are in facts.json, as the hosted engine gave them on 2026-12-05.
"""
import html, json, os, re, struct, subprocess, sys, tempfile, zlib

HERE = os.path.dirname(os.path.abspath(__file__))
CHROME = os.environ.get("CHROME", "/Applications/Google Chrome.app/Contents/MacOS/Google Chrome")
PROFILE = tempfile.mkdtemp(prefix="up-research-030-")
BASE = [CHROME, "--headless=new", "--disable-gpu", "--hide-scrollbars", "--no-first-run", "--no-default-browser-check",
        "--allow-file-access-from-files", "--user-data-dir=" + PROFILE]

def chrome(page, size, shot=None, scale=1):
    url = "file://" + os.path.join(HERE, page)
    args = BASE + ["--force-device-scale-factor=%d" % scale, "--window-size=%d,%d" % size, "--virtual-time-budget=8000"]
    if shot:
        subprocess.run(args + ["--screenshot=" + shot, url], check=True, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
        return None
    return subprocess.run(args + ["--dump-dom", url], check=True, stdout=subprocess.PIPE, stderr=subprocess.DEVNULL).stdout.decode("utf-8")

def numbers(dom):
    """The JSON the page wrote into the element with id "out"."""
    text = html.unescape(re.search(r'<pre id="out">(.*?)</pre>', dom, re.S).group(1))
    if not text.startswith("{"):
        sys.exit("the page did not finish: " + text[:200])
    return json.loads(text)

def png(path):
    """Rows of RGB bytes from an 8-bit PNG, using only the standard library."""
    data = open(path, "rb").read()
    assert data[:8] == b"\x89PNG\r\n\x1a\n"
    pos, chunks, head = 8, [], None
    while pos < len(data):
        n, kind = struct.unpack(">I4s", data[pos:pos + 8])
        body = data[pos + 8:pos + 8 + n]
        if kind == b"IHDR": head = struct.unpack(">IIBBBBB", body)
        if kind == b"IDAT": chunks.append(body)
        pos += 12 + n
    w, h, depth, ctype, _, _, lace = head
    assert depth == 8 and ctype in (2, 6) and lace == 0
    bpp = 3 if ctype == 2 else 4
    raw, stride, rows, prev = zlib.decompress(b"".join(chunks)), w * bpp, [], bytearray(w * bpp)
    for y in range(h):
        f = raw[y * (stride + 1)]
        cur = bytearray(raw[y * (stride + 1) + 1:(y + 1) * (stride + 1)])
        if f == 1:
            for i in range(bpp, stride): cur[i] = (cur[i] + cur[i - bpp]) & 255
        elif f == 2:
            for i in range(stride): cur[i] = (cur[i] + prev[i]) & 255
        elif f == 3:
            for i in range(stride): cur[i] = (cur[i] + (((cur[i - bpp] if i >= bpp else 0) + prev[i]) >> 1)) & 255
        elif f == 4:
            for i in range(stride):
                a, b, c = (cur[i - bpp] if i >= bpp else 0), prev[i], (prev[i - bpp] if i >= bpp else 0)
                p = a + b - c
                pa, pb, pc = abs(p - a), abs(p - b), abs(p - c)
                cur[i] = (cur[i] + (a if pa <= pb and pa <= pc else b if pb <= pc else c)) & 255
        rows.append(cur)
        prev = cur
    return w, h, bpp, rows

def strong_color(rows, bpp, box):
    """Pixels in a box whose color is strong: the largest of red, green and blue is over 60 above the smallest. Returns the count and the share."""
    x, y, w, h = box
    n = 0
    for row in rows[y:y + h]:
        for i in range(x * bpp, (x + w) * bpp, bpp):
            r, g, b = row[i], row[i + 1], row[i + 2]
            if max(r, g, b) - min(r, g, b) > 60: n += 1
    return n, round(100.0 * n / (w * h), 2)

res = numbers(chrome("changes.html", (1660, 1800)))
shot = os.path.join(PROFILE, "changes-full.png")
chrome("changes.html", (1660, 1800), shot)
w, h, bpp, rows = png(shot)
for v in res["versions"]:
    assert v["refused_box"][1] + v["refused_box"][3] <= h, "the page is taller than the screenshot"
    c = {}
    for name, box in (("valid_agent", v["agent_box"]), ("valid_party", v["party_box"]), ("refused_agent", v["refused_box"])):
        c[name + "_pixels"], c[name + "_share"] = strong_color(rows, bpp, box)
    v["color"] = c
    print("%-6s agent %3dpx (%3d words)  party %3dpx (%2d words)  refused %3dpx  same line %s  frame %s  facts %d/17  check lines %d/2  color valid %.2f%% refused %.2f%% (%d px)  warning parts %d, not failed %d" % (
        v["id"], v["agent_height"], v["agent_words"], v["party_height"], v["party_words"], v["refused_height"], v["same_first_line"], v["agent_has_a_frame_of_its_own"], v["facts_on_the_surface"],
        v["change_1"]["signatures_with_a_check_line"], c["valid_agent_share"], c["refused_agent_share"], c["refused_agent_pixels"], len(v["change_4"]["in_a_warning_color"]), len(v["change_4"]["warning_color_on_a_part_that_did_not_fail"])))
json.dump(res, open(os.path.join(HERE, "changes-results.json"), "w"), indent=1)

# ---- the changed display alone, and the picture for the entry
os.makedirs(os.path.join(HERE, "sheets"), exist_ok=True)
for one, name in (("after-0", "after-valid"), ("after-1", "after-refused"), ("before-0", "before-valid"), ("before-1", "before-refused")):
    hh = numbers(chrome("changes.html?one=" + one, (800, 2000)))["height"]
    chrome("changes.html?one=" + one, (800, hh), os.path.join(HERE, "sheets", name + ".png"), scale=2)
hh = numbers(chrome("changes.html?sheet", (800, 2400)))["height"]
chrome("changes.html?sheet", (800, hh), os.path.join(HERE, "refused-before-after.png"), scale=2)
print("wrote changes-results.json, sheets/, refused-before-after.png")
