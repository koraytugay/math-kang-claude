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

from kangaroo import Fig, Question, anim, variant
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
    "version": 2,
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


# ---------------------------------------------------------------- the animation (practice website)
def animate_turn(a, c, low, unit, show_depth, end, lay=False):
    """The tank from the front (the side b, which we do not see, stays the same). It lies on its side c with water `low` high,
    then stands on its side a. The water is cut into c / a equal parts, which are put on top of each other (lay: the
    other way round, they are put next to each other). show_depth(k): the depth of k parts, as a label."""
    k = c // a
    sc = anim.Scene(2.2 * c + a, c + 0.5, scale=430 / (2.2 * c + a), margin=26)
    px = (2.2 * c + a) / 430
    X = 2.2 * c                                                                                # the standing tank
    lying, standing = [(i * a, 0) for i in range(k)], [(X, i * low) for i in range(k)]
    first, last = (standing, lying) if lay else (lying, standing)
    box = lambda w, h: anim.poly(                                               # noqa: E731
        anim.bar((0, 0), (0, h), 3 * px), anim.bar((w, 0), (w, h), 3 * px), anim.bar((0, 0), (w, 0), 3 * px),
        anim.bar((0, h), (w, h), 3 * px), fill="#222", width=0)
    for i in range(k):
        sc.actor(f"w{i}", [anim.rect(0, 0, a, low, fill=["#7fb8f0", "#a9d2f5"][i % 2], width=0.7)], x=first[i][0], y=first[i][1])
    sc.actor("lies", [box(c, a), anim.text(c / 2, -14 * px, f"{c} {unit}", 16)], o=0 if lay else 1)
    sc.actor("stands", [box(a, c), anim.text(a / 2, -14 * px, f"{a} {unit}", 16)], x=X, o=1 if lay else 0)
    # the tank that turns: around the point where its lower corners meet
    w0, h0 = (a, c) if lay else (c, a)
    sc.actor("turning", [box(w0, h0)], x=X if lay else 0, y=0, o=0)
    was, now = ("stands", "lies") if lay else ("lies", "stands")
    name = f"The base was {(a if lay else c)} {unit} long, now it is {(c if lay else a)} {unit}: {k} times as {'long' if lay else 'short'}."
    sc.step("We look at the tank from the front. " + (f"The water is {show_depth(k)} deep." if lay else f"The water is {show_depth(1)} deep."))
    if lay:                                               # turn to the left, then down on its long side
        sc.step(f"Now the tank is turned. {name}", [anim.move("turning", o=1)],
                [anim.move("turning", x=c, y=0)], [anim.turn(["turning"], (c, 0), -90)],
                [anim.move("lies", o=1), anim.move("turning", o=0), anim.move("stands", o=0.35)])
    else:
        sc.step(f"Now the tank is turned. {name}", [anim.move("turning", o=1)], [anim.move("turning", x=X - c, y=0)],
                [anim.turn(["turning"], (X, 0), 90)],
                [anim.move("stands", o=1), anim.move("turning", o=0), anim.move("lies", o=0.35)])
    order = list(range(k - 1, -1, -1)) if lay else list(range(k))
    sc.step(f"The water stays the same. Cut it into {k} equal parts and put them " + ("next to each other." if lay else
            "on top of each other."), *[[anim.move(f"w{i}", x=last[i][0], y=last[i][1], hop=0.3 * a)] for i in order],
            ms=min(900, 3600 // k))
    sc.step(end)
    return sc.data


def animate_layers(w, dep, h, d, total, end, count=False):
    """Layer by layer. Left: one layer from above. Right: the tank from the front, d layers of water.
    count: the water is poured in until `total` litres are used."""
    sc = anim.Scene(2 * w + 2.5, max(h, dep) + 1.2, scale=min(40, 380 / (2 * w + 2.5)), margin=48)
    X, one = w + 2.5, w * dep
    sc.actor("top", [anim.rect(x, y, 1, 1, fill="#a9d2f5") for y in range(dep) for x in range(w)]
             + [anim.text(w / 2, dep + 0.55, "one layer from above", 14)], o=0)
    for j in range(d):
        sc.actor(f"l{j}", [anim.rect(x, 0, 1, 1, fill=["#7fb8f0", "#a9d2f5"][j % 2]) for x in range(w)], x=X, y=j + 1.5, o=0)
        sc.actor(f"n{j}", [anim.text(0, 0, one * (j + 1), 16)], x=X - 0.5, y=j + 0.5, o=0)
    sc.actor("tank", [anim.poly(anim.bar((0, 0), (0, h), 0.08), anim.bar((w, 0), (w, h), 0.08), anim.bar((0, 0), (w, 0), 0.08),
                                fill="#222", width=0), anim.text(w / 2, h + 0.55, "the tank from the front", 14)], x=X)
    sc.step(f"One layer on the base has {w} × {dep} = {one} cubes. That is {one} litres.", [anim.move("top", o=1)])
    for j in range(d):
        left = total - one * (j + 1)
        sc.step(f"{'1 layer' if j == 0 else f'{j + 1} layers'}: {one * (j + 1)} litres."
                + ((f" {left} litres are left to pour in." if left else " All the water is in.") if count else ""),
                [anim.move(f"l{j}", y=j, o=1)], [anim.move(f"n{j}", o=1)])
    sc.step(end)
    return sc.data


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
    scene = animate_layers(w, dep, h, d, right, f"The water is {d} layers deep: {d} × {w * dep} = {right} litres.")
    return Question(text=text, animation=scene,
                    figure=tank(w, dep, h, d, 90 / max(w, h), "dm", f"{d} dm"), choices=choices,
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
    scene = animate_layers(w, dep, h, d, total, f"{total} litres make {d} layers, and each layer is 1 dm deep: the water is {d} dm deep.", True)
    return Question(text=text, animation=scene,
                    figure=tank(w, dep, h, 0, 90 / max(w, h), "dm"), choices=choices, answer=ai,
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
    scene = animate_turn(a, c, d, "dm", lambda k: f"{k * d} dm",
                         f"{c // a} parts on top of each other: {c // a} × {d} = {right}. The water is {right} dm deep now.")
    return Question(text=text, animation=scene,
                    figure=two_tanks(t, d, right, "dm", (f"{d} dm", "?")), choices=choices, answer=ai,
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
    scene = animate_turn(a, c, d / 100, "m", lambda k: show(k * d),
                         f"{k} parts on top of each other: {k} × {d} cm = {eq}. That is how deep the water is now.")
    return Question(text=text, animation=scene,
                    figure=two_tanks(t, d / 100, right / 100, "m", (f"{d} cm", "?")), choices=choices,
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
    scene = animate_turn(a, c, d / 100, "m", lambda k: show(k * d),
                         f"The {k} parts lie next to each other. Each is {deep} ÷ {k} = {d} cm high, so the water is {d} cm deep now.",
                         lay=True)
    return Question(text=text, animation=scene,
                    figure=two_tanks(t, d / 100, deep / 100, "m", ("?", show(deep)), True),
                    choices=choices, answer=ai, solution=sol,
                    check=lambda i: (100 * b) * (100 * c) * to_cm(choices[i]) == water)
