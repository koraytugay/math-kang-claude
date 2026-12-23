"""2022 Q14 (Canada, Grade 5-6) - a water tank is turned: how deep is the water now?

Original: A rectangular-based water tank has dimensions 1 m x 2 m x 4 m. It contains water to a depth of 25 cm, as
shown in the left-hand picture. The tank is turned so that a 1 m x 2 m face becomes the base, as shown in the
right-hand picture. What is the depth of the water now?
(A) 25 cm  (B) 50 cm  (C) 75 cm  (D) 1 m  (E) 1.25 m
Answer (answer key): D. The base was 4 m x 2 m, now it is 1 m x 2 m: 4 times smaller. The same water stands 4
times as deep: 4 x 25 cm = 100 cm = 1 m.

Core skill: the amount of water stays the same; if the base is 4 times smaller, the water is 4 times as deep.
Traps: the depth stays the same (25 cm), only doubling it, comparing the wrong sides, mixing up m and cm.

`check` works out the volume of the water in small cubes and tries each option: base x depth must give the
same number of cubes.

Grade 5-6 question for grade 4 kids: no step is harder than the original (parent, 2026-12-12).
"""
from reportlab.lib import colors

from kangaroo import Fig, Question, variant
from kangaroo.choices import Choices, numeric_choices, value_check
from kangaroo.figures import row

META = {
    "source": "set-03/by_level/Grade_05-06/2022 Q14",
    "skill": "The amount of water stays the same: compare the old base with the new base - how many times smaller "
             "the base gets, that many times deeper the water gets",
    "topics": ["geometry", "spatial", "arithmetic"],
    "keywords": ["turned water tank", "water depth", "volume"],
    "sticker": ("🌊", "Water turner"),   # earned when this skill is solid (website)
    "rungs": ("easier", "easier", "aligned", "aligned"),
    "version": 1,
}

WATER = colors.Color(0.5, 0.72, 0.95)
WATER_TOP = colors.Color(0.68, 0.84, 0.98)
# (a, b, c): the tank lies on its b x c side (height a), then stands on its a x b side (height c)
TANKS = [(1, 2, 3), (1, 2, 4), (1, 2, 5), (1, 3, 4), (1, 3, 5), (2, 3, 4), (2, 3, 6), (2, 3, 8), (2, 5, 6), (2, 1, 6)]


def tank(w, dep, h, level, scale, unit="m", mark=None):
    """A see-through box w x dep (base) x h, water up to `level`; mark = label of the water depth."""
    ex, ey = 0.42 * dep, 0.29 * dep
    f = Fig(w + ex, h + ey, scale=scale, margin=0)
    left, right, low = 40, 32, 18
    f.d.width += left + right
    f.d.height += low + 6
    f.p = lambda x, y: (left + x * scale, low + y * scale)
    if level:
        f.poly([(0, 0), (w, 0), (w, level), (0, level)], fill=WATER, width=0.8)
        f.poly([(w, 0), (w + ex, ey), (w + ex, ey + level), (w, level)], fill=WATER, width=0.8)
        f.poly([(0, level), (w, level), (w + ex, level + ey), (ex, level + ey)], fill=WATER_TOP, width=0.8)
    else:
        f.line((0, 0), (ex, ey), width=0.5)
        f.line((ex, ey), (w + ex, ey), width=0.5)
    f.line((ex, ey + level), (ex, ey + h), width=0.5)
    for a, b in (((0, 0), (w, 0)), ((w, 0), (w, h)), ((w, h), (0, h)), ((0, h), (0, 0)), ((w, 0), (w + ex, ey)),
                 ((w + ex, ey), (w + ex, ey + h)), ((w, h), (w + ex, ey + h)), ((0, h), (ex, ey + h)),
                 ((ex, ey + h), (w + ex, ey + h))):
        f.line(a, b, width=1.1)
    px = 1 / scale
    f.text(w / 2, -10 * px, f"{w} {unit}")
    f.text(w + ex / 2 + 5 * px, ey / 2 - 7 * px, f"{dep} {unit}", anchor="start")
    f.text(w + ex + 4 * px, ey + h / 2 + 2 * px, f"{h} {unit}", anchor="start")
    if mark:                              # a small bracket for the depth of the water
        for y in (0, level):
            f.line((-7 * px, y), (-2 * px, y), width=0.6)
        f.line((-4.5 * px, 0), (-4.5 * px, level), width=0.6)
        f.text(-10 * px, level / 2, mark, anchor="end")
    return f.drawing()


def two_tanks(t, before, after, unit, marks, standing_first=False):
    """The lying and the standing tank side by side, in the order of the question."""
    a, b, c = t
    scale = 100 / (c + 0.3 * b)
    lying = tank(c, b, a, before, scale, unit, marks[0])
    standing = tank(a, b, c, after, scale, unit, marks[1])
    return row([standing, lying] if standing_first else [lying, standing], gap=16)


def show(cm):
    """25 -> '25 cm', 100 -> '1 m', 125 -> '1.25 m' (as in the contest)."""
    return f"{cm} cm" if cm < 100 else f"{cm / 100:g} m"


