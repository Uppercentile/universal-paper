"""Builds Paperf from Funnel Sans. Python 3, standard library only.

    python3 -I source/build.py

Reads   source/funnel/FunnelSans-wght-latin.ttf   Funnel Sans, weights 300 to 800 (SIL Open Font License 1.1)
        source/funnel/master-300.json, master-800.json   its outlines at the two ends of the weight axis
Writes  fonts/Paperf-wght.ttf   the variable font
        fonts/paperf.json       what was changed, for the tests and the page

Funnel's own tables are kept as they are. Paperf changes a few glyphs, adds a few, and adds layout features.
Every change is made at both ends of the weight axis, so the weights in between come out right.
"""
import json, os, struct, sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
sys.path.insert(0, HERE)
import sfnt                                                     # noqa: E402
from sfnt import u16, i16, u32, p16                             # noqa: E402

FAMILY = "Paperf"
VERSION = "0.410"
OPT = {"l": "tail", "tail": 110, "zero": "slash", "zs": "32/272/538/62/14/292/518/84", "one": "nofoot", "avar": "0.30/0.53/0.66/0.83", "gap": 130, "raise": 105, "fhook": 0, "bar": 180, "f": "150/115/78/128/88/46",
       "owide": 14, "znarrow": 12, "rleg": 1, "pad": 40, "dots": 18, "upm": 1110, "line": "1110/-278", "near": 1, "hyphen": 0}
# f        the tipped f: room between stem and tip, width of the tip, and its drop, each for Light and ExtraBold.
#          Room of 150 was read as t less than half as often as 116, over eight sizes. fhook=1 brings back a wider f inside fingerprints (misread at large sizes).
# zero     the mark inside the zero: "slash" is a short stroke, "dot" a dot. The older recognizer reads a dotted zero as O; a long stroke is read as @ or 8.
# zs       the stroke: inset from the inside of the bowl, bottom, top, thickness, for Light and then ExtraBold.
# one      "nofoot" takes the bar off the foot of the one, as Funnel's own proportional one has it. With the bar the older recognizer reads it as l or I.
# avar     the weight each named weight draws, as shares of the way from Light to ExtraBold, for 400/500/600/700. Funnel has 0.20/0.47/0.61/0.80.
# owide    the capital O and Q, percent wider than Funnel's. 14 makes the O a circle, which is read as O and not as zero.
# znarrow  the zero, percent narrower than Funnel's, in the same width of figure.
# hyphen   1 gives the zero its stroke in codes written with hyphens as well: LOT-0042. Tested in 0.410 and left off: no fewer wrong characters at
#          print size, and in rough scans at the small size the stroked zero was read as 8 (47 wrong characters against 26).
# rleg     the R with a slanted leg.   pad, dots   room around the colon and semicolon, and larger dots.
# upm      units to the em. Funnel has 1200. 1110 makes the letters as large on the body as Verdana and Menlo.
# near     the capital I also takes bars next to l, the bar | and another I.
for kv in sys.argv[1:]:
    k, v = kv.split("=")
    OPT[k] = int(v) if v.lstrip("-").isdigit() else v

T = sfnt.read(os.path.join(HERE, "funnel", "FunnelSans-wght-latin.ttf"))
M = {w: json.load(open(os.path.join(HERE, "funnel", "master-%d.json" % w))) for w in (300, 800)}
CMAP = {int(k): v for k, v in M[300]["cmap"].items()}


def gid(ch):
    return CMAP[ord(ch)]


# ---------------------------------------------------------------- the font, taken apart
N = u16(T["maxp"], 4)
loca = [u16(T["loca"], 2 * i) * 2 for i in range(N + 1)] if i16(T["head"], 50) == 0 else [u32(T["loca"], 4 * i) for i in range(N + 1)]
GLYF = [T["glyf"][loca[i]:loca[i + 1]] for i in range(N)]
nh = u16(T["hhea"], 34)
ADV = [u16(T["hmtx"], 4 * min(i, nh - 1)) for i in range(N)]
gv = T["gvar"]
gv_long = u16(gv, 14) & 1
gv_data = u32(gv, 16)
gv_off = [(u32(gv, 20 + 4 * i) if gv_long else u16(gv, 20 + 2 * i) * 2) for i in range(N + 1)]
GVAR = [gv[gv_data + gv_off[i]:gv_data + gv_off[i + 1]] for i in range(N)]
gv_shared = gv[u32(gv, 8):gv_data]                               # the shared tuple: the heavy end of the axis

hv = T["HVAR"]
ivs = u32(hv, 4)
HV_REGIONS = hv[ivs + u32(hv, ivs + 2):ivs + u32(hv, ivs + 8)]
assert u16(HV_REGIONS, 2) == 1, "one region expected: the heavy end of the axis"
hv_blocks = []
for k in range(u16(hv, ivs + 6)):
    blk = ivs + u32(hv, ivs + 8 + 4 * k)
    n_items, n_word, n_reg = u16(hv, blk), u16(hv, blk + 2), u16(hv, blk + 4)
    assert n_reg == 1
    hv_blocks.append(list(struct.unpack_from(">%d%s" % (n_items, "h" if n_word else "b"), hv, blk + 8)))
