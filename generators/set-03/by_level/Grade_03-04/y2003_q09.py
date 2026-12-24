"""2003 Q9 - blue cubes hidden inside a red brick.

Original: Chris built the brick in the picture (5 long, 4 tall, 4 deep) from red
and blue cubes of the same size. The outside of the brick is completely red, but
all cubes inside are blue. How many blue cubes did Chris use?
A 12  B 24  C 36  D 40  E 48.
Inside: (5 - 2) x (4 - 2) x (4 - 2) = 3 x 2 x 2 = 12.  Answer: A.

Core skill: the hidden inside of a box is a smaller box - one cube thinner on each
of the two ends, so every side length drops by 2 (not by 1). Children subtract 1,
or count only what they see.
"""
from kangaroo import Question, anim, numeric_choices, value_check, variant
from kangaroo.cubeanim import start_apart
from kangaroo.cubes import DX, DY, buried, draw_cubes, exposed_faces
from kangaroo.solve import only

META = {
    "source": "set-03/by_level/Grade_03-04/2003 Q9",
    "skill": "Inside of a box of cubes: every length drops by 2; outside = total − inside",
    "topics": ["counting", "spatial", "geometry"],
    "keywords": ["cube counting", "hidden cubes inside"],
    "sticker": ("🎁", "Hidden cube hunter"),   # earned when this skill is solid (website)
    "version": 7,
}

NAMES = ["Chris", "Mia", "Leo", "Sara", "Tom", "Nina"]


def box(a, b, c):
    """a long, b deep, c tall."""
    return {(x, y, z) for x in range(a) for y in range(b) for z in range(c)}


def _dims(rng, harder):
    lo, hi = (4, 6) if harder else (3, 5)
    while True:
        a, b, c = (rng.randint(lo, hi) for _ in range(3))
        if (a - 2) * (b - 2) * (c - 2) >= 1 and not a == b == c == 3:
            return a, b, c


def _pic(a, b, c):
    return draw_cubes(box(a, b, c), scale={5: 13, 6: 11}.get(max(a, b, c), 13 if max(a, b, c) < 5 else 9))


def _slab(cells, tints):
    """The cubes as anim shapes, drawn like draw_cubes (front, top and right faces; far rows first)."""
    P = lambda x, y, z: (x + DX * y, z + DY * y)                                       # noqa: E731
    out = []
    for x, y, z in sorted(cells, key=lambda c: (-c[1], c[0], c[2])):
        for gone, pts, tint in (
                ((x + 1, y, z), [P(x + 1, y, z), P(x + 1, y + 1, z), P(x + 1, y + 1, z + 1), P(x + 1, y, z + 1)], 2),
                ((x, y, z + 1), [P(x, y, z + 1), P(x + 1, y, z + 1), P(x + 1, y + 1, z + 1), P(x, y + 1, z + 1)], 1),
                ((x, y - 1, z), [P(x, y, z), P(x + 1, y, z), P(x + 1, y, z + 1), P(x, y, z + 1)], 0)):
            if gone not in cells:
                out.append(anim.poly(pts, fill=tints[tint], width=1))
    return out


RED, BLUE = ("#f08a80", "#f7b3ab", "#cf6459"), ("#6fa8f0", "#a5caf8", "#4a80c8")


