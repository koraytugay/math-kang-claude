"""Animated solutions for "which pieces fill this shape": the pieces wait below the shape, turn, flip over and move in.

Cells are (x, y) unit squares (kangaroo.polyomino) or (x, y, q) quarters of a square (kangaroo.halfsquares).
"""
from __future__ import annotations

from . import anim, halfsquares

COLOURS = ["#a9d2f5", "#b9e3b0", "#f7c6a3", "#d9c4ef", "#cdb48f", "#9fdcd6"]
YELLOW = "#ffe27a"


def _polys(cells):
    if len(next(iter(cells))) == 3:
        return halfsquares._parts(cells)
    return [[(x, y), (x + 1, y), (x + 1, y + 1), (x, y + 1)] for x, y in sorted(cells)]


def _box(cells):
    xs, ys = [c[0] for c in cells], [c[1] for c in cells]
    return min(xs), min(ys), max(xs) + 1, max(ys) + 1


def _marks(cells):
    """One point for every cell, measured from the middle of the piece."""
    x0, y0, x1, y1 = _box(cells)
    side = [(0, -0.3), (0.3, 0), (0, 0.3), (-0.3, 0)]
    return [(c[0] + 0.5 + (side[c[2]][0] if len(c) == 3 else 0) - (x0 + x1) / 2,
             c[1] + 0.5 + (side[c[2]][1] if len(c) == 3 else 0) - (y0 + y1) / 2) for c in cells]


def how_to_turn(cells, target):
    """(flip, quarter turns clockwise -1..2) that bring the piece `cells` into the position of `target`."""
    want = {(round(x, 2) + 0, round(y, 2) + 0) for x, y in _marks(target)}
    for flip in (False, True):
        for k in (0, 1, -1, 2):
            pts = [(-x, y) if flip else (x, y) for x, y in _marks(cells)]
            for _ in range(k % 4):
                pts = [(y, -x) for x, y in pts]
            if {(round(x, 2) + 0, round(y, 2) + 0) for x, y in pts} == want:
                return flip, k
    raise ValueError("the piece does not have this shape")


