"""2007 Q24 - fold a square twice, cut off a corner, unfold: which design is impossible?

Original: A square of paper is folded twice so that the result is a square again.
One corner of the new square is cut out and the paper is unfolded. Which design
cannot be obtained this way? A: all four corners cut (octagon), B and C: notches
in the middle of two opposite sides, D: a diamond hole in the middle,
E: all of these designs can be obtained.  Answer: E.

Core skill: folding/cutting symmetry - after two folds the small square has
four corners: the centre of the paper, a real paper corner, and two middles of
paper edges. One cut is copied four times (mirrored over both folds), so the
design is always symmetric left-right and top-bottom.
"""
from reportlab.graphics.shapes import Polygon
from reportlab.lib import colors

from kangaroo.choices import Choices
from kangaroo import Fig, Question, anim, value_check, variant
from kangaroo.figures import GREY, column, row

META = {
    "source": "set-03/by_level/Grade_03-04/2007 Q24",
    "skill": "Fold twice, cut, unfold: one cut is mirrored over both folds (4 copies, symmetric)",
    "topics": ["spatial", "geometry"],
    "keywords": ["paper folding", "fold and cut"],
    "sticker": ("❄️", "Snowflake cutter"),   # earned when this skill is solid (website)
    "version": 6,
}

Q = 4.0                     # the folded square is [0, Q] x [0, Q]; the paper is [-Q, Q] x [-Q, Q]
# corners of the folded square: centre of the paper, paper corner, middle of right edge, middle of top edge
CORNERS = {"centre": (0, 0), "corner": (Q, Q), "side_lr": (Q, 0), "side_tb": (0, Q)}
WHAT = {"centre": "a hole in the middle", "corner": "all four corners cut off",
        "side_lr": "notches in the middle of the left and right sides",
        "side_tb": "notches in the middle of the top and bottom sides"}


def cut_shape(corner, kind, s):
    """The piece cut from the folded square at `corner` (a triangle or a square of size s)."""
    cx, cy = CORNERS[corner]
    dx = 1 if cx == 0 else -1
    dy = 1 if cy == 0 else -1
    if kind == "triangle":
        return [(cx, cy), (cx + dx * s, cy), (cx, cy + dy * s)]
    return [(cx, cy), (cx + dx * s, cy), (cx + dx * s, cy + dy * s), (cx, cy + dy * s)]


def unfold(poly):
    """All four mirror copies of a cut (the cut goes through all four layers)."""
    out = []
    for mx in (1, -1):
        for my in (1, -1):
            out.append([(mx * x, my * y) for x, y in poly])
    return _dedupe(out)


# ---------------------------------------------------------------- answer checks
# The paper is split into N x N little cells (i, j); folding twice puts cell i on top of cell
# N - 1 - i (left-right) and likewise for j, so the folded square is i, j >= N / 2.
N = 30                      # no cell centre lies on a cut line (cuts are at 1.5 from a corner)
H = N // 2


def _centre(i):
    return -Q + (i + 0.5) * 2 * Q / N


def _inside(pt, poly):
    """Ray casting: is the point inside the polygon?"""
    x, y = pt
    hit = False
    for (x1, y1), (x2, y2) in zip(poly, poly[1:] + poly[:1]):
        if (y1 > y) != (y2 > y) and x < x1 + (y - y1) * (x2 - x1) / (y2 - y1):
            hit = not hit
    return hit


def holes(polys):
    """The cells of the paper that a drawn design has cut away."""
    return frozenset((i, j) for i in range(N) for j in range(N)
                     if any(_inside((_centre(i), _centre(j)), p) for p in polys))


def _on_top(i):
    """The cell of the folded square that cell i ends up under."""
    return i if i >= H else N - 1 - i


def cut_through_layers(cut):
    """Fold, cut, unfold: every cell that lies under the cut when the paper is folded."""
    return frozenset((i, j) for i in range(N) for j in range(N)
                     if _inside((_centre(_on_top(i)), _centre(_on_top(j))), cut))


def pieces_cut_off(cells):
    """How many separate bits of paper fall out (cells joined side to side)."""
    left, n = set(cells), 0
    while left:
        n += 1
        todo = [left.pop()]
        while todo:
            i, j = todo.pop()
            for nb in ((i + 1, j), (i - 1, j), (i, j + 1), (i, j - 1)):
                if nb in left:
                    left.discard(nb)
                    todo.append(nb)
    return n


