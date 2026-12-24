"""Cube buildings as animation shapes (kangaroo.anim), drawn like kangaroo.cubes.draw_cubes.

Actors are drawn in the order they are made: make the parts that are far away (large y) first, then from left to right
and from the bottom to the top.
"""
from __future__ import annotations

from . import anim
from .cubes import DX, DY

WHITE = {"front": "#ffffff", "top": "#ededed", "side": "#ccc7bd"}
RED = {"front": "#f4a09a", "top": "#f9c2bd", "side": "#d8736b"}
BLUE = {"front": "#a9d2f5", "top": "#cfe6fa", "side": "#74a9d8"}
YELLOW = {"front": "#ffe27a", "top": "#fff0b3", "side": "#dcb93f"}
GREEN = {"front": "#b9e3b0", "top": "#d8f0d2", "side": "#86bf7a"}


def at(x, y, z):
    """Where the point (x right, y back, z up) is on paper."""
    return x + DX * y, z + DY * y


def slab(cells, colours=WHITE, width=1.0):
    """The cubes as shapes for one actor. colours: a dict like WHITE, or a function (face, cell) -> colour."""
    cells = set(cells)
    pick = colours if callable(colours) else lambda face, cell: colours[face]
    runs = []                                         # neighbours with the same colour share a path: less to draw
    for x, y, z in sorted(cells, key=lambda c: (-c[1], c[0], c[2])):
        for face, hidden, pts in (
                ("side", (x + 1, y, z), ((x + 1, y, z), (x + 1, y + 1, z), (x + 1, y + 1, z + 1), (x + 1, y, z + 1))),
                ("top", (x, y, z + 1), ((x, y, z + 1), (x + 1, y, z + 1), (x + 1, y + 1, z + 1), (x, y + 1, z + 1))),
                ("front", (x, y - 1, z), ((x, y, z), (x + 1, y, z), (x + 1, y, z + 1), (x, y, z + 1)))):
            if hidden not in cells:
                fill = pick(face, (x, y, z))
                poly = [at(*p) for p in pts]
                if runs and runs[-1][0] == fill:
                    runs[-1][1].append(poly)
                else:
                    runs.append((fill, [poly]))
    return [anim.poly(*polys, fill=fill, width=width) for fill, polys in runs]


class Apart:
    """The block as 27 parts (8 corners, 12 edges, 6 faces, the inside) that can be pulled apart."""

    def __init__(self, a, b, c, bottom=True):
        """bottom: is it painted underneath too?"""
        self.size, self.gap = (a, b, c), 0.45 * max(a, b, c) ** 0.5
        g = self.gap
        W, H = a + DX * b + 2 * g * (1 + DX), c + DY * b + 2 * g * (1 + DY)
        self.sc = sc = anim.Scene(W, H, scale=min(46, 420 / W, 330 / H), margin=8)
        ox, oy = g * (1 + DX), g * (1 + DY)
        self.parts = {}
        cut = lambda n: [(0, 1), (1, n - 1), (n - 1, n)]                                          # noqa: E731
        paint = {"front": "#8fb4dc", "top": "#b5d0ec", "side": "#6691bf"}
        bare = {"front": "#fff", "top": "#f1f1f1", "side": "#ddd8cf"}

        def fill(face, cell):
            x, y, z = cell
            return (paint if {"front": y == 0, "top": z == c - 1, "side": x == a - 1}[face] else bare)[face]
        for j in (2, 1, 0):
            for i in (0, 1, 2):
                for k in (0, 1, 2):
                    (x0, x1), (y0, y1), (z0, z1) = cut(a)[i], cut(b)[j], cut(c)[k]
                    cells = {(x, y, z) for x in range(x0, x1) for y in range(y0, y1) for z in range(z0, z1)}
                    if cells:
                        name = f"p{i}{j}{k}"
                        self.parts[name] = ((i, j, k), len(cells))
                        sc.actor(name, slab(cells, fill), x=ox, y=oy)
        self.bottom = bottom

    def painted(self, name):
        (i, j, k), _ = self.parts[name]
        return (i != 1) + (j != 1) + (k == 2 or k == 0 and self.bottom)

    def pull(self):
        g = self.gap
        return [anim.move(p, by=((i - 1) * g + DX * (j - 1) * g, (k - 1) * g + DY * (j - 1) * g))
                for p, ((i, j, k), _) in self.parts.items()]

    def only(self, keep):
        """Everything else gets pale."""
        keep = set(keep)
        return [anim.move([p for p in self.parts if p in keep], o=1), anim.move([p for p in self.parts if p not in keep], o=0.1)]

    def named(self, test):
        return [p for p, (at_, _) in self.parts.items() if test(*at_)]

    def count(self, names):
        return sum(self.parts[p][1] for p in names)


def start_apart(n, bottom=True, say="The big cube is painted on the outside. Now pull it apart: the new faces inside have no paint."):
    """A painted cube (n) or brick ((a, b, c)) after its first step: pulled apart."""
    s = Apart(*(n if isinstance(n, tuple) else (n, n, n)), bottom)
    s.sc.step(say, s.pull(), ms=1500)
    return s
