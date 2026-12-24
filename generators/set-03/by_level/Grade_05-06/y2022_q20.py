"""2022 Q20 (Canada, Grade 5-6) - four points on a line, find the two ends from the distances.

Original: A, B, C, and D are points on a line segment with AB = 7, BC = 5, CD = 8, DA = 6. Which two points are the
beginning and at the end of this line segment?  (A) A, B (B) A, C (C) B, D (D) C, D (E) A, D
Answer (answer key): C. Draw A and B, 7 apart. C is 5 from B: 2 from A (between them) or 12 from A. D is 6 from A, on
one side or the other. Only C at 2 and D on the other side of A gives CD = 8. The order is D, A, C, B.

Core skill: draw the line and place the points one after the other; every distance can go to the left or to the right,
so try both and use the last distance to check. Traps: thinking the points come in the order A, B, C, D, taking the
two points with the longest given distance.

`check` tries left and right for every distance and keeps the drawings where all the distances fit.

Grade 5-6 question for grade 4 kids: no step is harder than the original (parent, 2026-12-12).
"""
from itertools import combinations, product

from reportlab.lib import colors

from kangaroo import Fig, Question, anim, variant
from kangaroo.choices import numeric_choices, text_choices, value_check

META = {
    "source": "set-03/by_level/Grade_05-06/2022 Q20",
    "skill": "Draw the line and place one point after the other; each point can go left or right, so try both and check "
             "with the last distance",
    "topics": ["geometry", "logic", "arithmetic"],
    "keywords": ["points on a line", "distances", "left or right"],
    "sticker": ("📍", "Point placer"),   # earned when this skill is solid (website)
    "rungs": ("easier", "easier", "aligned", "aligned"),
    "version": 2,
}

RING = [("A", "B"), ("B", "C"), ("C", "D"), ("D", "A")]


def solve(dist, pairs=RING):
    """All ways to place A, B, C, D (A at 0) with these distances, mirror images left out."""
    out = []
    d = dict(zip(pairs, dist))
    for s1, s2, s3 in product((1, -1), repeat=3):
        b = d["A", "B"] * s1
        c = b + d["B", "C"] * s2
        e = c + d["C", "D"] * s3
        if abs(e) == d["D", "A"] and len({0, b, c, e}) == 4:
            pos = {"A": 0, "B": b, "C": c, "D": e}
            if s1 == 1:
                out.append(pos)
    return out


def ends(pos):
    return tuple(sorted((min(pos, key=pos.get), max(pos, key=pos.get))))


def order(pos):
    names = sorted(pos, key=pos.get)
    return names if names[0] < names[-1] else names[::-1]


def pick(rng, top):
    """Four points with exactly one solution, at least 2 apart sometimes, ends not always a given distance."""
    while True:
        pos = dict(zip("ABCD", rng.sample(range(top + 1), 4)))
        dist = [abs(pos[a] - pos[b]) for a, b in RING]
        sol = solve(dist)
        if len(sol) != 1 or min(dist) < 2 or len(set(dist)) < 3 or order(pos) == list("ABCD"):
            continue
        xs = sorted(pos.values())
        if xs[-1] - xs[0] < top - 3 or min(b - a for a, b in zip(xs, xs[1:])) < 2:
            continue
        if ends(pos) in [tuple(sorted(p)) for p in RING] and rng.random() < 0.6:
            continue
        return sol[0], dist


def given(dist):
    return ", ".join(f"{a}{b} = {d}" for (a, b), d in zip(RING, dist))


def line(names, xs, labels=None, scale=None):
    """Points on a segment, distances written between neighbours."""
    lo, hi = min(xs), max(xs)
    f = Fig(hi - lo, 0.1, scale=scale or 200 / (hi - lo), margin=20)
    px = 1 / f.scale
    f.line((0, 0), (hi - lo, 0), width=1.2)
    pts = sorted(zip(xs, names))
    for x, n in pts:
        f.circle(x - lo, 0, 2.4 * px, fill=colors.black)
        f.text(x - lo, 11 * px, n, size=11, italic=True)
    for i, lab in (labels or {}).items():
        f.text((pts[i][0] + pts[i + 1][0]) / 2 - lo, -9 * px, str(lab), size=10)
    return f.drawing()