def animate(a, b, c, layers=1, red=False):
    """Take the red cubes off, side by side, until the blue box is left."""
    sc = anim.Scene(a + DX * b, c + DY * b, scale=min(34, 330 / (max(a, c) + DX * b)), margin=44)
    parts, order_front = [], []
    lo, hi = (0, 0, 0), (a, b, c)
    cells = lambda x0, x1, y0, y1, z0, z1: {(x, y, z) for x in range(x0, x1) for y in range(y0, y1)      # noqa: E731
                                            for z in range(z0, z1)}
    for n in range(layers):                                   # drawn first = furthest away
        x0, y0, z0 = (v + n for v in lo)
        x1, y1, z1 = (v - n for v in hi)
        i0, i1, j0, j1 = y0 + 1, y1 - 1, z0 + 1, z1 - 1
        parts += [(f"back{n}", cells(x0, x1, y1 - 1, y1, z0, z1)), (f"bottom{n}", cells(x0, x1, i0, i1, z0, z0 + 1)),
                  (f"left{n}", cells(x0, x0 + 1, i0, i1, j0, j1))]
        order_front = [(f"right{n}", cells(x1 - 1, x1, i0, i1, j0, j1)), (f"top{n}", cells(x0, x1, i0, i1, z1 - 1, z1)),
                       (f"front{n}", cells(x0, x1, y0, y0 + 1, z0, z1))] + order_front
    inside = cells(layers, a - layers, layers, b - layers, layers, c - layers)
    for name, part in parts:
        sc.actor(name, _slab(part, RED))
    sc.actor("blue", _slab(inside, BLUE))
    for name, part in order_front:
        sc.actor(name, _slab(part, RED))
    total, blue = a * b * c, len(inside)
    assert sum(len(p) for _, p in parts + order_front) + blue == total
    sc.step(f"The brick is {a} long, {b} deep and {c} tall, "
            + ("with two layers of red cubes on every side" if layers == 2 else "red outside and blue inside")
            + ". Let's take the red cubes off, side by side.")
    for n in range(layers):
        again = "The next red layer: the" if n else "The"
        off = lambda name, dx, dy: anim.move(f"{name}{n}", by=(dx, dy), o=0)                  # noqa: E731, B023
        sc.step(f"{again} front and the back come off. Deep: {b - 2 * n} − 2 = {b - 2 * n - 2}.",
                [off("front", -1.2, -1)], [off("back", 1.2, 1)])
        sc.step(f"The top and the bottom come off. Tall: {c - 2 * n} − 2 = {c - 2 * n - 2}.",
                [off("top", 0, 1.3)], [off("bottom", 0, -1.3)])
        sc.step(f"The left and the right come off. Long: {a - 2 * n} − 2 = {a - 2 * n - 2}.",
                [off("left", -1.5, 0), off("right", 1.5, 0)])
    k = 2 * layers
    say = f"Only the blue cubes are left: {a - k} × {b - k} × {c - k} = {blue}."
    if red:
        say += f" All the cubes were {a} × {b} × {c} = {total}, so red: {total} − {blue} = {total - blue}."
    sc.step(say)
    return sc.data


def animate_painted(n, k, ans):
    """Pull the painted cube apart and keep only the small cubes with k painted faces."""
    s = start_apart(n)
    keep = [p for p in s.parts if s.painted(p) == k]
    assert s.count(keep) == ans
    m = n - 2
    where, sums = {
        3: ("3 painted faces: these small cubes sit at the corners.", "A cube always has 8 corners: 4 at the top and 4 at the bottom."),
        2: ("2 painted faces: these small cubes sit on the edges, between two corners.",
            f"Without its 2 corners, an edge has {n} - 2 = {m}. There are 12 edges: 12 × {m} = {ans}."),
        1: ("1 painted face: these small cubes sit in the middle of each side.", f"The middle of one side is {m} × {m} = {m * m}. There are 6 sides: 6 × {m * m} = {ans}."),
        0: ("No paint: these small cubes are inside, where no paint reaches.", f"Every length is 2 shorter inside: {m} × {m} × {m} = {ans}.")}[k]
    s.sc.step(where, s.only(keep))
    s.sc.step(sums)
    s.sc.ending(f"{n} {k}")
    return s.sc.data


def animate_deep(a, b, c):
    """Put blue layers one behind the other until all blue cubes are used, then the red front and back."""
    out = 1.2
    sc = anim.Scene(a + DX * b + 2 * out, c + DY * b + 2 * out, scale=min(34, 330 / (a + DX * b + 2 * out)), margin=12)
    at = {"x": out, "y": out}
    layer = lambda y: {(x, y, z) for x in range(1, a - 1) for z in range(1, c - 1)}                                      # noqa: E731
    wall = lambda y: {(x, y, z) for x in range(a) for z in range(c)}                                                     # noqa: E731
    sc.actor("back", _slab(wall(b - 1), RED), x=out + 0.8, y=out + 0.7, o=0)
    for y in range(b - 2, 0, -1):
        sc.actor(f"b{y}", _slab(layer(y), BLUE), **at, o=0)
    sc.actor("front", _slab(wall(0), RED), x=out - 0.9, y=out - 0.8, o=0)
    one, inner = (a - 2) * (c - 2), (a - 2) * (b - 2) * (c - 2)
    sc.step(f"The brick is {a} long and {c} tall. The blue part inside is 2 shorter each way: {a - 2} long and {c - 2} tall. "
            f"One blue layer has {a - 2} × {c - 2} = {one} cubes.", [anim.move("b1", o=1)])
    for y in range(2, b - 1):
        sc.step(f"One more blue layer behind it: {y} × {one} = {one * y} blue cubes.", [anim.move(f"b{y}", o=1)])
    k = b - 2
    sc.step(f"All {inner} blue cubes are used now. That makes {k} blue layer{'' if k == 1 else 's'}.")
    sc.step(f"Add the red layer at the back and the red layer at the front: {k} + 2 = {b}. The brick is {b} deep.",
            [anim.move("back", o=1)], [anim.move("front", o=0.45)])
    return sc.data


def _dims_text(a, b, c):
    return f"{a} cubes long, {b} cubes deep and {c} cubes tall"


@variant(difficulty=1,
         key_idea="The inside is a smaller box: take one cube off at both ends of every length, so each length drops by 2.")
