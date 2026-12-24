"""2021 Q6 (Canada, Grade 5-6) - figures sliding through a gate.

Original: The five figures on the grid can only move in the directions indicated by the black arrows [right,
left, up, down]. Which figure can leave through gate G?  (A) A  (B) B  (C) C  (D) D  (E) E
[Picture: a walled room 16 squares wide and 12 tall, a gate 3 squares wide in the top wall, five black figures.]
Answer (answer key): B. Every row of B is at most 3 squares wide, though the whole figure is 4 wide: two rows
go up through the gate, then it slides one square to the left, then the last row goes through. A, C and D have
a row 4 squares wide, E one 5 wide.

Core skill: a figure goes through a gate one row at a time and can slide sideways in between, so each row (with
its gaps) must fit, not the whole figure. Traps: measuring the whole figure (then nothing fits), forgetting
the gap inside a row, looking only at the top row, turning a figure (it can only slide).

`check` really moves the figures: it searches all the positions a figure can slide to, square by square, with
the walls (and the other figures standing still) in the way. A wrong figure must be stuck even in an empty room.

Grade 5-6 question for grade 4 kids: no step is harder than the original (parent, 2026-12-12).
"""
from collections import deque

from reportlab.lib import colors

from kangaroo import Fig, Question, anim, variant
from kangaroo.choices import Choices, numeric_choices, text_choices, value_check

META = {
    "source": "set-03/by_level/Grade_05-06/2021 Q6",
    "skill": "A figure slides through a gate one row at a time and can move sideways in between: measure every "
             "row from its first to its last square, gaps too",
    "topics": ["spatial", "geometry", "logic"],
    "keywords": ["through the gate", "sliding figures", "row by row"],
    "sticker": ("🚪", "Gate keeper"),   # earned when this skill is solid (website)
    "rungs": ("easier", "easier", "aligned", "aligned"),
    "version": 2,
}

NAMES = "ABCDE"
GRID = colors.Color(0.72, 0.72, 0.72)
OUT = 4            # rows drawn outside the gate
# Everything is worked out with the gate in the TOP wall; "side" pictures are the same thing mirrored over
# the diagonal, so that the gate is in the right wall and rows become columns.


# ---------------------------------------------------------------- figures: sets of squares (x, y), y up
def spans(cells):
    """[(first x, last x, number of squares)] for every row, top row first."""
    out = []
    for y in sorted({y for _, y in cells}, reverse=True):
        xs = [x for x, yy in cells if yy == y]
        out.append((min(xs), max(xs), len(xs)))
    return out


def widths(cells):
    return [b - a + 1 for a, b, _ in spans(cells)]


def flip(cells):
    return frozenset((y, x) for x, y in cells)


def box(cells):
    return max(x for x, _ in cells) + 1, max(y for _, y in cells) + 1


def connected(cells):
    """In one piece, squares may also touch at a corner (as in the contest)."""
    todo, seen = [next(iter(cells))], set()
    while todo:
        x, y = todo.pop()
        if (x, y) in seen:
            continue
        seen.add((x, y))
        todo += [(x + i, y + j) for i in (-1, 0, 1) for j in (-1, 0, 1) if (x + i, y + j) in cells]
    return len(seen) == len(cells)


def random_figure(rng, rows, max_w):
    while True:
        cells = set()
        for y in range(rows):
            a = rng.randrange(max_w)
            b = rng.randrange(a, max_w)
            cells |= {(x, y) for x in range(a, b + 1) if x in (a, b) or rng.random() < 0.6}
        x0 = min(x for x, _ in cells)
        cells = frozenset((x - x0, y) for x, y in cells)
        if connected(cells) and len(cells) >= 4:
            return cells


def why_wrong(cells, gate):
    """The mistake that lets a figure through that cannot leave, or None if no mistake fits."""
    out = []
    if max(widths(flip(cells))) <= gate:
        out.append("turn the figure (it can only slide)")
    if all(n <= gate for _, _, n in spans(cells)):
        out.append("count only the black squares of a {row} and forget the gap in it")
    if widths(cells)[0] <= gate:
        out.append("look only at the {part} of the figure that goes first")
    # when several fit: always the same one for the same figure, but not the same one for all figures
    return out[sum(3 * x + 5 * y for x, y in cells) % len(out)] if out else None


def good_figure(rng, gate, tricky=True):
    """Can leave; tricky: the whole figure is wider than the gate."""
    while True:
        c = random_figure(rng, rng.choice([3, 4]), gate + 1)
        if max(widths(c)) <= gate and (not tricky or box(c)[0] > gate):
            return c


