"""Digital clocks (seven-segment digits) and their mirror images.

A display is a tuple of 4 glyphs (hh:mm); a glyph is a frozenset of lit segments:
a top, b top right, c bottom right, d bottom, e bottom left, f top left, g middle.
`time_display(21, 51)` builds one, `mirror` gives what a mirror shows (order reversed, each glyph flipped
left to right), `upside_down` flips top to bottom. `draw` draws a display (unlit segments faint, like the
contest). `read_mirrored` reads a display back from the drawn segments, flipped geometrically: the
independent check for answers.
"""
from __future__ import annotations

from reportlab.lib import colors

from .figures import Fig

DIGITS = {0: "abcdef", 1: "bc", 2: "abged", 3: "abgcd", 4: "fgbc", 5: "afgcd", 6: "afgedc",
          7: "abc", 8: "abcdefg", 9: "abcdfg"}
GLYPH = {d: frozenset(s) for d, s in DIGITS.items()}
_LR = str.maketrans("bfce", "fbec")
_UD = str.maketrans("adbcfe", "dacbef")
# digits whose mirror image is again a digit (1 moves to the left side of its box, 2 and 5 swap)
MIRROR_FRIENDLY = (0, 1, 2, 5, 8)

CELL_X = (0.0, 1.25, 2.85, 4.1)      # left edge of each digit box; the colon sits in the middle
W, H = 5.1, 1.7
COLON_X = 2.55
FAINT = colors.Color(0.86, 0.86, 0.86)


def _flip(glyph, table):
    return frozenset("".join(sorted(glyph)).translate(table))


def time_display(h: int, m: int):
    return (GLYPH[h // 10], GLYPH[h % 10], GLYPH[m // 10], GLYPH[m % 10])


def mirror(disp):
    """What a mirror shows: the boxes in reverse order, each glyph flipped left to right."""
    return tuple(_flip(g, _LR) for g in reversed(disp))


def reverse_only(disp):
    return tuple(reversed(disp))


def flip_only(disp):
    return tuple(_flip(g, _LR) for g in disp)


def upside_down(disp):
    return tuple(_flip(g, _UD) for g in disp)


LOOSE = {**{v: k for k, v in GLYPH.items()}, frozenset("ef"): 1}   # a 1 on the left side still reads as 1


def as_text(disp):
    """The display as a person reads it (a 1 on either side is 1), '?' for a glyph that is not a digit."""
    inv = LOOSE
    s = "".join(str(inv[g]) if g in inv else "?" for g in disp)
    return s[:2] + ":" + s[2:]


def friendly(h: int, m: int) -> bool:
    """Every digit of hh:mm is still a digit in the mirror."""
    return all(int(c) in MIRROR_FRIENDLY for c in f"{h:02d}{m:02d}")


# ---------------------------------------------------------------- geometry of the segments
def _slots(x0):
    """Segment name -> its line in a digit box whose left edge is at x0 (box 0.8 wide, 1.5 tall)."""
    l, r, b, m, t = x0 + 0.1, x0 + 0.9, 0.1, 0.85, 1.6
    return {"a": ((l, t), (r, t)), "b": ((r, m), (r, t)), "c": ((r, b), (r, m)), "d": ((l, b), (r, b)),
            "e": ((l, b), (l, m)), "f": ((l, m), (l, t)), "g": ((l, m), (r, m))}


def lit_lines(disp):
    """The lit segments of a display as lines [((x1, y1), (x2, y2)), ...]."""
    return [_slots(x)[s] for x, g in zip(CELL_X, disp) for s in g]


def _same(p, q):
    return {tuple(round(c, 6) for c in pt) for pt in p} == {tuple(round(c, 6) for c in pt) for pt in q}


def read_lines(lines, loose=False):
    """Which time do these lit lines show? (h, m), or None if a box is not a digit. Strict: a 1 must be on
    the right side of its box, as a clock shows it; loose: a 1 on the left side counts too."""
    digits = []
    table = LOOSE if loose else {v: k for k, v in GLYPH.items()}
    for x in CELL_X:
        lit = frozenset(s for s, ln in _slots(x).items() if any(_same(ln, l2) for l2 in lines))
        d = table.get(lit)
        if d is None:
            return None
        digits.append(d)
    return digits[0] * 10 + digits[1], digits[2] * 10 + digits[3]


def read_mirrored(disp):
    """The real time behind a mirror image: flip the drawn lines left to right (x -> W - x) and read them."""
    flipped = [((W - a[0], a[1]), (W - b[0], b[1])) for a, b in lit_lines(disp)]
    return read_lines(flipped)


def read_plain(disp, loose=False):
    return read_lines(lit_lines(disp), loose)


# ---------------------------------------------------------------- drawing
def draw(disp, max_px: float = 84):
    f = Fig(W, H, max_px=max_px, margin=3)
    f.rect(-0.1, -0.05, W + 0.2, H + 0.05, fill=colors.white, width=0.8)
    for x, g in zip(CELL_X, disp):
        for s, (p, q) in _slots(x).items():
            if s not in g:
                f.line(p, q, width=1.0, color=FAINT)
        for s, (p, q) in _slots(x).items():
            if s in g:
                f.line(p, q, width=max_px / 30, color=colors.black)
    for y in (0.55, 1.15):
        f.circle(COLON_X, y, 0.07, fill=colors.black, width=0)
    return f.drawing()
