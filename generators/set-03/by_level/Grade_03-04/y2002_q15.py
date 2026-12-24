"""2002 Q15 - silhouettes of a flag in the wind: which one is impossible?

Original: From her window Karla looks at the wall of a house where she sees the
silhouette of a rectangular flag flying in the wind. At five moments she draws
the silhouette. Which of the 5 pictures cannot be right unless the flag is torn?
In picture B the flag does not cover the whole pole edge: part of the edge that
is sewn to the pole is missing.  Answer: B.

Core skill: knowing what stays the same while a shape moves. The side of the
flag fixed to the pole always shows at full length; the flag can look narrower
(it turns away) but never wider than it really is. Children look at the "messy"
outlines instead of checking these two facts.
"""
import math

from reportlab.lib import colors

from kangaroo.choices import Choices
from kangaroo import Fig, Question, anim, variant
from kangaroo.figures import GREY, LIGHT, column, row

META = {
    "source": "set-03/by_level/Grade_03-04/2002 Q15",
    "skill": "What cannot change when a flag or door moves: the fixed edge stays whole, nothing gets wider",
    "topics": ["spatial", "logic", "geometry"],
    "keywords": ["flag silhouettes", "what cannot change"],
    "sticker": ("🚩", "Flag watcher"),   # earned when this skill is solid (website)
    "version": 6,
}

NAMES = ["Karla", "Mia", "Leo", "Sara", "Tom", "Nina"]
GRIDC = colors.Color(0.78, 0.78, 0.78)

# ------------------------------------------------------------------ geometry
# A flag is w wide and h tall, sewn to the pole (x = 0) from y = 0 to y = h.
# A silhouette is a polygon; possible ones keep that pole edge and stay within reach.


def _area(pts):
    return abs(sum(x1 * y2 - x2 * y1 for (x1, y1), (x2, y2) in zip(pts, pts[1:] + pts[:1]))) / 2


def _reach(x, y, h):
    """Distance from (x, y) to the pole edge."""
    dy = 0 if 0 <= y <= h else (y if y < 0 else y - h)
    return math.hypot(x, dy)


def possible_shape(rng, w, h):
    """A random silhouette the flag can really make (half-unit corners)."""
    for _ in range(200):
        kind = rng.choice(["turned", "slant", "flap", "flap", "wave"])
        if kind == "turned":                       # flag turned away: a narrower rectangle
            c = rng.choice([x / 2 for x in range(2, 2 * w)])
            pts = [(0, 0), (0, h), (c, h), (c, 0)]
        elif kind == "slant":                      # free edge slanted (like E)
            c1, c2 = rng.sample([x / 2 for x in range(2, 2 * w + 1)], 2)
            pts = [(0, 0), (0, h), (c1, h), (c2, 0)]
        elif kind == "flap":                       # a corner lifted or drooping (like A, D)
            up = rng.choice([0.5, 1.0])
            ct = rng.choice([x / 2 for x in range(1, 2 * w - 1)])
            cf = rng.choice([x / 2 for x in range(3, 2 * w + 1)])
            ym = rng.choice([y / 2 for y in range(1, 2 * h)])
            cb = rng.choice([x / 2 for x in range(1, 2 * w - 1)])
            pts = [(0, 0), (0, h), (ct, h + up), (cf, ym), (cb, rng.choice([0, -0.5]))]
        else:                                      # wavy free edge
            xs = [rng.choice([x / 2 for x in range(3, 2 * w + 1)]) for _ in range(3)]
            pts = [(0, 0), (0, h), (xs[0], h), (xs[1], h / 2), (xs[2], 0)]
        if _ok(pts, w, h):
            return pts
    return [(0, 0), (0, h), (w - 1, h), (w - 1, 0)]


def _ok(pts, w, h):
    return (all(0 <= x <= w and _reach(x, y, h) <= w for x, y in pts)
            and _area(pts) <= w * h * 0.95 and _simple(pts))


