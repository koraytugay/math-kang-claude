"""2018 Q23 (IKMC, Class 3-4 Ecolier) - consecutive numbers may not be in neighbouring cells.

Original: Loes wants to write the numbers from 1 to 7 in the grid shown. Two consecutive numbers cannot be
written in two neighbouring cells. Neighbouring cells meet at the edge or at a corner. What numbers can she
write in the cell marked with a question mark?
(A) all seven numbers  (B) only odd numbers  (C) only even numbers  (D) only number 4  (E) only the numbers 1 or 7
Figure: X.X / X?X / .X. / .X. - the marked cell touches every other cell except the lowest one.
Answer: E (given by the parent, re-solved by brute force). A number from the middle has two neighbours in the
row of numbers (3 and 5 for 4); both would need a cell that does not touch the marked one, but there is only
one such cell. The first and the last number have only one: 1 (then 2 goes in the lowest cell) and 7 (then 6).

Core skill: look at the cell that touches the most others and ask "where can the number before and the number
after it go?". Children try one filling, or forget that cells meeting at a corner are neighbours too.
All grids are drawn at random and solved by brute force.
"""
from functools import lru_cache

from kangaroo import Fig, Question, anim, numeric_choices, text_choices, value_check, variant
from kangaroo.choices import number_in
from kangaroo.figures import GREY

META = {
    "source": "set-02/by_level/Class_03-04_Ecolier/2018 Q23",
    "skill": "Look at the cell that touches the most other cells: the number before and the number after the one "
             "you write there both need a cell that does not touch it",
    "topics": ["logic", "numbers"],
    "keywords": ["numbers that may not touch", "neighbouring cells", "consecutive numbers"],
    "sticker": ("🕊️", "Peace keeper"),   # earned when this skill is solid (website)
    "rungs": ("easier", "aligned", "harder", "harder"),
    "version": 1,
}

NAMES = ["Loes", "Mia", "Emma", "Noah", "Ada", "Omar", "Lina", "Ben"]
WORDS = {6: "six", 7: "seven", 8: "eight", 9: "nine"}
HUB = (0, 0)
RING = [(1, 0), (1, 1), (0, 1), (-1, 1), (-1, 0), (-1, -1), (0, -1), (1, -1)]
OUTER = [(x, y) for x in range(-2, 3) for y in range(-2, 3) if max(abs(x), abs(y)) == 2]


# ------------------------------------------------------------------ the grid and the brute force
def touch(a, b):
    """Neighbouring cells: they meet at an edge or at a corner."""
    return a != b and abs(a[0] - b[0]) <= 1 and abs(a[1] - b[1]) <= 1


def fillings(cells, nums, fixed):
    """Every way to write the numbers in the cells; `fixed` = {cell: number} is already written."""
    order = sorted(cells, key=lambda c: (c not in fixed, -sum(touch(c, d) for d in cells)))

    def go(i, done):
        if i == len(order):
            yield dict(done)
            return
        c = order[i]
        for v in ([fixed[c]] if c in fixed else nums):
            if v not in done.values() and all(not touch(c, d) or abs(v - w) != 1 for d, w in done.items()):
                done[c] = v
                yield from go(i + 1, done)
                del done[c]
    yield from go(0, {})


def values_at(cell, cells, nums, fixed=None):
    """The numbers that can be in `cell`, found by trying each one."""
    fixed = fixed or {}
    return {v for v in nums if v not in fixed.values() and
            next(fillings(cells, nums, {**fixed, cell: v}), None) is not None}


def joined(cells):
    """All cells hang together by their edges."""
    seen, todo = set(), [min(cells)]
    while todo:
        c = todo.pop()
        if c in cells and c not in seen:
            seen.add(c)
            todo += [(c[0] + 1, c[1]), (c[0] - 1, c[1]), (c[0], c[1] + 1), (c[0], c[1] - 1)]
    return len(seen) == len(cells)


@lru_cache(maxsize=None)
def works(cells):
    return next(fillings(cells, range(1, len(cells) + 1), {}), None) is not None


def hub_grid(rng, n):
    """A grid of n cells: HUB touches all of them but one. Returns (cells, the cell it does not touch)."""
    while True:
        far = rng.choice(OUTER)
        cells = tuple(sorted([HUB, far] + rng.sample(RING, n - 2)))
        if joined(cells) and works(cells):
            return cells, far


def draw(cells, write, grey=()):
    x0, y0 = min(x for x, _ in cells), min(y for _, y in cells)
    w, h = max(x for x, _ in cells) - x0 + 1, max(y for _, y in cells) - y0 + 1
    f = Fig(w, h, scale=28, margin=6, font_size=15)
    for x, y in cells:
        f.rect(x - x0, y - y0, 1, 1, fill=GREY if (x, y) in grey else None)
        if (x, y) in write:
            f.text(x - x0 + 0.5, y - y0 + 0.5, str(write[(x, y)]))
    return f.drawing()


