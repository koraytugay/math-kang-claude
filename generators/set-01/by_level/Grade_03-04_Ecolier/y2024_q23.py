"""2024 Q23 (Ecolier, Grade 3-4) - which figure can (not) be built from three given parts.

Original: Kanga wants to build a figure out of three parts made of cubes: a T of 4 cubes, an
L of 3 cubes and an L of 4 cubes (all flat, one cube deep). He can also rotate or flip the
parts. Which of the five figures (11 cubes each) can he NOT make?
Answer: E (a 3 x 3 block with one cube on top of each top corner).

Core skill: fitting pieces into a shape in your head. Start where there is only one way to fit a
piece (a corner, a cube that sticks out), then see what is left. Every figure has the right
number of cubes, so counting alone does not help.
Printed in black and white: cubes are outlined, the sides are light grey.
"""
from kangaroo.choices import Choices
from kangaroo import Question, anim, numeric_choices, value_check, variant
from kangaroo.cubes import draw_cubes
from kangaroo.fitting import YELLOW, Fit, fill_scene
from kangaroo.polyomino import covers, normalize, orientations, placements, same_shape, tilings

META = {
    "source": "set-01/by_level/Grade_03-04_Ecolier/2024 Q23",
    "skill": "Fit given pieces into a shape: start where a piece fits only one way, then look at what is left",
    "topics": ["spatial", "geometry", "logic"],
    "keywords": ["building with parts", "fitting pieces"],
    "sticker": ("🏗️", "Master builder"),   # earned when this skill is solid (website)
    "version": 3,
}

PIECES = {
    "T": frozenset({(0, 1), (1, 1), (2, 1), (1, 0)}),
    "L3": frozenset({(0, 0), (1, 0), (1, 1)}),
    "L4": frozenset({(0, 0), (0, 1), (0, 2), (1, 2)}),
    "I3": frozenset({(0, 0), (1, 0), (2, 0)}),
    "S": frozenset({(0, 0), (1, 0), (1, 1), (2, 1)}),
    "O": frozenset({(0, 0), (1, 0), (0, 1), (1, 1)}),
    "I4": frozenset({(0, 0), (1, 0), (2, 0), (3, 0)}),
    "I2": frozenset({(0, 0), (1, 0)}),
}
ORIGINAL = ["T", "L3", "L4"]


# ------------------------------------------------------------------ shapes
def connected(cells):
    cells = set(cells)
    start = next(iter(cells))
    seen, todo = {start}, [start]
    while todo:
        x, y = todo.pop()
        for n in ((x + 1, y), (x - 1, y), (x, y + 1), (x, y - 1)):
            if n in cells and n not in seen:
                seen.add(n)
                todo.append(n)
    return len(seen) == len(cells)


def size_ok(cells, w=6, h=5):
    c = normalize(cells)
    return max(x for x, _ in c) < w and max(y for _, y in c) < h


def build(rng, names, w=6, h=5):
    """A random figure made of the pieces, each touching the ones before."""
    while True:
        region = set()
        okay = True
        for name in names:
            o = rng.choice(orientations(PIECES[name]))
            if not region:
                region |= o
                continue
            spots = []
            for dx in range(-4, 8):
                for dy in range(-4, 7):
                    cells = {(x + dx, y + dy) for x, y in o}
                    if cells & region:
                        continue
                    touch = any((x + a, y + b) in region for x, y in cells
                                for a, b in ((1, 0), (-1, 0), (0, 1), (0, -1)))
                    if touch and size_ok(region | cells, w, h):
                        spots.append(cells)
            if not spots:
                okay = False
                break
            region |= rng.choice(spots)
        if okay:
            return normalize(region)


def spoil(rng, region, pieces, w=6, h=5):
    """Move one cube: same number of cubes, still in one piece, but the parts no longer fit."""
    region = set(region)
    for _ in range(200):
        out = rng.choice(sorted(region))
        rest = region - {out}
        if not connected(rest):
            continue
        spots = sorted({(x + a, y + b) for x, y in rest for a, b in ((1, 0), (-1, 0), (0, 1), (0, -1))} - region)
        new = rest | {rng.choice(spots)}
        if size_ok(new, w, h) and not tilings(new, pieces):
            return normalize(new)
    return None


def distinct(shapes, s):
    return all(not same_shape(s, t) for t in shapes)


def pic(cells, scale=10):
    return draw_cubes({(x, 0, y) for x, y in cells}, scale=scale)


def _label(d, items, scale, margin=4):
    """Write labels above a draw_cubes drawing: items = [(x in cube units, text)]."""
    from reportlab.graphics.shapes import String
    h = d.height
    d.height = h + 14
    for x, t in items:
        d.add(String(margin + x * scale, h + 2, t, textAnchor="middle", fontName="Times-Bold", fontSize=10))
    return d


