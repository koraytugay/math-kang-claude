"""2023 Q27 (Canada, Grade 5-6) - trades between prices: which collection is worth the most?

Original: In a second-hand shop, two hats are sold for the same price as five skirts, three skirts for the same
price as eight t-shirts and two t-shirts for the same price as three caps.
Which of the following collections is the most valuable?
(A) a hat and five skirts  (B) a hat, three skirts and a cap  (C) eight skirts and six t-shirts
(D) thirty-seven caps  (E) three skirts and three caps
Answer: C (no answer key for this exam; solved by us, confirmed by the parent). Price everything in caps:
a t-shirt is 1.5 caps, a skirt 4 caps, a hat 10 caps. A = 30, B = 23, C = 32 + 9 = 41, D = 37, E = 15.
(Easier in half-caps: cap 2, t-shirt 3, skirt 8, hat 20.)

Core skill: change everything into ONE thing (the cheapest one) step by step along the trades, then compare.
Traps: counting items instead of their worth (37 caps looks like the most), and turning a trade around (the
item you need MORE of is the cheaper one).

Steps (parent, 2026-12-16: grade 4 kids, keep it easier): one trade (how many skirts for 6 hats), two trades
with "one costs the same as ...", comparing collections of two kinds of items, one item in the cheapest
item, then two aligned ones like the contest (most valuable; least valuable).

`check` works with fractions straight from the trade sentences (how many of the cheapest item one of each is
worth) and adds up every collection.

Grade 5-6 question for grade 4 kids: no step is harder than the original (parent, 2026-12-12).
"""
from fractions import Fraction

from kangaroo import Question, variant
from kangaroo.choices import numeric_choices, text_choices, value_check

META = {
    "source": "set-03/by_level/Grade_05-06/2023 Q27",
    "skill": "Change everything into the cheapest item, one trade at a time: the item you need more of is the "
             "cheaper one. Then compare the totals",
    "topics": ["arithmetic", "logic"],
    "keywords": ["shop trades", "same price as", "most valuable"],
    "sticker": ("🛍️", "Shop swapper"),   # earned when this skill is solid (website)
    "rungs": ("easier", "easier", "aligned", "aligned"),
    "version": 1,
}

THEMES = [
    ("In a second-hand shop", [("hat", "hats"), ("skirt", "skirts"), ("t-shirt", "t-shirts"), ("cap", "caps")]),
    ("In a toy shop", [("robot", "robots"), ("kite", "kites"), ("ball", "balls"), ("marble", "marbles")]),
    ("At a market stall", [("melon", "melons"), ("pineapple", "pineapples"), ("mango", "mangoes"),
                           ("plum", "plums")]),
]
ONES = ["zero", "one", "two", "three", "four", "five", "six", "seven", "eight", "nine", "ten", "eleven", "twelve",
        "thirteen", "fourteen", "fifteen", "sixteen", "seventeen", "eighteen", "nineteen"]
TENS = {20: "twenty", 30: "thirty", 40: "forty", 50: "fifty"}


def word(n):
    if n < 20:
        return ONES[n]
    t, o = n - n % 10, n % 10
    return TENS[t] + (f"-{ONES[o]}" if o else "")


def some(n, item, article=True):
    """'a hat', 'five skirts'."""
    one, many = item
    if n == 1:
        return ("an " if one[0] in "aeiou" else "a ") + one if article else f"one {one}"
    return f"{word(n)} {many}"


def listed(parts):
    return parts[0] if len(parts) == 1 else ", ".join(parts[:-1]) + " and " + parts[-1]


# ---------------------------------------------------------------- prices
def trades(v):
    """For neighbours (i, i+1) with values v (dearest first): (a, b) meaning 'a of item i = b of item i+1'."""
    out = []
    for x, y in zip(v, v[1:]):
        g = Fraction(y, x)
        out.append((g.numerator, g.denominator))
    return out


