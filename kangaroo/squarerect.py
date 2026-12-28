"""A rectangle made of squares that grow from a row of small ones (2018 Q17 Austria, 2018 Q22 IKMC):
build it, measure it cell by cell, draw it, and show square by square how the sides are found."""
from __future__ import annotations

from . import anim
from .figures import Fig


def build(rng, n, steps):
    """Squares (x, y, side) in units of the smallest side: a row of n unit squares, then `steps`
    times a square laid along a long side of the rectangle so far (so it covers that whole side)."""
    sq = [(i, 0, 1) for i in range(n)]
    x0, y0, w, h = 0, 0, n, 1
    for _ in range(steps):
        if w >= h:                      # lay a w-square above or below
            if rng.random() < 0.5:
                sq.append((x0, y0 + h, w))
            else:
                y0 -= w
                sq.append((x0, y0, w))
            h += w
        else:                           # lay an h-square left or right
            if rng.random() < 0.5:
                sq.append((x0 + w, y0, h))
            else:
                x0 -= h
                sq.append((x0, y0, h))
            w += h
    sq = [(x - x0, y - y0, s) for x, y, s in sq]
    if rng.random() < 0.5:              # sometimes start with a column of small squares
        sq = [(y, x, s) for x, y, s in sq]
        w, h = h, w
    return sq, w, h


def cells(sq):
    """Unit cells covered by the squares; asserts they do not overlap."""
    out = set()
    for x, y, s in sq:
        c = {(x + i, y + j) for i in range(s) for j in range(s)}
        assert not (c & out), "squares overlap"
        out |= c
    return out


def measure(sq):
    """(width, height, area, perimeter) in units, worked out by counting cells, not from the build."""
    c = cells(sq)
    w = max(x for x, _ in c) + 1
    h = max(y for _, y in c) + 1
    assert len(c) == w * h, "squares do not fill the rectangle"
    edges = sum((x + dx, y + dy) not in c for x, y in c for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1)))
    return w, h, len(c), edges


def draw(sq, w, h, label=None, side=None, fills=None):
    """fills: colours for the squares after the small ones, in the order they were laid; the small ones get the first."""
    scale = max(115 / max(w, h), 12)
    f = Fig(w, h, scale=scale)
    big = 0
    for x, y, s in sq:
        big += s > 1
        f.rect(x, y, s, s, fill=fills[big % len(fills)] if fills else None)
        if s == 1 and label:
            f.text(x + 0.5, y + 0.5, label, size=min(9, scale * 0.7))
    if side:                            # a length: next to a side of a small square on the edge of the picture
        for x, y, s in sq:
            gone = [k for k, out in (("below", y == 0), ("above", y + s == h), ("left", x == 0), ("right", x + s == w)) if out]
            if s == 1 and gone:
                a, b = {"below": ((x, y), (x + 1, y)), "above": ((x, y + 1), (x + 1, y + 1)), "left": ((x, y), (x, y + 1)),
                        "right": ((x + 1, y), (x + 1, y + 1))}[gone[0]]
                f.side(a, b, side, gone[0])
                break
    return f.drawing()


