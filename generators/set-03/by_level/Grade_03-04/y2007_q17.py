"""2007 Q17 - a painted 3 x 3 x 3 cube is cut up: how many small cubes have 2 painted faces?

Original: A cube with side 3 cm is painted grey and cut into cubes with side 1 cm.
How many of the small cubes have exactly 2 faces painted?
A 4  B 6  C 8  D 10  E 12.  They sit on the edges, not at the corners: a cube
has 12 edges, with one such cube on each.  Answer: E.

Core skill: sorting the small cubes by where they sit - corners (3 painted
faces), edges without corners (2), middles of faces (1), inside (0) - and
counting each group with the cube's 8 corners, 12 edges and 6 faces.
"""
from kangaroo import Question, anim, numeric_choices, value_check, variant
from kangaroo.cubeanim import slab
from kangaroo.cubes import DX, DY, SIX, draw_cubes, painted_counts
from kangaroo.solve import only

META = {
    "source": "set-03/by_level/Grade_03-04/2007 Q17",
    "skill": "Painted cube cut up: corners 3 faces, edges 2, face middles 1, inside 0",
    "topics": ["counting", "spatial", "geometry"],
    "keywords": ["painted cube", "cube counting"],
    "sticker": ("🖌️", "Cube painter"),   # earned when this skill is solid (website)
    "version": 4,
}

WORD = {0: "no", 1: "exactly 1", 2: "exactly 2", 3: "exactly 3"}
WHERE = {3: "at the corners", 2: "on the edges, but not at the corners",
         1: "in the middle part of each face", 0: "inside, where no paint reaches"}


def block(a, b, c):
    return {(x, y, z) for x in range(a) for y in range(b) for z in range(c)}


def with_paint(cells, k, skip=()):
    """Answer checks: small cubes with exactly k faces on the outside (not counting directions in skip)."""
    return sum(sum((x + dx, y + dy, z + dz) not in cells for dx, dy, dz in SIX if (dx, dy, dz) not in skip) == k
               for x, y, z in cells)


def _pic(a, b, c):
    return draw_cubes(block(a, b, c), scale=13 if max(a, b, c) <= 4 else 11)


def _formula(n, k):
    return {3: "8 corners, one cube each: 8",
            2: f"12 edges with {n} − 2 = {n - 2} such cubes each: 12 × {n - 2} = {12 * (n - 2)}",
            1: f"6 faces with {n - 2} × {n - 2} = {(n - 2) ** 2} each: 6 × {(n - 2) ** 2} = {6 * (n - 2) ** 2}",
            0: f"{n - 2} × {n - 2} × {n - 2} = {(n - 2) ** 3}"}[k]


# ---------------------------------------------------------------- the animation (practice website)
class Apart:
    """The block as 27 parts (8 corners, 12 edges, 6 faces, the inside) that can be pulled apart."""

    def __init__(self, a, b, c, bottom=True):
        """bottom: is it painted underneath too?"""
        self.size, self.gap = (a, b, c), 0.45 * max(a, b, c) ** 0.5
        g = self.gap
        W, H = a + DX * b + 2 * g * (1 + DX), c + DY * b + 2 * g * (1 + DY)
        self.sc = sc = anim.Scene(W, H, scale=min(46, 420 / W, 330 / H), margin=8)
        ox, oy = g * (1 + DX), g * (1 + DY)
        self.parts = {}
        cut = lambda n: [(0, 1), (1, n - 1), (n - 1, n)]                                          # noqa: E731
        paint = {"front": "#8fb4dc", "top": "#b5d0ec", "side": "#6691bf"}
        bare = {"front": "#fff", "top": "#f1f1f1", "side": "#ddd8cf"}

        def fill(face, cell):
            x, y, z = cell
            return (paint if {"front": y == 0, "top": z == c - 1, "side": x == a - 1}[face] else bare)[face]
        for j in (2, 1, 0):
            for i in (0, 1, 2):
                for k in (0, 1, 2):
                    (x0, x1), (y0, y1), (z0, z1) = cut(a)[i], cut(b)[j], cut(c)[k]
                    cells = {(x, y, z) for x in range(x0, x1) for y in range(y0, y1) for z in range(z0, z1)}
                    if cells:
                        name = f"p{i}{j}{k}"
                        self.parts[name] = ((i, j, k), len(cells))
                        sc.actor(name, slab(cells, fill), x=ox, y=oy)
        self.bottom = bottom

    def painted(self, name):
        (i, j, k), _ = self.parts[name]
        return (i != 1) + (j != 1) + (k == 2 or k == 0 and self.bottom)

    def pull(self):
        g = self.gap
        return [anim.move(p, by=((i - 1) * g + DX * (j - 1) * g, (k - 1) * g + DY * (j - 1) * g))
                for p, ((i, j, k), _) in self.parts.items()]

    def only(self, keep):
        """Everything else gets pale."""
        keep = set(keep)
        return [anim.move([p for p in self.parts if p in keep], o=1), anim.move([p for p in self.parts if p not in keep], o=0.1)]

    def named(self, test):
        return [p for p, (at_, _) in self.parts.items() if test(*at_)]

    def count(self, names):
        return sum(self.parts[p][1] for p in names)