def can_make(polys):
    """A design comes from cutting one corner of the folded square if it looks the same flipped
    left-right and top-bottom, and folded up it is one piece at exactly one corner."""
    cells = holes(polys)
    if not cells or any((N - 1 - i, j) not in cells or (i, N - 1 - j) not in cells for i, j in cells):
        return False
    folded = {(i, j) for i, j in cells if i >= H and j >= H}
    corners = {(H, H), (N - 1, N - 1), (N - 1, H), (H, N - 1)}
    return pieces_cut_off(folded) == 1 and len(folded & corners) == 1


def _key(poly):
    return frozenset((round(x, 3), round(y, 3)) for x, y in poly)


def _dedupe(polys):
    seen, out = set(), []
    for p in polys:
        k = _key(p)
        if k not in seen:
            seen.add(k)
            out.append(p)
    return out


def design_key(polys):
    return frozenset(_key(p) for p in polys)


def _on_border(a, b):
    return any(a[i] == b[i] and abs(a[i]) == Q for i in (0, 1))


def design_pic(polys, scale=8.5):
    """The unfolded paper (grey) with the cut-out parts removed."""
    f = Fig(2 * Q, 2 * Q, scale=scale, margin=4)
    sh = lambda p: (p[0] + Q, p[1] + Q)
    f.rect(0, 0, 2 * Q, 2 * Q, fill=GREY, width=1.1)
    edges = {}
    for poly in polys:
        n = len(poly)
        for i in range(n):
            a, b = poly[i], poly[(i + 1) % n]
            k = frozenset((a, b))
            edges[k] = edges.get(k, 0) + 1
    for poly in polys:
        # push points on the paper border a little outwards so the white covers the border line
        pts = [(x + (0.15 if x == Q else -0.15 if x == -Q else 0),
                y + (0.15 if y == Q else -0.15 if y == -Q else 0)) for x, y in poly]
        flat = [sh(p) for p in pts]
        # white outline too, so two mirrored copies that touch show no seam between them
        f.d.add(Polygon([c for p in flat for c in f.p(*p)], fillColor=colors.white,
                        strokeColor=colors.white, strokeWidth=1.2))
    for k, cnt in edges.items():
        a, b = tuple(k)
        if cnt == 1 and not _on_border(a, b):
            f.line(sh(a), sh(b), width=1.1)
    return f.drawing()


def folded_pic(cuts, labels=False, scale=13, margin=None):
    """The folded square: folds dashed (left and bottom), paper edges solid, cut parts dark."""
    f = Fig(Q, Q, scale=scale, margin=margin if margin is not None else (14 if labels else 6))
    f.rect(0, 0, Q, Q, fill=colors.white, width=0.1)
    for poly in cuts:
        f.poly(poly, fill=colors.Color(0.35, 0.35, 0.35), width=0.6)
    f.line((Q, 0), (Q, Q), width=1.3)
    f.line((0, Q), (Q, Q), width=1.3)
    f.line((0, 0), (Q, 0), dash=True, width=1.3)
    f.line((0, 0), (0, Q), dash=True, width=1.3)
    if labels:
        for name, (x, y) in zip("ABCD", [CORNERS["side_tb"], CORNERS["corner"], CORNERS["side_lr"],
                                        CORNERS["centre"]]):
            f.text(x + (0.45 if x else -0.45), y + (0.45 if y else -0.45), name, size=10)
    return f.drawing()


def _arrowhead(f, tip, d, size=0.55):
    """Two short strokes at `tip`, for an arrow travelling in direction d = (dx, dy)."""
    dx, dy = d
    n = (dx * dx + dy * dy) ** 0.5
    dx, dy = dx / n, dy / n
    for s in (1, -1):
        f.line(tip, (tip[0] - size * (dx + s * 0.6 * dy), tip[1] - size * (dy - s * 0.6 * dx)), width=1)


def _arrow_pic(scale=8):
    f = Fig(1.6, Q, scale=scale, margin=12)
    f.line((0, 0.8 * Q), (1.6, 0.8 * Q), width=1)
    _arrowhead(f, (1.6, 0.8 * Q), (1, 0))
    return f.drawing()