def blue_inside(rng, harder):
    """The original."""
    a, b, c = _dims(rng, harder)
    name = rng.choice(NAMES)
    ans = (a - 2) * (b - 2) * (c - 2)
    text = (f"{name} built this brick ({_dims_text(a, b, c)}) from red and blue cubes of the same "
            f"size. Every cube you can see from the outside (also from below and behind) is red, and all the "
            f"cubes inside are blue.")
    after = f"How many blue cubes did {name} use?"
    sol = (f"Take away one layer on every side: the inside is {a - 2} × {b - 2} × {c - 2} = {ans}.")
    mistakes = [((a - 1) * (b - 1) * (c - 1), "take away only 1 from each length"),
                (a * b * c - ans, "count the red cubes instead of the blue ones"),
                ((a - 2) * (b - 2), "count only one layer of the inside"), ((a - 2) * (c - 2), "count only one layer of the inside"), ((b - 2) * (c - 2), "count only one layer of the inside"),
                (a * b * c - a * b * 2, "take away only the top and bottom layers"), (a * b * c, "count all the cubes"),
                ((a - 2) + (b - 2) + (c - 2), "add the inside lengths instead of multiplying them")]
    choices, ai = numeric_choices(ans, mistakes, rng, lo=1)
    return Question(text=text, figure=_pic(a, b, c), after_figure=after, choices=choices, answer=ai,
                    solution=sol,
                    check=value_check(choices, buried(box(a, b, c))), animation=animate(a, b, c))


@variant(difficulty=1,
         key_idea="Count all the cubes, then take away the blue box inside, whose lengths are each 2 shorter.")
def red_outside(rng, harder):
    """How many red cubes are on the outside?"""
    a, b, c = _dims(rng, harder)
    name = rng.choice(NAMES)
    total = a * b * c
    inner = (a - 2) * (b - 2) * (c - 2)
    ans = total - inner
    text = (f"{name} built this brick ({_dims_text(a, b, c)}) from red and blue cubes of the same "
            f"size. Every cube you can see from the outside (also from below and behind) is red. "
            f"All the cubes inside are blue.")
    after = f"How many red cubes did {name} use?"
    sol = (f"All cubes: {a} × {b} × {c} = {total}. Blue inside: {a - 2} × {b - 2} × {c - 2} = {inner}. "
           f"Red: {total} − {inner} = {ans}.")
    mistakes = [(2 * (a * b + b * c + a * c), "count the squares on all six faces, so edge cubes count more than once"),
                (total - (a - 1) * (b - 1) * (c - 1), "take away only 1 from each length for the inside"),
                (total, "count all the cubes"), (inner, "count the blue cubes instead of the red ones"),
                (a * c + b * c + a * b, "count the squares on only three faces"),
                (a * b + b * c + a * c - a - b - c + 1, "count only the cubes you can see")]
    choices, ai = numeric_choices(ans, mistakes, rng, lo=1)
    return Question(text=text, figure=_pic(a, b, c), after_figure=after, choices=choices, answer=ai,
                    solution=sol,
                    check=value_check(choices, len(box(a, b, c)) - buried(box(a, b, c))),
                    animation=animate(a, b, c, red=True))


@variant(difficulty=2,
         key_idea="Sort the small cubes by where they sit: the corners, the edges, the middle of the faces, and the inside.")
def painted(rng, harder):
    """A big cube is dipped in paint and cut up: how many small cubes have k painted faces?"""
    n = rng.choice([4, 5] if harder else [3, 4])
    k = rng.choice([0, 1, 2, 3])
    name = rng.choice(NAMES)
    counts = {3: 8, 2: 12 * (n - 2), 1: 6 * (n - 2) ** 2, 0: (n - 2) ** 3}
    ans = counts[k]
    what = {0: "no paint at all", 1: "paint on exactly one face", 2: "paint on exactly two faces",
            3: "paint on exactly three faces"}[k]
    where = {0: "they are the cubes inside",
             1: f"they are in the middle of each face: 6 × {n - 2} × {n - 2}",
             2: f"they are on the edges but not at the corners: 12 × {n - 2}",
             3: "they are the corners, and a cube always has 8 corners"}[k]
    text = (f"{name} glued {n * n * n} small cubes into a big {n} × {n} × {n} cube (like the picture) "
            f"and painted the whole outside of it, also the bottom. Then the big cube falls apart.")
    after = f"How many small cubes have {what}?"
    tail = {0: f": {n - 2} × {n - 2} × {n - 2} = {ans}.", 1: f" = {ans}.", 2: f" = {ans}.", 3: "."}[k]
    sol = where[0].upper() + where[1:] + tail
    other = {0: "count the cubes with no paint", 1: "count the cubes with one painted face",
             2: "count the cubes with two painted faces", 3: "count the corner cubes"}
    mistakes = [(v, other[kk]) for kk, v in counts.items() if kk != k] + {
        0: [((n - 2) ** 2, "count only one layer of the inside"), ((n - 1) ** 3, "take away only 1 from each length"),
            (n ** 3 - 8, "take away only the corner cubes")],
        1: [(6 * (n - 2), "count only one row in the middle of each face"), ((n - 2) ** 2, "count the middle of only one face"),
            (6 * n * n, "count every square on the outside")],
        2: [(4 * (n - 2), "count only 4 of the 12 edges"), (6 * (n - 2), "count only 6 of the 12 edges"), (12 * n, "count the corners on the edges too"),
            (12 * (n - 1), "take only one corner off each edge")],
        3: [(4, "count only the top corners"), (12, "count the edges instead of the corners"), (6, "count one corner for each face")]}[k]
    choices, ai = numeric_choices(ans, mistakes, rng, lo=0)
    return Question(text=text, figure=_pic(n, n, n), after_figure=after, choices=choices, answer=ai,
                    solution=sol,
                    check=value_check(choices, sum(exposed_faces(q, box(n, n, n)) == k for q in box(n, n, n))),
                    animation=animate_painted(n, k, ans))