def _simple(pts):
    """No two non-neighbouring edges cross."""
    def cross(p, q, r, s):
        def o(a, b, c):
            return (b[0] - a[0]) * (c[1] - a[1]) - (b[1] - a[1]) * (c[0] - a[0])
        return o(p, q, r) * o(p, q, s) < 0 and o(r, s, p) * o(r, s, q) < 0
    n = len(pts)
    edges = [(pts[i], pts[(i + 1) % n]) for i in range(n)]
    return not any(cross(*edges[i], *edges[j]) for i in range(n) for j in range(i + 2, n)
                   if not (i == 0 and j == n - 1))


def torn_shape(rng, w, h, where=None):
    """Part of the pole edge is bare - only possible if the flag is torn (like B)."""
    where = where or rng.choice(["bottom", "bottom", "top"])
    g = rng.choice([h / 3, h / 2]) if h >= 3 else h / 2
    g = round(g * 2) / 2
    c = rng.choice([x / 2 for x in range(2, 2 * w - 1)])
    far = rng.choice([x / 2 for x in range(2 * w - 2, 2 * w + 1)])
    if where == "bottom":     # bare at the bottom of the pole
        return [(0, g), (0, h), (far, h), (c, 0), (1, 0), (1, g)]
    return [(0, 0), (0, h - g), (1, h - g), (1, h), (far, h), (c, 0)]


def wide_shape(rng, w, h):
    """Wider than the flag itself."""
    extra = rng.choice([1, 1.5]) if w <= 3 else rng.choice([1, 1.5, 2])
    kind = rng.choice(["rect", "slant"])
    if kind == "rect":
        return [(0, 0), (0, h), (w + extra, h), (w + extra, 0)]
    return [(0, 0), (0, h), (w + extra, h), (w - 1, 0)]


def can_be_right(pts, w, h):
    """Answer check, read off the drawn outline: the pole edge (x = 0, from 0 to h) is covered
    all the way, and no point is further than w from the pole."""
    on_pole = sorted((min(a[1], b[1]), max(a[1], b[1])) for a, b in zip(pts, pts[1:] + pts[:1])
                     if a[0] == 0 and b[0] == 0)
    reach = 0
    for lo, hi in on_pole:
        if lo > reach:
            break
        reach = max(reach, hi)
    return reach >= h and min(y for x, y in pts if x == 0) <= 0 and max(x for x, _ in pts) <= w


# ------------------------------------------------------------------ drawing
def _scale(w):
    """Points per unit: as big as fits in one answer column (all five share it, so sizes compare)."""
    return min(12.0, 64 / (w + 2.2))


def _caption(drawing, label, size=10):
    lab = Fig(10, 1, scale=10, margin=0)
    lab.text(5, 0.5, label, size=size)
    return column([drawing, lab.drawing()], gap=2)


def flag_pic(pts, w, h, grid=False):
    """Pole plus grey silhouette, in a frame that is the same for every picture."""
    W, top, bot = w + 2.2, h + 1.6, -1.6
    scale = _scale(w)
    f = Fig(W, top - bot, scale=scale, margin=4)
    sh = lambda x, y: (x + 0.2, y - bot)
    if grid:
        for gx in range(0, int(W) + 1):
            f.line(sh(gx, bot + 0.6), sh(gx, top - 0.4), width=0.4, color=GRIDC)
        for gy in range(int(bot + 1), int(top)):
            f.line(sh(0, gy), sh(W - 0.4, gy), width=0.4, color=GRIDC)
    f.poly([sh(x, y) for x, y in pts], fill=GREY, width=0.9)
    f.line(sh(0, bot + 0.3), sh(0, top - 0.2), width=3.2)
    return f.drawing()


def flat_flag(w, h, label):
    f = Fig(w + 2.2, h + 1.0, scale=_scale(w), margin=4)
    for gx in range(0, w + 2):
        f.line((gx + 0.2, 0.5), (gx + 0.2, h + 0.9), width=0.4, color=GRIDC)
    for gy in range(1, h + 1):
        f.line((0.2, gy), (w + 1.6, gy), width=0.4, color=GRIDC)
    f.rect(0.2, 0.5, w, h, fill=GREY, width=0.9)
    f.line((0.2, 0.2), (0.2, h + 1.0), width=3.2)
    return _caption(f.drawing(), label)