def fold_strip(scale=8):
    """How the paper is folded: the square, folded left onto right, then bottom onto top."""
    a = Fig(2 * Q, 2 * Q, scale=scale, margin=12)
    a.rect(0, 0, 2 * Q, 2 * Q, fill=colors.white, width=1.1)
    a.line((Q, 0), (Q, 2 * Q), dash=True, width=1)
    a.arc(Q, 2 * Q + 0.3, Q * 0.55, 175, 5, width=1, ry=1.0)          # left half over to the right
    _arrowhead(a, (Q + Q * 0.55, 2 * Q + 0.3), (0.3, -1))
    b = Fig(Q, 2 * Q, scale=scale, margin=12)
    b.rect(0, 0, Q, 2 * Q, fill=colors.white, width=1.1)
    b.line((0, Q), (Q, Q), dash=True, width=1)
    b.arc(Q + 0.3, Q, 1.0, -85, 85, width=1, ry=Q * 0.55)             # bottom half up onto the top
    _arrowhead(b, (Q + 0.3, Q + Q * 0.55), (-1, 0.3))
    return row([a.drawing(), _arrow_pic(scale), b.drawing(), _arrow_pic(scale), folded_pic([], scale=scale, margin=12)],
               gap=2)


def folding_figure(cuts=None, labels=False):
    """The fold strip, then (bigger) the small square with its cut or its corner names."""
    if cuts is None and not labels:
        return fold_strip()
    return row([fold_strip(), _arrow_pic(), folded_pic(cuts or [], labels=labels)], gap=2)


def _paper_without(corner, kind, cut):
    """The folded square with the cut taken out of its corner (walk round it, at that corner go along the cut)."""
    cx, cy = CORNERS[corner]
    paper = []
    for p in ((0, 0), (Q, 0), (Q, Q), (0, Q)):
        if p != (cx, cy):
            paper.append(p)
            continue
        along_x, along_y = cut[1], cut[-1]
        inner = [cut[2]] if kind == "square" else []
        paper += ([along_y] + inner + [along_x]) if (cx == cy) else ([along_x] + inner + [along_y])
    return paper


LAYERS = {"a": (1, 1), "b": (-1, 1), "c": (1, -1), "d": (-1, -1)}      # where each layer ends: sx, sy


def _folded_scene(corner, kind, s, margin=12):
    """All four layers are the same drawing; unfolding a layer mirrors it (sx, sy: 1 -> -1)."""
    cut = cut_shape(corner, kind, s)
    paper = _paper_without(corner, kind, cut)
    sc = anim.Scene(2 * Q, 2 * Q, scale=32, margin=margin)
    for n in LAYERS:
        sc.actor("p" + n, [anim.poly(paper, fill="#d1d1d1")], x=Q, y=Q)
    for n in LAYERS:
        sc.actor("c" + n, [anim.poly(cut, fill="#e0564a")], x=Q, y=Q)
    return sc


LOW, LEFT = [t + n for t in "pc" for n in "cd"], [t + n for t in "pc" for n in "bd"]


def animate(corner, kind, s, end):
    """Cut the folded square, then undo the folds: the bottom half back down, the left half back to the left."""
    sc = _folded_scene(corner, kind, s)
    sc.step("This is the small folded square. The red part is cut off, through all four layers.")
    sc.step("Open the last fold: the bottom half comes down. The cut is mirrored over the fold.",
            [anim.move(LOW, sy=-1)])
    sc.step("Open the first fold: the left half goes back. Everything is mirrored once more.",
            [anim.move(LEFT, sx=-1)])
    sc.step(end, [anim.move(["c" + n for n in LAYERS], o=0)])
    return sc.data


def animate_refold(polys):
    """Fold an impossible design back up: do its red parts come from one cut through all four layers?"""
    sc = anim.Scene(2 * Q, 2 * Q, scale=32)
    red = {n: [] for n in LAYERS}
    for poly in polys:
        mx, my = sum(x for x, _ in poly) / len(poly), sum(y for _, y in poly) / len(poly)
        n = next(n for n, (sx, sy) in LAYERS.items() if sx * mx > 0 and sy * my > 0)
        sx, sy = LAYERS[n]
        red[n].append([(sx * x, sy * y) for x, y in poly])
    for n, (sx, sy) in LAYERS.items():
        sc.actor("p" + n, [anim.poly([(0, 0), (Q, 0), (Q, Q), (0, Q)], fill="#d1d1d1")], x=Q, y=Q, sx=sx, sy=sy)
    for n, (sx, sy) in LAYERS.items():
        if red[n]:
            sc.actor("c" + n, [anim.poly(*red[n], fill="#e0564a")], x=Q, y=Q, sx=sx, sy=sy)
    have = {a["id"] for a in sc.data["actors"]}
    cut = [n for n in LAYERS if red[n]]
    sc.step("Let's test a design that cannot be made. The red parts are its holes. Fold the paper up again and see where they land!")
    sc.step("The first fold: the left half goes over to the right.", [anim.move([a for a in LEFT if a in have], sx=1)])
    sc.step("The second fold: the bottom half goes up.", [anim.move([a for a in LOW if a in have], sy=1)])
    places = {design_key([q]) for ps in red.values() for q in ps}
    if len(cut) == 4:
        assert len(places) == 2
        sc.step("There is red at two corners of the small square. That needs two cuts, but we make only one. Impossible!")
    else:
        assert len(places) == 1
        sc.step(f"All the red is at one corner, but only {len(cut)} of the 4 layers {'has' if len(cut) == 1 else 'have'} a red part. "
                "One cut goes through all 4 layers. Impossible!")
    sc.ending(sorted((n, sorted(map(tuple, q))) for n in cut for q in red[n]))
    return sc.data


