"""2023 Q26 (Canada, Grade 5-6) - two coins with a number on each side: what can the hidden numbers be?

Original: Peter has two coins with a number on each side. One of the coins has the number 7 on one side, and
the other has the number 10 on one side. By tossing the coins and adding the numbers on top of the two coins,
he can get four different results: 11, 12, 16 and 17.
How many different numbers can be on the opposite side of the coin with 7 on the other side?
(A) 1  (B) 2  (C) 3  (D) 4  (E) 7
Answer: B = 2 (no answer key for this exam; solved by us, confirmed by the parent). 7 + 10 = 17 is one result.
The hidden number on the 7-coin plus 10 is 11, 12 or 16, so it is 1, 2 or 6. Try each one, and find the
hidden number on the 10-coin from the last two results: 1 never works, 2 works (7 + 9 = 16, 2 + 9 = 11), and 6
works (7 + 5 = 12, 6 + 5 = 11).

Core skill: the four results are the four ways to pair one side of each coin. Use the two numbers you know
first (7 + 10), then try each possible hidden number and check ALL four sums, not only one. The trap: stop at
the first number that works (answer 1), or count every number that fits one sum without checking the rest
(answer 3).

Always two answers: if a and b are the hidden numbers, then x + b - y and y + a - x work too (they swap which
results use a known number), and they differ from a and b because the four results are different. So the
"how many" question is always 2; the other variants ask which one, the largest one, or the sum of the two
hidden numbers (the same for both solutions: it is the result that uses no known number).

`check` tries every pair of hidden numbers from -20 to 100 and keeps the pairs whose four sums are exactly the
four results.

Grade 5-6 question for grade 4 kids: no step is harder than the original (parent, 2026-12-12).
"""
from kangaroo import Fig, Question, variant
from kangaroo.choices import number_in, numeric_choices, value_check
from kangaroo.figures import row

META = {
    "source": "set-03/by_level/Grade_05-06/2023 Q26",
    "skill": "The results are the four ways to pair one side of each coin. Add the two numbers you know first, "
             "then try each possible hidden number and check all four sums, not only one",
    "topics": ["logic", "arithmetic"],
    "keywords": ["coin sums", "hidden sides", "try and check"],
    "sticker": ("🪙", "Coin tosser"),   # earned when this skill is solid (website)
    "rungs": ("easier", "aligned", "aligned", "aligned"),
    "version": 1,
}

NAMES = ["Peter", "Mia", "Leo", "Nina", "Sam", "Emma", "Ravi", "Zoe"]
WORDS = {2: "two", 3: "three", 4: "four"}


# ---------------------------------------------------------------- solving (independent, brute force)
def pairs(x, y, results):
    """All (a, b): a on the back of the x-coin, b on the back of the y-coin, whose four sums are the results."""
    want = sorted(results)
    return [(a, b) for a in range(-20, 101) for b in range(-20, 101)
            if sorted([x + y, x + b, a + y, a + b]) == want]


def quick_pairs(x, y, results):
    """The same pairs, trying only hidden numbers that make one sum a result (used while building)."""
    want = sorted(results)
    return [(a, b) for a in {s - y for s in results} for b in {s - x for s in results}
            if sorted([x + y, x + b, a + y, a + b]) == want]


def backs(x, y, results):
    """The different numbers that can be on the back of the x-coin."""
    return sorted({a for a, _ in pairs(x, y, results)})


# ---------------------------------------------------------------- building
def coins(rng, harder, counts):
    """x, y (the numbers we know), the four results, and the solutions, with as many different backs of the x-coin as
    `counts` allows (with four different results it is always 2: if (a, b) works, so does
    (x + b - y, y + a - x)). Every possible hidden number is a whole number from 1 up."""
    top = 30 if harder else 15
    while True:
        x, y = rng.sample(range(3, top + 1), 2)
        a, b = rng.randint(1, top), rng.randint(1, top)
        res = {x + y, x + b, a + y, a + b}
        if len(res) != 4:
            continue
        sols = sorted(quick_pairs(x, y, res))
        if any(p < 1 or q < 1 for p, q in sols):
            continue
        n = len({p for p, _ in sols})
        if n in counts:
            return x, y, sorted(res), sols


def candidates(x, y, res):
    """Numbers that make (number + y) one of the results: a back of the x-coin that fits ONE sum."""
    return sorted({s - y for s in res if s != x + y and s - y >= 1})


def listed(res):
    return ", ".join(str(s) for s in res[:-1]) + f" and {res[-1]}"


def intro(name, x, y, res):
    return (f"{name} has two coins with a number on each side. One of the coins has the number {x} on one side, "
            f"and the other has the number {y} on one side. By tossing the coins and adding the numbers on top "
            f"of the two coins, {name} can get four different results: {listed(res)}.")


