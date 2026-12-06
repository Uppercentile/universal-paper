"""Runs the two tests behind Research Note 029 and writes their results.

Run:  python3 -I test/run.py          (needs Google Chrome; set CHROME to its path if it is somewhere else)

  marks.html          draws nine ways to mark an agent's act and counts pixels      -> marks-results.json
  environments.html   sets the same two signatures five ways and measures the page  -> environments-results.json, environments.png

Nothing here reads a mark the way a person or an agent would. These are counts, made the same way every time.
The engine's answers are not fetched here. They are in facts.json, as the hosted engine gave them on 2026-12-05.
"""
import html, json, os, re, struct, subprocess, sys, tempfile, zlib

HERE = os.path.dirname(os.path.abspath(__file__))
CHROME = os.environ.get("CHROME", "/Applications/Google Chrome.app/Contents/MacOS/Google Chrome")
PROFILE = tempfile.mkdtemp(prefix="up-note-029-")
BASE = [CHROME, "--headless=new", "--disable-gpu", "--hide-scrollbars", "--no-first-run", "--no-default-browser-check",
        "--allow-file-access-from-files", "--user-data-dir=" + PROFILE, "--force-device-scale-factor=1"]

def chrome(page, size, budget, shot=None):
    url = "file://" + os.path.join(HERE, page)
    args = BASE + ["--window-size=%d,%d" % size, "--virtual-time-budget=%d" % budget]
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
    """Share of the pixels in a box whose color is strong: the largest of red, green and blue is over 60 above the smallest."""
    x, y, w, h = box
    n = 0
    for row in rows[y:y + h]:
        for i in range(x * bpp, (x + w) * bpp, bpp):
            r, g, b = row[i], row[i + 1], row[i + 2]
            if max(r, g, b) - min(r, g, b) > 60: n += 1
    return round(100.0 * n / (w * h), 2)

# ---- marks
marks = numbers(chrome("marks.html", (1000, 1400), 60000))
json.dump(marks, open(os.path.join(HERE, "marks-results.json"), "w"), indent=1)
print("marks: %d families, %d sizes each" % (len(marks["families"]), len(marks["families"][0]["by_size"])))

# ---- environments
env = numbers(chrome("environments.html", (1680, 3400), 8000))
shot = os.path.join(PROFILE, "environments-full.png")
chrome("environments.html", (1680, 3400), 8000, shot)
w, h, bpp, rows = png(shot)
for v in env["environments"]:
    assert v["refused_box"][1] + v["refused_box"][3] <= h, "the page is taller than the screenshot"
    v["color"] = {"valid_color_share": strong_color(rows, bpp, v["agent_box"]), "refused_color_share": strong_color(rows, bpp, v["refused_box"])}
    print("%-6s agent %4dpx party %3dpx  same line %-5s frame %-5s facts %2d/17  color %5.2f%% -> %5.2f%%" % (
        v["id"], v["agent_height"], v["party_height"], v["same_first_line"], v["agent_has_a_frame_of_its_own"], v["facts_on_the_surface"],
        v["color"]["valid_color_share"], v["color"]["refused_color_share"]))
json.dump(env, open(os.path.join(HERE, "environments-results.json"), "w"), indent=1)

# ---- the overview picture, with the numbers printed under each environment
chrome("environments.html?sheet", (1920, 1490), 8000, os.path.join(HERE, "environments.png"))
print("wrote marks-results.json, environments-results.json, environments.png")