def bad_figure(rng, gate):
    while True:
        c = random_figure(rng, rng.choice([2, 3, 3, 4]), gate + 2 if rng.random() < 0.3 else gate + 1)
        if max(widths(c)) > gate and why_wrong(c, gate):
            return c


# ---------------------------------------------------------------- independent search: slide the figure
def can_leave(cells, W, H, g0, gate, blocked=frozenset()):
    """cells: squares of the figure in a room W x H; the gate is over the columns g0 .. g0+gate-1."""
    return slide(cells, W, H, g0, gate, blocked)[0]


def slide(cells, W, H, g0, gate, blocked=frozenset()):
    """(can it leave?, the shortest way [(dx, dy), ...] out - or as far up as it gets)."""
    cells = list(cells)
    joints = []        # where two rows of the figure hang together: (lower y, left end, right end)
    cs = set(cells)
    for x, y in cells:
        if (x, y + 1) in cs:
            joints.append((y, x, x + 1))
        if (x + 1, y + 1) in cs and (x, y + 1) not in cs and (x + 1, y) not in cs:
            joints.append((y, x + 1, x + 1))
        if (x - 1, y + 1) in cs and (x, y + 1) not in cs and (x - 1, y) not in cs:
            joints.append((y, x, x))

    def free(dx, dy):
        for x, y in cells:
            X, Y = x + dx, y + dy
            if Y < 0 or (X, Y) in blocked or (Y < H and not 0 <= X < W):
                return False
        # the part of the figure in the wall's line must be inside the gate
        return all(y + dy != H - 1 or (g0 <= a + dx and b + dx <= g0 + gate) for y, a, b in joints)

    def way(p):
        out = []
        while p is not None:
            out.append(p)
            p = seen[p]
        return out[::-1]

    seen, todo, far = {(0, 0): None}, deque([(0, 0)]), (0, 0)
    while todo:
        dx, dy = todo.popleft()
        if dy > far[1]:
            far = (dx, dy)
        if all(y + dy >= H for _, y in cells):
            return True, way((dx, dy))
        for mx, my in ((1, 0), (-1, 0), (0, 1), (0, -1)):
            n = (dx + mx, dy + my)
            if n in seen or abs(n[0]) > W + 6 or not free(*n):
                continue
            # squares that cross the wall's line go through the gate
            line = H - 1 if my == 1 else H if my == -1 else None
            if line is not None and any(y + dy == line and not g0 <= x + dx < g0 + gate for x, y in cells):
                continue
            seen[n] = (dx, dy)
            todo.append(n)
    return False, way(far)


def alone(cells, gate):
    """Can this figure leave an empty room through a gate this wide?"""
    W, H = 12, 8
    return can_leave([(x + 3, y + 1) for x, y in cells], W, H, 4, gate)


# ---------------------------------------------------------------- the room
class NoRoom(Exception):
    pass


def furnish(rng, make, *args, **kw):
    """(figures, room): new figures from make() until they fit in the room."""
    while True:
        figs = make()
        rng.shuffle(figs)
        try:
            return figs, Room(rng, figs, *args, **kw)
        except NoRoom:
            pass