@variant(difficulty=2,
         key_idea="The blue inside is 2 shorter in every direction: find how many blue layers there are, then add the red ones at both ends.")
def how_deep(rng, harder):
    """Reverse: the number of blue cubes is known - how deep is the brick?"""
    a = rng.randint(4, 7 if harder else 6)
    c = rng.randint(3, 5)
    b = rng.randint(3, 6 if harder else 5)
    inner = (a - 2) * (b - 2) * (c - 2)
    name = rng.choice(NAMES)
    text = (f"{name} builds a brick {a} cubes long and {c} cubes tall from red and blue cubes. The "
            f"cubes you can see from the outside (also from below and behind) are red and all the cubes inside are blue. {name} used exactly "
            f"{inner} blue cubes.")
    after = "How many cubes deep is the brick?"
    sol = (f"The blue inside is {a - 2} long and {c - 2} tall, so one layer of it has "
           f"{a - 2} × {c - 2} = {(a - 2) * (c - 2)} cubes. {inner} ÷ {(a - 2) * (c - 2)} = {b - 2} "
           f"layer{'' if b - 2 == 1 else 's'} of blue, plus the red front and back: {b}.")
    lay = (a - 2) * (c - 2)
    mistakes = [(b - 2, "give only the blue layers"), (b - 1, "add only one red layer"),
                (inner // (a * c) if inner % (a * c) == 0 else -1, "divide by a whole layer of the brick, not the blue part"),
                (lay, "give the size of one blue layer"), (inner, "give the number of blue cubes")]
    choices, ai = numeric_choices(b, mistakes, rng, lo=1)
    return Question(text=text, after_figure=after, choices=choices, answer=ai, solution=sol,
                    check=value_check(choices, only(d for d in range(1, 30) if buried(box(a, d, c)) == inner)),
                    animation=animate_deep(a, b, c))


@variant(difficulty=3,
         key_idea="With two red layers on every side, each length loses 2 cubes at each end, so it drops by 4.")
def thick_wall(rng, harder):
    """Twist: the red outside is two cubes thick."""
    lo, hi = (6, 8) if harder else (6, 7)
    a, b, c = (rng.randint(lo, hi) for _ in range(3))
    name = rng.choice(NAMES)
    ans = (a - 4) * (b - 4) * (c - 4)
    text = (f"{name} builds a brick {_dims_text(a, b, c)} from red and blue cubes.\n"
            f"- All the cubes you can see from the outside are red.\n"
            f"- The cubes just below them are <b>also</b> red, so on every side (top, bottom, front, "
            f"back, left and right) there are two layers of red cubes.\n"
            f"- All the other cubes, in the middle, are blue.")
    after = "How many blue cubes are there?"
    sol = (f"Each length loses two red cubes at each end, so it drops by 4: "
           f"{a - 4} × {b - 4} × {c - 4} = {ans}.")
    mistakes = [((a - 2) * (b - 2) * (c - 2), "take away only one red layer on each side"),
                ((a - 3) * (b - 3) * (c - 3), "take 3 off each length instead of 4"),
                ((a - 4) * (b - 4), "count only one layer of the blue"), (a * b * c - ans, "count the red cubes instead of the blue ones"),
                (a * b * c, "count all the cubes")]
    choices, ai = numeric_choices(ans, mistakes, rng, lo=1)
    return Question(text=text, figure=_pic(a, b, c), after_figure=after,
                    choices=choices, answer=ai, solution=sol,
                    check=value_check(choices, buried(box(a, b, c), 2)), animation=animate(a, b, c, layers=2))