class Fit:
    def __init__(self, region, pieces, base=(), sizes=False, dot=None):
        """region: the cells to fill (white); base: [(cells, fill)] what lies there already; pieces: the pieces as they are
        shown in the question; sizes: write under every piece how many squares it has; dot: a point (x, y) to mark."""
        self.region, self.pieces = frozenset(region), [frozenset(p) for p in pieces]
        every = set(self.region).union(*[c for c, _ in base])
        bx0, by0, bx1, by1 = _box(every)
        boxes = [_box(p) for p in pieces]
        gap = 1.0
        row = sum(b[2] - b[0] for b in boxes) + gap * (len(boxes) - 1)
        high = max(b[3] - b[1] for b in boxes)
        low = 0.9 if sizes else 0
        W, H = max(row, bx1 - bx0), low + high + 1 + by1 - by0
        sc = self.sc = anim.Scene(W, H, scale=min(36, 460 / W, 330 / H), margin=10)
        self.ox, self.oy = (W - (bx1 - bx0)) / 2 - bx0, low + high + 1 - by0
        move = lambda polys: [[(x + self.ox, y + self.oy) for x, y in p] for p in polys]         # noqa: E731
        for i, (cells, fill) in enumerate(base):
            if cells:
                sc.actor(f"base{i}", [anim.poly(*move(_polys(cells)), fill=fill, width=1)])
        for x, y in sorted({c[:2] for c in self.region}):
            part = {c for c in self.region if c[:2] == (x, y)}
            sc.actor(f"c{x}_{y}", [anim.poly(*move(_polys(part)), fill="#fff", width=1)])
        self.home, x = [], (W - row) / 2
        for i, (p, b) in enumerate(zip(self.pieces, boxes)):
            w, h = b[2] - b[0], b[3] - b[1]
            self.home.append((x + w / 2, low + high / 2))
            if sizes:
                sc.actor(f"size{i}", [anim.text(0, 0, halfsquares.area2(p) if len(next(iter(p))) == 3 else len(p), 17)],
                         x=x + w / 2, y=0.35)
            x += w + gap
        for i, (p, b) in enumerate(zip(self.pieces, boxes)):
            cx, cy = (b[0] + b[2]) / 2, (b[1] + b[3]) / 2
            sc.actor(f"p{i}", [anim.poly(*[[(x - cx, y - cy) for x, y in q] for q in _polys(p)], fill=COLOURS[i % 6], width=1.6)],
                     x=self.home[i][0], y=self.home[i][1])
        if dot:
            sc.actor("dot", [anim.poly(anim.disc(0, 0, 0.13), fill="#111", width=0)], x=dot[0] + self.ox, y=dot[1] + self.oy)
        self.left = set(self.region)

    def colour(self, cells, fill=YELLOW):
        return anim.move(sorted({f"c{c[0]}_{c[1]}" for c in cells}), f=fill)

    def phases(self, i, target):
        """Piece i turns and moves onto the cells `target`. -> (phases, how: "", "turned", ...)"""
        flip, k = how_to_turn(self.pieces[i], target)
        x0, y0, x1, y1 = _box(target)
        out = []
        if flip:
            out.append([anim.move(f"p{i}", sx=-1)])
        if k:
            out.append([anim.move(f"p{i}", r=90 * k)])
        out.append([anim.move(f"p{i}", x=(x0 + x1) / 2 + self.ox, y=(y0 + y1) / 2 + self.oy)])
        self.left -= set(target)
        return out, " and ".join(w for w, on in (("flipped over", flip), ("turned", k)) if on)

    def back(self, *pieces):
        return [anim.move(f"p{i}", x=self.home[i][0], y=self.home[i][1], r=0, sx=1) for i in pieces]

    def tight(self, left):
        """The square of what is left with the least room around it."""
        squares = {c[:2] for c in left}
        free = lambda s: sum((s[0] + dx, s[1] + dy) in squares for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1)))  # noqa: E731
        return min(sorted(squares), key=free)

    def fill(self, used):
        """All the pieces go in, one by one, always where there is the least room. used: [(piece, cells)]."""
        used = [(i, frozenset(c)) for i, c in used]
        for n in range(len(used)):
            spot = self.tight(self.left)
            here = {c for c in self.left if c[:2] == spot}
            i, cells = next((i, c) for i, c in used if c & here)
            used = [u for u in used if u[0] != i]
            ph, how = self.phases(i, cells)
            fits = f"{how[0].upper() + how[1:]}, this piece" if how else "This piece"
            if len(self.region) <= len(cells):
                say = f"{fits} fits exactly."
            elif not used:
                say = f"{fits} fills what is left exactly."
            else:
                say = f"{'Start' if n == 0 else 'Go on'} where there is little room (yellow). {fits} fits there."
            self.sc.step(say, *([[self.colour(here)]] if used else []), *ph, [self.colour(here, "#fff")])

    def tiled(self, sol):
        """A solution of halfsquares.tilings as [(piece, cells)]."""
        return [(i, {q for q, j in sol.items() if j == i}) for i in sorted(set(sol.values()))]


def fill_scene(region, pieces, used, begin, end, base=(), sizes=False, spare=None, key=None):
    """begin: the first caption(s); used: [(piece, cells)]; spare: a caption about the pieces that are not needed."""
    f = Fit(region, pieces, base, sizes)
    for say in [begin] if isinstance(begin, str) else begin:
        f.sc.step(say)
    f.fill(used)
    rest = [i for i in range(len(pieces)) if i not in [u for u, _ in used]]
    if spare and rest:
        f.sc.step(spare, [anim.move([f"p{i}" for i in rest], by=(0, 0), hop=0.8)])
    if end:
        f.sc.step(end)
    f.sc.ending(key if key is not None else f"{sorted(region)} {sorted(map(sorted, pieces))}")
    return f.sc.data