def to_cm(label):
    v, unit = label.split()
    return round(float(v) * (100 if unit == "m" else 1))


def depth_choices(right, mist, rng):
    """Options in cm and m, sorted by size."""
    nums, ai = numeric_choices(right, mist, rng)
    return Choices([show(int(s)) for s in nums], nums.mistakes), ai


def usable(mist, right):
    """Distinct whole wrong answers, first label kept."""
    out = {}
    for v, lab in mist:
        if v == int(v) and v > 0 and v != right:
            out.setdefault(int(v), lab)
    return list(out.items())


# ---------------------------------------------------------------- easier variants
@variant(difficulty=1, key_idea="Count the cubes in one layer on the base, then multiply by the number of layers.")
def litres(rng, harder):
    """How much water is in the tank?"""
    while True:
        w, dep = rng.randint(3, 6), rng.randint(2, 4 if harder else 3)
        d = rng.randint(2, 4 if harder else 3)
        h = d + rng.randint(1, 3)
        right = w * dep * d
        mist = usable([(w * dep * h, "fill the whole tank with water"),
                       (w * dep, "count only one layer of cubes"),
                       (w * d, "count only the cubes at the front"),
                       (dep * d, "count only the cubes at the side"),
                       (w * dep * (d + 1), "count one layer too many"),
                       (w * dep * (d - 1), "count one layer too few"),
                       (w + dep + d, "add the lengths, but not multiply them")], right)
        if len(mist) >= 4:
            break
    choices, ai = numeric_choices(right, mist, rng, unit="litres")
    text = (f"The base of a tank is {w} dm × {dep} dm. The water in it is {d} dm deep, as shown. A cube with sides of "
            "1 dm holds 1 litre of water.\n\nHow many litres of water are in the tank?")
    sol = f"One layer has {w} × {dep} = {w * dep} cubes. The water is {d} layers deep: {d} × {w * dep} = {right} litres."
    count = sum(1 for _ in range(w) for _ in range(dep) for _ in range(d))
    return Question(text=text, figure=tank(w, dep, h, d, 90 / max(w, h), "dm", f"{d} dm"), choices=choices,
                    answer=ai, solution=sol, check=value_check(choices, count))


@variant(difficulty=1, key_idea="Find how many litres make one layer on the base, then see how many layers the water fills.")
def pour(rng, harder):
    """A known amount of water is poured into a tank: how deep is it?"""
    while True:
        w, dep = rng.randint(2, 4 if not harder else 6), rng.randint(2, 3)
        d = rng.randint(2, 5)
        h = d + rng.randint(1, 3)
        total = w * dep * d
        mist = usable([(total / w, f"divide by {w}, but not by {dep} too"),
                       (total / dep, f"divide by {dep}, but not by {w} too"),
                       (w * dep, "count the litres in one layer, not the layers"),
                       (h, "fill the tank to the top"),
                       (total / (w + dep), "add the sides of the base, but not multiply them"),
                       (d - 1, "count one layer too few"),
                       (d + 1, "count one layer too many"),
                       (w, "give a side of the base, not the depth"),
                       (dep, "give a side of the base, not the depth")], d)
        if len(mist) >= 4:
            break
    choices, ai = numeric_choices(d, mist, rng, unit="dm")
    text = (f"The empty tank shown has a base of {w} dm × {dep} dm. {total} litres of water are poured into it. A cube "
            "with sides of 1 dm holds 1 litre of water.\n\nHow deep is the water in the tank?")
    sol = (f"One layer that is 1 dm deep has {w} × {dep} = {w * dep} litres. {total} ÷ {w * dep} = {d} layers, so the water "
           f"is {d} dm deep.")
    left, layers = total, 0
    while left > 0:
        left, layers = left - w * dep, layers + 1
    return Question(text=text, figure=tank(w, dep, h, 0, 90 / max(w, h), "dm"), choices=choices, answer=ai,
                    solution=sol, check=value_check(choices, layers))


# small tanks in dm: (a, b, c) as above, a >= 2 so that the lying tank is not full
SMALL = [(2, 3, 4), (2, 3, 6), (2, 2, 6), (2, 4, 6), (2, 3, 8), (3, 2, 6), (3, 2, 9), (3, 4, 6), (2, 5, 6)]