class Room:
    def __init__(self, rng, figures, gate, W, H, side=False):
        """Place the figures so that every one that can leave can do so with the others standing still.
        Raises NoRoom when these figures do not fit in the room together."""
        self.gate, self.W, self.H, self.side = gate, W, H, side
        ok = [alone(c, gate) for c in figures]
        for _ in range(40):
            self.g0 = rng.randint(2, W - gate - 2)
            placed = self._place(rng, figures)
            if placed is None:
                continue
            self.placed = placed
            self.leaves = [self.leave(i) for i in range(len(figures))]
            if self.leaves == ok:
                return
        raise NoRoom

    def _place(self, rng, figures):
        boxes, out = [], []
        gx, gy = (1, 2) if self.side else (2, 1)     # room for the letters, left of a figure in the picture
        for c in figures:
            w, h = box(c)
            for _ in range(60):
                x = rng.randint(gx - 1, self.W - w)
                y = rng.randint(gy - 1, self.H - h - 1)
                if all(x + w + gx <= X or X + W2 + gx <= x or y + h + gy <= Y or Y + H2 + gy <= y
                       for X, Y, W2, H2 in boxes):
                    boxes.append((x, y, w, h))
                    out.append(frozenset((a + x, b + y) for a, b in c))
                    break
            else:
                return None
        return out

    def leave(self, i):
        others = frozenset().union(*(c for j, c in enumerate(self.placed) if j != i))
        return can_leave(self.placed[i], self.W, self.H, self.g0, self.gate, others)

    def stuck(self, i):
        """Cannot leave, not even when all the other figures are gone."""
        return not can_leave(self.placed[i], self.W, self.H, self.g0, self.gate)

    def animate(self, end):
        return animate(self.placed, self.W, self.H, self.g0, self.gate, end, side=self.side)

    def draw(self):
        W, H, g0, g1 = self.W, self.H, self.g0, self.g0 + self.gate
        t = (lambda x, y: (y, x)) if self.side else (lambda x, y: (x, y))
        w, h = t(W, H + OUT)
        f = Fig(w + 3.4, h, scale=11, margin=5)
        for x in range(W + 1):
            f.line(t(x, 0), t(x, H + OUT), width=0.4, color=GRID)
        for y in range(H + OUT + 1):
            f.line(t(0, y), t(W, y), width=0.4, color=GRID)
        for a, b in (((0, H), (0, 0)), ((0, 0), (W, 0)), ((W, 0), (W, H)), ((0, H), (g0, H)), ((g1, H), (W, H))):
            f.line(t(*a), t(*b), width=1.8)
        f.text(*t((g0 + g1) / 2, H + 1), "G", size=13)
        for name, c in zip(NAMES, self.placed):
            cells = [t(x, y) for x, y in c]
            for x, y in cells:
                f.rect(x, y, 1, 1, fill=colors.black, width=0.4)
            top = max(y for _, y in cells)
            f.text(min(x for x, y in cells if y == top) - 0.5, top + 0.5, name, size=9.5)
        arrows(f, w + 0.6, h - OUT if not self.side else h - 2)
        return f.drawing()


def arrows(f, x, y):
    """The four black arrows: right, left, up, down."""
    for (a, b) in (((x, y), (x + 1.3, y)), ((x + 1.3, y - 0.9), (x, y - 0.9)),
                   ((x + 1.9, y - 1.1), (x + 1.9, y + 0.2)), ((x + 2.6, y + 0.2), (x + 2.6, y - 1.1))):
        f.line(a, b, width=0.8)
        ux, uy = (b[0] > a[0]) - (b[0] < a[0]), (b[1] > a[1]) - (b[1] < a[1])
        f.poly([b, (b[0] - 0.5 * ux - 0.25 * uy, b[1] - 0.5 * uy - 0.25 * ux),
                (b[0] - 0.5 * ux + 0.25 * uy, b[1] - 0.5 * uy + 0.25 * ux)], fill=colors.black, width=0.4)


# ---------------------------------------------------------------- the animation (practice website)
def corners(way):
    """Only the points of a way where it turns, and its end."""
    out = []
    for i in range(1, len(way)):
        a, b = way[i - 1], way[i]
        if i + 1 < len(way) and (way[i + 1][0] - b[0], way[i + 1][1] - b[1]) == (b[0] - a[0], b[1] - a[1]):
            continue
        out.append(b)
    return out


PAINT = ["#5b8fd9", "#e09a3e", "#55a868", "#9b72cf", "#3aa6a0"]