def _start(n, bottom=True, say="The big cube is painted on the outside. Now pull it apart: the new faces inside have no paint."):
    s = Apart(*(n if isinstance(n, tuple) else (n, n, n)), bottom)
    s.sc.step(say, s.pull(), ms=1500)
    return s


def animate_corners(n):
    s = _start(n)
    keep = [p for p in s.parts if s.painted(p) == 3]
    assert s.count(keep) == 8
    s.sc.step("3 painted faces: a small cube must sit at a corner. Count the corners: 4 at the top and 4 at the bottom.", s.only(keep))
    s.sc.step(f"A cube always has 8 corners, however big it is. This one is {n} long, and it has 8 too.")
    s.sc.ending(f"{n} corners")
    return s.sc.data


def animate_edges(n):
    s = _start(n)
    keep = [p for p in s.parts if s.painted(p) == 2]
    assert s.count(keep) == 12 * (n - 2)
    s.sc.step("2 painted faces: these small cubes sit on the edges, between two corners.", s.only(keep))
    one = "p102"
    s.sc.step(f"Look at one edge: it is {n} long, but the 2 corners do not count. {n} - 2 = {n - 2}.", s.only([one]))
    s.sc.step(f"There are 12 edges: 4 at the top, 4 at the bottom, 4 upright. 12 × {n - 2} = {12 * (n - 2)}.", s.only(keep))
    return s.sc.data


def animate_brick(a, b, c, k, ans):
    s = _start((a, b, c), say="The brick is painted on the outside. Now pull it apart: the new faces inside have no paint.")
    groups = []
    if k == 2:
        s.sc.step("2 painted faces: these small cubes sit on the edges, between two corners.", s.only(p for p in s.parts if s.painted(p) == 2))
        for test, n, what in ((lambda i, j, k_: i == 1 and j != 1 and k_ != 1, a, "from left to right"),
                              (lambda i, j, k_: j == 1 and i != 1 and k_ != 1, b, "from front to back"),
                              (lambda i, j, k_: k_ == 1 and i != 1 and j != 1, c, "going up")):
            names = s.named(test)
            groups.append(s.count(names))
            s.sc.step(f"4 edges {what}: each has {n} - 2 = {n - 2} without its corners. 4 × {n - 2} = {4 * (n - 2)}.", s.only(names))
    else:
        s.sc.step("1 painted face: these small cubes sit in the middle part of a face.", s.only(p for p in s.parts if s.painted(p) == 1))
        for test, m, n, what in ((lambda i, j, k_: i == j == 1 and k_ != 1, a, b, "The top and the bottom"),
                                 (lambda i, j, k_: i == k_ == 1 and j != 1, a, c, "The front and the back"),
                                 (lambda i, j, k_: j == k_ == 1 and i != 1, b, c, "The left and the right")):
            names = s.named(test)
            groups.append(s.count(names))
            s.sc.step(f"{what}: 2 × {m - 2} × {n - 2} = {2 * (m - 2) * (n - 2)}.", s.only(names))
    assert sum(groups) == ans
    s.sc.step(f"Together: {' + '.join(map(str, groups))} = {ans}.", s.only(p for p in s.parts if s.painted(p) == k))
    return s.sc.data