def parts_pic(names):
    """The parts in a row (as one drawing, with gaps)."""
    cubes, x0 = set(), 0
    for n in names:
        c = PIECES[n]
        cubes |= {(x + x0, 0, y) for x, y in c}
        x0 += max(x for x, _ in c) + 3
    return draw_cubes(cubes, scale=11)


def _names(rng, harder, k=3):
    if not harder and rng.random() < 0.5 and k == 3:
        return list(ORIGINAL)
    pool = ["T", "L3", "L4", "I3", "S", "O", "I4"]
    return rng.sample(pool, k)


def _text(k):
    return (f"Kanga wants to build a flat figure out of these {k} parts made of cubes (the picture). "
            "He must use every part once, and he can turn the parts or flip them over. ")


# ---------------------------------------------------------------- the animation (practice website)
def animate_build(region, names):
    pieces = [PIECES[n] for n in names]
    return fill_scene(region, pieces, tilings(region, pieces)[0],
                      f"The figure has {len(region)} cubes, and the parts have {' + '.join(str(len(p)) for p in pieces)} = {len(region)}. "
                      "Now try if they fit.", "Every part is used and there is no gap. This figure can be made!", sizes=True)


def _best_tries(region, pieces):
    """Ways to put in all the parts but one: (used, last part), for every last part the way that looks closest."""
    out = []
    for last in range(len(pieces)):
        first = [i for i in range(len(pieces)) if i != last]
        ways = [([(i, p) for i, p in zip(first, ps)], frozenset(region).difference(*ps))
                for ps in _lay(frozenset(region), [pieces[i] for i in first])]
        if ways:                                    # what is left in one group if possible
            used, left = min(ways, key=lambda w: (not connected(w[1]), sorted(map(sorted, w[1:]))))
            out.append((used, last, left))
    return out


def _lay(region, pieces):
    if not pieces:
        return [[]]
    return [[p] + rest for p in placements(region, pieces[0]) for rest in _lay(region - p, pieces[1:])]


def animate_impossible(region, names):
    """Two tries that nearly work: what is left never has the shape of the last part."""
    pieces = [PIECES[n] for n in names]
    f = Fit(region, pieces, sizes=True)
    f.sc.step(f"The figure has {len(region)} cubes, and so have the parts together. So counting is not enough. Try to fill it!")
    tries = _best_tries(region, pieces)[:2]
    for t, (used, last, left) in enumerate(tries):
        ph = []
        for i, cells in used:
            ph += f.phases(i, cells)[0]
        f.sc.step(f"{'Put two parts in' if t == 0 else 'Try it with other parts'}. What is left (yellow) does not have the shape of the "
                  "last part.", *ph, [f.colour(left)], ms=700)
        f.sc.step("So that does not work. Take them out again.", f.back(*[i for i, _ in used]) + [f.colour(left, "#fff")])
    f.sc.step("It is the same for every way you try: there is always a gap that no part fits. This figure cannot be made.")
    f.sc.ending(sorted(region))
    return f.sc.data


def animate_third(region, pieces, k):
    """The two known parts go in; what is left is the third one."""
    f = Fit(region, pieces, sizes=True)
    a, b, c = map(len, pieces)
    f.sc.step(f"The figure has {len(region)} cubes. The two parts have {a} + {b} = {a + b}. So the third part has "
              f"{len(region)} - {a + b} = {c} cubes.", [anim.move(["p2", "size2"], o=0)])
    sol = dict(tilings(region, pieces)[0])
    ph = f.phases(0, sol[0])[0] + f.phases(1, sol[1])[0]
    f.sc.step("Put the two parts into the figure.", *ph)
    f.sc.step("What is left (yellow) is the third part.", [f.colour(sol[2])])
    ph, how = f.phases(2, sol[2])
    f.sc.step(f"This part has exactly that shape{f', {how}' if how else ''}.", [anim.move("p2", o=1)], *ph)
    f.sc.ending(f"{k} {sorted(region)}")
    return f.sc.data


def animate_spare(region, shown, ai):
    pieces = [PIECES[n] for n in shown]
    keep = [i for i in range(4) if i != ai]
    total, n = sum(map(len, pieces)), len(region)
    f = Fit(region, pieces, sizes=True)
    f.sc.step(f"The parts have {' + '.join(str(len(p)) for p in pieces)} = {total} cubes. The figure has {n}. So the part left over has "
              f"{total} - {n} = {total - n} cubes.")
    f.fill([(keep[i], c) for i, c in tilings(region, [pieces[i] for i in keep])[0]])
    f.sc.step("The figure is full. The yellow part is left over.", [anim.move(f"p{ai}", f=YELLOW)])
    f.sc.ending(f"{shown[ai]} {sorted(region)}")
    return f.sc.data


