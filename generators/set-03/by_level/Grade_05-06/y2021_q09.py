"""2021 Q9 (Canada, Grade 5-6) - pieces that fell off a block of orange and white storeys.

Original: In image 1, the cuboid is built only from the pieces in image 2 [an orange piece, two cubes long, and a
white cube]. Two storeys are white, two are orange. [The block is 6 cubes wide, 4 deep and 4 storeys high: white,
orange, white, orange from the bottom.] How many orange and white pieces fell off of the block if the formation in
image 3 was formed?
(A) 7 orange, 8 white (B) 8 orange, 7 white (C) 7 orange, 6 white (D) 6 orange, 8 white (E) 6 orange, 6 white
Answer (given by the parent): A.

Core skill: go storey by storey and count the gaps from the front to the first piece that is still there, one row
of pieces at a time. Traps: mixing up the two colours, counting a long orange piece as two, forgetting the
missing pieces of the lower storeys or the ones further back.

`check` works with single cubes: every cube of the full block that is not in the second picture is counted (two
orange cubes = one piece). `visible` makes sure the first piece still there can be seen in every row.

Grade 5-6 question for grade 4 kids: no step is harder than the original (parent, 2026-12-12).
"""
from reportlab.lib import colors

from kangaroo import Fig, Question, anim, variant
from kangaroo.choices import numeric_choices, text_choices, value_check
from kangaroo.figures import row

META = {
    "source": "set-03/by_level/Grade_05-06/2021 Q9",
    "skill": "Go storey by storey: in each row of pieces, count from the front how many are missing before the first "
             "piece that is still there",
    "topics": ["counting", "spatial", "geometry"],
    "keywords": ["fallen pieces", "orange and white block", "storey by storey"],
    "sticker": ("🚜", "Block rescuer"),   # earned when this skill is solid (website)
    "rungs": ("easier", "easier", "aligned", "aligned"),
    "version": 2,
}

DX, DY = 0.45, 0.38
FILL = {"O": (colors.Color(0.93, 0.5, 0.13), colors.Color(0.97, 0.66, 0.36), colors.Color(0.7, 0.34, 0.05)),
        "W": (colors.white, colors.Color(0.95, 0.95, 0.95), colors.Color(0.8, 0.8, 0.8))}
LEN = {"O": 2, "W": 1}


class Block:
    """storeys from the bottom up ("WOWO"); miss[s][x] = cubes missing from the front in cube column x."""

    def __init__(self, storeys, w, d, miss=None):
        self.storeys, self.w, self.d = storeys, w, d
        self.miss = miss or [[0] * w for _ in storeys]

    def there(self, x, y, z):
        return 0 <= x < self.w and 0 <= y < self.d and 0 <= z < len(self.storeys) and y >= self.miss[z][x]

    def fallen(self, colour, storeys=None):
        """Pieces missing, row by row."""
        return sum(self.miss[s][x] for s, c in enumerate(self.storeys) if c == colour
                   and (storeys is None or s in storeys) for x in range(0, self.w, LEN[c]))

    def fallen_cubes(self, colour):
        """Pieces missing, cube by cube (for the check)."""
        n = sum(1 for z, c in enumerate(self.storeys) if c == colour for x in range(self.w) for y in range(self.d)
                if not self.there(x, y, z))
        return n // LEN[colour]

    def seen(self, x, s):
        """How much of the front of the first cube still there in column x of storey s can be seen (0..1)."""
        y, hits = self.miss[s][x], 0
        pts = [(a, b) for a in (0.1, 0.3, 0.5, 0.7, 0.9) for b in (0.1, 0.3, 0.5, 0.7, 0.9)]
        for a, b in pts:
            blocked = any(self.there(int(x + a + DX * t), int(y - t), int(s + b + DY * t))
                          for t in (k * 0.05 + 0.01 for k in range(int(y / 0.05))))
            hits += not blocked
        return hits / len(pts)

    def visible(self):
        return all(self.seen(x, s) >= 0.3 for s in range(len(self.storeys)) for x in range(self.w))

    def draw(self, scale, caption):
        W, H = self.w + DX * self.d, len(self.storeys) + DY * self.d
        f = Fig(W, H + 1.2, scale=scale, margin=4)
        P = lambda x, y, z: (x + DX * y, 1.2 + z + DY * y)
        for y in range(self.d - 1, -1, -1):
            for z, c in enumerate(self.storeys):
                n = LEN[c]
                for x in range(0, self.w, n):
                    if self.there(x, y, z):
                        piece(f, P, x, y, z, c)
        f.text(self.w / 2, 0.4, caption, size=10)
        return f.drawing()