def worth(tr, n_items):
    """How many of the cheapest item one of each item is worth, from the trade sentences only."""
    w = [Fraction(1)] * n_items
    for i in range(n_items - 2, -1, -1):
        a, b = tr[i]
        w[i] = w[i + 1] * b / a
    return w


def prices(rng, n, top, max_b=9, need_a=True, max_den=2, max_w=12):
    """Values (dearest first) whose trades use small numbers (at least one trade not starting at 1 when
    need_a), with every item worth a whole or half number of the cheapest one (max_den), the dearest at most
    max_w of them."""
    while True:
        v = sorted(rng.sample(range(1, top + 1), n), reverse=True)
        tr = trades(v)
        if not (all(b <= max_b for _, b in tr) and all(a < b for a, b in tr)):
            continue
        if need_a and not any(a > 1 for a, _ in tr):
            continue
        w = worth(tr, n)
        if all(x.denominator <= max_den for x in w) and w[0] <= max_w:
            return v, tr


def sentence(tr, items, i, first):
    a, b = tr[i]
    X, Y = items[i], items[i + 1]
    lead = some(a, X).capitalize() if first else some(a, X)
    verb = "costs" if a == 1 else "cost"
    return f"{lead} {verb} the same as {some(b, Y)}"


def rules_text(tr, items):
    return ", ".join(sentence(tr, items, i, i == 0) for i in range(len(tr))[:-1]) + \
        (" and " if len(tr) > 1 else "") + sentence(tr, items, len(tr) - 1, len(tr) == 1) + "."


# mistaken ways to price things (each gives values per item) - used to label wrong options
def mistaken(tr, items):
    n = len(items)
    out = [([Fraction(1)] * n, "count the items, not what they are worth")]
    for i, (a, b) in enumerate(tr):
        flip = list(tr)
        flip[i] = (b, a)
        out.append((worth(flip, n), f"think {some(1, items[i])} costs less than {some(1, items[i + 1])}"))
    for i in range(len(tr)):
        same = list(tr)
        same[i] = (1, 1)
        out.append((worth(same, n), f"take {some(1, items[i])} and {some(1, items[i + 1])} as the same price"))
    return out


def value(coll, w):
    return sum(c * w[i] for i, c in coll)


def coll_text(coll, items):
    return listed([some(c, items[i]) for i, c in sorted(coll)])


def collections_question(rng, n_items, most):
    """Five collections; exactly one is the most (or least) valuable and every other one wins under a
    mistaken pricing."""
    place, all_items = rng.choice(THEMES)
    items = all_items[:n_items] if n_items == 4 else [all_items[0], all_items[-1]]
    while True:
        if n_items == 4:
            v, tr = prices(rng, 4, 20)
        else:
            v, tr = prices(rng, 2, 6, need_a=False, max_den=1, max_w=5)
        w = worth(tr, n_items)
        colls = []
        for _ in range(4):
            kinds = rng.sample(range(n_items), rng.choice([1, 2, 2, 3] if n_items == 4 else [1, 2, 2]))
            colls.append(tuple((i, rng.randint(1, 8 if n_items == 4 else 5)) for i in sorted(kinds)))
        vals = [value(c, w) for c in colls]
        if max(vals) > 45 or min(vals) < 3:
            continue
        # the contest's trap: many items that are worth little (most), or few items worth a lot (least)
        if most:
            pile = int(max(vals)) - rng.randint(1, 4)
            if pile < 3 or pile > 40:
                continue
            colls.append(((n_items - 1, pile),))
        else:
            colls.append(((0, rng.randint(1, 2)),))
        if len(set(colls)) < 5:
            continue
        vals = [value(c, w) for c in colls]
        pick = max(vals) if most else min(vals)
        if vals.count(pick) != 1:
            continue
        best = vals.index(pick)
        rules = mistaken(tr, items)
        rules = rules[:1] + rng.sample(rules[1:], len(rules) - 1)
        labels = {}
        for j, c in enumerate(colls):
            if j == best:
                continue
            for wr, lab in rules:
                a, b = value(c, wr), value(colls[best], wr)
                if (a > b) if most else (a < b):
                    labels[j] = lab
                    break
        if len(labels) == 4:
            break
    texts = [coll_text(c, items) for c in colls]
    wrong = [(texts[j], labels[j]) for j in range(5) if j != best]
    choices, ai = text_choices(texts[best], wrong, rng)
    cheap = items[-1][1]
    text = (f"{place}, {rules_text(tr, items)[0].lower()}{rules_text(tr, items)[1:]}\n\n"
            f"Which of the following collections is the {'most' if most else 'least'} valuable?")
    each = ", ".join(f"{some(1, items[i])} = {fmt(w[i])} {cheap}" for i in range(n_items - 1))
    sol = (f"Change everything into {cheap}: {each}. Then " +
           "; ".join(f"{texts[j]}: {fmt(vals[j])}" for j in range(5)) +
           f". The {'most' if most else 'least'} is {texts[best]}.")
    chk = worth(tr, n_items)
    by_text = {texts[j]: value(colls[j], chk) for j in range(5)}
    target = (max if most else min)(by_text.values())
    return Question(text=text, choices=choices, answer=ai, solution=sol,
                    check=lambda i: by_text[choices[i]] == target)


