"""2007 Q21 - growing grids of black and white cells: how many white cells next?

Original: three diagrams - 3 x 3 with 1 black cell (8 white), 5 x 5 with 4 black
(21 white), 7 x 7 with 9 black (40 white). If the pattern continues, how many
white cells will the next diagram have?  A 50  B 60  C 65  D 70  E 75.
Next: 9 x 9 = 81 cells, 4 x 4 = 16 black, 81 - 16 = 65.  Answer: C.

Core skill: describing a growing pattern by how it is built (side 3, 5, 7, ...;
black cells 1, 2 x 2, 3 x 3, ...) instead of guessing from the differences
of the numbers alone (8, 21, 40 -> +13, +19 -> +25 is right too, but harder).
"""
from reportlab.lib import colors

from kangaroo.choices import Choices
from kangaroo import Fig, Question, anim, numeric_choices, value_check, variant
from kangaroo.figures import column, row

META = {
    "source": "set-03/by_level/Grade_03-04/2007 Q21",
    "skill": "Growing patterns: describe how each diagram is built, then count cells = total − black",
    "topics": ["patterns", "counting"],
    "keywords": ["growing patterns", "grid patterns"],
    "sticker": ("🌻", "Pattern gardener"),   # earned when this skill is solid (website)
    "version": 4,
}

ORD = {1: "1st", 2: "2nd", 3: "3rd"}


def ordinal(n):
    return ORD.get(n, f"{n}th")


def dots(k):
    """Family A (the original): (2k+1) x (2k+1) with black cells at odd-odd places (k x k of them)."""
    n = 2 * k + 1
    return n, {(x, y) for x in range(1, n, 2) for y in range(1, n, 2)}


def framed(k):
    """Family B: a k x k black square with a white border around it."""
    n = k + 2
    return n, {(x, y) for x in range(1, n - 1) for y in range(1, n - 1)}


FAMILIES = {"dots": dots, "framed": framed}


def extend(shown, steps_on):
    """Answer checks: continue the numbers of the three shown diagrams by their differences
    (the step grows by the same amount each time) - using nothing but what is in the picture."""
    a, b, c = shown
    dd = (c - b) - (b - a)
    x, step = c, c - b
    for _ in range(steps_on):
        step += dd
        x += step
    return x


def counts(fam, ks, what="white"):
    """White / black / all cells of the shown diagrams, counted cell by cell."""
    out = []
    for k in ks:
        n, b = FAMILIES[fam](k)
        grid = [[(x, y) in b for x in range(n)] for y in range(n)]
        out.append(sum(row.count(False) for row in grid) if what == "white"
                   else sum(row.count(True) for row in grid) if what == "black" else n * n)
    return out


def grid_pic(n, black, caption, cell=6.5):
    f = Fig(n, n, scale=cell, margin=2)
    for x in range(n):
        for y in range(n):
            f.rect(x, y, 1, 1, fill=colors.black if (x, y) in black else colors.white, width=0.6)
    cap = Fig(10, 1, scale=9, margin=0)
    cap.text(5, 0.5, caption, size=9)
    return column([f.drawing(), cap.drawing()], gap=2)


def white(fam, k):
    n, b = FAMILIES[fam](k)
    return n * n - len(b)


def _show(fam, ks, captions=True):
    pics = []
    for k in ks:
        n, b = FAMILIES[fam](k)
        pics.append(grid_pic(n, b, f"{n * n - len(b)} white cells" if captions else ordinal(k)))
    return row(pics, gap=14)


# ---------------------------------------------------------------- the animation (practice website)
def _grid(sc, name, n, x, y, side, **state):
    """An empty n x n square, `side` wide in the scene."""
    u = side / n
    t = 1 / sc.scale
    lines = [anim.bar((k * u, 0), (k * u, side), t) for k in range(n + 1)] + [anim.bar((0, k * u), (side, k * u), t) for k in range(n + 1)]
    return sc.actor(name, [anim.rect(0, 0, side, side, fill="#ffffff", width=1.2), anim.poly(*lines, fill="#666", width=0)], x=x, y=y, **state)