def animate(placed, W, H, g0, gate, end, side=False, one_by_one=False, names=NAMES, start=None):
    """Every figure really tries: it slides along the way found by the search. One that fits goes out, one that does
    not gets as far as it can, its row that is too wide turns red, and it slides back.
    one_by_one: the figures do not share the room, each one appears when it is its turn."""
    t = (lambda x, y: (y, x)) if side else (lambda x, y: (x, y))
    line, wide = ("column", "tall") if side else ("row", "wide")
    sq = lambda x, y, w=1, h=1, **k: anim.rect(*t(x, y), *t(w, h), **k)                       # noqa: E731
    w, h = t(W, H + OUT)
    sc = anim.Scene(w, h, scale=min(30, 440 / w, 400 / h), margin=8)
    grid = [sq(x, 0, 1, H + OUT, fill="none", width=0.3) for x in range(W)] \
        + [sq(0, y, W, 1, fill="none", width=0.3) for y in range(H + OUT)]
    T = 0.16
    wall = [sq(-T, -T, W + 2 * T, T), sq(-T, 0, T, H + T), sq(W, 0, T, H + T), sq(-T, H, g0 + T, T),
            sq(g0 + gate, H, W - g0 - gate + T, T)]
    sc.actor("room", grid + [{**s, "f": "#222"} for s in wall] + [anim.text(*t(g0 + gate / 2, H + OUT - 0.5), "G", size=18)])
    for i, c in enumerate(placed):
        cells = [t(x, y) for x, y in c]
        top = max(y for _, y in cells)
        sc.actor(f"f{i}", [anim.poly(*[[(x, y), (x + 1, y), (x + 1, y + 1), (x, y + 1)] for x, y in cells], fill=PAINT[i], width=1)]
                 + ([anim.text(min(x for x, y in cells if y == top) - 0.5, top + 0.5, names[i], size=17)] if names else []),
                 o=0 if one_by_one else 1)
    ys = {}
    for i, c in enumerate(placed):                    # the widest row, from its first to its last square
        rows = sorted({y for _, y in c}, reverse=True)
        a, b, y = max(((a, b, y) for (a, b, _), y in zip(spans(c), rows)), key=lambda r: r[1] - r[0])
        ys[i] = (b - a + 1, y)
        sc.actor(f"w{i}", [sq(a, y, b - a + 1, 1, fill="#ef5b4f", width=1.5),
                           anim.text(*t((a + b + 1) / 2, y + 0.5), b - a + 1, size=17)], o=0)
    zero = sc.data["actors"][1]["at"]                  # every figure starts where it is drawn: moves are "by"
    assert (zero["x"], zero["y"]) == (sc._px({"x": 0})["x"], sc._px({"y": 0})["y"])
    sc.step(start or f"The gate is {gate} squares {wide}. A figure goes through one {line} at a time and may slide "
            f"{'up and down' if side else 'sideways'} in between. Let's try them all!")
    gone = set()
    for i, c in enumerate(placed):
        rest = frozenset() if one_by_one else frozenset().union(
            *(d for j, d in enumerate(placed) if j != i and j not in gone))
        out, way = slide(c, W, H, g0, gate, rest)
        me, stops = [f"f{i}", f"w{i}"], corners(way)
        go = lambda pts: [[anim.move(me, **dict(zip("xy", t(*p))))] for p in pts]              # noqa: E731, B023
        come = [[anim.move(f"f{i}", o=1)]] if one_by_one else []
        who = f"Figure {names[i]}" if names else "The figure"
        if out:
            gone.add(i)
            sc.step(f"{who} fits: it goes through {line} by {line}.", *come, *go(stops), ms=380)
            sc.step(f"{who} is out! Its widest {line} is {ys[i][0]} squares {wide}.", [anim.move(f"w{i}", o=0.9)],
                    [anim.move(me, o=0)], ms=700)
        else:
            there = way[-1][1] + ys[i][1] >= H - 1     # its wide row is right at the wall
            path = stops if there else []
            sc.step(f"{who} tries ...", *come, *go(path), ms=380) if there or come else None
            sc.step(f"Stuck! {who} has a {line} that is {ys[i][0]} squares {wide}, gaps too.",
                    [anim.move(f"w{i}", o=0.9)])
            back = go(corners(way[::-1])) if there else []
            if one_by_one:
                back = [[anim.move(me, o=0)]]
            if back:
                sc.step("It has to stay in the room." if not one_by_one else "It cannot go through.", *back, ms=300)
    sc.step(end)
    return sc.data