def _size(rng, harder):
    return rng.choice([(4, 3), (5, 3), (4, 2)] if harder else [(3, 2), (4, 2), (4, 3)])


def _intro(name):
    return (f"A rectangular flag flies on a pole in front of a wall, and the sun throws its shadow "
            f"onto the wall. The wind turns and folds the flag, but the side sewn to the pole always "
            f"stays on the pole. {name} draws the shadow at five different moments.")


# ---------------------------------------------------------------- the animation (practice website)
def _bare(pts, h):
    """The part of the pole edge that a drawing leaves bare: (from, to) or None."""
    on = [sorted((a[1], b[1])) for a, b in zip(pts, pts[1:] + pts[:1]) if a[0] == 0 and b[0] == 0]
    lo, hi = min(a for a, _ in on), max(b for _, b in on)
    return (0, lo) if lo > 0 else (hi, h) if hi < h else None


def animate_flag(w, h, shapes, end, only_bad=False):
    """Turn the flag to see what can change, then test drawings: is the pole side whole, is nothing too wide?"""
    far = max([w] + [x for p in shapes for x, _ in p])
    low = -0.8
    sc = anim.Scene(far + 0.8, h + 2.2, scale=min(44, 380 / (far + 0.8)), margin=14)
    o = {"x": 0.3, "y": -low}
    dash = lambda a, b, n: [anim.bar((a[0] + (b[0] - a[0]) * k / n, a[1] + (b[1] - a[1]) * k / n),                     # noqa: E731
                                     (a[0] + (b[0] - a[0]) * (k + 0.55) / n, a[1] + (b[1] - a[1]) * (k + 0.55) / n), 0.06) for k in range(n)]
    grid = [anim.bar((k, 0), (k, h), 0.02) for k in range(1, w)] + [anim.bar((0, k), (w, k), 0.02) for k in range(1, h)]
    sc.actor("flag", [anim.rect(0, 0, w, h, fill="#ffd9a0"), anim.poly(*grid, fill="#b98d4a", width=0)], **o)
    for i, pts in enumerate(shapes):
        sc.actor(f"s{i}", [anim.poly(pts, fill="#c9c9c9")], **o, o=0)
    sc.actor("frame", [anim.poly(*dash((0, 0), (w, 0), 4 * w), *dash((0, h), (w, h), 4 * w), *dash((w, 0), (w, h), 4 * h), fill="#2f6fd0", width=0)],
             **o, o=0)
    sc.actor("pole", [anim.poly(anim.bar((0, low + 0.1), (0, h + 1.2), 0.18), fill="#444", width=0)], **o)
    sc.step("This is the flag, spread out flat. Its left side is sewn to the pole.")
    sc.step("The wind turns it: it looks narrower. But the side at the pole stays as long as before!", [anim.move("flag", sx=0.45)])
    sc.step("Flat again: this is the widest it can ever look (blue line).", [anim.move("flag", sx=1)], [anim.move("frame", o=1)])
    for i, pts in enumerate(shapes):
        bare, wide = _bare(pts, h), max(x for x, _ in pts) > w
        hide = ["flag"] if i == 0 else [f"s{i - 1}"] + ([f"m{i - 1}"] if any(a["id"] == f"m{i - 1}" for a in sc.data["actors"]) else [])
        show = [f"s{i}"]
        if bare:
            sc.actor(f"m{i}", [anim.poly(anim.bar((0, bare[0]), (0, bare[1]), 0.3), fill="#e0402f", width=0)], **o, o=0)
        elif wide:
            x = max(x for x, _ in pts)
            sc.actor(f"m{i}", [anim.poly(anim.bar((w, h + 0.45), (x, h + 0.45), 0.2), fill="#e0402f", width=0)], **o, o=0)
        mark = [[anim.move(f"m{i}", o=1), anim.move(f"s{i}", f="#f3b0a8")]] if bare or wide else [[anim.move(f"s{i}", f="#b5e0a8")]]
        who = "Now a drawing that is wrong" if only_bad else "Test the first drawing" if i == 0 else "The next drawing"
        why = ("part of the pole is bare (red). A piece of the flag is missing!" if bare else "it is wider than the flat flag (red). Impossible!"
               if wide else "the pole side is whole, and it is not too wide. It can be right.")
        sc.step(f"{who}: {why}", [anim.move(hide, o=0), anim.move(show, o=1)], *mark)
    if end:
        sc.step(end)
    sc.ending(shapes)
    return sc.data