def rules(name, lo, hi):
    return (f"{name} writes the numbers from {lo} to {hi} in the grid, one number in each cell. Two consecutive numbers "
            f"(like {lo + 2} and {lo + 3}) <b>cannot</b> be written in two neighbouring cells. Neighbouring cells meet at "
            "an edge or at a corner.\n\n")


# ------------------------------------------------------------------ the animation (practice website)
def animate(cells, far, lo, hi, end, last):
    """Why only the first and the last number fit in the busy cell. end: the number written there at the end."""
    x0, y0 = min(x for x, _ in cells), min(y for _, y in cells)
    w, h = max(x for x, _ in cells) - x0 + 1, max(y for _, y in cells) - y0 + 1
    size = 56
    sc = anim.Scene(w, h, scale=size)
    name = {c: f"c{i}" for i, c in enumerate(cells)}
    for c in cells:
        sc.actor(name[c], [anim.rect(0, 0, 1, 1)], x=c[0] - x0, y=c[1] - y0, f="#ffffff")
    put = lambda key, c, s, big=26: sc.actor(key, [anim.text(0.5, 0.5, s, big)], x=c[0] - x0, y=c[1] - y0, o=0)  # noqa: E731
    beside = lo + 1 if end == lo else hi - 1
    mid = (lo + hi) // 2
    ring = [c for c in cells if c not in (HUB, far)]
    full = next(fillings(cells, range(lo, hi + 1), {HUB: end, far: beside}))
    put("mid", HUB, mid)
    put("before", far, mid - 1)
    for c in cells:
        put("n" + name[c], c, full[c])
    sc.step("Numbers that follow each other may not be in cells that touch. Look at the yellow cell: it touches the "
            "most other cells.", [anim.move(name[HUB], f="#ffe27a")])
    sc.step("All the red cells touch it, at an edge or at a corner. Only the green cell does not touch it.",
            [anim.move([name[c] for c in ring], f="#f7b9ae")], [anim.move(name[far], f="#b8e0ae")])
    sc.step(f"Try a number from the middle, like {mid}. Then {mid - 1} and {mid + 1} both need a green cell, but there is "
            "only one. It does not work.", [anim.move("mid", o=1)], [anim.move("before", o=1)])
    sc.step(f"The first number, {lo}, has only {lo + 1} beside it, and the last number, {hi}, has only {hi - 1}. One green "
            "cell is enough for them.", [anim.move(["mid", "before"], o=0)])
    sc.step(last, [anim.move("n" + name[HUB], o=1)], [anim.move("n" + name[far], o=1)],
            [anim.move(["n" + name[c] for c in ring], o=1)])
    sc.ending(f"{sorted(cells)} {end} {lo} {hi}")
    return sc.data


def why(lo, hi):
    mid = (lo + hi) // 2
    return (f"The marked cell touches all the other cells except one. A number like {mid} does not work there: {mid - 1} and "
            f"{mid + 1} both need a cell that does not touch it, but there is only one. Only {lo} and {hi} have just one number "
            f"beside them ({lo + 1} and {hi - 1}).")


# ------------------------------------------------------------------ variants
@variant(difficulty=1, rungs=("easier", "easier"),
         key_idea="Ask which number may not touch the one that is written, and look for the cells where it can still go.")
def the_free_cell(rng, harder):
    """The busy cell is filled in already: what must be in the only cell it does not touch?"""
    n = rng.randint(7, 8) if harder else 6
    cells, far = hub_grid(rng, n)
    end = rng.choice([1, n])
    ans = 2 if end == 1 else n - 1
    other = n + 1 - end
    wrong = [(v, f"write the number that is furthest from {end}" if v == other else
              f"write a number that fits, but not check all the other numbers")
             for v in range(1, n + 1) if v not in (end, ans)]
    choices, a = numeric_choices(ans, wrong, rng, lo=1)
    name = rng.choice(NAMES)
    sol = (f"{ans} may not touch {end}. The cell with {end} touches all the other cells except the one with the question "
           f"mark, so {ans} has to go there.")
    return Question(text=rules(name, 1, n) + f"{name} has already written the {end}. Which number must be in the cell with "
                    "the question mark?", figure=draw(cells, {HUB: end, far: "?"}), choices=choices, answer=a, solution=sol,
                    animation=animate(cells, far, 1, n, end, f"With {end} in the yellow cell, {ans} has to go in the green "
                                      "cell. All the other numbers find a place too."),
                    check=lambda i: values_at(far, cells, range(1, n + 1), {HUB: end}) == {number_in(choices[i])})