def piece(f, P, x, y, z, c):
    n, (front, top, side) = LEN[c], FILL[c]
    f.poly([P(x + n, y, z), P(x + n, y + 1, z), P(x + n, y + 1, z + 1), P(x + n, y, z + 1)], fill=side, width=0.6)
    f.poly([P(x, y, z + 1), P(x + n, y, z + 1), P(x + n, y + 1, z + 1), P(x, y + 1, z + 1)], fill=top, width=0.6)
    f.poly([P(x, y, z), P(x + n, y, z), P(x + n, y, z + 1), P(x, y, z + 1)], fill=front, width=0.6)


def pieces(scale, kinds):
    f = Fig(3.2, 3.6 if len(kinds) == 2 else 2.4, scale=scale, margin=4)
    for i, c in enumerate(kinds):
        piece(f, lambda x, y, z: (0.3 + x + DX * y, 1.2 + 1.8 * i + z + DY * y), 0, 0, 0, c)
    f.text(1.5, 0.4, "pieces", size=10)
    return f.drawing()


def break_block(rng, storeys, w, d, lo, hi, depth):
    """Take pieces away from the front so that everything stands and every gap can be seen."""
    while True:
        miss, below = [], [0] * w
        for s, c in enumerate(storeys):
            n, line = LEN[c], []
            for x in range(0, w, n):
                m = max(below[x:x + n])
                m += rng.choice([0, 0, 1] if s == 0 else [0, 1, 1, 2])
                line += [min(m, depth)] * n
            miss.append(line)
            below = line
        b = Block(storeys, w, d, miss)
        total = sum(b.fallen(c) for c in set(storeys))
        if lo <= total <= hi and all(b.fallen(c) for c in set(storeys)) and b.visible():
            return b


def pictures(b, scale):
    kinds = [c for c in "OW" if c in b.storeys]
    return row([Block(b.storeys, b.w, b.d).draw(scale, "image 1"), pieces(scale, kinds), b.draw(scale, "image 2")], 12)


def by_storey(b, colour):
    """'3 + 4' = missing pieces of this colour, from the top storey down."""
    ns = [b.fallen(colour, [s]) for s in reversed(range(len(b.storeys))) if b.storeys[s] == colour]
    return " + ".join(map(str, ns)) + (f" = {sum(ns)}" if len(ns) > 1 else "")


def pair(o, w):
    return f"{o} orange, {w} white"


def pair_choices(b, rng):
    o, w = b.fallen("O"), b.fallen("W")
    wrong = [(pair(w, o), "mix up the two colours")]
    if o:
        wrong.append((pair(2 * o, w), "count each long orange piece as two pieces"))
    for c, name in (("O", "orange pieces"), ("W", "white cubes")):
        ss = [s for s, k in enumerate(b.storeys) if k == c]
        if len(ss) > 1 and b.fallen(c, ss[:-1]):
            top = b.fallen(c, ss[-1:])
            wrong.append((pair(top, w) if c == "O" else pair(o, top),
                          f"forget the {name} missing from the lower storey"))
        first = sum(b.miss[s][x] > 0 for s in ss for x in range(0, b.w, LEN[c]))
        if first < b.fallen(c):
            wrong.append((pair(first, w) if c == "O" else pair(o, first),
                          f"count only the {name} missing from the front row"))
    wrong += [(pair(o, w + 1), "count one white cube too many"), (pair(o + 1, w), "count one orange piece too many"),
              (pair(o, w - 1), "miss one white cube"), (pair(o - 1, w), "miss one orange piece")]
    seen = {}
    for t, lab in wrong:
        if t != pair(o, w):
            seen.setdefault(t, lab)
    return text_choices(pair(o, w), list(seen.items())[:5], rng)


def pair_check(b, choices):
    return lambda i: choices[i] == pair(b.fallen_cubes("O"), b.fallen_cubes("W"))


# ---------------------------------------------------------------- the animation (practice website)
BACK_AGAIN = ("#7db7ee", "#b9d9f7", "#4d8cc9")