def animate_door(w, h, bad, why):
    """The door opens: it looks narrower, never taller, shorter or wider."""
    far, up = max([w] + [x for x, _ in bad]), max([h] + [y for _, y in bad])
    sc = anim.Scene(far + 0.6, up + 0.4, scale=min(44, 300 / (up + 0.4)), margin=14)
    o = {"x": 0.3, "y": 0.2}
    grid = [anim.bar((k, 0), (k, h), 0.02) for k in range(1, w)] + [anim.bar((0, k), (w, k), 0.02) for k in range(1, h)]
    sc.actor("door", [anim.rect(0, 0, w, h, fill="#ffd9a0"), anim.poly(*grid, fill="#b98d4a", width=0)], **o)
    sc.actor("bad", [anim.poly(bad, fill="#f3b0a8")], **o, o=0)
    t = 0.09
    sc.actor("frame", [anim.poly(anim.bar((0, 0), (w, 0), t), anim.bar((w, 0), (w, h), t), anim.bar((w, h), (0, h), t), anim.bar((0, h), (0, 0), t),
                                 fill="#2f6fd0", width=0)], **o, o=0)
    sc.actor("hinge", [anim.poly(anim.bar((0, 0), (0, h), 0.16), fill="#444", width=0)], **o)
    sc.step(f"The closed door is {w} squares wide and {h} squares tall. The hinges are on the left.")
    sc.step("It opens: it looks narrower and narrower. But it always stays just as tall!", [anim.move("door", sx=0.6)], [anim.move("door", sx=0.2)])
    sc.step("Closed again: it can never look wider than this (blue frame).", [anim.move("door", sx=1)], [anim.move("frame", o=1)])
    sc.step(f"Now a drawing that is wrong: {why}.", [anim.move("door", o=0), anim.move("bad", o=1)])
    sc.ending(bad)
    return sc.data


# ------------------------------------------------------------------ variants
@variant(difficulty=1,
         key_idea="Check what can never change: the side sewn to the pole always shows at its full length.")
def torn_flag(rng, harder):
    """The original: four real silhouettes and one where the pole edge is not all there."""
    w, h = _size(rng, harder)
    name = rng.choice(NAMES)
    pics = [possible_shape(rng, w, h) for _ in range(4)]
    bad = torn_shape(rng, w, h)
    k = rng.randint(0, 4)
    pics.insert(k, bad)
    figs = [flag_pic(p, w, h) for p in pics]
    text = _intro(name)
    after = "Which picture <b>cannot</b> be right unless the flag is torn?"
    sol = (f"The side sewn to the pole always shows at its full length. In picture {'ABCDE'[k]} part "
           f"of the pole is bare, so a piece of the flag is missing.")
    scene = animate_flag(w, h, [bad], None, only_bad=True)
    return Question(animation=scene, text=text, after_figure=after, choices=Choices([f"picture {c}" for c in "ABCDE"], {i: "think a turned or folded flag cannot look like this" for i in range(5) if i != k}),
                    answer=k, choice_figures=figs, solution=sol,
                    check=lambda i: not can_be_right(pics[i], w, h))


@variant(difficulty=1,
         key_idea="An opening door looks narrower, but its height never changes and it never looks wider than it is.")
