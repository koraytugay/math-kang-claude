"""2021 Q13 (Canada, Grade 5-6) - cutting a long number into three numbers with the smallest sum.

Original: The number 5021972970 is written on a sheet of paper. Julian cuts the sheet twice so he gets three numbers.
What is the smallest sum he can get by adding these three numbers?
(A) 3244 (B) 3444 (C) 5172 (D) 5217 (E) 5444
Answer (given by the parent): B. Ten digits: the parts have 3, 3 and 4 digits. The part with 4 digits should start
with a small digit: 502 + 1972 + 970 = 3444.

Core skill: the longest part makes the sum big, so make the parts as short (as equal) as possible; then choose the
longest part so that it starts with the smallest digit. Traps: cutting anywhere, always making the first or last
part the long one, a mistake in the addition.

`check` cuts the number in every possible way and adds the parts.

Grade 5-6 question for grade 4 kids: no step is harder than the original (parent, 2026-12-12).
"""
from itertools import combinations

from kangaroo import Fig, Question, variant
from kangaroo.choices import numeric_choices, text_choices, value_check

META = {
    "source": "set-03/by_level/Grade_05-06/2021 Q13",
    "skill": "Make the longest part as short as you can, and let it start with a small digit; then add carefully",
    "topics": ["place value", "arithmetic"],
    "keywords": ["cutting a number", "smallest sum", "place value"],
    "sticker": ("🪚", "Number cutter"),   # earned when this skill is solid (website)
    "rungs": ("easier", "easier", "aligned", "aligned"),
    "version": 1,
}


def cuts(s, n):
    """Every way to cut the digits s into n parts."""
    for at in combinations(range(1, len(s)), n - 1):
        ends = (0,) + at + (len(s),)
        yield [s[a:b] for a, b in zip(ends, ends[1:])]


def total(parts):
    return sum(map(int, parts))


def no_carry(parts):
    """The sum if you forget every carry."""
    w = max(map(len, parts))
    return int("".join(str(sum(int(p.zfill(w)[i]) for p in parts) % 10) for i in range(w)))


def listed(parts):
    return ", ".join(parts[:-1]) + " and " + parts[-1]


def plus(parts):
    return " + ".join(parts)


def pick_number(rng, digits, n):
    """A number whose best cut is unique, has no part starting with 0, and is not the 'long part first/last' habit."""
    while True:
        s = str(rng.randint(1, 9)) + "".join(rng.choice("0123456789") for _ in range(digits - 1))
        ways = sorted(cuts(s, n), key=total)
        good = [w for w in ways if all(p[0] != "0" for p in w)]
        if len(good) < 4 or ways[0] is not good[0] or total(ways[0]) == total(ways[1]):
            continue
        return s, good


def paper(s):
    f = Fig(len(s) * 0.62 + 0.8, 1.5, scale=19, margin=5)
    f.rect(0, 0, len(s) * 0.62 + 0.8, 1.5, width=0.9)
    for i, c in enumerate(s):
        f.text(0.71 + 0.62 * i, 0.75, c, size=16)
    return f.drawing()


def sum_mistakes(good):
    best = good[0]
    right = total(best)
    mist = [(total(w), f"cut it into {listed(w)}") for w in good[1:5]]
    mist += [(no_carry(best), "forget to carry when you add")]
    mist += [(right - int(p), f"forget to add {p}") for p in best]
    return [(v, t) for v, t in mist if v != right]


def sum_question(rng, s, good, text, sol):
    choices, ai = numeric_choices(total(good[0]), sum_mistakes(good), rng)
    n = len(good[0])
    best = min(total(w) for w in cuts(s, n))
    return Question(text=text, figure=paper(s), choices=choices, answer=ai, solution=sol,
                    check=value_check(choices, best))


def why(s, best):
    lens = [len(p) for p in best]
    m = max(lens)
    if lens.count(m) == len(lens):
        return f"All parts can have {m} digits, so no part is long: {plus(best)} = {total(best)}."
    if lens.count(m) == 1:
        long = next(p for p in best if len(p) == m)
        return (f"A part with more digits than needed makes the sum big, so the longest part has only {m} digits. Choose "
                f"the one that gives the smallest sum: {long}. {plus(best)} = {total(best)}.")
    return (f"No part needs more than {m} digits. Trying the cuts with at most {m} digits, the smallest sum is "
            f"{plus(best)} = {total(best)}.")