def animate(sq, w, h, end, u=1, unit="", between=None):
    """The squares come one by one, each as long as the squares it lies along. Every number stands next to a side (never
    in the middle of a square, where it would look like an area). end: the last caption."""
    scale = 300 / max(w, h)
    sc = anim.Scene(w, h, scale=scale, margin=34)
    n = sum(s == 1 for _, _, s in sq)
    colour = ["#ffe27a", "#a9d2f5", "#b9e3b0", "#f7c6a3", "#d9c4ef"]
    px = 1 / scale                                       # one pixel
    thick, gap = 6 * px, 2 * px
    grown = []
    for i, (x, y, s) in enumerate(sq[n:], n):
        old = sq[:i]
        x0, x1 = min(a for a, _, _ in old), max(a + t for a, _, t in old)
        y0, y1 = min(b for _, b, _ in old), max(b + t for _, b, t in old)
        ox, oy, flat, key, out = ((x, y, False, "sx", 1) if x >= x1 else (x + s, y, False, "sx", -1) if x + s <= x0 else
                                  (x, y, True, "sy", 1) if y >= y1 else (x, y + s, True, "sy", -1))
        near = sorted((a, t) if flat else (b, t) for a, b, t in old        # the squares along the shared side
                      if (oy in (b, b + t) if flat else ox in (a, a + t)))
        near = [(p, t) for p, t in near if (x <= p < x + s if flat else y <= p < y + s)]
        assert sum(t for _, t in near) == s
        grown.append((i, key, s, near, ox, oy, flat, out))

    def lengths(near, ox, oy, flat, out):
        """The numbers next to the sides `near`, on the side `out` of the line."""
        put = []
        for p, t in near:
            z = min(18, max(9, 0.8 * t * scale))
            d = out * (z / 2 + 6 + (0 if flat or t * u < 10 else z / 4)) * px
            put.append(anim.text(p + t / 2 if flat else ox + d, oy + d if flat else p + t / 2, t * u, z))
        return put
    for i, _, _, near, ox, oy, flat, out in grown:       # below the squares: the new square covers them
        sc.actor(f"len{i}", lengths(near, ox, oy, flat, out), o=0)
    for i in range(n):
        sc.actor(f"q{i}", [anim.rect(0, 0, 1, 1, fill=colour[0])], x=sq[i][0], y=sq[i][1])
    for i, key, s, near, ox, oy, flat, out in grown:
        x, y, _ = sq[i]
        far = (y - oy + (s if out > 0 else 0)) if flat else (x - ox + (s if out > 0 else 0))    # the side across
        at, lo = far - out * 8 * px, 3 * px                                                     # an arrow along it
        p0 = (x - ox if flat else y - oy)
        turned = (lambda a, b: (a, b)) if flat else (lambda a, b: (b, a))
        tips = [anim.poly([turned(p0 + e, at), turned(p0 + e + k * 8 * px, at + 4 * px), turned(p0 + e + k * 8 * px, at - 4 * px)],
                          fill="#222", width=0) for e, k in ((lo, 1), (s - lo, -1))]
        name = f"{s * u}{unit if s * scale > 85 else ''}"
        d = out * (20 if flat else 14 + 5 * len(name)) * px
        sc.actor(f"q{i}", [anim.rect(x - ox, y - oy, s, s, fill=colour[(i - n + 1) % 5]),
                           anim.poly(anim.bar(turned(p0 + lo, at), turned(p0 + s - lo, at), 1.4 * px), fill="#222", width=0)]
                 + tips + [anim.text(*turned(p0 + s / 2, at - d + out * 6 * px if flat else at - d + out * 2 * px), name, 17)],
                 x=ox, y=oy, **{key: 0})
    red = lambda pieces: anim.poly(*pieces, fill="#d62828", width=0)                            # noqa: E731
    for i, _, _, near, ox, oy, flat, _ in grown:
        sc.actor(f"red{i}", [red([anim.bar((p + gap, oy), (p + t - gap, oy), thick) if flat else
                                  anim.bar((ox, p + gap), (ox, p + t - gap), thick) for p, t in near])], o=0)
    ends = lambda v: f"{v * u}"                                                                 # noqa: E731
    sc.actor("whole", [red([anim.bar((0, h), (w, h), thick), anim.bar((0, 0), (0, h), thick)]),
                       anim.text(w / 2, h + 18 * px, ends(w), 20), anim.text(-19 * px, h / 2, ends(h), 20)], o=0)
    first = grown[0][0]
    sc.step("Start with the smallest squares, and count in small sides: each of their sides is 1 long." if between else
            f"Start with the smallest squares. Each of their sides is {u}{unit} long."
            + ("" if unit else " (1 × 1 is area 1.)"), [anim.move([f"red{first}", f"len{first}"], o=1)])
    was = []
    for i, key, s, near, *_ in grown:
        sc.step(f"The next square is as long as the red sides together: {' + '.join(str(t * u) for _, t in near)} = {s * u}{unit}.",
                [anim.move([f"red{i}", f"len{i}"], o=1)] + ([anim.move(was, o=0)] if was else []), [anim.move(f"q{i}", **{key: 1})])
        was = [f"red{i}"]
    if between:
        sc.step(between, [anim.move(was, o=0)])
    sc.step(end, [anim.move(was, o=0), anim.move("whole", o=1)])
    return sc.data


def sides(sq):
    return sorted({s for _, _, s in sq})


def path_text(sq, u=1):
    """'1, 3, 4, 7' - the sides found one after the other."""
    return ", ".join(str(s * u) for s in sides(sq))


def area_mistakes(sq, w, h, n, u=1):
    big = sides(sq)
    return [(2 * (w + h) * u, "work out the perimeter, not the area"),
            ((w + h) * u, "add width and height instead of multiplying them"),
            ((big[-1] * u) ** 2, "give only the area of the biggest square"),
            ((big[-1] ** 2 + big[-2] ** 2) * u * u, "add only the two biggest squares"),
            ((w * h - n) * u * u, "forget the small squares"),
            (w * (h - 1) * u * u if h > w else (w - 1) * h * u * u,
             "forget the small squares when you add up the long side")]