def door(rng, harder):
    """A hinged door seen from the front: same height, never wider."""
    w, h = rng.choice([(3, 4), (2, 4), (3, 5)] if not harder else [(4, 5), (3, 5), (4, 6)])
    name = rng.choice(NAMES)
    widths = rng.sample([x / 2 for x in range(1, 2 * w + 1)], 4)
    pics = [[(0, 0), (0, h), (c, h), (c, 0)] for c in widths]
    kind = rng.choice(["wide", "short", "tall"])
    if kind == "wide":
        bad = [(0, 0), (0, h), (w + 1, h), (w + 1, 0)]
        why = "it is wider than the door itself"
    elif kind == "short":
        bad = [(0, 0), (0, h - 1), (w - 0.5, h - 1), (w - 0.5, 0)]
        why = "it is shorter than the door, but turning never changes the height"
    else:
        bad = [(0, 0), (0, h + 1), (w - 1, h + 1), (w - 1, 0)]
        why = "it is taller than the door, but turning never changes the height"
    k = rng.randint(0, 4)
    pics.insert(k, bad)

    def pic(pts):
        f = Fig(w + 1.6, h + 2.0, scale=min(12.0, 74 / (h + 2.0)), margin=4)
        for gx in range(0, w + 2):
            f.line((gx + 0.3, 0.3), (gx + 0.3, h + 1.8), width=0.4, color=GRIDC)
        for gy in range(1, h + 2):
            f.line((0.3, gy + 0.3), (w + 1.5, gy + 0.3), width=0.4, color=GRIDC)
        f.poly([(x + 0.3, y + 0.3) for x, y in pts], fill=LIGHT, width=1.0)
        f.line((0.3, 0.3), (0.3, max(y for _, y in pts) + 0.3), width=2.6)   # hinge side
        return f.drawing()

    text = (f"A cupboard door is {w} squares wide and {h} squares tall. Its hinges are on the left "
            f"side (thick line). {name} looks at it straight from the front while it slowly opens, "
            f"and draws what the door looks like at five moments.")
    after = "Which picture <b>cannot</b> be right?"
    sol = (f"When a door opens it looks narrower, but it keeps the same height and is never wider "
           f"than {w} squares. Picture {'ABCDE'[k]} is wrong: {why}.")
    door_ok = lambda pts: (max(x for x, _ in pts) <= w and min(y for _, y in pts) == 0
                           and max(y for _, y in pts) == h)
    opening = {i: "think an opening door cannot look like this" for i in range(5) if i != k}
    scene = animate_door(w, h, bad, why)
    return Question(animation=scene, text=text, after_figure=after, choices=Choices([f"picture {c}" for c in "ABCDE"], opening),
                    answer=k, choice_figures=[pic(p) for p in pics], solution=sol,
                    check=lambda i: not door_ok(pics[i]))


@variant(difficulty=2,
         key_idea="A turning flag can only look narrower, never wider: count the squares out from the pole.")
def too_wide(rng, harder):
    """The flat flag is shown on squares; one shadow is wider than the flag."""
    w, h = _size(rng, harder)
    name = rng.choice(NAMES)
    pics = [possible_shape(rng, w, h) for _ in range(4)]
    k = rng.randint(0, 4)
    pics.insert(k, wide_shape(rng, w, h))
    text = (_intro(name) + f"\n\nSpread out flat, the flag is {w} squares wide and {h} squares tall "
            f"(see the picture).")
    after = "Which shadow <b>cannot</b> be right?"
    sol = (f"Turning or folding can only make the flag look narrower. Picture {'ABCDE'[k]} reaches more "
           f"than {w} squares away from the pole, which is wider than the flag.")
    scene = animate_flag(w, h, [pics[k]], None, only_bad=True)
    return Question(animation=scene, text=text, figure=flat_flag(w, h, "the flag, flat"), after_figure=after,
                    choices=Choices([f"picture {c}" for c in "ABCDE"], {i: "think a turned or folded flag cannot look like this" for i in range(5) if i != k}), answer=k,
                    choice_figures=[flag_pic(p, w, h, grid=True) for p in pics], solution=sol,
                    check=lambda i: not can_be_right(pics[i], w, h))


