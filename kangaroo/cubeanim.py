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
