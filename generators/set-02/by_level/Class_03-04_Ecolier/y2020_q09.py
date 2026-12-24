"""2020 Q9 (IKMC, Class 3-4 Ecolier) - three colours, touching regions different: the colours are forced.

Original: Cindy colours each region on the pattern either red, blue or yellow. She colours regions
that touch each other with different colours. She colours the outer ring (region) of the pattern
red. How many regions does Cindy colour red?
(A) 1  (B) 2  (C) 3  (D) 4  (E) 5      Answer key (Ecolier row): C.
Figure: a big circle with 6 ovals inside that take turns, lower, upper, lower, ... each one a bit
smaller and sticking out of the one before it, so the picture has 7 regions.

Solution: go from the outside in. The outer ring touches the next two regions (the band at the
bottom and the band at the top), and those two touch each other, so they are blue and yellow. The
next region touches both of them, so it must be red. Each region touches the two before it, so the
colours go red, blue, yellow, red, blue, yellow, red: regions 1, 4 and 7 are red - 3 regions.

Core skill: when three regions all touch each other they need all three colours, so a new region
that touches two coloured ones (of different colours) has only one colour left. Traps: colouring
every second region red as if each region touched only the next one (gives 4); thinking only the
outer ring is red; not seeing which regions touch in a busy picture.

The figure is drawn as white-filled ovals painted on top of each other. Answer checks never use the
"every third region" rule: they find the regions and which ones touch from the drawing itself (a
grid of points, each one belongs to the top oval it is in), then try every colouring.
"""
import math

from kangaroo import Fig, Question, anim, numeric_choices, text_choices, value_check, variant
from reportlab.graphics.shapes import Ellipse
from reportlab.lib import colors

META = {
    "source": "set-02/by_level/Class_03-04_Ecolier/2020 Q9",
    "skill": "A region that touches two regions of different colours has only one colour left. Start at the "
             "coloured region and go round region by region",
    "topics": ["logic", "spatial"],
    "keywords": ["touching regions", "three colours", "forced colours"],
    "sticker": ("🧅", "Onion peeler"),   # earned when this skill is solid (website)
    "rungs": ("aligned", "aligned", "harder", "harder"),   # vs the original; some variants rate themselves
    "version": 5,
}

NAMES = ["Cindy", "Mia", "Leo", "Anna", "Tom", "Sara", "Ben", "Zoe"]
COLOURS = ["red", "blue", "yellow"]
RED = 0
LABELS = ["K", "L", "M", "N", "P", "S", "T", "U"]
ORD = ["1st", "2nd", "3rd", "4th", "5th", "6th", "7th", "8th", "9th", "10th", "11th", "12th"]


def cap(w):
    return w[0].upper() + w[1:]


def _s(k, one, many):
    return one if k == 1 else many


# ------------------------------------------------------------------ the picture
def ovals(k):
    """The big circle (shape 0) and k ovals taking turns lower, upper, lower, ... (cx, cy, rx, ry).
    Each oval is smaller and sticks out of the one before it; checked for k = 3..10."""
    out = [(0.0, 0.0, 1.0, 1.0)]
    for j in range(1, k + 1):
        b = 0.64 * 0.86 ** (j - 1)
        out.append((0.0, -0.2 * b if j % 2 else 0.2 * b, 0.9 * 0.84 ** (j - 1), b))
    return out


def rings(n):
    """n circles around one centre (a target): n regions."""
    return [(0.0, 0.0, 1.0 - j * 0.8 / n, 1.0 - j * 0.8 / n) for j in range(n)]


def label_spot(shapes, j):
    """A point well inside region j (the visible part of shape j): on the middle line, between its
    edge and the nearest later shape - at the bottom for the outer ring and lower ovals, the top for upper."""
    k = len(shapes) - 1
    cx, cy, a, b = shapes[j]
    if j == k:
        return cx, cy
    low = j == 0 or cy < 0
    edge = cy - b if low else cy + b
    inner = [s[1] - s[3] if low else s[1] + s[3] for s in shapes[j + 1:]]
    nxt = min(inner) if low else max(inner)
    return cx, (edge + nxt) / 2


