"""2020 Q16 (IKMC, Class 3-4 Ecolier) - a square from short and long sticks.

Original: Farid has two types of sticks: short ones, measuring 1 cm and long ones, measuring 3 cm.
With which of the combinations below can he make a square, without breaking or overlapping the sticks?
(A) 5 short and 2 long  (B) 3 short and 3 long  (C) 6 short  (D) 4 short and 2 long  (E) 6 long
Answer key (Ecolier row): B.

Solution: 3 short and 3 long are 3 + 9 = 12 cm, so each side is 3 cm: three sides are one long stick
each and the fourth side is the three short sticks. The others do not work: 5 + 6 = 11, 6, 4 + 6 = 10
and 18 cm cannot be shared into 4 equal sides with whole sticks.

Core skill: two checks. The total length must split into 4 equal sides, AND the sticks must really fit
into those sides (a stick longer than a side never fits; the pieces of each side must add up exactly).
Traps: checking only the total (2 short and 2 long make 8 cm, but a 3 cm stick does not fit in a 2 cm
side), and forgetting that all 4 sides must be the same.

All the sticks of a combination are used, as in the contest (that is how "with which combination" reads).
Answer checks try every way to put the sticks into four sides.
"""
from kangaroo import Fig, Question, numeric_choices, text_choices, value_check, variant

META = {
    "source": "set-02/by_level/Class_03-04_Ecolier/2020 Q16",
    "skill": "Two checks: the total length must split into 4 equal sides, and the sticks must really fit into "
             "those sides (no stick longer than a side, each side adds up exactly)",
    "topics": ["perimeter", "logic", "arithmetic"],
    "keywords": ["stick squares", "four equal sides", "sticks that fit"],
    "sticker": ("🥢", "Stick squarer"),   # earned when this skill is solid (website)
    "rungs": ("aligned", "aligned", "harder", "harder"),   # vs the original; some variants rate themselves
    "version": 2,
}

NAMES = ["Farid", "Mia", "Leo", "Anna", "Tom", "Sara", "Ben", "Zoe"]


def cm(n):
    return f"{n} cm"


# ------------------------------------------------------------------ the maths
def square_sides(sticks):
    """A way to put all the sticks into 4 sides of equal length (a list of 4 lists), or None. Brute force."""
    total = sum(sticks)
    if total % 4 or len(sticks) < 4:
        return None
    side = total // 4
    sticks = sorted(sticks, reverse=True)
    bins = [[] for _ in range(4)]
    sums = [0] * 4

    def rec(i):
        if i == len(sticks):
            return all(s == side for s in sums)
        tried = set()
        for b in range(4):
            if sums[b] + sticks[i] <= side and sums[b] not in tried:
                tried.add(sums[b])
                sums[b] += sticks[i]
                bins[b].append(sticks[i])
                if rec(i + 1):
                    return True
                sums[b] -= sticks[i]
                bins[b].pop()
        return False
    return [list(b) for b in bins] if rec(0) else None


def bag(a, b, s, l):
    return [a] * s + [b] * l


def words(s, l):
    if s and l:
        return f"{s} short and {l} long"
    return f"{s} short" if s else f"{l} long"


def why_not(a, b, s, l):
    total = s * a + l * b
    if total % 4:
        return "forget that all four sides must be the same length"
    return "check only that the total length can be shared by 4"


def explain(a, b, s, l):
    total = s * a + l * b
    sides = square_sides(bag(a, b, s, l))
    if sides:
        parts = "; ".join(" + ".join(map(str, sd)) if len(sd) > 1 else str(sd[0]) for sd in sides)
        return f"{words(s, l)}: {total} cm, sides of {total // 4} cm ({parts})"
    if total % 4:
        return f"{words(s, l)}: {total} cm, not 4 equal sides"
    return f"{words(s, l)}: {total} cm, sides of {total // 4} cm, but the sticks do not fit"


def stick_pic(a, b):
    f = Fig(b + 1.6, 1.4, max_px=110, margin=4, font_size=10)
    f.rect(0, 0.95, a, 0.14, fill=None, width=1.6)
    f.text(a + 0.25, 1.02, cm(a), anchor="start")
    f.rect(0, 0.2, b, 0.14, fill=None, width=1.6)
    f.text(b + 0.25, 0.27, cm(b), anchor="start")
    return f.drawing()


