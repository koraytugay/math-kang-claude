"""2022 Q15 (Canada, Grade 5-6) - a design on transparent paper, folded twice.

Original: The picture shows a piece of transparent paper with a design drawn on it. The paper is then folded twice, as
shown. [A square sheet; triangles, a small square and hatched parts in the top right and in the bottom left quarter.
The top half is folded down along the horizontal line, then the left half is folded over to the right.]
What would be seen on the folded paper?  [five pictures of the bottom right quarter]
Answer (answer key): A.

Core skill: folding turns a part over like a mirror: what was close to the fold line stays close to it. Do one fold and
one part at a time, and put all parts on top of each other (the paper is transparent). Traps: sliding the part over
without turning it, turning only one of the parts, forgetting a part.

The generated designs use shaded squares and half squares instead of hatching. `check` looks through the folded paper:
for each small spot it finds the places of the open sheet that lie there and sees if one of them is shaded.

Grade 5-6 question for grade 4 kids: no step is harder than the original (parent, 2026-12-12).
"""
from reportlab.lib import colors

from kangaroo import Fig, Question, anim, variant
from kangaroo.choices import Choices

META = {
    "source": "set-03/by_level/Grade_05-06/2022 Q15",
    "skill": "Folding is like a mirror at the fold line: fold one part at a time, and what is close to the line stays close",
    "topics": ["spatial", "symmetry", "geometry"],
    "keywords": ["see-through paper", "folding twice", "mirror at the fold"],
    "sticker": ("📄", "See-through folder"),   # earned when this skill is solid (website)
    "rungs": ("easier", "easier", "aligned", "aligned"),
    "version": 2,
}

ORANGE = colors.Color(0.97, 0.7, 0.36)
PAPER = colors.Color(0.98, 0.98, 0.98)
LINE = colors.Color(0.75, 0.75, 0.75)
FOLD = colors.Color(0.8, 0.1, 0.1)
# a mark: (x, y, kind); kind "full" or the corner of the right angle of a half square
SQUARE = {"bl": (0, 0), "br": (1, 0), "tr": (1, 1), "tl": (0, 1)}
SPOTS = [(0.5, 0.2), (0.8, 0.5), (0.5, 0.8), (0.2, 0.5)]       # one spot in each quarter of a cell


# ---------------------------------------------------------------- marks
def corners(kind):
    if kind == "full":
        return list(SQUARE.values())
    ring = ["bl", "br", "tr", "tl"]
    i = ring.index(kind)
    return [SQUARE[ring[i - 1]], SQUARE[kind], SQUARE[ring[(i + 1) % 4]]]


def flip_x(m, w):
    x, y, k = m
    return w - 1 - x, y, {"l": "r", "r": "l"}[k[1]].join([k[0], ""]) if k != "full" else k


def flip_y(m, h):
    x, y, k = m
    return x, h - 1 - y, {"b": "t", "t": "b"}[k[0]] + k[1] if k != "full" else k


def inside(marks, px, py):
    """Is the point shaded?"""
    for x, y, k in marks:
        u, v = px - x, py - y
        if 0 < u < 1 and 0 < v < 1 and (k == "full" or (u if k[1] == "l" else 1 - u) + (v if k[0] == "b" else 1 - v) < 1):
            return True
    return False


def look(marks, w, h):
    """The spots that are shaded: two drawings look the same if these sets are equal."""
    return frozenset((x, y, i) for x in range(w) for y in range(h) for i, (a, b) in enumerate(SPOTS)
                     if inside(marks, x + a, y + b))


# ---------------------------------------------------------------- drawing
def paint(f, marks, w, h, ox=0.0, oy=0.0):
    f.rect(ox, oy, w, h, fill=PAPER, width=1.1)
    for k in range(1, w):
        f.line((ox + k, oy), (ox + k, oy + h), width=0.4, color=LINE)
    for k in range(1, h):
        f.line((ox, oy + k), (ox + w, oy + k), width=0.4, color=LINE)
    for x, y, k in marks:
        f.poly([(ox + x + a, oy + y + b) for a, b in corners(k)], fill=ORANGE, width=0.9)
    f.poly([(ox, oy), (ox + w, oy), (ox + w, oy + h), (ox, oy + h)], width=1.1)


