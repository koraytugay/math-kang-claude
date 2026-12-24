"""Cube nets: fold a net into a cube, draw the net and views of the cube, and check a view.

A net is a dict {(i, j): face} of 6 unit squares (i to the right, j up). A face is (colour, arrow):
colour a key of COLOURS, arrow None or a direction on the paper: (1, 0) right, (0, 1) up, (-1, 0), (0, -1).
The printed side of the net is the outside of the cube.

A cube is a dict {outward normal: (colour, arrow)}, normals and arrows as 3D integer vectors, for the cube
folded down under the first square of the net, which stays its top (x right, y away from the viewer, z up):
so every face seen from outside looks like its square in the drawing. A view is the three faces
seen in a drawing: {(0, 0, 1): top, (-1, 0, 0): left, (0, -1, 0): right}, each (colour, arrow 3D or None).

`fold` builds the cube by tracking each square's frame while it folds up; `possible` re-checks a view
independently by rolling a die along the underside of the net (the face of the die that touches each
square takes its picture) and trying all 24 ways to turn the die.
"""
from __future__ import annotations

from itertools import permutations, product

from reportlab.lib import colors

from .figures import Fig

COLOURS = {
    "yellow": colors.Color(0.97, 0.85, 0.55),
    "green": colors.Color(0.55, 0.76, 0.53),
    "blue": colors.Color(0.55, 0.70, 0.88),
    "red": colors.Color(0.94, 0.55, 0.52),
    "white": colors.white,
    "grey": colors.Color(0.70, 0.70, 0.70),
}
ARROW = colors.Color(0.15, 0.15, 0.15)
TOP, LEFT, RIGHT = (0, 0, 1), (-1, 0, 0), (0, -1, 0)
VISIBLE = (TOP, LEFT, RIGHT)
DIRS = ((1, 0), (0, 1), (-1, 0), (0, -1))


def _neg(v):
    return tuple(-a for a in v)


def _add(*vs):
    return tuple(sum(c) for c in zip(*vs))


def _mul(k, v):
    return tuple(k * a for a in v)


def _cross(a, b):
    return (a[1] * b[2] - a[2] * b[1], a[2] * b[0] - a[0] * b[2], a[0] * b[1] - a[1] * b[0])


# ---------------------------------------------------------------- nets
def frames(cells):
    """{cell: (normal, right, up)} of every square once folded (3D unit vectors), or None if the cells
    do not fold into a cube (two squares on one face)."""
    cells = list(cells)
    out = {cells[0]: ((0, 0, 1), (1, 0, 0), (0, 1, 0))}   # printed side up = outside
    todo = [cells[0]]
    while todo:
        c = todo.pop()
        n, r, u = out[c]
        for (di, dj), (nn, nr, nu) in (((1, 0), (r, _neg(n), u)), ((-1, 0), (_neg(r), n, u)),
                                       ((0, 1), (u, r, _neg(n))), ((0, -1), (_neg(u), r, n))):
            d = (c[0] + di, c[1] + dj)
            if d in cells and d not in out:
                out[d] = (nn, nr, nu)
                todo.append(d)
    if len(out) != 6 or len({f[0] for f in out.values()}) != 6:
        return None
    return out


def _normalise(cells):
    i0 = min(c[0] for c in cells)
    j0 = min(c[1] for c in cells)
    return tuple(sorted((i - i0, j - j0) for i, j in cells))


def all_nets():
    """Every net of a cube (the 11 shapes in every turn and flip), as sorted cell tuples."""
    shapes = {((0, 0),)}
    for _ in range(5):
        shapes = {_normalise(s + (n,)) for s in shapes for c in s
                  for n in ((c[0] + 1, c[1]), (c[0] - 1, c[1]), (c[0], c[1] + 1), (c[0], c[1] - 1))
                  if n not in s}
    return sorted(s for s in shapes if frames(s))


NETS = all_nets()
# the "1-4-1" nets: a row of four with one square above and one below (like the contest net)
ROW_NETS = [s for s in NETS if any(sum(c[1] == j for c in s) == 4 for j in range(3))
            and max(c[1] for c in s) == 2]


def fold(net):
    """The cube {normal: (colour, arrow 3D or None)} of a net {cell: (colour, arrow 2D or None)}."""
    fr = frames(net)
    if fr is None:
        raise ValueError("not a cube net")
    cube = {}
    for c, (col, arr) in net.items():
        n, r, u = fr[c]
        cube[n] = (col, None if arr is None else _add(_mul(arr[0], r), _mul(arr[1], u)))
    return cube


def opposite_cells(net):
    """{cell: the cell that ends up opposite it}."""
    fr = frames(net)
    by_n = {fr[c][0]: c for c in net}
    return {c: by_n[_neg(fr[c][0])] for c in net}