mp = u32(hv, 8)
entry_fmt, map_n = hv[mp + 1], u16(hv, mp + 2)
assert hv[mp] == 0 and (entry_fmt >> 4) == 0
inner_bits = (entry_fmt & 15) + 1
def _delta(i):
    e = hv[mp + 4 + min(i, map_n - 1)]
    return hv_blocks[e >> inner_bits][e & ((1 << inner_bits) - 1)]
ADV_DELTA = [_delta(i) for i in range(N)]
for g in range(N):                                               # the two readings of the font must agree
    assert abs(M[800]["glyphs"][g]["adv"] - M[300]["glyphs"][g]["adv"] - ADV_DELTA[g]) < 0.6, g


EDITED = {}                                                      # glyphs redrawn below: their outlines at both ends of the axis


def master(g):
    """Outlines of one glyph at both ends of the axis, as whole numbers, without the repeated closing point."""
    if g in EDITED:
        return [list(c) for c in EDITED[g][0]], [list(c) for c in EDITED[g][1]]
    out = []
    for w in (300, 800):
        cons = []
        for c in M[w]["glyphs"][g]["contours"]:
            c = [(int(round(p[0])), int(round(p[1])), int(p[2])) for p in c]
            cons.append(c)
        out.append(cons)
    a, b = out
    for i in range(len(a)):
        if len(a[i]) > 1 and a[i][-1][2] == 1 and a[i][-1][:2] == a[i][0][:2]:
            a[i], b[i] = a[i][:-1], b[i][:-1]
    return a, b


CHANGES = []                                                     # for paperf.json
MAXP = {"points": u16(T["maxp"], 6), "contours": u16(T["maxp"], 8)}


def outline_glyph(light, bold, adv_light, adv_bold, overlap=False):
    """(glyf record, advance, gvar record, advance delta) for a glyph drawn at both ends of the axis."""
    pl, pb = [p for c in light for p in c], [p for c in bold for p in c]
    assert len(pl) == len(pb) and [len(c) for c in light] == [len(c) for c in bold]
    MAXP["points"] = max(MAXP["points"], len(pl))
    MAXP["contours"] = max(MAXP["contours"], len(light))
    dx = [b[0] - a[0] for a, b in zip(pl, pb)] + [0, adv_bold - adv_light, 0, 0]
    dy = [b[1] - a[1] for a, b in zip(pl, pb)] + [0, 0, 0, 0]
    return sfnt.simple_glyph(light, overlap), adv_light, sfnt.gvar_record(dx, dy), adv_bold - adv_light


def put(g, rec):
    GLYF[g], ADV[g], GVAR[g], ADV_DELTA[g] = rec


def add(rec):
    GLYF.append(rec[0]); ADV.append(rec[1]); GVAR.append(rec[2]); ADV_DELTA.append(rec[3])
    return len(GLYF) - 1


def shifted(src, dx=0, dy=0, extra=0):
    """A new glyph that is glyph `src` moved, with `extra` added to its width. It follows `src` at every weight."""
    rec = sfnt.composite_glyph(src, dx, dy, sfnt.glyph_box(GLYF[src]))
    return add((rec, ADV[src] + extra, sfnt.gvar_record([0, 0, ADV_DELTA[src], 0, 0], [0, 0, 0, 0, 0]), ADV_DELTA[src]))


def users_of(g):
    """Glyphs built from glyph g (accented letters and the like)."""
    out = []
    for i, rec in enumerate(GLYF):
        if len(rec) > 10 and i16(rec, 0) < 0:
            o = 10
            while True:
                flags, comp = u16(rec, o), u16(rec, o + 2)
                if comp == g:
                    out.append(i)
                o += 4 + (4 if flags & 1 else 2) + (2 if flags & 8 else 4 if flags & 0x40 else 8 if flags & 0x80 else 0)
                if not flags & 0x20:
                    break
    return out


# ---------------------------------------------------------------- the drawings
def copy_of(g):
    return add((GLYF[g], ADV[g], GVAR[g], ADV_DELTA[g]))


# l: a foot that turns right, drawn the way Funnel draws the foot of its t. It can no longer be read as I or 1.
L_PLAIN = copy_of(gid("l"))                                      # Funnel's own l, kept as an alternate
g = gid("l")
old_adv = ADV[g]
E = int(OPT["tail"])                                             # how far the foot reaches past the stem, at the light end
light = [[(186, 0, 1), (146, 0, 0), (123, 22, 1), (100, 43, 0), (100, 86, 1), (100, 840, 1), (190, 840, 1), (190, 72, 1), (190 + E, 72, 1), (190 + E, 0, 1)]]
bold = [[(214, 0, 1), (145, 0, 0), (108, 36, 1), (70, 71, 0), (70, 144, 1), (70, 840, 1), (250, 840, 1), (250, 144, 1), (264 + E, 144, 1), (264 + E, 0, 1)]]
if OPT["l"] == "flag":                                           # test only: an ear at the top left as well
    light = [[(q[0] + 44, q[1], q[2]) for q in light[0][:5]] + [(144, 768, 1), (70, 768, 1), (70, 840, 1)] + [(q[0] + 44, q[1], q[2]) for q in light[0][6:]]]
    bold = [[(q[0] + 68, q[1], q[2]) for q in bold[0][:5]] + [(138, 696, 1), (48, 696, 1), (48, 840, 1)] + [(q[0] + 68, q[1], q[2]) for q in bold[0][6:]]]
    put(g, outline_glyph(light, bold, 236 + E + 44, 300 + E + 68))
