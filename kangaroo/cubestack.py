"""Cubes stacked in the back-left corner of a box: random stacks, counting, and the animation that fills the box."""
from __future__ import annotations

from . import anim
from .cubeanim import BLUE, at, slab
from .cubes import DX, DY


def heights(rng, a, b, c, fill):
    """Column heights on an a x b floor (x right, y back), stacked in the back-left corner:
    never taller towards the front or to the right, so every column top can be seen."""
    for _ in range(500):
        h = [[0] * b for _ in range(a)]
        for x in range(a):
            for y in range(b - 1, -1, -1):
                cap = c
                if x > 0:
                    cap = min(cap, h[x - 1][y])
                if y < b - 1:
                    cap = min(cap, h[x][y + 1])
                h[x][y] = rng.randint(0, cap) if (x, y) != (0, b - 1) else rng.randint(1, c)
        total = sum(map(sum, h))
        if fill[0] <= total <= fill[1]:
            return h
    raise RuntimeError("no stack found")


def cells_of(h):
    return {(x, y, z) for x, col in enumerate(h) for y, n in enumerate(col) for z in range(n)}


def empty_places(h, a, b, c, levels=None):
    """Answer checks: go through every place in the box (only the lowest `levels` layers if given)
    and count the ones without a cube."""
    cells = cells_of(h)
    return sum((x, y, z) not in cells for x in range(a) for y in range(b) for z in range(levels or c))


def hidden(h):
    """Cubes not visible at all: below another cube and with cubes in front and to the right."""
    cells = cells_of(h)
    return sum(1 for (x, y, z) in cells
               if (x, y, z + 1) in cells and (x, y - 1, z) in cells and (x + 1, y, z) in cells)


class Box:
    """The glass box with its cubes; every empty place has a blue cube that can be put in."""

    def __init__(self, h, a, b, c):
        self.h, self.a, self.b, self.c = h, a, b, c
        W, H = a + DX * b, c + DY * b
        self.sc = sc = anim.Scene(W, H, scale=min(62, 420 / W, 320 / H), margin=12)
        s = min(62, 420 / W, 320 / H)
        line = lambda p, q: anim.bar(at(*p), at(*q), 1.6 / s)                                    # noqa: E731
        sc.actor("back", [anim.poly(line((0, b, 0), (a, b, 0)), line((0, b, 0), (0, b, c)), line((0, 0, 0), (0, b, 0)), fill="#999", width=0),
                          anim.poly(*[line((x, 0, 0), (x, b, 0)) for x in range(1, a)], *[line((0, y, 0), (a, y, 0)) for y in range(1, b)],
                                    fill="#ccc", width=0)])
        for y in range(b - 1, -1, -1):
            for x in range(a):
                if h[x][y]:
                    sc.actor(f"c{x}{y}", slab({(x, y, z) for z in range(h[x][y])}))
                for z in range(h[x][y], c):
                    sc.actor(f"e{x}{y}{z}", slab({(x, y, z)}, BLUE), o=0)
        for x in range(a):
            for y in range(b):
                if h[x][y]:
                    p, q = at(x + 0.5, y + 0.5, h[x][y])
                    sc.actor(f"n{x}{y}", [anim.text(0, 0, h[x][y], 17)], x=p, y=q, o=0)
        edges = [((0, 0, 0), (a, 0, 0)), ((a, 0, 0), (a, 0, c)), ((a, 0, c), (0, 0, c)), ((0, 0, c), (0, 0, 0)), ((a, 0, 0), (a, b, 0)),
                 ((a, b, 0), (a, b, c)), ((a, 0, c), (a, b, c)), ((0, 0, c), (0, b, c)), ((0, b, c), (a, b, c))]
        sc.actor("glass", [anim.poly(*[line(p, q) for p, q in edges], fill="#777", width=0)])

    def count_columns(self):
        """A number on every column, row by row."""
        cols = [(x, y) for x in range(self.a) for y in range(self.b) if self.h[x][y]]
        ns = [self.h[x][y] for x, y in cols]
        self.sc.step("Count every column of cubes from the bottom, also the cubes you cannot see.",
                     *[[anim.move(f"n{x}{y}", o=1)] for x, y in cols], ms=400)
        self.sc.step(f"{' + '.join(map(str, ns))} = {sum(ns)} cubes are in the box." if len(ns) > 1 else f"{ns[0]} cubes are in the box.")
        return [f"n{x}{y}" for x, y in cols]

    def fill(self, levels, hide=()):
        """Fill the lowest layers. -> how many cubes each of them needs."""
        needs = []
        for z in range(levels):
            new = [f"e{x}{y}{z}" for x in range(self.a) for y in range(self.b) if self.h[x][y] <= z]
            needs.append(len(new))
            here = self.a * self.b
            name = "bottom layer" if z == 0 else "top layer" if z == self.c - 1 else "next layer"
            self.sc.step(f"The {name} has {self.a} × {self.b} = {here} places. " + (f"{len(new)} {'is' if len(new) == 1 else 'are'} empty: "
                         "put in blue cubes." if new else "It is full already."),
                         *([[anim.move(hide, o=0)]] if hide and z == 0 else []), *([[anim.move(new, o=1)]] if new else []))
        return needs