def drawn(pos):
    names = order(pos)
    xs = [pos[n] for n in names]
    gaps = [abs(b - a) for a, b in zip(xs, xs[1:])]
    return names, gaps


def show(pos):
    names, gaps = drawn(pos)
    s = names[0]
    for g, n in zip(gaps, names[1:]):
        s += f" –{g}– {n}"
    return s


# ---------------------------------------------------------------- the animation (practice website)
class Line:
    """A line with marks; heights are in pixels."""

    def __init__(self, lo, hi, up=70, down=70):
        self.s = s = min(40, 400 / (hi - lo))
        self.lo, self.down = lo, down
        self.sc = anim.Scene(hi - lo, (up + down) / s, scale=s, margin=26)
        self.sc.actor("line", [anim.poly(anim.bar((-0.3, 0), (hi - lo + 0.3, 0), 2.5 / s), fill="#444", width=0),
                               anim.poly(*[anim.bar((k, -4 / s), (k, 4 / s), 1 / s) for k in range(hi - lo + 1)], fill="#999", width=0)], y=down / s)

    def y(self, px):
        return (self.down + px) / self.s

    def point(self, name, label, v, up=20, fill="#222", o=0):
        """A dot on the line with its name up (or down) from it."""
        s = self.s
        far = abs(up) > 24
        return self.sc.actor(name, [anim.poly(anim.disc(0, 0, 4.5 / s), fill=fill, width=0)]
                             + ([anim.poly(anim.bar((0, 0), (0, (up - (9 if up > 0 else -9)) / s), 1 / s), fill="#888", width=0)] if far else [])
                             + [anim.text(0, up / s, label, 17)], x=v - self.lo, y=self.y(0), o=o)

    def arrow(self, name, a, b, px, label, fill="#4c8fdc"):
        """A line with two heads from a to b, `px` above (or below) the line, its length written on it."""
        s = self.s
        a, b = sorted((a, b))
        w, t = b - a, min(7 / s, (b - a) / 3)
        side = 12 if px > 0 else -12
        return self.sc.actor(name, [anim.poly(anim.bar((0, 0), (w, 0), 2 / s), [(0, 0), (t, -4 / s), (t, 4 / s)], [(w, 0), (w - t, 4 / s), (w - t, -4 / s)],
                                              fill=fill, width=0), anim.text(w / 2, side / s, label, 15)], x=a - self.lo, y=self.y(px), o=0)


def animate_read(names, gaps, i, j):
    xs = [0, gaps[0], gaps[0] + gaps[1], sum(gaps)]
    ln = Line(0, xs[3], up=40, down=62)
    for k, n in enumerate(names):
        ln.point(f"p{k}", n, xs[k], o=1)
    for k in range(3):
        ln.arrow(f"g{k}", xs[k], xs[k + 1], -14, gaps[k], fill="#999")
    ln.arrow("all", xs[i], xs[j], -48, sum(gaps[i:j]), fill="#3fa85a")
    ln.sc.step("The numbers are the lengths of the pieces between neighbouring points.", [anim.move(["g0", "g1", "g2"], o=1)])
    ln.sc.step(f"Go from {names[i]} to {names[j]}: you walk over {j - i} pieces.",
               *[[anim.move(f"g{k}", f="#3fa85a")] for k in range(i, j)])
    ln.sc.step(f"Add them: {' + '.join(map(str, gaps[i:j]))} = {sum(gaps[i:j])}.", [anim.move("all", o=1)])
    return ln.sc.data