else:
    put(g, outline_glyph(light, bold, 236 + E, 300 + E))
for u in users_of(g):                                            # the accented l's take the new width
    if ADV[u] == old_adv:
        ADV[u], ADV_DELTA[u] = ADV[g], ADV_DELTA[g]
CHANGES.append({"glyph": "l", "when": "always", "what": "A foot that turns right, like the foot of Funnel's t."})

# f: the tip of the arm turns down. Funnel's f ends flat, the same height and reach as the bar of its t, and is read as t.
F_PLAIN = copy_of(gid("f"))                                      # Funnel's own f, kept as an alternate
if OPT["f"] != "funnel":
    gap_l, gap_b, w_l, w_b, drop_l, drop_b = [int(v) for v in str(OPT["f"]).split("/")]

    def tipped(c, gap, w, drop):
        c = c[0]
        sl, under = c[5][0], c[11][1]
        a = c[12][0] + gap + w                                   # the new right edge: stem, room, the tip
        m = lambda q: (a - (q[0] - sl), q[1], q[2])              # the right shoulder mirrors the left one
        return [list(c[:10]) + [m(c[9]), m(c[8]), m(c[7]), m(c[6]), m(c[5]), (a, under - drop, 1), (a - w, under - drop, 1), (a - w, under, 1)] + list(c[12:])], a - c[10][0]
    g = gid("f")
    fl_, fb_ = master(g)
    (light, ext_l), (bold, ext_b) = tipped(fl_, gap_l, w_l, drop_l), tipped(fb_, gap_b, w_b, drop_b)
    put(g, outline_glyph(light, bold, ADV[g] + ext_l, ADV[g] + ADV_DELTA[g] + ext_b))
    CHANGES.append({"glyph": "f", "when": "always", "what": "The arm reaches farther and its tip turns down, so it is not read as t."})

# I with short bars top and bottom, the weight of the bar of the T. Used where a capital I touches a figure.
W = int(OPT["bar"])                                              # how far each bar reaches past the stem, at the light end
light = [[(64, 0, 1), (64, 82, 1), (64 + W, 82, 1), (64 + W, 728, 1), (64, 728, 1), (64, 810, 1), (156 + 2 * W, 810, 1), (156 + 2 * W, 728, 1), (156 + W, 728, 1), (156 + W, 82, 1), (156 + 2 * W, 82, 1), (156 + 2 * W, 0, 1)]]
V = W - 14
bold = [[(48, 0, 1), (48, 164, 1), (48 + V, 164, 1), (48 + V, 646, 1), (48, 646, 1), (48, 810, 1), (232 + 2 * V, 810, 1), (232 + 2 * V, 646, 1), (232 + V, 646, 1), (232 + V, 164, 1), (232 + 2 * V, 164, 1), (232 + 2 * V, 0, 1)]]
I_BAR = add(outline_glyph(light, bold, 220 + 2 * W, 280 + 2 * V))
CHANGES.append({"glyph": "I", "when": "next to a figure, an l, a bar or another I", "what": "Bars top and bottom."})


def redraw(g, fn, grow=(0, 0)):
    """Glyph g with every point passed through fn(x, y, light or bold box) -> (x, y). `grow` is added to the width at the two ends."""
    a, b = master(g)
    out = []
    for cons in (a, b):
        pts = [q for c in cons for q in c]
        box = (min(q[0] for q in pts), min(q[1] for q in pts), max(q[0] for q in pts), max(q[1] for q in pts))
        out.append([[tuple(int(round(v)) for v in fn(q[0], q[1], box)) + (q[2],) for q in c] for c in cons])
    al, ab = ADV[g] + grow[0], ADV[g] + ADV_DELTA[g] + grow[1]
    EDITED[g] = (out[0], out[1])
    put(g, outline_glyph(out[0], out[1], al, ab))


def round_width(cons, d, shift=0, rest=0):
    """A round letter of two outlines (outside, inside) made d units wider. Both sides keep their thickness.
    Other outlines (a tail is part of the outside; an accent is separate) move by `rest`."""
    out = []
    ol, orr = min(q[0] for q in cons[0]), max(q[0] for q in cons[0])
    il, ir = min(q[0] for q in cons[1]), max(q[0] for q in cons[1])
    ko, ki = (orr - ol + d) / float(orr - ol), (ir - il + d) / float(ir - il)
    out.append([(int(round(ol + (q[0] - ol) * ko + shift)), q[1], q[2]) for q in cons[0]])
    out.append([(int(round(il + (q[0] - il) * ki + shift)), q[1], q[2]) for q in cons[1]])
    for c in cons[2:]:
        out.append([(q[0] + rest, q[1], q[2]) for q in c])
    return out