def fmt(x):
    x = Fraction(x)
    if x.denominator == 1:
        return str(x.numerator)
    if x.denominator == 2:
        return f"{x.numerator / 2:g}"
    whole, rest = divmod(x.numerator, x.denominator)
    return f"{whole} {rest}/{x.denominator}" if whole else f"{rest}/{x.denominator}"


# ---------------------------------------------------------------- variants
@variant(difficulty=1,
         key_idea="Count how many times the group in the trade fits, and trade each group.")
def one_trade(rng, harder):
    """One trade: a Xs = b Ys. How many Ys for a*m Xs?"""
    place, items = rng.choice(THEMES)
    X, Y = items[0], items[1]
    while True:
        a, b = rng.choice([(2, 3), (2, 5), (3, 4), (3, 5), (2, 7), (4, 5)])
        m = rng.randint(2, 4 if not harder else 6)
        right = b * m
        mist = [(a * m * b, f"multiply by {b} but forget that it is for {a} {X[1]}, not one"),
                (a * m + b - a, f"add {b - a} instead of trading each group"),
                (m, f"count the groups of {a} {X[1]} but forget to trade them"),
                (a * m, f"swap one {X[0]} for one {Y[0]}"),
                (right + b, "trade one group too many"),
                (right - b, "trade one group too few"),
                (right + a * m, f"add the {X[1]} to the {Y[1]}"),
                (2 * right, "count each group twice")]
        mist = [(v, l) for v, l in mist if v != right and v > 0]
        if len({v for v, _ in mist}) >= 4:
            break
    choices, ai = numeric_choices(right, mist, rng)
    text = (f"{place}, {some(a, X)} cost the same as {some(b, Y)}.\n\n"
            f"How many {Y[1]} cost the same as {some(a * m, X)}?")
    sol = (f"{word(a * m).capitalize()} {X[1]} are {m} groups of {a}. Each group is worth {b} {Y[1]}: "
           f"{m} × {b} = {right} {Y[1]}.")
    w = worth([(a, b)], 2)
    return Question(text=text, choices=choices, answer=ai, solution=sol,
                    check=value_check(choices, int(a * m * w[0])))


@variant(difficulty=1,
         key_idea="Trade one step at a time: first into the middle item, then into the cheapest one.")
