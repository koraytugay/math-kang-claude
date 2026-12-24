"""Animated solutions for the practice website ("Animate the solution for me").

A Scene is actors (flat shapes) and steps (a caption and what moves). It is plain data made from the same
numbers as the question, so it always shows the right answer; site/animate.js plays it. The PDF ignores it.

Units and directions are the same as in Fig: problem units, y up. An actor's shapes are drawn around its own
origin; its state is x, y (where the origin is), sx, sy (1 -> -1 folds it over the line through its origin)
and o (opacity). A step has phases, played one after the other; the moves of one phase happen together.
"""
from __future__ import annotations

import math

START = {"x": 0, "y": 0, "r": 0, "sx": 1, "sy": 1, "o": 1}


def _n(v):
    return round(v, 2) + 0          # + 0: never "-0.0"


class Scene:
    def __init__(self, w: float, h: float, scale: float = 30, margin: float = 12):
        self.scale, self.margin, self.h = scale, margin, h
        self.data = {"w": _n(w * scale + 2 * margin), "h": _n(h * scale + 2 * margin), "actors": [], "steps": []}

    def _px(self, state):
        """Problem units -> pixels, y down."""
        out = dict(state)
        if "x" in out:
            out["x"] = _n(self.margin + out["x"] * self.scale)
        if "y" in out:
            out["y"] = _n(self.margin + (self.h - out["y"]) * self.scale)
        return out

    def actor(self, name: str, shapes: list, **state) -> str:
        """shapes: poly(...) / text(...) items, drawn in order. Later actors are drawn on top."""
        if any(a["id"] == name for a in self.data["actors"]):
            raise ValueError(f"two actors named {name}")
        s = self.scale
        out = []
        for sh in shapes:
            if "t" in sh:
                out.append({**sh, "x": _n(sh["x"] * s), "y": _n(-sh["y"] * s)})
            else:
                d = "".join("M" + "L".join(f"{_n(x * s):g} {_n(-y * s):g}" for x, y in p) + "Z" for p in sh["polys"])
                out.append({"d": d, "f": sh["f"], "w": sh["w"]})
        self.data["actors"].append({"id": name, "s": out, "at": self._px({**START, **state})})
        return name

    def net(self, name: str, cells: list, turns: list, x: float, y: float) -> str:
        """A cube net that folds up in 3D. cells: [{"f": fill, "p": index of the square it hangs on (None for the
        first), "d": (di, dj) from there, "a": arrow or None}], the first one stays on top. State, besides x and y
        (where the cube's middle is): fold 0..1; az, el: from where we look, in degrees (0, 90 = the flat net
        from above; 45, 35.26 = like kangaroo.cubenet.draw_cube); turn 0..len(turns): the turns [(axis, degrees)]
        of the folded cube, one after the other."""
        at = {**START, "x": x, "y": y, "fold": 0, "az": 0, "el": 90, "turn": 0}
        self.data["actors"].append({"id": name, "s": [], "at": self._px(at),
                                    "cube": {"u": _n(self.scale), "cells": cells, "turns": turns}})
        return name

    def ending(self, key) -> None:
        """What the animation ends with, when the last caption does not say it (a picture): two questions with the
        same ending are never each other's example on the practice site."""
        self.data["end"] = str(key)

    def step(self, say: str, *phases, ms: int = 0) -> None:
        """phases: lists of move(...) / turn(...) items; ms: how long one phase takes (0 = the normal speed)."""
        names = {a["id"] for a in self.data["actors"]}
        done = []
        for ph in phases:
            for m in ph:
                if not set(m["a"]) <= names:
                    raise ValueError(f"unknown actors {set(m['a']) - names}")
            done.append([{**m, "about": [self._px({"x": m["about"][0]})["x"], self._px({"y": m["about"][1]})["y"]]}
                         if "about" in m else
                         {"a": m["a"], **({"to": self._px(m["to"])} if "to" in m else
                                          {"by": [_n(m["by"][0] * self.scale), _n(-m["by"][1] * self.scale)]}),
                          **({"o": m["o"]} if "o" in m else {}),
                          **({"hop": _n(m["hop"] * self.scale)} if m.get("hop") else {})} for m in ph])
        self.data["steps"].append({"say": say, "do": done, **({"ms": ms} if ms else {})})


def poly(*polys, fill="#fff", width=1.4):
    """One or more polygons with the same fill."""
    return {"polys": polys, "f": fill, "w": width}


def rect(x, y, w, h, fill="#fff", width=1.4):
    return poly([(x, y), (x + w, y), (x + w, y + h), (x, y + h)], fill=fill, width=width)


def disc(x, y, r, n=24):
    """The points of a circle, for poly(...)."""
    return [(x + r * math.cos(2 * math.pi * i / n), y + r * math.sin(2 * math.pi * i / n)) for i in range(n)]


def bar(a, b, thick):
    """The points of a thick line from a to b, for poly(..., width=0): this way a line can have a colour."""
    d = math.dist(a, b)
    nx, ny = (a[1] - b[1]) / d * thick / 2, (b[0] - a[0]) / d * thick / 2
    return [(a[0] + nx, a[1] + ny), (a[0] - nx, a[1] - ny), (b[0] - nx, b[1] - ny), (b[0] + nx, b[1] + ny)]


def text(x, y, s, size=16, mirror=False):
    """Always stays readable, also when its actor turns or is folded over. mirror: for emoji that look the wrong way."""
    return {"t": str(s), "x": x, "y": y, "z": size, **({"m": 1} if mirror else {})}


def move(actors, by=None, o=None, hop=0, **to):
    """Move actors by (dx, dy), or set state values (x, y, sx, sy, o; f = the fill
    colour of its first shape). hop: jump this high on the way."""
    m = {"a": [actors] if isinstance(actors, str) else list(actors), "hop": hop}
    if by is None:
        return {**m, "to": {**to, **({} if o is None else {"o": o})}}
    return {**m, "by": by, **({} if o is None else {"o": o})}


def turn(actors, about, deg=180):
    """Turn the actors together, as one solid thing, around a point."""
    return {"a": list(actors), "about": about, "deg": deg}