def figure(shapes, labels=None, max_px=120):
    """labels = {region: text}."""
    f = Fig(2, 2, max_px=max_px, margin=6)
    for j, (cx, cy, a, b) in enumerate(shapes):
        px, py = f.p(cx + 1, cy + 1)
        f.d.add(Ellipse(px, py, a * f.scale, b * f.scale, fillColor=colors.white,
                        strokeColor=colors.black, strokeWidth=1.6 if j == 0 else 1.0))
    for j, s in (labels or {}).items():
        x, y = label_spot(shapes, j)
        f.text(x + 1, y + 1, s, size=9, italic=len(s) == 1)
    return f.drawing()


# ------------------------------------------------------------------ answer checks (from the drawing)
def top_shape(shapes, x, y):
    """The region a point is in: the last-drawn shape that contains it (None outside the picture)."""
    top = None
    for t, (cx, cy, a, b) in enumerate(shapes):
        if ((x - cx) / a) ** 2 + ((y - cy) / b) ** 2 < 1:
            top = t
    return top


def touching(shapes, N=141):
    return touching_fn(lambda x, y: top_shape(shapes, x, y), N)


def touching_fn(where, N=141):
    """Which regions touch along a line: a grid of points, neighbouring points in different regions
    (`where(x, y)` names the region of a point in the square -1..1). Tiny specks (a pixel or two at the
    sharp corner where two lines cross) are left out."""
    g = {(i, j): where(-1 + 2 * i / (N - 1), -1 + 2 * j / (N - 1)) for i in range(N) for j in range(N)}
    seen = set()
    for p, t in list(g.items()):
        if t is None or p in seen:
            continue
        part, stack = [p], [p]
        seen.add(p)
        while stack:
            i, j = stack.pop()
            for q in ((i + 1, j), (i - 1, j), (i, j + 1), (i, j - 1)):
                if q not in seen and g.get(q) == t:
                    seen.add(q)
                    stack.append(q)
                    part.append(q)
        if len(part) < 8:
            for q in part:
                g[q] = None
    edges = set()
    for (i, j), t in g.items():
        for q in ((i + 1, j), (i, j + 1)):
            u = g.get(q)
            if t is not None and u is not None and u != t:
                edges.add((min(t, u), max(t, u)))
    return edges


def all_colourings(n, edges, fixed, k=3):
    """Every colouring of regions 0..n-1 with k colours, touching regions different (backtracking)."""
    nb = {v: set() for v in range(n)}
    for a, b in edges:
        nb[a].add(b)
        nb[b].add(a)
    out = []

    def rec(v, col):
        if v == n:
            out.append(dict(col))
            return
        for c in ([fixed[v]] if v in fixed else range(k)):
            if all(col.get(u) != c for u in nb[v]):
                col[v] = c
                rec(v + 1, col)
                del col[v]
    rec(0, {})
    return out


def counts_of(cols, colour):
    """The set of possible numbers of regions with this colour (one value when it is forced)."""
    return {sum(1 for c in col.values() if c == colour) for col in cols}


class Lazy:
    """Work the colourings out once, the first time a check needs them."""
    def __init__(self, fn):
        self.fn, self.v = fn, None

    def __call__(self):
        if self.v is None:
            self.v = self.fn()
        return self.v


def forced_check(choices, shapes, colour, fixed_points, k=3, n=None, where=None, count=None):
    """check(i): option i shows the number of `colour` regions (or, with count, count(colouring)), the same in
    every colouring. Ovals by default; other pictures give n regions and where(x, y)."""
    where = where or (lambda x, y: top_shape(shapes, x, y))
    n = n or len(shapes)

    def solve():
        fixed = {where(x, y): c for (x, y), c in fixed_points}
        cols = all_colourings(n, touching_fn(where), fixed, k)
        cs = {count(c) for c in cols} if count else counts_of(cols, colour)
        return cs.pop() if len(cs) == 1 else None
    lazy = Lazy(solve)
    return lambda i: value_check(choices, lazy())(i) if lazy() is not None else False


# ------------------------------------------------------------------ words
def pattern_colours(n, first):
    """Colours from the outside in when the 2nd region gets `first` (1 = blue, 2 = yellow)."""
    other = 3 - first
    return [RED if i % 3 == 0 else (first if i % 3 == 1 else other) for i in range(n)]


def why(n):
    """The method in words for a picture with n regions."""
    return ("Go from the outside in (the bands take turns: bottom, top, bottom, ...): every region touches the two "
            "before it. The outer ring is red, so the next two are blue and yellow; the next one touches both of "
            "them, so it must be red again, and so on: red, blue, yellow, red, blue, yellow, ...")