def animate_alone(cells, gate, names, end, start=None):
    """Figures that are not in a room: one after the other in front of the gate."""
    W, H = gate + 6, 6
    placed = [frozenset((x + (W - box(c)[0]) // 2, y + 1) for x, y in c) for c in cells]
    return animate(placed, W, H, 3, gate, end, one_by_one=True, names=names, start=start)


def small(cells, pad=1, with_arrows=False):
    """One figure on a piece of grid."""
    w, h = box(cells)
    f = Fig(w + 2 * pad + (3.4 if with_arrows else 0), h + 2 * pad, scale=13, margin=3)
    for x in range(w + 2 * pad + 1):
        f.line((x, 0), (x, h + 2 * pad), width=0.4, color=GRID)
    for y in range(h + 2 * pad + 1):
        f.line((0, y), (w + 2 * pad, y), width=0.4, color=GRID)
    for x, y in cells:
        f.rect(x + pad, y + pad, 1, 1, fill=colors.black, width=0.4)
    if with_arrows:
        arrows(f, w + 2 * pad + 0.6, h + 2 * pad - 1)
    return f.drawing()


def gate_picture(gate):
    W = gate + 6
    f = Fig(W + 3.4, 4, scale=13, margin=5)
    for x in range(W + 1):
        f.line((x, 0), (x, 4), width=0.4, color=GRID)
    for y in range(5):
        f.line((0, y), (W, y), width=0.4, color=GRID)
    f.line((0, 2), (3, 2), width=1.8)
    f.line((3 + gate, 2), (W, 2), width=1.8)
    f.text(3 + gate / 2, 3, "G", size=13)
    arrows(f, W + 0.6, 3)
    return f.drawing()


def fill(label, side=False):
    return label.format(row="column" if side else "row", part="column" if side else "row")


def distinct(make, n, taken=()):
    out = list(taken)
    while len(out) < n + len(taken):
        c = make()
        if c not in out:
            out.append(c)
    return out[len(taken):]


# ---------------------------------------------------------------- easier variants
@variant(difficulty=1, key_idea="Measure each row from its first to its last square, gaps too; the widest row decides.")
def gate_width(rng, harder):
    """How wide must the gate be for this figure?"""
    while True:
        c = random_figure(rng, rng.choice([3, 4]) if not harder else 4, 5 if not harder else 6)
        w, h = box(c)
        ws, right = widths(c), max(widths(c))
        most = max(n for _, _, n in spans(c))
        mist = [(w, "measure the whole figure, not one row at a time"),
                (most, "count only the black squares of a row and forget the gap in it"),
                (ws[0], "look only at the top row"),
                (ws[-1], "look only at the bottom row"),
                (h, "measure how tall the figure is"),
                (len(c), "count all the black squares")]
        if w > right and right >= 3 and len({v for v, _ in mist} - {right}) >= 4:
            break
    choices, ai = numeric_choices(right, mist, rng, unit=("square", "squares"))
    need = next(g for g in range(1, 9) if alone(c, g))
    text = ("The figure on the grid can only move in the directions indicated by the black arrows. It wants to "
            "leave upwards through a gate in a wall.\n\nHow many squares wide must the gate be at least?")
    slide = "It can slide sideways between two rows, so only the widest row counts"
    sol = f"The figure goes through the gate one row at a time. {slide}: {right} squares, gaps too."
    return Question(text=text, figure=small(c, with_arrows=True), choices=choices, answer=ai, solution=sol,
                    check=value_check(choices, need), animation=animate_alone(
                        [c], right, None, f"The widest row decides, gaps too: the gate must be {right} squares wide.",
                        f"This gate is {right} squares wide. The figure goes through one row at a time and may slide "
                        "sideways in between."))


@variant(difficulty=1, key_idea="Compare every row of a figure, gaps too, with the gate: one row that is too wide stops it.")
def pick_figure(rng, harder):
    """Five separate figures, one of them fits."""
    gate = 2 if not harder else 3
    good = good_figure(rng, gate)
    figs = [good] + distinct(lambda: bad_figure(rng, gate), 4)
    rng.shuffle(figs)
    ai = figs.index(good)
    lab = {i: fill(why_wrong(c, gate)) for i, c in enumerate(figs) if i != ai}
    text = (f"The gate G is {gate} squares wide. Figures can only move in the directions indicated by the black "
            "arrows.\n\nWhich figure can go up through gate G?")
    sol = (f"{NAMES[ai]}: each of its rows is at most {gate} squares wide, and it can slide sideways between two "
           f"rows. Every other figure has a row that is wider than {gate} squares (gaps count too).")
    return Question(text=text, figure=gate_picture(gate), choices=Choices(list(NAMES), lab), answer=ai,
                    choice_figures=[small(c, pad=0) for c in figs], solution=sol,
                    check=lambda i: alone(figs[i], gate),
                    animation=animate_alone(figs, gate, NAMES, f"Only figure {NAMES[ai]} goes through the gate."))


@variant(difficulty=2, key_idea="Take one figure at a time and measure each of its rows, gaps too.")
def three_figures(rng, harder):
    """A small room with three figures: which of them can leave?"""
    gate = 3
    n_good = rng.choice([1, 2])

    def make():
        good = distinct(lambda: good_figure(rng, gate, tricky=rng.random() < 0.6), n_good)
        return good + distinct(lambda: bad_figure(rng, gate), 3 - n_good)

    figs, room = furnish(rng, make, gate, 13, 9)

    def name(s):
        s = sorted(s)
        return f"only {s[0]}" if len(s) == 1 else f"{s[0]} and {s[1]}" if len(s) == 2 else \
            "all three" if s else "none of them"

    sets = [frozenset(s) for s in ("A", "B", "C", "AB", "AC", "BC", "ABC", "")]
    true = frozenset(NAMES[i] for i in range(3) if room.leaves[i])
    wrong = []
    for s in sets:
        extra, missing = sorted(s - true), sorted(true - s)
        if s == true or len(extra) + len(missing) > 2:
            continue
        if extra:
            lab = f"let {' and '.join(extra)} through with a row that is too wide"
        else:
            lab = f"forget that {' and '.join(missing)} can go through row by row"
        wrong.append((name(s), lab))
    choices, ai = text_choices(name(true), wrong, rng)
    real = frozenset(NAMES[i] for i in range(3) if not room.stuck(i))
    text = ("The three figures on the grid can only move in the directions indicated by the black arrows.\n\n"
            "Which figures can leave through gate G?")
    sol = "The gate is 3 squares wide. Widest row of each figure, gaps too: " + ", ".join(
        f"{NAMES[i]} {max(widths(c))}" for i, c in enumerate(figs)) + f". So the answer is: {name(true)}."
    return Question(text=text, figure=room.draw(), choices=choices, answer=ai, solution=sol,
                    check=lambda i: choices[i] == name(real),
                    animation=room.animate("Who can leave: " + name(true) + "."))


# ---------------------------------------------------------------- aligned variants
def contest_room(rng, harder, side):
    gate = 3
    figs, room = furnish(rng, lambda: [good_figure(rng, gate)] + distinct(lambda: bad_figure(rng, gate), 4),
                         gate, *((12, 16) if side else (16, 12)), side=side)
    ai = room.leaves.index(True)
    line, wide = ("column", "tall") if side else ("row", "wide")
    lab = {i: fill(why_wrong(c, gate), side) for i, c in enumerate(figs) if i != ai}
    text = ("The five figures on the grid can only move in the directions indicated by the black arrows.\n\n"
            "Which figure can leave through gate G?")
    others = ", ".join(f"{NAMES[i]} {max(widths(c))}" for i, c in enumerate(figs) if i != ai)
    sol = (f"The gate is 3 squares {wide}. Every {line} of {NAMES[ai]} is at most 3 squares {wide}: it goes through "
           f"one {line} at a time and slides {'up or down' if side else 'sideways'} in between. The others have a "
           f"{line} that is too {wide}, gaps too ({others} squares).")
    return Question(text=text, figure=room.draw(), choices=Choices(list(NAMES), lab), answer=ai, solution=sol,
                    check=lambda i: room.leave(i) or not room.stuck(i),
                    animation=room.animate(f"Only figure {NAMES[ai]} can leave."))


@variant(difficulty=3, key_idea="A figure can slide sideways while it is in the gate, so check it row by row, gaps too.")
def contest(rng, harder):
    """The contest question."""
    return contest_room(rng, harder, False)


@variant(difficulty=3, key_idea="Going out sideways, a figure passes the gate column by column: measure how tall each column is, gaps too.")
def side_gate(rng, harder):
    """The gate is in the right wall: columns instead of rows."""
    return contest_room(rng, harder, True)


@variant(difficulty=3, key_idea="Do not measure the whole figure: check it row by row, and look for one row that is too wide.")
def stuck_figure(rng, harder):
    """Four figures can leave, one cannot."""
    gate = 3
    figs, room = furnish(rng, lambda: [bad_figure(rng, gate)] + distinct(lambda: good_figure(rng, gate), 4),
                         gate, 16, 12)
    ai = room.leaves.index(False)
    bad = figs[ai]
    lab = {i: "measure the whole figure, not one row at a time" for i in range(5) if i != ai}
    text = ("The five figures on the grid can only move in the directions indicated by the black arrows.\n\n"
            "Which figure <b>cannot</b> leave through gate G?")
    sol = (f"The gate is 3 squares wide. {NAMES[ai]} has a row that is {max(widths(bad))} squares wide, gaps too. "
           "All the rows of the other figures are at most 3 wide: they go through row by row and slide sideways in "
           "between.")
    return Question(text=text, figure=room.draw(), choices=Choices(list(NAMES), lab), answer=ai, solution=sol,
                    check=lambda i: room.stuck(i) or not room.leave(i),
                    animation=room.animate(f"Only figure {NAMES[ai]} cannot leave."))