@variant(difficulty=1, rungs=("easier", "easier"),
         key_idea="Write down the numbers that are still missing, and cross out those that follow or come before a number next to the cell.")
def finish_the_grid(rng, harder):
    """Some numbers are written: only one of the missing ones fits in the marked cell."""
    n = 8 if harder else rng.randint(6, 7)
    while True:
        cells, _ = hub_grid(rng, n)
        full = rng.choice([f for f, _ in zip(fillings(cells, rng.sample(range(1, n + 1), n), {}), range(20))])
        empty = rng.sample(cells, 4 if harder else 3)
        cell = empty[0]
        fixed = {c: v for c, v in full.items() if c not in empty}
        ans = full[cell]
        left = sorted(full[c] for c in empty)
        blocks = {v: next((w for c, w in sorted(fixed.items()) if touch(c, cell) and abs(w - v) == 1), None)
                  for v in left if v != ans}
        if all(blocks.values()):
            break
    wrong = [(v, f"forget that it would touch the {w}") for v, w in blocks.items()]
    used = [(v, "use a number that is already in the grid") for v in sorted(fixed.values())]
    choices, a = numeric_choices(ans, wrong + rng.sample(used, 4 - len(wrong)), rng, lo=1)
    if sum(str(v) in choices for v in blocks) < len(blocks):         # keep the real traps
        order = sorted([ans] + [v for v, _ in (wrong + used)[:4]])
        texts = dict(wrong + used)
        choices[:] = [str(v) for v in order]
        choices.mistakes = {i: texts[v] for i, v in enumerate(order) if v != ans}
        a = order.index(ans)
    name = rng.choice(NAMES)
    names = [str(v) for v in left]
    sol = (f"The numbers {', '.join(names[:-1])} and {names[-1]} are missing. "
           + " ".join(f"{v} would touch {w}." for v, w in blocks.items()) + f" So it must be {ans}.")
    return Question(text=rules(name, 1, n) + f"Some numbers are already written. Which number must be in the cell with the "
                    "question mark?", figure=draw(cells, {**fixed, cell: "?"}), choices=choices, answer=a, solution=sol,
                    check=lambda i: values_at(cell, cells, range(1, n + 1), fixed) == {number_in(choices[i])})


def which_numbers(rng, lo, n, extra):
    """The contest question: which numbers can be in the busy cell? extra: options for this story."""
    hi = lo + n - 1
    nums = range(lo, hi + 1)
    cells, far = hub_grid(rng, n)
    mid = (lo + hi) // 2
    pair = lambda a, b: f"only the numbers {a} or {b}"                                           # noqa: E731
    means = {pair(lo, hi): {lo, hi},
             f"all {WORDS[n]} numbers": set(nums),
             "only odd numbers": {v for v in nums if v % 2},
             "only even numbers": {v for v in nums if v % 2 == 0},
             f"only the number {mid}": {mid},
             pair(lo + 1, hi - 1): {lo + 1, hi - 1},
             f"only the number {lo}": {lo}, f"only the number {hi}": {hi},
             pair(1, n): {1, n}}
    kind = lambda odd: (f"find one {odd} number that works and not test the other {odd} numbers"  # noqa: E731
                        if any(v % 2 == (odd == "odd") for v in (lo, hi)) else
                        f"forget that the numbers before and after an {odd} number need a place too")
    label = {f"all {WORDS[n]} numbers": "forget to check where the numbers before and after it can go",
             "only odd numbers": kind("odd"), "only even numbers": kind("even"),
             f"only the number {mid}": "put the middle number in the middle without testing it",
             pair(lo + 1, hi - 1): "mix up the marked cell with the cell that does not touch it",
             f"only the number {lo}": "stop looking after the first number that works",
             f"only the number {hi}": "find one number that works and not test the first one",
             pair(1, n): f"think that the numbers start at 1"}
    options = [f"all {WORDS[n]} numbers", "only odd numbers", "only even numbers", f"only the number {mid}",
               pair(lo + 1, hi - 1)]
    if extra:
        options = [f"all {WORDS[n]} numbers", f"only the number {mid}", pair(lo + 1, hi - 1),
                   f"only the number {lo}", f"only the number {hi}"] + ([pair(1, n)] if hi != n else [])
    choices, a = text_choices(pair(lo, hi), [(o, label[o]) for o in options], rng)
    name = rng.choice(NAMES)
    text = rules(name, lo, hi) + f"What numbers can {name} write in the cell marked with a question mark?"
    end = rng.choice([lo, hi])
    beside = lo + 1 if end == lo else hi - 1
    scene = animate(cells, far, lo, hi, end, f"With {end} in the yellow cell, {beside} goes in the green cell and the rest fits. "
                    f"It works in the same way for {lo + hi - end}. So only {lo} or {hi} can be in the yellow cell.")
    return Question(text=text, figure=draw(cells, {HUB: "?"}), choices=choices, answer=a, solution=why(lo, hi),
                    animation=scene, check=lambda i: values_at(HUB, cells, nums) == means[choices[i]])