def two_trades(rng, harder):
    """Two trades that start with one item: how many of the cheapest for n of the dearest?"""
    place, items = rng.choice(THEMES)
    X, Y, Z = items[0], items[1], items[3]
    while True:
        p, q = rng.randint(2, 5), rng.randint(2, 5)
        n = rng.randint(1, 3 if not harder else 4)
        right = n * p * q
        mist = [(p * q, f"forget that there are {n} {X[1]}") if n > 1 else (p + q, "add the trades instead of multiplying"),
                (n * p, f"stop after changing the {X[1]} into {Y[1]}"),
                (n * (p + q), "add the two trades instead of multiplying"),
                (n + p + q, "add all the numbers"),
                (n * q, f"skip the {Y[1]} and use only the second trade"),
                (right + n * p, f"add the {Y[1]} to the {Z[1]}"),
                (right + p * q, f"count one {X[0]} too many")]
        mist = [(v, l) for v, l in mist if v != right and v > 0]
        if len({v for v, _ in mist}) >= 4:
            break
    choices, ai = numeric_choices(right, mist, rng)
    tr = [(1, p), (1, q)]
    text = (f"{place}, {some(1, X)} costs the same as {some(p, Y)}, and {some(1, Y)} costs the same as "
            f"{some(q, Z)}.\n\nHow many {Z[1]} cost the same as {some(n, X)}?")
    sol = (f"{some(1, X).capitalize()} = {p} {Y[1]} = {p} × {q} = {p * q} {Z[1]}. "
           + (f"{word(n).capitalize()} {X[1]}: {n} × {p * q} = {right} {Z[1]}." if n > 1 else ""))
    w = worth(tr, 3)
    return Question(text=text, choices=choices, answer=ai, solution=sol.strip(),
                    check=value_check(choices, int(n * w[0])))


@variant(difficulty=2,
         key_idea="Change everything into the cheaper item, then compare the totals.")
def two_kinds(rng, harder):
    """Collections of only two kinds of items, one trade."""
    return collections_question(rng, 2, True)


@variant(difficulty=2,
         key_idea="Follow the trades one at a time from the dearest item down to the cheapest one.")
def into_cheapest(rng, harder):
    """Three trades like the contest: what is one of the dearest item worth in the cheapest one?"""
    place, items = rng.choice(THEMES)
    while True:
        v, tr = prices(rng, 4, 20)
        if v[0] % v[3]:
            continue
        right = v[0] // v[3]
        A = tr[0][0] * tr[1][0] * tr[2][0]
        B = tr[0][1] * tr[1][1] * tr[2][1]
        mist = [(B, "multiply the bigger numbers of the trades and forget to divide by the smaller ones"),
                (A, "multiply the smaller numbers of the trades"),
                (sum(a + b for a, b in tr), "add all the numbers of the trades"),
                (sum(b for _, b in tr), "add the bigger numbers of the trades"),
                (v[1] // v[3] if v[1] % v[3] == 0 else 0, f"start from {some(1, items[1])}, not {some(1, items[0])}")]
        mist = [(val, l) for val, l in mist if val != right and val > 0]
        if len({val for val, _ in mist}) >= 4:
            break
    choices, ai = numeric_choices(right, mist, rng)
    w = worth(tr, 4)
    text = (f"{place}, {rules_text(tr, items)[0].lower()}{rules_text(tr, items)[1:]}\n\n"
            f"How many {items[3][1]} cost the same as {some(1, items[0])}?")
    steps = ", ".join(f"{some(1, items[i])} = {fmt(w[i])} {items[3][1]}" for i in (2, 1, 0))
    sol = f"Go from the cheapest item up, one trade at a time: {steps}."
    return Question(text=text, choices=choices, answer=ai, solution=sol,
                    check=value_check(choices, int(w[0])))


@variant(difficulty=3,
         key_idea="Change every collection into the cheapest item, one trade at a time, then compare.")
def most_valuable(rng, harder):
    """The contest question."""
    return collections_question(rng, 4, True)


@variant(difficulty=3,
         key_idea="Change every collection into the cheapest item, one trade at a time, then compare.")
def least_valuable(rng, harder):
    """The same, but which collection is worth the least?"""
    return collections_question(rng, 4, False)