def animate_table(n, k, ans):
    s = _start(n, bottom=False, say="The cube is painted on the top and on the four sides, but not underneath. Now pull it apart.")
    if k == 3:
        names = [p for p in s.parts if s.painted(p) == 3]
        s.sc.step("3 painted faces: the 4 corners at the top have paint on the top and on two sides.", s.only(names))
        s.sc.step("The 4 corners at the bottom have no paint underneath: only 2 painted faces.",
                  s.only(s.named(lambda i, j, k_: i != 1 and j != 1 and k_ == 0)))
        s.sc.step(f"So only the {ans} corners at the top have 3 painted faces.", s.only(names))
    else:
        s.sc.step(f"The edges at the top, without the corners: 4 × {n - 2} = {4 * (n - 2)}. They have paint on the top and on one side.",
                  s.only(s.named(lambda i, j, k_: k_ == 2 and (i == 1) != (j == 1))))
        s.sc.step(f"The upright edges have paint on two sides. The bottom corners count too, there is no paint underneath: 4 × {n - 1} = "
                  f"{4 * (n - 1)}.", s.only(s.named(lambda i, j, k_: k_ != 2 and i != 1 and j != 1)))
        s.sc.step(f"Together: {4 * (n - 2)} + {4 * (n - 1)} = {ans}.", s.only(p for p in s.parts if s.painted(p) == 2))
    return s.sc.data


def animate_back(n, two, ask_total):
    s = _start(n)
    s.sc.step(f"2 painted faces: these {two} small cubes sit on the 12 edges, between the corners.",
              s.only(p for p in s.parts if s.painted(p) == 2))
    s.sc.step(f"Share them out: {two} ÷ 12 = {n - 2} on every edge.", s.only(["p102"]))
    s.sc.step(f"Now add the 2 corners at its ends: {n - 2} + 2 = {n}. So the big cube is {n} long.", s.only(["p002", "p102", "p202"]))
    if ask_total:
        s.sc.step(f"It has {n} × {n} × {n} = {n ** 3} small cubes.", s.only(s.parts))
    return s.sc.data


@variant(difficulty=1, rungs=("aligned", "harder"),
         key_idea="Cubes with 2 painted faces sit on the edges between the corners, and a cube has 12 edges.")
def two_faces(rng, harder):
    """The original."""
    n = rng.choice([4, 5]) if harder else 3
    ans = 12 * (n - 2)
    text = (f"A cube with sides of {n} cm is painted grey all over and then cut into small cubes with "
            f"sides of 1 cm.")
    after = "How many of the small cubes have exactly 2 painted faces?"
    sol = f"They sit {WHERE[2]}. {_formula(n, 2)[0].upper() + _formula(n, 2)[1:]}."
    others = painted_counts(n, n, n)
    mistakes = [(others[3], "count the corner cubes"), (others[1], "count the cubes with one painted face"),
                (4 * (n - 2), "count only 4 of the 12 edges"), (6 * (n - 2), "count only 6 of the 12 edges"),
                (12 * n, "count whole edges, corners too"), (8 * (n - 2), "count only 8 of the 12 edges"),
                (12, "count one cube on each edge")]
    choices, ai = numeric_choices(ans, mistakes, rng, lo=1)
    scene = animate_edges(n)
    return Question(text=text, animation=scene,
                    figure=_pic(n, n, n), after_figure=after, choices=choices, answer=ai,
                    solution=sol,
                    check=value_check(choices, with_paint(block(n, n, n), 2)))


@variant(difficulty=1, rungs=("easier", "easier"),
         key_idea="Think where a small cube must sit to have paint on 3 of its faces, then count those places on the big cube.")