# ------------------------------------------------------------------ variants
def _options(rng, names, good_count):
    """good_count figures that can be built, the rest cannot; all different."""
    pieces = [PIECES[n] for n in names]
    while True:
        goods, bads = [], []
        tries = 0
        while len(goods) < good_count and tries < 200:
            tries += 1
            g = build(rng, names)
            if distinct(goods, g):
                goods.append(g)
        while len(bads) < 5 - good_count and tries < 400:
            tries += 1
            b = spoil(rng, rng.choice(goods) if goods else build(rng, names), pieces)
            if b and distinct(goods + bads, b):
                bads.append(b)
        if len(goods) == good_count and len(bads) == 5 - good_count:
            return goods, bads


@variant(difficulty=1,
         key_idea="Every figure has the right number of cubes, so start where only one part can fit, like a cube that sticks out, and see what is left.")
def can_make(rng, harder):
    """Which figure CAN he make? (one can, four cannot)"""
    names = _names(rng, harder)
    pieces = [PIECES[n] for n in names]
    goods, bads = _options(rng, names, 1)
    opts = goods + bads
    rng.shuffle(opts)
    ai = opts.index(goods[0])
    gaps = Choices(list("ABCDE"), {i: "miss that this figure always leaves a gap that no part fits" for i in range(5) if i != ai})
    text = _text(len(names)) + "Which of these figures <b>can</b> he make?"
    sol = (f"Every figure has {sum(len(p) for p in pieces)} cubes, so count is not enough. Start with a cube that "
           "sticks out: only one part can fill it. Only one figure can be filled completely.")
    scene = animate_build(opts[ai], names)
    return Question(text=text, animation=scene,
                    figure=parts_pic(names), choices=gaps,
                    choice_figures=[pic(o) for o in opts], answer=ai, solution=sol,
                    check=lambda i: covers(opts[i], pieces))


@variant(difficulty=2,
         key_idea="Try to fill each figure with the parts, starting at a corner or a cube that sticks out, and look for a gap that no part fits.")
def cannot_make(rng, harder):
    """The original: which figure can he NOT make?"""
    names = _names(rng, harder)
    pieces = [PIECES[n] for n in names]
    goods, bads = _options(rng, names, 4)
    opts = goods + bads
    rng.shuffle(opts)
    ai = opts.index(bads[0])
    text = _text(len(names)) + "Which of these figures can he <b>not</b> make?"
    sol = ("Try to fill each figure with the parts, starting at a corner or a cube that sticks out. Four figures "
           f"can be filled; in figure {'ABCDE'[ai]} there is always a gap that no part fits.")
    scene = animate_impossible(opts[ai], names)
    return Question(text=text, animation=scene,
                    figure=parts_pic(names), choices=Choices(list("ABCDE"), {i: "miss how the parts fill this figure" for i in range(5) if i != ai}),
                    choice_figures=[pic(o) for o in opts], answer=ai, solution=sol,
                    check=lambda i: not covers(opts[i], pieces))


@variant(difficulty=1,
         key_idea="Find one part inside the figure; what is left must be exactly the other part.")
def two_parts(rng, harder):
    """Only two parts: which figure can he make?"""
    names = rng.sample(["T", "L3", "L4", "I3", "S", "O"], 2)
    pieces = [PIECES[n] for n in names]
    goods, bads = _options(rng, names, 1)
    opts = goods + bads
    rng.shuffle(opts)
    ai = opts.index(goods[0])
    text = _text(2) + "Which of these figures <b>can</b> he make?"
    sol = (f"Look for one part inside the figure; what is left must be the other part. That works only "
           f"for figure {'ABCDE'[ai]}.")
    scene = animate_build(opts[ai], names)
    return Question(text=text, animation=scene,
                    figure=parts_pic(names), choices=Choices(list("ABCDE"), {i: "miss that this figure always leaves a gap that no part fits" for i in range(5) if i != ai}),
                    choice_figures=[pic(o) for o in opts], answer=ai, solution=sol,
                    check=lambda i: covers(opts[i], pieces))


@variant(difficulty=3,
         key_idea="Count the cubes first to know how big the third part is, then put the two parts in and look at the shape that is left.")