PAIRS = [(1, 3), (1, 2), (2, 3), (1, 4), (2, 5)]


def combos(a, b, smax, lmax):
    return [(s, l) for s in range(0, smax + 1) for l in range(0, lmax + 1) if s + l >= 4]


def trivial(c):
    """One stick of each kind per side (4 short, 4 long, 4 and 4, ...): seen at a glance."""
    return c[0] % 4 == 0 and c[1] % 4 == 0


def pick_options(rng, a, b, want_good, trap=True, smax=7, lmax=6, tries=4000):
    """want_good: how many of the 5 options make a square (1, or 4 for the 'cannot' question). Asks for
    at least one 'total fits but the sticks do not' option among the bad ones when trap=True."""
    allc = combos(a, b, smax, lmax)
    works = [c for c in allc if square_sides(bag(a, b, *c))]
    good = [c for c in works if not trivial(c)] or works
    bad = [c for c in allc if c not in works]
    trapc = [c for c in bad if sum(bag(a, b, *c)) % 4 == 0]
    for _ in range(tries):
        g = rng.sample(good, want_good) if len(good) >= want_good else None
        need_bad = 5 - want_good
        if not g or len(bad) < need_bad:
            break
        if trap and trapc:
            first = [rng.choice(trapc)]
            rest = rng.sample([c for c in bad if c not in first], need_bad - 1)
            bd = first + rest
        else:
            bd = rng.sample(bad, need_bad)
        return g, bd
    return None


# ------------------------------------------------------------------ questions
def which_square(rng, a, b, diff, trap=True, smax=7, lmax=6):
    name = rng.choice(NAMES)
    for _ in range(50):
        got = pick_options(rng, a, b, 1, trap, smax, lmax)
        if got:
            break
    (good,), bad = got
    wrong = [(words(*c), why_not(a, b, *c)) for c in bad]
    choices, ai = text_choices(words(*good), wrong, rng)
    combo_of = {words(*c): c for c in bad + [good]}
    text = (f"{name} has two types of sticks: short ones, measuring {cm(a)}, and long ones, measuring {cm(b)}."
            f"\n\nWith which of the combinations below can {name} make a square using all the sticks, "
            f"without breaking or overlapping them?")
    sol = (explain(a, b, *good) + ". The others: " + "; ".join(explain(a, b, *c) for c in bad) + ".")
    return Question(text=text, figure=stick_pic(a, b), choices=choices, answer=ai, solution=sol, difficulty=diff,
                    check=lambda i: square_sides(bag(a, b, *combo_of[choices[i]])) is not None)


@variant(difficulty=1, rungs=("aligned", "aligned"))
def contest_sticks(rng, harder):
    """The contest question: 1 cm and 3 cm sticks (2 cm and 5 cm when harder), which set makes a square?"""
    a, b = (1, 3) if not harder else (2, 5)
    return which_square(rng, a, b, 1, smax=10 if harder else 7, lmax=9 if harder else 6)


@variant(difficulty=1, rungs=("easier", "easier"))
def total_is_enough(rng, harder):
    """Easier: only one option has a total that splits into 4 equal sides - checking the total is enough."""
    a, b = (1, 3) if not harder else (1, 2)
    return _only_total(rng, a, b)


def _only_total(rng, a, b):
    name = rng.choice(NAMES)
    allc = combos(a, b, 7, 6)
    good = [c for c in allc if square_sides(bag(a, b, *c)) and not trivial(c)]
    off = [c for c in allc if sum(bag(a, b, *c)) % 4]
    g = rng.choice(good)
    bad = rng.sample(off, 4)
    wrong = [(words(*c), "forget that all four sides must be the same length") for c in bad]
    choices, ai = text_choices(words(*g), wrong, rng)
    combo_of = {words(*c): c for c in bad + [g]}
    text = (f"{name} has two types of sticks: short ones, measuring {cm(a)}, and long ones, measuring {cm(b)}."
            f"\n\nWith which of the combinations below can {name} make a square using all the sticks, "
            f"without breaking or overlapping them?")
    sol = (explain(a, b, *g) + ". The other totals cannot be shared into 4 equal sides: "
           + ", ".join(f"{sum(bag(a, b, *c))} cm" for c in bad) + ".")
    return Question(text=text, figure=stick_pic(a, b), choices=choices, answer=ai, solution=sol, difficulty=1,
                    check=lambda i: square_sides(bag(a, b, *combo_of[choices[i]])) is not None)