def coin(f, cx, front, back):
    """One coin, drawn as its two sides next to each other."""
    for dx, s in ((0, front), (2.6, back)):
        f.circle(cx + dx, 1.2, 1.1, width=1.1)
        f.text(cx + dx, 1.2, str(s), size=13)


def figure(x, y, a="?", b="?"):
    f = Fig(11.4, 2.4, max_px=170, margin=6)
    coin(f, 1.2, x, a)
    coin(f, 7.6, y, b)
    f.text(2.5, -0.35, "one coin", size=9, italic=True)
    f.text(8.9, -0.35, "the other coin", size=9, italic=True)
    return f.drawing()


def tries(x, y, res, sols):
    """The worked try-and-check for the back of the x-coin, one candidate at a time."""
    good = {}
    for p, q in sols:
        good.setdefault(p, q)
    cands = candidates(x, y, res)
    out = [f"{x} + {y} = {x + y} is one result. The hidden number of the coin with {x}, plus {y}, must be "
           f"another result, so it is {' or '.join(map(str, cands))}. Check each one with all the sums."]
    for c in cands:
        rest = [s for s in res if s not in (x + y, c + y)]
        if c in good:
            q = good[c]
            out.append(f"{c}: the coin with {y} has {q} on its back, because {x} + {q} = {x + q} and "
                       f"{c} + {q} = {c + q}. It works.")
        else:
            o1, o2 = rest[0] - x, rest[1] - x
            out.append(f"{c}: {x} + ? is {rest[0]} or {rest[1]}, so the coin with {y} has {o1} or {o2} on its "
                       f"back; but {c} + {o1} = {c + o1} and {c} + {o2} = {c + o2}, and neither is the last "
                       f"result. It does not work.")
    return " ".join(out)


def labelled(correct, mist):
    """Drop repeats and values equal to the answer, keep the first label of each value."""
    seen, out = {correct}, []
    for v, lab in mist:
        if isinstance(v, int) and v >= 0 and v not in seen:
            seen.add(v)
            out.append((v, lab))
    return out


# ---------------------------------------------------------------- variants
@variant(difficulty=1,
         key_idea="Pair the hidden number with each side of the other coin: both sums must be among the results.")
def back_of_one(rng, harder):
    """One coin is shown on both sides; find the one hidden number."""
    while True:
        x, y, res, sols = coins(rng, harder, {2})
        a, b = rng.choice(sols)
        others = [s for s in res if s not in (x + y, a + y)]
        mist = [(s - y, f"take away {y}, but {y} is on the same coin as the hidden number") for s in others]
        mist += [(s - x, f"take {x} away from {s} without checking the sum with {a}")
                 for s in res if s != x + y and s - x != b]
        mist += [(s - a, f"take {a} away from {s} without checking the sum with {x}")
                 for s in res if s != a + y and s - a != b]
        mist = labelled(b, mist)
        if len(mist) >= 4 and sum(1 for p, _ in sols if p == a) == 1:
            break
    choices, ai = numeric_choices(b, mist, rng, lo=0)
    name = rng.choice(NAMES)
    text = (f"{name} has two coins with a number on each side. One coin has {x} on one side and {a} on the "
            f"other side. The other coin has {y} on one side. By tossing the coins and adding the numbers on top, "
            f"{name} can get four different results: {listed(res)}.\n\n"
            f"What number is on the other side of the coin with {y}?")
    sol = (f"{x} + {y} = {x + y} and {a} + {y} = {a + y} are two of the results. The hidden number must give the "
           f"other two with {x} and with {a}: {x} + {b} = {x + b} and {a} + {b} = {a + b}.")
    # independent: every b whose four sums with the shown sides are the results
    found = [q for q in range(-20, 101) if sorted([x + y, x + q, a + y, a + q]) == res]
    return Question(text=text, figure=figure(x, y, a, "?"), choices=choices, answer=ai, solution=sol,
                    check=value_check(choices, found[0] if len(found) == 1 else None))


@variant(difficulty=2,
         key_idea="Try every number the hidden side could be, and keep only the ones that make all four results.")
def how_many(rng, harder):
    """The contest question."""
    while True:
        x, y, res, sols = coins(rng, harder, {2})
        n = len({p for p, _ in sols})
        ncand = len(candidates(x, y, res))
        mist = labelled(n, [(1, "stop at the first number that works"),
                            (ncand, f"count every number that fits one sum with {y}, without checking the others"),
                            (4, "count the four results"),
                            (2 * n, "count the hidden numbers of both coins"),
                            (x, f"give the number on the coin, not how many numbers can be on its back")])
        if len(mist) >= 4:
            break
    choices, ai = numeric_choices(n, mist, rng, lo=0)
    name = rng.choice(NAMES)
    text = intro(name, x, y, res) + (f"\n\nHow many different numbers can be on the opposite side of the coin "
                                     f"with {x} on the other side?")
    sol = tries(x, y, res, sols) + f" So {n} different number{'s' if n > 1 else ''}."
    return Question(text=text, figure=figure(x, y), choices=choices, answer=ai, solution=sol,
                    check=value_check(choices, len(backs(x, y, res))))