def animate_pieces(corner, kind, s):
    """Which red bits belong together? Open the red part with the paper, then pull the separate pieces apart."""
    sc = _folded_scene(corner, kind, s, margin=44)
    cut = cut_shape(corner, kind, s)
    mx, my = sum(x for x, _ in cut) / len(cut), sum(y for _, y in cut) / len(cut)
    groups = {}                         # layers whose red parts touch along a fold stay one piece
    for n, (sx, sy) in LAYERS.items():
        groups.setdefault((0 if corner in ("centre", "side_tb") else sx, 0 if corner in ("centre", "side_lr") else sy),
                          []).append(n)
    for i, (gx, gy) in enumerate(sorted(groups, key=lambda g: (-g[1], g[0])), 1):
        sc.actor(f"n{i}", [anim.text(0, 0, i, size=26)], x=Q + gx * (mx + 0.9), y=Q + gy * (my + 0.9), o=0)
    papers, reds = ["p" + n for n in LAYERS], ["c" + n for n in LAYERS]
    sc.step("The paper is folded, so it is four layers thick. We cut off the red corner: the red part has four layers too.")
    sc.step("How many separate red pieces fall on the table? Put the grey paper aside and watch only the red part.",
            [anim.move(papers, o=0.2)])
    sc.step("Open the last fold.", [anim.move(LOW, sy=-1)])
    sc.step("Open the first fold.", [anim.move(LEFT, sx=-1)])
    n = len(groups)
    why = {1: "All four red layers meet at the folds, so they hang together: 1 piece.",
           2: "Two red layers that meet at a fold hang together: 2 pieces.",
           4: "The red layers do not meet at any fold, so nothing holds them together: 4 pieces."}[n]
    sc.step(why, [anim.move(papers, o=0)] + [anim.move(["c" + m for m in ms], by=(0.9 * gx, 0.9 * gy))
                                             for (gx, gy), ms in groups.items()],
            [anim.move([f"n{i}" for i in range(1, n + 1)], o=1)])
    return sc.data


INTRO = ("A square piece of paper is folded in half, and in half again, so that it is a small square "
         "(see the picture: the dashed sides of the small square are the folds).")


def _possible(rng):
    corner = rng.choice(list(CORNERS))
    kind = rng.choice(["triangle", "square"])
    s = 1.5                     # one size only: smaller cuts are hard to see, and look like near-duplicates
    return (corner, kind, s), unfold(cut_shape(corner, kind, s))


def _impossible(rng):
    """Designs that one cut of the folded square cannot make, and why."""
    (corner, kind, s), full = _possible(rng)
    how = rng.choice(["one", "two_copies", "two_cuts"])
    if how == "one":
        return [rng.choice(full)], "it has only one cut part, but the cut goes through four layers"
    if how == "two_copies" and len(full) == 4:
        i = rng.randrange(4)
        keep = [full[i], full[i ^ 1]] if rng.random() < 0.5 else [full[i], full[3 - i]]
        return _dedupe(keep), "it is not the same on all four sides, so it is not mirrored over both folds"
    (c2, k2, s2), other = _possible(rng)
    while c2 == corner:
        (c2, k2, s2), other = _possible(rng)
    return _dedupe(full + other), "it needs two different cuts"


def _where(c2, corner):
    """Picking the design of a cut at corner c2 when the cut was at `corner`."""
    if {c2, corner} == {"side_lr", "side_tb"}:
        return "mix up the two folds"
    return {"centre": "think the cut was at the centre of the paper", "corner": "think the cut was at a real corner of the paper",
            "side_lr": "think the cut was at the middle of a side of the paper",
            "side_tb": "think the cut was at the middle of a side of the paper"}[c2]