def animate_growth(fam, m, ask, first=1):
    """The shown diagrams one after the other, then number m: push its black cells together. ask: white, black, all or which."""
    big = FAMILIES[fam](m)[0]
    side = 10.0
    sc = anim.Scene(side, side, scale=30, margin=14)
    u = side / big
    ks = [first, first + 1, first + 2] + ([] if ask != "which" else list(range(first + 3, m)))
    for k in ks:
        n, black = FAMILIES[fam](k)
        _grid(sc, f"g{k}", n, 0, 0, n * u, o=1 if k == first else 0)
        sc.actor(f"b{k}", [anim.poly(*[anim.rect(x * u, y * u, u, u)["polys"][0] for x, y in sorted(black)], fill="#222", width=0.5)], o=1 if k == first else 0)
    n, black = FAMILIES[fam](m)
    _grid(sc, "g", n, 0, 0, side, o=0)
    dots_ = fam == "dots"
    cells = sorted(black)
    for x, y in cells:
        sc.actor(f"c{x}_{y}", [anim.rect(0, 0, u, u, fill="#222", width=0.5)], x=x * u, y=y * u, o=0)
    white_ = lambda k: FAMILIES[fam](k)[0] ** 2 - k * k                                                               # noqa: E731
    last = None
    for k in ks:
        n_ = FAMILIES[fam](k)[0]
        say = f"{'Start with this diagram' if last is None else 'The next one'}: {n_} × {n_} cells, and {k} × {k} black ones"
        if ask == "which":
            say += f". White: {n_ * n_} - {k * k} = {white_(k)}."
        else:
            say += "." if last is None else f". The side grows by {2 if fam == 'dots' else 1}" + (", the black part by 1 each way." if k == first + 1 else " again.")
        sc.step(say, *([[anim.move([f"g{last}", f"b{last}"], o=0), anim.move([f"g{k}", f"b{k}"], o=1)]] if last else []))
        last = k
    names = [f"c{x}_{y}" for x, y in cells]
    skip = m - last > 1
    sc.step(f"{'Go on like this until' if skip else 'Now'} the {ordinal(m)} diagram: {n} × {n} cells, and {m} × {m} black ones." if first == 1 else
            f"{'Go on like this two times more' if skip else 'Now the next diagram'}: {n} × {n} cells, and {m} × {m} black ones.",
            [anim.move([f"g{last}", f"b{last}"], o=0), anim.move(["g"] + names, o=1)])
    if ask == "all":
        sc.step(f"All the cells: {n} × {n} = {n * n}.")
        return sc.data
    if dots_:
        sc.step(f"Push the black cells together: {m} rows of {m}. {m} × {m} = {m * m} black cells.",
                [anim.move(f"c{x}_{y}", x=(x - 1) // 2 * u, y=side - (m - (y - 1) // 2) * u) for x, y in cells])
    if ask in ("white", "which"):
        sc.step(f"The white cells are all the rest: {n} × {n} - {m} × {m} = {n * n} - {m * m} = {n * n - m * m}."
                + (f" That is the {ordinal(m)} diagram!" if ask == "which" else ""))
    sc.ending(f"{fam} {m} {ask}")
    return sc.data


@variant(difficulty=1, rungs=("aligned", "harder"),
         key_idea="Describe how each diagram is built: the side grows by 2 and the black part is 1 × 1, 2 × 2, 3 × 3; then build the next one.")
def next_white(rng, harder):
    """The original."""
    s = rng.choice([1, 2]) if harder else 1
    ks = [s, s + 1, s + 2]
    k = s + 3
    n, b = dots(k)
    ans = n * n - len(b)
    w = [white("dots", j) for j in ks]
    text = ("These diagrams follow a pattern of black and white cells. If the pattern continues, how many "
            "white cells will the next diagram have?")
    sol = (f"The sides grow by 2 and the black cells are 1 × 1, 2 × 2, 3 × 3, ... The next diagram is "
           f"{n} × {n} = {n * n} cells with {k} × {k} = {k * k} black: {n * n} − {k * k} = {ans}.")
    mistakes = [(w[-1] + (w[-1] - w[-2]), "add the same step again"), (n * n, "forget to take away the black cells"),
                (n * n - (k - 1) ** 2, "use the black square of the last diagram"),
                (n * n - k, f"take away {k} black cells instead of {k} × {k}"),
                ((n - 2) ** 2 - (k - 1) ** 2, "give the white cells of the last diagram")]
    choices, ai = numeric_choices(ans, mistakes, rng, lo=1, step=5 if ans % 5 == 0 else 1)
    scene = animate_growth("dots", k, "white", first=s)
    return Question(animation=scene, text=text, figure=_show("dots", ks), choices=choices, answer=ai, solution=sol,
                    check=value_check(choices, extend(counts("dots", ks), k - ks[-1])))


@variant(difficulty=1, rungs=("easier", "aligned"),
         key_idea="The white border is the big square without the black square inside it.")
def border_next(rng, harder):
    """A white border around a black square."""
    s = rng.choice([1, 2, 3]) if harder else 1
    ks = [s, s + 1, s + 2]
    k = s + 3 if not harder else s + 4
    which = "next diagram" if k == s + 3 else "diagram after the next one"
    n, b = framed(k)
    ans = n * n - len(b)
    text = (f"These diagrams follow a pattern: a black square with a white border around it. "
            f"How many white cells will the {which} have?")
    article = "an" if str(n).startswith("8") or n in (11, 18) else "a"
    sol = (f"The border of {article} {n} × {n} square has {n} + {n} + {n - 2} + {n - 2} = {ans} cells "
           f"(or {n} × {n} − {k} × {k} = {ans}).")
    mistakes = [(4 * n, "count the corner cells twice"), (n * n, "forget to take away the black square"),
                (ans - 4, "forget the 4 corner cells"), (k * k, "count the black cells"),
                (white("framed", k - 1), "stop one diagram too early"), (white("framed", k + 1), "go one diagram too far")]
    choices, ai = numeric_choices(ans, mistakes, rng, lo=1)
    scene = animate_growth("framed", k, "white", first=s)
    return Question(animation=scene, text=text, figure=_show("framed", ks), choices=choices, answer=ai, solution=sol,
                    check=value_check(choices, extend(counts("framed", ks), k - ks[-1])))


@variant(difficulty=2, rungs=("harder", "harder"),
         key_idea="Find the rule from the number of the diagram, side 2 × k + 1 with k × k black, instead of drawing every diagram.")
def far_diagram(rng, harder):
    """Jump further ahead: the 5th or 6th diagram."""
    m = rng.choice([6, 7]) if harder else rng.choice([5, 6])
    n, b = dots(m)
    ans = n * n - len(b)
    text = (f"The diagrams below are the 1st, 2nd and 3rd of a pattern. How many white cells will the "
            f"{ordinal(m)} diagram have?")
    sol = (f"Diagram number k is (2k + 1) × (2k + 1) with k × k black cells. The {ordinal(m)}: "
           f"{n} × {n} − {m} × {m} = {n * n} − {m * m} = {ans}.")
    mistakes = [(n * n, "forget to take away the black cells"), (white("dots", m - 1), "stop one diagram too early"),
                (white("dots", m + 1), "go one diagram too far"),
                ((2 * m) ** 2 - m * m, f"make the side 2 × {m} instead of 2 × {m} + 1"), (m * m, "count the black cells")]
    choices, ai = numeric_choices(ans, mistakes, rng, lo=1)
    scene = animate_growth("dots", m, "white")
    return Question(animation=scene, text=text, figure=_show("dots", [1, 2, 3]), choices=choices, answer=ai, solution=sol,
                    check=value_check(choices, extend(counts("dots", [1, 2, 3]), m - 3)))


@variant(difficulty=2, rungs=("easier", "easier"),
         key_idea="Find how the side and the black square grow with the number of the diagram, then use that rule.")
def black_and_total(rng, harder):
    """How many black cells / cells in all in a later diagram?"""
    m = rng.choice([5, 6, 8]) if harder else rng.choice([4, 5])
    n, b = dots(m)
    ask_total = rng.random() < 0.5
    ans = n * n if ask_total else m * m
    text = (f"The diagrams below are the 1st, 2nd and 3rd of a pattern. How many "
            f"{'cells in all' if ask_total else 'black cells'} will the {ordinal(m)} diagram have?")
    sol = (f"The {ordinal(m)} diagram is {n} × {n} = {n * n} cells, with {m} × {m} = {m * m} black ones.")
    mistakes = ([(m * m, "count only the black cells"), ((n - 1) ** 2, "make the side one cell too short"),
                 ((n + 1) ** 2, "make the side one cell too long"), (n * 4, "count only the border"),
                 (n * n - m * m, "count only the white cells")] if ask_total
                else [(2 * m, "double the number of the diagram instead of multiplying it by itself"),
                      ((m - 1) ** 2, "stop one diagram too early"), ((m + 1) ** 2, "go one diagram too far"),
                      (n, "give the side of the diagram"), (n * n - m * m, "count the white cells")])
    choices, ai = numeric_choices(ans, mistakes, rng, lo=1)
    scene = animate_growth("dots", m, "all" if ask_total else "black")
    return Question(animation=scene, text=text, figure=_show("dots", [1, 2, 3]), choices=choices, answer=ai, solution=sol,
                    check=value_check(choices, extend(counts("dots", [1, 2, 3], "all" if ask_total else "black"), m - 3)))


@variant(difficulty=3, rungs=("harder", "harder"),
         key_idea="Work out the white cells of the diagrams one after another until you reach the number you want.")
def which_diagram(rng, harder):
    """Reverse: which diagram has W white cells?"""
    fam = rng.choice(["dots", "framed"]) if harder else "dots"
    m = rng.randint(5, 9) if harder else rng.randint(4, 6)
    W = white(fam, m)
    text = (f"The diagrams below are the 1st, 2nd and 3rd of a pattern. One diagram further on has "
            f"exactly {W} white cells. Which one is it?")
    n, b = FAMILIES[fam](m)
    sol = (f"Try the diagrams one by one: the {ordinal(m)} is {n} × {n} = {n * n} cells with {len(b)} black, "
           f"so {W} white.")
    vals = sorted({m} | set(rng.sample([v for v in range(max(4, m - 3), m + 5) if v != m], 4)))
    labels = Choices([f"the {ordinal(v)}" for v in vals],
                     {i: f"miss that the {ordinal(v)} diagram has {white(fam, v)} white cells" for i, v in enumerate(vals) if v != m})
    scene = animate_growth(fam, m, "which")
    return Question(animation=scene, text=text, figure=_show(fam, [1, 2, 3], captions=False), choices=labels,
                    answer=vals.index(m), solution=sol,
                    check=lambda i: extend(counts(fam, [1, 2, 3]), vals[i] - 3) == W)