def missing_part(rng, harder):
    """He used two known parts and one more: which part is the third?"""
    while True:
        names = _names(rng, harder)
        region = build(rng, names)
        known, secret = names[:2], names[2]
        candidates = [n for n in PIECES if n not in known and n != secret]
        rng.shuffle(candidates)
        wrong = [n for n in candidates if not tilings(region, [PIECES[k] for k in known] + [PIECES[n]])][:4]
        if len(wrong) == 4:
            break
    opts = wrong + [secret]
    rng.shuffle(opts)
    text = (f"Kanga built this flat figure out of {len(names)} parts made of cubes, turned or flipped. Two of the "
            f"parts are shown next to it. Which part is the third one?")
    sol = (f"The figure has {len(region)} cubes and the two parts have "
           f"{len(PIECES[known[0]]) + len(PIECES[known[1]])}, so the third part has {len(PIECES[secret])} cubes. "
           f"Put the two parts into the figure; what is left has the shape of part {'ABCDE'[opts.index(secret)]}.")
    w0 = max(a for a, _ in PIECES[known[0]]) + 1
    w1 = max(a for a, _ in PIECES[known[1]]) + 1
    wr = max(a for a, _ in region) + 1
    x1, x2 = w0 + 2, w0 + w1 + 7
    cubes = ({(x, 0, y) for x, y in PIECES[known[0]]} | {(x + x1, 0, y) for x, y in PIECES[known[1]]}
             | {(x + x2, 0, y) for x, y in region})
    fig = _label(draw_cubes(cubes, scale=11), [(w0 / 2, "part"), (x1 + w1 / 2, "part"),
                                               (x2 + wr / 2, "the figure")], 11)
    size = len(PIECES[secret])
    why = lambda n: (f"miss that this part has {len(PIECES[n])} cubes, not {size}" if len(PIECES[n]) != size
                     else "count the cubes but not check the shape that is left")
    scene = animate_third(region, [PIECES[n] for n in known + [secret]], secret)
    return Question(text=text, animation=scene,
                    figure=fig, choices=Choices(list("ABCDE"), {i: why(n) for i, n in enumerate(opts) if n != secret}),
                    choice_figures=[pic(PIECES[n], scale=11) for n in opts], answer=opts.index(secret),
                    solution=sol,
                    check=lambda i: covers(region, [PIECES[k] for k in known] + [PIECES[opts[i]]]))


@variant(difficulty=3,
         key_idea="Count first: the left-over part has as many cubes as the parts have more than the figure; then check that the other three really fit.")
def left_over(rng, harder):
    """Four parts are shown; he builds the figure with three of them. Which part is left over?"""
    while True:
        names = rng.sample(["T", "L3", "L4", "I3", "S", "O", "I4"], 4)
        used = names[:3]
        region = build(rng, used)
        fits = [n for n in names if covers(region, [PIECES[m] for m in names if m != n])]
        if fits == [names[3]]:
            break
    shown = list(names)
    rng.shuffle(shown)
    spare = names[3]
    text = ("Kanga has these 4 parts made of cubes (numbered 1 to 4). He builds "
            "the flat figure on the right with <b>three</b> of them, turned or flipped. Which part is left over?")
    cubes, x0, labels = set(), 0, []
    for k, n in enumerate(shown):
        cubes |= {(x + x0, 0, y) for x, y in PIECES[n]}
        w = max(x for x, _ in PIECES[n]) + 1
        labels.append((x0 + w / 2, str(k + 1)))
        x0 += w + 2
    cubes |= {(x + x0 + 2, 0, y) for x, y in region}
    fig = _label(draw_cubes(cubes, scale=10), labels, 10)
    ai = shown.index(spare)
    total = sum(len(PIECES[n]) for n in names)

    def why(i):
        if i == 4:
            return f"miss that the parts have {total} cubes and the figure only {len(region)}"
        rest = total - len(PIECES[shown[i]])
        if rest != len(region):
            return f"miss that the other three parts have {rest} cubes, not {len(region)}"
        return "count the cubes but not check that the other three parts really fit"
    choices = Choices([f"part {i + 1}" for i in range(4)] + ["none, he needs all 4"], {i: why(i) for i in range(5) if i != ai})
    sol = (f"The figure has {len(region)} cubes and the parts have {total} together, so the left-over part has "
           f"{total - len(region)} cubes. Then check which three parts really fill the figure: part {ai + 1} is "
           "left over.")

    def check(i):
        if i == 4:
            return covers(region, [PIECES[n] for n in shown])
        return covers(region, [PIECES[n] for j, n in enumerate(shown) if j != i])
    scene = animate_spare(region, shown, ai)
    return Question(text=text, animation=scene,
                    figure=fig, choices=choices, answer=ai,
                    solution=sol, check=check)