def _distinct_possibles(rng, n):
    out, keys = [], set()
    while len(out) < n:
        spec, d = _possible(rng)
        k = design_key(d)
        if k not in keys:
            keys.add(k)
            out.append((spec, d))
    return out


@variant(difficulty=1, rungs=("aligned", "aligned"),
         key_idea="The cut goes through four layers, so it shows four times, mirrored over both folds: the design must match left and right, and top and bottom.")
def which_cannot(rng, harder):
    """Four designs can be made, one cannot."""
    goods = _distinct_possibles(rng, 4)
    bad, why = _impossible(rng)
    while design_key(bad) in {design_key(d) for _, d in goods}:
        bad, why = _impossible(rng)
    pics = [d for _, d in goods] + [bad]
    rng.shuffle(pics)
    k = pics.index(bad)
    text = INTRO + " One corner of the small square is cut off, and the paper is unfolded."
    after = "Which design <b>cannot</b> be made this way?"
    sol = (f"The cut goes through four layers, so it appears four times, mirrored over both folds. "
           f"Design {'ABCDE'[k]} is impossible: {why}.")
    choices = Choices([f"design {c}" for c in "ABCDE"], {i: "miss how one cut, copied four times, makes this design" for i in range(5) if i != k})
    return Question(text=text, figure=fold_strip(), after_figure=after, choices=choices, answer=k,
                    choice_figures=[design_pic(p) for p in pics], solution=sol,
                    check=lambda i: not can_make(pics[i]),
                    animation=animate_refold(bad))


@variant(difficulty=1, rungs=("easier", "easier"),
         key_idea="Find where the cut corner sits on the open paper, at the centre, a real corner or the middle of a side, then mirror it four times.")
def which_result(rng, harder):
    """The folded square with its cut is shown; which design appears when it is unfolded?"""
    corner = rng.choice(list(CORNERS))
    kind = rng.choice(["triangle", "square"])
    s = 1.5
    cut = cut_shape(corner, kind, s)
    good = unfold(cut)
    others = []
    for c2 in CORNERS:
        if c2 != corner:
            others.append(unfold(cut_shape(c2, kind, s)))
    bad, _ = _impossible(rng)
    while design_key(bad) in {design_key(o) for o in others + [good]}:
        bad, _ = _impossible(rng)
    why = [_where(c2, corner) for c2 in CORNERS if c2 != corner] + ["miss that one cut is copied four times, mirrored over both folds", ""]
    pics = others + [bad, good]
    order = list(range(5))
    rng.shuffle(order)
    pics, why = [pics[i] for i in order], [why[i] for i in order]
    k = pics.index(good)
    text = INTRO + " The dark part is cut off, then the paper is unfolded."
    after = "What does the paper look like?"
    sol = (f"The cut corner is {'the centre of the paper' if corner == 'centre' else 'a real corner of the paper' if corner == 'corner' else 'the middle of a side of the paper'} "
           f"(look where the folds are). Mirrored four times it gives {WHAT[corner]}: design {'ABCDE'[k]}.")
    return Question(text=text, figure=folding_figure([cut]), after_figure=after,
                    choices=Choices([f"design {c}" for c in "ABCDE"], {i: w for i, w in enumerate(why) if i != k}), answer=k,
                    choice_figures=[design_pic(p) for p in pics], solution=sol,
                    check=lambda i: holes(pics[i]) == cut_through_layers(cut),
                    animation=animate(corner, kind, s, f"Take the red parts away: {WHAT[corner]}."))


@variant(difficulty=2, rungs=("aligned", "aligned"),
         key_idea="One cut is copied four times and mirrored over both folds, so a possible design looks the same left and right, and top and bottom.")
def which_can(rng, harder):
    """Reverse: four designs are impossible, one can be made."""
    (spec, good), = _distinct_possibles(rng, 1)
    bads, whys, keys = [], [], {design_key(good)}
    while len(bads) < 4:
        b, why = _impossible(rng)
        if design_key(b) not in keys:
            keys.add(design_key(b))
            bads.append(b)
            whys.append(f"miss that {why}")
    order = list(range(5))
    rng.shuffle(order)
    pics, whys = [(bads + [good])[i] for i in order], [(whys + [""])[i] for i in order]
    k = pics.index(good)
    text = INTRO + " One corner of the small square is cut off, and the paper is unfolded."
    after = "Which design <b>can</b> be made this way?"
    sol = (f"A single cut appears four times, the same on the left and right and on the top and bottom. "
           f"Only design {'ABCDE'[k]} looks like that ({WHAT[spec[0]]}).")
    return Question(text=text, figure=fold_strip(), after_figure=after,
                    choices=Choices([f"design {c}" for c in "ABCDE"], {i: w for i, w in enumerate(whys) if i != k}), answer=k,
                    choice_figures=[design_pic(p) for p in pics], solution=sol,
                    check=lambda i: can_make(pics[i]),
                    animation=animate(*spec, f"One cut gives {WHAT[spec[0]]}: the same left and right, and the same top and bottom."))