@variant(difficulty=2,
         key_idea="Check a number with all four sums: the sum with the other coin's known side is not enough.")
def which_can(rng, harder):
    """Which of these numbers can be on the back? Only one of the options works."""
    while True:
        x, y, res, sols = coins(rng, harder, {2})
        good = {p for p, _ in sols}
        a = rng.choice(sorted(good))
        bs = {q for _, q in sols}
        mist = [(c, f"check only the sum with {y}, not the other sums") for c in candidates(x, y, res)
                if c not in good]
        mist += [(s - x, f"take {x} away from a result: that is a number for the other coin") for s in res
                 if s != x + y and s - x not in good]
        mist += [(q, "find the hidden number of the other coin, not of this one") for q in bs if q not in good]
        mist = labelled(a, mist)
        if len(mist) >= 4:
            break
    choices, ai = numeric_choices(a, mist[:4], rng, lo=0)
    name = rng.choice(NAMES)
    text = intro(name, x, y, res) + f"\n\nWhich number can be on the opposite side of the coin with {x}?"
    sol = tries(x, y, res, sols)
    ok = set(backs(x, y, res))
    return Question(text=text, figure=figure(x, y), choices=choices, answer=ai, solution=sol,
                    check=lambda i: number_in(choices[i]) in ok)


@variant(difficulty=3,
         key_idea="Find every number that works with all four sums before you choose the biggest.")
def largest(rng, harder):
    """The biggest number that can be on the back: you need all of them."""
    while True:
        x, y, res, sols = coins(rng, harder, {2})
        good = sorted({p for p, _ in sols})
        big = good[-1]
        bad = [c for c in candidates(x, y, res) if c not in good]
        mist = [(c, f"check only the sum with {y}, not the other sums") for c in bad]
        mist += [(g, "stop at the first number that works") for g in good[:-1]]
        mist += [(q, "find the hidden number of the other coin, not of this one") for _, q in sols]
        mist += [(res[-1] - y, f"take {y} away from the largest result"),
                 (res[-1] - x, f"take {x} away from the largest result")]
        mist = labelled(big, mist)
        if len(mist) >= 4:
            break
    choices, ai = numeric_choices(big, mist[:4], rng, lo=0)
    name = rng.choice(NAMES)
    text = intro(name, x, y, res) + (f"\n\nWhat is the <b>largest</b> number that can be on the opposite side "
                                     f"of the coin with {x}?")
    sol = tries(x, y, res, sols) + f" The largest is {big}."
    return Question(text=text, figure=figure(x, y), choices=choices, answer=ai, solution=sol,
                    check=value_check(choices, max(backs(x, y, res))))


@variant(difficulty=3,
         key_idea="Find the hidden numbers by trying, or notice that the four results make two pairs with the same total.")
def hidden_total(rng, harder):
    """What do the two hidden numbers add up to? The same for every solution."""
    x, y, res, sols = coins(rng, harder, {2})
    a, b = sols[0]
    t = a + b
    mixed = [s for s in res if s not in (x + y, t)]
    mist = labelled(t, [(x + y, "add the two numbers you can see"),
                        (mixed[0], "pick a result that uses a number you can see"),
                        (mixed[1], "pick a result that uses a number you can see"),
                        (sum(res) // 2, "take half of all four results added together"),
                        (res[-1] + res[0] - x - y, "add the largest and the smallest result and take away the "
                                                   "numbers you can see")])
    choices, ai = numeric_choices(t, mist[:4], rng, lo=0)
    name = rng.choice(NAMES)
    text = intro(name, x, y, res) + "\n\nWhat do the two hidden numbers on the coins add up to?"
    (a1, b1), (a2, b2) = sols[0], sols[-1]
    sol = (f"Try the hidden numbers: they can be {a1} and {b1}, or {a2} and {b2}. Either way they add up to "
           f"{t}. Shortcut: {x} + {y} and the two hidden numbers use every side once, just like the other two "
           f"results {mixed[0]} and {mixed[1]}. So {x + y} + ? = {mixed[0]} + {mixed[1]} = {mixed[0] + mixed[1]}, "
           f"and ? = {t}.")
    sums = {p + q for p, q in pairs(x, y, res)}
    return Question(text=text, figure=figure(x, y), choices=choices, answer=ai, solution=sol,
                    check=value_check(choices, sums.pop() if len(sums) == 1 else None))