# ---------------------------------------------------------------- turning the cube
def _rotations():
    out = []
    for p in permutations(range(3)):
        for s in product((1, -1), repeat=3):
            m = [[0] * 3 for _ in range(3)]
            for i in range(3):
                m[i][p[i]] = s[i]
            det = (m[0][0] * (m[1][1] * m[2][2] - m[1][2] * m[2][1])
                   - m[0][1] * (m[1][0] * m[2][2] - m[1][2] * m[2][0])
                   + m[0][2] * (m[1][0] * m[2][1] - m[1][1] * m[2][0]))
            if det == 1:
                out.append(tuple(tuple(r) for r in m))
    return out


ROTATIONS = _rotations()     # the 24 ways to turn a cube


def apply(m, v):
    return tuple(sum(m[i][k] * v[k] for k in range(3)) for i in range(3))


def view(cube, m):
    """What you see of the cube turned by rotation m: {visible normal: (colour, arrow)}."""
    turned = {apply(m, n): (col, None if a is None else apply(m, a)) for n, (col, a) in cube.items()}
    return {v: turned[v] for v in VISIBLE}


def mirror(v):
    """The mirror image of a view (left and right faces swapped): a cube that cannot be turned into it."""
    def s(x):
        return (x[1], x[0], x[2])     # swaps the left (-x) and right (-y) faces, keeps the top
    return {s(n): (col, None if a is None else s(a)) for n, (col, a) in v.items()}


def turn_arrow(v, face, quarter):
    """The view with the arrow on one face turned by `quarter` quarter-turns (around its normal)."""
    col, a = v[face]
    for _ in range(quarter % 4):
        a = _cross(face, a)
    return {**v, face: (col, a)}


def key(v):
    return tuple(v[n] for n in VISIBLE)


# ---------------------------------------------------------------- independent check: roll a die
_ROLL = {(1, 0): ((0, 0, -1), (0, 1, 0), (1, 0, 0)),    # the die hangs under the net: rolling right
         (-1, 0): ((0, 0, 1), (0, 1, 0), (-1, 0, 0)),    # turns its right face (x) up (z)
         (0, 1): ((1, 0, 0), (0, 0, -1), (0, 1, 0)),
         (0, -1): ((1, 0, 0), (0, 0, 1), (0, -1, 0))}


def _matmul(a, b):
    return tuple(tuple(sum(a[i][k] * b[k][j] for k in range(3)) for j in range(3)) for i in range(3))


def _transpose(m):
    return tuple(tuple(m[j][i] for j in range(3)) for i in range(3))


def rolled(net):
    """The die you get by rolling a die along the underside of the net, from its first square: each square's
    picture sticks to the face of the die touching it. {die face normal: (colour, arrow)} in the die's own frame."""
    cells = list(net)
    start = cells[0]
    pose = {start: ((1, 0, 0), (0, 1, 0), (0, 0, 1))}    # die frame -> world
    todo = [start]
    while todo:
        c = todo.pop()
        for d, m in _ROLL.items():
            nxt = (c[0] + d[0], c[1] + d[1])
            if nxt in net and nxt not in pose:
                pose[nxt] = _matmul(m, pose[c])
                todo.append(nxt)
    die = {}
    for c, (col, arr) in net.items():
        back = _transpose(pose[c])                       # world -> die frame
        face = apply(back, (0, 0, 1))
        if face in die:
            raise ValueError("not a cube net")
        die[face] = (col, None if arr is None else apply(back, (arr[0], arr[1], 0)))
    return die


def possible(net, v) -> bool:
    """Can the cube folded from `net` be turned so that it looks exactly like view `v`?"""
    die = rolled(net)
    for m in ROTATIONS:
        if all(die[apply(_transpose(m), n)][0] == col and
               (die[apply(_transpose(m), n)][1] is None if a is None
                else die[apply(_transpose(m), n)][1] == apply(_transpose(m), a))
               for n, (col, a) in v.items()):
            return True
    return False


# ---------------------------------------------------------------- animation (kangaroo/anim.py Scene.net)
def axis_angle(m):
    """A turn (matrix from ROTATIONS) as (unit axis, degrees)."""
    tr = m[0][0] + m[1][1] + m[2][2]
    if tr == 3:
        return (0, 0, 1), 0
    if tr == -1:                                          # half a turn: the axis is a column of m + 1
        cols = [tuple(m[i][k] + (i == k) for i in range(3)) for k in range(3)]
        v = max(cols, key=lambda c: sum(a * a for a in c))
    else:
        v = (m[2][1] - m[1][2], m[0][2] - m[2][0], m[1][0] - m[0][1])
    size = sum(a * a for a in v) ** 0.5
    return tuple(round(a / size, 5) for a in v), {-1: 180, 0: 120, 1: 90}[tr]