def _mixed(rng, w, h, n_bad):
    """5 (shape, is_wrong) pairs: n_bad wrong ones (torn or too wide), the rest possible."""
    bads = [torn_shape(rng, w, h) if rng.random() < 0.5 else wide_shape(rng, w, h)
            for _ in range(n_bad)]
    items = [(p, False) for p in (possible_shape(rng, w, h) for _ in range(5 - n_bad))]
    items += [(b, True) for b in bads]
    rng.shuffle(items)
    return items


@variant(difficulty=2,
         key_idea="Test every drawing with the same two checks: is the pole side covered all the way, and is it no wider than the flag?")
def count_possible(rng, harder):
    """How many of the five shadows could be right?"""
    w, h = _size(rng, harder)
    name = rng.choice(NAMES)
    n_bad = rng.randint(1, 4)
    items = _mixed(rng, w, h, n_bad)
    ans = 5 - n_bad
    text = (_intro(name) + f"\n\nFlat, the flag is {w} squares wide and {h} squares tall (see the picture). "
            f"Some of the drawings are wrong.")
    after = "How many of the five drawings can be right?"
    wrong = ["ABCDE"[i] for i, (_, bad) in enumerate(items) if bad]
    sol = (f"A drawing is wrong if part of the pole edge is bare or if it reaches more than {w} squares "
           f"from the pole. Wrong: {', '.join(wrong)}. So {ans} can be right.")
    figs = [_caption(flag_pic(p, w, h, grid=True), "ABCDE"[i], size=11) for i, (p, _) in enumerate(items)]
    fig = column([flat_flag(w, h, "the flag, flat"), row(figs, gap=10)], gap=6)
    start = rng.choice([s for s in (0, 1) if s <= ans <= s + 4])   # five of 0..5, never more than 5
    def miss(d):
        if d > 0:
            return "count a wrong drawing as right" if d == 1 else f"count {d} wrong drawings as right"
        return "think a drawing that can happen is wrong" if d == -1 else f"think {-d} drawings that can happen are wrong"
    choices = Choices([str(v) for v in range(start, start + 5)], {v - start: miss(v - ans) for v in range(start, start + 5) if v != ans})
    ai = ans - start
    scene = animate_flag(w, h, [p for p, _ in items], f"So {ans} of the 5 drawings can be right.")
    return Question(animation=scene, text=text, figure=fig, after_figure=after, choices=choices, answer=ai, solution=sol,
                    check=lambda i: int(choices[i]) == sum(can_be_right(p, w, h) for p, _ in items))


@variant(difficulty=3,
         key_idea="Use two checks on every drawing: the pole side must be covered all the way, and nothing may reach further than the flag is wide.")
def only_one_right(rng, harder):
    """Reverse: four drawings are impossible (torn or too wide); which one can be right?"""
    w, h = _size(rng, harder)
    name = rng.choice(NAMES)
    items = _mixed(rng, w, h, 4)
    k = next(i for i, (_, bad) in enumerate(items) if not bad)
    text = (_intro(name) + f"\n\nFlat, the flag is {w} squares wide and {h} squares tall (see the picture). "
            f"Four of the drawings are wrong.")
    after = "Which drawing can be right?"
    sol = (f"Check two things: the pole edge must be covered all the way, and nothing may reach more "
           f"than {w} squares from the pole. Only picture {'ABCDE'[k]} passes both checks.")
    scene = animate_flag(w, h, [p for p, _ in items], "Only the green drawing passed both tests.")
    return Question(animation=scene, text=text, figure=flat_flag(w, h, "the flag, flat"), after_figure=after,
                    choices=Choices([f"picture {c}" for c in "ABCDE"],
                                    {i: f"miss that it is wider than the flag" if max(x for x, _ in p) > w
                                     else "miss that part of the pole is bare" for i, (p, _) in enumerate(items) if i != k}),
                    answer=k, choice_figures=[flag_pic(p, w, h, grid=True) for p, _ in items], solution=sol,
                    check=lambda i: can_be_right(items[i][0], w, h))