def always_eight(rng, harder):
    """Three painted faces: always the 8 corners, whatever the size."""
    n = rng.choice([5, 6, 8, 10]) if harder else rng.choice([3, 4, 5])
    text = (f"A big cube made of {n} × {n} × {n} = {n ** 3} small cubes is painted on the outside, "
            f"also underneath, and then taken apart.")
    after = "How many small cubes have exactly 3 painted faces?"
    sol = "Only the corner cubes have 3 painted faces, and a cube always has 8 corners, however big it is."
    mistakes = [(12, "count the edges instead of the corners"), (6, "count the faces instead of the corners"),
                (24, "count the painted faces of the corner cubes"), (4 * n, "think the number grows with the size of the cube"), (3 * n, "think the number grows with the size of the cube")]
    choices, ai = numeric_choices(8, mistakes, rng, lo=1)
    scene = animate_corners(n)
    return Question(text=text, animation=scene,
                    figure=_pic(n, n, n) if n <= 5 else None, after_figure=after,
                    choices=choices, answer=ai, solution=sol,
                    check=value_check(choices, with_paint(block(n, n, n), 3)))


@variant(difficulty=2, rungs=("aligned", "harder"),
         key_idea="Sort the small cubes by where they sit, and remember the edges and faces of a brick are not all the same size.")
def painted_brick(rng, harder):
    """A brick (not a cube): edges have different lengths."""
    a, b, c = sorted((rng.randint(2, 4), rng.randint(3, 5), rng.randint(2, 4)) if not harder
                     else (rng.randint(3, 5), rng.randint(3, 6), rng.randint(4, 6)), reverse=True)
    k = rng.choice([1, 2])
    counts = painted_counts(a, b, c)
    ans = counts[k]
    text = (f"A brick {a} cubes long, {b} cubes deep and {c} cubes tall is made of small cubes. It is "
            f"painted on the outside, also underneath, and then taken apart.")
    after = f"How many small cubes have {WORD[k]} painted face{'s' if k > 1 else ''}?"
    if k == 2:
        sol = (f"On each edge, the cubes between the two corners: the brick has 4 edges of each length "
               f"{a}, {b}, {c}, so 4 × ({a - 2} + {b - 2} + {c - 2}) = {ans}.")
    else:
        sol = (f"The middle part of each face: 2 × ({a - 2} × {b - 2} + {a - 2} × {c - 2} + {b - 2} × "
               f"{c - 2}) = {ans}.")
    mistakes = [(counts[3 - k], f"count the cubes with {WORD[3 - k]} painted face{'s' if 3 - k > 1 else ''}"),
                (counts[3], "count the corner cubes"), (counts[0], "count the cubes inside"),
                (12 * (min(a, b, c) - 2), "use the shortest length for every edge"),
                (12 * (max(a, b, c) - 2), "use the longest length for every edge")] + (
                [(4 * (a + b + c), "count whole edges, corners too")] if k == 2 else
                [(2 * (a * b + a * c + b * c), "count every square on the outside"),
                 ((a - 2) * (b - 2) + (a - 2) * (c - 2) + (b - 2) * (c - 2), "count only three of the six faces")])
    choices, ai = numeric_choices(ans, mistakes, rng, lo=0)
    scene = animate_brick(a, b, c, k, ans)
    return Question(text=text, animation=scene,
                    figure=_pic(a, b, c), after_figure=after, choices=choices, answer=ai,
                    solution=sol,
                    check=value_check(choices, with_paint(block(a, b, c), k)))


def _no_bottom_counts(n):
    """Cube standing on a table: every face painted except the bottom."""
    out = {0: 0, 1: 0, 2: 0, 3: 0}
    for x in range(n):
        for y in range(n):
            for z in range(n):
                k = (x in (0, n - 1)) + (y in (0, n - 1)) + (z == n - 1)
                out[k] += 1
    return out