def _tree(net, root):
    """[(cell, index of the square it hangs on, direction)], the root first."""
    out, seen = [(root, None, None)], {root}
    for k, (c, _, _) in enumerate(out):                   # grows while we go through it
        for d in DIRS:
            nxt = (c[0] + d[0], c[1] + d[1])
            if nxt in net and nxt not in seen:
                seen.add(nxt)
                out.append((nxt, k, d))
    return out


def animated(scene, net, root=None, views=(), name="net"):
    """Put the net into an anim.Scene, `root` staying on top (default: the square in the middle), with one turn for
    every rotation in `views` (rotations of the cube from fold(net), as for view()). Returns the actor's name."""
    cells = list(net)
    far = lambda r: max(depth(_tree(net, r)))             # noqa: E731

    def depth(tree):
        ds = []
        for _, p, _ in tree:
            ds.append(0 if p is None else ds[p] + 1)
        return ds
    root = root or min(cells, key=far)
    # the cube folded under `root` is the cube from fold(net), turned by q
    a, b = frames(cells)[root], ((0, 0, 1), (1, 0, 0), (0, 1, 0))
    q = tuple(tuple(sum(b[k][i] * a[k][j] for k in range(3)) for j in range(3)) for i in range(3))
    turns, now = [], ((1, 0, 0), (0, 1, 0), (0, 0, 1))
    for m in views:
        want = _matmul(m, _transpose(q))
        turns.append(axis_angle(_matmul(want, _transpose(now))))
        now = want
    faces = [{"f": "#" + COLOURS[net[c][0]].hexval()[2:], "p": p, "d": d, "a": net[c][1]} for c, p, d in _tree(net, root)]
    w, h = max(c[0] for c in net) + 1, max(c[1] for c in net) + 1
    W, H = scene.data["w"] / scene.scale, scene.data["h"] / scene.scale
    pad = scene.margin / scene.scale
    return scene.net(name, faces, turns, (W - w) / 2 - pad + root[0] + 0.5, (H - h) / 2 - pad + root[1] + 0.5)


# ---------------------------------------------------------------- drawing
def _arrow_pts(c, a, w, s=1.0):
    """A filled arrow on a face: centre c, pointing along a, w across (all 3D), as 3D points."""
    def at(k, l):
        return _add(c, _mul(k * s, a), _mul(l * s, w))
    return [at(-0.32, -0.07), at(0.08, -0.07), at(0.08, -0.19), at(0.34, 0), at(0.08, 0.19),
            at(0.08, 0.07), at(-0.32, 0.07)]


def draw_net(net, max_px: float = 130, labels=None):
    """The net, squares filled with their colours and arrows; labels {cell: text} in the squares."""
    w = max(c[0] for c in net) + 1
    h = max(c[1] for c in net) + 1
    f = Fig(w, h, max_px=max_px, margin=6)
    for (i, j), (col, arr) in net.items():
        f.rect(i, j, 1, 1, fill=COLOURS[col], width=0.8)
        if arr is not None:
            c = (i + 0.5, j + 0.5, 0)
            pts = _arrow_pts(c, (arr[0], arr[1], 0), (-arr[1], arr[0], 0))
            f.poly([(p[0], p[1]) for p in pts], fill=ARROW, width=0.3)
        if labels and (i, j) in labels:
            f.text(i + 0.5, j + 0.5, labels[(i, j)], size=13)
    return f.drawing()


def _iso(p):
    x, y, z = p
    return ((x - y) * 0.866 + 0.866, (x + y) * 0.5 + z)


def draw_cube(v, max_px: float = 62):
    """A cube seen from above, front corner pointing at you: top, left and right faces of view `v`."""
    f = Fig(1.732, 2.0, max_px=max_px, margin=5)
    corners = {TOP: [(0, 0, 1), (1, 0, 1), (1, 1, 1), (0, 1, 1)],
               LEFT: [(0, 0, 0), (0, 1, 0), (0, 1, 1), (0, 0, 1)],
               RIGHT: [(0, 0, 0), (1, 0, 0), (1, 0, 1), (0, 0, 1)]}
    centre = {TOP: (0.5, 0.5, 1), LEFT: (0, 0.5, 0.5), RIGHT: (0.5, 0, 0.5)}
    for n in VISIBLE:
        col, a = v[n]
        f.poly([_iso(p) for p in corners[n]], fill=COLOURS[col], width=0.8)
        if a is not None:
            f.poly([_iso(p) for p in _arrow_pts(centre[n], a, _cross(n, a))], fill=ARROW, width=0.3)
    return f.drawing()