def animate_third(ab, bc, between):
    c = ab - bc if between else ab + bc
    ln = Line(min(0, ab - bc), ab + bc, up=70, down=62)
    ln.point("A", "A", 0, o=1)
    ln.point("B", "B", ab)
    for k, v in enumerate((ab - bc, ab + bc)):
        ln.point(f"C{k}", "C?", v, up=44, fill="#e08a1e")
        ln.arrow(f"a{k}", ab, v, -14, bc, fill="#e08a1e")
    ln.point("C", "C", c, up=44, fill="#3fa85a")
    ln.arrow("ab", 0, ab, -48, ab)
    ln.arrow("ac", 0, c, -48, c, fill="#3fa85a")
    ln.sc.step(f"Draw A, and B {ab} further to the right.", [anim.move(["B", "ab"], o=1)])
    ln.sc.step(f"C is {bc} from B. That can be on the left or on the right of B.", [anim.move("ab", o=0), anim.move(["C0", "C1", "a0", "a1"], o=1)])
    keep, drop = (0, 1) if between else (1, 0)
    ln.sc.step("C lies between A and B, so it is on the left of B." if between else "B lies between A and C, so C is on the right of B.",
               [anim.move([f"C{drop}", f"a{drop}", f"C{keep}"], o=0), anim.move("C", o=1)])
    ln.sc.step(f"From A to C: {ab} {'-' if between else '+'} {bc} = {c}.", [anim.move("ac", o=1)])
    return ln.sc.data


def animate_points(pos, dist, ask, hint=""):
    """Try C and D on both sides until all distances fit."""
    ab, bc, cd, da = dist
    cs = [pos["C"]] if hint else [ab + bc, ab - bc]
    ds = [da, -da]
    lo, hi = min([0, ab] + cs + ds), max([0, ab] + cs + ds)
    ln = Line(lo, hi, up=100, down=96)
    ln.point("A", "A", 0, o=1)
    ln.point("B", "B", ab)
    ln.arrow("ab", 0, ab, 40, ab)
    for i, c in enumerate(cs):
        ln.point(f"C{i}", "C" if hint else "C?", c, up=44, fill="#e08a1e")
        ln.arrow(f"bc{i}", ab, c, 72, bc, fill="#e08a1e")
    for i, d in enumerate(ds):
        ln.point(f"D{i}", "D?", d, up=-26, fill="#8a5cc9")
        ln.arrow(f"ad{i}", 0, d, -52, da, fill="#8a5cc9")
    tries = sorted(((i, j) for i in range(len(cs)) for j in range(2)), key=lambda t: abs(cs[t[0]] - ds[t[1]]) == cd)
    for i, j in tries:
        if cs[i] != ds[j]:
            ln.arrow(f"t{i}{j}", cs[i], ds[j], -72, abs(cs[i] - ds[j]), fill="#3fa85a" if abs(cs[i] - ds[j]) == cd else "#e05a4a")
    ln.sc.step(f"Draw A, and B {ab} further to the right.", [anim.move(["B", "ab"], o=1)])
    both = [f"C{i}" for i in range(len(cs))]
    ln.sc.step(f"C is {bc} from B. {hint}, so there is only one place for C." if hint else f"C is {bc} from B: on the right or on the left of B. We don't know yet!",
               [anim.move("ab", o=0), anim.move(both + [f"bc{i}" for i in range(len(cs))], o=1)])
    ln.sc.step(f"D is {da} from A: on the right or on the left of A.", [anim.move([f"bc{i}" for i in range(len(cs))], o=0)],
               [anim.move(["D0", "D1", "ad0", "ad1"], o=1)])
    ln.sc.step(f"Now check: C and D must be {cd} apart.", [anim.move(["ad0", "ad1"], o=0)])
    last = []
    for i, j in tries:
        v = abs(cs[i] - ds[j])
        dim = [a for a in both + ["D0", "D1"] if a not in (f"C{i}", f"D{j}")]
        ph = [anim.move([f"C{i}", f"D{j}"], o=1), anim.move(dim, o=0.15)] + ([anim.move(last, o=0)] if last else [])
        say = (f"This C and this D are {v} apart. That fits!" if v == cd else f"This C and this D are {v} apart, not {cd}. Wrong." if v else
               "Here C and D would be the same point. Wrong.")
        name = [] if v == 0 else [f"t{i}{j}"]
        ln.sc.step(say, ph, *([[anim.move(name, o=1)]] if name else []))
        last = name
        if v == cd:
            break
    names = sorted(pos, key=pos.get)                                    # from left to right, as drawn here
    a, b = ends(pos)
    xs = [pos[k] for k in names]
    gaps = [q - p for p, q in zip(xs, xs[1:])]
    ln.point("C", "C", pos["C"], up=44, fill="#3fa85a")
    ln.point("D", "D", pos["D"], up=-26, fill="#3fa85a")
    ln.arrow("whole", min(xs), max(xs), 76, sum(gaps), fill="#3fa85a")
    say = f"From left to right: {', '.join(names)}. "
    say += (f"The ends are {a} and {b}." if ask == "ends" else f"The whole segment is {' + '.join(map(str, gaps))} = {sum(gaps)} long.")
    ln.sc.step(say, [anim.move(both + ["D0", "D1"] + last, o=0), anim.move(["C", "D", "whole"], o=1)])
    return ln.sc.data