def _shapes(x, y, z, c, tints):
    n = LEN[c]
    P = lambda a, b, d: (a + DX * b, d + DY * b)                                                                       # noqa: E731
    front, top, side = tints
    return [anim.poly([P(x + n, y, z), P(x + n, y + 1, z), P(x + n, y + 1, z + 1), P(x + n, y, z + 1)], fill=side, width=1),
            anim.poly([P(x, y, z + 1), P(x + n, y, z + 1), P(x + n, y + 1, z + 1), P(x, y + 1, z + 1)], fill=top, width=1),
            anim.poly([P(x, y, z), P(x + n, y, z), P(x + n, y, z + 1), P(x, y, z + 1)], fill=front, width=1)]


def animate_back(b, end=None):
    """Put the missing pieces back (blue), storey by storey from the bottom."""
    tint = {"O": ("#ee8021", "#f7a85c", "#b3570d"), "W": ("#ffffff", "#f2f2f2", "#cccccc")}
    W, H = b.w + DX * b.d, len(b.storeys) + DY * b.d
    sc = anim.Scene(W, H, scale=min(48, 420 / W), margin=52)
    gone, run = {s: [] for s in range(len(b.storeys))}, []

    def flush():
        if run:
            sc.actor(f"r{len(sc.data['actors'])}", [q for s in run for q in s])
            run.clear()
    for y in range(b.d - 1, -1, -1):
        for z, c in enumerate(b.storeys):
            for x in range(0, b.w, LEN[c]):
                if b.there(x, y, z):
                    run.append(_shapes(x, y, z, c, tint[c]))
                else:
                    flush()
                    gone[z].append((y, sc.actor(f"g{x}_{y}_{z}", _shapes(x, y, z, c, BACK_AGAIN), x=-0.9, y=-0.76, o=0)))
    flush()
    sc.step("Some pieces fell off at the front. Let's put them back (blue), one storey at a time, from the bottom up.")
    count = {"O": [], "W": []}
    for z, c in enumerate(b.storeys):
        names = [a for _, a in sorted(gone[z], key=lambda g: -g[0])]
        count[c].append(len(names))
        what = {"O": "long orange piece", "W": "white cube"}[c] + ("" if len(names) == 1 else "s")
        storey = "The bottom storey" if z == 0 else "The top storey" if z == len(b.storeys) - 1 else "The next storey"
        if names:
            sc.step(f"{storey}: {len(names)} {what} {'was' if len(names) == 1 else 'were'} missing.", *[[anim.move(a, x=0, y=0, o=1)] for a in names], ms=420)
        else:
            sc.step(f"{storey}: nothing is missing.")
    assert all(sum(count[c]) == b.fallen(c) for c in count)
    add = lambda v: f"{' + '.join(map(str, v))} = {sum(v)}" if len(v) > 1 else str(sum(v))                             # noqa: E731
    say = " ".join(f"{name}: {add(count[c])}." for c, name in (("O", "Orange pieces"), ("W", "White cubes")) if count[c])
    if end == "sum":
        o, w = b.fallen("O"), b.fallen("W")
        say += f" Altogether {o} + {w} = {o + w}."
    sc.step(say)
    return sc.data


