"""Drawings of Paperf's outlines for the specimen page. Python 3, standard library only.

Everything is drawn from the outlines the font files hold: the points on the curve, the control
points between them, and the angles and distances measured from those points.
"""
import math


def f(v):
    s = "%.1f" % v
    return s[:-2] if s.endswith(".0") else s


def path(contours, dx=0.0, dy=0.0):
    """TrueType contours (x, y, on the curve) as an SVG path. y grows upward in a font, downward in SVG."""
    out = []
    for c in contours:
        n = len(c)
        start = next((i for i, p in enumerate(c) if p[2]), None)
        if start is None:
            continue
        P = lambda p: "%s %s" % (f(p[0] + dx), f(-(p[1] + dy)))
        d, off = "M" + P(c[start]), None
        for k in range(1, n + 1):
            p = c[(start + k) % n]
            if p[2]:
                d += (" Q%s %s" % (P(off), P(p))) if off else (" L" + P(p))
                off = None
            else:
                if off:
                    mid = ((off[0] + p[0]) / 2.0, (off[1] + p[1]) / 2.0)
                    d += " Q%s %s" % (P(off), P(mid))
                off = p
        out.append(d + "Z")
    return " ".join(out)


def flat(contours, steps=8):
    """The same outline as polygons, for the inside test."""
    polys = []
    for c in contours:
        n = len(c)
        start = next((i for i, p in enumerate(c) if p[2]), None)
        if start is None:
            continue
        poly, cur, off = [tuple(c[start][:2])], tuple(c[start][:2]), None

        def curve(a, b, e):
            for s in range(1, steps + 1):
                t = s / float(steps)
                poly.append(((1 - t) ** 2 * a[0] + 2 * t * (1 - t) * b[0] + t * t * e[0], (1 - t) ** 2 * a[1] + 2 * t * (1 - t) * b[1] + t * t * e[1]))
        for k in range(1, n + 1):
            p = c[(start + k) % n]
            q = tuple(p[:2])
            if p[2]:
                if off:
                    curve(cur, off, q)
                else:
                    poly.append(q)
                cur, off = q, None
            else:
                if off:
                    mid = ((off[0] + q[0]) / 2.0, (off[1] + q[1]) / 2.0)
                    curve(cur, off, mid)
                    cur = mid
                off = q
        polys.append(poly)
    return polys


def inside(polys, x, y):
    hit = False
    for poly in polys:
        n = len(poly)
        for i in range(n):
            (x1, y1), (x2, y2) = poly[i], poly[(i + 1) % n]
            if (y1 > y) != (y2 > y) and x < (x2 - x1) * (y - y1) / (y2 - y1) + x1:
                hit = not hit
    return hit


def unit(dx, dy):
    m = math.hypot(dx, dy) or 1.0
    return dx / m, dy / m


