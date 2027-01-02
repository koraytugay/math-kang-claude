"""2019 Q11 (Canada, Grade 3-4) - all the tiles go into two squares.

Original: Suppose you have exactly 25 square tiles. You use them (without cutting) to tile two square areas, with no
tiles left over. If you compare these two square areas, how many more tiles were needed for the larger area compared
to the smaller area?
(A) 0  (B) 5  (C) 7  (D) 16  (E) 24      Answer key: C.   (No figure.)

Solution: a square needs 1, 4, 9, 16, 25, ... tiles. 25 = 16 + 9, and no other two of them make 25. 16 - 9 = 7.

Core skill: turn "a square" into the numbers 1, 4, 9, 16, 25, 36 by yourself, list them and search for the pair in
order. Traps: comparing the sides (4 and 3) instead of the tiles, two equal halves, giving one of the two squares.

Answer checks try every pair (or three) of squares.
"""
from itertools import combinations_with_replacement

from reportlab.lib import colors

from kangaroo import Fig, Question, numeric_choices, value_check, variant
from kangaroo.choices import Choices, number_in

META = {
    "source": "set-03/by_level/Grade_03-04/2019 Q11",
    "skill": "A square needs 1, 4, 9, 16, 25, ... tiles: write these numbers down and look for the two that use up all "
             "the tiles",
    "topics": ["arithmetic", "area", "geometry"],
    "keywords": ["two squares", "square numbers", "tiles left over"],
    "sticker": ("🛁", "Tile tiler"),   # earned when this skill is solid (website)
    "rungs": ("easier", "aligned", "harder", "harder"),
    "version": 1,
}

NAMES = ["Anna", "Ben", "Lina", "Omar", "Ella", "Max", "Zoe", "Tom"]
PLACES = ["two square tables", "two square trays", "two square floors", "two square walls"]
BLUE = colors.Color(0.66, 0.80, 0.93)


def splits(n, parts=2):
    """Every way to write n as `parts` squares (sides at least 1, small to big)."""
    top = int(n ** 0.5) + 1
    return [c for c in combinations_with_replacement(range(1, top + 1), parts) if sum(s * s for s in c) == n]


def pairs(lo, hi, top):
    """(a, b), a < b: sides of two squares whose tiles can be shared out in only one way, lo..hi tiles."""
    return [(a, b) for b in range(2, top + 1) for a in range(1, b)
            if lo <= a * a + b * b <= hi and splits(a * a + b * b) == [(a, b)]]


def squares_up_to(n):
    return ", ".join(str(k * k) for k in range(1, int(n ** 0.5) + 1))


def grid(f, x, y, a, b, fill=None):
    for i in range(a):
        for j in range(b):
            f.rect(x + i, y + j, 1, 1, fill=fill, width=0.9)


@variant(difficulty=2, rungs=("aligned", "harder"),
         key_idea="Write down how many tiles a square can have (1, 4, 9, ...) and find the two numbers that use up all the tiles.")
def how_many_more(rng, harder):
    """The contest question: two squares from n tiles, how many more tiles has the larger one?"""
    a, b = rng.choice(pairs(61, 150, 11) if harder else pairs(13, 60, 7))
    n, ans = a * a + b * b, b * b - a * a
    name, place = rng.choice(NAMES), rng.choice(PLACES)
    mistakes = [(b - a, "compare the sides of the squares instead of their tiles"), (b * b, "give the tiles of the larger square"),
                (a * a, "give the tiles of the smaller square"), (4 * (b - a), "count only the tiles around the edge"),
                (a + b, "add the two sides")]
    choices, ai = numeric_choices(ans, mistakes, rng, lo=0)
    text = (f"{name} has exactly {n} square tiles, all of the same size. Without cutting any, {name} covers {place} with them, and "
            f"no tile is left over.\n\nHow many more tiles are on the larger square than on the smaller one?")
    sol = (f"A square can have {squares_up_to(n)} tiles. Only {b * b} + {a * a} makes {n}. {b * b} − {a * a} = {ans}.")
    x, y = splits(n)[0]
    return Question(text=text, choices=choices, answer=ai, solution=sol, check=value_check(choices, abs(y ** 2 - x ** 2)))