def small(marks, w, h, scale):
    f = Fig(w, h, scale=scale, margin=3)
    paint(f, marks, w, h)
    return f.drawing()


def arrow(f, a, b, bulge):
    """A curved arrow from a to b; bulge = how far it bends (dx, dy)."""
    mx, my = (a[0] + b[0]) / 2 + bulge[0], (a[1] + b[1]) / 2 + bulge[1]
    pts = [((1 - t) ** 2 * a[0] + 2 * t * (1 - t) * mx + t * t * b[0],
            (1 - t) ** 2 * a[1] + 2 * t * (1 - t) * my + t * t * b[1]) for t in (k / 14 for k in range(15))]
    f.polyline(pts, width=1.1)
    dx, dy = b[0] - mx, b[1] - my
    n = (dx * dx + dy * dy) ** 0.5
    dx, dy = dx / n * 6 / f.scale, dy / n * 6 / f.scale
    f.poly([b, (b[0] - dx - dy / 2, b[1] - dy + dx / 2), (b[0] - dx + dy / 2, b[1] - dy - dx / 2)], fill=colors.black,
           width=0.4)


def sheet(marks, w, h, folds, scale):
    """The open sheet. folds: from {"down", "up", "right", "left"} = which way a half is folded over."""
    f = Fig(w, h, scale=scale, margin=30)
    paint(f, marks, w, h)
    e, o = 0.3, 6 / scale
    for d in folds:
        if d in ("down", "up"):
            f.line((-e, h / 2), (w + e, h / 2), dash=True, width=1.4, color=FOLD)
            a, b = (w + o, h * 0.78), (w + o, h * 0.22)
            arrow(f, *((a, b) if d == "down" else (b, a)), (26 / scale, 0))
        else:
            f.line((w / 2, -e), (w / 2, h + e), dash=True, width=1.4, color=FOLD)
            a, b = (w * 0.22, -o), (w * 0.78, -o)
            arrow(f, *((a, b) if d == "right" else (b, a)), (0, -26 / scale))
    return f.drawing()


# ---------------------------------------------------------------- folding
def folded_look(marks, w, h, folds):
    """Look through the folded paper: a spot is shaded if one of the layers is shaded there (for the check)."""
    vert = next((d for d in folds if d in ("down", "up")), None)
    side = next((d for d in folds if d in ("left", "right")), None)
    fw, fh = w // 2 if side else w, h // 2 if vert else h
    ox, oy = fw if side == "right" else 0, fh if vert == "up" else 0
    out = set()
    for x in range(fw):
        for y in range(fh):
            for i, (a, b) in enumerate(SPOTS):
                px, py = ox + x + a, oy + y + b
                spots = [(px, py)]
                if side:
                    spots += [(w - u, v) for u, v in spots]
                if vert:
                    spots += [(u, h - v) for u, v in spots]
                if any(inside(marks, u, v) for u, v in spots):
                    out.add((x, y, i))
    return frozenset(out)


# ---------------------------------------------------------------- the animation (practice website)
TINTS = ["rgba(247,178,92,.85)", "rgba(92,160,240,.8)", "rgba(110,190,110,.8)", "rgba(200,130,220,.8)"]
SAY = {"down": "the top half comes down", "up": "the bottom half goes up", "right": "the left half goes over to the right",
       "left": "the right half goes over to the left"}