@variant(difficulty=2, key_idea="The water stays the same: find how many litres there are, then see how deep they stand on the new base.")
def turn_dm(rng, harder):
    """The tank is turned; whole dm only, and the litres can be counted."""
    while True:
        a, b, c = t = rng.choice(SMALL)
        d = rng.randint(1, a - 1)
        right = d * c // a
        mist = usable([(d, "think the depth stays the same"),
                       (c, "fill the tank to the top"),
                       (b * c * d, "give the litres, not the depth"),
                       (a * b, "give the size of the new base, not the depth"),
                       (right + d, "count one layer too many"),
                       (right - d, "count one layer too few")], right)
        if len(mist) >= 4:
            break
    choices, ai = numeric_choices(right, mist, rng, unit="dm")
    water = b * c * d
    text = (f"A tank has a base of {c} dm × {b} dm. The water in it is {d} dm deep, as shown on the left. 1 litre of water fills a cube with sides of 1 dm. The tank is "
            f"closed and turned so that a {a} dm × {b} dm face becomes the base, as shown on the right.\n\nHow deep is "
            "the water now?")
    sol = (f"There are {c} × {b} × {d} = {water} litres of water. The new base is {a} × {b} = {a * b}, so the water is "
           f"{water} ÷ {a * b} = {right} dm deep.")
    return Question(text=text, figure=two_tanks(t, d, right, "dm", (f"{d} dm", "?")), choices=choices, answer=ai,
                    solution=sol, check=lambda i: int(choices[i].split()[0]) * a * b == water)


# ---------------------------------------------------------------- aligned variants
@variant(difficulty=3, key_idea="Compare the two bases: when the base gets some times smaller, the water gets the same number of times deeper.")
def contest(rng, harder):
    """The contest question."""
    while True:
        a, b, c = t = rng.choice([x for x in TANKS if x[2] % x[0] == 0])
        d = rng.choice([10, 15, 20, 25, 30, 40, 50])
        k = c // a
        right = d * k
        if right > 100 and right % 100:
            continue
        mist = usable([(d, "think the depth stays the same"),
                       (2 * d, "only double the depth"),
                       (d * c / b, f"compare {c} m with {b} m, a side that did not change"),
                       (d * (k - 1), "count one time too few"),
                       (d * (k + 1), "count one time too many"),
                       (d * c, f"multiply by {c}, but that side was not {c} times longer than the other one"),
                       (d * k * b, f"multiply by {b} too, a side that did not change"),
                       (100 * c, "fill the tank to the top")], right)
        if len(mist) >= 4:
            break
    choices, ai = depth_choices(right, mist, rng)
    dims = " × ".join(f"{x} m" for x in sorted(t))
    text = (f"A rectangular-based water tank has dimensions {dims}. It contains water to a depth of {d} cm, as shown in "
            f"the left-hand picture. The tank is turned so that a {a} m × {b} m face becomes the base, as shown in the "
            "right-hand picture.\n\nWhat is the depth of the water now?")
    eq = f"{right} cm" + (f" = {show(right)}" if right >= 100 else "")
    sol = (f"The base was {c} m × {b} m, now it is {a} m × {b} m. That is {k} times smaller, so the same water is {k} "
           f"times as deep: {k} × {d} cm = {eq}.")
    water = (100 * b) * (100 * c) * d       # cubes of 1 cm
    return Question(text=text, figure=two_tanks(t, d / 100, right / 100, "m", (f"{d} cm", "?")), choices=choices,
                    answer=ai, solution=sol, check=lambda i: (100 * a) * (100 * b) * to_cm(choices[i]) == water)


@variant(difficulty=3, key_idea="Compare the two bases: when the base gets some times bigger, the water gets the same number of times less deep.")
def lay_down(rng, harder):
    """The other way round: a standing tank is laid on its big side."""
    while True:
        a, b, c = t = rng.choice([x for x in TANKS if x[2] % x[0] == 0])
        d = rng.choice([10, 15, 20, 25, 30, 40, 50])
        k = c // a
        deep = d * k
        if deep > 100 and deep % 100:
            continue
        mist = usable([(deep, "think the depth stays the same"),
                       (deep / 2, "only halve the depth"),
                       (deep * b / c, f"compare {c} m with {b} m, a side that did not change"),
                       (deep - d, "take away one part, but not divide"),
                       (deep / (k + 1), "divide by one too many"),
                       (deep / c, f"divide by {c}, but that side is not {c} times longer than the other one"),
                       (d / b, f"divide by {b} too, a side that did not change"),
                       (deep * k, "make the water deeper, but the base got bigger"),
                       (100 * a, "fill the tank to the top")], d)
        if len(mist) >= 4:
            break
    choices, ai = depth_choices(d, mist, rng)
    dims = " × ".join(f"{x} m" for x in sorted(t))
    text = (f"A rectangular-based water tank has dimensions {dims}. It contains water to a depth of {show(deep)}, as "
            f"shown in the left-hand picture. The tank is closed and turned so that a {b} m × {c} m face becomes the "
            "base, as shown in the right-hand picture.\n\nWhat is the depth of the water now?")
    start = (f"{show(deep)} = {deep} cm. " if deep >= 100 else "")
    sol = (f"The base was {a} m × {b} m, now it is {c} m × {b} m. That is {k} times bigger, so the same water is {k} "
           f"times less deep: {start}{deep} ÷ {k} = {d} cm.")
    water = (100 * a) * (100 * b) * deep
    return Question(text=text, figure=two_tanks(t, d / 100, deep / 100, "m", ("?", show(deep)), True),
                    choices=choices, answer=ai, solution=sol,
                    check=lambda i: (100 * b) * (100 * c) * to_cm(choices[i]) == water)