@variant(difficulty=2, rungs=("aligned", "harder"),
         key_idea="Write down how many tiles a square can have (1, 4, 9, ...), find the two numbers that fit, then think of the side.")
def side_of_the_larger(rng, harder):
    """The same search, but the side of one square is asked."""
    a, b = rng.choice(pairs(61, 150, 11) if harder else pairs(20, 60, 7))
    n, big = a * a + b * b, rng.random() < 0.6
    side, other = (b, a) if big else (a, b)
    name = rng.choice(NAMES)
    mistakes = [(side * side, "give all the tiles of that square instead of one side"), (other, "take the other square"),
                (a + b, "add the two sides"), (b - a, "compare the two sides"), (side + 1, "make the square one tile too big")]
    choices, ai = numeric_choices(side, mistakes, rng, lo=1)
    text = (f"{name} makes two squares on the floor, a larger one and a smaller one, and uses up all {n} square tiles for them. "
            f"The squares are completely filled with tiles.\n\nHow many tiles long is one side of the "
            f"<b>{'larger' if big else 'smaller'}</b> square?")
    sol = (f"A square can have {squares_up_to(n)} tiles. Only {b * b} + {a * a} makes {n}. {side * side} = {side} × {side}, "
           f"so the side is {side} {'tile' if side == 1 else 'tiles'} long.")
    return Question(text=text, choices=choices, answer=ai, solution=sol,
                    check=value_check(choices, (max if big else min)(splits(n)[0])))


@variant(difficulty=1, rungs=("easier", "easier"),
         key_idea="Try squares one after the other, each one a tile longer, until the tiles are not enough any more.")
def one_square(rng, harder):
    """Easier: only one square, as big as possible; how many tiles are left over?"""
    k = rng.choice([6, 7, 8] if harder else [3, 4, 5])
    left = rng.randint(1, 2 * k)
    n, name = k * k + left, rng.choice(NAMES)
    mistakes = [(k * k, "give the tiles of the square"), (k, "give the side of the square"),
                ((k + 1) ** 2 - n, "count the tiles missing for the next bigger square"),
                (n - 4 * k if n > 4 * k else -1, "count only the four sides of the square"),
                (n - (k - 1) ** 2, "stop too early: a bigger square is possible")]
    choices, ai = numeric_choices(left, mistakes, rng, lo=0)
    text = (f"{name} has {n} square tiles and makes the biggest square possible with them. The square is completely filled."
            f"\n\nHow many tiles are left over?")
    sol = f"{k} × {k} = {k * k} tiles fit, but {k + 1} × {k + 1} = {(k + 1) ** 2} would be too many. {n} − {k * k} = {left}."
    best = max(s for s in range(1, n + 1) if s * s <= n)
    return Question(text=text, choices=choices, answer=ai, solution=sol, check=value_check(choices, n - best * best))


@variant(difficulty=1, rungs=("easier", "easier"),
         key_idea="Draw the bigger square around the old one: the new tiles go along two sides and into the corner.")
def grow_it(rng, harder):
    """Easier: a square in the picture gets one (harder: two) tiles longer; how many more tiles?"""
    k, d = rng.choice([3, 4, 5]), 2 if harder else 1
    if not harder:
        k = rng.choice([3, 4, 5, 6])
    ans = (k + d) ** 2 - k * k
    name = rng.choice(NAMES)
    mistakes = [(2 * k * d, "forget the corner"), (d, "add only the tiles of one side's extra length"), (4 * k * d, "put new tiles along all four sides"),
                ((k + d) ** 2, "count all the tiles of the new square"), (k * d, "make only one side longer")]
    choices, ai = numeric_choices(ans, mistakes, rng, lo=1)
    f = Fig(k, k, scale=15, margin=6)
    grid(f, 0, 0, k, k, BLUE)
    text = (f"{name} has made this square with tiles. Now {name} wants a square whose sides are {d} "
            f"{'tile' if d == 1 else 'tiles'} longer.")
    sol = f"Now there are {k} × {k} = {k * k} tiles. The new square needs {k + d} × {k + d} = {(k + d) ** 2}. {(k + d) ** 2} − {k * k} = {ans}."
    old = {(x, y) for x in range(k) for y in range(k)}
    new = {(x, y) for x in range(k + d) for y in range(k + d)} - old
    return Question(text=text, figure=f.drawing(), after_figure=f"How many more tiles does {name} need?", choices=choices, answer=ai,
                    solution=sol, check=value_check(choices, len(new)))