@variant(difficulty=2, rungs=("easier", "easier"),
         key_idea="Look where the cut is: at a fold the layers are joined, so the copies stay together; away from the folds they fall apart.")
def count_pieces(rng, harder):
    """How many separate pieces of paper fall off when unfolded?"""
    corner = rng.choice(list(CORNERS))
    kind = rng.choice(["triangle", "square"])
    cut = cut_shape(corner, kind, 1.5)
    ans = {"centre": 1, "corner": 4, "side_lr": 2, "side_tb": 2}[corner]
    text = INTRO + " The dark part is cut off and falls on the table. It is four layers of paper."
    after = "How many separate pieces of paper are on the table?"
    sol = {1: "The cut is at the centre of the paper, where all four layers are joined: the four copies "
              "make one piece (the hole in the middle).",
           2: "The cut is at the middle of a paper side: the layers are joined in pairs along one fold, "
              "so the cut gives 2 pieces (two notches).",
           4: "The cut is at a real corner of the paper: the four layers are not joined there, so it "
              "gives 4 separate pieces (the four corners)."}[ans]
    choices = Choices(["1", "2", "4", "8", "16"], {
        i: t for i, t in enumerate(["think all four layers stay joined in one piece", "think the layers are joined in pairs",
                                    "think every layer falls off as its own piece", "count two pieces for each layer",
                                    "count four pieces for each of the four layers"]) if i != ["1", "2", "4", "8", "16"].index(str(ans))})
    return Question(text=text, figure=folding_figure([cut]), after_figure=after, choices=choices,
                    answer=choices.index(str(ans)), solution=sol,
                    check=value_check(choices, pieces_cut_off(cut_through_layers(cut))),
                    animation=animate_pieces(corner, kind, 1.5))


@variant(difficulty=3, rungs=("harder", "harder"),
         key_idea="Each corner of the small square lands in one place on the open paper: the centre, a real corner, or the middle of a side.")
def which_corner(rng, harder):
    """An unfolded design is shown; at which corner of the folded square was the cut made?"""
    corner = rng.choice(list(CORNERS))
    kind = rng.choice(["triangle", "square"])
    design = unfold(cut_shape(corner, kind, 1.5))
    names = dict(zip(["side_tb", "corner", "side_lr", "centre"], "ABCD"))
    fig = column([folding_figure(labels=True), design_pic(design, scale=9)], gap=8)
    text = (INTRO + " One corner of the small square was cut off, and after unfolding the "
            "paper looks like the bottom picture.")
    after = "Which corner was cut off?"
    choices = Choices(["corner A", "corner B", "corner C", "corner D", "it cannot be made with one cut"],
                      {i: f"mix up where corner {L} ends up on the unfolded paper" for i, L in enumerate("ABCD") if L != names[corner]}
                      | {4: "miss how one cut, copied four times, makes this design"})
    sol = (f"The design shows {WHAT[corner]}. That comes from cutting corner {names[corner]} "
           f"({'where both folds meet: the centre of the paper' if corner == 'centre' else 'the real paper corner, away from the folds' if corner == 'corner' else 'where one fold meets a paper edge'}).")
    letter_at = {"A": CORNERS["side_tb"], "B": CORNERS["corner"], "C": CORNERS["side_lr"], "D": CORNERS["centre"]}
    by_letter = {L: next(c for c, xy in CORNERS.items() if xy == pt) for L, pt in letter_at.items()}
    made_by = [L for L in "ABCD" if cut_through_layers(cut_shape(by_letter[L], kind, 1.5)) == holes(design)]

    def check(i):
        return made_by == [choices[i][-1]] if i < 4 else not made_by
    return Question(text=text, figure=fig, after_figure=after, choices=choices,
                    answer=choices.index(f"corner {names[corner]}"), solution=sol, check=check,
                    animation=animate(corner, kind, 1.5, f"Cutting corner {names[corner]} of the small square gives {WHAT[corner]}."))