class Drawing:
    """One figure. Units are font units; `view` is (left, bottom, right, top) with y upward."""

    def __init__(self, view, cls="fig", title="", mark=1.0):
        self.v = view
        self.w, self.h = view[2] - view[0], view[3] - view[1]
        self.u = mark * self.w / 100.0                            # the size of marks and small type; `mark` scales it for wide or small figures
        self.parts, self.cls, self.title = [], cls, title

    def X(self, x): return f(x)
    def Y(self, y): return f(-y)

    def add(self, s): self.parts.append(s)

    def guide(self, y, label, side="left"):
        v = self.v
        self.add('<line class="gd" x1="%s" y1="%s" x2="%s" y2="%s"/>' % (f(v[0]), self.Y(y), f(v[2]), self.Y(y)))
        if label:
            x, anchor = (v[0] + 1.6 * self.u, "start") if side == "left" else (v[2] - 1.6 * self.u, "end")
            self.add('<text class="gl" x="%s" y="%s" text-anchor="%s" font-size="%s">%s</text>' % (f(x), f(-y - 1.1 * self.u), anchor, f(2.3 * self.u), label))

    def vline(self, x, cls="sb"):
        self.add('<line class="%s" x1="%s" y1="%s" x2="%s" y2="%s"/>' % (cls, f(x), self.Y(self.v[1]), f(x), self.Y(self.v[3])))

    def glyph(self, contours, dx=0.0, dy=0.0, cls="ink"):
        self.add('<path class="%s" d="%s"/>' % (cls, path(contours, dx, dy)))

    def points(self, contours, dx=0.0, dy=0.0, coords=True, angles=True, only=None, label=None):
        """Handles, points, corner angles and the coordinates of the points on the curve.
        `label` names the points that get their coordinates: (contour, point) pairs. Without it, all do."""
        v, u = self.v, self.u
        polys = flat(contours)
        seen = lambda x, y, m=0: v[0] + m <= x <= v[2] - m and v[1] + m <= y <= v[3] - m
        hand, marks, notes = [], [], []
        for ci, c in enumerate(contours):
            n = len(c)
            for i, p in enumerate(c):
                x, y = p[0] + dx, p[1] + dy
                a, b = c[i - 1], c[(i + 1) % n]
                if not p[2]:                                      # a control point: lines to its neighbours, then a ring
                    for q in (a, b):
                        qx, qy = q[0] + dx, q[1] + dy
                        if seen(x, y) or seen(qx, qy):
                            hand.append('<line class="hd" x1="%s" y1="%s" x2="%s" y2="%s"/>' % (f(x), self.Y(y), f(qx), self.Y(qy)))
                    if seen(x, y):
                        marks.append('<circle class="off" cx="%s" cy="%s" r="%s"/>' % (f(x), self.Y(y), f(0.62 * u)))
                    continue
                if not seen(x, y):
                    continue
                s = 0.62 * u
                marks.append('<rect class="on" x="%s" y="%s" width="%s" height="%s"/>' % (f(x - s), f(-y - s), f(2 * s), f(2 * s)))
                d1, d2 = unit(a[0] - p[0], a[1] - p[1]), unit(b[0] - p[0], b[1] - p[1])
                ang = math.degrees(math.acos(max(-1.0, min(1.0, d1[0] * d2[0] + d1[1] * d2[1]))))
                bx, by = d1[0] + d2[0], d1[1] + d2[1]
                if math.hypot(bx, by) < 0.05:                     # a smooth point: take the side across the line
                    bx, by = -d1[1], d1[0]
                bx, by = unit(bx, by)
                if inside(polys, p[0] + bx * 3, p[1] + by * 3):
                    inx, iny = bx, by
                else:
                    inx, iny = -bx, -by
                corner = a[2] and b[2]
                if angles and corner and seen(x, y, 3 * u) and (only is None or (ci, i) in only):
                    r = 3.4 * u
                    if abs(ang - 90) < 1.5:                       # a right angle: the small square
                        k = 2.0 * u
                        q1 = (x + d1[0] * k, y + d1[1] * k)
                        q2 = (x + d2[0] * k, y + d2[1] * k)
                        q3 = (q1[0] + d2[0] * k, q1[1] + d2[1] * k)
                        notes.append('<path class="an" d="M%s %s L%s %s L%s %s"/>' % (f(q1[0]), self.Y(q1[1]), f(q3[0]), self.Y(q3[1]), f(q2[0]), self.Y(q2[1])))
                    elif abs(ang - 180) > 3:
                        q1 = (x + d1[0] * r, y + d1[1] * r)
                        q2 = (x + d2[0] * r, y + d2[1] * r)
                        cross = d1[0] * d2[1] - d1[1] * d2[0]
                        sweep = 0 if cross > 0 else 1              # y is turned over in SVG
                        notes.append('<path class="an" d="M%s %s A%s %s 0 0 %d %s %s"/>' % (f(q1[0]), self.Y(q1[1]), f(r), f(r), sweep, f(q2[0]), self.Y(q2[1])))
                        mx, my = unit(d1[0] + d2[0], d1[1] + d2[1])
                        notes.append('<text class="at" x="%s" y="%s" text-anchor="middle" font-size="%s">%d°</text>' % (f(x + mx * 6.2 * u), f(-(y + my * 6.2 * u) + 0.8 * u), f(2.3 * u), int(round(ang))))
                if coords and seen(x, y, 2 * u) and (label is None or (ci, i) in label):
                    ox, oy = -inx, -iny                           # the label goes outside the shape
                    tx, ty = x + ox * 2.2 * u, y + oy * 2.2 * u
                    anchor = "start" if ox > 0.3 else "end" if ox < -0.3 else "middle"
                    notes.append('<text class="co" x="%s" y="%s" text-anchor="%s" font-size="%s">%d, %d</text>' % (f(tx), f(-ty + (0.8 * u if abs(oy) < 0.5 else (2.0 * u if oy < 0 else 0))), anchor, f(1.95 * u), round(p[0]), round(p[1])))
        self.parts += hand + marks + notes

    def dim(self, x1, y1, x2, y2, text, off=0.0, side=1):
        """A measured distance between two points, with end ticks. `off` moves the line sideways."""
        u = self.u
        dx, dy = unit(x2 - x1, y2 - y1)
        nx, ny = -dy * side, dx * side
        ax, ay, bx, by = x1 + nx * off, y1 + ny * off, x2 + nx * off, y2 + ny * off
        t = 1.1 * u
        self.add('<path class="dm" d="M%s %s L%s %s M%s %s L%s %s M%s %s L%s %s"/>' % (
            f(ax), self.Y(ay), f(bx), self.Y(by),
            f(ax - nx * t), self.Y(ay - ny * t), f(ax + nx * t), self.Y(ay + ny * t),
            f(bx - nx * t), self.Y(by - ny * t), f(bx + nx * t), self.Y(by + ny * t)))
        if off:
            self.add('<path class="dx" d="M%s %s L%s %s M%s %s L%s %s"/>' % (f(x1), self.Y(y1), f(ax), self.Y(ay), f(x2), self.Y(y2), f(bx), self.Y(by)))
        mx, my = (ax + bx) / 2.0 + nx * 2.4 * u, (ay + by) / 2.0 + ny * 2.4 * u
        anchor = "middle" if abs(nx) < 0.5 else ("start" if nx > 0 else "end")
        self.add('<text class="dt" x="%s" y="%s" text-anchor="%s" font-size="%s">%s</text>' % (f(mx), f(-my + 0.8 * u), anchor, f(2.3 * u), text))

    def note(self, x, y, text, anchor="start", cls="nt"):
        self.add('<text class="%s" x="%s" y="%s" text-anchor="%s" font-size="%s">%s</text>' % (cls, f(x), self.Y(y), anchor, f(2.3 * self.u), text))

    def svg(self, extra=""):
        v = self.v
        return '<svg class="%s" viewBox="%s %s %s %s" role="img" aria-label="%s" %s>%s</svg>' % (
            self.cls, f(v[0]), f(-v[3]), f(self.w), f(self.h), self.title, extra, "".join(self.parts))