BUSY = "Test a number in the marked cell: where can the number before it and the number after it go?"


@variant(difficulty=2, rungs=("aligned", "aligned"), key_idea=BUSY)
def contest(rng, harder):
    """The original question with other grids."""
    return which_numbers(rng, 1, 8 if harder else rng.randint(6, 7), False)


@variant(difficulty=2, rungs=("aligned", "aligned"), key_idea=BUSY)
def other_numbers(rng, harder):
    """The numbers do not start at 1."""
    return which_numbers(rng, rng.randint(11, 40) if harder else rng.randint(3, 10), 8 if harder else rng.randint(6, 7), True)


@variant(difficulty=2, rungs=("aligned", "aligned"), key_idea=BUSY)
def from_the_free_cell(rng, harder):
    """The number in the free cell is known: it decides between the first and the last number."""
    n = 8 if harder else rng.randint(6, 7)
    lo = rng.randint(3, 20) if harder else 1
    hi = lo + n - 1
    cells, far = hub_grid(rng, n)
    end = rng.choice([lo, hi])
    given = lo + 1 if end == lo else hi - 1
    trap = 2 * given - end                                # the other number beside the given one
    other = lo + hi - end
    label = {trap: f"think only of the {given}, and not of the number on the other side of {trap}",
             other: f"pick the other end of the numbers and not check where the number beside it goes"}
    wrong = [(v, label.get(v, "forget that the numbers before and after it both need a cell that does not touch it"))
             for v in range(lo, hi + 1) if v not in (end, given)]
    choices, a = numeric_choices(end, wrong, rng, lo=lo)
    name = rng.choice(NAMES)
    sol = why(lo, hi) + f" The free cell has {given}, so the marked cell has {end}."
    return Question(text=rules(name, lo, hi) + f"{name} has already written the {given}. Which number must be in the cell "
                    "with the question mark?", figure=draw(cells, {HUB: "?", far: given}), choices=choices, answer=a,
                    solution=sol, animation=animate(cells, far, lo, hi, end, f"When {given} is in the green cell, the yellow cell "
                                                    f"must have the number that has only {given} beside it: {end}."),
                    check=lambda i: values_at(HUB, cells, range(lo, hi + 1), {far: given}) == {number_in(choices[i])})


@variant(difficulty=3, rungs=("harder", "harder"),
         key_idea="Each grey cell touches all the cells but one: find out which numbers can live with only one free cell.")
def two_busy_cells(rng, harder):
    """Twist: two cells that each touch all the others but one."""
    n = 8 if harder else 7
    lo = rng.randint(3, 20) if harder else rng.randint(1, 5)
    hi = lo + n - 1
    a_, b_ = (0, 0), (1, 0)
    while True:
        cells = tuple(sorted([a_, b_, (-1, rng.randint(-1, 1)), (2, rng.randint(-1, 1))]
                             + rng.sample([(0, 1), (1, 1), (0, -1), (1, -1)], n - 4)))
        if rng.random() < 0.5:                            # standing up
            cells, hubs = tuple(sorted((y, x) for x, y in cells)), ((0, 0), (0, 1))
        else:
            hubs = (a_, b_)
        if joined(cells) and works(cells):
            break
    ans = lo + hi
    wrong = [(2 * lo + 1, "take the two smallest numbers"), (2 * hi - 1, "take the two biggest numbers"),
             (ans + 1, f"write {lo + 1} in a grey cell and not check where {lo + 2} goes"),
             (ans - 1, f"write {hi - 1} in a grey cell and not check where {hi - 2} goes"),
             (hi, "give only the bigger number")]
    choices, a = numeric_choices(ans, wrong, rng, lo=1)
    name = rng.choice(NAMES)
    mid = (lo + hi) // 2
    sol = (f"Each grey cell touches all the other cells except one. A number like {mid} has two numbers beside it, {mid - 1} and "
           f"{mid + 1}, and both would need that one free cell. So only {lo} and {hi} can be in the grey cells: "
           f"{lo} + {hi} = {ans}.")
    sums = {f[hubs[0]] + f[hubs[1]] for f in fillings(cells, range(lo, hi + 1), {})}
    return Question(text=rules(name, lo, hi) + "What is the sum of the numbers in the two grey cells?",
                    figure=draw(cells, {}, grey=hubs), choices=choices, answer=a, solution=sol,
                    check=lambda i: sums == {number_in(choices[i])})