@variant(difficulty=2, rungs=("aligned", "harder"))
def other_sticks(rng, harder):
    """Other stick lengths (1 and 2, 2 and 3, 1 and 4; 3 and 4, 2 and 7 when harder): the same two checks."""
    a, b = rng.choice([(3, 4), (2, 7)]) if harder else rng.choice([(1, 4), (2, 3), (1, 2)])
    return which_square(rng, a, b, 2, smax=10 if harder else 7, lmax=9 if harder else 6)


@variant(difficulty=3)
def cannot_make(rng, harder):
    """Turned round: four of the sets make a square - which one does <b>not</b>?"""
    a, b = rng.choice([(1, 3), (2, 3)]) if harder else (1, 3)
    name = rng.choice(NAMES)
    allc = combos(a, b, 8, 6)
    good = [c for c in allc if square_sides(bag(a, b, *c))]
    trapc = [c for c in allc if not square_sides(bag(a, b, *c)) and sum(bag(a, b, *c)) % 4 == 0]
    bad = rng.choice(trapc)
    goods = rng.sample(good, 4)
    wrong = [(words(*c), "pick a set that does make a square") for c in goods]
    choices, ai = text_choices(words(*bad), wrong, rng)
    combo_of = {words(*c): c for c in goods + [bad]}
    text = (f"{name} has two types of sticks: short ones, measuring {cm(a)}, and long ones, measuring {cm(b)}."
            f"\n\nWith which of the combinations below can {name} <b>not</b> make a square using all the sticks, "
            f"without breaking or overlapping them?")
    sol = (explain(a, b, *bad) + ". All the others work: " + "; ".join(explain(a, b, *c) for c in goods) + ".")
    return Question(text=text, figure=stick_pic(a, b), choices=choices, answer=ai, solution=sol, difficulty=3,
                    check=lambda i: square_sides(bag(a, b, *combo_of[choices[i]])) is None)


@variant(difficulty=3)
def fewest_sticks(rng, harder):
    """A different question: a square with a given side - how few sticks can he use?"""
    a, b = (1, 3) if not harder else rng.choice([(2, 5), (2, 3), (1, 4)])
    name = rng.choice(NAMES)
    while True:
        side = rng.choice(range(5, 12) if not harder else range(7, 16))
        per = [l + (side - l * b) // a for l in range(side // b + 1) if (side - l * b) % a == 0]
        if per and side % b:
            break
    best = min(per) * 4
    mistakes = [(min(per), "count the sticks for one side only"),
                *([((side // a) * 4, "use only short sticks")] if side % a == 0 else []),
                (best + 4, "use one short stick too many on each side")]
    choices, ai = numeric_choices(best, mistakes, rng, lo=4)
    text = (f"{name} has lots of short sticks, measuring {cm(a)}, and long sticks, measuring {cm(b)}. "
            f"{name} wants to make a square with sides of {cm(side)}, without breaking or overlapping the sticks."
            f"\n\nWhat is the smallest number of sticks {name} can use?")
    lb = max(l for l in range(side // b + 1) if (side - l * b) % a == 0 and l + (side - l * b) // a == min(per))
    sol = (f"Use as many long sticks as fit exactly: one side of {cm(side)} is {lb} long and "
           f"{(side - lb * b) // a} short ({lb} x {b} + {(side - lb * b) // a} x {a} = {side}), so {min(per)} sticks. "
           f"Four sides: {best} sticks.")

    def fewest():   # brute force: every number of long and short sticks for one side
        return 4 * min(l + s for l in range(side + 1) for s in range(side + 1) if l * b + s * a == side)
    return Question(text=text, figure=stick_pic(a, b), choices=choices, answer=ai, solution=sol, difficulty=3,
                    check=value_check(choices, fewest()))