# ---------------------------------------------------------------- easier variants
@variant(difficulty=1, key_idea="Try the cuts near the middle: a long number always makes the sum big.")
def one_cut(rng, harder):
    """One cut, two numbers."""
    s, good = pick_number(rng, 5 if not harder else 6, 2)
    text = (f"The number {s} is written on a sheet of paper. Julian cuts the sheet once so he gets two numbers.\n\nWhat is "
            "the smallest sum he can get by adding these two numbers?")
    return sum_question(rng, s, good, text, why(s, good[0]))


@variant(difficulty=1, key_idea="Compare the longest part of each cut first: fewer digits means a smaller number.")
def where_to_cut(rng, harder):
    """Which cut gives the smallest sum?"""
    while True:
        s, good = pick_number(rng, 6 if not harder else 7, 2 if not harder else 3)
        if len(good) >= 5:
            break
    show = lambda w: " | ".join(w)
    best = good[0]
    m = max(map(len, best))

    def lab(w):
        k = max(map(len, w))
        if k > m:
            return f"leave a part with {k} digits: that number is much too big"
        return f"get {total(w)}, but another cut with short parts gives a smaller sum"
    choices, ai = text_choices(show(best), [(show(w), lab(w)) for w in good[1:6]], rng)
    n = len(best)
    text = (f"The number {s} is written on a sheet of paper. Julian cuts the sheet {'once' if n == 2 else 'twice'} and adds "
            f"the {'two' if n == 2 else 'three'} numbers he gets.\n\nWhere should he cut to get the smallest sum?")
    low = min(map(total, cuts(s, n)))
    return Question(text=text, figure=paper(s), choices=choices, answer=ai, solution=why(s, best),
                    check=lambda i: total(choices[i].split(" | ")) == low)


@variant(difficulty=2, key_idea="With two cuts the parts should be about equally long; then compare the few cuts that are left.")
def two_cuts_small(rng, harder):
    """Two cuts, but a shorter number."""
    s, good = pick_number(rng, 6 if not harder else 7, 3)
    text = (f"The number {s} is written on a sheet of paper. Julian cuts the sheet twice so he gets three numbers.\n\nWhat "
            "is the smallest sum he can get by adding these three numbers?")
    return sum_question(rng, s, good, text, why(s, good[0]))


# ---------------------------------------------------------------- aligned variants
@variant(difficulty=3, key_idea="Make the longest part as short as possible, and let it start with the smallest digit you can.")
def contest(rng, harder):
    """The contest question: ten digits, two cuts."""
    s, good = pick_number(rng, 10, 3)
    text = (f"The number {s} is written on a sheet of paper. Julian cuts the sheet twice so he gets three numbers.\n\nWhat "
            "is the smallest sum he can get by adding these three numbers?")
    return sum_question(rng, s, good, text, why(s, good[0]))


@variant(difficulty=3, key_idea="Find the best cut first (short parts, the longest one starts small), then read off the number asked for.")
def one_part(rng, harder):
    """Ten digits; which number is the largest of the three when the sum is as small as possible?"""
    while True:
        s, good = pick_number(rng, 10, 3)
        best = good[0]
        big = max(best, key=int)
        wrong = {}
        for w in good[1:]:
            v = max(w, key=int)
            if v != big:
                wrong.setdefault(v, f"cut it into {listed(w)}, but that sum is bigger")
        for p in best:
            if p != big:
                wrong.setdefault(p, "find the best cut, but not pick the largest number")
        if len(wrong) >= 4:
            break
    keep = list(wrong.items())
    pick = keep[:3] + keep[-1:]
    choices, ai = text_choices(big, pick, rng)
    text = (f"The number {s} is written on a sheet of paper. Julian cuts the sheet twice so he gets three numbers. The sum "
            "of the three numbers is as small as possible.\n\nWhat is the largest of his three numbers?")
    low = min(cuts(s, 3), key=total)
    return Question(text=text, figure=paper(s), choices=choices, answer=ai,
                    solution=why(s, best) + f" The largest of the three is {big}.",
                    check=lambda i: int(choices[i]) == max(map(int, low)))