def animate(marks, w, h, folds, ending):
    """Fold the see-through sheet; each part has its own colour, so you can follow it."""
    sc = anim.Scene(w, h, scale=min(300 / w, 300 / h), margin=14)
    cx, cy = w / 2, h / 2
    side = next((d for d in folds if d in ("left", "right")), None)
    vert = next((d for d in folds if d in ("down", "up")), None)
    parts = [(i, j) for j in ((0, 1) if vert else (0,)) for i in ((0, 1) if side else (0,))]     # quarters or halves
    pw, ph = w // (2 if side else 1), h // (2 if vert else 1)
    where = lambda i, j: (i * pw - cx, j * ph - cy)                                              # noqa: E731
    used = [p for p in parts if any((x // pw, y // ph) == p for x, y, _ in marks)]
    for i, j in parts:
        x0, y0 = where(i, j)
        sc.actor(f"p{i}{j}", [anim.rect(x0 + a, y0 + b, 1, 1, fill="rgba(255,255,255,.35)", width=0.4)
                              for a in range(pw) for b in range(ph)]
                 + [anim.rect(x0, y0, pw, ph, fill="none", width=1.6)], x=cx, y=cy)
    for k, (i, j) in enumerate(used):
        polys = [[(x - cx + a, y - cy + b) for a, b in corners(kind)] for x, y, kind in marks if (x // pw, y // ph) == (i, j)]
        sc.actor(f"m{i}{j}", [anim.poly(*polys, fill=TINTS[k], width=1.2)], x=cx, y=cy)
    sc.step("The paper is transparent, so nothing disappears when it is folded. Every part has its own colour here.")
    for k, d in enumerate(folds):
        if d in ("down", "up"):
            go = [(i, j) for i, j in parts if j == (d == "down")]
            how = dict(sy=-1)
        else:
            go = [(i, j) for i, j in parts if i == (d == "left")]
            how = dict(sx=-1)
        first = "" if len(folds) == 1 else "First " if k == 0 else "Then "
        say = first + SAY[d]
        sc.step(f"{say[0].upper()}{say[1:]}. It turns over like in a mirror: what is close to the fold stays close to it.",
                [anim.move([f"p{i}{j}" for i, j in go] + [f"m{i}{j}" for i, j in go if (i, j) in used], **how)], ms=2200)
    sc.step("Now look through all the layers together: this is what you see.",
            [anim.move([f"m{i}{j}" for i, j in used], f=TINTS[0])])
    sc.ending(sorted(ending))
    return sc.data


KINDS = ["bl", "br", "tr", "tl"]


def random_marks(rng, cells, n_full, n_half):
    pick = rng.sample(cells, n_full + n_half)
    return [(x, y, "full" if i < n_full else rng.choice(KINDS)) for i, (x, y) in enumerate(pick)]


def build(rng, qw, qh, folds, plan, text, scale):
    """qw x qh = size of the folded paper. plan: [(part, full, half)], part = (flipped sideways?, flipped up/down?)."""
    cells = [(x, y) for x in range(qw) for y in range(qh)]
    side = next((d for d in folds if d in ("left", "right")), None)
    vert = next((d for d in folds if d in ("down", "up")), None)
    fx = lambda ms: [flip_x(m, qw) for m in ms]
    fy = lambda ms: [flip_y(m, qh) for m in ms]
    while True:
        # each part as it lies on the open sheet, in its own quarter
        parts = {p: random_marks(rng, cells, a, b) for p, a, b in plan}
        fold = {p: (fx(ms) if p[0] else ms) for p, ms in parts.items()}
        fold = {p: (fy(ms) if p[1] else ms) for p, ms in fold.items()}
        right = sum(fold.values(), [])
        if len({(x, y) for x, y, _ in right}) < len(right):
            continue
        L = lambda ms: look(ms, qw, qh)
        moved = [p for p in parts if p != (0, 0)]
        wrong = [(sum(parts.values(), []), "slide the parts over without turning them like in a mirror")]
        for p in moved:
            others = sum((v for q, v in fold.items() if q != p), [])
            if len(moved) > 1:
                wrong.append((others + parts[p], "turn only some of the parts over, but every folded part gets turned"))
            if others:
                wrong.append((others, "forget one part of the design"))
            wrong.append((others + (fy(parts[p]) if p[0] and not p[1] else fx(parts[p])),
                          "turn a part over in the wrong direction"))
        wrong += [(fx(right), "look at the folded paper from the wrong side"),
                  (fy(right), "fold in the wrong direction")]
        seen, keep = {L(right)}, []
        for ms, lab in wrong:
            if L(ms) not in seen:
                seen.add(L(ms))
                keep.append((ms, lab))
        if len(keep) >= 4:
            break
    opts = [(right, None)] + ([keep[0]] + rng.sample(keep[1:], 3))
    rng.shuffle(opts)
    ai = next(i for i, o in enumerate(opts) if o[1] is None)
    # put the parts on the sheet
    w, h = qw * (2 if side else 1), qh * (2 if vert else 1)
    marks = []
    for (px, py), ms in parts.items():
        ox = 0 if not side else (qw if (side == "right") != bool(px) else 0)
        oy = 0 if not vert else (qh if (vert == "up") != bool(py) else 0)
        marks += [(x + ox, y + oy, k) for x, y, k in ms]
    true = folded_look(marks, w, h, folds)
    lab = {i: o[1] for i, o in enumerate(opts) if i != ai}
    say = {"down": "the top half is folded down", "up": "the bottom half is folded up",
           "right": "the left half is folded over to the right", "left": "the right half is folded over to the left"}
    how = f"First {say[folds[0]]}, then {say[folds[1]]}" if len(folds) == 2 else f"T{say[folds[0]][1:]}"
    corner = " " if len(folds) == 1 else " Turn over one part at a time, and put all parts on top of each other. "
    sol = (f"{how}. Each folded part is turned over like in a mirror: what was close to the fold line stays close to it."
           f"{corner}That gives picture {'ABCDE'[ai]}.")
    text = text.format(how=how.lower().replace("first", "First", 1) if len(folds) == 2 else how)
    s = min(62 / qw, 62 / qh, 24)
    return Question(text=text, figure=sheet(marks, w, h, folds, scale), answer=ai, solution=sol,
                    choices=Choices(list("ABCDE"), lab), choice_figures=[small(o[0], qw, qh, s) for o in opts],
                    check=lambda i: look(opts[i][0], qw, qh) == true, animation=animate(marks, w, h, folds, true))


ONE = ("The picture shows a piece of transparent paper with a design on it. {how}, as shown.\n\nWhat would be seen on the "
       "folded paper?")
TWO = ("The picture shows a piece of transparent paper with a design on it. The paper is then folded twice, as shown. "
       "{how}.\n\nWhat would be seen on the folded paper?")


# ---------------------------------------------------------------- easier variants
@variant(difficulty=1, key_idea="A fold is like a mirror: a square next to the fold line is still next to it afterwards.")
def one_fold(rng, harder):
    """One fold, only whole squares."""
    d = rng.choice(["left", "right"])
    return build(rng, 3, 3, [d], [((1, 0), 2 if not harder else 3, 0), ((0, 0), 2, 0)], ONE, 20)


@variant(difficulty=1, key_idea="A half square turns over too: after the fold its corner points to the other side.")
def one_fold_halves(rng, harder):
    """One fold, with half squares."""
    d = rng.choice(["down", "up", "left", "right"])
    p = (1, 0) if d in ("left", "right") else (0, 1)
    return build(rng, 2 if not harder else 3, 2 if not harder else 3, [d], [(p, 0, 2), ((0, 0), 1, 0)], ONE,
                 27 if not harder else 20)


@variant(difficulty=2, key_idea="Do the folds one after the other, and turn over one part at a time.")
def two_folds_squares(rng, harder):
    """Two folds, only whole squares."""
    folds = [rng.choice(["down", "up"]), rng.choice(["left", "right"])]
    n = 1 if not harder else 2
    return build(rng, 3, 3, folds, [((0, 1), n, 0), ((1, 0), n + (not harder), 0)], TWO, 18)


# ---------------------------------------------------------------- aligned variants
@variant(difficulty=3, key_idea="Fold one part at a time like a mirror at the fold line, then lay the parts on top of each other.")
def contest(rng, harder):
    """Like the contest: two parts in opposite quarters, folded down and to the right."""
    a, b = rng.choice([((1, 1), (0, 1)), ((0, 1), (1, 1)), ((0, 2), (1, 0)), ((1, 0), (0, 2))])
    return build(rng, 2, 2, ["down", "right"], [((0, 1), *a), ((1, 0), *b)], TWO, 27)


@variant(difficulty=3, key_idea="Find which quarter of the paper stays where it is, then turn the other parts onto it one by one.")
def other_way(rng, harder):
    """Folded in other directions; a part can lie on the quarter that does not move."""
    folds = [rng.choice(["down", "up"]), rng.choice(["left", "right"])]
    plan = rng.choice([[((0, 1), 0, 1), ((1, 0), 0, 1), ((0, 0), 1, 0)], [((0, 1), 0, 2), ((1, 0), 0, 1)],
                       [((0, 1), 0, 1), ((1, 0), 0, 2)]])
    return build(rng, 2, 2, folds, plan, TWO, 27)