# ---------------------------------------------------------------- easier variants
@variant(difficulty=1, key_idea="To get the distance between two points, add up all the pieces between them.")
def read_line(rng, harder):
    """The points are drawn: find a distance."""
    while True:
        names = rng.sample("ABCD", 4)
        gaps = [rng.randint(2, 9 if not harder else 25) for _ in range(3)]
        i, j = rng.choice([(0, 2), (1, 3), (0, 3)])
        right = sum(gaps[i:j])
        mist = [(sum(gaps), "take the whole segment"), (gaps[i], "take only the first piece"),
                (gaps[j - 1], "take only the last piece"), (abs(gaps[i] - gaps[i + 1]), "subtract two pieces, but not add them"),
                (right + 1, "make a small mistake in the sum"), (gaps[0] + gaps[2], "leave out the piece in the middle"),
                (right - 1, "make a small mistake in the sum")]
        if len({v for v, _ in mist if v > 0} - {right}) >= 4:
            break
    a, b = names[i], names[j]
    choices, ai = numeric_choices(right, [(v, t) for v, t in mist if v > 0], rng)
    xs = [0, gaps[0], gaps[0] + gaps[1], sum(gaps)]
    f = line(names, xs, dict(enumerate(gaps)))
    text = (f"Four points lie on a line segment, as shown. The numbers are the distances between neighbouring points.\n\nHow long "
            f"is {a}{b}, the distance between {a} and {b}?")
    pieces = gaps[i:j]
    sol = f"From {a} to {b} you go over {len(pieces)} pieces: {' + '.join(map(str, pieces))} = {right}."
    scene = animate_read(names, gaps, i, j)
    return Question(text=text, animation=scene,
                    figure=f, choices=choices, answer=ai, solution=sol,
                    check=value_check(choices, abs(xs[names.index(a)] - xs[names.index(b)])))


@variant(difficulty=1, key_idea="Draw the first two points; the third one can be on either side, and the text tells you which.")
def third_point(rng, harder):
    """AB and BC are given, and where C is: how long is AC?"""
    while True:
        ab, bc = rng.randint(5, 12 if not harder else 30), rng.randint(2, 10 if not harder else 20)
        between = bc < ab and rng.random() < 0.6
        right = ab - bc if between else ab + bc
        other = abs(ab + bc if between else ab - bc)
        mist = [(other, "add the distances, but C is between A and B" if between else
                 "subtract the distances, but C is not between A and B"),
                (ab, "give the distance AB"), (bc, "give the distance BC"),
                (right + 1, "count one step too many"), (right - 1, "count one step too few")]
        if len({v for v, _ in mist if v > 0} - {right}) >= 4:
            break
    choices, ai = numeric_choices(right, [(v, t) for v, t in mist if v > 0], rng)
    where = "C lies between A and B" if between else "B lies between A and C"
    text = f"A, B and C are points on a line with AB = {ab} and BC = {bc}. {where}.\n\nHow long is AC?"
    sol = (f"C is on the way from A to B, {bc} before B: {ab} − {bc} = {right}." if between else
           f"From A go {ab} to B, and then {bc} more to C: {ab} + {bc} = {right}.")
    c = [x for x in (ab - bc, ab + bc) if (0 < x < ab) == between and x > 0][0]
    scene = animate_third(ab, bc, between)
    return Question(text=text, animation=scene,
                    figure=line("AB", [0, ab], {0: ab}, scale=130 / ab), choices=choices, answer=ai,
                    solution=sol, check=value_check(choices, c))