def widen_round(g, pct, in_place=False):
    """Glyph g, a round letter, made pct percent wider (narrower if negative). `in_place` keeps the width of the glyph, for figures."""
    a, b = master(g)
    dl = int(round((max(q[0] for q in a[0]) - min(q[0] for q in a[0])) * pct / 100.0))
    db = int(round((max(q[0] for q in b[0]) - min(q[0] for q in b[0])) * pct / 100.0))
    users = [] if in_place else [(u, master(u)) for u in users_of(g)]
    old = (ADV[g], ADV[g] + ADV_DELTA[g])
    if in_place:
        na, nb = round_width(a, dl, -dl // 2), round_width(b, db, -db // 2)
        grow = (0, 0)
    else:
        na, nb = round_width(a, dl), round_width(b, db)
        grow = (dl, db)
    EDITED[g] = (na, nb)
    put(g, outline_glyph(na, nb, old[0] + grow[0], old[1] + grow[1]))
    for u, (ua, ub) in users:                                    # accented forms: the letter widens, the accent moves to the new middle
        if len(ua) < 3 or len(ua[0]) != len(a[0]) or len(ua[1]) != len(a[1]):
            continue
        na, nb = round_width(ua, dl, 0, dl // 2), round_width(ub, db, 0, db // 2)
        EDITED[u] = (na, nb)
        put(u, outline_glyph(na, nb, ADV[u] + dl, ADV[u] + ADV_DELTA[u] + db, overlap=True))


def padded(g, pad):
    """Glyph g with room added on both sides."""
    redraw(g, lambda x, y, box: (x + pad, y), (2 * pad, 2 * pad))


def dots_scaled(g, pct):
    """Every outline of glyph g made larger about its own middle: the dots of a colon grow where they stand."""
    a, b = master(g)
    k = 1 + pct / 100.0
    out = []
    for cons in (a, b):
        res = []
        for c in cons:
            cx = (min(q[0] for q in c) + max(q[0] for q in c)) / 2.0
            cy = (min(q[1] for q in c) + max(q[1] for q in c)) / 2.0
            res.append([(int(round(cx + (q[0] - cx) * k)), int(round(cy + (q[1] - cy) * k)), q[2]) for q in c])
        out.append(res)
    EDITED[g] = (out[0], out[1])
    put(g, outline_glyph(out[0], out[1], ADV[g], ADV[g] + ADV_DELTA[g]))


# O and zero are the pair the recognizers confuse most, in every typeface tested. Paperf pulls them apart from both sides.
if OPT.get("owide"):
    for ch in "OQ":
        widen_round(gid(ch), int(OPT["owide"]))
    CHANGES.append({"glyph": "O", "when": "always", "what": "A full circle, wider than Funnel's, so it is not read as a zero. The Q follows."})
if OPT.get("znarrow"):
    for z in (gid("0"), 246):
        widen_round(z, -int(OPT["znarrow"]), in_place=True)
    CHANGES.append({"glyph": "0", "when": "always", "what": "Narrower than Funnel's, in the same width of figure."})
if OPT.get("rleg"):                                              # R with a leg that runs out at a slant. Funnel's upright leg is read as A.
    g = gid("R")
    a, b = master(g)
    la = [(114, 0, 1), (114, 810, 1), (449, 810, 1), (522, 810, 0), (577, 784, 1), (632, 758, 0), (663, 708, 1), (694, 659, 0), (694, 588, 1), (694, 562, 1), (694, 491, 0), (663, 442, 1), (632, 392, 0), (577, 366, 1),
          (716, 0, 1), (602, 0, 1), (473, 340, 1), (206, 340, 1), (206, 0, 1)]
    lb = [(90, 0, 1), (90, 810, 1), (477, 810, 1), (555, 810, 0), (614, 784, 1), (673, 757, 0), (706, 708, 1), (740, 658, 0), (740, 590, 1), (740, 520, 1), (740, 452, 0), (706, 402, 1), (673, 353, 0), (614, 326, 1),
          (772, 0, 1), (562, 0, 1), (417, 300, 1), (274, 300, 1), (274, 0, 1)]
    EDITED[g] = ([la, a[1]], [lb, b[1]])
    put(g, outline_glyph([la, a[1]], [lb, b[1]], ADV[g], ADV[g] + ADV_DELTA[g]))
    CHANGES.append({"glyph": "R", "when": "always", "what": "A leg that runs out at a slant. Funnel's upright leg is read as A in a rough scan."})
if OPT.get("one") == "nofoot":                                   # a one without the bar at its foot
    for g in (gid("1"), 247):
        a, b = master(g)
        if len(a[0]) != 12:
            continue
        na, nb = [[[(c[2][0], 0, 1)] + c[3:9] + [(c[9][0], 0, 1)] for c in m] for m in (a, b)]
        EDITED[g] = (na, nb)
        put(g, outline_glyph(na, nb, ADV[g], ADV[g] + ADV_DELTA[g]))
    CHANGES.append({"glyph": "1", "when": "always", "what": "No bar at its foot, as on Funnel's proportional one. With the bar it is read as l or I."})
if OPT.get("dots"):
    for ch in str(OPT.get("dotset", ":;")):
        dots_scaled(gid(ch), int(OPT["dots"]))
if OPT.get("pad"):
    for ch in str(OPT.get("padset", ":;")):
        padded(gid(ch), int(OPT["pad"]))
    CHANGES.append({"glyph": ": ;", "when": "always", "what": "Larger dots and more room on each side, so they are not lost between figures."})


def zero_marked(g, kind):
    """Funnel's zero with a mark inside, so it cannot be read as the letter O."""
    a, b = master(g)
    cx = (min(q[0] for q in a[0]) + max(q[0] for q in a[0])) // 2
    if kind == "slash":                                          # a short stroke that stays clear of the bowl
        il, ib = min(q[0] for q in a[1]), min(q[0] for q in b[1])
        ir, jr = max(q[0] for q in a[1]), max(q[0] for q in b[1])
        def stroke(x0, x1, y0, y1, t):
            return [(x0 - t // 2, y0, 1), (x1 - t // 2, y1, 1), (x1 + t // 2, y1, 1), (x0 + t // 2, y0, 1)]
        z = [int(v) for v in str(OPT.get("zs", "32/272/538/62/14/292/518/84")).split("/")]   # inset from the inside of the bowl, bottom, top, thickness: Light, then ExtraBold
        if OPT.get("debug"): print("zero inside", il, ir, ib, jr, "bottom/top", min(q[1] for q in a[1]), max(q[1] for q in a[1]), min(q[1] for q in b[1]), max(q[1] for q in b[1]))
        a = a + [stroke(il + z[0], ir - z[0], z[1], z[2], z[3])]
        b = b + [stroke(ib + z[4], jr - z[4], z[5], z[6], z[7])]
    else:
        def dot(rx, ry):                                         # eight points on the curve and eight between, clockwise from the bottom
            k = 0.4142
            seq = [(0, -1), (-k, -1), (-0.7071, -0.7071), (-1, -k), (-1, 0), (-1, k), (-0.7071, 0.7071), (-k, 1), (0, 1), (k, 1), (0.7071, 0.7071), (1, k), (1, 0), (1, -k), (0.7071, -0.7071), (k, -1)]
            return [(int(round(cx + x * rx)), int(round(405 + y * ry)), 1 if n % 2 == 0 else 0) for n, (x, y) in enumerate(seq)]
        tight = bool(OPT.get("znarrow"))                         # a narrower zero has less room inside at the heavy end
        a = a + [dot(48, 72)]
        b = b + [dot(40, 96) if tight else dot(56, 92)]
    return outline_glyph(a, b, ADV[g], ADV[g] + ADV_DELTA[g], overlap=True)


PZERO = 246                                                      # Funnel's proportional zero
ZERO_DOT = add(zero_marked(gid("0"), OPT["zero"]))
PZERO_DOT = add(zero_marked(PZERO, OPT["zero"]))
CHANGES.append({"glyph": "0", "when": "in a fingerprint, and next to a letter", "what": "A short stroke inside." if OPT["zero"] == "slash" else "A dot inside."})

# ff, fi, fl: Funnel's joined forms hold its own f and l. Paperf sets the new letters side by side in their place.
def side_by_side(target, a, b):
    ba, bb = sfnt.glyph_box(GLYF[a]), sfnt.glyph_box(GLYF[b])
    rec = struct.pack(">hhhhh", -1, ba[0], min(ba[1], bb[1]), bb[2] + ADV[a], max(ba[3], bb[3]))
    rec += struct.pack(">HHhh", 0x0023, a, 0, 0) + struct.pack(">HHhh", 0x0003, b, ADV[a], 0)
    d = ADV_DELTA[a] + ADV_DELTA[b]
    GLYF[target], ADV[target], ADV_DELTA[target] = rec, ADV[a] + ADV[b], d
    GVAR[target] = sfnt.gvar_record([0, ADV_DELTA[a], 0, d, 0, 0], [0] * 6)


side_by_side(233, gid("f"), gid("l"))
if OPT["f"] != "funnel":
    side_by_side(231, gid("f"), gid("f"))
    side_by_side(232, gid("f"), gid("i"))

# ---------------------------------------------------------------- new glyphs for the layout features
DIGITS = [gid(c) for c in "0123456789"]
PDIGITS = list(range(246, 256))                                  # Funnel's proportional figures
FIGS = DIGITS + PDIGITS + [ZERO_DOT, PZERO_DOT]
HEXG = DIGITS + [gid(c) for c in "abcdef"]
# f inside a fingerprint: the arm turns down at its end. The recognizers read Funnel's flat-armed f as 1 or t in a run of hexadecimal.
light = [[(193, 0, 1), (193, 528, 1), (40, 528, 1), (40, 600, 1), (194, 600, 1), (194, 750, 1), (194, 795, 0), (218, 818, 1), (242, 840, 0), (284, 840, 1),
          (390, 840, 1), (430, 840, 0), (453, 818, 1), (476, 797, 0), (476, 754, 1), (476, 680, 1), (398, 680, 1), (398, 768, 1), (282, 768, 1), (282, 600, 1), (460, 600, 1), (460, 528, 1), (283, 528, 1), (283, 0, 1)]]
bold = [[(168, 0, 1), (168, 456, 1), (30, 456, 1), (30, 600, 1), (170, 600, 1), (170, 696, 1), (170, 770, 0), (207, 805, 1), (244, 840, 0), (314, 840, 1),
         (420, 840, 1), (489, 840, 0), (526, 805, 1), (564, 770, 0), (564, 696, 1), (564, 650, 1), (436, 650, 1), (436, 696, 1), (346, 696, 1), (346, 600, 1), (520, 600, 1), (520, 456, 1), (348, 456, 1), (348, 0, 1)]]
F_HOOK = add(outline_glyph(light, bold, 540, 600)) if OPT["fhook"] else gid("f")
if OPT["fhook"]: CHANGES.append({"glyph": "f", "when": "in a fingerprint", "what": "Set wider, with a longer bar."})
def look(g): return ZERO_DOT if g == gid("0") else F_HOOK if g == gid("f") else g      # how a character looks inside a fingerprint
FP = {g: shifted(look(g)) for g in HEXG}                         # a character inside a fingerprint
FP[ZERO_DOT] = FP[gid("0")]
FPGAP = {FP[g]: shifted(look(g), extra=OPT["gap"]) for g in HEXG}   # the same, with room after it
RAISED = {gid(c): shifted(gid(c), dy=OPT["raise"]) for c in "-:–"}   # hyphen, colon and en dash at the middle of the figures
UPPER = [gid(chr(c)) for c in range(65, 91)]
LETTERS = UPPER + [gid(chr(c)) for c in range(97, 123)]

# ---------------------------------------------------------------- layout features
old_n = u16(T["GSUB"], u16(T["GSUB"], 8))
L = []                                                           # new lookups, numbered on from Funnel's


def new_lookup(kind, subtables):
    L.append(sfnt.lookup(kind, subtables))
    return old_n + len(L) - 1


def word(s): return [[gid(c)] for c in reversed(s)]              # a run of characters, nearest first


features = [
    (b"zero", [new_lookup(1, [sfnt.single_subst({gid("0"): ZERO_DOT, PZERO: PZERO_DOT})])]),                        # the marked zero everywhere
    (b"ss01", [new_lookup(1, [sfnt.single_subst({gid("0"): ZERO_DOT, PZERO: PZERO_DOT, gid("I"): I_BAR})])]),      # the forms for codes, everywhere
    (b"ss02", [new_lookup(1, [sfnt.single_subst({gid("l"): L_PLAIN})])]),                                          # Funnel's own l
    (b"ss04", [new_lookup(1, [sfnt.single_subst({gid("f"): F_PLAIN})])]),                                          # Funnel's own f
]
s_fp = new_lookup(1, [sfnt.single_subst(FP)])
s_gap = new_lookup(1, [sfnt.single_subst(FPGAP)])
s_raise = new_lookup(1, [sfnt.single_subst(RAISED)])
s_code = new_lookup(1, [sfnt.single_subst({gid("0"): ZERO_DOT, gid("I"): I_BAR})])
colon, zero, cap_i = [gid(":")], [gid("0")], [gid("I")]
hexs, fps, gaps = list(FP), sorted(set(FP.values())), list(FPGAP.values())
marked = [ZERO_DOT, I_BAR]

# 1. A fingerprint is "sha256:" or "ed25519:" and then hexadecimal. Its characters are marked as such, one after another.
#    Funnel joins two f's into one glyph before this runs. In a fingerprint that glyph is taken apart again.
FF = 231
s_split = new_lookup(2, [sfnt.multiple_subst({FF: [FP[gid("f")], FP[gid("f")]]})])
mark = new_lookup(6, [
    sfnt.chain_rule([colon] + word("sha256"), [hexs], [], [(0, s_fp)]),
    sfnt.chain_rule([colon] + word("ed25519"), [hexs], [], [(0, s_fp)]),
    sfnt.chain_rule([fps], [hexs], [], [(0, s_fp)]),
    sfnt.chain_rule([colon] + word("sha256"), [[FF]], [], [(0, s_split)]),
    sfnt.chain_rule([colon] + word("ed25519"), [[FF]], [], [(0, s_split)]),
    sfnt.chain_rule([fps], [[FF]], [], [(0, s_split)]),
])
# 2. Every fourth character of a fingerprint gets room after it, unless it is the last.
group = new_lookup(6, [
    sfnt.chain_rule([fps, fps, fps, colon], [fps], [fps], [(0, s_gap)]),
    sfnt.chain_rule([fps, fps, fps, gaps], [fps], [fps], [(0, s_gap)]),
])
# 3. Between two figures, a hyphen, colon or en dash sits at the middle of the figures: 2027-06-02, 09:00.
dates = new_lookup(6, [
    sfnt.chain_rule([], [colon], [fps], []),                     # not the colon of a fingerprint
    sfnt.chain_rule([FIGS], [list(RAISED)], [FIGS], [(0, s_raise)]),
])
# 4. In a code, where letters and figures stand together, the zero takes a stroke and the capital I takes bars.
#    "Together" means within four characters, with nothing but capitals and figures between.
figs0 = DIGITS + [ZERO_DOT]
code = UPPER + figs0 + [I_BAR]
raised_colon = [RAISED[gid(":")]]
raised_hyphen = [RAISED[gid("-")]]
inner = figs0 + [gid("-")] + raised_hyphen                      # what may stand between a capital and a zero of the same code: LOT-0042, INV-2027-0042
LOWER = [gid(chr(c)) for c in range(97, 123)]
FAR = 10                                                         # how many figures and hyphens a code may run on for
rules = [sfnt.chain_rule([[gid("T")], FIGS], [zero], [], []),    # not the zeros of a time: 2027-06-02T09:00:00Z
         sfnt.chain_rule([raised_colon], [zero], [], []),
         sfnt.chain_rule([figs0, raised_colon], [zero], [], []),
         sfnt.chain_rule([], [zero], [raised_colon], []),        # nor of an hour or an offset: T10:00, UTC-05:00
         sfnt.chain_rule([], [zero], [figs0, raised_colon], []),
         sfnt.chain_rule([raised_hyphen], [zero], [figs0, [gid("T")], FIGS], []),             # nor of the day before the T: 2027-06-02T09
         sfnt.chain_rule([figs0, raised_hyphen], [zero], [[gid("T")], FIGS], [])]
for n in range(4):
    rules.append(sfnt.chain_rule([figs0] * n + [LETTERS + [I_BAR]], [zero], [], [(0, s_code)]))      # a letter, up to three figures, the zero
for n in range(4):
    rules.append(sfnt.chain_rule([], [zero], [figs0] * n + [UPPER], [(0, s_code)]))                  # the zero, up to three figures, a capital
for n in range(4):
    rules.append(sfnt.chain_rule([code] * n + [figs0], [cap_i], [], [(0, s_code)]))                  # a figure, up to three more, the I
for n in range(4):
    rules.append(sfnt.chain_rule([], [cap_i], [code] * n + [DIGITS], [(0, s_code)]))                 # the I, up to three more, a figure
# 5. Off unless asked for (the hyphen option). A code may be written with hyphens: LOT-0042, INV-2027-0042, 0042-A. Its zeros take the stroke as well.
#    Only a capital counts, so pre-2020 stays plain, and a capital that begins a word does not count either: 30-Day.
if OPT.get("hyphen"):
    for n in range(1, FAR + 1):
        rules.append(sfnt.chain_rule([inner] * n + [UPPER + [I_BAR]], [zero], [], [(0, s_code)]))        # a capital, figures and hyphens, the zero
    for n in range(FAR + 1):
        rules.append(sfnt.chain_rule([], [zero], [inner] * n + [[gid("T")], FIGS], []))                  # the date of a time is not a code
        rules.append(sfnt.chain_rule([], [zero], [inner] * n + [UPPER, LOWER], []))                      # 30-Day, 10-Year
    for n in range(1, FAR + 1):
        rules.append(sfnt.chain_rule([], [zero], [inner] * n + [UPPER], [(0, s_code)]))                  # the zero, figures and hyphens, a capital
if OPT.get("near"):                                              # beside an l, a bar or another I, where a plain stroke cannot be told apart
    rules.append(sfnt.chain_rule([[gid("l"), gid("|"), gid("I"), I_BAR]], [cap_i], [], [(0, s_code)]))
    rules.append(sfnt.chain_rule([], [cap_i], [[gid("l"), gid("|"), gid("I")]], [(0, s_code)]))
codes = new_lookup(6, rules)
features.append((b"calt", [mark, dates, codes]))
features.append((b"ss03", [mark, group]))                       # fingerprints in groups of four: easier for people, harder for the recognizers
T["GSUB"] = sfnt.build_gsub(T["GSUB"], L, features)

# ---------------------------------------------------------------- put the font back together
N2 = len(GLYF)
glyf, offs = b"", [0]
for rec in GLYF:
    glyf += rec + b"\0" * (-len(rec) % 4)
    offs.append(len(glyf))
T["glyf"] = glyf
T["loca"] = struct.pack(">%dI" % len(offs), *offs)
LSB = [(i16(rec, 2) if len(rec) >= 10 else 0) for rec in GLYF]
T["hmtx"] = b"".join(struct.pack(">Hh", a, l) for a, l in zip(ADV, LSB))
T_HEAD0 = T["head"]
head = bytearray(T["head"])
UPM = int(OPT.get("upm", u16(head, 18)))                         # units to the em. Fewer units make every letter larger at the same type size.
struct.pack_into(">H", head, 18, UPM)
struct.pack_into(">h", head, 50, 1)                              # long offsets in loca
struct.pack_into(">I", head, 4, int(round(float(VERSION) * 65536)))
T["head"] = bytes(head)
hhea = bytearray(T["hhea"])
LINE = [int(v) for v in str(OPT.get("line", "%d/%d" % (i16(hhea, 4), i16(hhea, 6)))).split("/")]      # top and bottom of a line, so line spacing stays 1.25
struct.pack_into(">hh", hhea, 4, LINE[0], LINE[1])
struct.pack_into(">H", hhea, 34, N2)
struct.pack_into(">H", hhea, 10, max(ADV))
T["hhea"] = bytes(hhea)
maxp = bytearray(T["maxp"])
struct.pack_into(">H", maxp, 4, N2)
struct.pack_into(">H", maxp, 6, MAXP["points"])
struct.pack_into(">H", maxp, 8, MAXP["contours"])
struct.pack_into(">H", maxp, 28, max(u16(maxp, 28), 2))          # components in one glyph
struct.pack_into(">H", maxp, 30, max(u16(maxp, 30), 2))          # depth of components
T["maxp"] = bytes(maxp)

body, goffs = b"", [0]
for rec in GVAR:
    body += rec + b"\0" * (len(rec) % 2)
    goffs.append(len(body))
shared_off = 20 + 4 * (N2 + 1)
T["gvar"] = struct.pack(">HHHHIHHI", 1, 0, u16(gv, 4), u16(gv, 6), shared_off, N2, 1, shared_off + len(gv_shared)) + struct.pack(">%dI" % len(goffs), *goffs) + gv_shared + body

items = sorted(set(ADV_DELTA))
wide = any(not -128 <= d <= 127 for d in items)
block = p16(len(items), 1 if wide else 0, 1, 0) + struct.pack(">%d%s" % (len(items), "h" if wide else "b"), *items)
store = p16(1) + struct.pack(">I", 12) + p16(1) + struct.pack(">I", 12 + len(HV_REGIONS)) + HV_REGIONS + block
store += b"\0" * (-len(store) % 4)
two = len(items) > 255
amap = bytes([0, 0x1F if two else 0x07]) + p16(N2) + b"".join((p16(items.index(d)) if two else bytes([items.index(d)])) for d in ADV_DELTA)
T["HVAR"] = struct.pack(">HHIIII", 1, 0, 20, 20 + len(store), 0, 0) + store + amap

names = sfnt.parse_names(T["name"])
names.update({
    0: "Copyright 2026 The Paperf Project Authors (https://universalpaper.org). Based on Funnel Sans, " + names[0],
    1: FAMILY + " Light", 3: VERSION + ";" + FAMILY + "-Light", 4: FAMILY + " Light", 5: "Version " + VERSION + "; based on Funnel Sans 1.000",
    6: FAMILY + "-Light", 8: "Universal Paper", 9: names[9] + " (Funnel Sans). Paperf changes by the Universal Paper project.",
    10: "Paperf is the typeface of Universal Paper. It is Funnel Sans, changed so that the values in an agreement cannot be misread.",
    11: "https://universalpaper.org", 16: FAMILY, 25: FAMILY,
})
T["name"] = sfnt.build_names(names)
os2 = bytearray(T["OS/2"])
os2[58:62] = b"    "                                             # no registered vendor
struct.pack_into(">hh", os2, 68, LINE[0], LINE[1])
if OPT.get("avar"):                                              # the weight each named weight really draws, as shares of the way from Light to ExtraBold
    shares = [float(v) for v in str(OPT["avar"]).split("/")]     # for 400, 500, 600, 700
    pts = [(-1.0, -1.0), (0.0, 0.0)] + [((w - 300) / 500.0, sh) for w, sh in zip((400, 500, 600, 700), shares)] + [(1.0, 1.0)]
    T["avar"] = struct.pack(">HHHH", 1, 0, 0, 1) + p16(len(pts)) + b"".join(struct.pack(">hh", int(round(a * 16384)), int(round(b * 16384))) for a, b in pts)
    CHANGES.append({"glyph": "weights", "when": "always", "what": "Regular, Medium, SemiBold and Bold are a little heavier than Funnel's. Light and ExtraBold are the same."})
T["OS/2"] = bytes(os2)

os.makedirs(os.path.join(ROOT, "fonts"), exist_ok=True)
out = OPT.get("out", os.path.join(ROOT, "fonts", FAMILY + "-wght.ttf"))
size = sfnt.write(T, out)
CHANGES.append({"glyph": "all", "when": "always", "what": "Larger on the body: %d units to the em where Funnel has %d, so capitals stand %.0f%% of the type size." % (UPM, u16(T_HEAD0, 18), 81000.0 / UPM)})
info = {"family": FAMILY, "version": VERSION, "glyphs": N2, "added": N2 - N, "redrawn": sorted(EDITED), "units_per_em": UPM, "funnel_units_per_em": u16(T_HEAD0, 18), "options": {k: v for k, v in OPT.items() if k != "out"}, "changes": CHANGES,
        "glyph_ids": {"l": gid("l"), "l_plain": L_PLAIN, "I": gid("I"), "I_bar": I_BAR, "zero": gid("0"), "zero_stroke": ZERO_DOT, "f": gid("f"), "f_hook": F_HOOK,
                      "f_plain": F_PLAIN, "colon": gid(":"), "colon_raised": RAISED[gid(":")], "hyphen": gid("-"), "hyphen_raised": RAISED[gid("-")]},
        "features": {"calt": "On by default. After sha256: or ed25519:, the zero takes a short stroke. Between figures, the hyphen, colon and en dash sit at the middle of the figures. Where letters and figures stand together, the zero takes the stroke and the capital I takes bars. The zeros of a date or a time stay plain. The I also takes bars beside an l, a bar or another I.",
                     "ss03": "Fingerprints in groups of four. Easier for people to compare, harder for text recognizers, so it is off unless asked for.",
                     "zero": "The marked zero everywhere.", "ss01": "The marked zero and the barred I everywhere.", "ss02": "Funnel's own l, without the foot.", "ss04": "Funnel's own f, with a flat arm.",
                     "pnum": "Proportional figures. Figures are tabular unless this is on."}}
if "out" not in OPT:
    json.dump(info, open(os.path.join(ROOT, "fonts", "paperf.json"), "w"), indent=1)
print(os.path.basename(out), size, "bytes,", N2, "glyphs")
