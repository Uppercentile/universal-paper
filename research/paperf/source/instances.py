"""Makes the fixed-weight fonts and the WOFF2 files from the variable font. Needs macOS and the compiled paperftool.

    python3 -I source/instances.py <path to paperftool>

The system draws the variable font at each weight; the outlines, widths and kerning it reports are written
out as ordinary fonts. The layout features are copied over as they are.
"""
import json, os, struct, subprocess, sys
HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
sys.path.insert(0, HERE)
import sfnt
from sfnt import u16, p16

tool = sys.argv[1]
info = json.load(open(os.path.join(ROOT, "fonts", "paperf.json")))
FAMILY, VERSION = info["family"], info["version"]
var_path = os.path.join(ROOT, "fonts", FAMILY + "-wght.ttf")
V = sfnt.read(var_path)
WEIGHTS = [("Light", 300), ("Regular", 400), ("Medium", 500), ("SemiBold", 600), ("Bold", 700), ("ExtraBold", 800)]
files = []
for style, w in WEIGHTS:
    d = json.loads(subprocess.run([tool, "dump", var_path, str(w)], check=True, capture_output=True).stdout)
    kern = json.loads(subprocess.run([tool, "kern", var_path, str(w)], check=True, capture_output=True).stdout)
    glyf, offs, hmtx, maxpts, maxcon = b"", [0], b"", 0, 0
    box = [32767, 32767, -32768, -32768]
    for g in d["glyphs"]:
        cons = []
        for c in g["contours"]:
            c = [(int(round(p[0])), int(round(p[1])), int(p[2])) for p in c]
            if len(c) > 1 and c[-1][2] == 1 and c[-1][:2] == c[0][:2]:
                c = c[:-1]
            if len(c) > 2:
                cons.append(c)
        lsb = 0
        if cons:
            rec = sfnt.simple_glyph(cons, overlap=len(cons) > 1)
            glyf += rec + b"\0" * (-len(rec) % 4)
            b = sfnt.glyph_box(rec)
            lsb = b[0]
            box = [min(box[0], b[0]), min(box[1], b[1]), max(box[2], b[2]), max(box[3], b[3])]
            maxpts, maxcon = max(maxpts, sum(len(c) for c in cons)), max(maxcon, len(cons))
        offs.append(len(glyf))
        hmtx += struct.pack(">Hh", int(round(g["adv"])), lsb)
    n = len(d["glyphs"])
    T = {k: V[k] for k in ("cmap", "post", "GSUB", "gasp", "prep") if k in V}
    T["glyf"], T["loca"], T["hmtx"] = glyf, struct.pack(">%dI" % len(offs), *offs), hmtx
    blank = {g["gid"] for g in d["glyphs"] if not g["contours"]}          # spaces: the system reports their width oddly at the start of a line
    kern = [k for k in kern if k[0] not in blank and k[1] not in blank]
    T["GPOS"] = sfnt.kern_gpos(kern)
    head = bytearray(V["head"])
    struct.pack_into(">hhhh", head, 36, *box)
    struct.pack_into(">H", head, 44, 1 if style == "Bold" else 0)          # macStyle
    T["head"] = bytes(head)
    hhea = bytearray(V["hhea"])
    struct.pack_into(">H", hhea, 34, n)
    T["hhea"] = bytes(hhea)
    T["maxp"] = struct.pack(">IHHHHHHHHHHHHHH", 0x00010000, n, maxpts, maxcon, 0, 0, 1, 0, 0, 0, 0, 0, 0, 0, 0)
    os2 = bytearray(V["OS/2"])
    struct.pack_into(">H", os2, 4, w)
    fs = u16(os2, 62) & ~0x61
    struct.pack_into(">H", os2, 62, fs | (0x20 if style == "Bold" else 0x40 if style == "Regular" else 0))
    T["OS/2"] = bytes(os2)
    names = {k: v for k, v in sfnt.parse_names(V["name"]).items() if k < 256}
    linked = style in ("Regular", "Bold")
    names.update({1: FAMILY if linked else FAMILY + " " + style, 2: style if linked else "Regular", 3: "%s;%s-%s" % (VERSION, FAMILY, style),
                  4: FAMILY + ("" if style == "Regular" else " " + style), 6: FAMILY + "-" + style, 16: FAMILY, 17: style})
    names.pop(25, None)
    T["name"] = sfnt.build_names(names)
    out = os.path.join(ROOT, "fonts", "%s-%s.ttf" % (FAMILY, style))
    print(os.path.basename(out), sfnt.write(T, out), "bytes,", len(kern), "kerning pairs")
    files.append(out)
for f in [var_path] + files:
    subprocess.run([tool, "woff2", f, f[:-4] + ".woff2"], check=True, stdout=subprocess.DEVNULL)
print("woff2 files written")