def ends_question(rng, pos, dist, text, sol, hint=""):
    right = ends(pos)
    names = order(pos)
    longest = tuple(sorted(max(zip(dist, RING))[1]))
    span = max(pos.values()) - min(pos.values())
    wrong = []
    for p in combinations("ABCD", 2):
        if p == right:
            continue
        inner = [x for x in p if x in names[1:3]]
        if p == longest:
            lab = "take the longest distance in the text, but two other points are farther apart"
        elif len(inner) == 2:
            lab = "take the two points in the middle"
        else:
            lab = f"put {inner[0]} at an end, but there is a point on each side of {inner[0]}"
        wrong.append((f"{p[0]}, {p[1]}", lab))
    choices, ai = text_choices(f"{right[0]}, {right[1]}", wrong, rng)
    ways = solve(dist)

    def check(i):
        a, b = choices[i].split(", ")
        return all(abs(w[a] - w[b]) == max(abs(w[x] - w[y]) for x, y in combinations("ABCD", 2)) for w in ways)
    assert span == abs(pos[right[0]] - pos[right[1]])
    return Question(text=text, animation=animate_points(pos, dist, "ends", hint), choices=choices, answer=ai, solution=sol,
                    check=check)


def explain(pos, dist):
    """Place B, then C and D on the side where everything fits."""
    ab, bc, cd, da = dist
    c, d = pos["C"], pos["D"]
    side = lambda v: f"{abs(v)} to the {'right' if v > 0 else 'left'} of A"
    return (f"Draw A, and B {ab} to the right. C can be on either side of B, and D on either side of A. Only one way gives "
            f"CD = {cd}: C is {side(c)} and D is {side(d)}. The line is {show(pos)}.")


@variant(difficulty=2, key_idea="Draw A and B first, put C where the text says, then try the last point on both sides.")
def with_hint(rng, harder):
    """The contest question, but the text tells where C is."""
    pos, dist = pick(rng, 11 if not harder else 15)
    b, c = pos["B"], pos["C"]
    where = ("C lies between A and B" if 0 < c < b else "A lies between B and C" if c < 0 else "B lies between A and C")
    text = (f"A, B, C and D are points on a line segment with {given(dist)}. {where}.\n\nWhich two points are the ends of this "
            "line segment?")
    side = "right" if pos["D"] > 0 else "left"
    sol = (f"Draw A, and B {dist[0]} to the right. {where}, so C is {abs(c)} to the {'right' if c > 0 else 'left'} of A. D is "
           f"{dist[3]} from A: only to the {side} is it also {dist[2]} from C. The line is {show(pos)}.")
    return ends_question(rng, pos, dist, text, sol, where)


# ---------------------------------------------------------------- aligned variants
@variant(difficulty=3, key_idea="Draw it: put A and B down, then try each next point on both sides until all the distances fit.")
def contest(rng, harder):
    """The contest question."""
    pos, dist = pick(rng, 14)
    text = (f"A, B, C and D are points on a line segment with {given(dist)}.\n\nWhich two points are at the beginning and at the "
            "end of this line segment?")
    return ends_question(rng, pos, dist, text, explain(pos, dist))


@variant(difficulty=3, key_idea="Find the order of the points with a drawing first; then add the pieces from one end to the other.")
def whole_length(rng, harder):
    """How long is the whole segment?"""
    while True:
        pos, dist = pick(rng, 14)
        names, gaps = drawn(pos)
        right = sum(gaps)
        total = sum(dist)
        mist = [(total, "add all four distances"), (max(dist), "take the longest distance in the text"),
                (dist[0] + dist[1] + dist[2], "think the points are in the order A, B, C, D"),
                (dist[0] + dist[1], "add only AB and BC"), (dist[2] + dist[3], "add only CD and DA"),
                (right - gaps[0], "forget the first piece"), (right - gaps[2], "forget the last piece")]
        if len({v for v, _ in mist} - {right}) >= 4:
            break
    choices, ai = numeric_choices(right, mist, rng)
    text = (f"A, B, C and D are points on a line segment with {given(dist)}. Two of the points are the ends of the "
            "segment.\n\nHow long is the whole line segment?")
    sol = explain(pos, dist) + f" Its length is {' + '.join(map(str, gaps))} = {right}."
    way = solve(dist)[0]
    scene = animate_points(pos, dist, "length")
    return Question(text=text, animation=scene,
                    choices=choices, answer=ai, solution=sol,
                    check=value_check(choices, max(way.values()) - min(way.values())))
