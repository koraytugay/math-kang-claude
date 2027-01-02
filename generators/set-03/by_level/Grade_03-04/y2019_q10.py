"""2019 Q10 (Canada, Grade 3-4) - finish the cube: how many small cubes are still missing?

Original: Edgar builds a cube of small cubes. He already arranged several of them as shown in the figure. What
the smallest number of such cubes he should add in order to finish the work?
(A) 10  (B) 17  (C) 19  (D) 28  (E) 56      Answer key: C.
Figure: a building 3 cubes long with one tower 3 cubes high, 8 cubes in all; no box is drawn around it.

Solution: the longest side is 3 cubes, so the smallest cube has 3 x 3 x 3 = 27 cubes. 27 - 8 = 19.

Core skill: nobody says how big the cube is. All sides of a cube are equally long, so the longest side of the building
decides; then count what is there (hidden cubes too) and subtract. 2007 Q14 (the aquarium) gives the size, this one
does not. Traps: making only the building's own box full, forgetting hidden cubes, 3 x 3 instead of 3 x 3 x 3.

Answer checks try every cube size and count the empty places one by one.
"""
from kangaroo import Question, numeric_choices, value_check, variant
from kangaroo.cubes import draw_cubes
from kangaroo.cubestack import Box, cells_of, empty_places, heights, hidden

META = {
    "source": "set-03/by_level/Grade_03-04/2019 Q10",
    "skill": "A cube is equally long, wide and tall: the longest side of the building tells how big the cube must be; "
             "then take away the cubes that are there, hidden ones too",
    "topics": ["counting", "spatial", "geometry"],
    "keywords": ["finish the cube", "missing cubes", "cube size"],
    "sticker": ("🧰", "Cube finisher"),   # earned when this skill is solid (website)
    "rungs": ("aligned", "aligned", "harder", "harder"),
    "version": 1,
}

NAMES = ["Edgar", "Mia", "Leo", "Sara", "Tom", "Nina", "Ali", "Zoe"]
RULE = ("Every cube stands on the table or on another cube, and there are no cubes hidden behind the building.")


def size_of(h):
    """(long, deep, tall) of the building."""
    cells = cells_of(h)
    return tuple(max(c[i] for c in cells) - min(c[i] for c in cells) + 1 for i in range(3))


def building(rng, n, lo, hi, want=lambda s: True):
    """A building whose longest side is n (not a full box itself), with lo..hi cubes."""
    for _ in range(4000):
        a, b, c = rng.randint(2, n), rng.randint(2, n), rng.randint(2, n)
        if max(a, b, c) != n:
            continue
        h = heights(rng, n, n, c, (lo, hi))
        s = size_of(h)
        if max(s) == n and min(s) >= 2 and s[0] * s[1] * s[2] > sum(map(sum, h)) and want(s):
            return h
    raise RuntimeError("no building found")


def smallest_cube(h):
    """Answer checks: the first cube size in which every small cube of the building fits."""
    cells = cells_of(h)
    return next(n for n in range(1, 20) if all(v < n for x, y, z in cells for v in (x, n_back(h) - y, z)))


def n_back(h):
    """The building stands against the back: the back row has this y."""
    return max(y for _, y, _ in cells_of(h))


def picture(h):
    return draw_cubes(cells_of(h), scale=21 if max(size_of(h)) <= 3 else 18)


def sides(h):
    a, b, c = size_of(h)
    return f"{a} cubes long, {b} cubes deep and {c} cubes tall"


def columns(h):
    return [k for col in h for k in col if k]


def animate(h, n, last, size_say=None):
    """The building, the glass cube around it, the count, and the empty places filled layer by layer."""
    s = Box(h, n, n, n)
    a, b, c = size_of(h)
    s.sc.step(f"The building is {a} long, {b} deep and {c} tall. A cube is the same in all three directions, so its side must be {n}.")
    hide = s.count_columns()
    placed = sum(map(sum, h))
    s.sc.step(f"The whole cube has {n} × {n} × {n} = {n ** 3} small cubes. {n ** 3} - {placed} = {n ** 3 - placed}. Fill it and check!")
    needs = s.fill(n, hide)
    s.sc.step(last(" + ".join(map(str, needs)) + f" = {sum(needs)}"))
    return s.sc.data