def one_colour(rng, storeys, w, d, lo, hi, noun, who):
    while True:
        b = break_block(rng, storeys, w, d, lo, hi, d - 1)
        c = storeys[0]
        n = b.fallen(c)
        top = len(storeys) - 1
        first = sum(m > 0 for line in b.miss for m in line[::LEN[c]])
        mist = [(first, "count only the pieces missing from the front row"),
                (b.fallen(c, [top]), "count only the pieces missing from the top storey"),
                (b.fallen(c, [0]), "count only the pieces missing from the bottom storey"),
                (n + 1, "count one piece too many"), (n + 2, "count two pieces too many"), (n - 1, "miss one piece"),
                (len(storeys) * d * w // LEN[c] - n, "count the pieces that are still there")]
        if c == "O":
            mist.append((2 * n, "count each long piece as two pieces"))
        mist = [(v, t) for v, t in mist if v > 0]
        if len({v for v, _ in mist} - {n}) >= 4:
            break
    choices, ai = numeric_choices(n, mist, rng)
    text = (f"The block in image 1 is built from {noun}. Then some pieces fell off, and the block looked like image 2."
            f"\n\nHow many {who} fell off?")
    sol = (f"Count the gaps storey by storey, from the front to the first piece that is still there. From the top "
           f"storey down: {by_storey(b, c)} pieces fell off.")
    scene = animate_back(b)
    return Question(text=text, animation=scene,
                    figure=pictures(b, 17), choices=choices, answer=ai, solution=sol,
                    check=value_check(choices, b.fallen_cubes(c)))


# ---------------------------------------------------------------- easier variants
@variant(difficulty=1, key_idea="Count the gaps one storey at a time, from the front to the first cube still there.")
def white_cubes(rng, harder):
    """Two storeys of white cubes only."""
    return one_colour(rng, "WW", 4 if not harder else 5, 3, 3, 8 if not harder else 10, "white cubes", "cubes")


@variant(difficulty=1, key_idea="Each long piece counts once: count the gaps between the pieces, one storey at a time.")
def orange_bricks(rng, harder):
    """Two storeys of long orange pieces only."""
    return one_colour(rng, "OO", 6, 3 if not harder else 4, 3, 7, "orange pieces that are two cubes long",
                      "orange pieces")


@variant(difficulty=2, key_idea="Count the gaps in the orange storey first, then the gaps in the white storey.")
def two_storeys(rng, harder):
    """One orange and one white storey."""
    b = break_block(rng, "WO", 6, 3 if not harder else 4, 4, 9, 2)
    choices, ai = pair_choices(b, rng)
    text = ("The block in image 1 is built from long orange pieces and white cubes. One storey is white, one is orange. "
            "Then some pieces fell off, and the block looked like image 2.\n\nHow many orange and white pieces fell off?")
    sol = (f"Orange storey: {b.fallen('O')} missing. White storey: {b.fallen('W')} missing. "
           f"So it is {pair(b.fallen('O'), b.fallen('W'))}.")
    scene = animate_back(b)
    return Question(text=text, animation=scene,
                    figure=pictures(b, 17), choices=choices, answer=ai, solution=sol,
                    check=pair_check(b, choices))


# ---------------------------------------------------------------- aligned variants
@variant(difficulty=3, key_idea="Go from the top storey down and count the gaps of each storey, keeping the two colours apart.")
def contest(rng, harder):
    """The contest question: 4 storeys, 6 wide, 4 deep."""
    b = break_block(rng, "WOWO", 6, 4, 9, 16, 3)
    choices, ai = pair_choices(b, rng)
    text = ("In image 1, the cuboid is built only from long orange pieces and white cubes. Two storeys are white, two "
            "are orange.\n\nHow many orange and white pieces fell off the block if the formation in image 2 was formed?")
    sol = (f"Count the gaps storey by storey, from the top down. Orange: {by_storey(b, 'O')}. White: "
           f"{by_storey(b, 'W')}. So {pair(b.fallen('O'), b.fallen('W'))} pieces fell off.")
    scene = animate_back(b)
    return Question(text=text, animation=scene,
                    figure=pictures(b, 17), choices=choices, answer=ai, solution=sol,
                    check=pair_check(b, choices))


@variant(difficulty=3, key_idea="Count the gaps of every storey, keep the two colours apart, and then add them.")
def put_back(rng, harder):
    """Three storeys; how many pieces altogether must be put back?"""
    while True:
        b = break_block(rng, rng.choice(["OWO", "WOW"]), 6, 4, 8, 15, 3)
        o, w = b.fallen("O"), b.fallen("W")
        n = o + w
        top = len(b.storeys) - 1
        mist = [(2 * o + w, "count each long orange piece as two pieces"), (o, "count only the orange pieces"),
                (w, "count only the white cubes"), (n - b.fallen(b.storeys[0], [0]), "forget the bottom storey"),
                (n - b.fallen(b.storeys[top], [top]), "forget the top storey"),
                (n + 1, "count one piece too many"), (n + 2, "count two pieces too many"), (n - 1, "miss one piece")]
        mist = [(v, t) for v, t in mist if v > 0]
        if len({v for v, _ in mist} - {n}) >= 5:
            break
    choices, ai = numeric_choices(n, mist, rng)
    text = ("In image 1, the cuboid is built only from long orange pieces and white cubes. Some pieces fell off, and "
            "the formation in image 2 was left. Mia wants to build the cuboid of image 1 again.\n\nHow many pieces "
            "must she put back altogether?")
    sol = (f"Count the gaps storey by storey, from the top down. Orange: {by_storey(b, 'O')}. White: "
           f"{by_storey(b, 'W')}. Altogether {o} + {w} = {n} pieces.")
    scene = animate_back(b, "sum")
    return Question(text=text, animation=scene,
                    figure=pictures(b, 17), choices=choices, answer=ai, solution=sol,
                    check=value_check(choices, b.fallen_cubes("O") + b.fallen_cubes("W")))
