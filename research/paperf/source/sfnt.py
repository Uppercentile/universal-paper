"""Reading and writing font files, and the few OpenType tables Paperf changes. Python 3, standard library only."""
import struct


def u16(b, o): return struct.unpack_from(">H", b, o)[0]
def i16(b, o): return struct.unpack_from(">h", b, o)[0]
def u32(b, o): return struct.unpack_from(">I", b, o)[0]
def p16(*v): return struct.pack(">%dH" % len(v), *v)


def read(path):
    b = open(path, "rb").read()
    tables = {}
    for i in range(u16(b, 4)):
        tag, _, off, ln = struct.unpack_from(">4sIII", b, 12 + 16 * i)
        tables[tag.decode("latin-1")] = b[off:off + ln]
    return tables


def checksum(data):
    data += b"\0" * (-len(data) % 4)
    return sum(struct.unpack(">%dI" % (len(data) // 4), data)) & 0xFFFFFFFF


def write(tables, path):
    tags = sorted(tables)
    n = len(tags)
    es = n.bit_length() - 1
    head = bytearray(tables["head"])
    head[8:12] = b"\0\0\0\0"
    tables = dict(tables, head=bytes(head))
    out = bytearray(struct.pack(">IHHHH", 0x00010000, n, 16 * 2 ** es, es, 16 * n - 16 * 2 ** es))
    off = 12 + 16 * n
    body = bytearray()
    for t in tags:
        d = tables[t]
        out += struct.pack(">4sIII", t.encode("latin-1"), checksum(d), off + len(body), len(d))
        body += d + b"\0" * (-len(d) % 4)
    out += body
    adj = (0xB1B0AFBA - checksum(bytes(out))) & 0xFFFFFFFF
    head_off = [u32(out, 12 + 16 * i + 8) for i in range(n) if out[12 + 16 * i:16 + 16 * i] == b"head"][0]
    struct.pack_into(">I", out, head_off + 8, adj)
    open(path, "wb").write(out)
    return len(out)


# ---- glyphs

def simple_glyph(contours, overlap=False):
    """contours: lists of (x, y, on_curve). Returns the glyf record."""
    pts = [p for c in contours for p in c]
    xs, ys = [p[0] for p in pts], [p[1] for p in pts]
    ends, k = [], -1
    for c in contours:
        k += len(c)
        ends.append(k)
    out = struct.pack(">hhhhh", len(contours), min(xs), min(ys), max(xs), max(ys)) + p16(*ends) + p16(0)
    out += bytes((1 if p[2] else 0) | (0x40 if overlap and i == 0 else 0) for i, p in enumerate(pts))
    px = py = 0
    xb = yb = b""
    for p in pts:
        xb += struct.pack(">h", p[0] - px)
        yb += struct.pack(">h", p[1] - py)
        px, py = p[0], p[1]
    return out + xb + yb


def composite_glyph(gid, dx, dy, bbox):
    """One component, moved by (dx, dy). bbox is the component's own box."""
    return struct.pack(">hhhhh", -1, bbox[0] + dx, bbox[1] + dy, bbox[2] + dx, bbox[3] + dy) + struct.pack(">HHhh", 0x0003, gid, dx, dy)


def glyph_box(rec):
    return struct.unpack_from(">hhhh", rec, 2) if len(rec) >= 10 else (0, 0, 0, 0)


def packed_deltas(vals):
    out, i = bytearray(), 0
    while i < len(vals):
        j = i
        if vals[i] == 0:
            while j < len(vals) and vals[j] == 0 and j - i < 64:
                j += 1
            out.append(0x80 | (j - i - 1))
        elif -128 <= vals[i] <= 127:
            while j < len(vals) and vals[j] != 0 and -128 <= vals[j] <= 127 and j - i < 64:
                j += 1
            out.append(j - i - 1)
            out += struct.pack(">%db" % (j - i), *vals[i:j])
        else:
            while j < len(vals) and not -128 <= vals[j] <= 127 and j - i < 64:
                j += 1
            out.append(0x40 | (j - i - 1))
            out += struct.pack(">%dh" % (j - i), *vals[i:j])
        i = j
    return bytes(out)


def gvar_record(dx, dy):
    """One tuple at the heavy end of the weight axis, with a delta for every point and the four phantom points."""
    data = b"\0" + packed_deltas(dx) + packed_deltas(dy)        # 0 = all points
    rec = p16(1, 8) + p16(len(data), 0x2000 | 0) + data          # private point numbers, shared tuple 0
    return rec + b"\0" * (len(rec) % 2)


# ---- layout: coverage, single substitution, chained context

def coverage(glyphs):
    g = sorted(glyphs)
    return p16(1, len(g), *g)


def single_subst(mapping):
    src = sorted(mapping)
    return p16(2, 6 + 2 * len(src), len(src), *[mapping[g] for g in src]) + coverage(src)


def multiple_subst(mapping):
    """One glyph becomes several: {glyph: [glyphs]}."""
    src = sorted(mapping)
    seqs = [p16(len(mapping[g]), *mapping[g]) for g in src]
    head = 6 + 2 * len(src)
    offs, pos = [], head
    for q in seqs:
        offs.append(pos)
        pos += len(q)
    return p16(1, pos, len(src), *offs) + b"".join(seqs) + coverage(src)


def chain_rule(backtrack, inputs, lookahead, actions):
    """backtrack is given nearest first. actions: (position in the input, lookup index)."""
    n = len(backtrack) + len(inputs) + len(lookahead)
    head_len = 2 + 2 + 2 * len(backtrack) + 2 + 2 * len(inputs) + 2 + 2 * len(lookahead) + 2 + 4 * len(actions)
    covs, offs, pos, seen = [], [], head_len, {}
    for s in backtrack + inputs + lookahead:
        c = coverage(s)
        if c not in seen:                                         # the same set of glyphs is written once and pointed to again
            seen[c] = pos
            covs.append(c)
            pos += len(c)
        offs.append(seen[c])
    nb, ni = len(backtrack), len(inputs)
    out = p16(3, nb, *offs[:nb]) + p16(ni, *offs[nb:nb + ni]) + p16(len(lookahead), *offs[nb + ni:]) + p16(len(actions))
    for a in actions:
        out += p16(*a)
    assert len(out) == head_len and n == len(offs)
    return out + b"".join(covs)


def lookup(kind, subtables):
    out = p16(kind, 0, len(subtables))
    pos = 6 + 2 * len(subtables)
    for s in subtables:
        out += p16(pos)
        pos += len(s)
    return out + b"".join(subtables)


def parse_layout_lists(b):
    """Scripts and features of a GSUB table, as plain lists."""
    so, fo, lo = u16(b, 4), u16(b, 6), u16(b, 8)
    def langsys(o): return [u16(b, o + 2), [u16(b, o + 6 + 2 * k) for k in range(u16(b, o + 4))]]
    scripts = []
    for i in range(u16(b, so)):
        tag = b[so + 2 + 6 * i:so + 6 + 6 * i]
        st = so + u16(b, so + 6 + 6 * i)
        dflt = langsys(st + u16(b, st)) if u16(b, st) else None
        langs = [(b[st + 4 + 6 * j:st + 8 + 6 * j], langsys(st + u16(b, st + 8 + 6 * j))) for j in range(u16(b, st + 2))]
        scripts.append((tag, dflt, langs))
    features = []
    for i in range(u16(b, fo)):
        ft = fo + u16(b, fo + 6 + 6 * i)
        features.append((b[fo + 2 + 6 * i:fo + 6 + 6 * i], [u16(b, ft + 4 + 2 * k) for k in range(u16(b, ft + 2))]))
    lookups = [lo + u16(b, lo + 2 + 2 * i) for i in range(u16(b, lo))]
    return scripts, features, lookups


def build_gsub(old, new_lookups, new_features):
    """Keeps every lookup of the old table where it is, and adds lookups and features after them.
    new_features: (tag, [lookup indices]) where the indices count on from the old lookups."""
    scripts, features, old_lookups = parse_layout_lists(old)
    feats = [(t, l, i) for i, (t, l) in enumerate(features)] + [(t, l, None) for t, l in new_features]
    feats.sort(key=lambda f: f[0])
    remap = {f[2]: i for i, f in enumerate(feats) if f[2] is not None}
    added = [i for i, f in enumerate(feats) if f[2] is None]

    def langsys(ls):
        idx = sorted([remap[i] for i in ls[1]] + added)
        return p16(0, 0xFFFF if ls[0] == 0xFFFF else remap[ls[0]], len(idx), *idx)

    sl = p16(len(scripts))
    tabs, pos = [], 2 + 6 * len(scripts)
    for tag, dflt, langs in scripts:
        head = 4 + 6 * len(langs)
        parts, rec, p = [], b"", head
        d_off = 0
        if dflt:
            d_off = p
            parts.append(langsys(dflt))
            p += len(parts[-1])
        for lt, ls in langs:
            rec += lt + p16(p)
            parts.append(langsys(ls))
            p += len(parts[-1])
        t = p16(d_off, len(langs)) + rec + b"".join(parts)
        sl += tag + p16(pos)
        tabs.append(t)
        pos += len(t)
    sl += b"".join(tabs)

    fl = p16(len(feats))
    tabs, pos = [], 2 + 6 * len(feats)
    for tag, lk, _ in feats:
        t = p16(0, len(lk), *lk)
        fl += tag + p16(pos)
        tabs.append(t)
        pos += len(t)
    fl += b"".join(tabs)

    n = len(old_lookups) + len(new_lookups)
    ll_pos = 10 + len(sl) + len(fl)
    old_pos = ll_pos + 2 + 2 * n                                  # the old table is kept whole, right after the list
    offs = [old_pos + o - ll_pos for o in old_lookups]
    p = old_pos + len(old) + (len(old) % 2)
    body = b""
    for lk in new_lookups:
        offs.append(p + len(body) - ll_pos)
        body += lk + b"\0" * (len(lk) % 2)
    assert max(offs) < 65536
    return p16(1, 0, 10, 10 + len(sl), ll_pos) + sl + fl + p16(n, *offs) + old + b"\0" * (len(old) % 2) + body


# ---- names

def parse_names(b):
    so, out = u16(b, 4), {}
    for i in range(u16(b, 2)):
        pid, eid, lid, nid, ln, off = struct.unpack_from(">6H", b, 6 + 12 * i)
        if pid == 3:
            out[nid] = b[so + off:so + off + ln].decode("utf-16-be")
    return out


def build_names(names):
    recs, data = b"", b""
    for nid in sorted(names):
        s = names[nid].encode("utf-16-be")
        recs += struct.pack(">6H", 3, 1, 0x409, nid, len(s), len(data))
        data += s
    return p16(0, len(names), 6 + 12 * len(names)) + recs + data


# ---- kerning for the fixed-weight fonts

def kern_gpos(pairs):
    """A GPOS table with one feature, kern, from a list of (left glyph, right glyph, value)."""
    by_left = {}
    for a, b, v in pairs:
        by_left.setdefault(a, []).append((b, v))
    subs, chunk, size = [], [], 0
    for a in sorted(by_left):                                    # split so that every subtable stays under 64 KB
        need = 4 + 4 * len(by_left[a]) + 2
        if chunk and size + need > 50000:
            subs.append(chunk)
            chunk, size = [], 0
        chunk.append(a)
        size += need
    if chunk:
        subs.append(chunk)
    tables = []
    for lefts in subs:
        head = 10 + 2 * len(lefts)
        cov = coverage(lefts)
        sets, offs, pos = [], [], head + len(cov)
        for a in lefts:
            recs = sorted(by_left[a])
            st = p16(len(recs)) + b"".join(struct.pack(">Hh", b, v) for b, v in recs)
            offs.append(pos)
            sets.append(st)
            pos += len(st)
        tables.append(p16(1, head, 0x0004, 0, len(lefts), *offs) + cov + b"".join(sets))
    # one lookup of extension subtables, so the offsets may be long
    n = len(tables)
    lk = p16(9, 0, n) + p16(*[6 + 2 * n + 8 * i for i in range(n)])
    pos = 6 + 2 * n + 8 * n
    ext = b""
    for i, t in enumerate(tables):
        ext += p16(1, 2) + struct.pack(">I", pos - (6 + 2 * n + 8 * i))
        pos += len(t)
    lk += ext + b"".join(tables)
    langsys = p16(0, 0xFFFF, 1, 0)
    script = p16(4, 0) + langsys
    sl = p16(2) + b"DFLT" + p16(14) + b"latn" + p16(14 + len(script)) + script + script
    fl = p16(1) + b"kern" + p16(8) + p16(0, 1, 0)
    ll = p16(1, 4) + lk
    return p16(1, 0, 10, 10 + len(sl), 10 + len(sl) + len(fl)) + sl + fl + ll