@variant(difficulty=3, rungs=("harder", "harder"),
         key_idea="For each number, take away the square numbers 1, 4, 9, 16, ... one by one and see if a square number is left.")
def not_possible(rng, harder):
    """Turned round: with which number of tiles can it not be done?"""
    lo, hi = (40, 100) if harder else (10, 41)
    good = [n for n in range(lo, hi) if splits(n)]
    bad = [n for n in range(lo, hi) if not splits(n)]
    ans = rng.choice(bad)
    near = sorted(good, key=lambda n: abs(n - ans))[:7]
    vals = sorted(rng.sample(near, 4) + [ans])
    if rng.random() < 0.5:
        vals.reverse()
    say = lambda n: " + ".join(str(s * s) for s in reversed(splits(n)[0]))                       # noqa: E731
    choices = Choices([f"{n} tiles" for n in vals], {i: "miss one way to make two squares with these tiles" for i, n in enumerate(vals) if n != ans})
    name = rng.choice(NAMES)
    text = (f"{name} wants to make two squares out of square tiles. The squares may be equally big or not, and all the tiles must be used. "
            f"With one of these numbers of tiles it is <b>not</b> possible.\n\nWhich one?")
    sol = (f"A square has {squares_up_to(max(vals))} tiles. " + ", ".join(f"{n} = {say(n)}" for n in sorted(vals) if n != ans)
           + f". For {ans} no two of these numbers fit.")
    return Question(text=text, choices=choices, answer=vals.index(ans), solution=sol,
                    check=lambda i: not any(number_in(choices[i]) == a * a + b * b for a in range(1, 12) for b in range(1, 12)))


@variant(difficulty=3,
         key_idea="Write down the square numbers and start with the biggest one that can be used; then two squares are left to find.")
def three_squares(rng, harder):
    """A step more: three squares of different sizes; how many tiles has the largest?"""
    top, lo, hi = (8, 60, 120) if harder else (6, 14, 60)
    opts = [c for n in range(lo, hi + 1) for s in [splits(n, 3)] if len(s) == 1 for c in s if len(set(c)) == 3 and c[2] <= top]
    a, b, c = rng.choice(opts)
    n, name = a * a + b * b + c * c, rng.choice(NAMES)
    k = int(n ** 0.5)
    mistakes = [(b * b, "give the tiles of the middle square"), (a * a, "give the tiles of the smallest square"),
                (c, "give the side of the largest square instead of its tiles"), (n - c * c, "give the tiles of the other two squares together"),
                (k * k, "take the biggest square that fits and forget that two more squares must be made from the rest"),
                ((c - 1) ** 2, "make the largest square too small"), ((c + 1) ** 2, "make the largest square too big")]
    choices, ai = numeric_choices(c * c, mistakes, rng, lo=1)
    text = (f"{name} uses all {n} square tiles to make three squares of <b>different</b> sizes.\n\n"
            f"How many tiles are in the largest square?")
    sol = f"A square can have {squares_up_to(n)} tiles. Three different ones that make {n}: {c * c} + {b * b} + {a * a}. The largest has {c * c} tiles."
    found = {z * z for x in range(1, 12) for y in range(x + 1, 12) for z in range(y + 1, 12) if x * x + y * y + z * z == n}
    return Question(text=text, choices=choices, answer=ai, solution=sol, check=lambda i: {number_in(choices[i])} == found)