def finish_mistakes(h, n):
    placed, cols = sum(map(sum, h)), len(columns(h))
    a, b, c = size_of(h)
    return [(n ** 3 - placed + hidden(h), "forget the hidden cubes"),
            (a * b * c - placed, "only make the building into a full box, not into a cube"),
            (n ** 3, "forget the cubes that are already there"),
            (placed, "count the cubes that are there instead of the missing ones"),
            (n ** 3 - cols, "count each tower as one cube"),
            (n * n - cols, "fill only the bottom layer")]


@variant(difficulty=1, rungs=("aligned", "harder"),
         key_idea="A cube is equally long, deep and tall: the longest side of the building tells you how big the cube must be.")
def finish_the_cube(rng, harder):
    """The contest question: the tower is the longest side (or as long as it). Harder: a 4 x 4 x 4 cube."""
    n = 4 if harder else 3
    h = building(rng, n, n + 3, n ** 3 // 2, lambda s: s[2] == n)
    placed, name = sum(map(sum, h)), rng.choice(NAMES)
    ans = n ** 3 - placed
    choices, ai = numeric_choices(ans, finish_mistakes(h, n), rng, lo=1)
    text = f"{name} wants to build a big cube out of small cubes. The picture shows what {name} has built so far. {RULE}"
    sol = (f"The building is {sides(h)}. The sides of a cube are all the same, so it must be {n} × {n} × {n} = {n ** 3} small "
           f"cubes. Column by column there are {' + '.join(map(str, columns(h)))} = {placed}. {n ** 3} − {placed} = {ans}.")
    cubes = smallest_cube(h)
    return Question(text=text, figure=picture(h), after_figure=f"What is the smallest number of small cubes {name} must add to finish the big cube?",
                    choices=choices, answer=ai, solution=sol,
                    animation=animate(h, n, lambda t: f"The blue cubes were missing: {t}."),
                    check=value_check(choices, empty_places(h, cubes, n, cubes)))


@variant(difficulty=1, rungs=("easier", "easier"),
         key_idea="All sides of a cube are equally long. Look for the longest side of the building: length, depth or height.")
def how_big(rng, harder):
    """Easier: only the first step - how many small cubes does the whole big cube have?"""
    n = rng.choice([4, 5]) if harder else rng.choice([3, 4])
    h = building(rng, n, n + 2, n * n)
    a, b, c = size_of(h)
    name = rng.choice(NAMES)
    mistakes = [(a * b * c, "make a box, not a cube with all sides equal"), (n * n, "count only one layer"),
                (3 * n, "add the three sides instead of multiplying"), ((n - 1) ** 3, "make the cube too small for the building"),
                ((n + 1) ** 3, "make the cube bigger than it has to be")]
    choices, ai = numeric_choices(n ** 3, mistakes, rng, lo=1)
    text = (f"{name} wants to build a big cube out of small cubes, as small as possible. The picture shows what {name} has "
            f"built so far. No cube is taken away.")
    sol = (f"The building is {sides(h)}. The longest side is {n}, and all sides of a cube are the same: "
           f"{n} × {n} × {n} = {n ** 3}.")
    k = smallest_cube(h)
    return Question(text=text, figure=picture(h), after_figure="How many small cubes will the finished big cube have in all?",
                    choices=choices, answer=ai, solution=sol,
                    check=value_check(choices, sum(1 for x in range(k) for y in range(k) for z in range(k))))


@variant(difficulty=2, rungs=("aligned", "harder"),
         key_idea="A cube is equally long, deep and tall: check all three directions, and let the longest one decide.")
def flat_building(rng, harder):
    """The building is low: the length or the depth decides, and a whole layer on top is missing too."""
    n = 4 if harder else 3
    h = building(rng, n, n + 2, n ** 3 // 2, lambda s: s[2] < n)
    placed, name = sum(map(sum, h)), rng.choice(NAMES)
    ans, tall = n ** 3 - placed, size_of(h)[2]
    mistakes = [(n * n * tall - placed, "make it only as tall as the building is now")] + finish_mistakes(h, n)
    choices, ai = numeric_choices(ans, mistakes, rng, lo=1)
    text = f"{name} builds with small cubes, as in the picture. {RULE} {name} wants to turn the building into a cube by adding small cubes."
    sol = (f"The building is {sides(h)}. The longest side is {n}, so the cube has {n} × {n} × {n} = {n ** 3} small cubes. "
           f"There are {' + '.join(map(str, columns(h)))} = {placed} already. {n ** 3} − {placed} = {ans}.")
    k = smallest_cube(h)
    return Question(text=text, figure=picture(h), after_figure=f"At least how many small cubes must {name} add?",
                    choices=choices, answer=ai, solution=sol,
                    animation=animate(h, n, lambda t: f"The blue cubes were missing: {t}."),
                    check=value_check(choices, empty_places(h, k, n, k)))


@variant(difficulty=3,
         key_idea="First find out how many cubes are missing from the big cube, then compare with the loose cubes.")
def loose_cubes(rng, harder):
    """A step more: there is a pile of loose cubes - how many are left over (or still missing)?"""
    n = 4 if harder else 3
    h = building(rng, n, n + 3, n ** 3 // 2)
    placed, name = sum(map(sum, h)), rng.choice(NAMES)
    need, short = n ** 3 - placed, rng.random() < 0.4
    diff = rng.randint(3, 9)
    loose = need - diff if short else need + diff
    a, b, c = size_of(h)
    box = a * b * c - placed
    mistakes = [(need, "find the missing cubes, but forget the loose ones"),
                (abs(need + hidden(h) - loose), "forget the hidden cubes"),
                (abs(n ** 3 - loose), "forget the cubes that are already in the building"),
                (abs(loose - box), "only make the building into a full box, not into a cube"),
                (abs(loose - placed), "take the cubes of the building away from the loose ones"),
                (abs(n ** 3 - len(columns(h)) - loose), "count each tower as one cube")]
    choices, ai = numeric_choices(diff, [m for m in mistakes if m[0]], rng, lo=1)
    text = (f"{name} has built this with small cubes. {RULE} {name} has {loose} more small cubes and wants to turn the building "
            f"into the smallest possible cube.")
    ask = ("How many small cubes are still missing when all the loose cubes are used?" if short else
           "How many of the loose cubes are left over when the big cube is finished?")
    sol = (f"The building is {sides(h)}, so the cube has {n} × {n} × {n} = {n ** 3} small cubes. {placed} are there, "
           f"{n ** 3} − {placed} = {need} are missing. " + (f"{need} − {loose} = {diff}." if short else f"{loose} − {need} = {diff}."))
    k = smallest_cube(h)
    empty = empty_places(h, k, n, k)
    return Question(text=text, figure=picture(h), after_figure=ask, choices=choices, answer=ai, solution=sol,
                    animation=animate(h, n, lambda t: f"{t} cubes were missing. Compare that with the {loose} loose cubes: the difference is {diff}."),
                    check=value_check(choices, empty - loose if short else loose - empty))


@variant(difficulty=3,
         key_idea="Work backwards: the finished cube has side × side × side small cubes; take away the ones that were added.")
def how_many_before(rng, harder):
    """Turned round: no picture, the number of added cubes is known - how many were there at the start?"""
    n = rng.choice([4, 5]) if harder else rng.choice([3, 4])
    start = rng.randint(n + 2, n ** 3 // 2)
    added, name = n ** 3 - start, rng.choice(NAMES)
    mistakes = [(abs(added - n * n), "use one layer instead of the whole cube"), (n ** 3, "count all the cubes of the finished cube"),
                (abs(added - 3 * n), "add the three sides instead of multiplying"), (added, "take the cubes that were added"),
                (abs(6 * n * n - added), "count the little squares on the outside instead of the cubes")]
    choices, ai = numeric_choices(start, [m for m in mistakes if m[0]], rng, lo=1)
    text = (f"{name} had started to build with small cubes. Then {name} added {added} small cubes and got a full big cube. "
            f"Each side of the big cube is {n} small cubes long.\n\nHow many small cubes were there before {name} added the {added}?")
    sol = f"The big cube has {n} × {n} × {n} = {n ** 3} small cubes. {n ** 3} − {added} = {start}."
    found = [s for s in range(1, 200) if s + added == sum(1 for x in range(n) for y in range(n) for z in range(n))]
    return Question(text=text, choices=choices, answer=ai, solution=sol, check=value_check(choices, found[0]))