@variant(difficulty=2, rungs=("harder", "harder"),
         key_idea="Think about which faces of each small cube were really painted: the bottom of the big cube was not.")
def not_underneath(rng, harder):
    """Painted while standing on the table - the bottom stays unpainted."""
    n = rng.choice([4, 5]) if harder else 3
    k = rng.choice([2, 3])
    counts = _no_bottom_counts(n)
    ans = counts[k]
    full = painted_counts(n, n, n)
    text = (f"A cube made of {n} × {n} × {n} small cubes stands on the table and is painted grey on all "
            f"sides you can reach: the top and the four sides, but <b>not</b> the bottom. Then it is "
            f"taken apart.")
    after = f"How many small cubes have exactly {k} painted faces?"
    if k == 3:
        sol = "Only the 4 top corners: they have the top and two sides painted. The bottom corners lose their bottom face."
    else:
        sol = (f"Top edges without their corners: 4 × {n - 2} = {4 * (n - 2)} (top and one side). Upright "
               f"edges without the top corner: 4 × {n - 1} = {4 * (n - 1)} (two sides; the bottom corners "
               f"count here because their bottom is not painted). Total {counts[2]}.")
    mistakes = [(full[k], "count as if the bottom were painted too")] + (
                [(4 * (n - 2), "count only the top edges"), (4 * (n - 1), "count only the upright edges"),
                 (8 * (n - 2), "count the upright edges without their bottom corners")] if k == 2 else
                [(12, "count the edges instead of the corners"), (6, "count the faces instead of the corners"),
                 (4 * n, "count whole top edges, corners too"), (4 * (n - 2) + 4, "count the top edges together with the top corners")])
    choices, ai = numeric_choices(ans, mistakes, rng, lo=1)
    scene = animate_table(n, k, ans)
    return Question(text=text, animation=scene,
                    figure=_pic(n, n, n), after_figure=after, choices=choices, answer=ai,
                    solution=sol,
                    check=value_check(choices, with_paint(block(n, n, n), k, skip=[(0, 0, -1)])))


@variant(difficulty=3, rungs=("harder", "harder"),
         key_idea="Cubes with 2 painted faces sit on the 12 edges between the corners: share them out over the edges, then add the corners.")
def how_big(rng, harder):
    """Reverse: from the number of 2-face cubes back to the size of the cube."""
    n = rng.randint(4, 7) if harder else rng.randint(3, 5)
    two = 12 * (n - 2)
    ask_total = rng.random() < 0.5
    ans = n ** 3 if ask_total else n
    text = (f"A big cube made of small cubes is painted on the outside and taken apart. Exactly {two} "
            f"small cubes have 2 painted faces.")
    after = ("How many small cubes was the big cube made of?" if ask_total
             else "How many small cubes long is each edge of the big cube?")
    sol = (f"A cube has 12 edges, so each edge has {two} ÷ 12 = {n - 2} cubes between its corners. "
           f"With the 2 corners, an edge is {n} cubes long" + (f", and the cube has {n} × {n} × {n} = {n ** 3}."
                                                             if ask_total else "."))
    mistakes = ([((n - 1) ** 3, "add only one corner to each edge"), ((n - 2) ** 3, "forget the corners at the ends of each edge"),
                 (n * n * 6, "count the squares on the outside"), (n * n, "count only one face")] if ask_total
                else [(n - 2, "forget the corners at the ends of each edge"), (n - 1, "add only one corner"),
                      (two // 6, "divide by the 6 faces instead of the 12 edges"), (two // 4, "divide by 4 instead of 12"),
                      (two // 8 if two % 8 == 0 else -1, "divide by the 8 corners instead of the 12 edges")])
    choices, ai = numeric_choices(ans, mistakes, rng, lo=1)
    scene = animate_back(n, two, ask_total)
    return Question(text=text, animation=scene,
                    after_figure=after, choices=choices, answer=ai, solution=sol,
                    check=value_check(choices, (lambda m: m ** 3 if ask_total else m)(only(m for m in range(2, 12) if with_paint(block(m, m, m), 2) == two))))