def intro(name, k3=True, what="pattern"):
    cols = "red, blue or yellow" if k3 else "red or blue"
    return (f"{name} colours each region of the {what} {cols}. Regions that touch each other get "
            f"different colours.")


def red_mistakes(n, red):
    return [((n + 1) // 2, "colour every second region red, as if each region touched only the next one"),
            (red - 1, "forget to count the outer ring"),
            (1, "think the outer ring is the only red region")]


# ---------------------------------------------------------------- the animation (practice website)
PAINT = ["#f0776a", "#86b5f0", "#ffe27a"]


def _which(idx):
    """'1st, 4th and 7th' for regions 0, 3, 6."""
    w = [ORD[i] for i in idx]
    return ", ".join(w[:-1]) + " and " + w[-1] if len(w) > 1 else w[0]


def _region_actors(sc, shapes, dx=1.0, dy=1.0):
    for j, (cx, cy, a, b) in enumerate(shapes):
        pts = [(a * math.cos(2 * math.pi * t / 60), b * math.sin(2 * math.pi * t / 60)) for t in range(60)]
        sc.actor(f"r{j}", [anim.poly(pts, fill="#ffffff", width=1.4)], x=dx + cx, y=dy + cy)


def _colour_steps(sc, cols, order, start):
    """Colour the regions one after the other, saying why each colour is forced."""
    paint = lambda j: [anim.move(f"r{order[j]}", f=PAINT[cols[order[j]]])]                                            # noqa: E731
    name = lambda j: COLOURS[cols[order[j]]]                                                                           # noqa: E731
    n = len(order)
    sc.step(start, paint(0))
    sc.step(f"The region next to it touches the red one, so it has another colour. Say {name(1)}.", paint(1))
    sc.step(f"The next one touches red and {name(1)}. Only {name(2)} is left.", paint(2))
    if n > 3:
        sc.step(f"The next one touches {name(1)} and {name(2)}. So it must be red again!", paint(3))
    if n > 4:
        sc.step("Go on like this. Every region touches the two before it, so the three colours come again and again.",
                *[paint(j) for j in range(4, n)])


def animate_ovals(shapes, inward=True, not_red=False):
    n = len(shapes)
    sc = anim.Scene(2, 2, scale=135, margin=8)
    _region_actors(sc, shapes)
    order = list(range(n)) if inward else list(range(n))[::-1]
    cols = pattern_colours(n, 1) if inward else pattern_colours(n, 1)[::-1]
    _colour_steps(sc, cols, order, "The outer ring is red. Go inwards from there, region by region." if inward else
                  "The oval in the middle is red. Go outwards from there, region by region.")
    reds = [i for i in range(n) if i % 3 == 0]
    sc.step(f"Counted from the {'outside' if inward else 'middle'}, the {_which(reds)} regions are red: {len(reds)} regions."
            + (f" There are {n} regions, so {n} - {len(reds)} = {n - len(reds)} are not red." if not_red else ""))
    return sc.data


def animate_target(shapes):
    n = len(shapes)
    sc = anim.Scene(2, 2, scale=120, margin=8)
    _region_actors(sc, shapes)
    paint = lambda j: [anim.move(f"r{j}", f=PAINT[j % 2])]                                                              # noqa: E731
    sc.step("The outer ring is red.", paint(0))
    sc.step("The next ring touches it, so it must be blue.", paint(1))
    sc.step("The next one touches only the blue ring and the ring inside it. So it is red again.", paint(2))
    if n > 3:
        sc.step("Go on inwards: red, blue, red, blue, ... The colours take turns.", *[paint(j) for j in range(3, n)])
    red = (n + 1) // 2
    sc.step(f"There are {n} regions, with the circle in the middle. {red} of them are red.")
    return sc.data


def animate_wheel(n, p, pc, ask):
    sc = anim.Scene(2, 2, scale=125, margin=8)
    sc.actor("ring", [anim.poly(anim.disc(0, 0, 1, 60), width=1.6)], x=1, y=1)
    for i in range(n):
        a0 = wheel_offset(n) + i * 360 / n
        arc = [math.radians(a0 + 360 / n * t / 10) for t in range(11)]
        pts = [(WHEEL_R2 * math.cos(a), WHEEL_R2 * math.sin(a)) for a in arc] + [(WHEEL_R1 * math.cos(a), WHEEL_R1 * math.sin(a)) for a in arc[::-1]]
        sc.actor(f"p{i}", [anim.poly(pts)] + ([anim.text(*wheel_spot(n, i), "P", 17)] if i == p else []), x=1, y=1)
    sc.actor("mid", [anim.poly(anim.disc(0, 0, WHEEL_R1, 40))], x=1, y=1)
    sc.step(f"The outer ring is red, and one piece of the wheel is {COLOURS[pc]}.", [anim.move("ring", f=PAINT[0]), anim.move(f"p{p}", f=PAINT[pc])])
    sc.step(f"The next piece touches the red ring and the {COLOURS[pc]} piece. So it must be {COLOURS[3 - pc]}.", [anim.move(f"p{(p + 1) % n}", f=PAINT[3 - pc])])
    sc.step("Go on around the wheel. Every piece touches the red ring, so the pieces are blue and yellow and take turns.",
            *[[anim.move(f"p{(p + t) % n}", f=PAINT[pc if t % 2 == 0 else 3 - pc])] for t in range(2, n)])
    sc.step("The circle in the middle touches blue and yellow pieces. So it is red!", [anim.move("mid", f=PAINT[0])])
    sc.step("Red: the outer ring and the middle. That is 2 regions." if ask == RED else
            f"The wheel has {n} pieces, and half of them are {COLOURS[ask]}: {n // 2} regions.")
    return sc.data


def animate_bigger(shapes, k):
    """Colour the small picture, then write the regions of the big one in columns of three."""
    n, m = k + 1, len(shapes)
    across = -(-n // 3)
    cell = 0.42
    sc = anim.Scene(2, 2 + 0.25 + 3 * cell, scale=125, margin=8)
    if across * cell > 2:
        cell = 2 / across
    _region_actors(sc, shapes, dy=3 * 0.42 + 0.25 + 1)
    for i in range(n):
        sc.actor(f"n{i}", [anim.poly(anim.disc(0, 0, cell * 0.44)), anim.text(0, 0, i + 1, 15)],
                 x=1 - across * cell / 2 + (i // 3 + 0.5) * cell, y=3 * 0.42 - (i % 3 + 0.5) * 0.42 * min(1, cell / 0.42 + 0.1), o=0)
    cols = pattern_colours(n, 1)
    _colour_steps(sc, cols[:m], list(range(m)), "First the small picture. The outer ring is red. Go inwards from there.")
    sc.step(f"The big pattern has {k} ovals and the outer ring: {n} regions. Number them from the outside in, three in each column.",
            [anim.move([f"n{i}" for i in range(n)], o=1)])
    sc.step("The colours come again after every three regions.", *[[anim.move(f"n{i}", f=PAINT[cols[i]]) for i in range(n) if i % 3 == c] for c in range(3)])
    red = len(range(0, n, 3))
    sc.step(f"Red are regions 1, 4, 7, ... That is the first one in every column: {red} red regions.")
    return sc.data


# ------------------------------------------------------------------ questions
@variant(difficulty=1, rungs=("aligned", "harder"),
         key_idea="Start at the coloured region and go round region by region: a region touching two different colours has only one colour left.")
def how_many_red(rng, harder):
    """The contest question: outer ring red, how many red regions? (harder: how many are NOT red)"""
    k = rng.choice([6, 7, 8, 9] if harder else [4, 5, 6, 7, 8])
    shapes = ovals(k)
    n = k + 1
    reds = [i + 1 for i in range(0, n, 3)]
    red = len(reds)
    name = rng.choice(NAMES)
    which = f"the {', '.join(ORD[r - 1] for r in reds[:-1])} and {ORD[reds[-1] - 1]} regions from the outside are red"
    spot0 = [((0, label_spot(shapes, 0)[1]), RED)]
    fig = figure(shapes, {0: "red"}, max_px=160)
    scene = animate_ovals(shapes, not_red=harder)
    if harder:
        choices, ai = numeric_choices(n - red, [(red, "count the red regions instead"),
                                                (n - red - 1, "forget one of the regions"),
                                                (n - 1, "think only the outer ring is red"),
                                                (n // 2, "colour every second region red")], rng, lo=1)
        text = (intro(name) + f" {name} colours the outer ring of the pattern red."
                f"\n\nHow many regions does {name} <b>not</b> colour red?")
        sol = why(n) + f" The picture has {n} regions and {which}: {red} red, so {n} - {red} = {n - red} are not red."
        return Question(animation=scene, text=text, figure=fig, choices=choices, answer=ai, solution=sol, difficulty=1,
                        check=forced_check(choices, shapes, None, spot0,
                                           count=lambda c: sum(v != RED for v in c.values())))
    choices, ai = numeric_choices(red, red_mistakes(n, red), rng, lo=1)
    text = (intro(name) + f" {name} colours the outer ring of the pattern red."
            f"\n\nHow many regions does {name} colour red?")
    sol = why(n) + f" The picture has {n} regions, so {which}: {red} regions."
    return Question(animation=scene, text=text, figure=fig, choices=choices, answer=ai, solution=sol, difficulty=1,
                    check=forced_check(choices, shapes, RED, spot0))


@variant(difficulty=1, rungs=("aligned", "harder"),
         key_idea="Start at the region whose colour you know and go out region by region: a region touching two colours has only one left.")
def from_the_middle(rng, harder):
    """Start somewhere else: the small oval in the middle is red - how many regions are red?"""
    k = rng.choice([7, 8, 9] if harder else [4, 5, 6, 7])
    shapes = ovals(k)
    n = k + 1
    reds = [i for i in range(n) if (k - i) % 3 == 0]
    red = len(reds)
    outside = len(range(0, n, 3))
    name = rng.choice(NAMES)
    mistakes = [((n + 1) // 2, "colour every second region red, as if each region touched only the next one"),
                (red - 1, "forget to count the oval in the middle"), (1, "think the middle oval is the only red one")]
    if outside != red:
        mistakes.append((outside, "start from the outer ring instead of from the middle"))
    choices, ai = numeric_choices(red, mistakes, rng, lo=1)
    text = (intro(name) + f" {name} colours the small oval in the middle red."
            f"\n\nHow many regions does {name} colour red?")
    inner = [ORD[k - i] for i in reversed(reds)]
    inner = ", ".join(inner[:-1]) + " and " + inner[-1]
    sol = ("Go from the middle out: every region touches the two regions just inside it. The middle oval is red, "
           "so the next two are blue and yellow, and the one after them touches both, so it is red again: red, "
           f"blue, yellow, red, ... Counting from the middle, the {inner} regions are red "
           f"{'(the outer ring too)' if 0 in reds else '(the outer ring is not)'}: {red} regions.")
    mid = shapes[-1][:2]
    scene = animate_ovals(shapes, inward=False)
    return Question(animation=scene, text=text, figure=figure(shapes, {k: "red"}, max_px=160), choices=choices, answer=ai,
                    solution=sol, difficulty=1, check=forced_check(choices, shapes, RED, [(mid, RED)]))


@variant(difficulty=1, rungs=("easier", "easier"),
         key_idea="With only two colours, the rings must take turns: each ring has the other colour than its neighbours.")
def two_colours_target(rng, harder):
    """Easier: a target of circles, only red and blue - each ring touches only its two neighbours."""
    n = rng.choice([8, 9, 10] if harder else [4, 5, 6, 7])
    shapes = rings(n)
    red = (n + 1) // 2
    name = rng.choice(NAMES)
    mistakes = [(n // 2, "count the blue regions"), (red - 1, "forget to count the outer ring"),
                (n, "count all the regions"), (1, "think the outer ring is the only red region")]
    choices, ai = numeric_choices(red, mistakes, rng, lo=1)
    text = (intro(name, k3=False, what="target") + f" {name} colours the outer ring red."
            f"\n\nHow many regions does {name} colour red?")
    sol = (f"Each ring touches only the ring outside it and the ring inside it, so the colours take turns: red, blue, "
           f"red, blue, ... from the outside in. There are {n} regions (the middle circle too), so {red} are red.")
    spot0 = (0, (-1 + shapes[1][3] * -1) / 2)
    scene = animate_target(shapes)
    return Question(animation=scene, text=text, figure=figure(shapes, max_px=170 if n >= 8 else 135), choices=choices, answer=ai, solution=sol,
                    difficulty=1, check=forced_check(choices, shapes, RED, [(spot0, RED)], k=2))


@variant(difficulty=2, rungs=("aligned", "harder"),
         key_idea="Start at the red ring and colour region by region: a region touching two colours has only one left.")
def which_is_red(rng, harder):
    """Five regions have letters: which one must be red like the outer ring? (harder: 9 ovals, and the red
    one is the oval in the middle)"""
    k = 9 if harder else rng.choice([6, 7])
    shapes = ovals(k)
    n = k + 1
    cols = pattern_colours(n, rng.choice([1, 2]))
    thick = [j for j in range(1, k + 1) if j <= 5 or j == k]       # bands wide enough for a letter
    reds = [j for j in thick if cols[j] == RED]
    if harder:
        reds = [k]                                                   # the oval in the middle (10 regions)
    good = rng.choice(reds)
    others = rng.sample([j for j in thick if cols[j] != RED], 4)
    marked = sorted(others + [good])
    letters = rng.sample(LABELS, 5)
    lab = dict(zip(marked, letters))
    name = rng.choice(NAMES)
    wrong = [(f"region {lab[j]}", "pick a region that touches the outer ring" if j <= 2 else
              "colour every second region red" if j % 2 == 0 else "lose count of the regions going inwards")
             for j in others]
    choices, ai = text_choices(f"region {lab[good]}", wrong, rng)
    text = (intro(name) + f" {name} colours the outer ring of the pattern red."
            f"\n\nWhich of the regions with a letter does {name} also colour red?")
    reds_all = [ORD[i] for i in range(n) if cols[i] == RED]
    sol = (why(n) + f" So the {', '.join(reds_all[:-1])} and {reds_all[-1]} regions from the outside are red. "
           f"Region {lab[good]} is the {ORD[good]} region from the outside.")
    spot_of = {f"region {lab[j]}": label_spot(shapes, j) for j in marked}
    spot0 = (0, label_spot(shapes, 0)[1])

    def solve():
        cs = all_colourings(len(shapes), touching(shapes), {top_shape(shapes, *spot0): RED})
        return cs
    lazy = Lazy(solve)

    def check(i):
        r = top_shape(shapes, *spot_of[choices[i]])
        return all(c[r] == RED for c in lazy())
    scene = animate_ovals(shapes)
    return Question(animation=scene, text=text, figure=figure(shapes, {**lab, 0: "red"}, max_px=200), choices=choices, answer=ai,
                    solution=sol,
                    difficulty=2, check=check)


# ------------------------------------------------------------------ another picture: a wheel
WHEEL_R1, WHEEL_R2 = 0.34, 0.74


def wheel_offset(n):
    return 90 + 180 / n            # spokes between the pieces, a piece straight up


def wheel_region(n, x, y):
    """0 = outer ring, 1 = middle circle, 2.. = the n pieces of the wheel (anticlockwise from the top one)."""
    r = math.hypot(x, y)
    if r >= 1:
        return None
    if r < WHEEL_R1:
        return 1
    if r >= WHEEL_R2:
        return 0
    a = (math.degrees(math.atan2(y, x)) - wheel_offset(n)) % 360
    return 2 + int(a // (360 / n))


def wheel_spot(n, piece):
    a = math.radians(wheel_offset(n) + (piece + 0.5) * 360 / n)
    r = (WHEEL_R1 + WHEEL_R2) / 2
    return r * math.cos(a), r * math.sin(a)


def wheel_pic(n, labels):
    """labels = {piece number: text}; 'red' is written in the outer ring."""
    f = Fig(2, 2, max_px=150, margin=6)
    c = f.p(1, 1)
    for r, w in ((1, 1.6), (WHEEL_R2, 1.0)):
        f.d.add(Ellipse(c[0], c[1], r * f.scale, r * f.scale, fillColor=colors.white, strokeColor=colors.black,
                        strokeWidth=w))
    for i in range(n):
        a = math.radians(wheel_offset(n) + i * 360 / n)
        f.line((1 + WHEEL_R1 * math.cos(a), 1 + WHEEL_R1 * math.sin(a)),
               (1 + WHEEL_R2 * math.cos(a), 1 + WHEEL_R2 * math.sin(a)), width=1.0)
    f.d.add(Ellipse(c[0], c[1], WHEEL_R1 * f.scale, WHEEL_R1 * f.scale, fillColor=colors.white,
                    strokeColor=colors.black, strokeWidth=1.0))
    f.text(1, 1 - (1 + WHEEL_R2) / 2, "red", size=9)
    for piece, txt in labels.items():
        x, y = wheel_spot(n, piece)
        f.text(1 + x, 1 + y, txt, size=9, italic=True)
    return f.drawing()


@variant(difficulty=2, rungs=("aligned", "harder"),
         key_idea="The middle touches every piece, so the pieces around it share the other two colours, taking turns.")
def wheel(rng, harder):
    """A different picture: a wheel inside a ring. The pieces take turns, and the middle touches every piece."""
    n = rng.choice([10, 12] if harder else [4, 6, 8])
    name = rng.choice(NAMES)
    p = rng.randrange(n)
    pc = rng.choice([1, 2])
    ask = rng.choice([RED, 1, 2, 1, 2])
    count = 2 if ask == RED else n // 2
    if ask == RED:
        mistakes = [(1, "forget that the middle circle must be red too"), (n // 2, "count every second piece")]
    else:
        mistakes = [(n, "count all the pieces"), (n // 2 + 1, "count the middle circle too"),
                    (n // 2 - 1, "forget piece P" if ask == pc else "forget one of the pieces")]
    choices, ai = numeric_choices(count, mistakes, rng, lo=1)
    text = (intro(name, what="picture") + f" {name} colours the outer ring red and piece P {COLOURS[pc]}."
            f"\n\nHow many regions does {name} colour {COLOURS[ask]}?")
    other = COLOURS[3 - pc]
    sol = (f"Every piece of the wheel touches the red outer ring, so the pieces are blue and yellow, taking turns "
           f"round the wheel: {n // 2} {COLOURS[pc]} (like P) and {n // 2} {other}. The middle circle touches blue and "
           f"yellow pieces, so it is red. " + ("Red: the outer ring and the middle, 2 regions." if ask == RED else
                                                f"{cap(COLOURS[ask])}: {n // 2} regions."))

    def where(x, y):
        return wheel_region(n, x, y)
    fixed = [((0, -(1 + WHEEL_R2) / 2), RED), (wheel_spot(n, p), pc)]
    scene = animate_wheel(n, p, pc, ask)
    return Question(animation=scene, text=text, figure=wheel_pic(n, {p: "P"}), choices=choices, answer=ai, solution=sol,
                    difficulty=2, check=forced_check(choices, None, ask, fixed, n=n + 2, where=where))


@variant(difficulty=3,
         key_idea="Find how the colours repeat in the small picture, then follow the same pattern in the bigger one.")
def bigger_pattern(rng, harder):
    """Twist: a picture of a small pattern, then the question about the same pattern with many more ovals."""
    small = 4
    shapes = ovals(small)
    k = rng.choice(list(range(15, 25)) if harder else list(range(9, 15)))
    n = k + 1
    red = len(range(0, n, 3))
    name = rng.choice(NAMES)
    mistakes = red_mistakes(n, red) + [(n // 3, "divide the number of regions by 3")]
    mistakes = [m for m in mistakes if m[0] != 1]
    choices, ai = numeric_choices(red, mistakes, rng, lo=1)
    text = (f"This pattern has {small} ovals inside a big circle, taking turns: lower, upper, lower, upper. Each "
            f"oval is a bit smaller than the one before and sticks out of it.\n\n{name} draws a bigger pattern in "
            f"the same way, with {k} ovals inside the circle. " + intro(name, what="big pattern")
            + f" {name} colours the outer ring red.\n\nHow many regions of the big pattern does {name} colour red?")
    sol = (why(n) + f" The big pattern has {k} ovals and the outer ring: {n} regions. Red are regions 1, 4, 7, ... "
           f"from the outside, every third one up to {n}: {red} regions.")

    def chain_edges(m):   # the same rule as the small picture: each region touches the two before it
        return {(i - 1, i) for i in range(1, m)} | {(i - 2, i) for i in range(2, m)}

    def solve():
        small_ok = touching(shapes) == chain_edges(small + 1)    # the small picture really works like that
        cs = counts_of(all_colourings(n, chain_edges(n), {0: RED}), RED)
        return cs.pop() if small_ok and len(cs) == 1 else None
    lazy = Lazy(solve)
    scene = animate_bigger(shapes, k)
    return Question(animation=scene, text=text, figure=figure(shapes, max_px=130), choices=choices, answer=ai, solution=sol,
                    difficulty=3, check=lambda i: lazy() is not None and value_check(choices, lazy())(i))
